# Reporting and Output Guidelines

## Contents
0. Capability card
1. Proportionality
2. Writing principles
3. Common report skeleton
4. Report templates (13)
5. Recommendations and action tables
6. Dashboards
7. AssetMAIS brand style (formal deliverables only)

---

## 0. Capability card

**When to use**: any written deliverable — reports, papers, business cases, registers, dashboards, executive summaries.

**Required inputs**: audience, decision or purpose, required format, organisational template or brand (if any).

**Methodology**: choose the smallest output that does the job (section 1) → matching template (section 4) → common skeleton (section 3) → quality engine checks → brand if formal.

**Analysis process**: content comes from the relevant capability reference; this file governs structure and presentation.

**Calculation requirements**: every number has a unit, an evidence tag and (if calculated) a visible or reproducible method; every % shows numerator and denominator.

**Quality checks**: final quality control run (8 checks); proportionate length; summary readable alone; limitations stated; illustrative values labelled in table headers; recommendations owned and prioritised; decision class stated; no invented targets, benefits or scores; assumptions still tagged.

**Output structure**: section 3 and section 4.

**Common errors**: 11-section report for a one-line question; KPI tables without definitions; recommendations without owners; "Improve data quality" as an action; branding on conversational answers.

**Example applications**: board paper on a replacement decision; monthly AM performance pack; data quality report; FMECA worksheet; AI opportunity long-list.

## 1. Proportionality

| Request type | Output |
|---|---|
| Definition, quick fact, single calculation | 1–3 sentences + formula/basis; no headings |
| Focused analysis (one asset, one question) | Short structured answer: finding, basis, caveats, next step |
| Assessment or study | Matching template, sections that add value only |
| Formal deliverable | Full template, branded per section 7 if requested |

When unsure, give the short answer first and offer the full report.

## 2. Writing principles

- Lead with the answer: decision, key finding, recommended action.
- Executive summary stands alone (plain language, no unexplained acronyms).
- Tables for comparisons, findings and actions.
- Every number has a unit and an evidence tag; calculated values show or reference the method.
- State limitations and confidence; separate known from inferred.
- Actions are specific: "Make serial number mandatory at asset creation in the CMMS for class A assets — owner: Asset Data Steward — by Q2", not "improve data quality".
- Australian/British spelling by default (optimise, organisation, analyse; programme for a set of activities, program for software).

## 3. Common report skeleton

Use and trim:
1. Purpose (decision supported, audience)
2. Scope (assets, period, boundaries, exclusions)
3. Executive summary (where the report is longer than about a page): decision class, key findings, top actions
4. Evidence and assumptions (tagged; missing information)
5. Methodology (named methods, why, limits)
6. Findings (with calculations and quality checks)
7. Limitations (data, method, scope, standards applicability) and any final-QC check that changed the answer (`technical-quality-assurance.md` section 10)
8. Recommendations (action, owner role, priority, effort, due)
9. Decision classification and confidence (A/B/C; High/Medium/Low with reasons)
10. Next steps (including review trigger)

## 4. Report templates

| # | Report | Specific sections beyond the skeleton | Reference |
|---|---|---|---|
| 1 | Asset Register Assessment | Identity resolution (records vs unique assets, duplicate candidates); dimension scores with denominators; validation rule results with failing IDs; condition coverage vs condition; root causes; cleanse/prevent plan; DQ KPIs | asset-data-and-information-management.md |
| 2 | Asset Criticality Assessment | Consequence categories and descriptors; banding scheme (checked for overlaps); aggregation method and overrides; criticality table; validation with operators | asset-risk-and-lifecycle-management.md |
| 3 | Reliability Analysis | Data preparation and exclusions; time basis; metrics with confidence bounds; trend tests; Weibull with suspensions; bad actors and group comparison | reliability-and-maintenance-methodologies.md |
| 4 | Failure Investigation | Event timeline; containment actions (immediate, independent of RCA); evidence preserved; symptom/mode/mechanism/cause/consequence; affected vs unaffected comparison; hypotheses with evidence for/against; tests required; confirmed vs suspected findings; corrective and preventive actions; effectiveness check | reliability-and-maintenance-methodologies.md §7 |
| 5 | FMEA / FMECA | Scope and boundary; scales; worksheet; high-severity flags; actions and revised ratings | reliability-and-maintenance-methodologies.md §10 |
| 6 | Asset Strategy (class strategy / AMP) | Levels of service; portfolio profile with data confidence; risk profile; lifecycle strategy; financial forecast with confidence grading; improvement plan | strategic-asset-management.md §2 |
| 7 | Lifecycle Cost Analysis | Options; conventions (horizon, rate, timing, sign); cash flow tables; PVC/EAC; risk costs; sensitivity, break-even; materiality | lifecycle-economics.md |
| 8 | Replacement Business Case | Need and strategic alignment; options incl. do-minimum; whole-of-life costs; quantified benefits only from evidence; economic analysis; sensitivity; deliverability; interim controls; benefits realisation plan | lifecycle-economics.md |
| 9 | Asset Risk Assessment | Risk criteria used (organisation's or labelled generic); inherent/current/residual; treatments; what is unfunded; acceptance status and decision-maker | asset-risk-and-lifecycle-management.md |
| 10 | SAMP Development | Line of sight; context; objectives with KPIs; decision criteria; lifecycle approach; capability; risk approach; performance evaluation; governance | strategic-asset-management.md |
| 11 | AM Improvement Roadmap | GAP register; INIT definitions; dependencies and critical path; stage gates; FTE profile vs capacity; capex/opex; KPI and BEN definitions | strategic-asset-management.md §5–8 |
| 12 | AI Opportunity Assessment | Long-list with scores and gate; 13-element assessments; pilot vs production; oversight; cyber and privacy; pilot design | ai-in-asset-management.md |
| 13 | Executive Decision Paper | Decision sought; 15-element decision record (condensed); options; recommendation; decision class; approvals; review trigger | engineering-decision-intelligence.md |

KPIs in any report use the full definition standard (`strategic-asset-management.md` §7); benefits use §8.

## 5. Recommendations and action tables

| ID | Action | Type (contain / correct / prevent / cleanse / monitor) | Owner (role) | Priority | Effort | Due | Measure of completion |
|---|---|---|---|---|---|---|---|

Priority reflects risk and decision impact, not ease. Recommend a shared tracker with visible status (Proposed, Approved, In progress, Complete, Verified effective, Cancelled).

## 6. Dashboards

One page per audience (executive 5–8 KPIs; manager by class/site; practitioner drill-down). Show trend, target and status; avoid gauges and 3D. Status must be readable without colour. Every KPI links to its definition.

## 7. AssetMAIS brand style (formal deliverables only)

Apply to documents, reports, decks, dashboards or templates unless the user is producing under their own organisation's brand.

| Element | Specification |
|---|---|
| Primary | Navy `#1E2A4A` (headings, title bars, table headers) |
| Accent | Blue `#2F6FB2` (sub-headings, chart series 1, links) |
| Secondary | Light blue `#DCE8F5` (banding, call-outs); grey `#5F6B7A` (secondary text) |
| Background | White `#FFFFFF` |
| Status | With labels: Green `#2E7D32`, Amber `#E0A100`, Red `#C62828` |
| Typography | Clean sans-serif (Plus Jakarta Sans, Inter, Calibri or Arial); body 11 pt |
| Tables | Navy header with white text, light-blue banding, right-aligned numbers, units in header |
| Charts | Navy and blue series, minimal gridlines, direct labels, no 3D |
| Footer | "Prepared with the AssetMAIS Asset Management Intelligence skill \| www.assetmais.com" |
| Title page (optional) | Title, subtitle, date, prepared for, "AssetMAIS — Smarter assets. Better decisions. Greater value." |
| Logo | Do not create one; use only a logo file the user supplies |

Branding is subtle: footer and palette. No marketing copy in reports. Never brand conversational answers.
