"""Prerequisite conflict detection tests (FR-06)."""

from knowledge_base.kb_loader import (
    find_cycles,
    load_courses,
    load_sample_students,
    validate_knowledge_base,
)
from src.advisor import Advisor
from src.models import CourseRecord

COURSES = load_courses()
STUDENTS = load_sample_students()
ADVISOR = Advisor(COURSES)


def test_shipped_kb_is_valid_and_acyclic():
    assert validate_knowledge_base(COURSES) == []
    assert find_cycles(COURSES) == []


def test_broken_completion_record_detected():
    result = ADVISOR.advise(STUDENTS[2])  # Bilal: CS502 done, prereqs missing
    broken = [c for c in result.conflicts
              if c.kind == "broken_completion_record"]
    assert len(broken) == 1
    assert broken[0].course_code == "CS502"
    assert set(broken[0].related) == {
        "CS501", "MTH201", "MTH301", "CS301", "CS202"}


def test_broken_record_does_not_cascade_false_eligibility():
    # CS601 requires CS502 directly, and CS502 is (incorrectly) marked
    # completed. Transitive requirements (CS501 etc.) are still missing,
    # so CS601 stays blocked: a broken record must not manufacture
    # eligibility downstream.
    result = ADVISOR.advise(STUDENTS[2])
    advice = result.advice_for("CS601")
    assert advice.status == "blocked"
    assert advice.missing_direct == []
    assert set(advice.missing_transitive) == {
        "CS501", "MTH201", "MTH301", "CS301", "CS202"}
    assert result.conflicts  # broken-record warning present


def test_long_chain_is_blocked_not_a_conflict():
    # Fatima (semester 8) cannot reach CS701: its chain needs until
    # semester 13. That is a blocked verdict with an earliest-semester
    # explanation, not a conflict.
    result = ADVISOR.advise(STUDENTS[3])
    assert result.conflicts == []
    advice = result.advice_for("CS701")
    assert advice.status == "blocked"
    assert advice.earliest_semester == 13


def test_no_false_conflicts_for_clean_profiles():
    for index in (0, 1, 3, 4):
        assert ADVISOR.advise(STUDENTS[index]).conflicts == []


def test_circular_kb_detected():
    def course(code, prereqs):
        return CourseRecord(
            code=code, title=code, credit_hours=3, recommended_semester=1,
            department="D", programs=("P",), prerequisites=tuple(prereqs),
            subjects=(), category="Core")

    cyclic = {"A": course("A", ["B"]), "B": course("B", ["A"])}
    cycles = find_cycles(cyclic)
    assert cycles and cycles[0][0] == cycles[0][-1]
    problems = validate_knowledge_base(cyclic)
    assert any("Circular" in p for p in problems)
