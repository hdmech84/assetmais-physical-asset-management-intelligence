# Reliability and Maintenance Methodologies

## Contents
0. Capability card
1. Data preparation and ISO 14224 concepts
2. Core metrics: MTBF, MTTF, MTTR, availability
3. Confidence bounds with small samples
4. Failure trend analysis (repairable systems)
5. Weibull analysis with censoring
6. Bad actors and group comparison
7. Structured failure investigation (incl. independent asset investigations and hypothesis verification)
8. Condition evidence: vibration, hydraulic operating point, bearings, lubrication
9. Monitoring frequency and interim monitoring tiers
10. FMEA and FMECA (IEC 60812)
11. Reliability-centred maintenance (RCM)
12. Maintenance strategy selection and PM optimisation
13. Maintenance KPIs

---

## 0. Capability card

**When to use**: reliability metrics, bad-actor analysis, recurrent failures, failure investigations and RCA, condition monitoring design, FMEA/FMECA, RCM, PM interval reviews.

**Required inputs**: failure/work order history with event dates; operating time basis (operating hours, cycles, km) and exposure per asset; item boundary; repair vs downtime definitions; for investigations: symptoms, timeline, operating data, as-found evidence, maintenance history, comparison assets.

**Methodology**: data preparation → metrics with confidence bounds → trend test before constant-rate assumptions → life distribution with censoring → group comparison → structured investigation separating symptom, mode, mechanism, cause and consequence → containment independent of root cause → corrective and preventive actions → monitoring and verification.

**Analysis process**: sections 1–9 in order for data analysis; section 7 for investigations.

**Calculation requirements**: `failure_rate` (exposure basis returned), `mtbf_ci`, `mttr`, `availability`, `laplace_test`, `crow_amsaa`, `weibull_mle` (keeps suspensions), `compare_groups`, `zero_failure_comparator`, `demonstration_exposure`, `expected_failures` vs `prob_at_least_one`, `inspection_interval`, `check_hypothesis`, `check_independent_investigation`, `fmeca_check`, `label_threshold`. Show exposure basis and sample size with every metric.

**Quality checks**: failures separated from PM, inspections, modifications and duplicate WOs; censored units kept; exposure basis stated (operating hours, cycles, km; calendar only when nothing else exists, and said so); trend tested before MTBF is used for prediction; each asset investigated independently, including zero-failure comparators; every hypothesis has confirming and refuting evidence; thresholds labelled with their source; no mechanism stated as confirmed without physical evidence; pump vs motor bearings distinguished; affected vs unaffected compared, with comparator validity checked; containment not waiting for RCA; monitoring recommendations distinguished from approved controls.

**Output structure**: Reliability Analysis, Failure Investigation or FMEA/FMECA templates in `reporting-and-output-guidelines.md`.

**Common errors**: calendar hours used when operating hours exist; MTBF from 2 failures presented as fact; Weibull fitted on failures only; one hypothesis set copied across all assets; a zero-failure asset treated as proof of health; vibration "diagnosis" from one overall reading or one spectral line; %BEP limits quoted as universal; electrical erosion dismissed because no VSD is fitted; bearing damage mode named from a photo of the outer surface; monitoring frequencies or alarm values invented; PM shortened without wear-out evidence.

**Example applications**: recurrent pump bearing failures at a water treatment plant; traction motor bearing failures on a train fleet; conveyor gearbox bad actors at a mine; FMECA for a hospital chilled-water plant. Worked example: `examples/reliability-investigation-example.md`.

## 1. Data preparation and ISO 14224 concepts

- **Boundary**: define what is in and out (e.g. pump including seal and coupling, excluding motor). ISO 14224:2016 (petroleum, petrochemical and natural gas industries; edition 3, confirmed 2022) offers equipment taxonomies, boundary diagrams and data categories; its concepts transfer well to other sectors, but its code lists are not mandatory outside the contexts that adopt it.
- **Data categories (ISO 14224 concepts)**: equipment data (identification, design, operation), failure data (failure mode, failure mechanism, failure cause, detection method, consequence), maintenance data (activity, resources, downtime).
- **Classify work orders**: corrective (failure), preventive, predictive/condition-based, inspection, modification, no-fault-found. Only failures feed failure metrics.
- **Dates**: failure/detection date, not work order created/closed dates.
- **Time basis**: operating hours, cycles, kilometres or starts in preference to calendar time.
- **Censoring**: items still running at the end of the window are right-censored; keep them.
- **One event, one failure**: merge repeat WOs for the same event.

## 2. Core metrics

| Metric | Formula | Notes |
|---|---|---|
| MTBF (repairable) | Total operating time / number of failures | Population: Σ operating time / Σ failures |
| MTTF (non-repairable) | Mean time to failure | Use the fitted distribution mean if censored data exist |
| Failure rate λ | Failures / operating time | Constant only if no trend (section 4) |
| MTTR | Total active repair time / repairs | Active repair ≠ total downtime |
| MDT | Mean downtime per failure incl. logistics and access delay | What operations experience |
| Inherent availability Ai | MTBF / (MTBF + MTTR) | Corrective only, design capability |
| Achieved availability Aa | MTBM / (MTBM + M̄) | Includes preventive maintenance |
| Operational availability Ao | Uptime / (Uptime + Downtime) | What the business experiences |
| Reliability R(t), constant rate | e^(−t/MTBF) | Valid only for constant rate |

State the availability definition used every time (`availability()` returns it).

**Exposure.** A failure rate is meaningless without its exposure: failures ÷ operating hours (or cycles, starts, km, door cycles). Use calendar time only when no operating measure exists, label it, and state the assumption that the asset ran throughout (`failure_rate()` warns on calendar bases). Normalise group comparisons by exposure, never by raw counts. MTTR uses **active repair time** only; logistics, access and waiting time belong in mean downtime (MDT), which is what operations experiences.

## 3. Confidence bounds

Time-truncated data, r failures in total time T, constant rate assumed, two-sided (1−α) bounds:
- Lower MTBF = 2T / χ²(1−α/2; 2r+2)
- Upper MTBF = 2T / χ²(α/2; 2r)
- r = 0: one-sided lower bound 2T / χ²(1−α; 2) only.

Fewer than about 5 failures: report bounds and call the estimate indicative. (`mtbf_ci()`)

- **Zero failures is not proof of health.** A zero-failure asset sharing the pooled rate of its group could show no failures by chance: P(0) = e^(−λ·T) (`zero_failure_comparator()`). Example [CALC]: 4 failures in 36 pump-months pooled → P(0 in 12 months) = 0.26, so a pump with no failures is weak evidence of a real difference.
- **Demonstration takes exposure.** Showing MTBF ≥ target at confidence c with r failures needs T = target × χ²(c; 2r+2) / 2 (`demonstration_exposure()`); with zero failures at 90%, T ≈ 2.30 × target. Verification of corrective actions therefore relies on leading indicators as well as failure-free time.
- **Post hoc selection.** When the "bad actor" was chosen because it looked worst, the chance that *some* unit shows the observed concentration is larger than for a pre-named unit; say so (e.g. 0.11 for a named pump vs 0.33 for any of three).

## 4. Failure trend analysis

Test before assuming a constant rate.

**Laplace test** (time-truncated at T, cumulative event times tᵢ): U = (Σtᵢ/n − T/2) / (T·√(1/(12n))). |U| > 1.96 → significant trend at 95% (positive = deterioration).

**Crow-AMSAA (power-law NHPP)**: N(t) = λt^β; MLE β̂ = n / Σ ln(T/tᵢ), λ̂ = n / T^β̂. β > 1 deteriorating, β < 1 improving.

Report both. If they point the same way but the Laplace test falls short of significance, say "indicative deterioration, not statistically confirmed", increase monitoring, and do not treat it as proof either way. Event-level timestamps are required; summary counts cannot support a trend claim.

## 5. Weibull analysis with censoring

For times to failure of like, non-repairable (or renewed-as-new) items.
- β < 1 early-life (quality, installation, burn-in); β ≈ 1 random; β > 1 wear-out.
- η: characteristic life (63.2% failed). B10: time by which 10% fail.
- Fit by maximum likelihood **including suspensions** (`weibull_mle()`). Discarding suspended units biases life low: in the shipped test scenario (failures at 1,200, 1,900, 2,500, 3,100, 3,700, 4,300 h; suspensions at 2,000, 3,500, 4,500, 5,000 h; `test_U01_weibull_censoring_scenario`), dropping the suspensions reduces η from about 4,290 h to about 3,130 h (−27%). scipy `weibull_min.fit` does not handle censoring.
- Fewer than about 10 failures: treat β as indicative; obtain likelihood-ratio or bootstrap bounds before acting on β near 1.
- Report β, η, B10, n, failures, suspensions, and the method.
- Time-based replacement only makes sense for β > 1 and when failure cost substantially exceeds planned replacement cost. Optimal age replacement: minimise C(T) = [Cp·R(T) + Cf·(1−R(T))] / ∫₀ᵀ R(t)dt numerically.

## 6. Bad actors and group comparison

Rank by failure count, downtime and cost separately; the lists differ. For a suspected bad actor or affected group, compare its share of failures with its share of exposure (`compare_groups()`, conditional binomial). A small p-value shows disproportion relative to exposure, **not cause**. Follow with investigation (section 7).

## 7. Structured failure investigation

### 7.1 Vocabulary (keep these separate)

| Term | Meaning | Example (pump bearing) |
|---|---|---|
| Symptom | What was observed | High vibration alarm, temperature rise, noise |
| Failure mode | How the item failed to perform its function (ISO 14224 concept: the observed manner of failure) | Bearing seizure; abnormal vibration leading to trip |
| Failure mechanism | Physical, chemical or other process that led to failure | Subsurface-initiated fatigue; abrasive wear; electrical erosion |
| Failure cause | Circumstances during design, manufacture, installation, operation or maintenance that led to failure | Misalignment after reinstallation; contaminated grease; operation far from BEP |
| Root cause | Most basic cause which, if corrected, prevents recurrence (often organisational: procedure, competence, design standard) | No alignment tolerance in the reinstallation procedure |
| Consequence | Effect on safety, environment, service, cost | Loss of duty pump; reduced redundancy; unplanned outage |

### 7.2 Investigation sequence

1. **Make safe and contain (immediately, independent of RCA).** If the failure could recur with serious consequence, apply interim controls now: operating restrictions (stay within the OEM allowable flow region), increased monitoring frequency, standby availability checks, spares positioning, defined trip/alarm response. Containment does not wait for root cause.
2. **Preserve evidence.** Quarantine failed components un-cleaned; photograph in situ; retain lubricant samples, filters and fragments; record as-found clearances, alignment and fits before disassembly; secure DCS/SCADA/historian data and maintenance records. Chain of custody for safety-significant events.
3. **Define the problem.** What, where, when, extent, pattern (which assets, positions, operating modes); timeline of events and changes.
4. **Compare affected with unaffected assets.** Same design in other positions or sites, same position with different equipment, before/after a change. Differences in operating point, installation, lubrication practice, supplier batch or maintainer are strong leads.
5. **Generate competing hypotheses** across all cause families (7.3) and record evidence for and against each.
6. **Test hypotheses** with physical evidence: teardown, bearing damage analysis, lubricant analysis, alignment and soft-foot checks, pipe strain checks, operating data, metallurgy where needed.
7. **Confirm the mechanism and root cause** only when physical evidence supports it; otherwise state "suspected" or "most likely" with the evidence still needed.
8. **Permanent corrective and preventive actions**, distinct from containment; include the organisational root cause.
9. **Verify effectiveness**: define the metric (e.g. no repeat failure in N operating hours; vibration trend stable) and the review date.

`investigation_check()` flags structural defects in an investigation record.

### 7.3 Cause families to consider for rotating equipment

- **Lubrication**: wrong grade or viscosity for the operating temperature (inadequate film: low viscosity ratio κ); under-lubrication (metal contact, surface distress); over-greasing (churning, heat, seal damage); relubrication interval or quantity wrong; mixing incompatible thickeners; oxidised, thermally degraded or contaminated oil; wrong oil level or oiler setting.
- **Contamination**: water ingress (washdown, seal failure), particles, process fluid leakage into the bearing housing.
- **Alignment**: shaft misalignment (angular, parallel), thermal growth not allowed for, coupling condition.
- **Soft foot**: base or baseplate distortion when hold-down bolts are tightened.
- **Pipe strain**: piping loads transmitted to the pump casing distorting alignment.
- **Hydraulic conditions**: operation away from the preferred operating region, recirculation, cavitation (NPSH margin), surge, dead-heading, entrained air.
- **Installation**: fits and clearances, mounting damage, incorrect bearing arrangement or preload, damage during transport or storage.
- **Electrical effects**: shaft voltages and bearing currents — most often with variable speed drives, but also circulating currents from magnetic asymmetry (mainly larger motors), static charge, inadequate earthing and stray welding current during maintenance. No VSD lowers the prior probability; it does not exclude the cause. Pump bearings are exposed mainly where the coupling or shaft provides a current path.
- **Operating practices**: frequent starts, running against closed valves, standby units never rotated (false brinelling), changes in duty.
- **Design and manufacture**: bearing selection, housing design, material or heat-treatment defects.

### 7.4 Independent asset investigations

When several assets fail in a similar way, do not assume they share a mechanism.

1. **One hypothesis set per asset in scope**, built from that asset's own evidence (operating point, vibration, history, configuration). Include assets with **no** failures: a zero-failure comparator needs hypotheses for *why* it differs (lower stress, lower exposure, different configuration, latent deterioration not yet detected, or chance — see section 3).
2. **Common causes listed separately** (shared lubrication practice, bearing supply, repair crew, shared system). A common cause predicts evidence on *every* asset that shares it; test it there.
3. **Comparator validity.** A comparator discriminates only if it matches the affected assets in design, service, duty and exposure. Check before relying on it.
4. **Hypothesis matrix fields** (`check_hypothesis()`): asset; potential root cause; expected physical mechanism; required evidence; confirms if; **refutes if**; status.
5. **Status ladder**: SUSPECTED → PROBABLE (supporting evidence, competitors not yet excluded) → CONFIRMED (physical evidence of the mechanism + causal condition measured outside its limit + competing hypotheses tested + explains differences between assets) → VERIFIED EFFECTIVE (corrective action implemented, leading indicators stable, no recurrence over a defined exposure). REFUTED when the refuting evidence is found.

`check_independent_investigation()` flags missing per-asset sets, copied sets and common causes without refutation criteria.

### 7.5 Pump bearings versus motor bearings

They are different components with different loads, lubrication regimes, maintainers and evidence:
- Identify which bearing failed (pump drive-end/non-drive-end, motor drive-end/non-drive-end) from the work order and the physical part, not from the description "pump failure".
- Pump bearings are loaded by hydraulic radial and axial forces that vary with operating point; motor bearings are more exposed to electrical effects (shaft currents with VSDs) and to coupling and belt loads.
- Count and analyse them separately; mixing them hides patterns and leads to the wrong corrective action (e.g. operating-point changes for an electrical-erosion problem).

## 8. Condition evidence

### 8.1 Vibration

- Never diagnose a failure mechanism from one vibration measurement. An overall value supports screening and escalation only.
- Interpretation needs: **frequency content** (spectrum; e.g. 1×, 2×, bearing defect frequencies, vane pass), **amplitude** and its **trend**, **phase** (between locations and directions), **direction** (horizontal, vertical, axial), **measurement location** (which bearing housing, pump or motor), and **operating conditions** at the time (speed, flow, load, temperature).
- **Phase**: phase relationships can help distinguish, for example, unbalance from misalignment or looseness, but only with consistent transducer placement, a reliable reference, comparable operating conditions and spectral evidence. Treat phase-based conclusions as supporting evidence requiring confirmation, not as a stand-alone diagnosis.
- **Thresholds**: severity zones in general machinery vibration standards (e.g. the ISO 20816 series, which replaced ISO 10816 parts — verify the applicable part and edition for the machine type) and generic charts are **screening guidance** unless the OEM, the applicable standard part, or site criteria set limits for this machine. Say which source a threshold comes from (`vibration_screen()`).
- Trend against the machine's own baseline is usually more informative than an absolute value.

**Interpretation cautions** (no single spectral line is diagnostic):

| Observation | Consistent with | Also consistent with — do not conclude without |
|---|---|---|
| 1× running speed dominant | Unbalance (typically radial dominant, low axial) | Misalignment, bent shaft, eccentricity, resonance — phase and directional data needed |
| 2× and/or 1× with elevated axial | Misalignment (angular or parallel) | Looseness, coupling issues — confirm with phase across the coupling and alignment measurement |
| Sub-synchronous components | Rub, looseness, hydraulic instability at low flow | **Cage frequency (FTF) of rolling bearings is itself sub-synchronous (≈ 0.4× speed)** |
| Non-integer high-frequency peaks with harmonics/sidebands | Rolling bearing defects (BPFO, BPFI, BSF, FTF) | Only if calculated from the **actual bearing designation**; envelope/demodulation needed for early detection |
| Broadband high-frequency energy | Cavitation | Turbulence, recirculation, other flow noise — confirm with NPSH data and impeller inspection |
| Vane-pass frequency elevated | Hydraulic excitation, off-design operation | Impeller/volute clearance issues |

Monitoring tiers: see section 9.1.

### 8.2 Hydraulic operating point

- Use the manufacturer's **preferred operating region (POR)** and **allowable operating region (AOR)** for the specific pump (from the OEM curve or datasheet). Industry guidance such as ANSI/HI 9.6.3 describes how these regions are defined; values depend on pump type, specific speed and suction energy.
- Percentages of best efficiency point flow (e.g. "70–120% of BEP") are **illustrative only** unless supported by the pump-specific information. Do not present them as limits.
- Establish the actual operating point from measured flow, head and power, not from the design duty. Operation at low flow can cause recirculation, temperature rise and increased radial loads; high flow can reduce NPSH margin and cause cavitation.
- **Radial and axial loads.** Radial load on volute pumps is generally lowest near BEP and rises on both sides. Axial thrust *changes* with flow; its direction and size depend on design (balance holes, balance lines, wear-ring clearance), and worn wear rings can increase it. Do not state that thrust rises with flow without design data.
- **NPSH.** The OEM's NPSHr is normally NPSH3 (the point at which head has already fallen 3%); cavitation starts above it. Compare NPSHa with NPSH3 plus a margin from the OEM or applicable guidance (e.g. ANSI/HI 9.6.1), which is pump- and service-specific. Cavitation damage is confirmed on the impeller and from hydraulic data; its effect on bearings is indirect (unsteady loads).
- **Scope of standards.** API 610 / ISO 13709 apply to petroleum, petrochemical and natural gas industry pumps; for general industrial pumps the OEM curve and HI guidance are usually the applicable basis.

### 8.3 Rolling bearing damage

- ISO 15243:2017 (edition 2; confirmed 2022 and listed for revision) classifies rolling bearing damage and failure modes by appearance and likely causes; its main mode groups are fatigue, wear, corrosion, electrical erosion, plastic deformation, and fracture and cracking. It covers well-defined damage forms identifiable by appearance; cross-sectioning and metallurgical analysis are outside its scope.
- A damage mode can be classified only from **physical examination** of the failed bearing (raceways, rolling elements, cage), preferably un-cleaned and with mounting history. Do not state a confirmed damage mechanism from symptoms, vibration data or work order text alone; say "suspected" and specify the examination required.
- Secondary damage often obscures primary damage; examine early-stage bearings from the same population where possible.

ISO 15243 main modes and sub-modes [REFERENCE, cited by structure; check the current edition]:

| Mode | Sub-modes |
|---|---|
| Fatigue | Subsurface-initiated; surface-initiated (often lubrication- or contamination-related) |
| Wear | Abrasive; adhesive (smearing) |
| Corrosion | Moisture corrosion; frictional corrosion (fretting corrosion, false brinelling) |
| Electrical erosion | Excessive current (craters); current leakage (frosting, fluting) |
| Plastic deformation | Overload deformation; indentation from debris; **indentation from handling** (relevant to repair and installation causes) |
| Fracture and cracking | Forced fracture; fatigue fracture; thermal cracking |

**Running-path patterns** (general bearing failure analysis practice): path offset axially → axial load; two opposed load zones on the stationary ring → oval or pinched housing; load zone around the full circumference of the stationary ring → rotating load (e.g. unbalance); skewed path → misalignment. Patterns indicate a mechanism; they rarely prove a cause on their own.

### 8.4 Lubrication and contamination evidence

| Evidence | Tests | What it discriminates |
|---|---|---|
| Oil sample | Viscosity at 40 °C; water (Karl Fischer); particle count (ISO 4406); wear metals (spectrometry); ferrography; oxidation / acid number | Wrong grade, degradation, water ingress, particle contamination, active wear |
| Grease sample | Consistency; water; contaminants; wear metals; thickener identification | Over/under-greasing, incompatible mixing, contamination |
| Regime audit | Specified vs actual grade, interval, quantity; oiler settings; storage and handling | Practice deficiency vs component-specific cause |
| Seals and breathers | Condition of lip seals, isolators, breathers; washdown exposure | Ingress path |

Compare the regime across affected and unaffected assets; a shared regime with a clean comparator weakens a site-wide lubrication cause only if the comparator is valid.

## 9. Monitoring frequency

Monitoring frequency is derived, not standard. It depends on:
- **Criticality**: consequence of failure and redundancy (how much warning is needed).
- **Failure progression**: the P-F interval (time from detectable potential failure to functional failure) for the specific mode and detection technique; the interval varies with mode and operating conditions.
- **Warning time needed**: lead time to plan and execute intervention (parts, access, outage).
- **Instrumentation**: route-based portable data collection vs permanently installed online monitoring; detection capability of the technique for the mode.

Working rule: inspection interval ≤ (P-F interval − time needed to act) / n, where n is the number of detection opportunities wanted within the window (commonly 2 or more for critical assets; a single opportunity accepts a higher risk of missing the onset). If P-F is short or unknown and consequences are high, consider online monitoring or a different strategy. State P-F as [ESTIMATE] unless measured (`inspection_interval()`). Never quote a "current" monitoring frequency that was not supplied.

### 9.0 How the parameters relate (v2.1.1)

| Parameter | Meaning | Where it comes from | Effect on the interval |
|---|---|---|---|
| **P-F interval** | Time from the point a degradation becomes detectable (P) to functional failure (F), for one failure mode and one technique | Measured degradation trends on this or similar assets; OEM or published experience as [ESTIMATE] | Longer P-F permits a longer interval |
| **Detection threshold** (alert level) | The level at which a reading is declared a potential failure — it *defines* P | OEM limit, site procedure, or the asset's own measured baseline | A higher (less sensitive) threshold moves P later and **shortens** the usable P-F interval; fix thresholds before deriving the interval |
| **Required response time** | Detect → analyse → plan → obtain parts and access → act, before F | Site planning lead times, spares and outage arrangements | Subtracted from P-F: usable window W = P-F − response time |
| **Detection probability per inspection (p)** | Chance one inspection detects an existing potential failure | Technique capability, measurement point, analyst competence; usually [ESTIMATE] | Lower p needs more inspections in W |
| **Required confidence (C)** | Probability the degradation is detected within W, set from criticality and the organisation's risk criteria | Organisation's decision, not a default | Higher C needs more inspections |
| **Inspection interval (I)** | Time between inspections | Derived | I = W / n |

Number of inspections needed: n = ⌈ln(1 − C) / ln(1 − p)⌉ (independent detections assumed), because the onset can fall just after an inspection and only ⌊W / I⌋ inspections are then guaranteed inside the window. Achieved confidence = 1 − (1 − p)ⁿ. Use `monitoring_interval()`; every input carries its basis (measured, OEM, standard, site, ESTIMATE, ILLUSTRATIVE), and the result is provisional while P-F or p are estimates. If W ≤ 0, periodic inspection cannot give warning: consider continuous monitoring, a shorter response time, or a different strategy.

**Thresholds — order of authority.** (1) OEM limits for the specific machine; (2) site procedures and engineering-authority approved values; (3) a named standard used as screening guidance (edition and machine class checked); (4) until those exist, the asset's own measured baseline at recorded operating conditions (speed, load, flow, measurement point, date). Site and baseline alert and alarm values may be tighter than OEM limits, not looser, without OEM or engineering-authority approval. Tiers must be ordered (alert < alarm < danger for rising measures). Check a tier set with `check_monitoring_tiers()`. No universal threshold or interval is given in this skill; any example value is [ILLUSTRATIVE].

### 9.1 Interim monitoring tiers

Define the **structure** now; take the **values** from OEM limits, site procedures or, until those exist, each asset's own measured baseline (label which).

| Tier | Trigger (values from OEM / site / baseline) | Action | Responsible → informed |
|---|---|---|---|
| Baseline | Initial survey | Record spectra, envelope, temperature, operating point | Condition monitoring analyst |
| Alert | Rise above baseline by a site-set amount; new defect frequency | Increase frequency; analyst review within a set time | Analyst → reliability engineer |
| Alarm | OEM/site alarm limit; defect harmonics or rising trend | Plan intervention (planned change-out preserves evidence); check spares | Reliability engineer → planner; operations informed |
| Danger | OEM/site trip limit; rapid temperature rise; abnormal noise; leakage | Stop or change over per site procedure | Operations shift supervisor (stop authority) |

**Recommendation versus approved control.** Monitoring tiers and operating restrictions proposed in an analysis are *recommendations*. They become approved controls only when risk-assessed against the organisation's matrix, approved by the authorised role, put through management of change where operation changes, recorded and communicated, with a review date. State the status of each.

## 10. FMEA and FMECA (IEC 60812)

IEC 60812:2018 (edition 3, stability date 2029) describes FMEA and FMECA and permits several criticality approaches (including RPN, criticality matrices and action priority). Present method choices without quoting the standard.

Worksheet: Item/function | Functional failure | Failure mode | Mechanism | Cause | Local effect | End effect | Detection | S | O | D | Criticality/RPN | Action | Owner | Revised S/O/D.

- Define S, O, D scales before scoring and anchor severity to the organisation's consequence categories.
- RPN = S×O×D multiplies ordinal scores; identical RPNs can hide different risks and high-severity modes can rank low. Flag any mode with top-band severity regardless of RPN, or use an S-O matrix / action priority.
- Quantitative criticality numbers need failure-rate data and a defined model; never invent rates.
- Link FMECA severity to the asset criticality scheme (`asset-risk-and-lifecycle-management.md` section 2) so that strategy rigour and FMECA priorities agree.
- `fmeca_check()` flags top-severity modes ranked low by RPN and quantitative criticality without a rate source.

## 11. RCM

Seven questions (consistent with SAE JA1011 criteria): functions and performance standards in context; functional failures; failure modes; effects; consequences (hidden, safety/environmental, operational, non-operational); proactive tasks and intervals; default actions.

Task logic: detectable potential failure with usable P-F interval → condition-based task (section 9); age-related wear-out with most items surviving to it (β > 1) → scheduled restoration/discard; hidden function → failure-finding (interval from required availability); no worthwhile task → redesign where safety/environmental consequences are unacceptable, otherwise run-to-failure only where consequences and the organisation's risk criteria permit, via its engineering authority process.

## 12. Strategy selection and PM optimisation

| Strategy | Fits when |
|---|---|
| Run to failure | Low consequence, no hidden function, failure cheaper than prevention, permitted by risk criteria |
| Time/usage-based | Demonstrated wear-out (β > 1), predictable life, inexpensive task |
| Condition-based | Detectable degradation, adequate P-F interval, cost-effective monitoring |
| Failure-finding | Hidden failures of protective functions |
| Redesign | Unacceptable consequences with no effective task |

PMO: map each task to the failure modes it addresses; remove duplicate/non-value tasks; adjust intervals to evidence (failure history, as-found condition, OEM guidance, P-F knowledge); identify modes with no task.

## 13. Maintenance KPIs

Define each KPI with the full field set in `strategic-asset-management.md` section 7, and pair compliance measures with the maintenance effectiveness measures in section 7.2 of that file. Common examples (targets set by the organisation; quote external benchmarks only with a named source such as SMRP metrics and a caveat on comparability):

| KPI | Formula | Denominator note |
|---|---|---|
| PM compliance | PM WOs completed within tolerance / PM WOs **due** in period | Not "scheduled" or "raised"; define tolerance |
| Planned work % | Planned hours / total maintenance hours | Define "planned" |
| Schedule compliance | Scheduled work completed / work scheduled in period | |
| Backlog | Ready backlog hours / weekly crew capacity hours | Crew-weeks |
| Repeat failure rate | Failures recurring on same asset and mode within N days / failures | State N |
| Maintenance cost / RAV | Annual maintenance cost / replacement asset value | Like-for-like only |
