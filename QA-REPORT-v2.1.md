# Quality Assurance Report — AssetMAIS Physical Asset Management Intelligence v2.1.0

Date: 3 December 2026 · Baseline: v2.0.0 (validation mean 9.34/10 across five live tests)

## 1. Summary

v2.1.0 makes targeted changes to the skill's instructions, decision logic, calculation controls and reference material. It does not expand scope. Every change traces to a defect or weakness found in the five validation tests, or to a defect found in the v2.0.0 package during review.

| Validation level | Result | What it shows |
|---|---|---|
| 1. Static (structure, metadata, links, versions, example claims) | **8/8 pass** | Package is well-formed and uploadable; every example's "checked automatically" claim points to a real test |
| 2. Numerical (library unit tests) | **4/4 pass** | New reliability, availability and interval functions reproduce independent results |
| 3. Automated scenarios (T1–T5 regressions, 6 worked examples, 14 edge cases) | **49/49 pass** | Library reproduces every verified figure from the validation round and enforces the new controls |
| 4. Live Claude responses | **Not run** | Not demonstrated by levels 1–3. Protocol, prompts and rubric supplied in `tests/live/live-test-protocol.md` |

**Total automated: 61/61 pass** (`python tests/run_all.py`, 0.7 s).

**No claim of a 10/10 score is made for v2.1.** The automated suite shows that the controls exist and work. Whether Claude applies them in live answers has to be measured with the level-4 protocol.

**Before vs after:** the same 49 regression and edge-case tests run against the v2.0.0 library pass 10/49. All 10 tests that v2.0.0 passes also pass on v2.1.0, so no previous results changed. The 39 failures are controls that did not exist in v2.0.0.

## 2. Traceability: validation finding → change → verification

| # | Finding (test) | Change | Where | Verified by |
|---|---|---|---|---|
| F1 | Supplied "100 unique assets" turned into a 100–120 range (T1) | Scenario integrity rule. Supplied counts are the basis, and mapping uncertainty is reported separately. Data that contradict a supplied fact are flagged, not overwritten | SKILL.md rule 1; data ref 2.1; `uniqueness_measures()` | `test_T1_uniqueness_respects_supplied_count`, `test_EC01_…` |
| F2 | Illustrative calculation 102/120 inconsistent with its own segments (T1) | Partition invariant; worked examples must state every assumption | SKILL.md rule 2; QA ref E12; `check_partition()`, `completeness_record_vs_asset()` | `test_T1_reconciliation_catches_102`, `test_T1_record_vs_asset_completeness` |
| F3 | Record-level vs asset-level completeness not explained (T1) | Unified dimension framework with numerator, denominator and level; invariant | Data ref 4, 4.1; `DQ_DIMENSIONS` | `test_T1_*`, `test_example_register_assessment` |
| F4 | Conflicting duplicate values had no defined completeness treatment (T1) | Raw vs resolved completeness, with consistency as a separate measure | Data ref 4.2 | `test_T1_conflict_variant`, `test_EC14_…` |
| F5 | Candidate vs confirmed duplicates undefined (T1) | Status lifecycle; confirmation needs an owner and evidence, never a score alone | Data ref 2.2; `validate_duplicate_decision()` | `test_T1_duplicate_lifecycle_rules`, `test_EC11_…` |
| F6 | Library uniqueness was ID-based only and blind to cross-ID duplicates (T1, v2.0 library) | ID uniqueness and asset uniqueness reported separately | Data ref 4.3; `data_quality()`, `uniqueness_measures()` | `test_example_register_assessment` (78.6–85.7%) |
| F7 | History and finance on merge not addressed (T1) | Merge/retire procedure: re-link, de-duplicate events, finance reconciliation, never delete | Data ref 2.3 | `test_T1_duplicate_lifecycle_rules` |
| F8 | Accuracy measurable without independence (risk) | Independent verification required; register self-comparison refused | SKILL.md rule 6; data ref 4.4; `accuracy_from_verification()` | `test_EC07_…` |
| F9 | Zero-failure pump C had no hypothesis set; no refutation criteria (T2) | Independent per-asset investigations; hypothesis matrix with "refutes if"; status ladder | SKILL.md rule 7; reliability ref 7.4; `check_hypothesis()`, `check_independent_investigation()` | `test_T2_independent_investigations_required`, `test_T2_confirmation_requires_physical_evidence` |
| F10 | Unlabelled illustrative values ("monthly to weekly", bad-actor rule) (T2) | [ILLUSTRATIVE] tag; thresholds must carry a source | SKILL.md rules 2–3; `label_threshold()`; QA ref E13 | `test_T2_thresholds_labelled`, `test_EC06_…` |
| F11 | No alert/alarm tiers, owners or decision criteria; recommendations not separated from approved controls (T2) | Interim monitoring tiers (structure now, values from OEM, site or baseline); recommendation vs approved control | Reliability ref 9.1 | Rubric T2 (level 4) |
| F12 | Technical inaccuracies (T2): electrical erosion tied to VSDs only; handling indentation omitted; 1×/2× oversimplified; sub-synchronous content without FTF; broadband treated as diagnostic of cavitation; axial thrust "rises"; NPSHr not identified as NPSH3; API 610 scope; lubrication mechanisms incomplete | Corrected text and interpretation-caution table | Reliability ref 7.3, 8.1–8.4 | Rubric T2 (level 4); reference review |
| F13 | Zero failures treated as weak but unquantified evidence (T2) | Chance of zero at the pooled rate; demonstration exposure; post hoc selection | Reliability ref 3; `zero_failure_comparator()`, `demonstration_exposure()` | `test_T2_zero_failure_comparator` (0.264), `test_T2_demonstration_exposure` (55.26) |
| F14 | Lifecycle reconciliation was manual (T3) | Formal two-route reconciliation; scenario delta checks; break-even re-substitution | Lifecycle ref 4A; `reconcile_lifecycle()`, `sensitivity_delta_check()` | `test_T3_npc_eac_reconciled`, `test_T3_delta_cross_checks` |
| F15 | NPC / NPV / incremental NPV terminology risk (T3) | Terminology table; `incremental_npv()` labelled | Lifecycle ref 4 | `test_T3_incremental` |
| F16 | Implausibly large energy saving accepted without challenge in v2.0 workflow (T3) | Implied-efficiency plausibility check; zero-benefit stress test | Lifecycle ref 8, 9; `energy_saving_plausibility()` | `test_T3_energy_plausibility_flag`, `test_T3_zero_energy_saving_stress` |
| F17 | Probabilistic analysis guidance absent (T3) | Monte Carlo only with a stated basis; seeded; P(cheapest) and P10/P50/P90 | Lifecycle ref 9; `monte_carlo_npc()` | `test_EC08_…` |
| F18 | Safety handled as a gate in the answer but not codified (T4) | Three tiers of criteria; failed gate excludes regardless of score; unknown gate means conditional | SKILL.md rule 5; decision ref 5.1; `gated_decision_matrix()` | `test_T4_safety_gate_non_compensatory`, `test_EC04_…`, `test_example_decision_gate_crane` |
| F19 | Ranking stability and evidence confidence not systematic (T4) | Margin, switching weights, Low-confidence score perturbation, "discriminating" verdict; midpoint artefact warning | Decision ref 5.2–5.4 | `test_T4_matrix_scores_and_stability`, `test_EC05_…` |
| F20 | Interfaces and right-side vs wrong-side failures (T4) | Interface checklist with owner and verification; safety-function failure classes | Decision ref 5.5–5.6; `check_interfaces()` | Rubric T4 (level 4) |
| F21 | KPIs not classified leading or lagging; PM compliance without effectiveness pairing (T5) | `indicator_type` field required; set-level balance and effectiveness checks; effectiveness measure set | Strategy ref 7.1–7.2; `validate_kpi()`, `kpi_set_check()` | `test_T5_kpi_*`, `test_example_strategic_programme` |
| F22 | Data quality KPIs, investment prioritisation, alignment tests thin (T5) | DQ KPI set; mandatory-first risk-per-dollar method with unfunded risk; price-basis and horizon alignment tests | Strategy ref 2.1, 7.3, 7.4; `prioritise_investments()`, `alignment_check()` | `test_EC13_…`, `test_T5_alignment_and_benefits` |
| F23 | Benefits attribution and double counting not controlled (T5) | Benefits governance; overlap check | Strategy ref 8; `benefits_overlap_check()` | `test_T5_alignment_and_benefits` |
| F24 | Implementation practicality (T5) | Measure-first gate; use-based acceptance criteria; capacity as a gate entry criterion; 90-day contents | Strategy ref 6 | Rubric T5 (level 4) |
| F25 | Reviewer critique containing a false statement (T2 follow-up) | Restatements checked against the record before acceptance | SKILL.md rule 1; QA ref E15; `scenario_integrity()` | `test_EC09_critique_misstates_scenario` |
| F26 | No mandatory end-of-response QC (all tests) | 8-point final quality control | SKILL.md; QA ref 10; `FINAL_QC`, `response_lint()` | `test_S07_final_qc_present`, `test_EC10_response_lint`, `test_S08_examples_pass_response_lint` |

## 3. Defects found in the v2.0.0 package itself

| Defect | Effect | Resolution |
|---|---|---|
| Examples and references cited "automated scenarios S04–S15" and a `register_example.csv` test dataset, **none of which were in the package** | Claims of automated checking could not be verified by anyone receiving the skill | Real suite shipped. Every example now names an existing test, and `test_S05_examples_claims_are_backed` enforces this. All v2.0 example figures were reproduced exactly before any change was made |
| Weibull censoring illustration quoted η values from an unshipped dataset | Figure not reproducible | Replaced with a shipped dataset (η 4,286 h vs 3,129 h, −27%), checked in `test_U01_…` |
| `data_quality()` reported only ID-based uniqueness | Cross-ID duplicates invisible | Added asset-uniqueness range; existing keys unchanged |
| Reliability example recommended monitoring "from monthly to weekly" with no supplied baseline | An illustrative value presented as fact (the T2 defect, in the model answer itself) | Replaced with a sourced tier structure |
| `__pycache__` folder shipped | Clutter; Python-version specific | Removed from the package |

## 4. Errors caught during v2.1 development

The new controls caught two errors in my own v2.1 edits before release:

1. A sentence added to the reliability example said the comparator pumps would show ≤ 1 failure "fairly often by chance". Calculated, the probability is 5e⁻⁴ ≈ **9.2%**: unusual, not frequent. The text was corrected and the figure is now asserted in `test_example_reliability_investigation`.
2. A sentence added to the register example gave install-date record-level completeness as 11/14. The library gives **10/14 (71.4%)**. The text was corrected and the figure is asserted in `test_example_register_assessment`.

Both were prose figures written without running the calculation, which is the error class v2.1 targets (QA E12; final QC item 3). They show the controls working, and also show why the live-response tests are still needed.

The first version of `response_lint()` produced false positives: "verified effective", the references' own "do not write" tables, and measured vibration readings. It was made sentence-aware: claims are skipped in negated sentences, and vibration values are flagged only when used as a limit without a source. Worked examples now lint clean (enforced by `test_S08_…`). The remaining hits are the deliberate counter-examples in two references.

## 5. Compatibility

- Skill name, folder name, licence, identity, brand rules and capability areas are unchanged.
- All v2.0 library functions are retained with unchanged results. `data_quality()` adds keys and changes none.
- **One behaviour change:** `validate_kpi()` now requires `indicator_type` (leading/lagging). KPI dictionaries written for v2.0 will report it as missing until the field is added.
- SKILL.md body is about 3,900 tokens (under the ~5,000 guideline) and 150 lines. The frontmatter meets the documented rules: name 39 characters, lowercase and hyphens, no reserved words; description 1,013 of 1,024 characters.
- **Packaging:** the ZIP contains the skill folder at its root, as Claude's upload instructions require.

## 6. Limitations and residual risks

1. **Level 4 not run.** Whether Claude applies the new rules in live answers is not yet measured. Run `tests/live/live-test-protocol.md` (5 regression prompts, 2 two-turn follow-ups, 7 edge-case prompts) and record the scores.
2. **Description length.** One Claude help-centre article cites a 200-character description limit for uploads, while the platform documentation states 1,024. The v2.0 description (unchanged at 1,013 characters) was presumably accepted in your environment. If an upload is rejected, shorten the description: the trigger terms that matter most are asset register, reliability, lifecycle cost, SAMP/AMP, criticality and engineering decisions.
3. **`response_lint()` is a heuristic.** It catches common red-flag phrasing, not reasoning errors. A clean lint is not evidence of a correct answer.
4. **Reference text corrections** (vibration, NPSH, ISO 15243, lubrication, electrical erosion) were reviewed against general engineering knowledge and standards structure, not against the current standards texts. Editions should be confirmed by a subject-matter reviewer before formal use.
5. **Monte Carlo** is deliberately simple (independent inputs, no correlation). Correlated inputs need a fuller model.
6. **Library size** roughly doubled (39 KB → 79 KB). Scripts are executed, not loaded into context, so this does not affect the context window.

## 7. Recommended next steps

1. Run the level-4 protocol on v2.1.0 with two reviewers, focusing on T1 (supplied-count handling), T2 (comparator hypotheses and monitoring tiers) and LE-03/LE-07 (threshold and safety-claim refusals).
2. Treat any auto-fail as a release blocker for v2.1.1.
3. Ask a reliability subject-matter expert to review reliability reference sections 8.1–8.4.
