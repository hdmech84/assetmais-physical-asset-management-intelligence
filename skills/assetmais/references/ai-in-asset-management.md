# AI in Physical Asset Management

## Contents
0. Capability card
1. Principles
2. Application catalogue
3. The 13-element AI opportunity assessment
4. Data readiness assessment
5. Prioritisation and the data-readiness gate
6. Pilot versus production
7. Benefits without invention
8. Pilot (proof of concept) design
9. Implementation roadmap
10. Governance, human oversight, cybersecurity and privacy
11. Common failure modes

---

## 0. Capability card

**When to use**: "where should we use AI?", assessing a vendor proposal, predictive maintenance feasibility, document or register automation, computer vision inspection, AI agents for asset workflows, AI governance.

**Required inputs**: business problem and current process (volumes, cycle times, systems); data sources, history length, labels; integration landscape (CMMS/EAM, GIS, historian, document systems); security and privacy constraints; organisational readiness (sponsor, users, change capacity).

**Methodology**: problem first → current process baseline → data readiness → technique proportionate to data → 13-element assessment → prioritisation with data gate → pilot design with success criteria → production pathway with oversight.

**Analysis process**: sections 3–9.

**Calculation requirements**: `ai_priority()` (weighted score plus data-readiness gate and labelled-event check); benefit formulas with user inputs only.

**Quality checks**: no predictive model recommended where data quantity, quality or operating context is inadequate; pilots not described as production-ready; human review for safety-critical and high-consequence decisions; cyber and privacy addressed; success measures defined before the pilot; no invented accuracy or savings.

**Output structure**: AI Opportunity Assessment template in `reporting-and-output-guidelines.md`.

**Common errors**: starting with remaining-useful-life prediction on six failures; weighted scores letting high value override poor data; vendor accuracy claims treated as results; no integration path; agent autonomy over register changes without approval steps.

**Example applications**: document AI for handover data; work order text classification; vibration anomaly detection on critical pumps; computer vision for track or pole inspection; an agent that audits a register and drafts corrections for approval. Worked example: `examples/ai-opportunity-assessment-example.md`.

## 1. Principles

- Start from the business problem and the decision being improved, not the technology.
- AI value depends on trusted data. Early value in AM usually comes from information work (capture, extraction, validation) before advanced prediction.
- Prefer the simplest approach that works: rules and statistics → classical ML → deep learning; a single assistant before multi-agent systems.
- A human remains accountable for engineering and safety decisions.
- Maturity labels are qualitative screening labels — **Established in defined applications**, **Emerging**, **Experimental** — not guarantees; state sector, asset class and operating context, and verify with current deployment evidence.

## 2. Application catalogue

| Area | AI application | Technique | Indicative maturity | Data needed |
|---|---|---|---|---|
| Asset information extraction | Read nameplates and photos into register attributes | Computer vision, OCR, LLM extraction | Established / context-dependent | Photos, attribute template, class list |
| Document intelligence | Extract data from O&M manuals, datasheets, drawings, inspection forms | Document AI, LLM extraction with validation | Emerging | Documents, AIR template |
| Register validation | Rule checks, anomaly and duplicate detection, standardising free text | Rules, fuzzy matching, LLM classification | Established for rules; context-dependent for AI classification | Register extracts |
| Work order classification | Free text → failure mode / cause codes; bad actors | NLP / LLM classification | Emerging | WO history with text, code lists |
| Condition monitoring | Anomaly detection on vibration, temperature, current, pressure | Statistical / ML anomaly detection | Established in defined rotating-equipment applications | Sensor time series; events for validation |
| Predictive maintenance | Remaining useful life estimation | Survival / ML models | Emerging; needs sufficient failure history in comparable context | Sensor + labelled failure history |
| Computer vision inspection | Defects in images (corrosion, cracks, vegetation, track, overhead lines) | CV detection/segmentation | Established for selected defects in controlled conditions | Labelled images |
| Failure pattern detection | Clusters, recurring modes, common-cause signals | Statistics, ML, LLM-assisted review | Emerging | Coded failure data |
| Maintenance planning | Scheduling, work bundling, access windows | Optimisation, heuristics | Established in defined problems | WOs, resources, constraints |
| Lifecycle optimisation | Deterioration modelling, renewal scenario optimisation | Survival models, optimisation | Established / context-dependent | Condition history, costs, risk model |
| Asset strategy | Drafting AMP sections, option comparisons from structured data | LLM with human review | Emerging | Structured data, templates |
| Risk intelligence | Linking incidents, defects and condition to risk registers; horizon scanning | NLP, knowledge graphs | Emerging / Experimental | Incident, defect, risk data |
| Reporting automation | KPI packs, executive summaries from validated data | BI + LLM generation | Emerging | Governed KPI data |
| Workflow agents | Multi-step tasks (audit a register, draft WOs, prepare handover checks) with approval steps | LLM agents with tools | Emerging / Experimental | APIs to CMMS/EAM, clear procedures |

## 3. The 13-element AI opportunity assessment

| # | Element | Content |
|---|---|---|
| 1 | Business problem | The pain, its effect on objectives, who feels it |
| 2 | Current process | Who does what, volumes, cycle times, error rates, systems (baseline; ask if unknown) |
| 3 | Proposed AI application | What the AI does and what people still do |
| 4 | Required data | Sources, volume, history, labels, refresh frequency |
| 5 | Data readiness | Section 4 score; the minimum factor is the constraint |
| 6 | Technical feasibility | Technique maturity for this context; simplest workable approach |
| 7 | Integration requirements | CMMS/EAM, GIS, historian, document systems, identity, edge/cloud |
| 8 | Cybersecurity and privacy | Data classification, processing location, retention, access, OT network segregation, supplier terms, personal information |
| 9 | Human oversight | Review points, approval authority, escalation (section 10) |
| 10 | Operational risk | Consequence of a wrong output (false negative / false positive), drift, automation bias |
| 11 | Expected benefits | Qualitative and the formula for quantified benefits (section 7) — no invented figures |
| 12 | Implementation effort | Low / Medium / High with reasons; pilot vs production effort |
| 13 | Success measures | Defined before the pilot: accuracy on held-out data, acceptance rate by engineers, cycle time, adoption |

Add priority (section 5) and the pilot proposal (section 8).

## 4. Data readiness

Score 1–5; the **minimum** is the binding constraint.

| Factor | 1 | 3 | 5 |
|---|---|---|---|
| Availability | Not captured | Captured but scattered | Centralised, accessible |
| Quality | Poor, untrusted | Usable with cleansing | Validated, governed |
| History | None | Some, with gaps | Long, consistent, covering operating range |
| Labels (supervised ML) | None | Partial, inconsistent | Consistent failure/defect labels |
| Context | Operating context unrecorded | Partly recorded | Load, duty and environment recorded |
| Access and integration | Locked in silos | Manual exports | APIs available |

Quality or labels below 3 usually means the first project is a data capture or data quality project, not a model.

**Predictive models**: do not recommend supervised failure prediction or RUL models unless there are enough labelled failure events of the relevant mode in a comparable operating context, with sensor history spanning them. A screening default of about 20 labelled events per mode is used by `ai_priority()`; it is a prompt for scrutiny, not a statistical guarantee. With fewer events, prefer anomaly detection with engineer review, physics-based thresholds, or data capture first.

## 5. Prioritisation and the data-readiness gate

Score 1–5: Value, Feasibility, Data readiness, Organisational readiness, Risk (5 = low risk).
Priority score = 0.35·V + 0.20·F + 0.20·D + 0.15·O + 0.10·R (default weights; state them; the user may change them).

**Gate**: any opportunity with data readiness ≤ 2 is classed "Data foundation first", whatever its score; its first step is a separately scoped data project. Otherwise: Quick win (V ≥ 3.5 and F ≥ 3.5), Strategic bet (V ≥ 3.5, F < 3.5), Fill-in (V < 3.5, F ≥ 3.5), Deprioritise.

## 6. Pilot versus production

| Aspect | Pilot / proof of concept | Production |
|---|---|---|
| Purpose | Test value and feasibility on a bounded scope | Run a business process reliably |
| Data | Extract, may be manually prepared | Automated, governed pipelines |
| Integration | Side-by-side, no writes to system of record | Integrated with approvals and audit trail |
| Oversight | Every output reviewed | Risk-based review; monitoring and drift thresholds |
| Security | Test environment, minimised data | Security assessment passed, access controls, incident response |
| Support | Project team | Owner, support model, model lifecycle management |
| Evidence | Against baseline on held-out data | Ongoing KPIs and periodic revalidation |

Never describe a pilot result as production-ready performance.

## 7. Benefits without invention

Provide structure and compute only with user data:
- Time saving = (hours per task now − hours with AI incl. review) × tasks per year × loaded labour rate
- Failure avoidance = failures avoided per year × cost per failure (incl. downtime) − monitoring cost
- Inspection = inspection hours reduced × rate + defects found earlier × avoided escalation cost
Illustrations are labelled "Illustrative — replace with your values" and kept out of conclusions.

## 8. Pilot design

Scope one asset class / site / process; typically 6–12 weeks; baseline the current process first; success criteria set up front; evaluation on a held-out sample large enough to be meaningful, including false positives and negatives; decision gate (scale, iterate, stop) with the decision-maker agreed in advance.

## 9. Roadmap

Foundation (0–6 months): AI use policy and governance, data baseline, one or two pilots on information work. Scale (6–18 months): integrate successful pilots, procedures, training, performance monitoring. Optimise (18+ months): predictive and prescriptive applications where data now support them; agents with defined approval points.

## 10. Governance, oversight, cybersecurity and privacy

- Classify each use case by consequence of an AI error (safety-critical, operational, administrative); oversight follows.
- **Human-in-the-loop** (approve each output) for safety-critical, high-consequence decisions and any write to the asset register or work management system; **human-on-the-loop** (sampling, exceptions) for low-consequence, high-volume tasks.
- An AI output never replaces the accountable engineer's sign-off where engineering authority applies.
- Record model/version, data sources, configuration, metrics, approvals, incidents; monitor drift with review thresholds.
- Cybersecurity: OT/IT segregation for condition monitoring and control-system data; least-privilege tool access for agents; supplier security assessment; no credentials in prompts; protection against prompt injection from documents.
- Privacy: minimise personal information (e.g. names in work orders, images of people); confirm processing location, retention and contractual terms.
- Frameworks: ISO/IEC 42001 (AI management system), ISO/IEC 23894 (AI risk guidance), national AI guardrails where applicable — ask which apply; verify current versions.

## 11. Common failure modes

Predictive maintenance where failures are sparse or unlabelled; pilots without baseline or success criteria; no integration path; ignoring the people who must act; vendor claims treated as results; agents with unchecked write access.
