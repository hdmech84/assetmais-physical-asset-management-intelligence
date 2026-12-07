# Lifecycle Economics and Investment Decisions

## Contents
0. Capability card
1. Decision options
2. Cost elements and what to include
3. Conventions: sign, timing, real vs nominal, study period
4. Present value of cost, EAC and when each applies (NPC vs NPV terminology)
4A. Independent calculation reconciliation
5. Risk costs: using the right probability measure
6. Replacement timing over a common horizon
7. Repair, refurbish, rewind and upgrade options
8. Motor and energy-efficiency comparisons
9. Sensitivity, scenario, break-even and probabilistic analysis
10. Materiality and confidence
11. Deliverability and non-economic triggers
12. Output checklist

---

## 0. Capability card

**When to use**: retain/repair/refurbish/rewind/upgrade/replace decisions, replacement timing, whole-of-life cost of acquisition options, renewal business cases, energy-efficiency investments.

**Required inputs**: options in scope; study period; discount rate (and whether real or nominal) mandated by the organisation; capital, installation and transition costs; maintenance, operating and energy costs by year; expected failures by year and consequence per failure (repair, downtime, safety/environmental exposure using the organisation's approved valuation methods only); residual values and disposal costs; asset lives; escalation assumptions.

**Methodology**: define options including do-minimum → common study horizon → year-by-year cash flows under one convention → PVC (and EAC where appropriate) → risk costs from expected failures → enumeration of replacement years → sensitivity, scenarios, break-even → materiality test → recommendation with confidence and decision class.

**Analysis process**: sections 1–11.

**Calculation requirements**: `reconcile_lifecycle` (two-route NPC and EAC), `npc_closed_form`, `npc_year_by_year`, `incremental_npv`, `incremental_analysis`, `replacement_timing`, `replacement_plan_cashflows`, `pv`, `annuity_factor`, `eac`, `straight_line_residual`, `materiality`, `sensitivity`, `sensitivity_delta_check`, `breakeven`, `fisher_real_rate`, `fisher_nominal_rate`, `check_rate_basis`, `energy_saving_plausibility`, `motor_annual_energy_kwh`, `monte_carlo_npc`. Show the cash flow table for at least the preferred and the runner-up option.

**Quality checks**: same horizon for all options; residual value entered as a credit; one discounting convention, real or nominal stated and checked with `check_rate_basis()`; NPC, NPV and incremental NPV named correctly; every result reconciled by a second route (section 4A); input plausibility checked (e.g. implied efficiency behind an energy saving); capital scope confirmed (installation, outage, commissioning); risk costs included for every option (lower for the challenger, not zero); expected number of failures (not probability) for recurrent failures; sunk costs excluded; sensitivity before naming a winner when the difference is small; deliverability checked.

**Output structure**: Lifecycle Cost Analysis or Replacement Business Case templates in `reporting-and-output-guidelines.md`.

**Common errors**: NPV over each option's own life; residual value added as a cost; real costs discounted at a nominal rate; failure probability multiplied by consequence when failures recur; "replace now" recommended without lead-time and outage checks; a 1% modelled difference reported as a clear winner.

**Example applications**: retain vs replace an ageing pump; rewind vs IE4 replacement motor; bogie overhaul vs component exchange; refurbish vs replace a council pool plant; defer a substation transformer replacement. Worked example: `examples/lifecycle-costing-example.md`.

## 1. Decision options

| Option | Meaning | Typical modelling |
|---|---|---|
| Retain (as is) | Continue current regime | Defender cost stream to horizon; residual (often zero) at horizon |
| Repair | Restore function after failure; no life extension | Repair cost on failure; failure rate unchanged |
| Refurbish / overhaul | Restore condition; partial life extension | One-off cost; reset or reduce failure intensity and maintenance; new effective age stated as [ASSUMPTION] |
| Rewind (motors) | Rewind stator; restores function | Rewind cost; efficiency may change (verify with test data); remaining mechanical life unchanged |
| Upgrade | Modify for performance, efficiency or compliance | Capital cost; changed operating/energy costs; possibly changed failure behaviour |
| Replace immediately | Install challenger now | Challenger capex at t = 0; defender disposal |
| Defer replacement | Retain for a defined period then replace | Defender to year k, challenger from k+1 |
| Replace at the optimal time | Choose k minimising PVC over the common horizon | Enumerate k = 0…H (section 6) |

Always include do-minimum (or retain) as the baseline.

## 2. Cost elements

Include where relevant, by year: initial capital; installation, commissioning and transition (temporary works, outages, retraining, spares changeover); maintenance (planned, corrective, overhauls); operating (labour, consumables); energy; inspection and monitoring; failure consequences (repair, downtime/lost service, penalties, safety and environmental exposure valued only by the organisation's approved methods); residual value; disposal and decommissioning; escalation where real prices change relative to general inflation (e.g. energy).

Exclude sunk costs. Avoid double counting (e.g. downtime in both "failure consequence" and "lost production").

## 3. Conventions (state them in every output)

- **Sign**: costs positive; lower present value of cost (PVC) is better. **Residual value is a credit**: enter it as a negative cost at the horizon year. Disposal cost is a positive cost when incurred. (`technical-quality-assurance.md` section 5.)
- **Timing**: capital at the start of the year the asset enters service (t = k); annual costs at the end of each year (t = 1…H). Mid-year discounting is acceptable if stated and used for all options.
- **Real vs nominal**: real costs with a real discount rate, or nominal with nominal — never mixed. Use the organisation's mandated rate (public sector agencies often prescribe one); otherwise test a range and label it [ASSUMPTION].
- **Common study horizon**: every option is evaluated over the same horizon H. Assets with life remaining at H receive a residual value; this is how unequal lives are reconciled.
- **Residual value basis**: straight-line on remaining life is a simple default ([ASSUMPTION]); market or functional value can be used if available. State the basis; test it in sensitivity if it matters.
- **Real vs nominal when not stated**: if costs are held constant and the rate type is not stated, say that the analysis is only consistent if the rate is real (or costs genuinely do not escalate). Converting: real = (1 + nominal) / (1 + inflation) − 1 (`fisher_real_rate()`), not nominal − inflation; nominal = (1 + real)(1 + inflation) − 1 (`fisher_nominal_rate()`).
- **Validate the basis before calculating (v2.1.1)**: the NPC and EAC functions apply whatever single rate they are given and cannot detect a mixed basis. Run `check_rate_basis()` first. It returns INCONSISTENT for a real rate on inflated (nominal) costs, a nominal rate on constant real costs, fixed money amounts discounted at a real rate, nominal escalation inside a real analysis, or a "real" rate computed as nominal − inflation; CONDITIONAL where the rate or cost basis is unstated. Report the status and its reasons; correct an INCONSISTENT basis before presenting results.
- **Escalation in a real analysis**: use only the differential above general inflation (e.g. energy rising faster than CPI); in a nominal analysis compound it with inflation: (1 + e)(1 + i) − 1.
- **Capital scope**: confirm whether quoted capital includes removal, installation, commissioning, outage and modification costs; if unknown, tag it and report the capital break-even (how much higher capital can go before the ranking changes).

## 4. PVC and EAC

- PV = Σ Cₜ (1+r)^−t.
- Annuity factor a(r,n) = (1 − (1+r)^−n)/r (= n if r = 0). EAC = PVC / a(r,n).
- Use **PVC over a common horizon** for replacement timing and for options with different timings.
- Use **EAC** to compare options with different lives only when each option would be repeated like-for-like indefinitely and costs are stable; otherwise prefer the common horizon with residual values.
- Independent check: recompute constant annual streams with the annuity factor and compare with the year-by-year sum.

**Terminology — never interchange:**

| Term | Definition | Better | Typical use |
|---|---|---|---|
| Net present cost (NPC) / PVC | Present value of all costs, net of residual credits | Lower | Comparing options that deliver the same function |
| Net present value (NPV) | Present value of benefits minus costs | Higher | Investment appraisal with monetised benefits |
| Incremental NPV | NPC(base) − NPC(option): the value of switching from base to option | Higher | "Benefit of replacement compared with retaining" (`incremental_npv()`) — it is not the NPV of the option itself |
| Equivalent annual cost (EAC) | NPC ÷ annuity factor | Lower | Expressing NPC per year; comparing unequal lives only under repeatability |
| Undiscounted whole-of-life cost | Capital + Σ annual costs − residual | — | Budget visibility only; overstates future savings relative to capital |

## 4A. Independent calculation reconciliation

Every material lifecycle result is reconciled before it is reported (`reconcile_lifecycle()` raises an error if any check fails):

1. **Two routes for NPC**: closed form (C₀ + A × AF − RV × DFₙ) and a year-by-year discounted sum. They must agree to the dollar.
2. **Two routes for EAC**: NPC ÷ AF, and A + C₀ × CRF − RV × DFₙ × CRF.
3. **Bounds**: with costs positive and r > 0, NPC < undiscounted total; EAC of a no-capital, no-residual option equals its annual cost.
4. **Scenario deltas**: a scenario that changes one annual difference by Δ must move the NPC saving by exactly Δ × AF (`sensitivity_delta_check()`). Example [CALC]: energy +20% on an $11,000/yr energy difference at 7% over 15 years → saving rises by 0.2 × 11,000 × 9.10791 = $20,038.
5. **Break-evens re-substituted**: put each break-even value back into the model and confirm the options tie.
6. **Ranking statement**: say whether the ranking changes anywhere in the tested ranges, and give the switching value (e.g. discount rate at which the next option becomes cheaper, from the incremental IRR).

## 5. Risk costs

- Annual risk cost for a repairable asset = **expected number of failures in the year** × consequence per failure. Expected failures can exceed 1.
- Use **probability of at least one failure** for single, non-repairable events (e.g. probability of a catastrophic failure that ends asset life within the year: 1 − R(t+1)/R(t) for a survivor).
- If failure intensity rises with age, model it explicitly (e.g. linear, power-law from Crow-AMSAA, or Weibull-based) and state the basis as [CALC] from data or [ASSUMPTION].
- Include risk cost for the challenger too (lower, not zero), including early-life failures where relevant.
- Safety and environmental consequences: use the organisation's approved valuation method; otherwise keep them out of the monetised total, report them qualitatively, and let them act as constraints or tie-breakers.

## 6. Replacement timing over a common horizon

Method (`replacement_timing()`):
1. Choose H long enough that the decision is not driven by end effects (typically at least the period over which the defender could plausibly be retained, plus some years of challenger operation).
2. For k = 0…H, build cash flows: defender costs in years 1…k; challenger capex and defender disposal at t = k; challenger costs in years k+1…H; challenger residual credit at H (k = H means retain throughout).
3. Compute PVC(k). The optimal year is the minimum.
4. Examine the shape: a flat region (e.g. k = 0 and k = 1 within 1%) means timing within that window is economically indifferent — decide on deliverability and risk.
5. Sensitivity on r, failure intensity, consequence cost, energy price and residual basis; report whether the optimal year moves.

The marginal-cost (defender-challenger) approach — replace when the defender's cost of one more year exceeds the challenger's EAC — gives the same answer when inputs are consistent and is a useful cross-check, but the enumeration makes the horizon and residual assumptions explicit.

## 7. Repair, refurbish, rewind and upgrade

- Model each as its own cash-flow stream over the same H.
- Refurbishment: state the assumed post-overhaul failure intensity and maintenance cost (from OEM, history of overhauled units, or [ASSUMPTION]) and how much life it adds.
- Rewind: rewinding can affect efficiency; use test data or the repairer's certified process where available, otherwise model efficiency change as an [ASSUMPTION] and test it. Mechanical condition (bearings, shaft, frame) still governs remaining life.
- Upgrade: separate the performance/compliance benefit from cost; if the upgrade is mandatory (regulation, safety), the economic analysis chooses *how*, not *whether*.

## 8. Motor and energy-efficiency comparisons

- Use the **actual operating profile**: hours at each load point, not nameplate rating × hours.
- Electrical input energy = Σ hours × rated shaft power × load fraction / efficiency at that load. Efficiency varies with load; use part-load efficiency from verified data (manufacturer test data to the applicable test method, or measured), labelled [FACT] or [ASSUMPTION].
- Include VSD losses, power factor charges and demand charges only if the tariff includes them.
- Test **electricity tariff** and **discount rate** sensitivity, and report the **break-even tariff** at which the options cost the same.
- **Plausibility of supplied energy figures**: for the same duty, hours and tariff, energy cost is proportional to 1/efficiency, so the supplied costs imply an efficiency ratio (`energy_saving_plausibility()`). A saving far larger than a motor-efficiency change explains (e.g. a 26% saving implying an old efficiency near 71% against 96%) is a prompt to verify load, hours, tariff and whether a drive, resizing or process change is included. Then run the decision with the energy saving set to zero to show whether the ranking depends on it.
- Do not declare a superior option on an immaterial modelled difference (section 10). Energy often dominates total PVC, which makes the *relative* difference look small even when the decision is robust; judge robustness by sensitivity and break-even, not by the percentage alone.

## 9. Sensitivity, scenario and break-even

- **One-at-a-time sensitivity** (`sensitivity()`): vary each key input across a plausible range (state the range and its basis). Report whether the preferred option or optimal year changes. Present as a table or tornado.
- **Scenarios**: coherent combinations (e.g. high energy price + high failure consequence) for strategic choices.
- **Break-even** (`breakeven()`): the input value at which options tie (e.g. tariff, discount rate, failure consequence, capex). Compare it with the plausible range: a break-even far outside the range indicates a robust decision.
- **Uncertainty ranges**: give PVC ranges for the leading options, not single points, when inputs are uncertain.
- **Stress tests that remove a benefit**: set the most doubtful benefit (energy saving, downtime saving) to zero and report whether the preferred option still wins and by how much.
- **Incremental measures**: for the preferred option against each alternative, report incremental capital, annual saving, simple and discounted payback (ignoring residual, say so) and incremental IRR (`incremental_analysis()`).
- **Probabilistic analysis — only when justified**: use Monte Carlo (`monte_carlo_npc()`) when several uncertain inputs interact and each distribution has a stated basis (data, supplier tolerance or structured elicitation). Report P10/P50/P90 NPC and the probability each option is cheapest, with the seed. Do not run it on invented distributions; where no basis exists, use scenarios and break-evens instead, and say why.

## 10. Materiality and confidence

- Default materiality test (`materiality()`): if the PVC difference between the two leading options is below 5% of the smaller PVC, sensitivity analysis is required before naming a cost winner. The threshold is a default; use the organisation's if it has one.
- Also compare the difference with the **incremental** investment and with the uncertainty in the main inputs.
- Outcomes:
  - Difference immaterial **and** ranking changes within plausible ranges → no economic winner; decide on non-cost criteria (risk, deliverability, strategic fit), and say so.
  - Difference immaterial **but** ranking robust across ranges (break-even outside plausible range) → the preferred option can be recommended, with the robustness stated.
  - Difference material and robust → recommend with high confidence.
- Confidence statement: High / Medium / Low, with the reason (data quality, sensitivity results, unmodelled factors).

## 11. Deliverability and non-economic triggers

Before recommending "replace now": procurement and manufacturing lead time, outage windows, funding cycle, resources, approvals. Recommend interim risk controls on the defender for the lead-time period. Non-economic triggers can override the economic result — safety or compliance obligations, capacity or functional obsolescence, unsupported technology, strategic change; state when they do.

Portfolio renewal forecasting: condition-based or survival (e.g. Weibull) curves by asset class rather than book lives; annual renewal profiles with confidence bands and the risk effect of deferral.

## 12. Output checklist

- [ ] Options include retain/do-minimum
- [ ] Horizon, discount rate (real/nominal), timing and sign conventions stated
- [ ] Cash flow table shown for leading options
- [ ] Risk costs from expected failures, for all options
- [ ] Residual values entered as credits, basis stated
- [ ] NPC, NPV and incremental NPV named correctly; undiscounted totals labelled as such
- [ ] Results reconciled by two routes; scenario deltas cross-checked; break-evens re-substituted
- [ ] Input plausibility checked; most doubtful benefit stress-tested at zero
- [ ] Sensitivity on rate, failure intensity, consequence, energy price; break-even where useful
- [ ] Materiality test applied before naming a winner
- [ ] Recommendation, confidence, decision class (A/B/C), deliverability and interim controls
