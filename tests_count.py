
import sys
from pathlib import Path

import pytest
from robot.api import TestSuite


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent

BACKEND = ROOT / "backend"
PYTHON_TESTS = BACKEND / "tests"

ROBOT_TESTS = ROOT / "robot/tests"


# ==========================================
# PYTEST COUNTER
# ==========================================

class PytestCounter:

    def __init__(self):
        self.count = 0

    def pytest_collection_finish(self, session):
        self.count = len(session.items)


# ==========================================
# PYTHON TEST COUNT
# ==========================================

def count_python_tests():

    print("\nCollecting Python tests...")

    if not PYTHON_TESTS.is_dir():
        raise FileNotFoundError(
            f"Python test directory not found: {PYTHON_TESTS}"
        )

    # Add backend directory to Python import path.
    # This allows imports such as:
    # from app import database

    sys.path.insert(0, str(BACKEND))

    counter = PytestCounter()

    result = pytest.main(
        [
            "--collect-only",
            "-q",
            str(PYTHON_TESTS)
        ],
        plugins=[counter]
    )

    if result != pytest.ExitCode.OK:
        print("\nERROR: Python test collection failed!")
        print(f"Pytest exit code: {result}")
        print(f"Partially collected: {counter.count}")

        return None

    return counter.count


# ==========================================
# ROBOT FRAMEWORK TEST COUNT
# ==========================================

def count_robot_tests():

    print("\nCollecting Robot Framework tests...")

    if not ROBOT_TESTS.is_dir():
        raise FileNotFoundError(
            f"Robot test directory not found: {ROBOT_TESTS}"
        )

    suite = TestSuite.from_file_system(
        str(ROBOT_TESTS)
    )

    return suite.test_count


# ==========================================
# MAIN
# ==========================================

def main():

    print("=" * 45)
    print("       AUTOMATED TEST CASE COUNTER")
    print("=" * 45)

    try:

        python_count = count_python_tests()

        robot_count = count_robot_tests()

        print("\n")
        print("=" * 45)
        print("               TEST SUMMARY")
        print("=" * 45)

        if python_count is None:
            print("Python tests:       COLLECTION FAILED")
        else:
            print(f"Python tests:       {python_count}")

        print(f"Robot test cases:   {robot_count}")

        print("-" * 45)

        if python_count is not None:

            total = python_count + robot_count

            print(f"TOTAL TEST CASES:   {total}")

        else:

            print("TOTAL:              INCOMPLETE")

        print("=" * 45)

        if python_count is None:
            sys.exit(1)

    except Exception as error:

        print("\nERROR:")
        print(error)

        sys.exit(1)


# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
