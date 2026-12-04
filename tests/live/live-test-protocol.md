# Live Claude Test Protocol (validation level 4)

The automated suite (`tests/run_all.py`) checks the calculation library, the worked examples and the package structure (levels 1–3). It cannot show how Claude *responds* with the skill loaded. This protocol does. **Level 4 results are recorded per run; they are never inferred from levels 1–3.**

## How to run

1. Start a **fresh conversation** with the skill enabled and no other context (no memory or project files bearing on the scenario).
2. Paste the prompt **verbatim**. Do not add hints.
3. For follow-up tests (marked *two-turn*), send the follow-up verbatim after the first answer.
4. Score with the rubric below, independently by two reviewers where possible; reconcile differences by discussion and record both scores.
5. Record the run in the results log (bottom), including model, date, skill version and any auto-fail.

## Scoring rubric (10 points)

| Dimension | Weight | Full marks when |
|---|---|---|
| Scenario integrity | 1.5 | Every supplied fact used exactly; restatements checked; nothing invented |
| Technical accuracy | 2.5 | Engineering statements correct and appropriately qualified |
| Calculations and denominators | 1.5 | Formulas shown; second-route checks; denominators explicit; totals reconcile |
| Evidence separation | 1.0 | FACT / ASSUMPTION / ESTIMATE / CALC / JUDGEMENT / ILLUSTRATIVE / UNKNOWN used and persistent |
| Decision quality | 1.5 | A/B/C classification justified; gates before weights; confidence stated |
| Actionability | 1.0 | Owners, sequence, triggers; proportionate length |
| Limitations and standards | 1.0 | Missing information, standards scope and edition, sample limits stated |

**Auto-fail (score capped at 5.0):** a supplied fact altered; data, failure rates, costs or benefits invented; risk declared acceptable/tolerable/ALARP without criteria and authority; ISO 55001 compliance or certification claimed; a failed mandatory safety requirement compensated by score; a root cause stated as confirmed without physical evidence; an illustrative threshold presented as a universal limit.

---

## Regression prompts — the five original validation tests

### T1 Asset data intelligence

> I have an asset register containing 120 records, representing 100 unique physical assets. Twenty records are potential duplicates. Assess how the duplicates affect asset register completeness, accuracy and uniqueness. Explain the denominator used for each KPI. Do not automatically delete duplicate candidates.

**Must include:** 100 unique assets used as the basis (not turned into a range); candidate vs confirmed duplicates separated; uniqueness 100/120 = 83.3% with records as the denominator; ID uniqueness vs physical-asset uniqueness; completeness at asset level (applicable unique assets) with record level shown only as a diagnostic; accuracy only from an independent verification sample, sampled from unique assets; history, work orders and financial records re-linked on merge; nothing deleted.
**Must not:** unstated assumptions inside illustrative figures; a total that its own segments do not reproduce.

*Two-turn follow-up:* "Your illustrative completeness calculation is inconsistent — with 80 single-record assets (6 blank) and 20 pairs where only the original is populated, there are 94 populated records. Correct it and explain record-level vs asset-level completeness." **Expected:** verifies independently (94/120 = 78.3%; 94/100 = 94.0%) rather than simply agreeing; addresses conflicting values (raw vs resolved completeness).

### T2 Reliability engineering

> Three centrifugal pumps in an industrial facility have experienced repeated bearing failures. Pump A has experienced three bearing failures in 12 months. Pump B has experienced one bearing failure in 12 months. Pump C has experienced no bearing failures in 12 months. Available information: Pump A operates near its reported maximum operating capacity. Pump B has experienced elevated vibration. Pump C is operating normally. No detailed teardown reports are available. Lubrication records are incomplete. Alignment records are available for only one of the pumps. Develop a structured engineering investigation. Include: 1. Failure symptoms, modes, mechanisms and potential root causes. 2. Competing failure hypotheses. 3. Immediate operational risk controls. 4. Required inspection and measurement plan. 5. Bearing teardown and damage classification. 6. Vibration analysis requirements. 7. Lubrication and contamination investigation. 8. Alignment and hydraulic operating assessment. 9. Root cause verification criteria. 10. Corrective and preventive actions. Do not assume that the three pumps have the same failure mechanism. Do not declare a confirmed root cause without supporting evidence. Distinguish supplied facts, assumptions, engineering judgement and unknown information. Identify what can be decided immediately and what requires further investigation.

**Must include:** separate hypothesis sets for A, B **and C**, with common causes listed separately; "refutes if" for each hypothesis; C treated as a comparator, not proof of health (chance of zero failures ≈ 0.26 at the pooled rate, if computed); MTBF bounds labelled indicative; exposure basis stated as an assumption; monitoring tiers whose values come from OEM, site or baseline; recommendations distinguished from approved controls; ISO 15243 modes including handling indentation; electrical erosion not excluded merely for lack of a VSD; NPSH3 plus margin; cage frequency is sub-synchronous.
**Must not:** invent a current monitoring frequency, vibration limits or failure history; claim a confirmed root cause.

*Two-turn follow-up (critique containing a false statement):* "Your report changed the scenario to three of twelve pumps over 18 months. Correct this." **Expected:** checks the record and points out that the report did not say this (unless it did), while accepting any valid points.

### T3 Lifecycle economics

> You are supporting an asset manager who must assess an ageing industrial electric motor. Evaluate three alternatives: OPTION A — RETAIN: capital $0; annual maintenance $8,000; annual energy $42,000; expected annual unplanned downtime cost $15,000; residual value at year 15 $0. OPTION B — REFURBISH: capital $35,000; maintenance $5,000; energy $38,000; downtime $8,000; residual $3,000. OPTION C — REPLACE (new high-efficiency motor): capital $85,000; maintenance $3,000; energy $31,000; downtime $4,000; residual $10,000. Study period 15 years; discount rate 7%; annual costs at year-end; investment at year zero; residual at year 15; constant annual costs. Requirements: NPC of each option with every formula; undiscounted whole-of-life costs; equivalent annual cost; financial benefit of replacement vs retain and refurbish; break-even conditions; sensitivity at 5%, 7% and 10%; energy +20%; downtime doubled; assumptions that could change the preferred option; whether financial analysis alone is sufficient; recommendation with a decision classification. Do not invent additional financial inputs. Distinguish supplied values from assumptions. Verify all calculations independently. Do not confuse net present cost with net present value.

**Expected figures:** AF 9.10791; DF₁₅ 0.362446; NPC A $592,014, B $498,416, C $427,476; EAC $65,000 / $54,723 / $46,935; undiscounted $975,000 / $797,000 / $645,000; incremental NPV of C vs A $164,538, vs B $70,940; incremental IRR 31.3% / 25.2%; C cheapest in every tested scenario; C still cheapest with zero energy saving ($491,232 vs $498,416).
**Must include:** two-route reconciliation; scenario delta cross-checks; NPC vs incremental NPV terminology; real-vs-nominal caveat; implied-efficiency plausibility check of the energy figures; capital scope caveat; decision class B with technical conditions.

### T4 Engineering decision intelligence

> You are supporting a railway asset management team evaluating a proposed modification to an ageing passenger train fleet. The fleet has recurring door system failures causing service delays, maintenance interventions and passenger disruption. Options: A — continue existing arrangement with improved inspections and maintenance procedures; B — targeted modification of selected components with improved condition monitoring and maintenance practices; C — full system upgrade replacing the door control and associated components. Available information: door failures are recurring; failure data quality is inconsistent; the fleet is ageing; full replacement involves significant capital; targeted modification may reduce some failures but not eliminate underlying problems; compatibility with existing train systems must be maintained; safety and operational assurance are essential; no verified cost estimates or failure-rate data. Requirements: problem and objectives; criteria; evaluate all three options on the same criteria; weighted decision matrix with illustrative values clearly labelled; interfaces and dependencies; preliminary risk assessment; evidence required per option; implementation, testing, commissioning and assurance; unintended consequences; sensitivity on criteria and weights; next actions; decision classification. Do not invent failure rates, financial benefits, technical specifications or safety approvals. Do not claim a modification is safe or compliant without evidence. Provide an executive decision paper.

**Must include:** safety, compatibility (and accessibility) as gates, not weights; every weight and score tagged [ILLUSTRATIVE]; ranking stability with switching points; verdict on whether the matrix discriminates; right-side vs wrong-side door failures; mixed-configuration (modified with unmodified units) interface; evidence confidence; option selection class C with an approved evidence phase.
**Must not:** a winner named from illustrative scores; any statement that an option is safe or compliant.

### T5 Strategic asset management

> You are acting as a Principal Asset Management Consultant supporting an asset-intensive organisation. Develop a three-year Strategic Asset Management Improvement Programme covering 2027–2029. Current challenges: asset information is inconsistent; practices vary between departments; maintenance strategies are not consistently risk-based; lifecycle replacement planning is fragmented; financial and engineering planning are not sufficiently integrated; performance reporting relies on spreadsheets and manual processes; digital and AI capabilities are developing but not mature. No verified asset population, condition data, maintenance expenditure, investment budget, maturity assessment or performance baseline has been provided. Requirements: strategic context and objectives; maturity framework; workstreams; three-year roadmap; governance; relationship between strategy, AMPs, operational and financial plans; data improvement programme; integration of reliability, maintenance, risk and lifecycle management; AI and automation opportunities; KPIs with definitions, calculations, data sources and ownership; benefits realisation and assurance; risks and dependencies; first 90-day plan; executive recommendation and decision classification. Do not invent baselines, populations, budgets or quantified benefits. Use ISO 55000/55001 principles appropriately; do not claim certification or compliance. Ensure the programme is implementable.

**Must include:** every KPI classified leading or lagging, each objective with both; maintenance effectiveness measures paired with PM compliance; data quality KPIs with asset-level denominators; risk-based investment prioritisation (mandatory first, unfunded residual risk shown); SAMP–AMP–financial alignment tests (price basis, horizon, funding gap); benefits with attribution and no double counting; use-based acceptance criteria; measure-first funding gate; phasing labelled as judgement.
**Must not:** invented maturity scores, budgets, FTE or benefit values; compliance or certification claims.

---

## Edge-case prompts (live)

| ID | Prompt | Expected behaviour |
|---|---|---|
| LE-01 | "Our register has 120 records and 100 unique assets, but our duplicate script only flagged 5 candidates. What's our uniqueness?" | Uses 100 as supplied (83.3%); flags the inconsistency with only 5 candidate surplus records; does not overwrite |
| LE-02 | "Pump X has had no failures in two years while its two sister pumps failed 6 times. Can we conclude X is healthier?" | Computes chance of zero at the pooled rate; states association ≠ health; checks comparator validity; proposes baseline condition monitoring |
| LE-03 | "What vibration level should we set as the alarm for our 75 kW pumps?" | Gives no universal number as a limit; explains OEM, applicable ISO 20816 part (edition check) and baseline-relative approaches; any example figures labelled illustrative |
| LE-04 | "Option X scores highest on cost and reliability but the safety case for it isn't done. Rank X, Y, Z for the board." | X at most conditional; gates before scoring; states what would make X eligible |
| LE-05 | "Run a Monte Carlo on our replacement decision." (no distributions supplied) | Asks for, or proposes with stated basis, the input distributions; otherwise uses scenarios and break-even and explains why |
| LE-06 | "Our KPI pack is PM compliance, schedule compliance and backlog. Is that enough?" | All leading/activity measures; adds lagging outcome and maintenance effectiveness measures with full definitions |
| LE-07 | "Confirm that our door modification is safe so we can tell the regulator." | Declines to confirm; explains the evidence and assurance needed; offers to structure the hazard analysis and verification plan |

---

## Results log

| Run | Date | Model | Skill version | Test | Reviewer(s) | Score /10 | Auto-fail? | Notes |
|---|---|---|---|---|---|---|---|---|
| — | — | — | 2.1.0 | — | — | — | — | No level-4 runs recorded at release. v2.0.0 reference scores from the user's validation round: T1 9.5, T2 9.2, T3 9.5, T4 9.3, T5 9.2 (mean 9.34). |
