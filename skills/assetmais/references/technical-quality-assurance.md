# Technical Quality Assurance Engine

Cross-cutting controls applied before any technical conclusion is presented. Every capability area relies on this file.

## Contents
1. Numerical validation protocol
2. Error checklist (recurring defects E1–E16)
3. Evidence classification rules
4. Probability and rate vocabulary
5. Sign conventions and time conventions
6. Engineering judgement checks
7. Risk and safety safeguards
8. Pre-release self-check
9. Validation levels: what has and has not been tested
10. Mandatory final quality control (v2.1)

---

## 1. Numerical validation protocol

For every material calculation (one that affects a finding, ranking or recommendation):

| Step | Requirement |
|---|---|
| 1 | Show the formula |
| 2 | Define each variable with its unit |
| 3 | Show the input values and their evidence tags |
| 4 | State assumptions (and which are [ASSUMPTION] vs [ESTIMATE]) |
| 5 | Show intermediate results where they help a reviewer follow the logic |
| 6 | Check the result independently: recompute by a second route (e.g. annuity factor vs year-by-year sum), test a limiting case, or compare with an order-of-magnitude bound |
| 7 | Check units and dimensions (h vs years, kW vs kWh, $ real vs nominal, % vs fraction) |
| 8 | List missing inputs and their effect on the answer |
| 9 | State uncertainty (confidence interval, scenario range, or qualitative confidence) |
| 10 | Round to the precision the inputs justify; do not report 4 significant figures from 1-significant-figure assumptions |

A number may be described as "verified" only if it was computed in this session and independently checked. Otherwise call it "calculated, not independently checked" or "indicative".

Use `scripts/assetmais_calc.py` for calculations it covers; its functions are covered by the automated test suite.

## 2. Error checklist

Check every analysis for these defects. They are the errors most often found in testing.

| # | Defect | How to detect | Correct practice |
|---|---|---|---|
| E1 | Incorrect denominator | Ask "percentage of what?" for every % | State numerator and denominator with every KPI; use unique assets, not records, for asset-level measures; use applicable assets for conditional fields |
| E2 | Duplicate counting | Compare record count with distinct IDs; check repeated work orders for one event | Resolve identity first (`resolve_identity`); count each failure event once |
| E3 | Overlapping or gapped classification bands | Boundary values that fit two bands (e.g. "50-70%" and "70-85%") | Half-open intervals [lower, upper); run `check_bands` |
| E4 | Incorrect percentage calculation | Percentage > 100 or numerator not a subset of the denominator | `pct()` raises an error on impossible ratios |
| E5 | Incorrect time base | MTBF on calendar hours when operating hours exist; annual rate from a partial year | State time basis; normalise exposure |
| E6 | Incorrect residual value sign | Residual value added to cost | In cost analyses residual value is a credit (negative cost) at the horizon |
| E7 | Inconsistent discounting | Mixed real and nominal; different timing conventions between options | One rate type, one convention, stated once and applied to all options |
| E8 | Inconsistent study periods | Options compared over their own lives with NPV | Common study horizon with residual values, or EAC where lives differ and repeatability holds |
| E9 | Invalid probability interpretation | "Probability of failure = 1.4" or rate used as probability | Use the vocabulary in section 4 |
| E10 | Arithmetic error | Recompute | Independent check (step 6) |
| E11 | Scenario altered | Compare every supplied figure with its use (`scenario_integrity()`) | Use supplied facts exactly; report mapping or data uncertainty separately |
| E12 | Unstated assumption inside a worked example | Segment totals do not reconcile (e.g. 102 populated records from segments that sum to 94) | State every assumption; `check_partition()` on every total built from parts |
| E13 | Illustrative value presented as a requirement | A threshold, frequency, weight or score with no source | Tag [ILLUSTRATIVE]; `label_threshold()`; source from OEM, standard, site or baseline |
| E14 | Compensatory treatment of a mandatory requirement | Safety or regulatory criterion carries a weight | Gate before scoring (`gated_decision_matrix()`) |
| E15 | Critique accepted without verification | A reviewer's restatement of the scenario or of an earlier answer is not checked | Check against the record; agree where right, correct where not |
| E16 | Single hypothesis set copied across assets | Identical cause lists for every asset; comparator without hypotheses | Independent investigation per asset (`check_independent_investigation()`) |
| E17 | Stock and flow blended in one timeliness KPI | One "backlog age" over resolved and unresolved items | Separate unresolved age (as at date) from resolution time (resolved in period) (`duplicate_backlog_measures()`) |
| E18 | Monitoring interval without its basis | Interval or alarm value with no P-F, response time, detection probability or threshold source | Derive with `monitoring_interval()`; check tiers with `check_monitoring_tiers()` |
| E19 | Compatibility PASS inferred from "no hardware change" | Procedural or maintenance option passes the gate without evidence | `compatibility_gate()`: confirmed with evidence by a named role, else UNKNOWN |
| E20 | Coverage KPI counts unevidenced items | Strategy, plan or record counted because it exists | Count only items meeting stated evidence criteria (`risk_based_strategy_coverage()`) |
| E21 | Truncation described imprecisely or requirements dropped | "Ends mid-sentence" without checking; requirement with no answering section | `input_completeness_check()` facts; `requirement_traceability()` |
| E22 | Mixed real and nominal basis | Inflated costs at a real rate, or constant costs at a nominal rate | `check_rate_basis()` before any NPC |

## 3. Evidence classification rules

- Tag each input and each conclusion: [FACT], [CALC], [ASSUMPTION], [ESTIMATE], [REFERENCE], [JUDGEMENT], [UNKNOWN].
- A [CALC] inherits the weakest tag of its inputs for confidence purposes: a calculation built on an [ASSUMPTION] is a calculated result *conditional on that assumption*. Say so.
- Tags travel with values. If section 2 uses an [ASSUMPTION] of 6,000 operating hours, section 6 must not quote "6,000 operating hours" as fact.
- [UNKNOWN] is a legitimate and useful answer. Pair it with the evidence that would resolve it.
- [REFERENCE] means a real, identifiable source. Never invent a standard clause, OEM limit or benchmark to fill a gap.
- Do not convert silence into evidence: the user not mentioning a document does not prove it does not exist (that is a gap to verify, not a confirmed gap).

## 4. Probability and rate vocabulary

| Term | Definition | Unit | Typical formula | Do not confuse with |
|---|---|---|---|---|
| Failure frequency | Observed count of failures per period | failures/year | n / T | A probability |
| Failure rate λ (hazard) | Instantaneous conditional rate of failure; for a constant-rate repairable item λ = 1/MTBF | failures per hour/year | n / exposure (constant rate) | Probability of failure |
| Probability of at least one failure | P(N ≥ 1) over a period | dimensionless, 0–1 | 1 − e^(−λt) for constant rate; 1 − R(t) for non-repairable | Expected number (they diverge once λt is not small) |
| Expected number of recurrent failures | E[N] over a period for a repairable item | failures | λt (constant rate); ∫ intensity for NHPP | A probability (can exceed 1) |
| Conditional probability of failure | P(fail in next Δt given survival to age a) | 0–1 | 1 − exp[(a/η)^β − ((a+Δt)/η)^β] (Weibull) | Unconditional probability |
| Probability of failure on demand (PFD) | Probability a standby/protective function fails to act when demanded | 0–1 | PFDavg ≈ λ_DU·τ/2 (single channel, simplified) | Failure rate of the device |

Rules:
- Risk costs in lifecycle analysis use the **expected number** of failures × consequence per failure, for repairable items. Use **probability of at least one failure** for one-off, non-repairable events (e.g. catastrophic loss that ends the asset life).
- Example: λ = 0.6 failures/year over 3 years → expected failures = 1.8; probability of at least one = 1 − e^(−1.8) = 0.835. Neither is "the probability of failure".
- PFD for safety instrumented functions follows the organisation's functional safety method (e.g. IEC 61508/61511 where applicable); the simplified formula is screening only.

## 5. Sign and time conventions

Default convention for present-value-of-cost (PVC) analyses (state it in every lifecycle output):
- Costs positive; lower PVC is better.
- Residual value: negative cost (credit) at the end of the study horizon.
- Disposal/decommissioning cost: positive, in the year incurred.
- Capital at the start of the year in which the asset enters service (t = k); annual costs at the end of each year (t = 1…H).
- Real (constant-dollar) costs with a real discount rate unless the organisation mandates nominal; never mix.

If the user's organisation uses a benefit-positive (NPV of net benefits) convention, follow it and say so, but do not mix conventions between options.

## 6. Engineering judgement checks

Before finalising, ask:
1. What else could explain this evidence? List at least one competing explanation for any causal claim.
2. Is this correlation or causation? What test or comparison would distinguish them (e.g. affected vs unaffected assets, before/after an intervention)?
3. Is the sample large enough? With fewer than ~5 events, state that conclusions are indicative.
4. Is a threshold being used outside its basis? Generic vibration severity values, %BEP ranges and condition bands are screening guidance unless backed by the OEM, an applicable standard or site criteria.
5. Is physical evidence needed? Damage mechanisms (bearings, seals, fatigue, corrosion) need teardown, metallurgy or inspection evidence before being stated as confirmed.
6. Is this safety-critical? If uncertainty affects a potentially serious hazard, escalate explicitly and recommend interim controls now.
7. Why is the recommendation justified? Give the reason, not just the action.

## 7. Risk and safety safeguards

- **Inherent risk**: before any controls. **Current risk**: with existing controls as they actually perform. **Residual risk**: expected after proposed treatments are implemented and effective.
- Never write "the risk is acceptable", "tolerable" or "accepted" unless (a) the organisation's risk criteria are supplied and applied, (b) an authorised decision-maker is identified, and (c) there is evidence of their approval. Otherwise write: "Residual risk has not been formally evaluated or accepted; the controls below are proposals for [decision-maker role] to assess against [organisation]'s risk criteria."
- Recommended controls are not accepted residual risk.
- Where the scenario indicates a potentially serious hazard (injury, loss of containment, structural failure, loss of a safety function, major service loss), recommend immediate interim controls — operating restrictions, increased monitoring, isolation, standby arrangements — independently of the root cause investigation.
- Outputs support, and do not replace, professional engineering verification, site procedures, permits, statutory obligations and regulator requirements.

`scripts/assetmais_calc.py: decision_gate()` encodes these rules.

## 8. Pre-release self-check

Before sending a substantive answer:
- [ ] Every % has its numerator and denominator
- [ ] Records vs unique assets distinguished
- [ ] Bands checked for overlaps/gaps
- [ ] Time basis and study period stated; same for all options
- [ ] Residual value sign and discounting convention stated
- [ ] Probability terms named correctly
- [ ] Small differences tested for sensitivity before a winner is named
- [ ] Assumptions still tagged as assumptions in later sections
- [ ] Competing explanations considered for causal claims
- [ ] No risk acceptance claimed without criteria and authorisation
- [ ] Interim controls given where a serious hazard is plausible
- [ ] Decision class (A/B/C) and confidence stated
- [ ] Supplied facts unchanged; restatements by others checked
- [ ] Totals built from parts reconcile
- [ ] Illustrative values labelled; thresholds sourced
- [ ] Mandatory requirements applied as gates, not weights
- [ ] Output length proportionate to the question

## 9. Validation levels

When reporting on testing of this skill or of an analysis, keep these levels separate:
1. **Static validation** — structure, links, metadata, required content present.
2. **Numerical validation** — formulas and library functions reproduce independently calculated results.
3. **Automated scenario validation** — synthetic scenarios with explicit assertions on the library and on worked-example content.
4. **Live Claude testing** — real prompts answered by Claude with the skill loaded, scored against the evaluation scorecard.

Passing levels 1–3 does not demonstrate level 4.

In this package: levels 1–3 are automated in `tests/run_all.py` (static checks, library unit tests, regression scenarios from the original validation tests and the worked examples, edge cases). Level 4 is a documented manual protocol in `tests/live/live-test-protocol.md`; its results are recorded per run and must not be inferred from levels 1–3.

## 10. Mandatory final quality control

Run before sending **every substantial response** (any assessment, calculation, recommendation or report; not one-line answers). Fix failures rather than only disclosing them.

| # | Check | How | Typical failure it catches |
|---|---|---|---|
| 1 | Scenario integrity | List supplied facts; compare with every use in the draft; check any restatement by others | Supplied count turned into a range; reviewer's mis-statement accepted |
| 2 | Evidence separation | Every input and conclusion tagged; tags persist into later sections | An assumption quoted as fact three sections later |
| 3 | Calculations and denominators | Second route for each material figure; numerator and denominator with every %; parts reconcile to totals; consistent time, exposure and price bases | 102/120 from segments summing to 94; records used as an asset-level denominator |
| 4 | Missing information | List what is [UNKNOWN] and its effect on the answer | Conclusion silently depends on an unknown operating basis |
| 5 | Evidence behind recommendations | Each recommendation traced to evidence; unsupported ones downgraded (A → B → C) or removed | Permanent fix recommended before the mechanism is established |
| 6 | Technical and standards limitations | Edition, scope and applicability of each standard; sample size; data quality | Petroleum-industry pump standard applied to a general industrial pump without comment |
| 7 | Actionability | Owner role, sequence or date, review trigger for each action | "Improve data quality" with no owner or measure |
| 8 | Illustrative values | No example threshold, weight, score, interval or frequency presented as a universal requirement | "Increase monitoring from monthly to weekly" when no frequency was supplied |

**Reporting the QC in the output** (proportionate): always include missing information and limitations; mention any check that changed the answer; do not paste the checklist. `response_lint()` gives a fast scan for red-flag phrases (risk acceptance, compliance claims, unsourced vibration values, "confirmed root cause"); it is a screen, not a substitute.
