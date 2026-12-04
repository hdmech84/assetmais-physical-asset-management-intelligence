"""Run every automated test in this folder (levels 1-3). Usage: python tests/run_all.py

Exit code 0 only if every test passes. Live Claude behaviour (level 4) is NOT covered here:
see tests/live/live-test-protocol.md.
"""
import importlib
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

MODULES = ["test_package_static", "test_regression_original", "test_edge_cases",
           "test_v211_regressions"]


def main():
    passed, failed = 0, []
    t0 = time.time()
    for mod_name in MODULES:
        mod = importlib.import_module(mod_name)
        tests = [n for n in dir(mod) if n.startswith("test_")]
        tests.sort(key=lambda n: mod.__dict__[n].__code__.co_firstlineno)
        print(f"\n{mod_name} ({len(tests)} tests)")
        for n in tests:
            try:
                getattr(mod, n)()
                passed += 1
                print(f"  PASS  {n}")
            except Exception as e:  # noqa: BLE001
                failed.append((mod_name, n, e))
                print(f"  FAIL  {n}: {e}")
                traceback.print_exc(limit=2)
    total = passed + len(failed)
    print(f"\n{passed}/{total} passed in {time.time() - t0:.1f}s")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
