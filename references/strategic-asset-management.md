# Strategic Asset Management

Standards register and core concepts: `asset-management-framework.md`.

## Contents
0. Capability card
1. Line of sight
2. Policy, objectives, SAMP, AMPs and asset class strategies (incl. alignment with financial plans)
3. Asset management system governance
4. Capability and maturity assessment
5. Identifier scheme
6. Improvement programmes: initiatives, dependencies, stage gates, resources
7. KPI definition standard (leading and lagging, maintenance effectiveness, data quality, investment prioritisation)
8. Benefits realisation
9. Performance evaluation and continual improvement
10. Common weaknesses to challenge

---

## 0. Capability card

**When to use**: AM policy, SAMP, AM objectives, AMPs, asset class strategies, governance design, maturity or gap assessments, improvement roadmaps and programmes, KPI frameworks, benefits realisation plans.

**Required inputs**: organisational objectives and strategy; existing AM documents (policy, SAMP, AMPs, risk framework, KPI pack, management review records); scope of the AM system; regulatory context; resource and funding constraints; the maturity framework the organisation uses, if any.

**Methodology**: line of sight → evidence-based gap assessment (gaps verified, not assumed) → objectives and measures → programme of initiatives with owners, dependencies, stage gates, resources and funding → KPI and benefit definitions → governance and review cycle.

**Analysis process**: sections 1–9.

**Calculation requirements**: `validate_identifiers`, `validate_kpi`, `kpi_set_check`, `validate_benefit`, `benefits_overlap_check`, `prioritise_investments`, `alignment_check`, `schedule` (dependency order, critical path), `fte_profile` and `over_allocation`.

**Quality checks**: GAP / INIT / SG / KPI identifiers distinct; every initiative traces to a gap and an objective; dependencies acyclic and dates consistent; resource peaks compared with capacity (or capacity stated as unknown and estimated at a gate); deliverables have use-based acceptance criteria; every KPI has all fields including leading/lagging type; each objective has leading and lagging measures; compliance KPIs paired with effectiveness KPIs; AMP forecasts and financial plans compared on the same price basis and horizon; benefits have baselines, owners and attribution, with no double counting; no invented maturity scores or financial benefits.

**Output structure**: SAMP Development and Asset Management Improvement Roadmap templates in `reporting-and-output-guidelines.md`.

**Common errors**: "G1" used both for a gap and a gate; initiatives with no dependencies listed; KPIs without denominators; benefits stated as dollar savings with no baseline; maturity scored from a prompt; uniform level-4 targets.

**Example applications**: 12-month SAMP programme for a distribution network; rolling stock fleet asset class strategy; council AM improvement roadmap after an audit; hospital estates AM system set-up. Worked example: `examples/strategic-improvement-programme-example.md`.

## 1. Line of sight

```
Organisational objectives / strategic plan
  → AM policy (principles and commitments)
    → AM objectives (measurable)
      → SAMP (how the AM system delivers the objectives; decision criteria)
        → Asset class strategies and AMPs (per class / system)
          → Work programmes (maintenance, renewals, capital, data)
            → Work orders, inspections, data capture
              → KPIs → management review → back to objectives
```

Test each link: can each AM objective be traced to an organisational objective? Does each AMP activity trace to an objective or a risk? Are KPIs measuring outcomes or only activity? Record each link as evidenced, partly evidenced, or evidence required.

## 2. Documents and their purpose

| Document | Purpose | Key content |
|---|---|---|
| **AM policy** | Principles and commitments; mandate from top management | Alignment to organisational objectives; commitment to meet requirements and continual improvement; decision-making principles; short, approved, communicated |
| **AM objectives** | Measurable results the AM system must achieve | Outcome-based; each with a KPI, baseline, target set by the organisation, owner, date |
| **SAMP** | How organisational objectives convert into AM objectives, the approach to AMPs, and the role of the AM system | Context and stakeholders; line of sight; objectives; scope and portfolio overview; decision-making criteria (risk, cost, performance trade-offs); lifecycle approach; capability, resources, information and systems; risk and opportunity approach; performance evaluation; governance and review |
| **Asset class strategy** | Long-term approach for one class | Levels of service; demand; condition and risk profile; lifecycle strategy (acquire, operate, maintain, renew, dispose); technology and obsolescence; data needs |
| **AMP** | Activities, resources and timescales for a class, system or portfolio | Portfolio description (quantity, age, condition with coverage stated, criticality, value); performance vs requirements; risk profile; lifecycle programme; 10+ year financial forecast (opex/capex) with confidence grading; improvement plan; responsibilities |

AMP weaknesses: forecasts not derived from condition or risk; no confidence grading; no link to the SAMP; renewals based on age alone.

### 2.1 Alignment between SAMP, AMPs, operational plans and financial plans

Test each link with evidence, not by document existence:

| Link | Test | Evidence |
|---|---|---|
| Organisational objectives → AM objectives | Each AM objective traces to an organisational objective | SAMP traceability table |
| SAMP → AMPs | Each AMP applies the SAMP decision criteria (risk, cost, performance trade-offs) | AMP method section; prioritisation records |
| AMPs → operational plans | Annual works and maintenance plans derive from AMP activities | Work programme traced to AMP line items |
| AMPs → financial plans | AMP forecasts reach Finance **before** the budget cycle; same **price basis** (real or nominal, base year), same **horizon**, same cost categories (`alignment_check()`) | Long-term financial plan; budget papers |
| Funding gap | Forecast need minus approved funding, by year, with the risk of the gap | Gap analysis; decision record of the authorised decision-maker |
| Delivery → review | Performance and management review feed back into the SAMP | Management review minutes |

A funding gap does not disappear when the budget is set; it becomes residual risk that the authorised decision-maker must explicitly accept or reject.

## 3. Governance

- Roles: accountable executive (sponsor), AM system owner, asset class owners, data owners, engineering authority, finance partner.
- Forums: AM steering committee (strategy, investment priorities), management review (performance of the AM system), engineering change and risk forums.
- Decision rights: who approves objectives, SAMP, AMPs, investment plans, risk acceptance (delegations).
- Review cycle: annual SAMP/AMP review; event-driven review after major incidents, regulatory change or strategy change.

## 4. Capability and maturity

- No single mandated maturity scale exists. Common frameworks include the IAM Self-Assessment Methodology (aligned to the IAM Anatomy subjects) and sector models. Use the organisation's framework where one exists.
- **Do not assign maturity scores without documentary evidence.** From a prompt alone, describe likely gaps as [ASSUMPTION] with the evidence that would confirm them.
- Generic 0–5 scale when no framework exists (state that it is generic): 0 Absent, 1 Aware, 2 Developing, 3 Competent (systematic, documented, consistently applied), 4 Optimising, 5 Excellent.
- Method: choose subjects → record evidence seen [FACT] → score [JUDGEMENT] with the evidence for each score → record what would lift it one level → set targets by business need (often 3 for most subjects, higher where risk or value warrants) → prioritise by gap × importance.
- Capability includes people and competence (ISO 55012:2024 gives guidance on people involvement and competence).

## 5. Identifier scheme

Use distinct namespaces; never reuse an identifier across types.

| Type | Format | Example |
|---|---|---|
| Organisational gap | GAP-nn | GAP-01 |
| Initiative | INIT-nn | INIT-03 |
| Programme stage gate | SGn | SG0 (initiation), SG1, SG2… |
| Performance measure | KPI-nn | KPI-02 |
| Benefit | BEN-nn | BEN-01 |
| Programme risk | RISK-nn | RISK-04 |

Every INIT lists the GAP(s) it closes and the objective(s) it serves; every KPI or BEN lists the INIT(s) and objective it evidences. Check with `validate_identifiers()`.

## 6. Improvement programmes

Each initiative is defined with:

| Field | Content |
|---|---|
| ID and title | INIT-nn |
| Gaps closed / objectives served | GAP-nn; AM objective |
| Initiative owner | Role delivering it |
| Executive sponsor | Role accountable for outcomes |
| Scope | In / out |
| Deliverables | Tangible outputs with acceptance criteria |
| Dependencies | Predecessor INITs (finish-to-start unless stated), external dependencies (systems, funding, regulator) |
| Milestones | Dated, linked to stage gates |
| Required FTE | Internal effort by role and month (state basis: [ESTIMATE] unless supplied) |
| External support | Consultancy, vendor, contractor effort |
| Capex and opex | By year, with basis; [ESTIMATE] or user-supplied — never invented as fact |
| Benefits | BEN-nn references |
| Risks | RISK-nn with owners and treatments |
| Acceptance criteria | How completion and quality are judged at the stage gate |

**Stage gates** (SGn) are programme decision points: SG0 initiation (mandate, sponsor, scope), SG1 baseline and plan approved, SG2 design/pilot complete, SG3 implementation complete, SG4 benefits review. Each gate has entry criteria, deliverables reviewed, and the decision-maker.

**Scheduling and resources**: compute earliest start/finish from dependencies (`schedule()`), identify the critical path, derive the monthly FTE profile (`fte_profile()`) and compare with available capacity (`over_allocation()`). Where demand exceeds capacity, re-sequence non-critical initiatives, add external support, or extend the programme — and show the effect on milestones. Funding: show capex/opex by financial year and the approval route.

Horizons for roadmaps: 0–3 months (governance, quick wins, high-leverage data fixes), 3–12 months (process and system change, pilots, capability), 12+ months (embedding, integration, optimisation).

**Practical implementation rules:**
- **Measure first, then commit.** Where no baseline, budget or capacity is supplied, the first gate funds the baseline and the business case; multi-year funding follows that gate. Do not invent durations or FTE as facts: label phasing [JUDGEMENT] and re-plan at the gate.
- **Use-based acceptance criteria** prevent "shelfware": e.g. "strategies applied in the CMMS for critical assets" rather than "strategy document approved"; "AMP forecasts used in the 2028 budget submission" rather than "AMP template issued".
- **Critical path through data and criticality.** Maintenance strategy, lifecycle planning and reporting depend on the register standard and the criticality method; sequence them accordingly.
- **Capacity check.** Compare peak internal FTE demand with available capacity (`fte_profile`, `over_allocation`); where capacity is unknown, make it an entry criterion of the first funding gate.
- **First 90 days**: mandate and accountable roles; governance bodies running; document and systems inventory; baseline (maturity, data quality, KPIs, benefits); resource and cost estimate; rated risk register; funding gate submission.
- **Gate entry criteria** are stated in advance; a gate is deferred, not passed, when they are not met.

## 7. KPI definition standard

Every KPI is defined with all of the following (`validate_kpi()`):

| Field | Content |
|---|---|
| ID | KPI-nn |
| Name | |
| Definition | Plain-language meaning and purpose (objective measured) |
| Formula | Numerator / denominator (× 100 for %) |
| Numerator | Exact population counted |
| Denominator | Exact population; e.g. PM work orders **due** in the period, not raised |
| Unit | %, h, count, $… |
| Baseline | Measured value and date, or "to be measured by [date]" |
| Target | Set by the organisation; state "to be set by [role]" if not supplied |
| Data source | System and field |
| Accountable owner | Role |
| Reporting frequency | |
| Exclusions | What is excluded and why |
| Limitations | Known biases, data quality caveats, gaming risks |
| Indicator type | Leading or lagging (v2.1) |

Balance leading and lagging indicators (`kpi_set_check()` checks every objective has both):

### 7.1 Leading and lagging indicators

| Type | Measures | Examples | Caution |
|---|---|---|---|
| **Leading** | Whether the activities and capabilities that should produce results are in place | PM compliance; criticality coverage; risk-based strategy coverage; data quality; condition data coverage; inspections completed; AMP coverage; training completion | Shows effort, not outcome; easy to game |
| **Lagging** | Whether outcomes were achieved | Service-affecting failures per unit of exposure; availability; repeat failures; unplanned downtime; maintenance cost per unit of output; safety and environmental events | Responds slowly (often one or more planning cycles); needs exposure normalisation |

Every AM objective has at least one of each. Classify each KPI in its `indicator_type` field.

### 7.2 Maintenance effectiveness, not just compliance

PM compliance shows the work was done, not that it worked. Pair it with effectiveness measures:

| Measure | Formula (numerator / denominator) | Notes |
|---|---|---|
| Repeat failure rate | Failures recurring on the same asset and mode within N days of a repair / failures | State N; separates fix quality from failure rate |
| Failure rate on strategy-reviewed assets | Failures / operating exposure, before vs after the strategy change | Normalise by exposure; allow a lag |
| PM effectiveness | Defects found by PM and corrected before functional failure / (those + functional failures on the same modes) | Needs failure-mode coding on PM findings |
| Corrective work from PM | Corrective work orders raised from PM or inspection findings / all corrective work orders | Rising share usually means earlier detection |
| Unplanned downtime on critical assets | Unplanned downtime hours / required operating hours | Use MDT, not MTTR |
| No-fault-found rate | Fault reports closed with no fault found / fault reports | High rates point to intermittent faults or reporting problems |

### 7.2A Risk-based strategy coverage (v2.1.1)

A strategy counts as **risk-based** only when all three are evidenced for the asset (or its class, where the class analysis demonstrably applies):

1. **Criticality assessment** — reference to the assessment and its date, under the organisation's criticality method.
2. **Failure-mode analysis** — reference and method (FMEA, FMECA, RCM or equivalent) covering the asset's dominant failure modes.
3. **Documented review** — date and reviewer, within the review period the organisation sets (a required input, not a default).

| Field | Content |
|---|---|
| Formula | critical assets with an evidenced risk-based strategy / critical assets in scope × 100 |
| Numerator | Unique critical assets meeting all three evidence criteria at the reporting date |
| Denominator | Unique critical assets in scope — assets with no strategy record stay in the denominator |
| Exclusions | Strategies with a task list but no traceable failure-mode analysis; reviews older than the set period; criticality not assessed under the current method |
| Indicator type | Leading (capability) — pair with an effectiveness KPI from 7.2 |
| Limitations | Shows strategies are evidenced, not that they work; class-level analyses must be checked for applicability to each asset |

Compute with `risk_based_strategy_coverage()`; it reports each excluded asset with its reason.

### 7.3 Asset data quality KPIs

| KPI | Numerator / denominator | Level |
|---|---|---|
| Critical-asset completeness | Critical unique assets with all applicable mandatory fields populated and valid / critical unique assets for which the fields apply | Asset |
| Validity pass rate | Populated values passing validation rules / populated values | Asset |
| Asset uniqueness | Unique physical assets / register records (report ID uniqueness separately) | Record |
| Duplicate resolution | Candidates resolved (confirmed or rejected) / candidates raised | Count |
| Unresolved candidate age (v2.1.1) | median(reporting date − flag date) over candidates unresolved at the reporting date | Count (stock) |
| Duplicate resolution time (v2.1.1) | median(decision date − flag date) over candidates resolved in the period | Count (flow) |
| Verified accuracy | Values found correct / values checked in an independent verification sample (with confidence interval) | Sample |
| Condition data coverage | Assets in scope with a valid, dated grade / unique assets in scope | Asset |
| Handover data acceptance | New assets accepted with data passing validation / new assets handed over | Asset |

Do not quote industry targets as facts; external benchmarks need a named source and a comparability caveat.

### 7.4 Risk-based investment prioritisation

1. **Mandatory items first**: safety and regulatory obligations are funded first and are not ranked against discretionary work. If they exceed the budget, that is itself a decision for the executive.
2. **Common risk basis**: monetised risk reduction (expected failures × consequence, using the organisation's approved valuation methods) or the corporate risk matrix positions — one basis for all candidates, stated.
3. **Rank discretionary items** by risk reduction per dollar (or risk band, then cost, where risk cannot be monetised), with lifecycle cost per `lifecycle-economics.md`.
4. **Show the funding line** and the **unfunded residual risk** below it: that is what the authorised decision-maker must explicitly accept or reject (`prioritise_investments()`).
5. **Test robustness**: does the funded set change under plausible changes to consequence values or likelihoods?

## 8. Benefits realisation

Each benefit (BEN-nn) is defined with (`validate_benefit()`): description; linked INIT and objective; **baseline** (measured, with date); **target benefit**; **measurement method** (formula, data source, attribution approach); **classification** (financial-cashable, financial-non-cashable, non-financial); **benefit owner** (usually an operational role, not the initiative owner); **validation process** (who confirms, against what evidence); **realisation date**. Never insert financial benefit figures that the user has not supplied or that cannot be calculated from their data; give the formula and inputs required instead. Track dis-benefits too.

**Benefits governance:**
- **Attribution**: state how the benefit is separated from other initiatives and external factors (control group, before/after with adjustment, contribution share agreed with Finance).
- **No double counting**: two benefits cannot claim the same measure (`benefits_overlap_check()`); map each measure to one benefit.
- **Non-cashable is not cashable**: capacity released is reported as a saving only when a decision to redeploy or remove it is recorded.
- **Portfolio changes**: adjust baselines for assets added or disposed of and for changes in exposure.
- **Validation and cadence**: benefit owner reports; Finance validates against the baseline; the steering committee accepts at a stage gate. A benefit is "realised" only after validation.

## 9. Performance evaluation and continual improvement

Monitoring and measurement plan (KPIs, audits, condition and performance reviews); internal audit of the AM system; management review inputs and outputs; nonconformity and corrective action; improvement register (ID, source, issue, root cause, action, owner, priority, due, status, evidence of closure, benefit measure; statuses Proposed → Approved → In progress → Complete → Verified effective / Cancelled).

## 10. Common weaknesses to challenge

Objectives that are activities ("implement CMMS") rather than outcomes; KPIs without definitions, denominators or owners; criticality never refreshed; renewal forecasts from book life; asset information treated as an IT problem; SAMP written for compliance not decisions; uniform high maturity targets; programmes with no resource plan; benefits with no baseline.
