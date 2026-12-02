"""Eligibility and missing-prerequisite tests (hand-computed expectations)."""

import pytest

from knowledge_base.kb_loader import load_courses, load_sample_students
from src.advisor import Advisor
from src.models import StudentProfile

COURSES = load_courses()
STUDENTS = load_sample_students()
ADVISOR = Advisor(COURSES)


def advise(index: int):
    return ADVISOR.advise(STUDENTS[index - 1])


def test_kb_has_at_least_20_courses():
    assert len(COURSES) >= 20


def test_fresh_student_only_no_prerequisite_courses_eligible():
    result = advise(1)
    eligible = {a.course.code for a in result.eligible}
    assert eligible == {"CS101", "CS102", "MTH101"}
    assert len(result.blocked) == len(COURSES) - 3
    assert result.conflicts == []


def test_mid_program_student_eligibility():
    result = advise(2)
    eligible = {a.course.code for a in result.eligible}
    assert eligible == {"CS303", "CS401", "CS402", "CS403", "CS501", "CS503"}
    assert len(result.completed) == 9


def test_machine_learning_blocked_by_cs501_only():
    advice = advise(2).advice_for("CS502")
    assert advice.status == "blocked"
    assert advice.missing_direct == ["CS501"]
    assert advice.missing_transitive == []


def test_deep_learning_shows_transitive_missing():
    advice = advise(2).advice_for("CS601")
    assert advice.status == "blocked"
    assert advice.missing_direct == ["CS502"]
    assert advice.missing_transitive == ["CS501"]


def test_ai_agents_full_transitive_missing_set():
    advice = advise(2).advice_for("CS801")
    assert set(advice.missing_all) == {
        "CS604", "CS601", "CS402", "CS501", "CS502"}


def test_completed_course_is_never_eligible():
    result = advise(2)
    for advice in result.completed:
        assert advice.status == "completed"
        assert advice.rank is None


def test_final_semester_student():
    result = advise(5)
    eligible = [a.course.code for a in result.eligible]
    # All three unlock 0; CS802 is Core, so core priority (R6) ranks it first.
    assert eligible == ["CS802", "CS801", "CS803"]
    assert result.suggested_credits == 12
    assert {a.course.code for a in result.suggested_load} == {
        "CS801", "CS802", "CS803"}


def test_unknown_completed_code_rejected():
    profile = StudentProfile(
        student_id="X-1", name="Test", completed_courses=("ZZ999",),
        current_semester=2)
    with pytest.raises(ValueError, match="Unknown completed course"):
        ADVISOR.advise(profile)


def test_invalid_semester_rejected():
    profile = StudentProfile(
        student_id="X-1", name="Test", completed_courses=(),
        current_semester=9)
    with pytest.raises(ValueError, match="between 1 and 8"):
        ADVISOR.advise(profile)


def test_duplicate_completion_warns_and_dedupes():
    profile = StudentProfile(
        student_id="X-1", name="Test",
        completed_courses=("CS101", "CS101"),
        current_semester=2)
    result = ADVISOR.advise(profile)
    assert any("Duplicate" in w for w in result.validation_warnings)
    assert result.profile.completed_courses == ("CS101",)
