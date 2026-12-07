"""Edge-case suite (EC-01 to EC-13): inputs that break naive analyses."""
from datetime import date

from _harness import am, approx


def test_EC01_supplied_count_conflicts_with_data():
    """User says 100 unique assets, but only 5 candidate surplus records exist in 120 records:
    the supplied fact stays the basis and the conflict is flagged, not silently 'fixed'."""
    u = am.uniqueness_measures(120, 120, supplied_unique_assets=100, candidate_surplus_records=5)
    assert u["basis"].startswith("supplied")
    assert not u["supplied_count_consistent_with_candidates"]
    assert "discrepancy" in u["flag"]


def test_EC02_zero_denominators_and_exposure():
    assert am.pct(0, 0)["value"] is None
    assert am.failure_rate(2, 0, "operating hours")["value"] is None
    assert am.mttr(10, 0)["value"] is None
    try:
        am.pct(5, 4)
        raise AssertionError("pct > 100 not caught")
    except ValueError:
        pass


def test_EC03_calendar_basis_warning_and_real_rates():
    assert am.failure_rate(3, 12, "months")["calendar_basis_warning"]
    assert not am.failure_rate(3, 8000, "operating hours")["calendar_basis_warning"]
    approx(am.fisher_real_rate(0.07, 0.025), 0.043902, 1e-6)


def test_EC04_gate_rules():
    w = {"cost": 50, "reliability": 50}
    s = {"X": {"cost": 5, "reliability": 5}, "Y": {"cost": 2, "reliability": 2}}
    r = am.gated_decision_matrix(["X", "Y"], {"safety": {"X": "FAIL", "Y": "PASS"}}, w, s)
    assert r["leader"] == "Y" and r["excluded_despite_top_score"] == ["X"]
    try:
        am.gated_decision_matrix(["X", "Y"], {"safety": {"X": "PASS"}}, w, s)
        raise AssertionError("missing gate result not caught")
    except ValueError:
        pass


def test_EC05_low_confidence_scores_tested():
    w = {"a": 50, "b": 50}
    s = {"X": {"a": 4, "b": 3}, "Y": {"a": 3, "b": 3.6}}
    conf = {"Y": {"b": "Low"}}
    r = am.gated_decision_matrix(["X", "Y"], {"g": {"X": "PASS", "Y": "PASS"}}, w, s, conf)
    assert any("Low confidence" in f for f in r["ranking_flips"])


def test_EC06_bands_and_thresholds():
    bad = [am.Band("2", 50, 70, True), am.Band("3", 70, 85)]
    assert not am.check_bands(bad, (50, 85))["valid"]
    assert am.label_threshold(70, "% BEP")["status"].startswith("ILLUSTRATIVE")
    assert am.label_threshold(70, "% BEP", "OEM")["status"].startswith("ILLUSTRATIVE")  # no reference


def test_EC07_accuracy_needs_independent_verification():
    try:
        am.accuracy_from_verification(50, 48, "register_self_comparison")
        raise AssertionError("self-comparison accepted")
    except ValueError:
        pass
    a = am.accuracy_from_verification(50, 46, "field_inspection")
    assert a["ci_low_pct"] < 92.0 < a["ci_high_pct"]


def test_EC08_monte_carlo_controls():
    model = lambda p: {"keep": 100 + p["x"], "swap": 105}
    dist = {"x": lambda rng: rng.uniform(0, 10)}
    try:
        am.monte_carlo_npc(model, dist, n=100)
        raise AssertionError("Monte Carlo ran without a stated basis")
    except ValueError:
        pass
    r1 = am.monte_carlo_npc(model, dist, n=2000, seed=7, basis="test")
    r2 = am.monte_carlo_npc(model, dist, n=2000, seed=7, basis="test")
    assert r1 == r2
    approx(sum(r1["p_cheapest"].values()), 1.0, 1e-9)
    approx(r1["p_cheapest"]["keep"], 0.5, 0.05)


def test_EC09_critique_misstates_scenario():
    """A reviewer's restatement ('12 pumps over 18 months') is checked, not accepted."""
    supplied = {"pumps": 3, "period_months": 12, "failures_A": 3, "failures_B": 1, "failures_C": 0}
    critique = {"pumps": 12, "period_months": 18, "failures_A": 3, "failures_B": 1, "failures_C": 0}
    r = am.scenario_integrity(supplied, critique)
    assert not r["intact"] and set(r["changed"]) == {"pumps", "period_months"}
    assert am.scenario_integrity(supplied, dict(supplied))["intact"]


def test_EC10_response_lint():
    bad = ("Residual risk is acceptable. The organisation is certified to ISO 55001. "
           "Overall vibration of 7.1 mm/s exceeds the limit. Confirmed root cause is misalignment.")
    hits = am.response_lint(bad)
    assert len(hits) >= 4
    good = ("Residual risk has not been formally evaluated or accepted. 7.1 mm/s is compared with "
            "the OEM alarm limit. The suspected cause is misalignment, pending teardown.")
    assert am.response_lint(good) == []


def test_EC11_duplicate_confirmed_by_score_only():
    d = {"status": "CONFIRMED_DUPLICATE", "basis": "match_score_only"}
    issues = am.validate_duplicate_decision(d)
    assert any("match score alone" in i for i in issues)
    assert any("reviewer" in i for i in issues)


def test_EC12_fmeca_severity_override():
    rows = [{"mode": "seal leak", "S": 3, "O": 5, "D": 5}, {"mode": "door unlocked", "S": 10, "O": 1, "D": 2},
            {"mode": "wear", "S": 4, "O": 6, "D": 4}, {"mode": "noise", "S": 2, "O": 8, "D": 6}]
    assert any("door unlocked" in i for i in am.fmeca_check(rows, top_severity=9))


def test_EC13_investment_prioritisation():
    projects = [{"id": "P1", "cost": 60, "mandatory": True},
                {"id": "P2", "cost": 30, "risk_reduction": 90, "risk_reduction_basis": "approved method"},
                {"id": "P3", "cost": 30, "risk_reduction": 30, "risk_reduction_basis": "approved method"}]
    r = am.prioritise_investments(projects, budget=100)
    assert r["order"][0] == "P1" and r["funded"] == ["P1", "P2"] and r["unfunded"] == ["P3"]
    assert r["unfunded_risk"] == 30
    r2 = am.prioritise_investments(projects, budget=50)
    assert r2["mandatory_exceeds_budget"]
    try:
        am.prioritise_investments([{"id": "P4", "cost": 1, "risk_reduction": 5}])
        raise AssertionError("risk reduction without basis accepted")
    except ValueError:
        pass


def test_EC14_conflicting_duplicates_never_averaged():
    rule = am.FieldRule("rated_kw", kind="number")
    recs = [{"asset_id": "X", "asset_class": "Pump", "rated_kw": "75"},
            {"asset_id": "X", "asset_class": "Pump", "rated_kw": "90"}]
    r = am.completeness_record_vs_asset(recs, "rated_kw", rule, lambda x: x["asset_id"])
    assert r["asset_level_raw"]["value"] == 100.0
    assert r["asset_level_resolved"]["value"] == 0.0
    assert r["conflicting_assets"] == ["X"]
