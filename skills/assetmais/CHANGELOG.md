# Changelog

All notable changes to the AssetMAIS Physical Asset Management Intelligence skill.

## [2.2.0] — 2026-12-07

Packaging release. No change to the method, references, calculation results or tests beyond the version number.

### Changed
- **Skill renamed** from `assetmais-asset-management-intelligence` to `assetmais`, so it appears in Claude as **AssetMAIS**. If you installed an earlier version, remove it before installing this one so only one copy triggers.
- **Packaged as a Claude plugin.** The repository now has a plugin manifest (`.claude-plugin/plugin.json`) and a marketplace file (`.claude-plugin/marketplace.json`), with the skill at `skills/assetmais/`. Claude Code users can install it with `/plugin marketplace add` and `/plugin install`.
- The standalone skill ZIP for claude.ai is now `assetmais.zip`, with the folder `assetmais/` at its root.

## [2.1.1] — 2026-12-03

Targeted correction release from the independent review of v2.1.0. Six findings addressed; scope not expanded; the eight capability areas, skill name, description, licence and brand rules are unchanged. No v2.1.0 function signature or result changes.

### Added
- **Finding 1 — duplicate backlog KPI.** `duplicate_backlog_measures()` returns two separate measures with matching denominators: median age of candidates unresolved as at the reporting date (stock, leading) and median resolution time of candidates resolved in the period (flow, lagging). Guidance in `references/asset-data-and-information-management.md` §2.2; KPI rows in `references/strategic-asset-management.md` §7.3.
- **Finding 2 — monitoring-frequency method.** `monitoring_interval()` derives the inspection interval from P-F interval, required response time, detection probability per inspection and required confidence (n = ⌈ln(1−C)/ln(1−p)⌉, I = (P-F − response time)/n), with the basis of every input recorded; consistent with `inspection_interval()`. `check_monitoring_tiers()` checks threshold sources, tier order, OEM-limit precedence and recorded baseline conditions. New §9.0 in `references/reliability-and-maintenance-methodologies.md` relates P-F, detection threshold, response time, detection probability, confidence, OEM limits and site baselines. No universal thresholds or intervals added.
- **Finding 3 — compatibility gate.** `compatibility_gate()`: "no hardware change" is never on its own a PASS; procedural, maintenance and operational changes need affected interfaces identified and an evidenced confirmation by a named role, otherwise UNKNOWN; adverse effect → FAIL; do-nothing passes only with verified baseline compatibility. Guidance in `references/engineering-decision-intelligence.md` §5.1 and §5.7.
- **Finding 4 — risk-based strategy coverage.** `risk_based_strategy_coverage()` counts a critical asset only with evidenced criticality assessment, failure-mode analysis (reference and method) and a documented review within the organisation's review period; unique critical assets as denominator; exclusions reported by reason. New §7.2A in `references/strategic-asset-management.md`.
- **Finding 5 — input integrity.** `input_completeness_check()` (factual truncation signals) and `requirement_traceability()` (requirement → answering section). `SKILL.md` operating-method step 1 and final-QC item 1 now require every requirement to be answered or explicitly declined, and truncation to be described precisely.
- **Finding 6 — real vs nominal.** `check_rate_basis()` validates discount-rate basis against cost price basis, inflation and escalation (INCONSISTENT / CONDITIONAL / CONSISTENT), including detection of a "real" rate computed as nominal − inflation; `fisher_nominal_rate()`. `references/lifecycle-economics.md` §3 now requires the check before NPC/EAC.
- Error classes E17–E22 in `references/technical-quality-assurance.md`.
- `tests/test_v211_regressions.py`: 26 regression tests (R1–R6) covering each finding; added to `tests/run_all.py`.
- `CORRECTION-REPORT-v2.1.1.md`.

### Fixed
- `gated_decision_matrix()` raised `ZeroDivisionError` when a ±weight step removed all weight (e.g. a single-criterion matrix). That perturbation is now skipped. Results for all other inputs are unchanged.
- `tests/test_package_static.py` S01 failed on a quoted YAML `name:` value in `SKILL.md` frontmatter (valid YAML). The test now strips quotes; the frontmatter is unchanged. This was the one failing test in the shipped v2.1.0 suite (60/61).

### Changed
- `FINAL_QC` item 1 text extended (requirements answered or explicitly declined); still eight items.
- Version 2.1.1 in `SKILL.md`, `scripts/assetmais_calc.py`, `README.md`.

## [2.1.0] — 2026-12-03

Targeted improvements from five structured validation tests of v2.0.0 (T1 asset data 9.5, T2 reliability 9.2, T3 lifecycle economics 9.5, T4 engineering decisions 9.3, T5 strategic asset management 9.2). Scope was not expanded.

### Added
- **Non-negotiable rules** in `SKILL.md`: scenario integrity (both ways — supplied facts used exactly; restatements by others checked against the record), illustrative values labelled, thresholds sourced, nothing invented, non-compensatory mandatory gates, records ≠ assets and independent accuracy, independent per-asset investigations, "confirmed" only when evidenced.
- **Mandatory final quality control** (8 checks) for every substantial response, in `SKILL.md` and `references/technical-quality-assurance.md` section 10; error classes E11–E16.
- **[ILLUSTRATIVE] evidence tag.**
- Library functions (`scripts/assetmais_calc.py`, v2.1.0):
  - Data: `DQ_DIMENSIONS`, `check_partition`, `completeness_record_vs_asset`, `uniqueness_measures`, `validate_duplicate_decision`, `accuracy_from_verification`.
  - Reliability: `failure_rate`, `mttr`, `availability`, `zero_failure_comparator`, `demonstration_exposure`, `inspection_interval`, `check_hypothesis`, `check_independent_investigation`, `fmeca_check`, `label_threshold`.
  - Lifecycle: `npc_closed_form`, `npc_year_by_year`, `reconcile_lifecycle`, `incremental_npv`, `incremental_analysis`, `sensitivity_delta_check`, `fisher_real_rate`, `energy_saving_plausibility`, `monte_carlo_npc`.
  - Decisions and strategy: `gated_decision_matrix`, `check_interfaces`, `kpi_set_check`, `prioritise_investments`, `alignment_check`, `benefits_overlap_check`.
  - QC: `FINAL_QC`, `scenario_integrity`, `response_lint`.
- Reference content:
  - Asset data: unified dimension framework with numerators, denominators and level; record-level vs asset-level; supplied vs derived counts; duplicate status lifecycle; merge/retire handling of history and finance; conflicting values (raw vs resolved completeness); cross-ID uniqueness; independent accuracy.
  - Reliability: exposure and MTTR/MDT; zero-failure comparators; demonstration exposure; post hoc selection; independent investigations and hypothesis status ladder with refutation criteria; vibration interpretation cautions; ISO 15243 sub-modes and running-path patterns; lubrication and contamination evidence; interim monitoring tiers with owners; recommendation vs approved control.
  - Lifecycle: NPC / NPV / incremental NPV terminology; independent reconciliation process; real vs nominal; capital scope; input plausibility; zero-benefit stress tests; incremental measures; probabilistic analysis only with a stated basis.
  - Decisions: three tiers of criteria (gates, non-compensatory minimums, weighted); weights and score labelling; midpoint artefacts; evidence confidence; ranking stability; interfaces and dependencies; right-side vs wrong-side safety-function failures.
  - Strategy: SAMP–AMP–operational–financial alignment tests; practical implementation rules; leading and lagging indicators; maintenance effectiveness measures; data quality KPIs; risk-based investment prioritisation; benefits governance.
- `tests/`: automated suite (`run_all.py`), register dataset, regression tests for T1–T5 and all six worked examples, 14 edge-case tests, static package checks, and the live-response protocol with rubric and auto-fail conditions.
- `README.md` with installation and verification instructions; `QA-REPORT-v2.1.md`.

### Changed
- `data_quality()` now also returns ID uniqueness, the asset-uniqueness range and record-level completeness (labelled diagnostic). Existing keys are unchanged.
- `validate_kpi()` requires `indicator_type` (leading/lagging) and flags benchmark targets without a named source. **Behaviour change:** v2.0 KPI dictionaries without `indicator_type` now report it as missing.
- Worked examples: references to unshipped "automated scenarios S04–S15" replaced by tests that exist; asset uniqueness and record-level completeness added to the register example; refutation criteria, comparator chance and sourced monitoring tiers added to the reliability example (the unsupported "monthly to weekly" monitoring frequency removed); gate logic added to the decision example; terminology and reconciliation added to the lifecycle example; leading/lagging type and a paired effectiveness KPI added to the strategic example; illustrative weights labelled in the AI example.
- Weibull censoring illustration now uses a dataset shipped in the tests (η 4,286 h with suspensions vs 3,129 h without, −27%).

### Fixed (technical accuracy)
- Electrical erosion is no longer associated only with VSDs.
- ISO 15243 plastic deformation now includes indentation from handling.
- Vibration interpretation no longer equates 1× with unbalance or 2× with misalignment. Sub-synchronous content includes the bearing cage frequency, and broadband energy is not treated as diagnostic of cavitation.
- Axial thrust is described as changing with flow (design-dependent), not simply rising.
- NPSHr is identified as NPSH3, with a margin required.
- API 610 / ISO 13709 scope noted.
- Lubrication mechanisms extended (over-greasing, viscosity ratio, oxidation, incompatibility).

### Unchanged
- Skill name, description, licence, identity and brand rules; capability areas; v2.0 library functions and their results.

## [2.0.0]
- Previous release (baseline for the v2.1 validation round).
