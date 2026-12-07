# Example: Asset Register Assessment

Shows identity resolution before statistics, separate data quality dimensions with explicit denominators, distinct missing-value categories, condition data coverage kept separate from physical condition, and traceable defect evidence. Fictional data; the 14-record extract ships as `tests/data/register_example.csv` and every figure below is checked by `test_example_register_assessment`.

## User request

"Attached is a pump station register extract (3 stations). We want to use it for the renewal forecast and a criticality refresh. How good is it?"

## Clarification Claude made
One question: which fields are mandatory, and for which classes? Answer [FACT]: install date and criticality for all assets; serial number and rated power for pumps and motors only (not valves). Assessment date 2 December 2026. Condition grade scale 1–5, 5 = worst; "poor" = 4 or 5 [FACT].

## Response (abridged)

### 1. Summary
The extract holds **14 records describing 12 asset IDs** — and possibly 11 physical assets, because two IDs share a manufacturer serial number. Field completeness ranges from 75.0% (install date) to 100% (rated power), but validity defects (an invalid criticality code, a future install date, a zero power rating) and one conflicting install date mean the forecast-critical fields are not yet reliable. Condition data exist for 9 of 12 assets (75.0%); 2 of the 9 assessed assets are in poor condition. The 3 unassessed assets are of **unknown** condition, not poor. Decision class: **B — conditional**. Use the register for the forecast only after the 8 listed defects are resolved or explicitly assumed, and present age-based results as ranges.

### 2. Identity resolution [CALC]

| Measure | Value | Basis |
|---|---|---|
| Register records | 14 | Rows in extract |
| Distinct asset IDs | 12 | |
| Surplus records | 2 | 14 − 12 |
| Exact duplicate records | 1 | PS1-P02 appears twice with identical values |
| Conflicting ID groups | 1 | PS2-P01: two records with install dates 2015-02-02 and 2016-02-02 |
| Cross-ID duplicate candidates | 1 pair | PS3-P01 and PS3-P09: same manufacturer (Xylem) and serial SN-3001 |
| Unique physical assets | **11 to 12** | Derived from the data (no count supplied): 12 if PS3-P09 is a legitimate separate asset; 11 if it duplicates PS3-P01 |
| ID uniqueness | 85.7% | 12 distinct IDs / 14 records |
| Asset uniqueness | 78.6% to 85.7% | 11 or 12 unique assets / 14 records; the cross-ID candidate is invisible to ID uniqueness |

Nothing has been merged or deleted. PS3-P09's description ("Duty pump 1 (new)") suggests a replacement recorded as a new asset without retiring the old record, or a functional-location/equipment mix-up — the data owner should check the site record.

### 3. Data quality by field (asset level: unique assets; denominators shown) [CALC]

| Field | Applicable assets | Completeness | Validity (of populated) | Consistency (of populated) | Missing breakdown |
|---|---|---|---|---|---|
| install_date | 12 | 75.0% (9/12) | 88.9% (8/9) | 88.9% (8/9) | blank 1, placeholder 1, unknown 1 |
| criticality | 12 | 91.7% (11/12) | 90.9% (10/11) | 100% (11/11) | blank 1 |
| serial_number | 9 (pumps, motors) | 88.9% (8/9) | 100% (8/8) | 100% (8/8) | N/A not permitted 1 |
| rated_kw | 9 (pumps, motors) | 100% (9/9) | 88.9% (8/9) | 100% (9/9) | none |

Overall cell completeness (cell-weighted across the four mandatory fields): **88.1% (37/42)**. Valves are excluded from the serial and power denominators because those fields do not apply to them; an "N/A" on a motor's serial number is counted as missing, not as complete.

Record-level completeness is a diagnostic only: install date is 10/14 records (71.4%) against 9/12 assets (75.0%), because the PS1-P02 placeholder is counted twice as missing and the PS2-P01 conflict twice as populated at record level.

Accuracy: **not measured** — it needs an independent field or document verification sample (conflicting PS2-P01 first). Timeliness: **not assessed** — the extract has no last-verified field.

### 4. Defect evidence (traceable)

| # | Asset | Field | Category | Note |
|---|---|---|---|---|
| D1 | PS1-P02 | install_date | Placeholder (1900-01-01) | Probable migration filler |
| D2 | PS2-P01 | install_date | Conflict (2015 vs 2016) | Duplicate records disagree |
| D3 | PS2-P02 | install_date | Blank | |
| D4 | PS2-V01 | install_date | Unknown (declared) | Research from project records |
| D5 | PS3-V01 | install_date | Invalid (2029-01-01, after assessment date) | Likely keying error |
| D6 | PS2-M01 | criticality | Invalid ("Z") | Not in controlled list A/B/C |
| D7 | PS3-V01 | criticality | Blank | |
| D8 | PS3-M01 | serial_number | N/A not permitted | Serial applies to motors |
| D9 | PS1-M01 | rated_kw | Zero not valid | 0 kW is not a physical rating |
| D10 | PS1-P02 | (record) | Exact duplicate | Retire one record |
| D11 | PS3-P01 / PS3-P09 | (identity) | Cross-ID candidate | Owner review |

### 5. Condition data versus condition [CALC]

| Measure | Value | Denominator |
|---|---|---|
| Condition data coverage | 75.0% (9/12) | Unique assets |
| Poor condition (grade 4–5) | 22.2% (2/9): PS1-P02, PS3-M01 | **Assessed** assets |
| Unassessed | 3: PS1-M01, PS2-P01 ("unknown"), PS2-V01 (blank) | Condition **UNKNOWN** |

Computed over records instead of unique assets, coverage would be 71.4% (10/14) — a different and wrong figure, because the duplicate PS1-P02 record is counted twice and the conflicting PS2-P01 pair is counted twice. [JUDGEMENT] The assessed assets were not selected randomly, so 22.2% should not be extrapolated to the whole population.

### 6. Root causes (hypotheses to confirm) [JUDGEMENT]
- Placeholder date and duplicate record patterns are consistent with a past system migration.
- PS3-P09 suggests equipment replacement is recorded by creating a new asset rather than updating the functional location.
- No list or range validation at entry (criticality "Z", 0 kW, future date).

### 7. Actions

| ID | Action | Type | Owner (role) | Priority |
|---|---|---|---|---|
| A1 | Resolve D1–D5 from commissioning records and drawings | Cleanse | Asset Data Steward | High |
| A2 | Decide PS3-P01/P09 and PS1-P02 duplicates; retire surplus records | Cleanse | Asset Data Owner | High |
| A3 | Enforce controlled lists, date and numeric ranges at entry | Prevent | CMMS Administrator | High |
| A4 | Separate functional locations from installed equipment for pump positions | Prevent | Asset Information Lead | Medium |
| A5 | Field-verify a stratified sample to measure accuracy | Measure | Asset Data Steward | Medium |
| A6 | Inspect the 3 unassessed assets before the forecast | Cleanse | Maintenance Planner | Medium |

KPI-01 (mandatory field completeness) and KPI-02 (validity) would be defined with the full KPI standard (formula, numerator, denominator, baseline 88.1% cell completeness at 2 Dec 2026, target set by the Asset Information Lead, monthly).

## Why this is a good answer
- Counted assets, not records; reported the unique-asset count as a range while a duplicate candidate is unresolved.
- Reported completeness, validity, consistency and uniqueness separately, each with its denominator.
- Kept blank, placeholder, unknown, N/A and zero distinct, and excluded non-applicable fields from denominators.
- Did not treat missing condition data as poor condition; did not score accuracy without a sample.
- Every defect is traceable to an asset ID.
