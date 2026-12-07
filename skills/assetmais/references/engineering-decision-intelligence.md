# Engineering Decision Intelligence

## Contents
0. Capability card
1. The 15-element decision record
2. Decision classification: A / B / C
3. Handling missing and conflicting evidence
4. Interim operational controls: prioritisation
5. Option assessment: gates, weighted criteria, confidence, interfaces and ranking stability
6. Risk acceptance language
7. Engineering document review
8. Technical problem solving

---

## 0. Capability card

**When to use**: any request that ends in "should we…?": continue operating, defer, replace, accept a deviation, choose between engineering options, respond to an inspection finding, approve a change; executive decision papers.

**Required inputs**: the decision and decision owner; available evidence with dates and sources; the organisation's risk criteria and delegations; options and constraints; time available before the decision is forced.

**Methodology**: build the 15-element record → test evidence (missing, conflicting, assumptions) → options with consequences and risks → classify A/B/C → recommend with confidence, owner, approval route and review trigger → interim controls where a serious hazard is plausible.

**Analysis process**: sections 1–5.

**Calculation requirements**: economic comparisons per `lifecycle-economics.md` (common study period); risk per `asset-risk-and-lifecycle-management.md`; `gated_decision_matrix()`, `check_interfaces()`, `decision_gate()` and `reconcile_condition()` from the calculation library.

**Quality checks**: decision owner and approval route named; mandatory gates applied before scoring and never traded against scores; illustrative weights and scores labelled; evidence confidence stated per score; ranking stability tested and switching points reported; interfaces and dependencies listed with owners and verification; conflicting evidence not averaged away; poor condition *data* not treated as poor *condition*; interim controls independent of root cause; no safety or compliance claim without assurance evidence; no risk acceptance language without criteria, authority and approval evidence; options compared over the same period.

**Output structure**: Executive Decision Paper template in `reporting-and-output-guidelines.md`.

**Common errors**: recommending "continue operation — risk acceptable" with no risk matrix; letting a high financial score offset a failed safety requirement; weighting safety as one criterion among many; presenting illustrative scores as findings; naming a winner from a matrix whose ranking flips on a 10-point weight change; choosing the option the evidence cannot yet support; listing interim controls without priority; ignoring the do-nothing consequence.

**Example applications**: continue operating a pump with a cracked baseplate until the next outage; defer a bridge bearing replacement after a mixed inspection result; accept a non-conforming rolling stock component pending supplier rectification. Worked example: `examples/engineering-decision-paper-example.md`.

## 1. The 15-element decision record

| # | Element | Content |
|---|---|---|
| 1 | Decision required | One sentence, with the deadline that forces it |
| 2 | Available evidence | Each item tagged ([FACT], [CALC]…), dated, sourced |
| 3 | Missing information | What is [UNKNOWN] and how it would change the decision |
| 4 | Conflicting evidence | Which sources disagree and why they might (section 3) |
| 5 | Assumptions | Explicit; with the effect if wrong |
| 6 | Options considered | Always include do-nothing/do-minimum |
| 7 | Technical consequences | Performance, reliability, remaining life, interfaces |
| 8 | Safety and operational consequences | Hazards, service impact, redundancy |
| 9 | Financial consequences | PVC/EAC over a common period, or cost ranges |
| 10 | Risks of each option | Current and residual risk, including the risk of waiting |
| 11 | Recommended action | Specific, sequenced |
| 12 | Confidence level | High / Medium / Low, with reasons |
| 13 | Decision owner | Role accountable for the decision |
| 14 | Required approval | Delegation, engineering authority, regulator if applicable |
| 15 | Review trigger | Date, event or measurement that reopens the decision |

Proportionality: for a minor decision, the record can be a short table; for safety-significant or high-value decisions, all 15 elements are expected.

## 2. Decision classification

| Class | Use when | Must also state |
|---|---|---|
| **A — DECISION CAN BE MADE NOW** | Evidence is sufficient and consistent; no critical unknowns; risk criteria available where risk is material | Residual uncertainties and the review trigger |
| **B — CONDITIONAL DECISION** | A provisional decision is justified now, provided defined conditions hold (e.g. interim controls, a monitoring threshold, a test result by a date) | Each condition, its owner, deadline and what happens if it fails |
| **C — FURTHER EVIDENCE REQUIRED** | Critical evidence is missing or conflicting; a permanent decision would be premature | Evidence needed, who obtains it, by when; interim controls in the meantime |

A potentially serious hazard with no organisational risk criteria cannot be class A for a permanent decision: the residual risk cannot be evaluated. `decision_gate()` encodes this.

## 3. Missing and conflicting evidence

- **Missing**: state it as [UNKNOWN] and name the evidence that would resolve it. Distinguish "no evidence of a defect" from "evidence of no defect".
- **Poor condition data ≠ poor condition**: a low condition-data score or an old inspection widens uncertainty; it is a reason to inspect, not, by itself, a reason to replace.
- **Conflicting**: list the sources, dates, methods and grades. Do not average grades. Ask why they might differ: different dates (deterioration since), method (desktop vs direct), scope (component vs whole asset), scale direction, or error. Treat the most recent direct observation as provisional, flag the conflict, and seek verification (`reconcile_condition()`). If the worse reading implies a serious hazard, apply interim controls while verifying.
- **Assumptions**: test the decision against each material assumption; if the decision flips, the assumption is critical and must be verified or the decision becomes class B or C.

## 4. Interim operational controls: prioritisation

Where a serious hazard is plausible, recommend controls immediately, in this order of preference (most effective first), and state who implements each and by when:

1. **Eliminate or isolate the hazard**: remove from service, isolate, barricade, take the asset offline where redundancy allows.
2. **Engineering controls**: temporary supports, guards, interlocks, pressure or speed limits enforced by the control system.
3. **Operating restrictions**: reduced load, speed, pressure or operating envelope (e.g. stay inside the OEM allowable operating region); no unattended operation.
4. **Increased monitoring and inspection**: higher frequency, online monitoring, defined alarm limits and response actions.
5. **Administrative and contingency measures**: procedures, briefings, spares and standby positioning, emergency response readiness.

Rules: controls are not deferred until root cause is confirmed; lower-order controls (4–5) alone are insufficient where higher-order controls are reasonably practicable; each control has an owner, an effectiveness check and an end condition. Controls are recommendations until the authorised role approves them.

## 5. Option assessment: gates, weighted criteria, confidence, interfaces and ranking stability

### 5.1 Three tiers of criteria — applied in this order

| Tier | Examples | Rule |
|---|---|---|
| **1. Mandatory gates** (pass / fail / unknown) | Safety integrity of safety functions; statutory and regulatory requirements; compatibility with interfacing systems; accessibility obligations | Applied **before** scoring. FAIL → option excluded, whatever its financial or weighted score. UNKNOWN → option may be scored but can be at most **conditional** until the gate is verified. Never weighted. |
| **2. Non-compensatory minimums** | Minimum availability, minimum remaining support period, maximum outage the operation can absorb, funding ceiling | Each option must meet the minimum; shortfall on one criterion is not offset by surplus on another |
| **3. Weighted criteria** (compensatory) | Whole-of-life cost, reliability effectiveness, maintainability, supportability, delivery complexity, strategic fit | Weighted scoring among options that passed tiers 1 and 2. Cost enters once (monetised or scored, not both) |

**A high financial score can never compensate for a failed mandatory safety requirement.** `gated_decision_matrix()` enforces this and reports any excluded option that would otherwise have ranked first, so the exclusion is visible.

**Compatibility gate for options without hardware change (v2.1.1).** Do not record PASS merely because an option modifies no hardware. Procedural, maintenance and operational changes (new inspection steps, revised fault-finding, changed train preparation, isolation or reset practices, altered depot tests) can affect operational interfaces: driver and guard procedures, fault handling through the control and monitoring system, disturbance of connectors and adjustments, test equipment interfaces, and multiple-unit operation. The gate is PASS only when each change has its affected interfaces identified and a named role has confirmed, with evidence, that there is no adverse effect; otherwise it is UNKNOWN. A true do-nothing option passes only if the existing configuration's compatibility is itself verified. Use `compatibility_gate()`.

### 5.2 Weights and scores: who sets them and how they are labelled

- Weights reflect the organisation's priorities: set by the decision owner (often in a structured workshop) **before** the evidence is scored, so the data cannot be used to choose the weights.
- Where Claude proposes weights or scores to demonstrate the method, every value is tagged [ILLUSTRATIVE] in the table header and the result is not used as a finding.
- Score anchors are defined per criterion (what a 1, 3 and 5 look like). A scale where "higher = better" must say so for cost and complexity criteria.
- Watch for **midpoint artefacts**: an option scored 3 on everything ranks in the middle by construction, which tells you nothing about it.

### 5.3 Evidence confidence

Record confidence for each score: **High** (measured or verified data), **Medium** (credible estimate, analogous data), **Low** (judgement without data). Low-confidence scores are perturbed by ±1 in the stability test. The overall decision confidence cannot exceed the confidence of the scores that decide the ranking.

### 5.4 Ranking stability and sensitivity

Report, with the matrix:
1. The **margin** between the first and second options.
2. **One-at-a-time weight changes** (e.g. ±10 points, others rescaled): does the leader change? Give the switching weight.
3. **Score perturbation** of Low-confidence scores.
4. **Scenario weight sets** reflecting plausible organisational positions (e.g. reliability-led, cost-led, delivery-risk-led).
5. A verdict: **discriminating** (robust leader with adequate margin) or **not discriminating** (the matrix cannot carry the decision; say which evidence would decide it).

### 5.5 Technical interfaces and dependencies

For each option, list the interfaces it touches with: what it is, why it matters, whether it is safety-related, whether the option affects it, owner, and verification method (`check_interfaces()`). Typical classes: control and monitoring systems, safety interlocks, human-machine interface, power supply, structure and mounting, EMC, software and configuration, maintenance systems and data, spares and training, and **mixed configurations** during phased rollout (modified and unmodified units operating together). Dependencies: remaining asset life and fleet plans, supplier support, outage and depot capacity, concurrent programmes competing for the same resources.

### 5.6 Safety-function failures: right-side and wrong-side

Where an asset performs a safety function (doors, brakes, interlocks, protective devices), separate **right-side failures** (fail to a safe state: disruptive but safe) from **wrong-side failures** (unsafe state indicated as safe). An option that reduces right-side failures must be shown not to increase wrong-side failure risk; that is a tier-1 gate, demonstrated through hazard analysis, verification and the organisation's change assurance — not asserted.

### 5.7 Procedure

1. Problem, decision required, decision owner.
2. Gates (tier 1) and minimums (tier 2): apply; record PASS / FAIL / UNKNOWN with evidence. "No hardware change" is not evidence for a compatibility PASS (5.1).
3. Options including do-nothing and do-minimum.
4. Weighted criteria and weights, agreed with the decision owner (or labelled [ILLUSTRATIVE]).
5. Scores with evidence tags and confidence; monetised criteria via lifecycle cost over a common study period.
6. Stability and sensitivity (5.4).
7. Recommendation, decision class, residual risks, conditions to verify, and the evidence that would make the matrix discriminating.

## 6. Risk acceptance language

| Do not write (unless criteria + authority + approval evidence exist) | Write instead |
|---|---|
| "The risk is acceptable / tolerable." | "Residual risk has not been formally evaluated or accepted." |
| "With these controls the risk is ALARP / SFAIRP." | "These controls are proposed for [role] to assess against [organisation]'s criteria and duty of care." |
| "Continued operation is safe." | "Continued operation is proposed subject to conditions C1–C3, pending approval by [role]." |
| "The risk has been reduced to Low." | "If implemented and effective, the controls are expected to reduce the risk; the rating must be assessed using [organisation]'s matrix." |

## 7. Engineering document review

Check purpose and scope, assumptions, inputs and sources, method validity, calculations (re-perform key ones), conclusions supported by evidence, standards references (edition, applicability), gaps and ambiguities. Report: severity (major/minor/observation), location, issue, recommendation.

## 8. Technical problem solving

Define (what, where, when, extent) → gather evidence → competing hypotheses → test against evidence (including affected vs unaffected comparisons) → root cause → corrective and preventive actions → verify effectiveness. For failure investigations use `reliability-and-maintenance-methodologies.md` section 7.
