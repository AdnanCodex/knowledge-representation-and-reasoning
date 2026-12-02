"""Forward chaining inference (Step 6).

Data-driven reasoning: starting from the asserted facts of one student
profile, rules fire repeatedly until a fixed point — no rule can produce a
new fact. The rules mirror reasoning/rules.pl clause for clause:

  R1  requires_transitive  (transitive prerequisite closure)
  R2  missing_prerequisite (required but not completed)
  R3  eligible / blocked
  R4  semester_appropriate (semester fit)
  R5  unlock_value
  R6  core priority (Core before Elective at equal unlock value)
  R7  conflict detection (circular / broken record)
  R8  ranking of eligible courses (semester fit, unlock, core, code)

Every derivation appends a ProofStep to the trace, so the complete
advising picture is explainable rule by rule.
"""

from __future__ import annotations

from knowledge_base.kb_loader import (
    find_cycles,
    longest_incomplete_chain,
    unlock_value,
)
from src.models import Conflict, CourseRecord, ProofStep, StudentProfile

TOTAL_SEMESTERS = 8


class ForwardChainer:
    """Fixed-point forward chaining over one student profile."""

    def __init__(self, courses: dict[str, CourseRecord], profile: StudentProfile):
        self.courses = courses
        self.profile = profile
        self.completed = profile.completed_set
        self.trace: list[ProofStep] = []
        # Derived fact stores (working memory)
        self.requires: dict[str, set[str]] = {code: set() for code in courses}
        self.missing: dict[str, set[str]] = {code: set() for code in courses}
        self.eligible: set[str] = set()
        self.blocked: set[str] = set()
        self.semester_appropriate: dict[str, bool] = {}
        self.unlocks: dict[str, int] = {}
        self._core_traced: set[str] = set()
        self.earliest: dict[str, int] = {}
        self.conflicts: list[Conflict] = []
        self.ranked: list[str] = []

    # -- R1: transitive closure -------------------------------------------
    def _derive_requires(self) -> bool:
        changed = False
        for code, course in self.courses.items():
            for prereq in course.prerequisites:
                if prereq in self.courses and prereq not in self.requires[code]:
                    self.requires[code].add(prereq)
                    changed = True
                    self.trace.append(ProofStep(
                        "R1 requires_transitive (direct)",
                        (f"prerequisite({code}, {prereq})",),
                        f"requires_transitive({code}, {prereq})",
                    ))
                for inherited in list(self.requires.get(prereq, set())):
                    if inherited not in self.requires[code]:
                        self.requires[code].add(inherited)
                        changed = True
                        self.trace.append(ProofStep(
                            "R1 requires_transitive (chain)",
                            (f"prerequisite({code}, {prereq})",
                             f"requires_transitive({prereq}, {inherited})"),
                            f"requires_transitive({code}, {inherited})",
                        ))
        return changed

    # -- R2/R3: missing, eligible, blocked ---------------------------------
    def _derive_eligibility(self) -> bool:
        changed = False
        for code in self.courses:
            missing_now = {p for p in self.requires[code]
                           if p not in self.completed}
            if missing_now != self.missing[code]:
                for prereq in sorted(missing_now - self.missing[code]):
                    self.trace.append(ProofStep(
                        "R2 missing_prerequisite",
                        (f"requires_transitive({code}, {prereq})",
                         f"not completed({prereq})"),
                        f"missing_prerequisite({code}, {prereq})",
                    ))
                self.missing[code] = missing_now
                changed = True
            if code in self.completed:
                continue
            if not missing_now and code not in self.eligible:
                self.eligible.add(code)
                satisfied = tuple(
                    f"completed({p})" for p in sorted(self.requires[code]))
                self.trace.append(ProofStep(
                    "R3 eligible",
                    satisfied or (f"course({code}) has no prerequisites",),
                    f"eligible({code})",
                ))
                changed = True
            if missing_now and code not in self.blocked:
                self.blocked.add(code)
                self.trace.append(ProofStep(
                    "R3 blocked",
                    tuple(f"missing_prerequisite({code}, {p})"
                          for p in sorted(missing_now)),
                    f"blocked({code})",
                ))
                changed = True
        return changed

    # -- R4/R5/R6: recommendation signals -----------------------------------
    def _derive_signals(self) -> bool:
        changed = False
        for code, course in self.courses.items():
            appropriate = (
                course.recommended_semester <= self.profile.current_semester + 1)
            if self.semester_appropriate.get(code) != appropriate:
                self.semester_appropriate[code] = appropriate
                self.trace.append(ProofStep(
                    "R4 semester_appropriate",
                    (f"recommended_semester({code}, "
                     f"{course.recommended_semester})",
                     f"current_semester({self.profile.current_semester})"),
                    f"semester_appropriate({code}, {appropriate})",
                ))
                changed = True
            value = unlock_value(self.courses, code)
            if self.unlocks.get(code) != value:
                self.unlocks[code] = value
                self.trace.append(ProofStep(
                    "R5 unlock_value",
                    (f"requires_transitive(*, {code}) count",),
                    f"unlock_value({code}, {value})",
                ))
                changed = True
            if course.category == "Core" and code not in self._core_traced:
                self._core_traced.add(code)
                self.trace.append(ProofStep(
                    "R6 core priority",
                    (f"category({code}, Core)",),
                    f"core_priority({code})",
                ))
                changed = True
            chain = longest_incomplete_chain(
                self.courses, code, self.completed)
            earliest = self.profile.current_semester + chain - 1 if chain else \
                self.profile.current_semester
            if self.earliest.get(code) != earliest:
                self.earliest[code] = earliest
                changed = True
        return changed

    # -- R7: conflicts --------------------------------------------------------
    def _derive_conflicts(self) -> None:
        for cycle in find_cycles(self.courses):
            self.conflicts.append(Conflict(
                kind="circular_prerequisite",
                course_code=cycle[0],
                message=("Circular prerequisite chain in the knowledge base: "
                         + " -> ".join(cycle)
                         + ". This is a curriculum data defect; no student "
                           "can satisfy this chain."),
                related=tuple(cycle),
            ))
            self.trace.append(ProofStep(
                "R7 conflict (circular)",
                (f"requires_transitive({cycle[0]}, {cycle[0]})",),
                f"circular_prerequisite({cycle[0]})",
            ))
        for code in sorted(self.completed):
            if code not in self.courses:
                continue
            broken = sorted(p for p in self.requires[code]
                            if p not in self.completed)
            if broken:
                self.conflicts.append(Conflict(
                    kind="broken_completion_record",
                    course_code=code,
                    message=(f"{code} is marked completed, but its "
                             f"prerequisites {', '.join(broken)} are not "
                             "completed. Verify the completion record or "
                             "the curriculum change behind it."),
                    related=tuple(broken),
                ))
                self.trace.append(ProofStep(
                    "R7 conflict (broken record)",
                    tuple(f"missing_prerequisite({code}, {p})" for p in broken),
                    f"broken_record({code})",
                ))
    # -- R8: ranking ------------------------------------------------------------
    def _rank(self) -> None:
        def key(code: str) -> tuple:
            course = self.courses[code]
            return (
                0 if self.semester_appropriate.get(code) else 1,
                -self.unlocks.get(code, 0),
                0 if course.category == "Core" else 1,
                code,
            )

        self.ranked = sorted(self.eligible, key=key)
        for position, code in enumerate(self.ranked, start=1):
            course = self.courses[code]
            premises = [f"eligible({code})"]
            premises.append(
                "semester-appropriate" if self.semester_appropriate.get(code)
                else "ahead of recommended semester")
            premises.append(f"unlocks {self.unlocks.get(code, 0)} later courses")
            premises.append(
                "Core course (priority at equal unlock value)"
                if course.category == "Core" else "Elective course")
            self.trace.append(ProofStep(
                "R8 ranking", tuple(premises), f"rank({code}, {position})"))

    def run(self) -> "ForwardChainer":
        """Fire rules to a fixed point, then conflicts and ranking."""
        while True:
            changed = self._derive_requires()
            changed = self._derive_eligibility() or changed
            changed = self._derive_signals() or changed
            if not changed:
                break
        self._derive_conflicts()
        self._rank()
        return self
