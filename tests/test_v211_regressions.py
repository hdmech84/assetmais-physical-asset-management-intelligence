"""v2.1.1 regression tests: one group per finding from the independent v2.1 validation review.

R1 duplicate backlog KPI split   R2 monitoring-frequency method   R3 compatibility gate
R4 risk-based strategy coverage  R5 input integrity               R6 real/nominal consistency
Each group tests the library function and that the guidance text ships in the references.
"""
import math
import os

from _harness import SKILL_DIR, am, approx


def _read(rel):
    with open(os.path.join(SKILL_DIR, rel), encoding="utf-8") as f:
        return f.read()


# ---------------------------------------------------------------- R1
_CANDS = [
    {"id": "C1", "flag_date": "2026-09-01", "decision_date": "2026-09-11"},   # resolved 10 d
    {"id": "C2", "flag_date": "2026-09-01", "decision_date": "2026-10-01"},   # resolved 30 d
    {"id": "C3", "flag_date": "2026-10-01", "decision_date": None},           # open 61 d
    {"id": "C4", "flag_date": "2026-11-01", "decision_date": None},           # open 30 d
    {"id": "C5", "flag_date": "2026-11-21", "decision_date": "2026-12-15"},   # decided after as-at: open 10 d
    {"id": "C6", "flag_date": "2026-12-10", "decision_date": None},           # flagged after as-at: ignored
]


def test_R1a_backlog_split_values_and_denominators():
    r = am.duplicate_backlog_measures(_CANDS, "2026-12-01")
    u, t = r["unresolved_age"], r["resolution_time"]
    assert u["denominator"] == 3 and sorted(u["ids"]) == ["C3", "C4", "C5"]
    approx(u["value_days"], 30)          # ages 61, 30, 10 -> median 30
    assert t["denominator"] == 2 and sorted(t["ids"]) == ["C1", "C2"]
    approx(t["value_days"], 20)          # durations 10, 30 -> median 20
    assert u["indicator_type"] != t["indicator_type"]


def test_R1b_period_filter_and_bad_dates():
    r = am.duplicate_backlog_measures(_CANDS + [{"id": "BAD", "flag_date": "2026-10-05",
                                                 "decision_date": "2026-10-01"}],
                                      "2026-12-01", period_start="2026-10-01")
    assert r["resolution_time"]["ids"] == ["C2"]       # C1 decided before period
    assert any("BAD" in i for i in r["issues"])


def test_R1c_empty_denominator_is_undefined_not_zero():
    r = am.duplicate_backlog_measures([{"id": "X", "flag_date": "2026-11-01",
                                        "decision_date": None}], "2026-12-01")
    assert r["resolution_time"]["value_days"] is None and r["resolution_time"]["denominator"] == 0


def test_R1d_guidance_ships():
    d = _read("references/asset-data-and-information-management.md")
    assert "Median age of unresolved candidates" in d and "Median resolution time" in d
    assert "duplicate_backlog_measures()" in d


# ---------------------------------------------------------------- R2
def test_R2a_interval_from_detection_probability():
    r = am.monitoring_interval(60, 14, detection_probability=0.8, required_confidence=0.95)
    assert r["window"] == 46 and r["opportunities"] == 2
    approx(r["interval"], 23, 1e-9)
    approx(r["detection_probability_in_window"], 0.96, 1e-12)
    # second route: n = ceil(ln(0.05)/ln(0.2)) = ceil(1.861) = 2
    assert math.ceil(math.log(0.05) / math.log(0.2)) == 2


def test_R2b_lower_detection_needs_more_inspections():
    lo = am.monitoring_interval(60, 14, detection_probability=0.5, required_confidence=0.95)
    assert lo["opportunities"] == 5 and lo["interval"] < 23
    assert lo["detection_probability_in_window"] >= 0.95


def test_R2c_consistent_with_v210_inspection_interval():
    a = am.monitoring_interval(60, 14, opportunities=2)
    approx(a["interval"], am.inspection_interval(60, 14, 2)["interval"], 1e-12)


def test_R2d_no_warning_window_and_estimate_flags():
    assert am.monitoring_interval(10, 14, opportunities=2)["interval"] is None
    r = am.monitoring_interval(60, 14, detection_probability=0.8, required_confidence=0.9)
    assert any("estimate" in f for f in r["flags"])
    try:
        am.monitoring_interval(60, 14, opportunities=2, pf_basis="industry norm")
        raise AssertionError("unsourced basis accepted")
    except ValueError:
        pass


def test_R2e_tier_checks():
    ok = [{"tier": "alert", "value": 4.0, "unit": "mm/s", "source": "measured_baseline",
           "baseline_conditions": "1480 rpm, 120 L/s, DE horizontal, 2026-11-01"},
          {"tier": "alarm", "value": 6.0, "unit": "mm/s", "source": "site", "reference": "SP-12"},
          {"tier": "danger", "value": 9.0, "unit": "mm/s", "source": "OEM", "reference": "manual 4.2"}]
    assert am.check_monitoring_tiers(ok, oem_limit=9.0) == []
    bad = [{"tier": "alert", "value": 7.0, "unit": "mm/s", "source": None},
           {"tier": "alarm", "value": 6.0, "unit": "mm/s", "source": "measured_baseline"},
           {"tier": "danger", "value": 11.0, "unit": "mm/s", "source": "site", "reference": "SP-12"}]
    issues = " | ".join(am.check_monitoring_tiers(bad, oem_limit=9.0))
    assert "ILLUSTRATIVE" in issues and "out of order" in issues
    assert "operating conditions" in issues and "beyond the OEM limit" in issues


def test_R2f_guidance_ships_without_universal_values():
    r = _read("references/reliability-and-maintenance-methodologies.md")
    for term in ("P-F interval", "Detection probability", "Required response time",
                 "OEM limits", "measured baseline", "monitoring_interval()",
                 "check_monitoring_tiers()", "No universal threshold"):
        assert term in r, term
    sec = r[r.index("### 9.0"):r.index("### 9.1")]
    assert am.response_lint(sec) == [], am.response_lint(sec)


# ---------------------------------------------------------------- R3
def test_R3a_no_hardware_change_is_not_pass():
    g = am.compatibility_gate("A", [{"description": "Improved door inspections", "type": "procedural",
                                     "interfaces": ["driver/guard procedures", "TCMS fault handling"],
                                     "confirmed_no_adverse_effect": None}])
    assert g["result"] == "UNKNOWN"
    g0 = am.compatibility_gate("A", [])
    assert g0["result"] == "UNKNOWN"


def test_R3b_pass_needs_evidence_and_role_fail_on_adverse():
    base = {"description": "Revised door fault-reset procedure", "type": "procedural",
            "interfaces": ["driver controls"], "confirmed_no_adverse_effect": True}
    assert am.compatibility_gate("A", [base])["result"] == "UNKNOWN"          # no evidence/role
    good = dict(base, evidence="interface review IR-07", confirmed_by="Systems Integration Engineer")
    assert am.compatibility_gate("A", [good])["result"] == "PASS"
    adverse = dict(good, confirmed_no_adverse_effect=False)
    assert am.compatibility_gate("A", [good, adverse])["result"] == "FAIL"
    assert am.compatibility_gate("A", [], baseline_configuration_verified=True)["result"] == "PASS"


def test_R3c_gate_feeds_matrix_as_conditional():
    gres = am.compatibility_gate("A", [{"description": "inspection change", "interfaces": ["x"],
                                        "confirmed_no_adverse_effect": None}])["result"]
    m = am.gated_decision_matrix(["A", "B"], {"compatibility": {"A": gres, "B": "PASS"}},
                                 {"c": 1}, {"A": {"c": 5}, "B": {"c": 1}})
    assert m["status"]["A"] == "CONDITIONAL" and m["leader"] == "A" and m["leader_status"] == "CONDITIONAL"


def test_R3e_matrix_single_criterion_no_crash():
    """v2.1.0 raised ZeroDivisionError when a weight step removed all weight (one criterion)."""
    m = am.gated_decision_matrix(["A", "B"], {"g": {"A": "PASS", "B": "PASS"}},
                                 {"c": 1}, {"A": {"c": 5}, "B": {"c": 1}})
    assert m["leader"] == "A" and m["ranking_flips"] == []


def test_R3d_guidance_ships():
    d = _read("references/engineering-decision-intelligence.md")
    assert "Do not record PASS merely because an option modifies no hardware" in d
    assert "compatibility_gate()" in d


# ---------------------------------------------------------------- R4
_CRIT = ["P1", "P2", "P3", "P4", "P4"]   # P4 duplicated in the input list: counted once
_STRATS = [
    {"asset_id": "P1", "criticality_ref": "CR-1", "criticality_date": "2026-01-10",
     "fma_ref": "FMECA-7", "fma_method": "FMECA", "review_date": "2026-06-01", "reviewed_by": "RE"},
    {"asset_id": "P2", "criticality_ref": "CR-1", "criticality_date": "2026-01-10",
     "fma_ref": None, "fma_method": None, "review_date": "2026-06-01", "reviewed_by": "RE"},
    {"asset_id": "P3", "criticality_ref": "CR-1", "criticality_date": "2026-01-10",
     "fma_ref": "RCM-2", "fma_method": "RCM", "review_date": "2023-01-01", "reviewed_by": "RE"},
    {"asset_id": "P9", "criticality_ref": "CR-1", "criticality_date": "2026-01-10",
     "fma_ref": "RCM-2", "fma_method": "RCM", "review_date": "2026-06-01", "reviewed_by": "RE"},
]


def test_R4a_only_fully_evidenced_strategies_count():
    r = am.risk_based_strategy_coverage(_CRIT, _STRATS, "2026-12-01", review_period_days=730)
    assert r["numerator"] == 1 and r["denominator"] == 4 and r["counted"] == ["P1"]
    approx(r["value_pct"], 25.0, 1e-9)
    assert "failure-mode analysis not evidenced" in r["excluded"]["P2"]
    assert "review older than the organisation's review period" in r["excluded"]["P3"]
    assert r["excluded"]["P4"] == ["no strategy record"]
    assert r["strategy_records_not_in_critical_scope"] == ["P9"]


def test_R4b_best_record_used_when_asset_has_several():
    extra = _STRATS + [dict(_STRATS[0], asset_id="P2")]
    r = am.risk_based_strategy_coverage(_CRIT, extra, "2026-12-01", review_period_days=730)
    assert "P2" in r["counted"] and r["numerator"] == 2


def test_R4c_guidance_ships():
    s = _read("references/strategic-asset-management.md")
    for term in ("Criticality assessment", "Failure-mode analysis", "Documented review",
                 "risk_based_strategy_coverage()"):
        assert term in s, term


# ---------------------------------------------------------------- R5
def test_R5a_truncation_signals_and_facts():
    t = "Test 5\n1. Do A.\n2. Do B.\n- Apply ISO 55000/55001 principles appropriately"
    r = am.input_completeness_check(t)
    assert r["possibly_incomplete"] and r["last_line"].endswith("appropriately")
    assert "last line has no terminal punctuation" in r["signals"]
    assert "no trailing newline" in r["signals"]
    clean = am.input_completeness_check("1. Do A.\n2. Do B.\n")
    assert clean["signals"] == []
    gap = am.input_completeness_check("1. A.\n2. B.\n4. D.\n")
    assert any("gaps" in s for s in gap["signals"])


def test_R5b_traceability_flags_omissions():
    reqs = {f"T5-{i}": "" for i in range(1, 16)}
    reqs.update({"T5-I1": "", "T5-I2": "", "T5-I3": ""})
    addressed = {k: "5.x" for k in reqs if k != "T5-7"}
    r = am.requirement_traceability(reqs, addressed)
    assert not r["complete"] and r["missing"] == ["T5-7"]
    addressed["T5-7"] = "5.9A"
    assert am.requirement_traceability(reqs, addressed)["complete"]


def test_R5c_guidance_ships():
    s = _read("SKILL.md")
    assert "input_completeness_check()" in s and "requirement_traceability()" in s
    assert "every requirement in the brief answered or explicitly declined" in s


# ---------------------------------------------------------------- R6
def test_R6a_mixed_bases_flagged():
    assert am.check_rate_basis(0.07, "real", "escalated_nominal")["status"] == "INCONSISTENT"
    assert am.check_rate_basis(0.07, "nominal", "constant_real", inflation=0.025)["status"] == "INCONSISTENT"
    assert am.check_rate_basis(0.07, "real", "constant_nominal", inflation=0.025)["status"] == "INCONSISTENT"
    assert am.check_rate_basis(0.07, "real", "constant_real")["status"] == "CONSISTENT"
    assert am.check_rate_basis(0.07, "nominal", "escalated_nominal")["status"] == "CONSISTENT"


def test_R6b_unstated_basis_is_conditional():
    r = am.check_rate_basis(0.07, "unstated", "constant_real")
    assert r["status"] == "CONDITIONAL" and "only if the rate is real" in r["reasons"][0]


def test_R6c_fisher_and_subtraction_error():
    approx(am.fisher_real_rate(0.07, 0.025), 1.07 / 1.025 - 1, 1e-15)
    approx(am.fisher_nominal_rate(am.fisher_real_rate(0.07, 0.025), 0.025), 0.07, 1e-15)
    r = am.check_rate_basis(0.07, "nominal", "escalated_nominal", inflation=0.025,
                            stated_real_rate=0.045)
    assert r["status"] == "INCONSISTENT" and "nominal - inflation" in " ".join(r["reasons"])
    ok = am.check_rate_basis(0.07, "nominal", "escalated_nominal", inflation=0.025,
                             stated_real_rate=am.fisher_real_rate(0.07, 0.025))
    assert ok["status"] == "CONSISTENT"


def test_R6d_escalation_and_units():
    r = am.check_rate_basis(0.04, "real", "constant_real", escalation={"energy": (0.05, "nominal")})
    assert r["status"] == "INCONSISTENT"
    r2 = am.check_rate_basis(0.04, "real", "constant_real",
                             escalation={"energy": (0.01, "real_differential")})
    assert r2["status"] == "CONSISTENT"
    assert am.check_rate_basis(7, "real", "constant_real")["status"] == "CONDITIONAL"


def test_R6e_npc_unchanged_and_guidance_ships():
    # v2.1.0 results unchanged: Test 3 motor case, C Replace at 7 %, 15 years
    approx(am.npc_closed_form(85000, 38000, 15, 0.07, 10000), 427476.27, 0.01)
    lc = _read("references/lifecycle-economics.md")
    assert "check_rate_basis()" in lc and "fisher_nominal_rate()" in lc
