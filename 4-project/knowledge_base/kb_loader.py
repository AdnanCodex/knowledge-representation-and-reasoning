"""Knowledge base loader and structural helpers (Steps 3-4).

`data/` is the single source of truth. This module loads it into typed
records, validates its structure, and provides the graph helpers (transitive
prerequisite closure, unlock value, chain length) that the ontology builder,
the RDF graph builder, the Prolog fact generator, and the inference engine
all share — so the three knowledge views can never drift apart.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from src.models import CourseRecord, StudentProfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


def _split(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(";") if part.strip())


def load_courses(path: Path | None = None) -> dict[str, CourseRecord]:
    """Load courses.csv into a code -> CourseRecord mapping."""
    csv_path = path or (DATA_DIR / "courses.csv")
    courses: dict[str, CourseRecord] = {}
    with csv_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            record = CourseRecord(
                code=row["code"].strip(),
                title=row["title"].strip(),
                credit_hours=int(row["credit_hours"]),
                recommended_semester=int(row["recommended_semester"]),
                department=row["department"].strip(),
                programs=_split(row["programs"]),
                prerequisites=_split(row["prerequisites"]),
                subjects=_split(row["subjects"]),
                category=row["category"].strip(),
            )
            if record.code in courses:
                raise ValueError(f"Duplicate course code in knowledge base: {record.code}")
            courses[record.code] = record
    return courses


def load_programs(path: Path | None = None) -> dict:
    json_path = path or (DATA_DIR / "programs.json")
    return json.loads(json_path.read_text(encoding="utf-8"))


def load_sample_students(path: Path | None = None) -> list[StudentProfile]:
    json_path = path or (DATA_DIR / "sample_students.json")
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    return [
        StudentProfile(
            student_id=item["student_id"],
            name=item["name"],
            completed_courses=tuple(item["completed_courses"]),
            current_semester=int(item["current_semester"]),
        )
        for item in raw
    ]


def all_subjects(courses: dict[str, CourseRecord]) -> list[str]:
    subjects: set[str] = set()
    for course in courses.values():
        subjects.update(course.subjects)
    return sorted(subjects)


# ---------------------------------------------------------------------------
# Structural validation and graph helpers
# ---------------------------------------------------------------------------

def find_cycles(courses: dict[str, CourseRecord]) -> list[list[str]]:
    """Return prerequisite cycles as paths, e.g. [["CS1", "CS2", "CS1"]].

    A cycle means a course transitively requires itself. The shipped sample
    knowledge base has none; the detector exists so a defective KB is
    reported as a conflict instead of silently corrupting inference.
    """
    cycles: list[list[str]] = []
    state: dict[str, int] = {}  # 0=unvisited, 1=in stack, 2=done
    stack: list[str] = []

    def visit(code: str) -> None:
        state[code] = 1
        stack.append(code)
        for prereq in courses[code].prerequisites:
            if prereq not in courses:
                continue
            if state.get(prereq, 0) == 1:
                start = stack.index(prereq)
                cycles.append(stack[start:] + [prereq])
            elif state.get(prereq, 0) == 0:
                visit(prereq)
        stack.pop()
        state[code] = 2

    for code in courses:
        if state.get(code, 0) == 0:
            visit(code)
    return cycles


def validate_knowledge_base(courses: dict[str, CourseRecord]) -> list[str]:
    """Structural KB checks. Returns a list of problems (empty = valid)."""
    problems: list[str] = []
    for course in courses.values():
        for prereq in course.prerequisites:
            if prereq not in courses:
                problems.append(
                    f"{course.code} lists unknown prerequisite {prereq}"
                )
            if prereq == course.code:
                problems.append(f"{course.code} lists itself as a prerequisite")
        if not 1 <= course.recommended_semester <= 8:
            problems.append(
                f"{course.code} has recommended_semester "
                f"{course.recommended_semester}, outside 1-8"
            )
        if course.credit_hours <= 0:
            problems.append(f"{course.code} has non-positive credit hours")
        if course.category not in ("Core", "Elective"):
            problems.append(f"{course.code} has unknown category {course.category}")
    for cycle in find_cycles(courses):
        problems.append("Circular prerequisite chain: " + " -> ".join(cycle))
    return problems


def requires_transitive(courses: dict[str, CourseRecord], code: str) -> set[str]:
    """All courses that must be completed before `code` (transitive closure)."""
    seen: set[str] = set()
    stack = list(courses[code].prerequisites)
    while stack:
        current = stack.pop()
        if current in seen or current not in courses:
            continue
        seen.add(current)
        stack.extend(courses[current].prerequisites)
    return seen


def dependents(courses: dict[str, CourseRecord]) -> dict[str, set[str]]:
    """Reverse prerequisite map: code -> courses that directly require it."""
    result: dict[str, set[str]] = {code: set() for code in courses}
    for course in courses.values():
        for prereq in course.prerequisites:
            if prereq in result:
                result[prereq].add(course.code)
    return result


def unlock_value(courses: dict[str, CourseRecord], code: str) -> int:
    """How many courses become (transitively) reachable by completing `code`."""
    reverse = dependents(courses)
    seen: set[str] = set()
    stack = list(reverse.get(code, set()))
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        stack.extend(reverse.get(current, set()))
    return len(seen)


def longest_incomplete_chain(
    courses: dict[str, CourseRecord], code: str, completed: set[str]
) -> int:
    """Longest chain of incomplete prerequisites ending at `code`.

    Returns the number of semesters needed to reach `code` from now,
    counting `code` itself, assuming one chain course per semester.
    A completed course needs 0; an eligible course needs 1 (itself).
    """
    if code in completed:
        return 0
    memo: dict[str, int] = {}

    def chain(current: str, visiting: frozenset[str]) -> int:
        if current in completed:
            return 0
        if current in memo:
            return memo[current]
        if current in visiting:  # cycle guard; cycles are reported separately
            return 0
        prereqs = courses[current].prerequisites
        depth = 1 + max(
            (chain(p, visiting | {current}) for p in prereqs if p in courses),
            default=0,
        )
        memo[current] = depth
        return depth

    return chain(code, frozenset())
