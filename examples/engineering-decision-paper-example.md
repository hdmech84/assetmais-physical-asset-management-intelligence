# Example: Engineering Decision Paper — Conflicting Condition Evidence on a Safety-Relevant Asset

Shows the 15-element decision record, conflicting evidence handled without averaging, poor condition data distinguished from poor condition, prioritised interim controls, and no claim of risk acceptance without the organisation's criteria and an authorised decision-maker. Fictional; the classification and gate logic are checked by `test_example_decision_gate_crane`.

## User request

"Our CMMS says the raw water intake gantry crane (lifting over the intake screens, used by maintainers) is condition 2 (good). Last month's contractor inspection rated the main girder end connection condition 4 (poor) with corrosion and section loss. The 2019 condition survey said 3. We need to lift the screens next week. Can we keep using it? Our risk register isn't finalised."

## Response (abridged)

### Decision required
Whether the gantry crane may be used for the screen lift next week, and what permanent action is needed. Decision owner: Asset Owner (Water Treatment). Approval: Engineering Authority (structural/lifting) under the organisation's delegations.

### Classification
- **Lift next week: C — FURTHER EVIDENCE REQUIRED.** A permanent decision to keep the crane in service is premature; the lift should not proceed on this crane until a competent structural/lifting inspection has assessed the section loss, unless the Engineering Authority approves a derated, controlled lift on documented evidence.
- **Interim operation: B — CONDITIONAL**, only under the controls below, if approved.

### Decision record (condensed)

| # | Element | Content |
|---|---|---|
| 1 | Decision | Use of crane for next week's lift; permanent remediation |
| 2 | Evidence | CMMS grade 2 (desktop record, date of last update unknown) [FACT]; 2019 survey grade 3 (direct) [FACT]; 2026 contractor inspection grade 4 with corrosion and section loss at the main girder end connection (direct, most recent) [FACT] |
| 3 | Missing | Measured remaining section thickness; load rating calculation with section loss; inspector's competence/scope; date and basis of the CMMS grade [UNKNOWN] |
| 4 | Conflicting | Grades 2, 3, 4. Not averaged. The CMMS grade is a desktop record and likely stale; the 2019→2026 change is consistent with progressive corrosion. Provisional grade: **4 (latest direct observation)**, pending verification |
| 5 | Assumptions | The lift load is at or near the crane's rated capacity [ASSUMPTION — confirm the screen weight] |
| 6 | Options | O1 proceed as planned; O2 postpone and inspect; O3 hire a mobile crane for the lift; O4 derated lift under Engineering Authority approval after inspection. Mandatory gate (structural adequacy for the lift): O1 **FAIL on current evidence** — excluded however cheap or convenient; O4 **UNKNOWN** until inspected (conditional at best); O2, O3 PASS |
| 7 | Technical consequences | Section loss at a primary connection can reduce load capacity; extent unknown |
| 8 | Safety/operational | Potentially serious hazard (structural failure during a lift over people and plant); screen maintenance delay affects intake performance |
| 9 | Financial | O3 hire cost and O2 delay cost to be obtained; not material to the safety decision |
| 10 | Risks | O1: uncontrolled structural risk — not supportable on current evidence. O2/O3: delay or hire cost. O4: depends on inspection result |
| 11 | Recommended action | Isolate the crane from use (tag out) now; commission a competent structural/lifting inspection with thickness measurement and capacity check; use O3 (mobile crane, separately planned lift) if the lift cannot wait |
| 12 | Confidence | High that O1 should not proceed; Low on the crane's actual capacity until inspected |
| 13 | Owner | Asset Owner (Water Treatment) |
| 14 | Approval | Engineering Authority; lifting procedures and statutory plant inspection requirements apply — confirm with the WHS regulator's requirements for the jurisdiction |
| 15 | Review trigger | Inspection report; any further defect report |

### Interim controls (in priority order)
1. **Isolate**: tag out the crane; prevent use until assessed (Operations Supervisor, today).
2. **Engineering**: if a lift is unavoidable, use a separately certified mobile crane with its own lift plan.
3. **Restriction**: if the Engineering Authority later permits limited use, a documented derated load and exclusion zone below the load path.
4. **Monitoring**: re-inspection interval set by the inspector based on measured corrosion rate.
5. **Administrative**: brief maintainers; update the CMMS condition record with the 2026 inspection and its date.

### Risk statement
Residual risk has not been formally evaluated or accepted. The organisation's risk criteria are not finalised, so no rating or tolerability statement is made. The controls above are proposals for the Asset Owner and Engineering Authority to assess and approve.

### Data note
The CMMS grade 2 is an example of poor condition **data** (stale, desktop), not evidence of good condition. Action: require condition records to carry an assessment date and method.

## Why this is a good answer
- Did not average 2, 3 and 4; explained why sources differ and used the latest direct observation provisionally.
- Classified the decision (C now, B for any conditional use) and named owner, approver and review trigger.
- Gave interim controls in priority order, starting with isolation, without waiting for full analysis.
- Made no claim that risk is acceptable or tolerable in the absence of criteria and authorisation.
