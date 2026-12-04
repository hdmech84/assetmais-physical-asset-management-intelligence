# Asset Data and Information Management

## Contents
0. Capability card
1. Asset information concepts and entity types
2. Asset identity and deduplication
3. Missing-value taxonomy
4. Data quality dimensions, denominators and scoring
5. Condition data versus physical condition
6. Register assessment procedure (with code)
7. Validation rules library
8. Asset hierarchy assessment
9. Asset information requirements (AIR)
10. Data governance and improvement plans

---

## 0. Capability card

**When to use**: register audits, data readiness for a decision (renewal forecast, criticality, reliability, AI), duplicate investigations, hierarchy reviews, AIR and handover data specifications, data governance design.

**Required inputs**: the register extract (or field list and counts); the decision the data must support; the organisation's mandatory fields by asset class (or agreement to use the default minimum); controlled lists; any field-verification sample results.

**Methodology**: identity resolution → value classification → dimension scores with explicit denominators → root causes → cleanse-plus-prevent plan → monitoring KPIs.

**Analysis process**: section 6.

**Calculation requirements**: every KPI shows numerator, denominator and the population (records, unique assets, applicable assets, populated values, verification sample). Use `data_quality()`, `completeness_record_vs_asset()`, `uniqueness_measures()`, `resolve_identity()`, `validate_duplicate_decision()`, `accuracy_from_verification()`, `condition_summary()`, `check_partition()` and `check_bands()`.

**Quality checks**: records ≠ unique assets; a supplied unique-asset count is used as given; record-level and asset-level measures labelled; conditional fields excluded where not applicable; blank/placeholder/unknown/N/A/zero reported separately; conflicting duplicate values reported as raw and resolved completeness; ID uniqueness distinguished from physical-asset uniqueness; accuracy not scored without an independent verification sample; condition coverage not confused with condition; bands non-overlapping; segment counts reconcile to totals; every defect traceable to asset IDs; nothing deleted.

**Output structure**: Asset Register Assessment template in `reporting-and-output-guidelines.md`.

**Common errors**: completeness computed over records (duplicates inflate it); "N/A" treated as complete for a field that applies; zero treated as a universal placeholder or as universally valid; missing condition counted as poor (or as good); duplicates deleted automatically.

**Example applications**: renewal-forecast readiness for a water network register; rolling stock component register reconciliation after fleet introduction; council building register before a valuation; data template for capital project handover. Worked example: `examples/asset-register-assessment-example.md`.

## 1. Concepts and entity types

Keep these distinct in every analysis:

| Entity | Meaning | Counting rule |
|---|---|---|
| **Asset record** | A row in a register extract | Count rows; used only for uniqueness and data-entry measures |
| **Unique physical asset** | One real item, regardless of how many records describe it | Count after identity resolution; asset-level KPIs use this |
| **Parent / child asset** | Hierarchical relationship (e.g. pump station → pump set → pump) | Count at the level of the decision; do not mix levels in one percentage |
| **Functional location** | A position or function in the system (e.g. "Pump position P-101") | Persists when equipment is swapped; history of the position stays with it |
| **Component / maintainable item** | Replaceable part installed in an asset or location | Counted separately; failure data often attaches here |
| **Duplicate candidate** | Records suspected to describe the same physical asset | Reported for owner review; never auto-deleted |

Further concepts: the **asset register** is the authoritative list of assets and attributes; the **asset hierarchy** supports cost roll-up, criticality and reliability analysis; **asset information requirements (AIR)** define what information is needed, by whom, for which decisions and at what quality (aligned in principle with ISO 55001 information requirements, ISO 55013 data asset guidance and, for delivery through construction, ISO 19650). Data quality is set mainly at creation (design, procurement, commissioning, handover); fixing the source matters more than cleansing symptoms.

## 2. Asset identity and deduplication

Run identity resolution before any completeness, coverage or condition statistic.

Layered process (`resolve_identity()`):
1. **Exact duplicate records**: same asset ID and identical values in all compared fields → one asset, surplus record(s). Safe to report as duplicates; still route deletion through the data owner.
2. **Conflicting ID groups**: same asset ID, different values (e.g. two install dates) → one ID, but a **consistency defect**; do not pick a value silently. List the conflicting fields.
3. **Cross-ID candidates**: different IDs sharing a strong identity key (manufacturer + serial; tag number; GPS within tolerance for spatial assets) → possible same asset; report the unique-asset count as a **range** (minimum if all candidates merge, maximum if none do).
4. **Near-duplicates**: normalise text (case, whitespace, punctuation, abbreviations) and fuzzy-match descriptions within blocks of the same site and class (e.g. `rapidfuzz` token_set_ratio ≥ 90, or `difflib.SequenceMatcher` ≥ 0.9 if rapidfuzz is unavailable). Thresholds are starting points; review a sample to calibrate.
5. **Legitimate look-alikes**: identical models in duty/standby positions, parent/child records with similar descriptions, and functional location vs installed equipment are *not* duplicates. Check hierarchy and location before flagging.

Present every candidate with the evidence (IDs, matched fields, confidence) for human decision. Recommend merge rules and an owner; never delete.

Canonical record rule (used by `canonical_assets()`): per asset ID and field, if any record holds a valid value the asset counts as populated; if records hold *different* valid values the field is CONFLICT (counts as populated for completeness, fails consistency).

### 2.1 Supplied counts versus derived counts

- **Supplied by the user** ("120 records representing 100 unique assets; 20 are potential duplicates"): the supplied unique-asset count is a [FACT] and is the denominator for every asset-level KPI. What remains open is the *mapping*: which records are the surplus ones and which record survives in each group. Report that as "mapping unconfirmed until owner review"; do not turn the supplied count into a range.
- **Derived from the data** (no supplied count): report the unique-asset count as a range — minimum if every candidate is confirmed, maximum if none is.
- **Conflict**: if the supplied count is outside the range the data imply, flag the discrepancy for the data owner; never overwrite the supplied fact (`uniqueness_measures()`).

### 2.2 Duplicate status lifecycle (potential versus confirmed)

| Status | Meaning | Who moves it | Evidence required |
|---|---|---|---|
| CANDIDATE | Flagged by a rule or match score | System or analyst | Matched fields and score |
| UNDER_REVIEW | Assigned to the data owner | Data steward | — |
| CONFIRMED_DUPLICATE | Same physical asset | Authorised data owner | Physical verification, nameplate/serial, reconciled history; **never a match score alone** |
| REJECTED_NOT_DUPLICATE | Legitimate look-alike (duty/standby, parent/child, functional location vs equipment) | Data owner | Reason recorded; suppressed from re-flagging |
| MERGED / RETIRED | Surviving record chosen; surplus record retired as "superseded — duplicate of [ID]" | Data owner + custodian | History re-linked; finance reconciled |

KPIs move only on **confirmed** status; candidates are reported separately as exposure (e.g. "20 candidate records; 0 confirmed; 20 under review"). Check decisions with `validate_duplicate_decision()`.

**Duplicate workflow timeliness — two measures, never one blended "backlog age"** (`duplicate_backlog_measures()`, v2.1.1):

| Measure | Formula | Denominator | Type |
|---|---|---|---|
| Median age of unresolved candidates as at the reporting date | median(reporting date − flag date) | Candidates flagged on or before the reporting date with no owner decision on or before it | Leading (stock) |
| Median resolution time of resolved candidates | median(decision date − flag date) | Candidates with an owner decision (confirmed or rejected) dated in the reporting period | Lagging (flow) |

Report each with its count. Do not mix them (for example, "decision date or today, minus flag date, over all candidates"): quick resolutions of easy cases then hide an ageing backlog. A measure with zero items in its denominator is undefined, not zero days.

### 2.3 Merging or retiring a record: history, work and finance

1. **Never delete.** Retire the surplus record read-only, with a pointer to the surviving ID, under the records retention policy.
2. **Map, then re-point.** Keep an old-ID → surviving-ID mapping table. Re-point work orders, defects, meter and condition readings, inspection records and documents; stamp each with its original ID for audit.
3. **De-duplicate events.** The same failure raised against both records must be counted once, or failure rates and MTBF are distorted.
4. **Plans.** Cancel or merge duplicate PM plans and move open work orders before retirement.
5. **Finance.** If both records are capitalised in the fixed-asset register, depreciation and replacement value are double-counted; retire or transfer under the accounting policy with Finance.
6. **Integrations.** Update cross-references in ERP, CMMS, GIS and document systems.
7. **Reconcile.** Work-order counts, cost totals and book value before and after the merge must agree, except for documented corrections.

## 3. Missing-value taxonomy

Never assume blank, zero, N/A, "unknown" and placeholders mean the same thing.

| Category | Example | Meaning | Completeness treatment |
|---|---|---|---|
| BLANK | empty, null | Nothing recorded | Missing |
| PLACEHOLDER | TBA, "-", 1900-01-01, 9999-12-31 | System or migration filler | Missing; report count separately (it reveals migration history) |
| UNKNOWN_DECLARED | "unknown" | Someone confirmed it is not known | Missing, but a known gap — different remediation (research vs capture) |
| NOT_APPLICABLE | N/A on a field that does not apply to this class | Legitimate | Excluded from the denominator |
| NA_NOT_PERMITTED | N/A on a field that does apply | Data entry error | Missing |
| ZERO_INVALID | 0 kW rated power | Zero where zero is not physically valid | Populated but invalid (validity defect) |
| Valid zero | 0 on a counter, 0 m elevation | Legitimate value | Valid |
| INVALID | criticality "Z", future install date | Populated, fails rule | Populated; validity defect |
| CONFLICT | two install dates for one ID | Duplicate records disagree | Populated; consistency defect |

Define placeholder lists, zero rules and N/A applicability **per field and asset class** with the user (`FieldRule`). Mandatory fields are organisation-specific; when none are supplied, use a default minimum (asset ID, description, class, location, status, criticality, install/commission date, parent where a hierarchy applies) and say it is a default. Manufacturer, model, serial and rating are typically conditional on asset class.

## 4. Data quality dimensions, denominators and scoring

Report dimensions **separately**; do not blend them into one number unless the user's framework requires it (and then show the components). One framework applies everywhere (`DQ_DIMENSIONS` in the library):

| Dimension | Question | Numerator | Denominator | Level |
|---|---|---|---|---|
| Completeness | Is a real value recorded where the field applies? | Unique assets with ≥ 1 populated value | **Unique assets for which the field applies** | Asset |
| Validity (conformance) | Does it obey format, range and list rules? | Populated values that pass | Populated values | Asset |
| Consistency | Is it recorded once, the same way, across records and systems? | Populated values without CONFLICT | Populated values (or cross-system matched pairs) | Asset |
| Uniqueness | Is each physical asset recorded once? | Unique physical assets (asset uniqueness) or distinct IDs (ID uniqueness) | **Register records** | Record |
| Accuracy | Does it match the physical asset or an authoritative document? | Checked values found correct | **Values checked in an independent verification sample** | Sample |
| Condition data coverage | Does the asset have a valid, dated condition grade? | Assets in scope with a valid grade | Unique assets in scope | Asset |
| Timeliness | Is it current? | Records verified within the period | Applicable unique assets; needs a last-verified field | Asset |

### 4.1 Record-level versus asset-level

| Measure | Denominator | Use |
|---|---|---|
| Asset-level completeness | Applicable unique assets | **Decision measure**: what is known about the fleet |
| Record-level completeness | Applicable register records | Diagnostic: data-entry quality; a large gap below asset level usually means sparse duplicate or shell records |

Invariant (checked by `completeness_record_vs_asset()`): record-level populated = asset-level populated + populated records beyond the first in each asset. Example [CALC]: 80 single-record assets (6 blank) and 20 assets with a populated original and a blank duplicate → record level 94/120 = 78.3%; asset level 94/100 = 94.0%; extra populated records = 0. A figure that breaks the invariant (e.g. 102/120 for this scenario) means an input or assumption is unstated.

### 4.2 Conflicting values in duplicate records

- **Raw completeness**: an asset whose records hold different valid values counts as populated (a value was recorded).
- **Resolved completeness**: counts only assets with one agreed valid value.
- **Consistency**: the conflict fails consistency (denominator: populated assets).
- Never average, pick the latest or pick the most complete-looking value silently. The surviving value comes from evidence (nameplate, commissioning record, OEM document); conflicting assets go first in the accuracy verification sample.

### 4.3 Uniqueness when duplicates carry different IDs

ID uniqueness (distinct IDs ÷ records) cannot see cross-ID duplicates: 120 records with 120 distinct IDs score 100% even if only 100 physical assets exist. Resolve identity on physical keys (manufacturer + serial; tag; fleet or car number; location within tolerance), block by site and class, fuzzy-match descriptions, assign an entity group ID per physical asset, and report **both** ID uniqueness and asset uniqueness, with same-ID and cross-ID duplicates counted separately.

### 4.4 Accuracy requires independent verification

Accuracy is measured only against an independent source: field inspection, nameplate, an authoritative document, or an independent system of record (`accuracy_from_verification()` refuses anything else, including comparing the register with itself). Sample from **unique assets** (sampling records gives duplicated assets a double chance of selection), stratify by class and criticality, and report the Wilson confidence interval. Until a sample exists, accuracy is "not measured".

Overall cell completeness = Σ populated / Σ applicable across mandatory fields (state that it is cell-weighted). Weight by criticality or decision importance only with stated weights.

**Generic 1–5 score bands** (starting point, not a standard; the organisation should set its own). Half-open intervals so every value has exactly one score:

| Score | Pass rate | Meaning |
|---|---|---|
| 1 | [0, 50) % | Not fit for decisions |
| 2 | [50, 70) % | Decisions need heavy caveats |
| 3 | [70, 85) % | Adequate for operational use |
| 4 | [85, 95) % | Fit for most tactical decisions |
| 5 | [95, 100] % | Fit for strategic and automated use |

(v1.0.2 wrote these as "50-70%", "70-85%"..., which put boundary values such as 70% in two bands.)

## 5. Condition data versus physical condition

- **Condition data coverage** = assets with a valid condition grade / assets in scope. It is a data quality measure.
- **Condition distribution** (e.g. % in poor condition) uses **assessed assets** as the denominator. Unassessed assets are reported as a separate "UNASSESSED / UNKNOWN" category — never counted as poor, and never assumed good.
- A low condition-data score is evidence of an information gap, not of poor physical condition. It widens uncertainty and may justify inspection, but it does not justify replacement.
- When assessed assets are not a random sample (e.g. inspections targeted at suspect assets), the assessed distribution is biased; say so and do not extrapolate to the population without a sampling basis.
- Record the condition scale and direction (is 5 best or worst?), the method (direct inspection, desktop, age-derived) and the date. Age-derived "condition" is not observed condition.
- Use `condition_summary()`.

## 6. Register assessment procedure

1. **Profile** with code: records, distinct IDs, columns, types, value categories per field, unique counts, ranges, date spans.
2. **Resolve identity** (section 2). Report records, distinct IDs, exact duplicates, conflicting IDs, cross-ID candidates, and the unique-asset count (the supplied count if given, otherwise the range). Check that segment counts reconcile to totals (`check_partition()`).
3. **Confirm field rules** (mandatory, conditional, placeholders, zero rules, controlled lists) with the user, or apply and state defaults.
4. **Classify values** and compute dimensions (section 4) on unique assets; give record-level completeness beside it only as a labelled diagnostic.
5. **Validation rules** (section 7): pass rate per rule and per class, with the failing asset IDs as evidence.
6. **Hierarchy** (section 8).
7. **Condition data** (section 5) if relevant.
8. **Root causes**: process, system, ownership, handover, migration — as hypotheses to confirm, with the pattern that supports each.
9. **Recommend** cleanse + prevent actions ordered by decision impact and criticality, with owner roles.
10. **Monitoring KPIs** with full definitions.

Code pattern:

```python
import sys; sys.path.insert(0, SKILL_DIR + "/scripts"); import assetmais_calc as am
import pandas as pd
from datetime import date
df = pd.read_excel(path, dtype=str)          # keep raw strings; do not let pandas coerce
records = df.to_dict("records")
rules = {
  "install_date": am.FieldRule("install_date", kind="date", min_date=date(1950,1,1), max_date=date.today()),
  "criticality":  am.FieldRule("criticality", allowed={"A","B","C"}),
  "serial_number": am.FieldRule("serial_number", applies_to={"Pump","Motor"}, na_allowed_for={"Pipe"}),
  "rated_kw":     am.FieldRule("rated_kw", kind="number", applies_to={"Pump","Motor"},
                               na_allowed_for={"Pipe"}, zero_allowed=False),
}
dq = am.data_quality(records, rules, id_field="asset_id", class_field="asset_class")
```

Show summary tables with denominators, not raw dumps. Every defect count must be traceable to the asset IDs in `defect_evidence`.

## 7. Validation rules library

Select rules relevant to the data; report each rule's pass rate with its denominator and failing IDs.

| ID | Rule | Dimension |
|---|---|---|
| V01 | Asset ID present and unique | Uniqueness |
| V02 | Asset ID matches naming convention (regex agreed with user) | Validity |
| V03 | Asset class from controlled list | Consistency |
| V04 | Parent ID exists in register (no orphans) | Consistency |
| V05 | No circular parent references | Consistency |
| V06 | Install date not in future and not before plausible earliest date | Validity |
| V07 | Install date ≤ last inspection date ≤ assessment date | Validity |
| V08 | Status from controlled list; disposed assets have a disposal date | Consistency |
| V09 | Criticality populated for operational assets | Completeness |
| V10 | Manufacturer/model consistent spelling (normalised variant count) | Consistency |
| V11 | Serial number unique within manufacturer + model | Uniqueness |
| V12 | Numeric attributes within plausible range and unit; zero only where valid | Validity |
| V13 | Location exists in location master | Consistency |
| V14 | Active asset has a maintenance plan or recorded run-to-failure decision | Completeness |
| V15 | Replacement value / useful life populated for financial assets | Completeness |
| V16 | Coordinates within network/site extent (linear and spatial assets) | Validity |
| V17 | Child install date not earlier than parent commissioning (unless relocated) | Validity |
| V18 | Condition grade within scale, with assessment date and method | Validity |

## 8. Asset hierarchy assessment

Check: levels defined and consistent within like classes; orphans and childless parents where children are expected; mixed levels; functional location vs installed equipment logic (swapping an item must not lose position history); failure data attachable at the maintainable-item level. ISO 14224 taxonomy and boundary concepts are a useful reference structure (written for petroleum, petrochemical and natural gas equipment; widely borrowed elsewhere). Metrics: % orphans of child records, depth distribution by class, % maintainable items with failure history.

## 9. Asset information requirements

| Decision / process | Information | Attributes | Quality required | Owner | Captured when | System of record |
|---|---|---|---|---|---|---|

Prioritise information for critical assets, statutory obligations, renewal forecasting, reliability analysis and financial reporting. For handover, specify templates, naming, hierarchy, documents and as-builts in contracts, with validation before acceptance; withhold acceptance where mandatory data fails validation.

## 10. Governance and improvement plans

Minimum governance: data owner (accountable business role), steward (maintains quality), custodian (system); standards (naming, classes, attribute dictionary, controlled lists); change control for creating, changing and retiring assets; scheduled rule runs with thresholds and escalation; issue log.

Improvement plan fields: issue, evidence (IDs), root cause, action, type (**cleanse** one-off / **prevent** at source / **monitor**), assets affected, priority (criticality × decision impact), effort, owner role, target date, measure. Plans that only cleanse degrade again.
