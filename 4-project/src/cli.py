"""Command-line interface for headless advising runs and proofs.

Examples (from the project root):
    python -m src.cli --scenario 2
    python -m src.cli --scenario 2 --prove CS601
    python -m src.cli --scenario 2 --report report.md
    python -m src.cli --scenario 2 --prolog-check
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from knowledge_base.kb_loader import load_sample_students
from reasoning import prolog_bridge
from src.advisor import Advisor
from src.explainer import explain_proof
from src.report import build_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Smart University Course Advisor (KRR-Based)")
    parser.add_argument("--scenario", type=int, default=2,
                        help="Sample student number (1-5). Default: 2.")
    parser.add_argument("--prove", metavar="CODE",
                        help="Backward-chaining proof for eligible(CODE).")
    parser.add_argument("--report", metavar="PATH",
                        help="Write the Markdown advising report to PATH.")
    parser.add_argument("--prolog-check", action="store_true",
                        help="Cross-check eligibility against SWI-Prolog.")
    args = parser.parse_args(argv)

    students = load_sample_students()
    if not 1 <= args.scenario <= len(students):
        parser.error(f"--scenario must be between 1 and {len(students)}")
    profile = students[args.scenario - 1]
    advisor = Advisor()
    result = advisor.advise(profile)

    print(f"Student: {profile.name} ({profile.student_id}), "
          f"semester {profile.current_semester}")
    print(f"Eligible: {len(result.eligible)} | Blocked: {len(result.blocked)} "
          f"| Completed: {len(result.completed)} "
          f"| Conflicts: {len(result.conflicts)} "
          f"| Trace steps: {len(result.trace)}")
    print("\nRecommended (ranked):")
    for advice in result.eligible:
        print(f"  #{advice.rank} {advice.course.label} "
              f"[{advice.course.credit_hours} cr]")
    print("\nBlocked (missing prerequisites):")
    for advice in result.blocked:
        print(f"  {advice.course.code}: missing "
              f"{', '.join(advice.missing_all)}")
    if result.conflicts:
        print("\nConflicts:")
        for conflict in result.conflicts:
            print(f"  [{conflict.kind}] {conflict.message}")

    if args.prove:
        tree = advisor.prove(profile, args.prove.upper())
        print(f"\nBackward-chaining proof for eligible({args.prove.upper()}):")
        print(explain_proof(tree))

    if args.prolog_check:
        check = prolog_bridge.cross_check(
            profile, [a.course.code for a in result.eligible])
        print(f"\nProlog cross-check: available={check.available} "
              f"agree={check.agree}")
        print(f"  {check.detail}")

    if args.report:
        Path(args.report).write_text(build_report(result), encoding="utf-8")
        print(f"\nReport written to {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
