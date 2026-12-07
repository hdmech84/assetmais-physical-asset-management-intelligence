"""Static validation of the package (level 1) plus library unit checks not covered elsewhere."""
import os
import re

from _harness import SKILL_DIR, am, approx


def _read(rel):
    with open(os.path.join(SKILL_DIR, rel), encoding="utf-8") as f:
        return f.read()


def _frontmatter():
    s = _read("SKILL.md")
    m = re.match(r"^---\n(.*?)\n---\n", s, re.S)
    assert m, "SKILL.md must start with YAML frontmatter"
    fm, body = m.group(1), s[m.end():]
    name = re.search(r"^name:\s*(.+)$", fm, re.M).group(1).strip().strip("'\"")  # YAML may quote
    desc = re.search(r"^description:\s*(.+)$", fm, re.M).group(1).strip()
    return fm, body, name, desc


def test_S01_frontmatter_rules():
    fm, body, name, desc = _frontmatter()
    assert re.fullmatch(r"[a-z0-9-]{1,64}", name), name
    assert "claude" not in name and "anthropic" not in name
    assert 0 < len(desc) <= 1024, len(desc)
    assert "<" not in desc and ">" not in desc
    assert os.path.basename(SKILL_DIR) == name, "folder name must match skill name"


def test_S02_body_size():
    _, body, _, _ = _frontmatter()
    est_tokens = len(body) / 4
    assert est_tokens < 5000, f"SKILL.md body ~{est_tokens:.0f} tokens; keep under ~5k"


def test_S03_referenced_files_exist():
    s = _read("SKILL.md")
    for ref in set(re.findall(r"`((?:references|examples|scripts|tests)/[^`\s]+)`", s)):
        assert os.path.exists(os.path.join(SKILL_DIR, ref)), f"missing {ref}"
    for root, _, files in os.walk(os.path.join(SKILL_DIR, "references")):
        for fn in files:
            txt = _read(os.path.join("references", fn))
            for ref in set(re.findall(r"`((?:references|examples|scripts)/[^`\s]+\.(?:md|py))`", txt)):
                assert os.path.exists(os.path.join(SKILL_DIR, ref)), f"{fn}: missing {ref}"


def test_S04_versions_consistent():
    fm, _, _, _ = _frontmatter()
    v = re.search(r"version:\s*'?([\d.]+)'?", fm).group(1)
    assert v == am.__version__ == "2.2.0", (v, am.__version__)
    assert "## [2.2.0]" in _read("CHANGELOG.md") and "## [2.1.1]" in _read("CHANGELOG.md") and "## [2.1.0]" in _read("CHANGELOG.md")


def test_S05_examples_claims_are_backed():
    """Every example that says its figures are checked automatically must name a test that exists."""
    tests_src = "".join(_read(os.path.join("tests", f)) for f in os.listdir(os.path.join(SKILL_DIR, "tests"))
                        if f.endswith(".py"))
    for fn in os.listdir(os.path.join(SKILL_DIR, "examples")):
        txt = _read(os.path.join("examples", fn))
        for t in re.findall(r"`(test_[A-Za-z0-9_]+)`", txt):
            assert f"def {t}(" in tests_src, f"{fn} cites {t}, which does not exist"
        assert not re.search(r"\bscenarios? S\d\d\b", txt), f"{fn} cites unshipped S-scenarios"


def test_S06_no_promotional_or_compliance_language():
    for root, _, files in os.walk(SKILL_DIR):
        for fn in files:
            if fn.endswith(".md") and "tests" not in root:
                txt = open(os.path.join(root, fn), encoding="utf-8").read()
                assert not re.search(r"\b(buy now|purchase our|book a demo|contact us for pricing|our products?)\b", txt, re.I), fn
                assert not re.search(r"\bthis skill (makes|ensures) .*compliant\b", txt, re.I), fn


def test_S07_final_qc_present():
    s = _read("SKILL.md")
    assert "Final quality control" in s
    for n in range(1, 9):
        assert f"{n}. " in s
    assert len(am.FINAL_QC) == 8


def test_U01_weibull_censoring_scenario():
    """Dataset quoted in references/reliability-and-maintenance-methodologies.md section 5."""
    t = [1200, 1900, 2500, 3100, 3700, 4300, 2000, 3500, 4500, 5000]
    f = [1] * 6 + [0] * 4
    a = am.weibull_mle(t, f)
    b = am.weibull_mle(t[:6], [1] * 6)
    approx(a["eta"], 4286, 1); approx(b["eta"], 3129, 1)
    db, de = am.weibull_score(t, f, a["beta"], a["eta"])
    assert abs(db) < 1e-6 and abs(de) < 1e-6


def test_U02_availability_definitions():
    approx(am.availability("inherent", mtbf=1000, mttr=10)["value"], 1000 / 1010, 1e-12)
    approx(am.availability("operational", uptime=8000, downtime=760)["value"], 8000 / 8760, 1e-12)
    assert "active repair" in am.mttr(30, 3)["note"]


def test_U03_inspection_interval():
    approx(am.inspection_interval(60, 14, 2)["interval"], 23, 1e-9)
    assert am.inspection_interval(10, 14)["interval"] is None


def test_U04_decision_gate_unchanged():
    g = am.decision_gate(hazard_potentially_serious=True, risk_criteria_available=False,
                         authorised_decision_maker=None, approval_evidence=False,
                         critical_unknowns=[], evidence_sufficient_for_permanent=True)
    assert g["classification"].startswith("B") and not g["risk_acceptance_claim_allowed"]


def test_S08_examples_pass_response_lint():
    """Worked examples are model answers: they must not trip the red-flag lint.
    (References are exempt: they quote prohibited phrases as counter-examples.)"""
    for fn in os.listdir(os.path.join(SKILL_DIR, "examples")):
        hits = am.response_lint(_read(os.path.join("examples", fn)))
        assert hits == [], (fn, hits)
