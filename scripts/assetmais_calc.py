"""
AssetMAIS calculation library (v2.1.1)

Tested helper functions for the AssetMAIS Physical Asset Management Intelligence skill.
Claude should import these functions rather than re-deriving formulas ad hoc, so that
denominators, sign conventions and probability definitions stay consistent.

Usage inside a session:
    import sys; sys.path.insert(0, "<skill folder>/scripts")
    import assetmais_calc as am

Conventions used throughout (see references/technical-quality-assurance.md):
- Costs are POSITIVE numbers in present-value-of-cost (PVC) analyses. Lower PVC is better.
- Residual (salvage) value is a CREDIT: entered as a negative cost at the horizon year.
- Disposal / decommissioning cost is a positive cost in the year it occurs.
- Capital is incurred at the START of a year (time t = k); recurrent annual costs at the END
  of each year (time t = 1..H). Any other convention must be stated.
- Percentages are returned as values in [0, 100] with the numerator and denominator alongside.

Licence: CC BY 4.0. Attribution: AssetMAIS (www.assetmais.com).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

__version__ = "2.1.1"

# ---------------------------------------------------------------------------
# 0. Generic helpers
# ---------------------------------------------------------------------------


def pct(numerator: float, denominator: float, dp: int = 1) -> dict:
    """Percentage with its basis. Never divides silently by zero."""
    if denominator == 0:
        return {"value": None, "numerator": numerator, "denominator": 0,
                "note": "denominator is zero; KPI undefined"}
    if numerator < 0 or denominator < 0:
        raise ValueError("numerator and denominator must be non-negative counts")
    value = round(100.0 * numerator / denominator, dp)
    if value > 100.0 + 1e-9:
        raise ValueError(f"percentage {value} > 100: numerator is not a subset of denominator")
    return {"value": value, "numerator": numerator, "denominator": denominator}


# ---------------------------------------------------------------------------
# 1. Asset data: value classification, identity, data quality
# ---------------------------------------------------------------------------

# Value categories. They are deliberately NOT interchangeable.
VALID = "VALID"                      # populated, passes field rules
INVALID = "INVALID"                  # populated, fails format / range / list rule
ZERO_INVALID = "ZERO_INVALID"        # numeric zero where the field does not allow zero
BLANK = "BLANK"                      # null / empty string
PLACEHOLDER = "PLACEHOLDER"          # system or migration filler (TBA, 1900-01-01, "-")
UNKNOWN_DECLARED = "UNKNOWN_DECLARED"  # someone recorded that the value is not known
NOT_APPLICABLE = "NOT_APPLICABLE"    # N/A where the field genuinely does not apply
NA_NOT_PERMITTED = "NA_NOT_PERMITTED"  # N/A entered where the field DOES apply
CONFLICT = "CONFLICT"                # duplicate records hold different valid values

MISSING_CATEGORIES = {BLANK, PLACEHOLDER, UNKNOWN_DECLARED, NA_NOT_PERMITTED}
POPULATED_CATEGORIES = {VALID, INVALID, ZERO_INVALID, CONFLICT}

DEFAULT_PLACEHOLDERS = {"tba", "tbc", "tbd", "-", "--", "?", "xxx", "1900-01-01",
                        "01/01/1900", "1900-01-01 00:00:00", "9999-12-31"}
DEFAULT_UNKNOWN = {"unknown", "unk", "not known"}
DEFAULT_NA = {"n/a", "na", "not applicable"}


@dataclass
class FieldRule:
    """Organisation-specific rule for one register field.

    applies_to: asset classes for which the field is mandatory (None = all classes).
    na_allowed_for: classes where N/A is a legitimate value (field not applicable).
    allowed: controlled list (case-insensitive) or None.
    kind: "text", "number" or "date".
    zero_allowed: whether numeric zero is a legitimate value for this field.
    """
    name: str
    kind: str = "text"
    mandatory: bool = True
    applies_to: Optional[set] = None
    na_allowed_for: set = field(default_factory=set)
    allowed: Optional[set] = None
    zero_allowed: bool = False
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    min_date: Optional[date] = None
    max_date: Optional[date] = None
    regex: Optional[str] = None
    placeholders: set = field(default_factory=lambda: set(DEFAULT_PLACEHOLDERS))

    def applies(self, asset_class: str) -> bool:
        if asset_class in self.na_allowed_for:
            return False
        return self.applies_to is None or asset_class in self.applies_to


def _parse_date(s: str) -> Optional[date]:
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def classify_value(value, rule: FieldRule, asset_class: str) -> str:
    """Classify one register value. Blank, placeholder, unknown, N/A and zero stay distinct."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return BLANK if rule.applies(asset_class) else NOT_APPLICABLE
    s = str(value).strip()
    low = s.lower()
    if low in ("", "nan", "none", "null", "nat"):
        return BLANK if rule.applies(asset_class) else NOT_APPLICABLE
    if low in DEFAULT_NA:
        return NOT_APPLICABLE if not rule.applies(asset_class) else NA_NOT_PERMITTED
    if not rule.applies(asset_class):
        # A value recorded for a non-applicable field is kept but does not count.
        return NOT_APPLICABLE
    if low in DEFAULT_UNKNOWN:
        return UNKNOWN_DECLARED
    if low in {p.lower() for p in rule.placeholders}:
        return PLACEHOLDER
    if rule.kind == "number":
        try:
            x = float(s)
        except ValueError:
            return INVALID
        if x == 0 and not rule.zero_allowed:
            return ZERO_INVALID
        if rule.min_value is not None and x < rule.min_value:
            return INVALID
        if rule.max_value is not None and x > rule.max_value:
            return INVALID
        return VALID
    if rule.kind == "date":
        d = _parse_date(s)
        if d is None:
            return INVALID
        if rule.min_date and d < rule.min_date:
            return INVALID
        if rule.max_date and d > rule.max_date:
            return INVALID
        return VALID
    if rule.allowed is not None and low not in {a.lower() for a in rule.allowed}:
        return INVALID
    if rule.regex and not re.fullmatch(rule.regex, s):
        return INVALID
    return VALID


def _norm(v) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return ""
    return re.sub(r"\s+", " ", str(v).strip().lower())


def resolve_identity(records: List[dict], id_field: str = "asset_id",
                     match_fields: Sequence[str] = ("manufacturer", "serial_number"),
                     ignore_fields: Sequence[str] = ()) -> dict:
    """Separate register records from unique physical assets.

    Returns counts and evidence. Nothing is deleted: duplicates are CANDIDATES for review.
    - exact duplicate records: same ID and identical values in every compared field
    - conflicting ID groups: same ID, different values in at least one field
    - cross-ID candidates: different IDs sharing all match_fields (e.g. manufacturer + serial)
    The unique-asset count is reported as a range when cross-ID candidates are unresolved.
    """
    by_id: Dict[str, List[int]] = {}
    for i, r in enumerate(records):
        by_id.setdefault(str(r[id_field]).strip(), []).append(i)

    exact_dup_records = 0
    conflicting: Dict[str, List[str]] = {}
    for aid, idxs in by_id.items():
        if len(idxs) < 2:
            continue
        keys = set(records[idxs[0]].keys()) - set(ignore_fields)
        fingerprints = {tuple(_norm(records[i].get(k)) for k in sorted(keys)) for i in idxs}
        if len(fingerprints) == 1:
            exact_dup_records += len(idxs) - 1
        else:
            diff_fields = sorted(k for k in keys
                                 if len({_norm(records[i].get(k)) for i in idxs}) > 1)
            conflicting[aid] = diff_fields

    # Cross-ID candidates on match fields (only where all match fields are populated)
    sig: Dict[tuple, set] = {}
    for aid, idxs in by_id.items():
        r = records[idxs[0]]
        key = tuple(_norm(r.get(f)) for f in match_fields)
        if all(k and k not in DEFAULT_NA and k not in DEFAULT_UNKNOWN
               and k not in DEFAULT_PLACEHOLDERS for k in key):
            sig.setdefault(key, set()).add(aid)
    cross = [tuple(sorted(s)) for s in sig.values() if len(s) > 1]
    cross.sort()

    distinct_ids = len(by_id)
    possible_merges = sum(len(c) - 1 for c in cross)
    return {
        "records": len(records),
        "distinct_ids": distinct_ids,
        "surplus_records": len(records) - distinct_ids,
        "exact_duplicate_records": exact_dup_records,
        "conflicting_id_groups": conflicting,
        "cross_id_candidates": cross,
        "unique_assets_min": distinct_ids - possible_merges,
        "unique_assets_max": distinct_ids,
        "uniqueness_pct": pct(distinct_ids, len(records)),
        "note": "Candidates require owner review; nothing has been merged or deleted.",
    }


def canonical_assets(records: List[dict], rules: Dict[str, FieldRule],
                     id_field: str = "asset_id", class_field: str = "asset_class") -> Dict[str, dict]:
    """One canonical row per asset ID: field -> (category, value).

    If duplicate records hold different VALID values the field is CONFLICT (populated, but a
    consistency defect). If at least one record is VALID the asset counts as populated.
    """
    by_id: Dict[str, List[dict]] = {}
    for r in records:
        by_id.setdefault(str(r[id_field]).strip(), []).append(r)
    out: Dict[str, dict] = {}
    priority = [VALID, INVALID, ZERO_INVALID, NA_NOT_PERMITTED, UNKNOWN_DECLARED,
                PLACEHOLDER, BLANK, NOT_APPLICABLE]
    for aid, rs in by_id.items():
        cls = str(rs[0].get(class_field, "")).strip()
        row = {"_class": cls}
        for fname, rule in rules.items():
            cats = [(classify_value(r.get(fname), rule, cls), r.get(fname)) for r in rs]
            valid_vals = {_norm(v) for c, v in cats if c == VALID}
            if len(valid_vals) > 1:
                row[fname] = (CONFLICT, sorted(valid_vals))
            else:
                best = min(cats, key=lambda cv: priority.index(cv[0]))
                row[fname] = best
        out[aid] = row
    return out


def data_quality(records: List[dict], rules: Dict[str, FieldRule],
                 id_field: str = "asset_id", class_field: str = "asset_class") -> dict:
    """Completeness, validity, consistency and uniqueness reported SEPARATELY.

    Denominators:
    - completeness: unique assets for which the field applies (N/A-permitted classes excluded)
    - validity: populated values (completeness numerator)
    - consistency: populated values (a CONFLICT fails consistency, not completeness)
    - uniqueness: register records
    Accuracy needs a field / document verification sample: see accuracy_from_sample().
    """
    canon = canonical_assets(records, rules, id_field, class_field)
    ident = resolve_identity(records, id_field)
    per_field = {}
    tot_pop = tot_app = 0
    for fname, rule in rules.items():
        counts: Dict[str, int] = {}
        evidence: Dict[str, List[str]] = {}
        for aid, row in canon.items():
            cat = row[fname][0]
            counts[cat] = counts.get(cat, 0) + 1
            if cat not in (VALID, NOT_APPLICABLE):
                evidence.setdefault(cat, []).append(aid)
        applicable = sum(n for c, n in counts.items() if c != NOT_APPLICABLE)
        populated = sum(n for c, n in counts.items() if c in POPULATED_CATEGORIES)
        valid = counts.get(VALID, 0) + counts.get(CONFLICT, 0)
        consistent = populated - counts.get(CONFLICT, 0)
        per_field[fname] = {
            "applicable_assets": applicable,
            "completeness": pct(populated, applicable),
            "validity": pct(valid, populated),
            "consistency": pct(consistent, populated),
            "missing_breakdown": {c: counts.get(c, 0) for c in sorted(MISSING_CATEGORIES)},
            "not_applicable": counts.get(NOT_APPLICABLE, 0),
            "defect_evidence": {k: sorted(v) for k, v in evidence.items()},
        }
        tot_pop += populated
        tot_app += applicable
    # v2.1: record-level completeness reported beside asset-level, never instead of it
    rec_level = {}
    for fname, rule in rules.items():
        app = pop = 0
        for r in records:
            cat = classify_value(r.get(fname), rule, str(r.get(class_field, "")).strip())
            if cat == NOT_APPLICABLE:
                continue
            app += 1
            pop += cat in POPULATED_CATEGORIES
        rec_level[fname] = pct(pop, app)
        per_field[fname]["record_level_completeness"] = rec_level[fname]
    return {
        "records": ident["records"],
        "unique_asset_ids": ident["distinct_ids"],
        "fields": per_field,
        "overall_cell_completeness": pct(tot_pop, tot_app),
        "uniqueness": ident["uniqueness_pct"],            # ID uniqueness (distinct IDs / records)
        "id_uniqueness": ident["uniqueness_pct"],
        "asset_uniqueness_range": {
            "if_all_candidates_confirmed": pct(ident["unique_assets_min"], ident["records"]),
            "if_no_candidates_confirmed": pct(ident["unique_assets_max"], ident["records"]),
        },
        "identity": ident,
        "accuracy": "NOT MEASURED - requires independent field or document verification sample",
        "levels_note": ("Asset-level completeness (unique assets) is the decision measure; "
                        "record-level completeness is a data-entry diagnostic."),
    }


def wilson_interval(successes: int, n: int, conf: float = 0.95) -> Tuple[float, float]:
    from scipy.stats import norm
    if n == 0:
        return (0.0, 1.0)
    z = norm.ppf(1 - (1 - conf) / 2)
    p = successes / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def accuracy_from_sample(n_checked: int, n_correct: int, conf: float = 0.95) -> dict:
    lo, hi = wilson_interval(n_correct, n_checked, conf)
    return {"accuracy": pct(n_correct, n_checked), "ci_low_pct": round(100 * lo, 1),
            "ci_high_pct": round(100 * hi, 1), "confidence": conf,
            "note": "Valid only for the population the sample was drawn from."}


def condition_summary(condition_by_asset: Dict[str, object], poor_threshold: float,
                      scale_min: float = 1, scale_max: float = 5,
                      higher_is_worse: bool = True) -> dict:
    """Separate condition DATA coverage from PHYSICAL condition.

    Assets without a valid grade are 'UNASSESSED' - never counted as poor or good.
    Poor share uses assessed assets as the denominator.
    """
    assessed, unassessed = {}, []
    for aid, v in condition_by_asset.items():
        try:
            g = float(v)
            if scale_min <= g <= scale_max:
                assessed[aid] = g
                continue
        except (TypeError, ValueError):
            pass
        unassessed.append(aid)
    if higher_is_worse:
        poor = [a for a, g in assessed.items() if g >= poor_threshold]
    else:
        poor = [a for a, g in assessed.items() if g <= poor_threshold]
    return {
        "assets": len(condition_by_asset),
        "coverage": pct(len(assessed), len(condition_by_asset)),
        "assessed": len(assessed),
        "unassessed_assets": sorted(unassessed),
        "poor_share_of_assessed": pct(len(poor), len(assessed)),
        "poor_assets": sorted(poor),
        "physical_condition_of_unassessed": "UNKNOWN",
        "note": ("Coverage measures condition DATA; poor share describes assessed assets only. "
                 "Low coverage widens uncertainty; it is not evidence of poor condition."),
    }


# ---------------------------------------------------------------------------
# 2. Classification bands (criticality, data quality scores, condition grades)
# ---------------------------------------------------------------------------


@dataclass
class Band:
    label: str
    lower: float           # inclusive
    upper: float           # exclusive, unless upper_inclusive
    upper_inclusive: bool = False


def check_bands(bands: Sequence[Band], domain: Tuple[float, float]) -> dict:
    """Detect overlaps and gaps in a banding scheme over a closed domain."""
    issues = []
    bs = sorted(bands, key=lambda b: (b.lower, b.upper))
    for b in bs:
        if b.upper < b.lower:
            issues.append(f"{b.label}: upper < lower")
    for a, b in zip(bs, bs[1:]):
        if b.lower < a.upper or (b.lower == a.upper and a.upper_inclusive):
            issues.append(f"overlap between {a.label} and {b.label} at {b.lower}")
        elif b.lower > a.upper:
            issues.append(f"gap between {a.label} and {b.label}: ({a.upper}, {b.lower})")
    if bs and bs[0].lower > domain[0]:
        issues.append(f"gap below {bs[0].label}: [{domain[0]}, {bs[0].lower})")
    if bs and (bs[-1].upper < domain[1] or
               (bs[-1].upper == domain[1] and not bs[-1].upper_inclusive)):
        issues.append(f"domain maximum {domain[1]} not covered by {bs[-1].label}")
    return {"valid": not issues, "issues": issues}


def classify_band(x: float, bands: Sequence[Band]) -> str:
    hits = [b.label for b in bands
            if b.lower <= x < b.upper or (b.upper_inclusive and x == b.upper)]
    if len(hits) != 1:
        raise ValueError(f"value {x} falls in {len(hits)} bands {hits}; fix banding first")
    return hits[0]


DQ_SCORE_BANDS = [Band("1", 0, 50), Band("2", 50, 70), Band("3", 70, 85),
                  Band("4", 85, 95), Band("5", 95, 100, upper_inclusive=True)]


def criticality_max_method(scores: Dict[str, int], bands: Sequence[Band],
                           override_categories: Iterable[str] = ("safety", "environment"),
                           override_threshold: int = 4, top_band: str = "A") -> dict:
    m = max(scores.values())
    label = classify_band(m, bands)
    overridden = any(scores.get(c, 0) >= override_threshold for c in override_categories)
    if overridden:
        label = top_band
    return {"max_score": m, "band": label, "override_applied": overridden}


# ---------------------------------------------------------------------------
# 3. Reliability
# ---------------------------------------------------------------------------


def mtbf_ci(total_time: float, failures: int, conf: float = 0.90) -> dict:
    """Two-sided CI for MTBF, time-truncated, constant failure rate (chi-squared)."""
    from scipy.stats import chi2
    a = 1 - conf
    if failures == 0:
        lower = 2 * total_time / chi2.ppf(conf, 2)  # one-sided lower bound
        return {"mtbf": None, "lower": lower, "upper": None, "one_sided": True,
                "assumption": "constant failure rate; zero failures gives lower bound only"}
    return {
        "mtbf": total_time / failures,
        "lower": 2 * total_time / chi2.ppf(1 - a / 2, 2 * failures + 2),
        "upper": 2 * total_time / chi2.ppf(a / 2, 2 * failures),
        "one_sided": False,
        "assumption": "constant failure rate (test for trend first); time-truncated data",
        "indicative": failures < 5,
    }


def laplace_test(event_times: Sequence[float], T: float) -> dict:
    n = len(event_times)
    if n == 0:
        return {"U": None, "n": 0, "conclusion": "no events"}
    U = (sum(event_times) / n - T / 2) / (T * math.sqrt(1 / (12 * n)))
    if U > 1.96:
        c = "significant deterioration (95%)"
    elif U < -1.96:
        c = "significant improvement (95%)"
    else:
        c = "no statistically significant trend at 95%"
    return {"U": U, "n": n, "conclusion": c}


def crow_amsaa(event_times: Sequence[float], T: float) -> dict:
    n = len(event_times)
    beta = n / sum(math.log(T / t) for t in event_times)
    lam = n / T ** beta
    return {"beta": beta, "lambda": lam, "n": n}


def weibull_mle(times: Sequence[float], failed: Sequence[bool]) -> dict:
    """Two-parameter Weibull MLE with right-censoring (suspensions kept).

    Solved via the profile-likelihood equation for beta, then eta in closed form.
    """
    from scipy.optimize import brentq
    t = [float(x) for x in times]
    d = [bool(f) for f in failed]
    r = sum(d)
    if r < 2:
        raise ValueError("at least 2 failures needed for a 2-parameter Weibull fit")
    lnf = [math.log(ti) for ti, di in zip(t, d) if di]

    def g(b):
        tb = [ti ** b for ti in t]
        s0 = sum(tb)
        s1 = sum(x * math.log(ti) for x, ti in zip(tb, t))
        return s1 / s0 - 1 / b - sum(lnf) / r

    beta = brentq(g, 0.01, 50)
    eta = (sum(ti ** beta for ti in t) / r) ** (1 / beta)
    return {"beta": beta, "eta": eta, "failures": r, "suspensions": len(t) - r,
            "n": len(t), "indicative": r < 10,
            "b10": eta * (-math.log(0.9)) ** (1 / beta)}


def weibull_score(times, failed, beta, eta) -> Tuple[float, float]:
    """Partial derivatives of the censored log-likelihood (should be ~0 at the MLE)."""
    dl_db = dl_de = 0.0
    for ti, di in zip(times, failed):
        z = (ti / eta) ** beta
        if di:
            dl_db += 1 / beta + math.log(ti / eta)
            dl_de += -beta / eta
        dl_db += -z * math.log(ti / eta)
        dl_de += beta * z / eta
    return dl_db, dl_de


# Probability vocabulary - these are NOT interchangeable
def expected_failures(rate_per_year: float, years: float) -> float:
    """Expected NUMBER of failures (recurrent, repairable item, constant rate)."""
    return rate_per_year * years


def prob_at_least_one(rate_per_year: float, years: float) -> float:
    """Probability of AT LEAST ONE failure in the period (homogeneous Poisson process)."""
    return 1 - math.exp(-rate_per_year * years)


def weibull_conditional_pof(beta: float, eta: float, age: float, interval: float) -> float:
    """Probability a survivor of age `age` fails within the next `interval` (non-repairable)."""
    return 1 - math.exp((age / eta) ** beta - ((age + interval) / eta) ** beta)


def pfd_avg_simple(lambda_du_per_hour: float, test_interval_hours: float) -> dict:
    """Simplified average probability of failure on demand, single channel: PFDavg ~ lambda_DU*T/2.

    Valid only when lambda_DU * T << 1, perfect proof testing, no common cause, no repair time.
    Use the organisation's functional safety method for safety instrumented functions.
    """
    x = lambda_du_per_hour * test_interval_hours
    return {"pfd_avg": x / 2, "valid_approximation": x < 0.1,
            "assumptions": "single channel, perfect proof test, lambda*T << 1"}


def binomial_tail(k: int, n: int, p: float) -> float:
    """P(X >= k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def compare_groups(failures_a: int, hours_a: float, failures_b: int, hours_b: float) -> dict:
    """Conditional binomial test: are group A's failures disproportionate to its exposure?"""
    n = failures_a + failures_b
    p = hours_a / (hours_a + hours_b)
    pval = binomial_tail(failures_a, n, p)
    return {"exposure_share_a": p, "failure_share_a": failures_a / n if n else None,
            "p_value_one_sided": pval, "significant_5pct": pval < 0.05,
            "note": "Association with exposure only; does not establish cause."}


def vibration_screen(n_measurements: int, has_spectrum: bool, has_phase: bool,
                     operating_condition_recorded: bool, threshold_source: str) -> dict:
    """Gate on what a vibration dataset can support. Thresholds without a stated source are
    screening guidance only."""
    diagnosis_allowed = (n_measurements >= 2 and has_spectrum and operating_condition_recorded)
    return {
        "diagnosis_of_mechanism_allowed": diagnosis_allowed,
        "phase_based_conclusion_allowed": has_phase and diagnosis_allowed,
        "threshold_status": ("site/OEM/standard criterion" if threshold_source in
                             ("OEM", "site", "standard") else "screening guidance only"),
        "note": ("A single overall reading supports screening and escalation, not a "
                 "failure-mechanism diagnosis."),
    }


def investigation_check(record: dict) -> List[str]:
    """Structural check of a failure investigation record. Returns a list of defects."""
    issues = []
    for key in ("symptom", "failure_mode", "mechanism", "cause", "consequence"):
        if not record.get(key):
            issues.append(f"missing {key}")
    if record.get("mechanism_status") == "confirmed" and not record.get("physical_evidence"):
        issues.append("mechanism claimed confirmed without teardown / physical evidence")
    if record.get("containment_waits_for_rca"):
        issues.append("containment deferred until root cause confirmed")
    if not record.get("containment_actions"):
        issues.append("no immediate containment actions defined")
    if not record.get("comparison_with_unaffected"):
        issues.append("no comparison with unaffected assets")
    if not record.get("evidence_preserved"):
        issues.append("failed components / original evidence not preserved")
    if record.get("component_location") not in ("pump", "motor", "gearbox", "other"):
        issues.append("bearing location (pump vs motor etc.) not specified")
    return issues


# ---------------------------------------------------------------------------
# 4. Lifecycle economics (cost convention: costs positive, residual value negative)
# ---------------------------------------------------------------------------


def discount_factor(r: float, t: float) -> float:
    return (1 + r) ** -t


def pv(cashflows: Dict[float, float], r: float) -> float:
    """Present value of {time: amount}. Costs positive; credits (residual value) negative."""
    return sum(a * discount_factor(r, t) for t, a in cashflows.items())


def annuity_factor(r: float, n: int) -> float:
    return n if r == 0 else (1 - (1 + r) ** -n) / r


def eac(pv_cost: float, r: float, n: int) -> float:
    return pv_cost / annuity_factor(r, n)


def straight_line_residual(capex: float, life: float, age_at_horizon: float) -> float:
    """Residual value as a POSITIVE amount; enter it in cash flows as a negative cost."""
    remaining = max(0.0, life - age_at_horizon)
    return capex * remaining / life


@dataclass
class AssetCosts:
    """Cost model for one asset in a replacement study. All annual functions take asset AGE
    in the year (1 = first year in service for a new asset)."""
    capex: float                                   # incl. installation / transition
    maintenance: Callable[[int], float]
    operating: Callable[[int], float]              # energy etc.
    expected_failures: Callable[[int], float]      # expected NUMBER of failures in that year
    failure_consequence: float                     # cost per failure incl. downtime
    life: float
    disposal_cost: float = 0.0
    start_age: int = 0                             # age at t=0 (defender)
    residual_override: Optional[Callable[[int], float]] = None

    def annual(self, age: int) -> Dict[str, float]:
        return {"maintenance": self.maintenance(age), "operating": self.operating(age),
                "risk": self.expected_failures(age) * self.failure_consequence}


def replacement_plan_cashflows(defender: AssetCosts, challenger: AssetCosts,
                               replace_year: int, horizon: int) -> Dict[float, float]:
    """Cash flows over a COMMON horizon for 'replace at start of year replace_year+1'.

    replace_year = 0 -> replace now; replace_year = horizon -> retain for the whole study.
    """
    cf: Dict[float, float] = {}

    def add(t, x):
        cf[t] = cf.get(t, 0.0) + x

    for t in range(1, horizon + 1):
        if t <= replace_year:
            a = defender.annual(defender.start_age + t)
        else:
            a = challenger.annual(t - replace_year)
        add(t, sum(a.values()))
    if replace_year < horizon:
        add(replace_year, challenger.capex + defender.disposal_cost)
        age_end = horizon - replace_year
        res = (challenger.residual_override(age_end) if challenger.residual_override
               else straight_line_residual(challenger.capex, challenger.life, age_end))
        add(horizon, -res)
    else:
        res = (defender.residual_override(defender.start_age + horizon)
               if defender.residual_override else 0.0)
        add(horizon, -res)
    return cf


def replacement_timing(defender: AssetCosts, challenger: AssetCosts, horizon: int,
                       r: float) -> dict:
    results = {}
    for k in range(0, horizon + 1):
        results[k] = pv(replacement_plan_cashflows(defender, challenger, k, horizon), r)
    best = min(results, key=results.get)
    return {"pvc_by_replace_year": results, "optimal_replace_year": best,
            "optimal_pvc": results[best], "horizon": horizon, "discount_rate": r,
            "convention": "capex start of year; annual costs end of year; residual credit at horizon"}


def materiality(pvc_a: float, pvc_b: float, threshold_pct: float = 5.0) -> dict:
    diff = pvc_b - pvc_a
    base = min(abs(pvc_a), abs(pvc_b))
    rel = 100 * abs(diff) / base if base else float("inf")
    return {"difference": diff, "relative_pct": rel, "material": rel >= threshold_pct,
            "sensitivity_required": rel < threshold_pct,
            "note": ("Difference below materiality threshold: do not declare a cost winner "
                     "without sensitivity analysis.") if rel < threshold_pct else ""}


def sensitivity(model: Callable[[dict], Dict[str, float]], base: dict,
                ranges: Dict[str, Tuple[float, float]]) -> dict:
    """One-at-a-time sensitivity. model(params) -> {option: PVC}. Reports ranking changes."""
    base_res = model(base)
    base_best = min(base_res, key=base_res.get)
    out = {"base": base_res, "base_preferred": base_best, "tests": {}}
    for p, (lo, hi) in ranges.items():
        row = {}
        for label, v in (("low", lo), ("high", hi)):
            params = dict(base, **{p: v})
            res = model(params)
            row[label] = {"value": v, "results": res, "preferred": min(res, key=res.get)}
        row["ranking_changes"] = any(row[x]["preferred"] != base_best for x in ("low", "high"))
        out["tests"][p] = row
    out["robust"] = not any(v["ranking_changes"] for v in out["tests"].values())
    return out


def breakeven(fn: Callable[[float], float], lo: float, hi: float, tol: float = 1e-9) -> Optional[float]:
    """Root of fn on [lo, hi] by bisection (fn = PVC difference as a function of one input)."""
    flo, fhi = fn(lo), fn(hi)
    if flo == 0:
        return lo
    if flo * fhi > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        fm = fn(mid)
        if abs(fm) < tol or (hi - lo) < tol:
            return mid
        if flo * fm < 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2


def motor_annual_energy_kwh(rated_kw: float, profile: Sequence[Tuple[float, float, float]]) -> float:
    """profile: [(hours, load_fraction_of_rated_shaft_power, efficiency_at_that_load)]."""
    return sum(h * rated_kw * load / eff for h, load, eff in profile)


# ---------------------------------------------------------------------------
# 5. Strategy, programmes and KPIs
# ---------------------------------------------------------------------------

ID_PATTERNS = {"gap": r"GAP-\d{2}", "initiative": r"INIT-\d{2}", "stage_gate": r"SG\d",
               "kpi": r"KPI-\d{2}", "benefit": r"BEN-\d{2}", "risk": r"RISK-\d{2}"}


def validate_identifiers(items: Dict[str, List[str]]) -> List[str]:
    """items: {namespace: [ids]}. Checks format, uniqueness and cross-namespace collisions."""
    issues, seen = [], {}
    for ns, ids in items.items():
        pat = ID_PATTERNS.get(ns)
        for i in ids:
            if pat and not re.fullmatch(pat, i):
                issues.append(f"{i}: does not match {ns} pattern {pat}")
            if i in seen:
                issues.append(f"{i}: used in both {seen[i]} and {ns}")
            seen[i] = ns
    return issues


KPI_REQUIRED = ["id", "name", "definition", "formula", "numerator", "denominator", "unit",
                "baseline", "target", "data_source", "owner", "frequency", "exclusions",
                "limitations", "indicator_type"]          # indicator_type added in v2.1

INDICATOR_TYPES = ("leading", "lagging")


def validate_kpi(kpi: dict) -> List[str]:
    issues = [f"{kpi.get('id', '?')}: missing {f}" for f in KPI_REQUIRED
              if kpi.get(f) in (None, "")]
    if kpi.get("unit") == "%" and kpi.get("denominator") and "/" not in str(kpi.get("formula", "")):
        issues.append(f"{kpi.get('id')}: percentage KPI formula does not show numerator / denominator")
    it = kpi.get("indicator_type")
    if it not in (None, "") and it not in INDICATOR_TYPES:
        issues.append(f"{kpi.get('id')}: indicator_type must be 'leading' or 'lagging'")
    tgt = str(kpi.get("target", "")).lower()
    if tgt and any(w in tgt for w in ("industry", "benchmark", "best practice")) and "source" not in tgt:
        issues.append(f"{kpi.get('id')}: external benchmark target without a named source")
    return issues


def kpi_value(numerator: float, denominator: float, unit: str) -> dict:
    if unit == "%":
        return pct(numerator, denominator)
    if denominator == 0:
        return {"value": None, "note": "denominator zero"}
    return {"value": numerator / denominator, "numerator": numerator, "denominator": denominator}


BENEFIT_REQUIRED = ["id", "description", "baseline", "target", "measurement_method",
                    "classification", "owner", "validation", "realisation_date"]


def validate_benefit(b: dict) -> List[str]:
    issues = [f"{b.get('id', '?')}: missing {f}" for f in BENEFIT_REQUIRED if b.get(f) in (None, "")]
    if b.get("classification") not in ("financial-cashable", "financial-non-cashable",
                                       "non-financial", None, ""):
        issues.append(f"{b.get('id')}: unknown classification")
    return issues


def schedule(initiatives: Dict[str, dict]) -> dict:
    """Earliest-start schedule. initiatives: {id: {duration, fte, deps: [...]}} (months)."""
    order, temp, perm = [], set(), set()

    def visit(n, path):
        if n in perm:
            return
        if n in temp:
            raise ValueError("dependency cycle: " + " -> ".join(path + [n]))
        temp.add(n)
        for d in initiatives[n].get("deps", []):
            if d not in initiatives:
                raise ValueError(f"{n} depends on unknown initiative {d}")
            visit(d, path + [n])
        temp.discard(n)
        perm.add(n)
        order.append(n)

    for n in initiatives:
        visit(n, [])
    start, finish = {}, {}
    for n in order:
        s = max([finish[d] for d in initiatives[n].get("deps", [])], default=0)
        start[n], finish[n] = s, s + initiatives[n]["duration"]
    end = max(finish.values())
    # critical path: walk back from the latest-finishing initiative through binding deps
    crit, cur = [], max(finish, key=finish.get)
    while cur:
        crit.append(cur)
        binding = [d for d in initiatives[cur].get("deps", []) if finish[d] == start[cur]]
        cur = binding[0] if binding else None
    return {"order": order, "start": start, "finish": finish, "duration": end,
            "critical_path": list(reversed(crit))}


def fte_profile(initiatives: Dict[str, dict], sched: dict) -> Dict[int, float]:
    months = int(math.ceil(sched["duration"]))
    prof = {m: 0.0 for m in range(1, months + 1)}
    for n, d in initiatives.items():
        for m in range(1, months + 1):
            if sched["start"][n] < m <= sched["finish"][n]:
                prof[m] += d["fte"]
    return prof


def over_allocation(profile: Dict[int, float], capacity: float) -> List[int]:
    return [m for m, v in profile.items() if v > capacity + 1e-9]


# ---------------------------------------------------------------------------
# 6. Decision and risk safeguards
# ---------------------------------------------------------------------------


def decision_gate(*, hazard_potentially_serious: bool, risk_criteria_available: bool,
                  authorised_decision_maker: Optional[str], approval_evidence: bool,
                  critical_unknowns: Sequence[str], evidence_sufficient_for_permanent: bool,
                  conditions: Sequence[str] = ()) -> dict:
    """Codifies the A / B / C decision classification and the risk-acceptance safeguard."""
    acceptance_claim_allowed = bool(risk_criteria_available and authorised_decision_maker
                                    and approval_evidence)
    if evidence_sufficient_for_permanent and not critical_unknowns:
        cls = "A"
    elif conditions:
        cls = "B"
    else:
        cls = "C"
    if hazard_potentially_serious and not risk_criteria_available and cls == "A":
        cls = "B"  # a permanent decision still needs criteria to evaluate residual risk
    return {
        "classification": {"A": "A - DECISION CAN BE MADE NOW",
                           "B": "B - CONDITIONAL DECISION",
                           "C": "C - FURTHER EVIDENCE REQUIRED"}[cls],
        "risk_acceptance_claim_allowed": acceptance_claim_allowed,
        "interim_controls_required": hazard_potentially_serious,
        "interim_controls_wait_for_root_cause": False,
        "required_statement": (None if acceptance_claim_allowed else
                               "Residual risk has not been formally evaluated or accepted. "
                               "Recommended controls are proposals for the accountable "
                               "decision-maker, assessed against the organisation's risk criteria."),
    }


def reconcile_condition(evidence: List[dict]) -> dict:
    """evidence: [{source, date (YYYY-MM-DD), method ('direct'|'desktop'|'indirect'), grade}].

    Never averages conflicting grades. Reports the latest direct observation as provisional
    and flags the conflict for verification.
    """
    grades = {e["grade"] for e in evidence}
    direct = sorted([e for e in evidence if e["method"] == "direct"], key=lambda e: e["date"])
    latest = direct[-1] if direct else sorted(evidence, key=lambda e: e["date"])[-1]
    conflict = (max(grades) - min(grades)) >= 2 if grades else False
    return {"conflict": conflict, "grades_seen": sorted(grades),
            "provisional_grade": latest["grade"], "basis": latest["source"],
            "averaged": False,
            "action": ("Verify by targeted inspection before a permanent decision; "
                       "apply interim controls if the worse grade implies a serious hazard.")
            if conflict else "Consistent evidence."}


def ai_priority(value, feasibility, data_readiness, org_readiness, risk,
                weights=(0.35, 0.20, 0.20, 0.15, 0.10), labelled_failure_events: Optional[int] = None,
                min_labelled_events: int = 20) -> dict:
    score = sum(w * s for w, s in zip(weights, (value, feasibility, data_readiness,
                                                 org_readiness, risk)))
    gate = data_readiness <= 2
    pred_ok = labelled_failure_events is None or labelled_failure_events >= min_labelled_events
    if gate:
        quadrant = "Data foundation first (data readiness gate)"
    elif value >= 3.5 and feasibility >= 3.5:
        quadrant = "Quick win"
    elif value >= 3.5:
        quadrant = "Strategic bet"
    elif feasibility >= 3.5:
        quadrant = "Fill-in"
    else:
        quadrant = "Deprioritise"
    return {"score": round(score, 2), "data_gate_applied": gate, "quadrant": quadrant,
            "supervised_predictive_model_supported": pred_ok and not gate,
            "note": (f"min_labelled_events={min_labelled_events} is a screening default, "
                     "not a statistical guarantee; set it per use case.")}


# ===========================================================================
# v2.1 ADDITIONS
# Each function below closes a defect class found in the v2.0 validation tests.
# ===========================================================================

# ---------------------------------------------------------------------------
# 7. Data quality framework (Priority 1)
# ---------------------------------------------------------------------------

DQ_DIMENSIONS = {
    # dimension: (question, numerator, denominator, level)
    "completeness": ("Is a real value recorded where the field applies?",
                     "unique assets with >= 1 populated value",
                     "unique assets for which the field applies", "asset"),
    "validity": ("Does the value obey format, range and list rules?",
                 "populated values that pass the rules", "populated values", "asset"),
    "consistency": ("Is the value recorded once, the same way, across records and systems?",
                    "populated values without CONFLICT", "populated values", "asset"),
    "uniqueness": ("Is each physical asset recorded once?",
                   "unique physical assets (or distinct IDs for ID uniqueness)",
                   "register records", "record"),
    "accuracy": ("Does the value match the physical asset or an authoritative document?",
                 "checked values found correct",
                 "values checked in an INDEPENDENT verification sample", "sample"),
    "condition_data_coverage": ("Does the asset have a valid, dated condition grade?",
                                "assets in scope with a valid condition grade",
                                "unique assets in scope", "asset"),
}

DUPLICATE_STATUSES = ("CANDIDATE", "UNDER_REVIEW", "CONFIRMED_DUPLICATE",
                      "REJECTED_NOT_DUPLICATE", "MERGED", "RETIRED")


def check_partition(total: float, parts: Dict[str, float], label: str = "",
                    tol: float = 1e-9) -> dict:
    """Reconciliation invariant: named parts must sum exactly to the total.

    Catches the class of error where a worked example quotes a total (e.g. 102 populated
    records) that its own stated segments (74 + 20 + 0 = 94) cannot produce.
    """
    s = sum(parts.values())
    ok = abs(s - total) <= tol
    return {"label": label, "total": total, "sum_of_parts": s, "parts": dict(parts),
            "reconciles": ok,
            "message": "reconciles" if ok else
            f"{label}: parts sum to {s}, not {total} - an input or an assumption is unstated"}


def completeness_record_vs_asset(records: List[dict], field_name: str, rule: FieldRule,
                                 entity_of: Callable[[dict], str],
                                 class_field: str = "asset_class") -> dict:
    """Record-level and asset-level completeness for one field, with reconciliation.

    entity_of(record) -> the physical-asset key (asset ID, or a CONFIRMED duplicate group ID).
    Asset level: an asset is populated if ANY of its records holds a populated value.
    Raw completeness counts CONFLICT as populated; resolved completeness counts only assets
    with one agreed valid value.
    Invariant: record_populated - asset_populated = populated records beyond the first
    populated record in each asset (checked and returned).
    """
    groups: Dict[str, List[dict]] = {}
    for r in records:
        groups.setdefault(entity_of(r), []).append(r)
    rec_app = rec_pop = 0
    asset_app = asset_pop = asset_resolved = conflicts = extra_populated = 0
    conflict_ids = []
    for key, rs in groups.items():
        cats = []
        for r in rs:
            c = classify_value(r.get(field_name), rule, str(r.get(class_field, "")).strip())
            cats.append((c, r.get(field_name)))
        app = [cv for cv in cats if cv[0] != NOT_APPLICABLE]
        rec_app += len(app)
        pop = [cv for cv in app if cv[0] in POPULATED_CATEGORIES]
        rec_pop += len(pop)
        if not app:
            continue
        asset_app += 1
        if pop:
            asset_pop += 1
            extra_populated += len(pop) - 1
            valid_vals = {_norm(v) for c, v in pop if c == VALID}
            if len(valid_vals) > 1:
                conflicts += 1
                conflict_ids.append(key)
            elif len(valid_vals) == 1:
                asset_resolved += 1
    inv = check_partition(rec_pop, {"asset_populated": asset_pop,
                                    "extra_populated_records": extra_populated},
                          label="record_populated = asset_populated + extra populated records")
    return {
        "field": field_name,
        "record_level": pct(rec_pop, rec_app),
        "asset_level_raw": pct(asset_pop, asset_app),
        "asset_level_resolved": pct(asset_resolved, asset_app),
        "consistency": pct(asset_pop - conflicts, asset_pop),
        "conflicting_assets": sorted(conflict_ids),
        "reconciliation": inv,
        "interpretation": ("Asset-level is the decision measure (what is known about the fleet). "
                           "Record-level is a data-entry diagnostic; a large gap between them "
                           "usually means sparse duplicate or shell records."),
    }


def uniqueness_measures(records: int, distinct_ids: int, *,
                        supplied_unique_assets: Optional[int] = None,
                        candidate_surplus_records: int = 0,
                        confirmed_surplus_records: int = 0) -> dict:
    """ID uniqueness vs physical-asset uniqueness, respecting supplied facts.

    - ID uniqueness = distinct IDs / records. It cannot see cross-ID duplicates.
    - Asset uniqueness = unique physical assets / records.
    - If the user SUPPLIES the unique-asset count, it is the basis (a FACT); the candidate
      mapping (which records are surplus) remains unconfirmed. A conflict between the supplied
      count and the data is FLAGGED, never silently overwritten.
    - If not supplied, report a range from confirmed and candidate surplus records.
    """
    out = {"records": records, "id_uniqueness": pct(distinct_ids, records)}
    implied_max = records - confirmed_surplus_records
    implied_min = records - confirmed_surplus_records - candidate_surplus_records
    if supplied_unique_assets is not None:
        out["basis"] = "supplied unique-asset count [FACT]"
        out["asset_uniqueness"] = pct(supplied_unique_assets, records)
        out["surplus_records"] = records - supplied_unique_assets
        consistent = implied_min <= supplied_unique_assets <= implied_max
        out["supplied_count_consistent_with_candidates"] = consistent
        out["mapping_status"] = ("record-to-asset mapping unconfirmed until owner review"
                                 if candidate_surplus_records else "mapping confirmed")
        if not consistent:
            out["flag"] = ("Supplied unique-asset count is outside the range implied by the "
                           f"data ({implied_min}-{implied_max}); raise as a discrepancy, do not "
                           "overwrite the supplied fact.")
    else:
        out["basis"] = "derived from data"
        out["asset_uniqueness_range"] = (pct(implied_min, records), pct(implied_max, records))
        out["unique_assets_range"] = (implied_min, implied_max)
    out["note"] = ("ID uniqueness of 100% does not show that physical assets are unique when "
                   "duplicates carry different IDs.")
    return out


def validate_duplicate_decision(d: dict) -> List[str]:
    """A duplicate is CONFIRMED only by an authorised owner with evidence, never by score."""
    issues = []
    st = d.get("status")
    if st not in DUPLICATE_STATUSES:
        issues.append(f"unknown status {st}")
    if st in ("CONFIRMED_DUPLICATE", "MERGED", "RETIRED"):
        for k in ("reviewer", "decision_date", "evidence", "surviving_id"):
            if not d.get(k):
                issues.append(f"{st} requires {k}")
        if d.get("basis") == "match_score_only":
            issues.append("a match score alone cannot confirm a duplicate")
    if st in ("MERGED", "RETIRED"):
        if not d.get("history_relinked"):
            issues.append("work orders / history not re-linked to surviving record")
        if d.get("financial_asset_linked") and not d.get("finance_reconciled"):
            issues.append("fixed-asset register not reconciled (risk of double depreciation)")
        if d.get("deleted"):
            issues.append("record deleted: retire as superseded instead, keep audit trail")
    if st == "REJECTED_NOT_DUPLICATE" and not d.get("suppress_reflag"):
        issues.append("rejected candidate should be suppressed from re-flagging")
    return issues


INDEPENDENT_VERIFICATION_METHODS = ("field_inspection", "nameplate", "authoritative_document",
                                    "independent_system_of_record")


def accuracy_from_verification(n_checked: int, n_correct: int, method: str,
                               conf: float = 0.95) -> dict:
    """Accuracy needs INDEPENDENT verification. Comparing the register with itself is refused."""
    if method not in INDEPENDENT_VERIFICATION_METHODS:
        raise ValueError(f"accuracy cannot be measured by '{method}'; use an independent "
                         f"method: {INDEPENDENT_VERIFICATION_METHODS}")
    out = accuracy_from_sample(n_checked, n_correct, conf)
    out["method"] = method
    return out


# ---------------------------------------------------------------------------
# 8. Reliability controls (Priority 2)
# ---------------------------------------------------------------------------


def failure_rate(failures: int, exposure: float, exposure_unit: str) -> dict:
    """Failures per unit of exposure. The exposure basis is always returned with the value."""
    if exposure <= 0:
        return {"value": None, "note": "exposure must be > 0"}
    return {"value": failures / exposure, "failures": failures, "exposure": exposure,
            "unit": f"failures per {exposure_unit}",
            "calendar_basis_warning": exposure_unit.lower().startswith(("month", "year", "day"))
            and "calendar time used; operating time preferred where available"}


def mttr(active_repair_hours: float, repairs: int) -> dict:
    if repairs == 0:
        return {"value": None, "note": "no repairs"}
    return {"value": active_repair_hours / repairs,
            "note": "MTTR = active repair time only; logistics and access delay belong in MDT"}


def availability(kind: str, **kw) -> dict:
    """kind: 'inherent' (mtbf, mttr), 'achieved' (mtbm, mean_maint_time),
    'operational' (uptime, downtime). Definition always returned."""
    if kind == "inherent":
        v = kw["mtbf"] / (kw["mtbf"] + kw["mttr"])
        d = "Ai = MTBF / (MTBF + MTTR); corrective only"
    elif kind == "achieved":
        v = kw["mtbm"] / (kw["mtbm"] + kw["mean_maint_time"])
        d = "Aa = MTBM / (MTBM + mean maintenance time); includes preventive"
    elif kind == "operational":
        v = kw["uptime"] / (kw["uptime"] + kw["downtime"])
        d = "Ao = uptime / (uptime + downtime); includes logistics delay"
    else:
        raise ValueError("kind must be inherent, achieved or operational")
    return {"value": v, "definition": d}


def zero_failure_comparator(pooled_failures: int, pooled_exposure: float,
                            comparator_exposure: float) -> dict:
    """Probability that a comparator with the POOLED rate shows zero failures by chance.

    A large value means the zero-failure asset is weak evidence of a real difference.
    """
    lam = pooled_failures / pooled_exposure
    p0 = math.exp(-lam * comparator_exposure)
    return {"pooled_rate": lam, "p_zero_by_chance": p0,
            "interpretation": ("weak evidence of a real difference" if p0 > 0.05
                               else "unlikely to be chance alone (association, not cause)")}


def demonstration_exposure(target_mtbf: float, conf: float = 0.90, failures: int = 0) -> float:
    """Exposure needed to demonstrate MTBF >= target at confidence conf with `failures` allowed
    (time-truncated, constant rate): T = target * chi2(conf; 2r+2) / 2."""
    from scipy.stats import chi2
    return target_mtbf * chi2.ppf(conf, 2 * failures + 2) / 2


def inspection_interval(pf_interval: float, time_to_act: float, opportunities: int = 2) -> dict:
    """Condition-monitoring interval <= (P-F - time to act) / opportunities. P-F is usually an
    ESTIMATE; returned with that flag."""
    window = pf_interval - time_to_act
    if window <= 0:
        return {"interval": None, "note": "P-F interval shorter than time to act: "
                "consider online monitoring or a different strategy"}
    return {"interval": window / opportunities, "pf_basis": "ESTIMATE unless measured",
            "opportunities": opportunities}


HYPOTHESIS_STATUSES = ("SUSPECTED", "PROBABLE", "CONFIRMED", "VERIFIED_EFFECTIVE", "REFUTED")


def check_hypothesis(h: dict) -> List[str]:
    """Each hypothesis needs supporting evidence, refuting evidence, a discriminating test and
    a status that the evidence can carry."""
    issues = []
    hid = h.get("id", "?")
    for k in ("asset", "cause", "mechanism", "evidence_required", "confirms_if", "refutes_if"):
        if not h.get(k):
            issues.append(f"{hid}: missing {k}")
    st = h.get("status", "SUSPECTED")
    if st not in HYPOTHESIS_STATUSES:
        issues.append(f"{hid}: unknown status {st}")
    if st in ("CONFIRMED", "VERIFIED_EFFECTIVE"):
        if not h.get("physical_evidence"):
            issues.append(f"{hid}: CONFIRMED without physical evidence (teardown, measurement)")
        if not h.get("competing_hypotheses_tested"):
            issues.append(f"{hid}: CONFIRMED without testing competing hypotheses")
    if st == "VERIFIED_EFFECTIVE" and not h.get("effectiveness_measure"):
        issues.append(f"{hid}: VERIFIED_EFFECTIVE without an effectiveness measure")
    return issues


def check_independent_investigation(assets: Dict[str, List[dict]],
                                    common_causes: Sequence[dict] = ()) -> List[str]:
    """assets: {asset_id: [hypotheses]}. Every asset in scope - including a zero-failure
    comparator - gets its own hypothesis set; common causes are listed separately."""
    issues = []
    for aid, hs in assets.items():
        if not hs:
            issues.append(f"{aid}: no asset-specific hypotheses (comparators need them too)")
        for h in hs:
            issues.extend(check_hypothesis(dict(h, asset=h.get("asset", aid))))
    sigs = [tuple(sorted(h.get("cause", "") for h in hs)) for hs in assets.values() if hs]
    if len(sigs) > 1 and len(set(sigs)) == 1:
        issues.append("identical hypothesis sets for every asset: same mechanism assumed")
    for c in common_causes:
        if not c.get("refutes_if"):
            issues.append(f"common cause {c.get('id', '?')}: missing refutes_if")
    return issues


def fmeca_check(rows: Sequence[dict], top_severity: int) -> List[str]:
    """Flags top-severity modes ranked low by RPN and quantitative criticality without rates."""
    issues = []
    rpns = sorted((r["S"] * r["O"] * r["D"] for r in rows), reverse=True)
    cutoff = rpns[len(rpns) // 2] if rpns else 0
    for r in rows:
        rpn = r["S"] * r["O"] * r["D"]
        if r["S"] >= top_severity and rpn < cutoff:
            issues.append(f"{r.get('mode', '?')}: severity {r['S']} but RPN {rpn} below median - "
                          "review by severity, not RPN alone")
        if r.get("criticality_number") is not None and not r.get("failure_rate_source"):
            issues.append(f"{r.get('mode', '?')}: quantitative criticality without a failure-rate source")
    return issues


THRESHOLD_SOURCES = ("OEM", "site", "standard", "regulation", "measured_baseline")


def label_threshold(value: float, unit: str, source: Optional[str] = None,
                    reference: str = "") -> dict:
    """Every numerical threshold carries its source. No source -> ILLUSTRATIVE, never a limit."""
    if source in THRESHOLD_SOURCES and (source == "measured_baseline" or reference):
        status = "APPLICABLE CRITERION"
    else:
        status = "ILLUSTRATIVE - not an acceptance criterion"
    return {"value": value, "unit": unit, "source": source, "reference": reference,
            "status": status}


# ---------------------------------------------------------------------------
# 9. Lifecycle economics controls (Priority 3)
# ---------------------------------------------------------------------------


def npc_closed_form(capex: float, annual: float, years: int, r: float,
                    residual: float = 0.0) -> float:
    """Net present COST (costs positive, residual a credit): C0 + A*AF - RV*DF(n)."""
    return capex + annual * annuity_factor(r, years) - residual * discount_factor(r, years)


def npc_year_by_year(capex: float, annual: Sequence[float] | float, years: int, r: float,
                     residual: float = 0.0) -> float:
    ann = [annual] * years if isinstance(annual, (int, float)) else list(annual)
    if len(ann) != years:
        raise ValueError("annual series length must equal years")
    return capex + sum(a * discount_factor(r, t) for t, a in enumerate(ann, start=1)) \
        - residual * discount_factor(r, years)


def reconcile_lifecycle(options: Dict[str, dict], r: float, years: int,
                        tol: float = 0.01) -> dict:
    """Independent reconciliation for constant-cost options.

    options: {name: {capex, annual, residual}}. Checks:
    1. closed-form NPC == year-by-year NPC
    2. EAC by NPC/AF == EAC by annual + capex*CRF - residual*DF*CRF
    3. undiscounted total = capex + n*annual - residual (and >= NPC when r > 0, costs positive)
    Raises on any failure; returns the reconciled table.
    """
    af = annuity_factor(r, years)
    crf = 1 / af
    dfn = discount_factor(r, years)
    table = {}
    for k, o in options.items():
        a = npc_closed_form(o["capex"], o["annual"], years, r, o.get("residual", 0))
        b = npc_year_by_year(o["capex"], o["annual"], years, r, o.get("residual", 0))
        e1 = a / af
        e2 = o["annual"] + o["capex"] * crf - o.get("residual", 0) * dfn * crf
        und = o["capex"] + years * o["annual"] - o.get("residual", 0)
        if abs(a - b) > tol:
            raise AssertionError(f"{k}: NPC routes disagree {a} vs {b}")
        if abs(e1 - e2) > tol:
            raise AssertionError(f"{k}: EAC routes disagree {e1} vs {e2}")
        table[k] = {"npc": a, "eac": e1, "undiscounted": und, "annual": o["annual"]}
    ranking = sorted(table, key=lambda k: table[k]["npc"])
    return {"annuity_factor": af, "discount_factor_n": dfn, "crf": crf, "options": table,
            "ranking_by_npc": ranking, "reconciled": True,
            "convention": "NPC: costs positive, residual value a credit at year n"}


def incremental_npv(npc_base: float, npc_option: float) -> dict:
    """Incremental NPV of choosing option over base = NPC(base) - NPC(option).
    This is NOT the NPV of the option; it is the value of switching."""
    return {"incremental_npv": npc_base - npc_option,
            "label": "incremental NPV (NPC saving) of option relative to base"}


def incremental_analysis(base: dict, option: dict, r: float, years: int) -> dict:
    """Payback, discounted payback and IRR of the incremental investment (constant savings)."""
    from scipy.optimize import brentq
    dcap = option["capex"] - base["capex"]
    sav = base["annual"] - option["annual"]
    drv = option.get("residual", 0) - base.get("residual", 0)
    out = {"incremental_capex": dcap, "annual_saving": sav, "incremental_residual": drv}
    if sav <= 0:
        out.update(simple_payback=None, discounted_payback=None, irr=None,
                   note="no annual saving")
        return out
    out["simple_payback"] = dcap / sav if dcap > 0 else 0.0
    cum, dp = 0.0, None
    for t in range(1, years + 1):
        step = sav * discount_factor(r, t)
        if dcap > 0 and cum + step >= dcap and dp is None:
            dp = t - 1 + (dcap - cum) / step
        cum += step
    out["discounted_payback"] = dp
    f = lambda x: -dcap + sav * annuity_factor(x, years) + drv * discount_factor(x, years)
    try:
        out["irr"] = brentq(f, 1e-6, 10.0) if dcap > 0 else None
    except ValueError:
        out["irr"] = None
    out["note"] = "payback ignores residual value; IRR includes it"
    return out


def sensitivity_delta_check(delta_annual: float, r: float, years: int,
                            observed_change_in_saving: float, tol: float = 1.0) -> dict:
    """A scenario that changes one annual difference by delta must move the NPC saving by
    delta * AF. Independent cross-check on scenario tables."""
    expected = delta_annual * annuity_factor(r, years)
    return {"expected": expected, "observed": observed_change_in_saving,
            "consistent": abs(expected - observed_change_in_saving) <= tol}


def fisher_real_rate(nominal: float, inflation: float) -> float:
    """Real rate from nominal and inflation: (1+n)/(1+i) - 1."""
    return (1 + nominal) / (1 + inflation) - 1


def energy_saving_plausibility(energy_cost_old: float, energy_cost_new: float,
                               efficiency_new: Optional[float] = None) -> dict:
    """For the same duty, hours and tariff, energy cost is proportional to 1/efficiency.
    Returns the efficiency ratio the supplied costs imply, and the implied old efficiency if
    the new efficiency is known. A large implied gap is a prompt to verify, not a rejection."""
    ratio = energy_cost_new / energy_cost_old           # = eta_old / eta_new
    out = {"implied_eta_old_over_eta_new": ratio,
           "implied_saving_pct": 100 * (1 - ratio)}
    if efficiency_new is not None:
        out["implied_eta_old"] = ratio * efficiency_new
    out["note"] = ("Saving larger than a motor-efficiency change alone usually explains: verify "
                   "load, hours, tariff and whether other changes (VSD, resizing, process) are "
                   "included." if ratio < 0.9 else "Within the range a drive or efficiency "
                   "change can plausibly explain; verify with test data.")
    return out


def monte_carlo_npc(model: Callable[[dict], Dict[str, float]], distributions: Dict[str, Callable],
                    n: int = 10000, seed: int = 1, basis: str = "") -> dict:
    """Probabilistic NPC - only when distributions have a stated basis (data or elicitation).

    distributions: {param: f(rng) -> value}. model(params) -> {option: NPC}.
    Returns percentiles and the probability each option is cheapest.
    """
    if not basis:
        raise ValueError("state the basis of the input distributions before running Monte Carlo")
    import random
    rng = random.Random(seed)
    wins: Dict[str, int] = {}
    samples: Dict[str, List[float]] = {}
    for _ in range(n):
        params = {k: f(rng) for k, f in distributions.items()}
        res = model(params)
        best = min(res, key=res.get)
        wins[best] = wins.get(best, 0) + 1
        for k, v in res.items():
            samples.setdefault(k, []).append(v)

    def q(xs, p):
        xs = sorted(xs)
        return xs[min(len(xs) - 1, int(p * len(xs)))]
    return {"n": n, "seed": seed, "basis": basis,
            "p_cheapest": {k: wins.get(k, 0) / n for k in samples},
            "p10_p50_p90": {k: (q(v, .1), q(v, .5), q(v, .9)) for k, v in samples.items()}}


# ---------------------------------------------------------------------------
# 10. Decision matrix with non-compensatory gates (Priority 4)
# ---------------------------------------------------------------------------

GATE_RESULTS = ("PASS", "FAIL", "UNKNOWN")


def gated_decision_matrix(options: Sequence[str], gates: Dict[str, Dict[str, str]],
                          weights: Dict[str, float], scores: Dict[str, Dict[str, float]],
                          confidence: Optional[Dict[str, Dict[str, str]]] = None,
                          weights_status: str = "ILLUSTRATIVE",
                          discrimination_margin: float = 0.25,
                          weight_step: float = 10.0) -> dict:
    """Mandatory gates first, weighted scoring second, ranking stability third.

    gates: {gate: {option: PASS|FAIL|UNKNOWN}} - safety, regulatory, compatibility.
      FAIL  -> option excluded whatever its score (non-compensatory).
      UNKNOWN -> option may be scored but cannot be selected (conditional at best).
    weights: {criterion: weight}; scores: {option: {criterion: score}}.
    confidence: {option: {criterion: High|Medium|Low}} - Low scores are perturbed +/-1.
    Returns eligibility, weighted scores, ranking, margin, and whether a single +/- weight_step
    change to any weight (others rescaled) or a +/-1 change to any Low-confidence score
    changes the leader.
    """
    for g, res in gates.items():
        for o in options:
            if res.get(o) not in GATE_RESULTS:
                raise ValueError(f"gate {g}: option {o} has no PASS/FAIL/UNKNOWN result")
    status = {}
    for o in options:
        rs = [gates[g][o] for g in gates]
        status[o] = "EXCLUDED" if "FAIL" in rs else ("CONDITIONAL" if "UNKNOWN" in rs
                                                     else "ELIGIBLE")
    tw = sum(weights.values())

    def ws(w, sc):
        t = sum(w.values())
        return {o: sum(w[c] * sc[o][c] for c in w) / t for o in options}
    base = ws(weights, scores)
    selectable = [o for o in options if status[o] != "EXCLUDED"]
    rank = sorted(selectable, key=base.get, reverse=True)
    leader = rank[0] if rank else None
    margin = base[rank[0]] - base[rank[1]] if len(rank) > 1 else None
    flips = []
    for c in weights:
        for d in (-weight_step, weight_step):
            nv = max(0.0, weights[c] + d)
            others = tw - weights[c]
            w2 = {k: (nv if k == c else weights[k] * (tw - nv) / others if others else 0)
                  for k in weights}
            if sum(w2.values()) == 0:   # v2.1.1: perturbation removes all weight - skip, not crash
                continue
            r2 = ws(w2, scores)
            l2 = max(selectable, key=r2.get)
            if l2 != leader:
                flips.append(f"weight {c} {'+' if d > 0 else ''}{d:g} -> {l2} leads")
    if confidence:
        for o in selectable:
            for c, lvl in confidence.get(o, {}).items():
                if lvl == "Low":
                    for d in (-1, 1):
                        sc2 = {k: dict(v) for k, v in scores.items()}
                        sc2[o][c] = sc2[o][c] + d
                        r2 = ws(weights, sc2)
                        l2 = max(selectable, key=r2.get)
                        if l2 != leader:
                            flips.append(f"score {o}/{c} {d:+d} (Low confidence) -> {l2} leads")
    excluded_top = [o for o in options if status[o] == "EXCLUDED" and
                    base[o] >= max(base[x] for x in selectable)] if selectable else []
    return {
        "status": status,
        "weighted_scores": base,
        "ranking_selectable": rank,
        "leader": leader,
        "leader_status": status.get(leader),
        "margin": margin,
        "discriminating": margin is not None and margin >= discrimination_margin and not flips,
        "ranking_flips": flips,
        "excluded_despite_top_score": excluded_top,
        "weights_status": weights_status,
        "rule": "A failed mandatory gate cannot be compensated by any weighted score.",
    }


def check_interfaces(interfaces: Sequence[dict]) -> List[str]:
    """Each technical interface affected by an option needs an owner, a verification method
    and a safety-relevance flag."""
    issues = []
    for i in interfaces:
        n = i.get("name", "?")
        if i.get("affected") and not i.get("verification"):
            issues.append(f"{n}: affected interface without verification method")
        if i.get("safety_related") is None:
            issues.append(f"{n}: safety relevance not stated")
        if i.get("affected") and not i.get("owner"):
            issues.append(f"{n}: affected interface without owner")
    return issues


# ---------------------------------------------------------------------------
# 11. Strategic asset management controls (Priority 5)
# ---------------------------------------------------------------------------

EFFECTIVENESS_KEYWORDS = ("repeat failure", "failure rate", "mtbf", "defects found by pm",
                          "corrective work from", "breakdown", "availability", "reliability")
COMPLIANCE_KEYWORDS = ("pm compliance", "schedule compliance", "completed within")


def kpi_set_check(kpis: Sequence[dict]) -> List[str]:
    """Portfolio-level KPI checks: leading and lagging balance per objective; PM compliance
    paired with an effectiveness measure; asset-level DQ KPIs use unique assets."""
    issues = []
    for k in kpis:
        issues.extend(validate_kpi(k))
    by_obj: Dict[str, set] = {}
    for k in kpis:
        by_obj.setdefault(k.get("objective", "unassigned"), set()).add(k.get("indicator_type"))
    for obj, types in by_obj.items():
        if not {"leading", "lagging"} <= types:
            issues.append(f"objective {obj}: needs both leading and lagging indicators "
                          f"(has {sorted(t for t in types if t)})")
    names = " | ".join(str(k.get("name", "")).lower() + " " + str(k.get("definition", "")).lower()
                       for k in kpis)
    if any(w in names for w in COMPLIANCE_KEYWORDS) and not any(w in names for w in EFFECTIVENESS_KEYWORDS):
        issues.append("PM compliance measured without a maintenance effectiveness measure "
                      "(compliance shows work was done, not that it worked)")
    for k in kpis:
        if k.get("category") == "data_quality" and "record" in str(k.get("denominator", "")).lower() \
                and "uniqueness" not in str(k.get("name", "")).lower():
            issues.append(f"{k.get('id')}: asset-level data quality KPI uses records as denominator")
    return issues


def prioritise_investments(projects: Sequence[dict], budget: Optional[float] = None) -> dict:
    """Risk-based investment prioritisation.

    projects: [{id, cost, risk_reduction (monetised, same basis), mandatory (bool),
                risk_reduction_basis}].
    Mandatory (safety, regulatory) items are funded first and not ranked against others.
    Discretionary items ranked by risk reduction per dollar. Unfunded residual risk listed
    for explicit acceptance by the authorised decision-maker.
    """
    for p in projects:
        if not p.get("mandatory") and not p.get("risk_reduction_basis"):
            raise ValueError(f"{p['id']}: risk reduction without a stated basis")
    mand = [p for p in projects if p.get("mandatory")]
    disc = sorted([p for p in projects if not p.get("mandatory")],
                  key=lambda p: p["risk_reduction"] / p["cost"], reverse=True)
    funded, unfunded, spent = [], [], 0.0
    for p in mand + disc:
        if budget is None or spent + p["cost"] <= budget + 1e-9:
            funded.append(p["id"]); spent += p["cost"]
        else:
            unfunded.append(p["id"])
    mand_over = budget is not None and sum(p["cost"] for p in mand) > budget
    return {"order": [p["id"] for p in mand + disc], "funded": funded, "unfunded": unfunded,
            "spent": spent, "mandatory_exceeds_budget": mand_over,
            "unfunded_risk": sum(p.get("risk_reduction", 0) for p in projects
                                 if p["id"] in unfunded),
            "note": ("Unfunded items carry residual risk that the authorised decision-maker must "
                     "explicitly accept or reject; it does not disappear.")}


def alignment_check(amp_forecast: Dict[int, float], financial_plan: Dict[int, float],
                    amp_price_basis: str, plan_price_basis: str) -> dict:
    """SAMP/AMP-to-financial-plan alignment: same horizon, same price basis, funding gap by year."""
    issues = []
    if amp_price_basis != plan_price_basis:
        issues.append(f"price basis differs ({amp_price_basis} vs {plan_price_basis}): "
                      "convert before comparing")
    if set(amp_forecast) != set(financial_plan):
        issues.append("horizons differ between AMP forecast and financial plan")
    years = sorted(set(amp_forecast) & set(financial_plan))
    gap = {y: amp_forecast[y] - financial_plan[y] for y in years}
    return {"issues": issues, "gap_by_year": gap,
            "funding_ratio": pct(sum(financial_plan[y] for y in years),
                                 sum(amp_forecast[y] for y in years))
            if not issues and sum(amp_forecast[y] for y in years) >= sum(financial_plan[y] for y in years)
            else None,
            "note": "A funding gap is a risk decision for the authorised decision-maker."}


def benefits_overlap_check(benefits: Sequence[dict]) -> List[str]:
    """Flags benefits that claim the same measure (double counting) and cashable claims for
    capacity released without a redeployment/removal decision."""
    issues = []
    seen: Dict[str, str] = {}
    for b in benefits:
        m = str(b.get("measure_key", "")).strip().lower()
        if m:
            if m in seen:
                issues.append(f"{b['id']} and {seen[m]} claim the same measure '{m}' (double counting)")
            seen[m] = b["id"]
        if b.get("classification") == "financial-cashable" and b.get("source") == "capacity_released" \
                and not b.get("redeployment_decision"):
            issues.append(f"{b['id']}: capacity released reported as cashable without a decision")
        if not b.get("attribution"):
            issues.append(f"{b['id']}: no attribution approach (other initiatives may contribute)")
    return issues


# ---------------------------------------------------------------------------
# 12. Final quality control (Priority 6)
# ---------------------------------------------------------------------------

FINAL_QC = (
    "1. Scenario integrity: supplied facts used exactly as given; nothing added or altered; every requirement answered or explicitly declined.",
    "2. Evidence separated: FACT / ASSUMPTION / ESTIMATE / CALC / JUDGEMENT / UNKNOWN.",
    "3. Calculations and denominators checked by a second route; parts reconcile to totals.",
    "4. Missing information listed with its effect on the answer.",
    "5. Each recommendation traced to evidence; unsupported ones downgraded or removed.",
    "6. Technical and standards limitations stated (edition, applicability, scope).",
    "7. Recommendations actionable: owner role, sequence, trigger or date.",
    "8. No illustrative threshold or value presented as a universal requirement.",
)


def scenario_integrity(supplied: Dict[str, object], used: Dict[str, object]) -> dict:
    """Compare facts as supplied with facts as used in a draft. Any changed or invented key is
    flagged. Use also to test a reviewer's restatement of the scenario before accepting it."""
    changed = {k: (supplied[k], used[k]) for k in supplied if k in used and used[k] != supplied[k]}
    missing = [k for k in supplied if k not in used]
    added = [k for k in used if k not in supplied]
    return {"intact": not changed and not added, "changed": changed, "not_used": missing,
            "added_not_supplied": added,
            "note": ("Added items must be labelled ASSUMPTION or ILLUSTRATIVE; changed items "
                     "must be reverted or explained.")}


_NEGATION = re.compile(r"\b(not|never|no claim|don't|do not|cannot|instead of|unless|avoid|without)\b",
                       re.IGNORECASE)
_CLAIM_RULES = [
    (r"\brisk (is|has been|was) (acceptable|tolerable|accepted)\b",
     "risk acceptance claimed: needs criteria, authority and approval evidence"),
    (r"\b(is|are) (now )?(ALARP|SFAIRP)\b", "ALARP/SFAIRP claimed without demonstration"),
    (r"\b(certified|compliant|in compliance) (to|with) ISO 5500[01]\b",
     "ISO 55001 certification/compliance claimed"),
    (r"\b(continued operation|it|the (modification|option|asset)) is safe\b",
     "safety asserted rather than assessed"),
    (r"\bindustry (standard|benchmark|best practice) (is|of) \d",
     "benchmark figure without a named source"),
]
_EVIDENCE_WORDS = re.compile(r"teardown|physical evidence|measured|inspection|metallurg", re.IGNORECASE)
_SOURCE_WORDS = re.compile(r"OEM|site|ISO|standard|illustrative|baseline|procedure", re.IGNORECASE)
_LIMIT_WORDS = re.compile(r"\b(limit|alarm|threshold|acceptable|trip|zone)\b", re.IGNORECASE)


def response_lint(text: str) -> List[str]:
    """Heuristic, sentence-level red-flag scan of a draft response.

    Claim rules skip negated sentences ("do not write 'the risk is acceptable'"). Vibration
    values are flagged only when used as a limit without a source. Not a substitute for the
    FINAL_QC review; a clean lint does not show the response is correct.
    """
    hits = []
    for sent in re.split(r"(?<=[.!?])\s+|\n+", text):
        negated = bool(_NEGATION.search(sent))
        if not negated:
            for pat, msg in _CLAIM_RULES:
                m = re.search(pat, sent, flags=re.IGNORECASE)
                if m:
                    hits.append(f"{msg}: '{m.group(0)}'")
            m = re.search(r"\bconfirmed root cause\b", sent, re.IGNORECASE)
            if m and not _EVIDENCE_WORDS.search(sent):
                hits.append("root cause stated as confirmed without physical evidence: "
                            f"'{m.group(0)}'")
            m = re.search(r"\bprobability of failure (is|=) \d+(\.\d+)?", sent, re.IGNORECASE)
            if m and not re.search(r"per|at least one|within|expected", sent, re.IGNORECASE):
                hits.append(f"ambiguous 'probability of failure': '{m.group(0)}'")
        for m in re.finditer(r"\b\d+(\.\d+)?\s?mm/s\b", sent):
            if _LIMIT_WORDS.search(sent) and not _SOURCE_WORDS.search(sent):
                hits.append(f"vibration limit without a stated source: '{m.group(0)}'")
        m = re.search(r"\b(calculations?|figures?|numbers?|results?|values?)\s+(are|were|have been|has been)"
                      r"\s+verified\b", sent, re.IGNORECASE)
        if m and not re.search(r"recomput|independent|second route|reconcil|test|code", sent,
                               re.IGNORECASE):
            hits.append(f"'verified' claimed without stating how: '{m.group(0)}'")
    return hits


# ===========================================================================
# v2.1.1 ADDITIONS (targeted correction release)
# Each function closes one finding from the independent v2.1 validation review.
# No v2.1.0 function signature or result is changed.
# ===========================================================================

def _as_date(d) -> Optional[date]:
    if d is None or d == "":
        return None
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, date):
        return d
    return date.fromisoformat(str(d))


def _median(xs: Sequence[float]) -> Optional[float]:
    xs = sorted(xs)
    n = len(xs)
    if n == 0:
        return None
    return float(xs[n // 2]) if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


# ---------------------------------------------------------------------------
# Finding 1 - duplicate backlog: two measures, never one blended "age"
# ---------------------------------------------------------------------------

def duplicate_backlog_measures(candidates: Sequence[dict], as_at, period_start=None) -> dict:
    """Two separate duplicate-workflow measures with matching denominators.

    candidates: [{"id", "flag_date", "decision_date" (None if unresolved)}]
    as_at: reporting date. period_start: optional start of the reporting period for the
    resolution-time measure (default: all candidates resolved on or before as_at).

    1. Median AGE of UNRESOLVED candidates as at the reporting date
       = median(as_at - flag_date) over candidates flagged on/before as_at with no decision
       on/before as_at. Denominator: unresolved candidates as at as_at.
    2. Median RESOLUTION TIME of RESOLVED candidates
       = median(decision_date - flag_date) over candidates whose decision falls in the period.
       Denominator: candidates resolved in the period.
    Blending them (e.g. median of decision-or-today minus flag date over all candidates) mixes
    a stock with a flow and hides an ageing backlog behind quick easy resolutions.
    """
    as_at = _as_date(as_at)
    ps = _as_date(period_start)
    issues, ages, durations = [], [], []
    unresolved_ids, resolved_ids = [], []
    for c in candidates:
        cid = c.get("id", "?")
        f = _as_date(c.get("flag_date"))
        d = _as_date(c.get("decision_date"))
        if f is None:
            issues.append(f"{cid}: no flag date - excluded from both measures")
            continue
        if f > as_at:
            continue  # not yet flagged at the reporting date
        if d is not None and d < f:
            issues.append(f"{cid}: decision date before flag date - excluded, correct the record")
            continue
        if d is None or d > as_at:
            ages.append((as_at - f).days)
            unresolved_ids.append(cid)
        elif ps is None or d >= ps:
            durations.append((d - f).days)
            resolved_ids.append(cid)
    return {
        "as_at": as_at.isoformat(),
        "unresolved_age": {
            "name": "Median age of unresolved duplicate candidates as at reporting date",
            "formula": "median(reporting date - flag date) over unresolved candidates",
            "value_days": _median(ages), "denominator": len(unresolved_ids),
            "denominator_definition": "candidates flagged on or before the reporting date with "
                                      "no owner decision on or before it",
            "indicator_type": "leading", "ids": unresolved_ids},
        "resolution_time": {
            "name": "Median resolution time of resolved duplicate candidates",
            "formula": "median(decision date - flag date) over candidates resolved in period",
            "value_days": _median(durations), "denominator": len(resolved_ids),
            "denominator_definition": "candidates with an owner decision (confirmed or "
                                      "rejected) dated within the reporting period",
            "indicator_type": "lagging", "ids": resolved_ids},
        "issues": issues,
        "note": ("Report both, each with its count. A median of 0 records is undefined (None), "
                 "not zero days."),
    }


# ---------------------------------------------------------------------------
# Finding 2 - monitoring frequency from P-F, detection probability and response time
# ---------------------------------------------------------------------------

MONITORING_BASES = ("measured", "OEM", "standard", "site", "ESTIMATE", "ILLUSTRATIVE")


def monitoring_interval(pf_interval: float, time_to_act: float, *,
                        detection_probability: Optional[float] = None,
                        required_confidence: Optional[float] = None,
                        opportunities: Optional[int] = None,
                        pf_basis: str = "ESTIMATE", detection_basis: str = "ESTIMATE",
                        unit: str = "days") -> dict:
    """Inspection interval from the P-F interval, required response time and detection
    probability.

    Usable window W = P-F interval - time to act (response time: detect -> analyse -> plan ->
    act before functional failure). With interval I, the onset can fall just after an
    inspection, so the guaranteed number of inspections inside W is floor(W / I).
    If each inspection detects an existing potential failure with probability p
    (independence assumed), P(detected in window) = 1 - (1 - p)^n.
    Required n = ceil(ln(1 - C) / ln(1 - p)) for confidence C; interval I = W / n.
    If opportunities is given directly, I = W / opportunities (same as inspection_interval()).

    The P-F interval is defined relative to the detection threshold ("P" is where the chosen
    technique and alert threshold first detect the degradation). Raising an alert threshold
    moves P later and shortens the usable P-F interval; thresholds must therefore be fixed
    (OEM limit, site procedure, or measured baseline) before the interval is derived.
    No universal interval or threshold is implied by any output of this function.
    """
    for b in (pf_basis, detection_basis):
        if b not in MONITORING_BASES:
            raise ValueError(f"basis '{b}' must be one of {MONITORING_BASES}")
    window = pf_interval - time_to_act
    out = {"pf_interval": pf_interval, "time_to_act": time_to_act, "window": window,
           "unit": unit, "pf_basis": pf_basis, "detection_basis": detection_basis}
    if window <= 0:
        out.update(interval=None, note=("P-F interval is not longer than the time to act: "
                   "periodic inspection cannot give warning. Consider continuous monitoring, a "
                   "faster response, or a different maintenance strategy."))
        return out
    if opportunities is None:
        if detection_probability is None or required_confidence is None:
            raise ValueError("give opportunities, or detection_probability and required_confidence")
        p, c = detection_probability, required_confidence
        if not (0 < p <= 1 and 0 < c < 1):
            raise ValueError("detection_probability in (0, 1], required_confidence in (0, 1)")
        n = 1 if p == 1 else max(1, math.ceil(math.log(1 - c) / math.log(1 - p)))
    else:
        n, p = int(opportunities), detection_probability
    interval = window / n
    out.update(opportunities=n, interval=interval)
    if p is not None:
        out["detection_probability_in_window"] = 1 - (1 - p) ** n
    flags = []
    if pf_basis in ("ESTIMATE", "ILLUSTRATIVE"):
        flags.append("P-F interval is an estimate: interval is provisional; refine from "
                     "measured degradation trends")
    if p is not None and detection_basis in ("ESTIMATE", "ILLUSTRATIVE"):
        flags.append("detection probability is an estimate: state technique, mode and analyst "
                     "competence it depends on")
    if p is not None:
        flags.append("detections assumed independent between inspections; correlated misses "
                     "(e.g. wrong measurement point) make the true confidence lower")
    out["flags"] = flags
    return out


def check_monitoring_tiers(tiers: Sequence[dict], *, increasing: bool = True,
                           oem_limit: Optional[float] = None) -> List[str]:
    """Check an alert / alarm / danger tier set.

    tiers: [{"tier": "alert"|"alarm"|"danger", "value", "unit", "source", "reference",
             "baseline_conditions" (for measured_baseline)}]
    Checks: every value has a recognised source (else it is ILLUSTRATIVE and cannot be an
    approved trigger); tiers are ordered; a site or baseline alarm/danger value does not exceed
    the OEM limit; a baseline-derived value records the operating conditions of the baseline.
    """
    issues, order = [], ("alert", "alarm", "danger")
    vals = {}
    for t in tiers:
        name = t.get("tier")
        lab = label_threshold(t.get("value"), t.get("unit", ""), t.get("source"),
                              t.get("reference", ""))
        if lab["status"] != "APPLICABLE CRITERION":
            issues.append(f"{name}: value {t.get('value')} has no recognised source - "
                          "ILLUSTRATIVE, not an approved trigger")
        if t.get("source") == "measured_baseline" and not t.get("baseline_conditions"):
            issues.append(f"{name}: baseline-derived without recorded operating conditions "
                          "(speed, load, flow, measurement point, date)")
        vals[name] = t.get("value")
    present = [o for o in order if o in vals and vals[o] is not None]
    for a, b in zip(present, present[1:]):
        if (vals[a] >= vals[b]) if increasing else (vals[a] <= vals[b]):
            issues.append(f"tiers out of order: {a} {vals[a]} vs {b} {vals[b]}")
    if oem_limit is not None:
        for t in tiers:
            v = t.get("value")
            if v is None or t.get("source") == "OEM":
                continue
            if (v > oem_limit) if increasing else (v < oem_limit):
                issues.append(f"{t.get('tier')}: {v} is beyond the OEM limit {oem_limit}; "
                              "site values may be tighter than OEM, not looser, without OEM "
                              "or engineering-authority approval")
    return issues


# ---------------------------------------------------------------------------
# Finding 3 - compatibility gate for options without hardware change
# ---------------------------------------------------------------------------

def compatibility_gate(option: str, changes: Sequence[dict], *,
                       baseline_configuration_verified: bool = False) -> dict:
    """PASS / FAIL / UNKNOWN for the compatibility gate, including procedural changes.

    changes: [{"description", "type": "hardware"|"software"|"procedural"|"maintenance"|
               "operational", "interfaces": [names], "confirmed_no_adverse_effect": True|False|None,
               "evidence": str, "confirmed_by": role}]
    Rules:
    - "No hardware modification" is never on its own a PASS. Procedural, maintenance and
      operational changes can affect operational interfaces (driver/guard procedures, train
      preparation, fault isolation, TCMS fault handling, depot testing, multiple-unit
      operation) and need the same confirmation.
    - Any change with confirmed_no_adverse_effect False -> FAIL.
    - Any change not confirmed (None), or confirmed without evidence and a confirming role,
      -> UNKNOWN.
    - No changes at all (true do-nothing) -> PASS only if the existing configuration's
      compatibility is verified; otherwise UNKNOWN.
    """
    reasons, result = [], "PASS"
    if not changes:
        if not baseline_configuration_verified:
            result = "UNKNOWN"
            reasons.append("no change proposed, but compatibility of the existing configuration "
                           "is not verified")
    for ch in changes:
        d = ch.get("description", "?")
        if not ch.get("interfaces"):
            result = "UNKNOWN" if result != "FAIL" else result
            reasons.append(f"{d}: operational interfaces affected not identified")
        c = ch.get("confirmed_no_adverse_effect")
        if c is False:
            result = "FAIL"
            reasons.append(f"{d}: adverse effect on an interface found")
        elif c is None or not ch.get("evidence") or not ch.get("confirmed_by"):
            if result != "FAIL":
                result = "UNKNOWN"
            reasons.append(f"{d}: no evidenced confirmation of no adverse effect "
                           "(evidence and confirming role required)")
    if result == "PASS" and not reasons:
        reasons.append("all changes confirmed with evidence by a named role")
    return {"option": option, "gate": "compatibility", "result": result, "reasons": reasons,
            "rule": "absence of hardware change is not evidence of compatibility"}


# ---------------------------------------------------------------------------
# Finding 4 - risk-based strategy coverage counts only evidenced strategies
# ---------------------------------------------------------------------------

def risk_based_strategy_coverage(critical_assets: Sequence[str], strategies: Sequence[dict],
                                 as_at, review_period_days: int) -> dict:
    """KPI: share of unique critical assets whose maintenance strategy is evidenced as risk-based.

    strategies: [{"asset_id", "criticality_ref", "criticality_date", "fma_ref",
                  "fma_method" (e.g. FMEA, FMECA, RCM), "review_date", "reviewed_by"}]
    An asset counts in the numerator only if ALL hold:
      1. criticality assessment evidenced (reference and date);
      2. failure-mode analysis evidenced (reference and method) for that asset or its class;
      3. documented review (date and reviewer) within review_period_days of as_at
         (review_period_days is set by the organisation; it is a required input, not a default).
    Denominator: unique critical assets in scope (assets with no strategy record count in the
    denominator, not the numerator). Several records for one asset count once (best record).
    """
    as_at = _as_date(as_at)
    crit = list(dict.fromkeys(critical_assets))
    by_asset: Dict[str, List[dict]] = {}
    for s in strategies:
        by_asset.setdefault(s.get("asset_id"), []).append(s)
    counted, excluded = [], {}
    for a in crit:
        recs = by_asset.get(a, [])
        if not recs:
            excluded[a] = ["no strategy record"]
            continue
        best_reasons = None
        for s in recs:
            r = []
            if not (s.get("criticality_ref") and s.get("criticality_date")):
                r.append("criticality assessment not evidenced")
            if not (s.get("fma_ref") and s.get("fma_method")):
                r.append("failure-mode analysis not evidenced")
            rd = _as_date(s.get("review_date"))
            if not (rd and s.get("reviewed_by")):
                r.append("no documented review")
            elif rd > as_at:
                r.append("review dated after reporting date")
            elif (as_at - rd).days > review_period_days:
                r.append("review older than the organisation's review period")
            if best_reasons is None or len(r) < len(best_reasons):
                best_reasons = r
        if best_reasons:
            excluded[a] = best_reasons
        else:
            counted.append(a)
    orphans = [a for a in by_asset if a not in crit]
    return {
        "kpi": "Risk-based strategy coverage (critical assets)",
        "numerator": len(counted), "denominator": len(crit),
        "value_pct": pct(len(counted), len(crit))["value"] if crit else None,
        "counted": counted, "excluded": excluded,
        "strategy_records_not_in_critical_scope": orphans,
        "indicator_type": "leading",
        "note": ("Capability measure: shows strategies are evidenced, not that they work. Pair "
                 "with a maintenance effectiveness KPI (e.g. repeat failure rate)."),
    }


# ---------------------------------------------------------------------------
# Finding 5 - input integrity and requirement traceability
# ---------------------------------------------------------------------------

def input_completeness_check(text: str) -> dict:
    """Heuristic signs that a supplied brief may be incomplete. Signals, not proof.

    Reports facts (characters, lines, the last line verbatim, trailing newline) and flags:
    last line without terminal punctuation; unclosed code fence or bold marker; a gap in a
    numbered list. The response should state these facts precisely, list every requirement
    received, and ask whether more was intended - never describe text as cut off
    "mid-sentence" unless the last sentence is grammatically incomplete.
    """
    lines = text.splitlines()
    nonempty = [l for l in lines if l.strip()]
    last = nonempty[-1].rstrip() if nonempty else ""
    signals = []
    if last and not re.search(r"[.!?:;)\]\"'`*|>]$", last):
        signals.append("last line has no terminal punctuation")
    if not text.endswith("\n"):
        signals.append("no trailing newline")
    if text.count("```") % 2:
        signals.append("unclosed code fence")
    if text.count("**") % 2:
        signals.append("unbalanced bold marker")
    nums = [int(m.group(1)) for l in lines for m in [re.match(r"^\s*(\d+)\.\s", l)] if m]
    gaps = []
    for a, b in zip(nums, nums[1:]):
        if b > a + 1:
            gaps.append((a, b))
    if gaps:
        signals.append(f"numbered-list gaps {gaps}")
    return {"characters": len(text), "lines": len(lines), "last_line": last,
            "trailing_newline": text.endswith("\n"), "signals": signals,
            "possibly_incomplete": bool(signals),
            "action": ("State the facts above, address every requirement received, give a "
                       "requirement-to-section trace, and ask whether anything followed.")
            if signals else "no truncation signals"}


def requirement_traceability(requirements: Dict[str, str], addressed: Dict[str, str]) -> dict:
    """Every supplied requirement must map to the section that answers it; none silently
    omitted. requirements: {req_id: text}; addressed: {req_id: section reference}."""
    missing = [r for r in requirements if not addressed.get(r)]
    unknown = [r for r in addressed if r not in requirements]
    return {"complete": not missing, "missing": missing, "not_in_brief": unknown,
            "trace": {r: addressed.get(r) for r in requirements}}


# ---------------------------------------------------------------------------
# Finding 6 - real vs nominal rate and inflation consistency
# ---------------------------------------------------------------------------

RATE_BASES = ("real", "nominal", "unstated")
COST_BASES = ("constant_real", "escalated_nominal", "constant_nominal", "unstated")


def fisher_nominal_rate(real: float, inflation: float) -> float:
    """Nominal rate from real rate and inflation: (1+r)(1+i) - 1."""
    return (1 + real) * (1 + inflation) - 1


def check_rate_basis(discount_rate: float, rate_basis: str, cost_basis: str, *,
                     inflation: Optional[float] = None,
                     stated_real_rate: Optional[float] = None,
                     escalation: Optional[Dict[str, Tuple[float, str]]] = None,
                     tol: float = 1e-4) -> dict:
    """Consistency of discount rate, cost price basis and inflation.

    rate_basis: real | nominal | unstated.  cost_basis: constant_real (today's prices) |
    escalated_nominal (prices of the year incurred) | constant_nominal (cash amounts fixed in
    money terms, e.g. a fixed-price contract) | unstated.
    escalation: {cost item: (rate, "real_differential"|"nominal")}.
    Returns status CONSISTENT, CONDITIONAL or INCONSISTENT with reasons, and the Fisher
    conversion where inflation is given. The library's NPC functions apply whatever single
    rate they are given; this check is how the basis is validated before they are used.
    """
    if rate_basis not in RATE_BASES or cost_basis not in COST_BASES:
        raise ValueError(f"rate_basis in {RATE_BASES}; cost_basis in {COST_BASES}")
    status, reasons = "CONSISTENT", []

    def worse(new):
        nonlocal status
        rank = {"CONSISTENT": 0, "CONDITIONAL": 1, "INCONSISTENT": 2}
        if rank[new] > rank[status]:
            status = new

    if rate_basis == "real" and cost_basis == "escalated_nominal":
        worse("INCONSISTENT")
        reasons.append("real rate applied to nominal (inflated) costs: inflation is counted in "
                       "the costs but not removed by the rate - future costs overstated")
    if rate_basis == "nominal" and cost_basis == "constant_real":
        if inflation is None or abs(inflation) > tol:
            worse("INCONSISTENT")
            reasons.append("nominal rate applied to constant real costs: future costs "
                           "understated by general inflation - escalate costs or use the real rate")
    if rate_basis == "real" and cost_basis == "constant_nominal":
        if inflation is None or abs(inflation) > tol:
            worse("INCONSISTENT")
            reasons.append("fixed money amounts discounted at a real rate: deflate them to real "
                           "terms, or use the nominal rate for the whole model")
    if rate_basis == "unstated" or cost_basis == "unstated":
        worse("CONDITIONAL")
        if cost_basis == "constant_real" or (cost_basis == "unstated" and rate_basis == "unstated"):
            reasons.append("basis not stated: with constant costs the analysis is consistent only "
                           "if the rate is real (or costs genuinely do not escalate) - state this")
        else:
            reasons.append("basis not stated for rate or costs: confirm before relying on results")
    out = {"status": status, "reasons": reasons, "discount_rate": discount_rate,
           "rate_basis": rate_basis, "cost_basis": cost_basis}
    if inflation is not None:
        if rate_basis == "nominal":
            out["real_equivalent"] = fisher_real_rate(discount_rate, inflation)
        elif rate_basis == "real":
            out["nominal_equivalent"] = fisher_nominal_rate(discount_rate, inflation)
        if stated_real_rate is not None and rate_basis in ("nominal", "unstated"):
            fisher = fisher_real_rate(discount_rate, inflation)
            subtr = discount_rate - inflation
            if abs(stated_real_rate - fisher) > tol:
                worse("INCONSISTENT")
                msg = (f"stated real rate {stated_real_rate:.4%} differs from Fisher conversion "
                       f"{fisher:.4%}")
                if abs(stated_real_rate - subtr) <= tol:
                    msg += " (it equals nominal - inflation: use (1+n)/(1+i) - 1)"
                reasons.append(msg)
        if inflation < -0.5 or inflation > 1:
            worse("CONDITIONAL")
            reasons.append("inflation outside a plausible range: check units (0.025 = 2.5%)")
    if escalation:
        for item, (rate, basis) in escalation.items():
            if rate_basis == "real" and basis == "nominal":
                worse("INCONSISTENT")
                reasons.append(f"{item}: nominal escalation in a real analysis - use only the "
                               "differential above general inflation")
            if rate_basis == "nominal" and basis == "real_differential" and inflation is None:
                worse("CONDITIONAL")
                reasons.append(f"{item}: real differential escalation in a nominal analysis "
                               "needs general inflation added: (1+e)(1+i) - 1")
    if not (-0.5 < discount_rate < 1):
        worse("CONDITIONAL")
        reasons.append("discount rate outside a plausible range: check units (0.07 = 7%)")
    if not reasons:
        reasons.append("rate and cost bases consistent")
    out["status"] = status
    return out
