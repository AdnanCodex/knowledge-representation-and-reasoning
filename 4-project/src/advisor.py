"""Advising service (Layer 3 orchestration).

One advising run: validate -> forward chaining -> per-course advice with
explanations -> suggested credit load. Contains no domain rules of its own;
all conclusions come from the inference engine (Step 1, Section 4.2).
"""

from __future__ import annotations

from knowledge_base.kb_loader import load_courses
from reasoning.inference_engine import InferenceEngine
from src.explainer import explain_advice
from src.models import (
    AdvisingResult,
    CourseAdvice,
    CourseRecord,
    StudentProfile,
)
from src.validation import normalized_profile, validate_profile

MAX_SEMESTER_CREDITS = 18  # advisory cap for the suggested load (FR-05)


class Advisor:
    def __init__(self, courses: dict[str, CourseRecord] | None = None):
        self.courses = courses or load_courses()
        self.engine = InferenceEngine(self.courses)

    def advise(self, profile: StudentProfile) -> AdvisingResult:
        errors, warnings = validate_profile(profile, self.courses)
        if errors:
            raise ValueError("Invalid student profile: " + " ".join(errors))
        profile = normalized_profile(profile)

        run = self.engine.run_forward(profile)
        completed_set = profile.completed_set

        eligible: list[CourseAdvice] = []
        blocked: list[CourseAdvice] = []
        completed: list[CourseAdvice] = []

        rank_of = {code: i + 1 for i, code in enumerate(run.ranked)}
        for code, course in self.courses.items():
            direct, transitive = self.engine.missing_for(profile, code)
            advice = CourseAdvice(
                course=course,
                status=("completed" if code in completed_set
                        else "eligible" if code in run.eligible
                        else "blocked"),
                missing_direct=direct if code not in completed_set else [],
                missing_transitive=transitive if code not in completed_set else [],
                semester_appropriate=run.semester_appropriate.get(code, False),
                unlock_value=run.unlocks.get(code, 0),
                rank=rank_of.get(code),
                earliest_semester=run.earliest.get(code),
            )
            advice.reasons = explain_advice(advice, profile, self.courses)
            if advice.status == "eligible":
                eligible.append(advice)
            elif advice.status == "blocked":
                blocked.append(advice)
            else:
                completed.append(advice)

        eligible.sort(key=lambda a: a.rank or 999)
        blocked.sort(key=lambda a: (
            a.earliest_semester or 99,
            a.course.code,
        ))
        completed.sort(key=lambda a: a.course.code)

        # Suggested load: greedy fill from the ranked list up to the cap.
        suggested: list[CourseAdvice] = []
        credits = 0
        for advice in eligible:
            if credits + advice.course.credit_hours <= MAX_SEMESTER_CREDITS:
                suggested.append(advice)
                credits += advice.course.credit_hours

        return AdvisingResult(
            profile=profile,
            eligible=eligible,
            blocked=blocked,
            completed=completed,
            conflicts=run.conflicts,
            trace=run.trace,
            suggested_load=suggested,
            suggested_credits=credits,
            validation_warnings=warnings,
        )

    def prove(self, profile: StudentProfile, code: str):
        """Backward-chaining proof tree for `eligible(code)`."""
        errors, _ = validate_profile(profile, self.courses)
        if errors:
            raise ValueError("Invalid student profile: " + " ".join(errors))
        return self.engine.prove_eligible(normalized_profile(profile), code)

    def graph_data(self, result: AdvisingResult) -> dict:
        """Nodes/edges for the dependency-graph view, status-colored."""
        status = {a.course.code: a.status for a in result.all_advice}
        rank = {a.course.code: a.rank for a in result.eligible}
        nodes = [
            {
                "code": code,
                "label": course.label,
                "semester": course.recommended_semester,
                "status": status[code],
                "rank": rank.get(code),
            }
            for code, course in sorted(
                self.courses.items(),
                key=lambda kv: (kv[1].recommended_semester, kv[0]))
        ]
        edges = [
            {"from": prereq, "to": code}
            for code, course in self.courses.items()
            for prereq in course.prerequisites
        ]
        return {"nodes": nodes, "edges": edges}
