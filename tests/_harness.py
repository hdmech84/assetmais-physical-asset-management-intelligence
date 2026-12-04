"""Minimal test harness (no pytest dependency) shared by the AssetMAIS test modules."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL_DIR, "scripts"))

import assetmais_calc as am  # noqa: E402


def approx(a, b, tol=0.5, rel=None):
    """Absolute tolerance by default (dollars, counts); rel for ratios."""
    if a is None or b is None:
        raise AssertionError(f"None in comparison: {a} vs {b}")
    if rel is not None:
        ok = math.isclose(a, b, rel_tol=rel)
    else:
        ok = abs(a - b) <= tol
    if not ok:
        raise AssertionError(f"expected {b}, got {a}")
    return True


def load_register():
    import csv
    with open(os.path.join(HERE, "data", "register_example.csv"), newline="") as f:
        return [dict(r) for r in csv.DictReader(f)]
