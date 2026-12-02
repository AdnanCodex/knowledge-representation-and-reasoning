"""Student-profile validation (FR-02).

Structural checks only. Domain conflicts (broken completion records,
circular prerequisites) are reasoning conclusions and are detected by the
inference engine, not here — validation must not duplicate rule logic.
"""

from __future__ import annotations

from src.models import CourseRecord, StudentProfile


def validate_profile(
    profile: StudentProfile, courses: dict[str, CourseRecord]
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors block advising; warnings do not."""
    errors: list[str] = []
    warnings: list[str] = []

    if not profile.student_id.strip():
        errors.append("Student ID is required.")
    if not profile.name.strip():
        errors.append("Student name is required.")
    if not 1 <= profile.current_semester <= 8:
        errors.append(
            f"Current semester must be between 1 and 8 "
            f"(got {profile.current_semester}).")

    unknown = [c for c in profile.completed_courses if c not in courses]
    if unknown:
        errors.append(
            "Unknown completed course code(s): " + ", ".join(sorted(set(unknown)))
            + ". Choose courses from the knowledge base list.")

    seen: set[str] = set()
    duplicates: set[str] = set()
    for code in profile.completed_courses:
        if code in seen:
            duplicates.add(code)
        seen.add(code)
    if duplicates:
        warnings.append(
            "Duplicate completed course(s) ignored: "
            + ", ".join(sorted(duplicates)) + ".")

    return errors, warnings


def normalized_profile(profile: StudentProfile) -> StudentProfile:
    """Deduplicate completed courses, preserving order."""
    return StudentProfile(
        student_id=profile.student_id.strip(),
        name=profile.name.strip(),
        completed_courses=tuple(dict.fromkeys(profile.completed_courses)),
        current_semester=profile.current_semester,
    )
