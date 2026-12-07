# Example: Lifecycle Costing — Pump Replacement Timing and Motor Rewind vs Replace

Shows a common study horizon, explicit sign and timing conventions, risk costs from expected failures, enumeration of replacement years, sensitivity and break-even, materiality, and deliverability. Fictional, illustrative inputs supplied by the user; every figure is reproduced by `test_example_lifecycle_part_a` and `test_example_lifecycle_part_b`.

## Part A — Retain or replace an 18-year-old process pump

### Inputs [FACT unless tagged]

| Item | Existing pump (defender) | New pump (challenger) |
|---|---|---|
| Capital incl. installation and transition | — | $120,000 |
| Maintenance | $6,000 in year 1, +$800/yr | $3,000 in year 1 of its life, +$300/yr |
| Energy | $40,000/yr | $34,000/yr [ASSUMPTION: OEM duty-point efficiency, not yet verified on site] |
| Expected failures (repairable; expected number per year) | 0.30 in year 1, +0.05/yr | 0.05 in its first year, +0.01/yr |
| Consequence per failure (repair + downtime) | $25,000 | $25,000 |
| Disposal of defender on replacement | $2,000 | — |
| Life | — | 25 years; residual value straight-line [ASSUMPTION] |

Study conventions: common horizon 15 years; real discount rate 5% [FACT: organisation's mandated rate]; real 2026 dollars; costs positive, **residual value a credit (negative cost) at year 15**; capital at the start of the replacement year, annual costs at year end. Risk cost = expected number of failures × consequence (not a probability).

### Results [CALC]

| Replace at start of year | PVC over 15 years | vs optimum |
|---|---|---|
| Now (k = 0) | $530,742 | — |
| Year 2 (k = 1) | $531,962 | +0.2% |
| Year 3 (k = 2) | $535,126 | +0.8% |
| Year 4 (k = 3) | $540,052 | +1.8% |
| Year 6 (k = 5) | $554,529 | +4.5% |
| Year 11 (k = 10) | $611,166 | +15.2% |
| Retain to horizon (k = 15) | $685,052 | +29.1% |

Terminology: these are net present **costs** (lower is better); the difference between two of them is the incremental NPV of switching, not the NPV of either option.

Check of cash flows [CALC]: replace now — t = 0: $120,000 + $2,000 disposal = $122,000; t = 1: $3,000 + $34,000 + 0.05 × $25,000 = $38,250; t = 15: annual $45,950 less residual credit $48,000 (= $120,000 × 10/25) = −$2,050. Retain — t = 1: $6,000 + $40,000 + 0.30 × $25,000 = $53,500. EAC of the optimum: $51,133/yr.

### Sensitivity [CALC]

| Test | Optimal year | PVC replace now | PVC replace year 2 | PVC retain |
|---|---|---|---|---|
| Base (r = 5%) | Now | $530,742 | $531,962 | $685,052 |
| r = 3% | Now | $590,167 | $592,306 | $796,530 |
| r = 7% | Now | $481,826 | $481,862 | $594,788 |
| Failure consequence $12,500 | Year 2 | $516,343 | $515,766 | $606,573 |
| Failure consequence $37,500 | Now | $545,140 | $548,158 | $763,531 |
| Challenger energy $37,000 | Year 2 | $561,880 | $560,244 | $685,052 |
| Challenger energy $40,000 | Year 4 | $593,019 | $588,526 | $685,052 |
| Horizon 10 / 20 years | Now | — | — | — |

Break-even: retaining for the full 15 years only becomes cheaper than replacing now if the new pump's energy cost exceeds about **$48,900/yr** — higher than the existing pump's $40,000, which is implausible.

Reconciliation [CALC]: each PVC was computed by year-by-year cash flows and checked against the timing enumeration; the break-even was re-substituted (challenger energy $48,867/yr gives equal PVC for retain and replace-now).

### Interpretation
- Replacing within the next 1–2 years is economically equivalent (differences < 1%, below the 5% materiality threshold); **the exact year should be set by deliverability**, not by the model.
- Retaining to the horizon is clearly worse (+29%) and stays worse under every test.
- The challenger energy figure is the input that moves the timing most; verify it with the supplier's tested efficiency at the actual duty point.

**Recommendation**: replace the pump at the next planned outage within 12–24 months, subject to lead time. **Decision class B — conditional**: conditions are (1) verified challenger efficiency at the duty point, (2) procurement lead time compatible with the outage plan, (3) interim controls on the existing pump until replacement (vibration route frequency increased; spares confirmed). Confidence: High that replacement beats retention; Medium on exact timing.

## Part B — Rewind the existing 90 kW motor or replace with an IE4 motor

Inputs [FACT unless tagged]: operating profile 6,000 h/yr at 75% load and 2,000 h/yr at 50% load; rewound motor efficiency 94.0% / 93.4% at those loads [ASSUMPTION: test data from the repairer not yet received]; IE4 motor 95.6% / 95.2% [FACT: manufacturer test data]; tariff $0.22/kWh; rewind $9,000 now and another rewind in year 8; IE4 $22,000 installed, 20-year life, residual $5,500 at year 15; horizon 15 years; r = 5%.

[CALC] Input energy = Σ hours × 90 kW × load / efficiency: rewound 527,211 kWh/yr; IE4 518,178 kWh/yr; saving 9,033 kWh/yr.

| Option | PVC (15 yr, r = 5%) |
|---|---|
| Rewind | $1,218,990 |
| IE4 replacement | $1,202,627 |
| Difference | $16,364 in favour of IE4 (1.4% of total PVC) |

The difference is **below the 5% materiality threshold** because energy dominates both totals, so sensitivity was run before choosing:
- Discount rate 3–7% and tariff $0.15–0.30/kWh: IE4 remains cheaper in every case.
- Break-even tariff: **$0.045/kWh** — far below any plausible tariff.

**Recommendation**: replace with IE4. Although the relative difference is small, the ranking is robust to the inputs that drive it. Decision class **B**: confirm the rewound-motor efficiency assumption (if the repairer's test shows ≥ 95% at both loads, re-run). Confidence: High.

## Why this is a good answer
- All options compared over the same 15-year horizon; residual value explicitly a credit.
- Risk costs use the expected number of failures, for both options.
- A flat optimum was reported as indifference, with timing left to deliverability.
- A 1.4% difference was not declared a winner until sensitivity and break-even showed it was robust.
