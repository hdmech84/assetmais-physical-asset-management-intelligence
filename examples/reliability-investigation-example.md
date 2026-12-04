# Example: Reliability Analysis and Failure Investigation — Recurrent Pump Bearing Failures

Shows immediate containment independent of root cause, the symptom/mode/mechanism/cause distinction, pump versus motor bearings, affected versus unaffected comparison, qualified vibration and hydraulic evidence, and confidence-bounded statistics. Fictional data; figures are reproduced by `test_example_reliability_investigation`.

## User request

"Four raw water pumps (P1–P4, two duty, two standby rotated monthly) at our treatment plant. In the last 12 months we've had 8 bearing failures — P1 four, P2 three, P3 none, P4 one. Each pump ran about 4,000 hours. P1's last vibration reading was 7.1 mm/s. The contractor says it's cavitation. What's going on and what should we do?"

## Clarification Claude made
Two questions, answered [FACT]: (1) all 8 failures were **pump** drive-end bearings, confirmed from work orders and parts; motor bearings have not failed. (2) P1 and P2 feed the high-lift line that was re-zoned in 2025; P3 and P4 feed the original line.

## Response (abridged)

### 1. Immediate containment (do now — does not wait for root cause)
Because a further duty-pump failure could reduce supply redundancy [JUDGEMENT]:
1. Make P3 and P4 the lead duty pumps; run P1/P2 as standby only, within the OEM **allowable operating region** — obtain it from the P1/P2 curves; do not substitute a generic %BEP figure.
2. Increase vibration and bearing temperature checks on P1/P2 while they run (current frequency to be confirmed; proposed interval from the reliability engineer based on the warning time needed), with alert / alarm / danger tiers whose values come from OEM limits or each pump's own baseline, and a defined stop-and-inspect response.
3. Confirm one spare bearing set and a fitter are available within the required restoration time.
These are proposals for the Operations Manager to approve; residual risk has not been formally evaluated or accepted.

### 2. Evidence preservation
Quarantine the next failed bearing un-cleaned with its housing grease; photograph in situ; record as-found shaft alignment, soft foot and pipe-strain readings before disassembly; export 12 months of flow, discharge pressure and power data for P1–P4.

### 3. Statistics [CALC] (operating hours basis; constant rate assumed for the bounds)

| Group | Hours | Failures | MTBF (h) | 90% two-sided CI (h) |
|---|---|---|---|---|
| All pumps | 16,000 | 8 | 2,000 | 1,108 – 4,019 |
| P1 + P2 (high-lift line) | 8,000 | 7 | 1,143 | 608 – 2,435 |
| P3 + P4 (original line) | 8,000 | 1 | 8,000 | 1,686 – 155,966 (indicative: 1 failure) |

Affected vs unaffected: P1/P2 have 50% of operating hours but 7 of 8 failures (87.5%). Conditional binomial test: P(≥ 7 of 8 | p = 0.5) = 9/256 = 0.035. The concentration is unlikely to be chance — but this shows **association with the high-lift duty, not the cause**.

Trend on P1 (event times 1,300; 2,350; 3,150; 3,750 h of 4,000): Laplace U = 1.10 (no significant trend at 95%); Crow-AMSAA β = 2.04 (indicative deterioration). With 4 events, neither result is conclusive.

### 4. Investigation structure

| Level | Current status |
|---|---|
| Symptom | Bearing noise, temperature rise, vibration alarm before failure [FACT] |
| Failure mode | Pump drive-end bearing seizure leading to pump trip [FACT] |
| Failure mechanism | **Suspected, not confirmed** — needs bearing damage examination (ISO 15243 classification by appearance) |
| Cause | Competing hypotheses below |
| Consequence | Loss of a duty pump; reduced redundancy; reactive repair cost [FACT] |

### 5. Competing hypotheses

| # | Hypothesis | Supporting | Against / not yet known | Test | Refutes if |
|---|---|---|---|---|---|
| H1 | Operation outside the allowable operating region since re-zoning (raised radial load; low-flow recirculation or cavitation) | Failures concentrated on the re-zoned line [CALC]; contractor reports noise | Actual operating point not yet measured [UNKNOWN] | Plot measured flow/head against the OEM curve; NPSHa vs NPSH3 plus OEM margin | Measured operating point inside the OEM preferred region and adequate NPSH margin |
| H2 | Lubrication (grade, quantity, interval, over-greasing) | Common cause of DE bearing failures [REFERENCE: general practice] | Same contractor services all four pumps [FACT], which weakens it | Grease sample analysis; review lubrication records | Grease within specification on P1/P2 and practice identical to P3/P4 |
| H3 | Misalignment, soft foot or pipe strain from the re-zoning pipework changes | Pipework changed on P1/P2 only [FACT] | No as-found readings recorded | Measure before next disassembly | As-found alignment, soft foot and pipe strain within tolerance |
| H4 | Installation practice (fits, bearing handling) | Repeat repairs on the same pumps | Unknown who fitted each bearing | Review job records; check fits and handling indentation at teardown | Fits in tolerance and no installation-type damage |
| H5 | Electrical (shaft currents) | — | Failures are pump, not motor, bearings; pumps are fixed speed [FACT] (lowers, does not remove, the prior) | Look for craters, frosting or fluting at teardown | No electrical erosion features |

P3 and P4 are comparators, not proof of health. At the pooled rate (8 failures in 16,000 h), the chance that the original-line pair shows ≤ 1 failure in its 8,000 h is 5e⁻⁴ ≈ 9.2% [CALC]: unusual, but not negligible. Their value as controls also depends on matching design and duty; the re-zoning record confirms only the hydraulic difference.

The contractor's "cavitation" is one version of H1. It is plausible but not established: cavitation damages the impeller and affects hydraulic loads; it does not by itself prove a bearing mechanism.

### 6. Vibration evidence
A single overall reading of 7.1 mm/s on P1 supports **screening and escalation only**. It cannot identify a mechanism: spectra (bearing defect frequencies, 1×/2×, vane pass), direction, location (pump DE vs motor), phase and the operating point at the time are needed. Generic severity zones (e.g. in the ISO 20816 series) are screening guidance unless the OEM or site sets limits for these pumps.

### 7. Corrective actions after confirmation
Permanent actions depend on the confirmed cause (e.g. impeller trim or control change for H1; alignment and pipe-support correction for H3). Effectiveness check: zero repeat pump DE bearing failures on P1/P2 in the next 4,000 operating hours per pump, and stable bearing vibration trend.

### 8. Decision
**Class B — conditional decision** for operations: continue with P3/P4 as lead and P1/P2 as restricted standby, conditional on the weekly checks and response rule. **Class C — further evidence required** for the permanent fix: the mechanism and root cause are not yet established. Review trigger: teardown and operating-point results, or any further failure.

## Why this is a good answer
- Containment first, independent of root cause, and framed as a proposal for approval.
- Pump bearings distinguished from motor bearings; affected compared with unaffected pumps.
- Statistics with confidence bounds, and association not presented as cause.
- Vibration and hydraulic thresholds qualified; mechanism left "suspected" pending physical evidence.
