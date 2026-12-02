"""Python <-> SWI-Prolog integration (Step 7).

The bridge executes the canonical Prolog rules (reasoning/rules.pl over
reasoning/facts.pl) through the `swipl` executable when it is installed,
and reports its absence honestly when it is not. The Python engine mirrors
the same rules, so advising never depends on Prolog being present; where
Prolog exists, `cross_check` verifies that both engines agree.

Student facts are passed as goals, never written into facts.pl, so the
generated fact file stays a pure curriculum description.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from src.models import StudentProfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FACTS = PROJECT_ROOT / "reasoning" / "facts.pl"
RULES = PROJECT_ROOT / "reasoning" / "rules.pl"


@dataclass
class BridgeResult:
    available: bool
    reason: str = ""
    output: str = ""
    values: list[str] = field(default_factory=list)


def swipl_path() -> str | None:
    return shutil.which("swipl")


def _student_goals(profile: StudentProfile) -> str:
    goals: list[str] = []
    for code in profile.completed_courses:
        goals.append(f"assertz(completed({code.lower()}))")
    goals.append(f"assertz(current_semester({profile.current_semester}))")
    return ", ".join(goals)


def run_query(profile: StudentProfile, query: str, timeout: int = 30) -> BridgeResult:
    """Run one Prolog query for a student. `query` must print one atom per line."""
    exe = swipl_path()
    if exe is None:
        return BridgeResult(
            available=False,
            reason="SWI-Prolog (swipl) is not installed on this machine; "
                   "the Python engine result stands on its own.")
    if not FACTS.exists() or not RULES.exists():
        return BridgeResult(
            available=False,
            reason="facts.pl or rules.pl missing; run "
                   "python -m knowledge_base.generate_facts first.")
    goal = f"{_student_goals(profile)}, {query}"
    command = [exe, "-q", "-s", str(FACTS), "-s", str(RULES),
               "-g", goal, "-t", "halt"]
    try:
        proc = subprocess.run(command, capture_output=True, text=True,
                              timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return BridgeResult(available=False, reason=f"Prolog run failed: {exc}")
    if proc.returncode != 0:
        return BridgeResult(
            available=False,
            reason=f"Prolog exited with code {proc.returncode}: "
                   f"{proc.stderr.strip()[:300]}")
    values = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    return BridgeResult(available=True, output=proc.stdout, values=values)


def prolog_eligible(profile: StudentProfile) -> BridgeResult:
    result = run_query(
        profile,
        "forall(eligible(C), (write(C), nl))")
    if result.available:
        result.values = sorted(v.upper() for v in result.values)
    return result


def prolog_missing(profile: StudentProfile, code: str) -> BridgeResult:
    result = run_query(
        profile,
        f"forall(missing_prerequisite({code.lower()}, P), (write(P), nl))")
    if result.available:
        result.values = sorted(v.upper() for v in result.values)
    return result


def prolog_ranked(profile: StudentProfile) -> BridgeResult:
    result = run_query(
        profile,
        "ranked_recommendations(R), forall(member(C, R), (write(C), nl))")
    if result.available:
        result.values = [v.upper() for v in result.values]
    return result


@dataclass
class CrossCheck:
    available: bool
    agree: bool
    detail: str
    python_eligible: list[str] = field(default_factory=list)
    prolog_eligible: list[str] = field(default_factory=list)


def cross_check(profile: StudentProfile, python_eligible: list[str]) -> CrossCheck:
    """Compare Python-engine eligibility with Prolog eligibility."""
    result = prolog_eligible(profile)
    if not result.available:
        return CrossCheck(available=False, agree=False, detail=result.reason,
                          python_eligible=sorted(python_eligible))
    agree = sorted(python_eligible) == result.values
    detail = ("Python engine and SWI-Prolog agree on the eligible set."
              if agree else
              "DISAGREEMENT between Python engine and SWI-Prolog eligible sets.")
    return CrossCheck(available=True, agree=agree, detail=detail,
                      python_eligible=sorted(python_eligible),
                      prolog_eligible=result.values)
