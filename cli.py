"""
CLI entry point for the Book API QA Agent.

Usage:
  python cli.py                  # run full pipeline (tests + health + plan)
  python cli.py --tests-only     # generate pytest file only
  python cli.py --health-only    # health report only
  python cli.py --plan-only      # test plan only
  python cli.py --run-tests      # generate AND run the pytest file
"""

import argparse
import sys
from qa_agent import generate_pytest_tests, generate_health_report, generate_test_plan, run_generated_tests


BANNER = """
╔══════════════════════════════════════════════════╗
║       Book API QA Agent — powered by Claude      ║
║       MCP + Claude API + Pytest + FastAPI        ║
╚══════════════════════════════════════════════════╝
"""


def main():
    print(BANNER)

    parser = argparse.ArgumentParser(description="AI-powered QA Agent for Book Collection API")
    parser.add_argument("--tests-only", action="store_true", help="Generate Pytest file only")
    parser.add_argument("--health-only", action="store_true", help="Run health check only")
    parser.add_argument("--plan-only", action="store_true", help="Generate test plan only")
    parser.add_argument("--run-tests", action="store_true", help="Generate and run the Pytest file")
    args = parser.parse_args()

    generated_files = []

    if args.tests_only:
        f = generate_pytest_tests()
        generated_files.append(f)

    elif args.health_only:
        f = generate_health_report()
        generated_files.append(f)

    elif args.plan_only:
        f = generate_test_plan()
        generated_files.append(f)

    elif args.run_tests:
        test_file = generate_pytest_tests()
        generated_files.append(test_file)
        print("\n  Running the generated tests against your live API...")
        results = run_generated_tests(test_file)
        print(f"\n  Test run complete: {results['summary']}")
        if not results["passed"]:
            print("\n  Output:\n")
            print(results["stdout"])

    else:
        # Full pipeline
        print("Running full QA pipeline (tests + health + plan)...\n")
        generated_files.append(generate_pytest_tests())
        generated_files.append(generate_health_report())
        generated_files.append(generate_test_plan())

    print("\n" + "─" * 50)
    print("  Done! Generated files:")
    for f in generated_files:
        print(f"    → {f}")
    print("─" * 50 + "\n")


if __name__ == "__main__":
    main()
