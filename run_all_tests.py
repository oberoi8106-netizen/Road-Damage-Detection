"""
run_all_tests.py
================
Comprehensive Test Suite Runner for RoadGuard AI Project.

Executes all unit, integration, authentication, and frontend tests in sequence.
Reports individual statuses and provides a final summary.
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PYTHON_EXE = sys.executable

TEST_FILES = [
    ("Repair Priority Engine", "tests/test_priority.py"),
    ("Damage Severity Engine", "tests/test_severity.py"),
    ("SQLite Database & Persistence", "tests/test_database.py"),
    ("Admin Authentication & Security", "tests/test_auth.py"),
    ("Admin Dashboard & Management", "tests/test_dashboard.py"),
    ("Frontend & Template Inheritance", "tests/test_frontend.py"),
    ("Citizen & Dual Authentication", "tests/test_user_auth.py"),
    ("End-to-End AI & Upload Flow", "tests/test_integration.py"),
]


def run_test(name, path):
    print("\n" + "=" * 70)
    print(f" RUNNING SUITE: {name} ({path})")
    print("=" * 70)

    cmd = [PYTHON_EXE, str(BASE_DIR / path)]
    res = subprocess.run(cmd, cwd=str(BASE_DIR), capture_output=True, text=True)

    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip())

    return res.returncode == 0


def main():
    print("*" * 70)
    print(" ROADGUARD AI - MASTER TEST SUITE RUNNER")
    print("*" * 70)

    results = []
    for name, path in TEST_FILES:
        passed = run_test(name, path)
        results.append((name, path, passed))

    print("\n" + "#" * 70)
    print(" FINAL TEST SUMMARY")
    print("#" * 70)

    all_passed = True
    for name, path, passed in results:
        status_str = "[PASS] SUCCESS" if passed else "[FAIL] FAILED"
        if not passed:
            all_passed = False
        print(f" {status_str:<16} : {name:<35} ({path})")

    print("#" * 70)
    if all_passed:
        print(f" >>> ALL {len(results)} TEST SUITES COMPLETED AND PASSED WITH 100% SUCCESS! <<<")
        print("#" * 70)
        sys.exit(0)
    else:
        print(" >>> ONE OR MORE TESTS FAILED. PLEASE REVIEW LOGS ABOVE. <<<")
        print("#" * 70)
        sys.exit(1)


if __name__ == "__main__":
    main()
