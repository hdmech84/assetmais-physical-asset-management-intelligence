# Example: Strategic Asset Management Improvement Programme

Shows distinct identifiers (GAP / INIT / SG / KPI / BEN), gaps that are verified rather than assumed, explicit dependencies with a critical path, an FTE profile checked against capacity, complete KPI definitions and a benefits realisation framework without invented figures. Fictional organisation; schedule, resource and KPI checks are reproduced by `test_example_strategic_programme`.

## User request

"We're a regional water utility. Our internal audit reviewed our AM policy, our three asset class plans, the KPI pack and last year's management review minutes. Findings attached. Build a 13–15 month improvement programme to get us to an ISO 55001-aligned SAMP. We have about 2.5 internal FTE available."

## Response (abridged)

### 1. Gaps (from the audit evidence supplied) [FACT unless tagged]

| ID | Gap | Evidence | Objective affected |
|---|---|---|---|
| GAP-01 | No documented AM objectives linking corporate objectives to class plans | Audit finding 1; policy and plans reviewed | All |
| GAP-02 | No asset data ownership or governance; register quality not measured | Audit finding 3 | Reliable service; affordable service |
| GAP-03 | Criticality last assessed 2017; method not documented | Audit finding 4 | Safe and reliable service |
| GAP-04 | KPIs report activity, not AM objectives; no definitions | KPI pack reviewed; audit finding 5 | All |

These are gaps against the evidence reviewed; this is an indicative alignment assessment, not a conformance finding. No maturity scores are assigned: the audit did not use a maturity model.

### 2. Initiatives

| ID | Initiative | Closes | Owner | Sponsor | Duration | Internal FTE | Depends on | Key deliverable / acceptance criterion |
|---|---|---|---|---|---|---|---|---|
| INIT-01 | Asset data governance set-up | GAP-02 | Asset Information Lead | GM Assets | 3 months | 1.5 | — | Data owners appointed; DQ baseline report accepted by GM Assets |
| INIT-02 | Criticality refresh | GAP-03 | Reliability Engineer | GM Assets | 4 months | 1.0 (see section 4) | INIT-01 | Documented method; criticality for 100% of operational assets, validated with operators |
| INIT-03 | AM objectives and SAMP drafting | GAP-01 | AM System Owner | CEO | 6 months | 2.0 | INIT-01 | SAMP endorsed at SG3 |
| INIT-04 | Restructure class plans to objectives and risk | GAP-01, GAP-03 | Asset Class Owners | GM Assets | 4 months | 1.5 | INIT-02, INIT-03 | Three class plans traceable to AM objectives and criticality |
| INIT-05 | Objective-level KPI reporting | GAP-04 | Performance Analyst | GM Assets | 3 months | 0.5 | INIT-03 | KPI-01–03 reported with full definitions for two consecutive months |

External support, capex and opex: [UNKNOWN] — to be estimated by the AM System Owner for the SG1 business case; none are assumed here.

### 3. Schedule [CALC] (finish-to-start dependencies; months from programme start)

| Initiative | Start | Finish | Float |
|---|---|---|---|
| INIT-01 | 0 | 3 | 0 (critical) |
| INIT-02 | 3 | 7 | 2 months |
| INIT-03 | 3 | 9 | 0 (critical) |
| INIT-04 | 9 | 13 | 0 (critical) |
| INIT-05 | 9 | 12 | 1 month |

Programme duration **13 months**; critical path **INIT-01 → INIT-03 → INIT-04**.

### 4. Resources [CALC]

Internal FTE demand by month with INIT-02 fully internal: months 1–3: 1.5; months 4–7: **3.0**; months 8–12: 2.0; month 13: 1.5. Capacity is 2.5 FTE [FACT], so months 4–7 are **over-allocated by 0.5 FTE**. Shifting INIT-02 within its float does not help (it overlaps INIT-03 wherever it sits). Options: (a) external support of 0.5 FTE for INIT-02 (internal demand then peaks at 2.5 — within capacity); (b) extend the programme by delaying INIT-02 past month 9, which delays INIT-04 and the programme end. Recommended: (a), subject to funding at SG1.

### 5. Stage gates

| Gate | When | Entry criteria | Decision-maker |
|---|---|---|---|
| SG0 | Month 0 | Mandate, sponsor, scope agreed | CEO |
| SG1 | Month 1 | Baseline (DQ, KPI) and resourced plan; external support funded | GM Assets |
| SG2 | Month 7 | Criticality refresh complete; draft AM objectives | AM Steering Committee |
| SG3 | Month 9 | SAMP endorsed | Executive Leadership Team |
| SG4 | Month 13 | Class plans updated; KPI reporting live; benefits review scheduled | AM Steering Committee |

### 6. KPI definitions

| Field | KPI-01 | KPI-02 | KPI-03 | KPI-04 |
|---|---|---|---|---|
| Name | AM objectives with approved measures | PM compliance | Condition data coverage (critical assets) | Repeat failure rate (criticality A) |
| Definition | Share of AM objectives that have an approved KPI, baseline and target | Share of preventive maintenance work orders due in the period that were completed within tolerance | Share of criticality A assets with a valid condition grade assessed in the last 5 years | Share of failures on criticality A assets that recur on the same asset and failure mode within 90 days of repair (effectiveness pair for KPI-02) |
| Formula | objectives with approved measure / AM objectives × 100 | PM WOs completed within tolerance / PM WOs due in period × 100 | A-assets with valid grade ≤ 5 years old / A-assets in register × 100 | repeat failures / failures on A-assets × 100 |
| Numerator | AM objectives with an approved KPI, baseline and target | PM WOs due in the period and completed within ±7 days of due date | Unique criticality A assets with grade 1–5 dated within 5 years | Failures on A-assets with a prior failure of the same mode on the same asset within 90 days |
| Denominator | AM objectives approved in the SAMP | PM WOs due in the period (not raised or scheduled) | Unique operational criticality A assets | Failures on criticality A assets in the period |
| Unit | % | % | % | % |
| Indicator type | Leading | Leading | Leading | Lagging |
| Baseline | 0% (no objectives documented, audit 2026) | 90.5% (172 of 190, last quarter) | To be measured by end of INIT-01 | To be measured (needs failure-mode coding) |
| Target | 100% by SG3 | To be set by Maintenance Manager | To be set by Asset Information Lead | To be set by Maintenance Manager |
| Data source | SAMP register | CMMS work order table | Asset register (condition fields) | CMMS failure records |
| Accountable owner | AM System Owner | Maintenance Manager | Asset Information Lead | Reliability Engineer |
| Reporting frequency | Quarterly | Monthly | Quarterly | Quarterly |
| Exclusions | Draft objectives not yet approved | WOs cancelled with documented reason | Assets in disposal status | Failures from external damage |
| Limitations | Measures existence, not quality, of measures | Tolerance window choice affects value; does not measure PM effectiveness (see KPI-04) | Age of grade is a proxy for currency; desktop grades must be flagged | Small counts: report counts beside the % |

### 7. Benefits realisation

| Field | BEN-01 |
|---|---|
| Description | Fewer reactive maintenance hours on critical assets after class plans are restructured around criticality |
| Linked initiative / objective | INIT-02, INIT-04; reliable service |
| Baseline | Reactive hours on criticality A assets, 12 months before INIT-04 — to be measured [UNKNOWN] |
| Target benefit | To be set by the benefit owner after the baseline is measured |
| Measurement method | Reactive hours on A assets per 1,000 operating hours, 12 months after INIT-04 vs baseline; adjust for asset additions |
| Classification | Financial — non-cashable (capacity released) |
| Benefit owner | Maintenance Manager |
| Validation | Finance partner and AM Steering Committee review at SG4 + 12 months |
| Realisation date | 12 months after INIT-04 completes |

No dollar value is stated: none can be calculated until the baseline exists.

## Why this is a good answer
- Gaps rest on supplied audit evidence; no maturity scores invented.
- GAP, INIT, SG, KPI and BEN identifiers never overlap.
- Dependencies produce a critical path; the FTE profile exposed an over-allocation and the response to it.
- Every KPI has all fields, including numerator, denominator, exclusions and limitations; the benefit has a baseline method and owner but no invented value.
