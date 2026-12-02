"""Forward/backward chaining, ranking, and explanation tests."""

from knowledge_base.kb_loader import load_courses, load_sample_students
from reasoning.inference_engine import InferenceEngine
from src.advisor import Advisor
from src.explainer import explain_proof

COURSES = load_courses()
STUDENTS = load_sample_students()
ADVISOR = Advisor(COURSES)
ENGINE = InferenceEngine(COURSES)


def test_forward_chaining_reaches_fixed_point_with_trace():
    run = ENGINE.run_forward(STUDENTS[1])
    assert run.eligible == {"CS303", "CS401", "CS402", "CS403", "CS501", "CS503"}
    rules_fired = {step.rule.split()[0] for step in run.trace}
    assert {"R1", "R2", "R3", "R4", "R8"} <= rules_fired
    assert len(run.trace) > 100


def test_forward_ranking_semester_unlock_core():
    result = ADVISOR.advise(STUDENTS[1])
    ranked = [a.course.code for a in result.eligible]
    # Ranking key: semester fit, unlock value, Core before Elective, code.
    # CS501 unlocks 10 later courses; CS503 is the only Elective here.
    assert ranked == ["CS501", "CS402", "CS303", "CS401", "CS403", "CS503"]
    assert [a.rank for a in result.eligible] == [1, 2, 3, 4, 5, 6]
    assert result.suggested_credits == 18


def test_core_priority_at_equal_unlock():
    # Hassan: CS801/CS802/CS803 all unlock 0; CS802 is Core, so R6 puts it first.
    result = ADVISOR.advise(STUDENTS[4])
    assert [a.course.code for a in result.eligible] == ["CS802", "CS801", "CS803"]
    assert result.suggested_credits == 12


def test_backward_proof_success_for_eligible_course():
    tree = ENGINE.prove_eligible(STUDENTS[1], "CS501")
    assert tree.success
    assert "Proof succeeded" in explain_proof(tree)


def test_backward_proof_failure_leaves_are_missing():
    tree = ENGINE.prove_eligible(STUDENTS[1], "CS601")
    assert not tree.success

    def failed_goals(node):
        goals = [node.goal] if not node.success else []
        for child in node.children:
            goals.extend(failed_goals(child))
        return goals

    failed = " ".join(failed_goals(tree))
    assert "completed(CS502)" in failed
    assert "completed(CS501)" in failed
    assert "completed(CS301)" not in failed  # CS301 is completed


def test_backward_prove_missing():
    proof = ENGINE.prove_missing(STUDENTS[1], "CS601", "CS501")
    assert proof.success
    not_missing = ENGINE.prove_missing(STUDENTS[1], "CS601", "CS301")
    assert not not_missing.success


def test_every_verdict_has_explanation():
    for student in STUDENTS:
        result = ADVISOR.advise(student)
        for advice in result.all_advice:
            assert advice.reasons, f"{advice.course.code} lacks explanation"
            assert all(r.strip() for r in advice.reasons)


def test_forward_and_backward_agree_on_all_courses():
    for student in STUDENTS:
        run = ENGINE.run_forward(student)
        for code in COURSES:
            tree = ENGINE.prove_eligible(student, code)
            assert tree.success == (code in run.eligible), (
                f"{student.name} / {code}: forward={code in run.eligible} "
                f"backward={tree.success}")


def test_earliest_semester_for_deep_learning():
    advice = ADVISOR.advise(STUDENTS[1]).advice_for("CS601")
    # Semester 4 now; chain CS501 -> CS502 -> CS601 needs 3 semesters.
    assert advice.earliest_semester == 6
