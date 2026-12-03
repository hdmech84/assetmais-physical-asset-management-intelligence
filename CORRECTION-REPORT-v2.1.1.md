# AssetMAIS Physical Asset Management Intelligence — v2.1.1 Correction Report

Date: 3 December 2026. Release type: targeted correction of v2.1.0. Scope not expanded; the eight capability areas, skill name, description, licence and brand rules are unchanged. This report makes no score, pass or certification claim.

## Summary

Six findings from the independent review of v2.1.0 were addressed, each with library support, reference guidance and regression tests. Two pre-existing defects found while testing were also fixed. The automated suite now passes 87/87 (v2.1.0 as shipped: 60/61). No v2.1.0 function signature or result changes; the Test 3 lifecycle results are re-checked unchanged (C Replace NPC $427,476.27 at 7%).

## Findings and corrections

| # | Finding | Correction | Where | Tests |
|---|---|---|---|---|
| 1 | Duplicate Backlog Age KPI blended open and resolved candidates | Two measures with matching definitions, formulas and denominators: median age of candidates unresolved as at the reporting date (denominator: candidates flagged on or before that date with no decision on or before it); median resolution time of candidates resolved in the period (denominator: candidates with a decision dated in the period). Empty denominator returns undefined, not zero | `duplicate_backlog_measures()`; data reference §2.2; strategic reference §7.3 | R1a–R1d |
| 2 | Monitoring-frequency methodology too thin | New §9.0 relating P-F interval, detection threshold, required response time, detection probability, required confidence and inspection interval (W = P-F − response time; n = ⌈ln(1−C)/ln(1−p)⌉; I = W/n); threshold order of authority (OEM → site → named standard as screening → measured baseline with recorded conditions); site values may be tighter than OEM, not looser. No universal thresholds or intervals | `monitoring_interval()`, `check_monitoring_tiers()`; reliability reference §9.0 | R2a–R2f |
| 3 | Option A compatibility gate recorded PASS because no hardware changed | "No hardware change" is never on its own a PASS. Procedural and maintenance changes need affected operational interfaces identified and an evidenced confirmation by a named role; otherwise UNKNOWN; adverse effect → FAIL | `compatibility_gate()`; decision reference §5.1, §5.7 | R3a–R3d |
| 4 | KPI-05 Risk-Based Strategy Coverage counted unevidenced strategies | Counts a critical asset only with evidenced criticality assessment, failure-mode analysis (reference and method) and documented review within the organisation's review period; unique critical assets as denominator; exclusions reported with reasons | `risk_based_strategy_coverage()`; strategic reference §7.2A | R4a–R4c |
| 5 | Input integrity: Test 5 prompt discrepancy | Investigated (below). Skill now requires an input completeness check and a requirement-to-section trace, and precise description of possible truncation | `input_completeness_check()`, `requirement_traceability()`; SKILL.md step 1 and final-QC item 1 | R5a–R5c |
| 6 | Real vs nominal discount rate and inflation consistency | Library review: NPC/EAC functions apply any single rate and could not detect a mixed basis; `fisher_real_rate()` was correct. Added `check_rate_basis()` (INCONSISTENT for a real rate on inflated costs, a nominal rate on constant real costs, fixed money amounts at a real rate, nominal escalation in a real analysis, or a "real" rate computed as nominal − inflation; CONDITIONAL when a basis is unstated) and `fisher_nominal_rate()` | Library; lifecycle reference §3 | R6a–R6e |

## Finding 5 — Test 5 prompt investigation

- The brief was received as one file: 15,073 characters, 387 lines.
- Its last line is the Test 5 item "Apply ISO 55000/55001 principles appropriately", with no full stop and no trailing newline. Every other line ends in punctuation.
- That sentence is grammatically complete. The validation report's own note was factual ("without a closing full stop"), but the chat hand-off said the brief "appears to stop mid-sentence", which overstated it. Whether anything followed cannot be determined from the file.
- All 15 numbered Test 5 requirements and all 3 "Important" items received were answered. Requirement 7 (data and information programme) had been covered only as one bullet; it now has its own section (5.9A).
- Report corrections: brief-integrity note rewritten; requirement trace added (5.16, checked complete with `requirement_traceability()`); KPI-05 strengthened. A full rerun was not needed. If further Test 5 requirements were intended, they were not received.

## Other validation-report corrections

- Test 1: KPI-08 split into KPI-08 (unresolved candidate age) and KPI-09 (resolution time).
- Test 2: monitoring interval method strengthened (2.12); no interval or threshold proposed, as none of the inputs were supplied.
- Test 3: rate-basis check added — CONDITIONAL (rate basis unstated, constant costs). Results unchanged.
- Test 4: Option A compatibility gate changed from PASS to UNKNOWN, with the reason; action R4-3 now waits for interface confirmation. Option selection remains class C.

## Pre-existing defects fixed

- `gated_decision_matrix()` raised `ZeroDivisionError` when a weight perturbation removed all weight (e.g. one criterion). That perturbation is now skipped; other results unchanged (R3e).
- Static test S01 failed on the quoted YAML `name:` value in SKILL.md frontmatter (valid YAML). The test now strips quotes; the frontmatter is unchanged.

## Files changed

| File | Change |
|---|---|
| `SKILL.md` | Version 2.1.1; input integrity in step 1; final-QC item 1; library table |
| `scripts/assetmais_calc.py` | Version 2.1.1; nine new functions; matrix zero-weight guard; FINAL_QC item 1 text |
| `references/asset-data-and-information-management.md` | §2.2 duplicate timeliness measures |
| `references/reliability-and-maintenance-methodologies.md` | New §9.0 |
| `references/engineering-decision-intelligence.md` | §5.1 compatibility gate rule; §5.7 step 2 |
| `references/strategic-asset-management.md` | New §7.2A; §7.3 rows |
| `references/lifecycle-economics.md` | §3 rate-basis check and escalation; capability card |
| `references/technical-quality-assurance.md` | Error classes E17–E22 |
| `tests/test_v211_regressions.py` | New: 26 tests |
| `tests/run_all.py` | Runs the new module |
| `tests/test_package_static.py` | S01 quote handling; S04 version 2.1.1 |
| `CHANGELOG.md` | v2.1.1 entry |
| `README.md` | Version; this report listed |
| `CORRECTION-REPORT-v2.1.1.md` | New: this report |

## Tests executed

`python tests/run_all.py` — 87/87 passed: package static 12, original regression 35, edge cases 14, v2.1.1 regressions 26. Run on the working copy and again from the unzipped package.

## Limitations

The automated suite tests the library, the shipped guidance text and the worked examples. It does not test live Claude responses; those need the live-response protocol in `tests/live/live-test-protocol.md`, re-run by an independent reviewer.
