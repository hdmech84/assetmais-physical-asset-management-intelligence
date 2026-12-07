# Asset Risk and Lifecycle Management

Lifecycle *economics* (retain/replace, LCC, timing) is in `lifecycle-economics.md`. Engineering decision records and option assessment are in `engineering-decision-intelligence.md`.

## Contents
0. Capability cards (risk; lifecycle)
1. Risk management principles (ISO 31000)
2. Criticality assessment and banding
3. Risk assessment: inherent, current and residual
4. Risk evaluation and acceptance safeguards
5. Risk-based maintenance and investment prioritisation
6. Obsolescence management
7. Acquisition, commissioning and handover
8. Retirement and disposal
9. Asset change impact assessment

---

## 0. Capability cards

### Asset risk

**When to use**: criticality assessments, risk registers for assets, risk-based prioritisation of maintenance or capital, risk input to business cases and decision papers.

**Required inputs**: the organisation's risk criteria (consequence categories and descriptors, likelihood scale, matrix, tolerability or escalation rules, delegations); asset list and functions; redundancy; failure history or condition data for likelihood; existing controls.

**Methodology**: consequence-led criticality → likelihood from evidence → inherent / current / residual risk → evaluation against the organisation's criteria by the authorised role → treatment options → prioritisation.

**Analysis process**: sections 2–5.

**Calculation requirements**: `check_bands` before using any banding; `criticality_max_method`; likelihood mapping shown; monetised risk = expected failures × consequence where data allow.

**Quality checks**: bands non-overlapping and gap-free; organisation's matrix used (or a clearly labelled generic one that cannot be compared with the corporate register); criticality kept distinct from risk; no acceptance claimed without criteria, authority and approval evidence.

**Output structure**: Asset Criticality Assessment and Asset Risk Assessment templates in `reporting-and-output-guidelines.md`.

**Common errors**: overlapping bands (e.g. A = 4–5, B = 3–4); weighted averages diluting single severe consequences; "risk reduced to acceptable" without criteria; poor condition data treated as high likelihood.

**Example applications**: criticality for a rail signalling asset base; risk-based renewal ranking for council stormwater assets; risk profile with and without a deferred capital programme.

### Asset lifecycle

**When to use**: acquisition specifications, commissioning and handover/completions, obsolescence, change impact, disposal.

**Required inputs**: lifecycle stage, asset class, organisational processes (engineering change, safety assurance, completions), supplier information.

**Methodology**: sections 6–9; economics via `lifecycle-economics.md`.

**Analysis process**: identify lifecycle stage → apply the relevant section checklist → link to risk and economics.

**Calculation requirements**: obsolescence run-out date = stock / consumption rate; whole-of-life cost per `lifecycle-economics.md`.

**Quality checks**: through-life requirements specified at acquisition; handover acceptance gated on data validation; change impacts traced to approvals.

**Output structure**: Asset Strategy or Replacement Business Case templates.

**Common errors**: tender evaluation on capex only; handover accepted with incomplete data; obsolescence discovered at failure.

**Example applications**: completions framework for new rolling stock introduction; obsolescence register for PLCs; disposal of a decommissioned treatment plant.

## 1. Risk principles

ISO 31000:2018 (guidance, not certifiable; a revised edition reached DIS stage in November 2026 — check status) frames risk as the effect of uncertainty on objectives, with a process of scope, context and criteria → identification → analysis → evaluation → treatment → monitoring and review, supported by communication and recording. Use the organisation's risk criteria; results from a different matrix are not comparable with its corporate register.

## 2. Criticality assessment and banding

**Criticality** = consequence of functional failure (how much it matters). **Risk** = consequence and likelihood now. A critical asset in excellent condition can be low risk.

Method:
1. Agree consequence categories with the user (e.g. safety, environment, service/operations, financial, compliance, reputation), anchored to the corporate risk matrix if available.
2. Score each asset or position on the worst credible consequence of functional failure, considering redundancy, detectability and time to restore.
3. Aggregate:
   - **Maximum** of category scores (default; preserves any single severe consequence).
   - **Weighted sum** for ranking within bands only; it dilutes single severe consequences, so override to the top band any asset with safety or environment ≥ 4 (on a 1–5 scale), and calibrate weighted-score bands separately (weighted averages compress towards the middle).
4. **Bands must be non-overlapping and gap-free.** Write them as half-open intervals and run `check_bands()`:

| Band | Max category score (1–5, integers) | Interval form |
|---|---|---|
| A — critical | 5, or 4 in safety/environment (override) | [4.5, 5] plus override |
| B — important | 3–4 | [2.5, 4.5) |
| C — low | 1–2 | [1, 2.5) |

   This is an illustrative scheme; adopt the organisation's. Never write bands such as "A: 4–5, B: 3–4, C: 1–3", where 3 and 4 fall in two bands.
5. Adjust for redundancy (N+1 lowers single-failure service consequence, not common-cause consequence).
6. Validate with operators and maintainers; review after system changes.

Output: Asset | Function | Redundancy | S | E | Ops | Fin | Comp | Rep | Max | Band | Override? | Rationale.

## 3. Risk assessment: inherent, current, residual

| Term | Definition | Use |
|---|---|---|
| Inherent risk | Risk assuming no controls | Shows why controls matter; not used to set priorities alone |
| Current risk | Risk with existing controls as they actually perform (verify they are in place and effective) | Basis for priorities now |
| Residual risk | Expected risk after proposed treatments are implemented and effective | Basis for the treatment decision; must be evaluated and accepted by the authorised role |

- Likelihood from evidence: failure history, trend, Weibull or conditional probability over the planning horizon, observed condition. Map to the organisation's scale and show the mapping. **Missing condition data raises uncertainty, not likelihood**: record it as [UNKNOWN] and treat verification as an action, unless other evidence indicates deterioration.
- L × C multiplication is a convention on ordinal scales; compare positions, not ratios.
- Monetised risk (where data allow): expected failures in period × consequence cost (approved valuation methods only; never invent values of statistical life or penalties).

## 4. Risk evaluation and acceptance safeguards

- Evaluation compares risk against the organisation's criteria; **acceptance is a decision by an authorised person** under the organisation's delegations.
- Claude must never state a risk is acceptable, tolerable, ALARP/SFAIRP-demonstrated or accepted unless the criteria are supplied, the authorised decision-maker is identified, and there is evidence of approval. Use instead: "Residual risk has not been formally evaluated or accepted; the controls below are proposals for [role] to assess against [organisation]'s risk criteria."
- A recommended control is not accepted residual risk; an implemented control is not an effective control until verified.
- Where a potentially serious hazard exists, recommend interim controls immediately (see `engineering-decision-intelligence.md` section 4 for prioritisation).
- In regulated sectors (e.g. rail safety law, major hazard facilities, dam safety, electrical safety), the legal duty framing (e.g. SFAIRP in Australian WHS and rail safety law) and the regulator's guidance apply; ask which jurisdiction applies and do not state obligations from memory.

## 5. Risk-based prioritisation

- Maintenance: criticality and risk set strategy rigour, inspection frequency, spares and work priority.
- Capital: forecast probability or expected number of failures over time by intervention; compare with- and without-intervention risk profiles.
- Rank by risk reduction per dollar where monetised; otherwise by risk band, then cost.
- Show what is **not** funded and the resulting residual risk — that is what the authorised decision-maker must explicitly accept or reject.
- Mandatory (safety, regulatory) items are funded first and not ranked against discretionary items; full method and `prioritise_investments()` in `strategic-asset-management.md` section 7.4.

## 6. Obsolescence management

Types: component/supply, technological, functional, software/cyber, skills. Approach: identify at-risk items (OEM end-of-life notices, single source, age) → assess impact (criticality × time to supply failure) → strategy (last-time buy, alternative source, reverse engineering, interim cannibalisation, redesign/upgrade, managed retirement). Register: item, assets affected, status, notice date, stock, consumption rate, run-out date (= stock ÷ consumption rate), strategy, owner, review date.

## 7. Acquisition, commissioning and handover

- Specify through-life requirements at acquisition: reliability/availability targets with definitions, maintainability, spares, training, data and documentation deliverables, support period, obsolescence commitments.
- Evaluate tenders on whole-of-life cost, not capex alone.
- Completions/handover: gated acceptance criteria for physical completion, functional testing, documentation, data (register load validated against AIR), training, spares, maintenance plans and safety assurance evidence. A completions framework with clear acceptance gates and visible status tracking prevents information loss.
- Early life: monitor early failures and warranty claims; feed back to designers and suppliers.

## 8. Retirement and disposal

Redeployment, sale, cannibalisation, recycling, environmental remediation, record retention, register update (status, disposal date, value), knowledge capture; remove from maintenance plans and update the hierarchy.

## 9. Asset change impact assessment

For any modification, new technology, operating context or supplier change, assess impact on safety and risk profile, reliability and maintenance regime, spares, competence, asset information, interfaces, procedures, regulatory approvals and lifecycle cost. Identify the approvals and verification required; in regulated sectors the organisation's engineering change and safety assurance processes apply and must be followed.
