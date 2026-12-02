"""Explainable reasoning renderer (FR-07).

Turns engine conclusions and proof traces into plain-language explanations.
Every sentence produced here names the facts and rules behind it — an
unexplained output is a defect (NFR-02), so this module is the only place
explanation text is authored, and tests assert it is never empty.
"""

from __future__ import annotations

from src.models import CourseAdvice, CourseRecord, ProofNode, StudentProfile


def _names(codes: list[str], courses: dict[str, CourseRecord]) -> str:
    return ", ".join(f"{c} {courses[c].title}" if c in courses else c
                     for c in codes)


def explain_advice(
    advice: CourseAdvice,
    profile: StudentProfile,
    courses: dict[str, CourseRecord],
) -> list[str]:
    """Plain-language reasons for one course verdict."""
    course = advice.course
    reasons: list[str] = []

    if advice.status == "completed":
        reasons.append(
            f"{course.label} is already in the completed courses, so it is "
            "not recommended again (rule R3: eligible requires not completed).")
        return reasons

    if advice.status == "eligible":
        if course.prerequisites:
            satisfied = _names(sorted(course.prerequisites), courses)
            reasons.append(
                f"Eligible: every prerequisite is completed — {satisfied} "
                "(rule R3: no missing prerequisite in the transitive closure).")
        else:
            reasons.append(
                "Eligible: this course has no prerequisites "
                "(rule R3: missing-prerequisite set is empty).")
        if advice.semester_appropriate:
            reasons.append(
                f"Semester-appropriate: recommended for semester "
                f"{course.recommended_semester}, and the student is entering "
                f"semester {profile.current_semester + 1} (rule R4).")
        else:
            reasons.append(
                f"Ahead of schedule: recommended for semester "
                f"{course.recommended_semester}; eligibility does not depend "
                "on semester, so the course is allowed but ranked lower "
                "(rule R4 is a ranking signal, not an eligibility rule).")
        reasons.append(
            f"Unlock value: completing it opens {advice.unlock_value} later "
            "course(s) in the prerequisite graph (rule R5).")
        if course.category == "Core":
            reasons.append(
                "Core priority: compulsory courses rank before electives "
                "at equal unlock value (rule R6).")
        if advice.rank is not None:
            reasons.append(
                f"Ranked #{advice.rank} among eligible courses by semester "
                "fit, unlock value, then core priority (rule R8).")
        return reasons

    # blocked
    if advice.missing_direct:
        reasons.append(
            "Not eligible: missing direct prerequisite(s) "
            + _names(advice.missing_direct, courses)
            + " (rule R2: required and not completed).")
    if advice.missing_transitive:
        reasons.append(
            "Also missing indirect prerequisite(s) "
            + _names(advice.missing_transitive, courses)
            + " — prerequisites of prerequisites, found through the "
              "transitive closure (rule R1).")
    if advice.earliest_semester is not None:
        reasons.append(
            f"Earliest reachable in semester {advice.earliest_semester} if "
            "the missing chain is taken one course per semester starting now.")
    return reasons


def explain_proof(tree: ProofNode) -> str:
    """Render a backward-chaining proof tree as indented plain text."""
    header = (
        "Proof succeeded — the goal follows from the facts and rules."
        if tree.success else
        "Proof failed — the FAIL leaves below are the missing prerequisites.")
    return header + "\n" + tree.render()
