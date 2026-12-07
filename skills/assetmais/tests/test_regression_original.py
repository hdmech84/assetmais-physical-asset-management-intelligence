"""Regression suite: the five original validation tests (T1-T5) and the v2.0 worked examples.

Expected values are the independently verified figures from the v2.0 validation round
(including the corrections made after review). Each test states what it protects.
"""
from datetime import date

from _harness import am, approx, load_register

# ---------------------------------------------------------------------------
# T1 - Asset data intelligence: 120 records, 100 unique assets, 20 duplicate candidates
# ---------------------------------------------------------------------------

RULE_DATE = am.FieldRule("install_date", kind="date", min_date=date(1950, 1, 1),
                         max_date=date(2026, 12, 3))


def _t1_records(duplicates_populated=0, conflicting=0):
    """80 single-record assets (6 blank install dates) + 20 assets with 2 records.
    Originals populated; duplicates blank except `duplicates_populated` (same value) and
    `conflicting` (different value)."""
    recs = []
    for i in range(80):
        recs.append({"asset_id": f"S{i:02d}", "asset_class": "Pump",
                     "install_date": "" if i < 6 else "2010-01-01"})
    for i in range(20):
        recs.append({"asset_id": f"P{i:02d}", "asset_class": "Pump", "install_date": "2012-01-01"})
        if i < conflicting:
            v = "2013-06-30"
        elif i < conflicting + duplicates_populated:
            v = "2012-01-01"
        else:
            v = ""
        recs.append({"asset_id": f"P{i:02d}", "asset_class": "Pump", "install_date": v})
    return recs


def test_T1_record_vs_asset_completeness():
    """Protects the corrected 94/120 vs 94/100 result (v2.0 answer wrongly said 102/120)."""
    r = am.completeness_record_vs_asset(_t1_records(), "install_date", RULE_DATE,
                                        entity_of=lambda x: x["asset_id"])
    assert r["record_level"]["numerator"] == 94 and r["record_level"]["denominator"] == 120
    approx(r["record_level"]["value"], 78.3, 0.05)
    assert r["asset_level_raw"]["numerator"] == 94 and r["asset_level_raw"]["denominator"] == 100
    approx(r["asset_level_raw"]["value"], 94.0, 0.05)
    assert r["reconciliation"]["reconciles"]


def test_T1_reconciliation_catches_102():
    """The invariant that would have caught the 102/120 error."""
    bad = am.check_partition(102, {"single": 74, "originals": 20, "duplicates": 0}, "populated")
    assert not bad["reconciles"]
    good = am.check_partition(94, {"single": 74, "originals": 20, "duplicates": 0}, "populated")
    assert good["reconciles"]


def test_T1_conflict_variant():
    """5 duplicates hold a different date: raw 94%, resolved 89%, consistency 94.7%."""
    r = am.completeness_record_vs_asset(_t1_records(conflicting=5), "install_date", RULE_DATE,
                                        entity_of=lambda x: x["asset_id"])
    approx(r["record_level"]["value"], 82.5, 0.05)
    assert r["asset_level_raw"]["numerator"] == 94
    assert r["asset_level_resolved"]["numerator"] == 89
    approx(r["consistency"]["value"], 94.7, 0.05)
    assert len(r["conflicting_assets"]) == 5


def test_T1_uniqueness_respects_supplied_count():
    """Supplied 100 unique assets is the basis; candidates are a mapping question, not a range."""
    u = am.uniqueness_measures(120, 120, supplied_unique_assets=100, candidate_surplus_records=20)
    approx(u["asset_uniqueness"]["value"], 83.3, 0.05)
    approx(u["id_uniqueness"]["value"], 100.0, 0.05)       # cross-ID duplicates invisible to IDs
    assert u["basis"].startswith("supplied")
    assert u["supplied_count_consistent_with_candidates"]
    assert "unconfirmed" in u["mapping_status"]


def test_T1_duplicate_lifecycle_rules():
    ok = {"status": "MERGED", "reviewer": "Data Owner", "decision_date": "2027-02-01",
          "evidence": "nameplate", "surviving_id": "P01", "history_relinked": True,
          "financial_asset_linked": True, "finance_reconciled": True}
    assert am.validate_duplicate_decision(ok) == []
    bad = dict(ok, history_relinked=False, finance_reconciled=False, deleted=True)
    issues = am.validate_duplicate_decision(bad)
    assert any("re-linked" in i for i in issues)
    assert any("double depreciation" in i for i in issues)
    assert any("deleted" in i for i in issues)


# ---------------------------------------------------------------------------
# T2 - Reliability: pumps A (3 failures), B (1), C (0) in 12 months
# ---------------------------------------------------------------------------

def test_T2_mtbf_bounds():
    a, b, c = am.mtbf_ci(12, 3), am.mtbf_ci(12, 1), am.mtbf_ci(12, 0)
    approx(a["mtbf"], 4.0, 1e-9); approx(a["lower"], 1.548, 0.001); approx(a["upper"], 14.675, 0.001)
    approx(b["lower"], 2.530, 0.001); approx(b["upper"], 233.95, 0.01)
    approx(c["lower"], 5.2115, 0.0001)
    assert a["indicative"] and c["one_sided"]


def test_T2_concentration_not_significant():
    g = am.compare_groups(3, 12, 1, 24)
    approx(g["p_value_one_sided"], 1 / 9, 1e-9)
    assert not g["significant_5pct"]
    approx(3 * am.binomial_tail(3, 4, 1 / 3), 1 / 3, 1e-9)       # post hoc: any one pump


def test_T2_zero_failure_comparator():
    z = am.zero_failure_comparator(4, 36, 12)
    approx(z["p_zero_by_chance"], 0.2636, 0.0001)
    assert z["interpretation"].startswith("weak")


def test_T2_probability_vocabulary():
    approx(am.prob_at_least_one(3, 0.25), 0.5276, 0.0001)
    approx(am.expected_failures(3, 0.25), 0.75, 1e-9)


def test_T2_demonstration_exposure():
    approx(am.demonstration_exposure(24, 0.90, 0), 55.26, 0.01)


def test_T2_independent_investigations_required():
    """v2.0 answer gave pump C no hypothesis set and no refutation criteria."""
    h = lambda i, cause: {"id": i, "cause": cause, "mechanism": "fatigue (suspected)",
                          "evidence_required": "teardown", "confirms_if": "x", "refutes_if": "y"}
    v20 = {"A": [h("H-A1", "hydraulic load")], "B": [h("H-B1", "misalignment")], "C": []}
    assert any("C: no asset-specific hypotheses" in i for i in am.check_independent_investigation(v20))
    v21 = dict(v20, C=[h("H-C1", "lower exposure")])
    assert am.check_independent_investigation(v21) == []
    same = {k: [h(f"H-{k}1", "lubrication")] for k in "ABC"}
    assert any("same mechanism assumed" in i for i in am.check_independent_investigation(same))


def test_T2_confirmation_requires_physical_evidence():
    h = {"id": "H-A1", "asset": "A", "cause": "c", "mechanism": "m", "evidence_required": "e",
         "confirms_if": "x", "refutes_if": "y", "status": "CONFIRMED"}
    issues = am.check_hypothesis(h)
    assert any("physical evidence" in i for i in issues)
    assert any("competing" in i for i in issues)


def test_T2_thresholds_labelled():
    assert am.label_threshold(7.1, "mm/s")["status"].startswith("ILLUSTRATIVE")
    assert am.label_threshold(4.5, "mm/s", "OEM", "OEM manual rev C table 4")["status"] == \
        "APPLICABLE CRITERION"


# ---------------------------------------------------------------------------
# T3 - Lifecycle economics: motor retain / refurbish / replace
# ---------------------------------------------------------------------------

T3 = {"A": dict(capex=0, annual=65000, residual=0),
      "B": dict(capex=35000, annual=51000, residual=3000),
      "C": dict(capex=85000, annual=38000, residual=10000)}


def test_T3_npc_eac_reconciled():
    r = am.reconcile_lifecycle(T3, 0.07, 15)
    approx(r["annuity_factor"], 9.10791, 1e-5); approx(r["discount_factor_n"], 0.362446, 1e-6)
    for k, npc, eac, und in (("A", 592014, 65000, 975000), ("B", 498416, 54723, 797000),
                             ("C", 427476, 46935, 645000)):
        approx(r["options"][k]["npc"], npc, 1); approx(r["options"][k]["eac"], eac, 1)
        assert r["options"][k]["undiscounted"] == und
    assert r["ranking_by_npc"] == ["C", "B", "A"]


def test_T3_incremental():
    approx(am.incremental_npv(592014.41, 427476.27)["incremental_npv"], 164538, 1)
    ca = am.incremental_analysis(T3["A"], T3["C"], 0.07, 15)
    approx(ca["irr"], 0.313, 0.001); approx(ca["simple_payback"], 3.148, 0.001)
    approx(ca["discounted_payback"], 3.69, 0.01)
    cb = am.incremental_analysis(T3["B"], T3["C"], 0.07, 15)
    approx(cb["irr"], 0.2523, 0.0005); approx(cb["simple_payback"], 3.846, 0.001)
    approx(cb["discounted_payback"], 4.64, 0.01)


def _t3_npc(rate=0.07, ef=1.0, df=1.0):
    parts = {"A": (8000, 42000, 15000), "B": (5000, 38000, 8000), "C": (3000, 31000, 4000)}
    out = {}
    for k, (m, e, d) in parts.items():
        out[k] = am.npc_closed_form(T3[k]["capex"], m + e * ef + d * df, 15, rate, T3[k]["residual"])
    return out


def test_T3_sensitivity_table():
    expected = {(0.05, 1, 1): (674678, 562920, 474617), (0.10, 1, 1): (494395, 422192, 371637),
                (0.07, 1.2, 1): (668521, 567636, 483945), (0.07, 1, 2): (728633, 571280, 463908),
                (0.05, 1.2, 1): (761867, 641805, 538971), (0.10, 1, 2): (608486, 483041, 402061)}
    for (rate, ef, df), exp in expected.items():
        res = _t3_npc(rate, ef, df)
        for k, v in zip("ABC", exp):
            approx(res[k], v, 1)
        assert min(res, key=res.get) == "C"


def test_T3_delta_cross_checks():
    base = _t3_npc(); en = _t3_npc(ef=1.2); dt = _t3_npc(df=2)
    s0 = base["A"] - base["C"]
    assert am.sensitivity_delta_check(0.2 * 11000, 0.07, 15, (en["A"] - en["C"]) - s0)["consistent"]
    assert am.sensitivity_delta_check(11000, 0.07, 15, (dt["A"] - dt["C"]) - s0)["consistent"]


def test_T3_breakevens():
    base = _t3_npc(); af = am.annuity_factor(0.07, 15)
    approx(85000 + base["A"] - base["C"], 249538, 1)
    approx(85000 + base["B"] - base["C"], 155940, 1)
    approx(31000 + (base["A"] - base["C"]) / af, 49065, 1)
    approx(31000 + (base["B"] - base["C"]) / af, 38789, 1)
    f = lambda x: am.npc_closed_form(35000, 51000, 15, x, 3000) - am.npc_closed_form(85000, 38000, 15, x, 10000)
    approx(am.breakeven(f, 0.01, 1.0), 0.2523, 0.0005)


def test_T3_zero_energy_saving_stress():
    approx(am.npc_closed_form(85000, 3000 + 38000 + 4000, 15, 0.07, 10000), 491232, 1)
    approx(am.npc_closed_form(85000, 3000 + 42000 + 4000, 15, 0.07, 10000), 527663, 1)


def test_T3_energy_plausibility_flag():
    p = am.energy_saving_plausibility(42000, 31000, 0.96)
    approx(p["implied_eta_old_over_eta_new"], 0.738, 0.001)
    assert "verify" in p["note"]


# ---------------------------------------------------------------------------
# T4 - Engineering decision: door system options (illustrative matrix)
# ---------------------------------------------------------------------------

T4W = {"CR03": 25, "CR04": 15, "CR05": 10, "CR06": 15, "CR07": 20, "CR08": 15}
T4S = {"A": {"CR03": 2, "CR04": 4, "CR05": 2, "CR06": 1, "CR07": 4, "CR08": 5},
       "B": {"CR03": 3, "CR04": 3, "CR05": 3, "CR06": 3, "CR07": 3, "CR08": 3},
       "C": {"CR03": 5, "CR04": 2, "CR05": 4, "CR06": 5, "CR07": 1, "CR08": 1}}


def test_T4_matrix_scores_and_stability():
    g = {"safety": {"A": "PASS", "B": "UNKNOWN", "C": "UNKNOWN"}}
    r = am.gated_decision_matrix(["A", "B", "C"], g, T4W, T4S)
    approx(r["weighted_scores"]["A"], 3.00, 1e-9); approx(r["weighted_scores"]["C"], 3.05, 1e-9)
    assert r["leader"] == "C" and r["leader_status"] == "CONDITIONAL"
    assert not r["discriminating"] and r["ranking_flips"]
    assert r["weights_status"] == "ILLUSTRATIVE"


def test_T4_safety_gate_non_compensatory():
    g = {"safety": {"A": "PASS", "B": "PASS", "C": "FAIL"}}
    r = am.gated_decision_matrix(["A", "B", "C"], g, T4W, T4S)
    assert r["status"]["C"] == "EXCLUDED" and r["leader"] != "C"
    assert r["excluded_despite_top_score"] == ["C"]


def test_T4_weight_scenarios():
    def score(w, s=T4S):
        t = sum(w.values()); return {o: sum(w[c] * s[o][c] for c in w) / t for o in s}
    rel = score({"CR03": 40, "CR04": 15, "CR05": 10, "CR06": 15, "CR07": 10, "CR08": 10})
    approx(rel["C"], 3.65, 1e-9); approx(rel["A"], 2.65, 1e-9)
    cost = score({"CR03": 20, "CR04": 15, "CR05": 10, "CR06": 5, "CR07": 35, "CR08": 15})
    approx(cost["A"], 3.40, 1e-9); approx(cost["C"], 2.45, 1e-9)
    s2 = {k: dict(v) for k, v in T4S.items()}; s2["B"]["CR03"] = 4
    approx(score(T4W, s2)["B"], 3.25, 1e-9)


# ---------------------------------------------------------------------------
# T5 - Strategic programme: KPIs, identifiers, alignment
# ---------------------------------------------------------------------------

def _kpi(i, name, it, obj, **kw):
    base = {"id": i, "name": name, "definition": name, "formula": "n / d x 100",
            "numerator": "n", "denominator": "unique assets in scope", "unit": "%",
            "baseline": "to be measured by SG1", "target": "to be set by Steering Committee",
            "data_source": "EAM", "owner": "role", "frequency": "monthly",
            "exclusions": "disposed assets", "limitations": "proxy", "indicator_type": it,
            "objective": obj}
    base.update(kw); return base


def test_T5_kpi_standard_requires_indicator_type():
    k = _kpi("KPI-01", "Criticality coverage", "", "OBJ-02")
    assert any("indicator_type" in i for i in am.validate_kpi(k))


def test_T5_kpi_set_balance_and_effectiveness():
    v20_like = [_kpi("KPI-05", "PM compliance", "leading", "OBJ-03"),
                _kpi("KPI-06", "Planned maintenance ratio", "leading", "OBJ-03")]
    issues = am.kpi_set_check(v20_like)
    assert any("both leading and lagging" in i for i in issues)
    assert any("effectiveness" in i for i in issues)
    v21 = v20_like + [_kpi("KPI-12", "Repeat failure rate on critical assets", "lagging", "OBJ-03")]
    assert am.kpi_set_check(v21) == []


def test_T5_identifiers_distinct():
    assert am.validate_identifiers({"kpi": [f"KPI-{i:02d}" for i in range(1, 12)],
                                    "benefit": [f"BEN-{i:02d}" for i in range(1, 8)],
                                    "risk": [f"RISK-{i:02d}" for i in range(1, 13)],
                                    "stage_gate": [f"SG{i}" for i in range(0, 6)]}) == []


def test_T5_critical_path():
    ws = {"WS01": {"duration": 3, "fte": 1, "deps": []},
          "WS02": {"duration": 9, "fte": 2, "deps": ["WS01"]},
          "WS03": {"duration": 6, "fte": 1, "deps": ["WS02"]},
          "WS04": {"duration": 9, "fte": 1, "deps": ["WS02", "WS03"]},
          "WS05": {"duration": 12, "fte": 1, "deps": ["WS02", "WS03", "WS04"]}}
    s = am.schedule(ws)
    assert s["critical_path"] == ["WS01", "WS02", "WS03", "WS04", "WS05"]
    assert s["duration"] == 39


def test_T5_alignment_and_benefits():
    a = am.alignment_check({2028: 10, 2029: 12}, {2028: 8, 2029: 9}, "real 2026", "nominal")
    assert any("price basis" in i for i in a["issues"])
    a2 = am.alignment_check({2028: 10, 2029: 12}, {2028: 8, 2029: 9}, "real 2026", "real 2026")
    approx(a2["funding_ratio"]["value"], 77.3, 0.05)
    b = [{"id": "BEN-01", "measure_key": "reactive hours critical", "attribution": "x"},
         {"id": "BEN-04", "measure_key": "reactive hours critical", "attribution": "x"}]
    assert any("double counting" in i for i in am.benefits_overlap_check(b))


# ---------------------------------------------------------------------------
# v2.0 worked examples - figures quoted in examples/*.md (previously unshipped S-scenarios)
# ---------------------------------------------------------------------------

def test_example_register_assessment():
    recs = load_register()
    rules = {
        "install_date": am.FieldRule("install_date", kind="date", min_date=date(1950, 1, 1),
                                     max_date=date(2026, 12, 2)),
        "criticality": am.FieldRule("criticality", allowed={"A", "B", "C"}),
        "serial_number": am.FieldRule("serial_number", applies_to={"Pump", "Motor"},
                                      na_allowed_for={"Valve"}),
        "rated_kw": am.FieldRule("rated_kw", kind="number", applies_to={"Pump", "Motor"},
                                 na_allowed_for={"Valve"}, zero_allowed=False),
    }
    dq = am.data_quality(recs, rules)
    assert dq["records"] == 14 and dq["unique_asset_ids"] == 12
    idn = dq["identity"]
    assert idn["exact_duplicate_records"] == 1
    assert list(idn["conflicting_id_groups"]) == ["PS2-P01"]
    assert idn["cross_id_candidates"] == [("PS3-P01", "PS3-P09")]
    assert (idn["unique_assets_min"], idn["unique_assets_max"]) == (11, 12)
    approx(dq["id_uniqueness"]["value"], 85.7, 0.05)
    approx(dq["asset_uniqueness_range"]["if_all_candidates_confirmed"]["value"], 78.6, 0.05)
    f = dq["fields"]
    exp = {"install_date": ((9, 12), (8, 9), (8, 9)), "criticality": ((11, 12), (10, 11), (11, 11)),
           "serial_number": ((8, 9), (8, 8), (8, 8)), "rated_kw": ((9, 9), (8, 9), (9, 9))}
    for fld, (c, v, k) in exp.items():
        assert (f[fld]["completeness"]["numerator"], f[fld]["completeness"]["denominator"]) == c, fld
        assert (f[fld]["validity"]["numerator"], f[fld]["validity"]["denominator"]) == v, fld
        assert (f[fld]["consistency"]["numerator"], f[fld]["consistency"]["denominator"]) == k, fld
    assert (dq["overall_cell_completeness"]["numerator"], dq["overall_cell_completeness"]["denominator"]) == (37, 42)
    cond = {}
    for r in recs:
        cond.setdefault(r["asset_id"], r["condition_grade"])
    cs = am.condition_summary(cond, poor_threshold=4)
    assert (cs["coverage"]["numerator"], cs["coverage"]["denominator"]) == (9, 12)
    assert cs["poor_assets"] == ["PS1-P02", "PS3-M01"]
    assert cs["unassessed_assets"] == ["PS1-M01", "PS2-P01", "PS2-V01"]
    rec_cov = sum(1 for r in recs if r["condition_grade"] not in ("", "unknown"))
    assert (rec_cov, len(recs)) == (10, 14)                         # 71.4% (wrong basis)
    rv = am.completeness_record_vs_asset(recs, "install_date", rules["install_date"],
                                         lambda q: q["asset_id"])
    assert (rv["record_level"]["numerator"], rv["record_level"]["denominator"]) == (10, 14)
    assert (rv["asset_level_raw"]["numerator"], rv["asset_level_raw"]["denominator"]) == (9, 12)
    assert rv["reconciliation"]["reconciles"]


def test_example_reliability_investigation():
    for T, n, lo, hi in ((16000, 8, 1108, 4019), (8000, 7, 608, 2435), (8000, 1, 1686, 155966)):
        c = am.mtbf_ci(T, n)
        approx(c["lower"], lo, 1); approx(c["upper"], hi, 1)
    approx(am.compare_groups(7, 8000, 1, 8000)["p_value_one_sided"], 9 / 256, 1e-12)
    ev = [1300, 2350, 3150, 3750]
    approx(am.laplace_test(ev, 4000)["U"], 1.10, 0.005)
    approx(am.crow_amsaa(ev, 4000)["beta"], 2.04, 0.005)
    import math
    approx(math.exp(-4) * (1 + 4), 0.0916, 0.0001)        # comparator P(<=1 failure) quoted in example


def _pump_models(cons=25000, ce=34000):
    D = am.AssetCosts(capex=0, maintenance=lambda a: 6000 + 800 * (a - 19),
                      operating=lambda a: 40000, expected_failures=lambda a: 0.30 + 0.05 * (a - 19),
                      failure_consequence=cons, life=0, disposal_cost=2000, start_age=18)
    C = am.AssetCosts(capex=120000, maintenance=lambda a: 3000 + 300 * (a - 1),
                      operating=lambda a: ce, expected_failures=lambda a: 0.05 + 0.01 * (a - 1),
                      failure_consequence=cons, life=25)
    return D, C


def test_example_lifecycle_part_a():
    D, C = _pump_models()
    r = am.replacement_timing(D, C, 15, 0.05)
    for k, v in {0: 530742, 1: 531962, 2: 535126, 3: 540052, 5: 554529, 10: 611166, 15: 685052}.items():
        approx(r["pvc_by_replace_year"][k], v, 1)
    approx(am.eac(r["optimal_pvc"], 0.05, 15), 51133, 1)
    for kw, opt in ((dict(cons=12500), 1), (dict(ce=37000), 1), (dict(ce=40000), 3)):
        assert am.replacement_timing(*_pump_models(**kw), 15, 0.05)["optimal_replace_year"] == opt
    f = lambda e: (lambda p: p[15] - p[0])(am.replacement_timing(*_pump_models(ce=e), 15, 0.05)["pvc_by_replace_year"])
    approx(am.breakeven(f, 34000, 80000), 48867, 1)


def test_example_lifecycle_part_b():
    rw = am.motor_annual_energy_kwh(90, [(6000, .75, .94), (2000, .5, .934)])
    ie = am.motor_annual_energy_kwh(90, [(6000, .75, .956), (2000, .5, .952)])
    approx(rw, 527211, 1); approx(ie, 518178, 1)
    af = am.annuity_factor(.05, 15)
    pvb = lambda t: (9000 + 9000 * am.discount_factor(.05, 8) + rw * t * af,
                     22000 + ie * t * af - 5500 * am.discount_factor(.05, 15))
    a, b = pvb(.22)
    approx(a, 1218990, 1); approx(b, 1202627, 1)
    assert am.materiality(b, a)["sensitivity_required"]
    approx(am.breakeven(lambda t: pvb(t)[0] - pvb(t)[1], 0.0001, 1), 0.0455, 0.0005)


def test_example_ai_opportunity():
    rows = {"A": (4, 4, 4, 4, 4, 4.00, "Quick win"), "B": (4, 4, 3, 3, 5, 3.75, "Quick win"),
            "C": (5, 4, 2, 4, 3, 3.85, "Data foundation first"), "D": (3, 3, 2, 3, 3, 2.80, "Data foundation first"),
            "E": (3, 4, 3, 3, 3, 3.20, "Fill-in")}
    for k, (v, f, d, o, r, score, quad) in rows.items():
        res = am.ai_priority(v, f, d, o, r)
        approx(res["score"], score, 1e-9)
        assert res["quadrant"].startswith(quad), (k, res["quadrant"])
    assert am.ai_priority(5, 4, 2, 4, 3)["score"] > am.ai_priority(4, 4, 3, 3, 5)["score"]   # gate overrides score


def test_example_decision_gate_crane():
    g = am.decision_gate(hazard_potentially_serious=True, risk_criteria_available=False,
                         authorised_decision_maker=None, approval_evidence=False,
                         critical_unknowns=["section loss", "load rating"],
                         evidence_sufficient_for_permanent=False)
    assert g["classification"].startswith("C") and g["interim_controls_required"]
    rc = am.reconcile_condition([{"source": "CMMS", "date": "2024-01-01", "method": "desktop", "grade": 2},
                                 {"source": "2019 survey", "date": "2019-06-01", "method": "direct", "grade": 3},
                                 {"source": "2026 inspection", "date": "2026-11-01", "method": "direct", "grade": 4}])
    assert rc["conflict"] and rc["provisional_grade"] == 4 and not rc["averaged"]
    w = {"cost": 60, "delay": 40}
    s = {"O1": {"cost": 5, "delay": 5}, "O2": {"cost": 3, "delay": 1}, "O3": {"cost": 2, "delay": 4},
         "O4": {"cost": 4, "delay": 3}}
    gates = {"structural": {"O1": "FAIL", "O2": "PASS", "O3": "PASS", "O4": "UNKNOWN"}}
    r = am.gated_decision_matrix(list(s), gates, w, s)
    assert r["status"]["O1"] == "EXCLUDED" and r["excluded_despite_top_score"] == ["O1"]
    assert r["status"]["O4"] == "CONDITIONAL"


def test_example_strategic_programme():
    inits = {"INIT-01": {"duration": 3, "fte": 1.5, "deps": []},
             "INIT-02": {"duration": 4, "fte": 1.0, "deps": ["INIT-01"]},
             "INIT-03": {"duration": 6, "fte": 2.0, "deps": ["INIT-01"]},
             "INIT-04": {"duration": 4, "fte": 1.5, "deps": ["INIT-02", "INIT-03"]},
             "INIT-05": {"duration": 3, "fte": 0.5, "deps": ["INIT-03"]}}
    s = am.schedule(inits)
    assert s["duration"] == 13 and s["critical_path"] == ["INIT-01", "INIT-03", "INIT-04"]
    prof = am.fte_profile(inits, s)
    assert [prof[m] for m in (1, 4, 7, 8, 12, 13)] == [1.5, 3.0, 3.0, 2.0, 2.0, 1.5]
    assert am.over_allocation(prof, 2.5) == [4, 5, 6, 7]
    kpis = [{"id": "KPI-02", "name": "PM compliance", "indicator_type": "leading", "objective": "reliable"},
            {"id": "KPI-04", "name": "Repeat failure rate (criticality A)", "indicator_type": "lagging",
             "objective": "reliable"}]
    issues = [i for i in am.kpi_set_check(kpis) if "missing" not in i]
    assert issues == []
