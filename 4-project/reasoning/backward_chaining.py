"""Backward chaining inference (Step 6).

Goal-driven reasoning, mirroring Prolog's SLD resolution: to prove
`eligible(course)` the engine reduces it to sub-goals — the course is not
already completed, and every prerequisite is completed. Each prerequisite
sub-goal expands into its own prerequisites, producing a proof tree.

- On success the tree is the explanation of eligibility.
- On failure the failed leaves are exactly the missing prerequisites.

This answers the single-goal question "Can I take course X, and why?"
while forward chaining answers "What follows from my whole profile?"
"""

from __future__ import annotations

from knowledge_base.kb_loader import requires_transitive
from src.models import CourseRecord, ProofNode, StudentProfile


class BackwardChainer:
    """Recursive goal prover with cycle protection."""

    def __init__(self, courses: dict[str, CourseRecord], profile: StudentProfile):
        self.courses = courses
        self.profile = profile
        self.completed = profile.completed_set

    def _prove_prerequisite(self, code: str, visiting: frozenset[str]) -> ProofNode:
        """Prove completed(code) validly.

        A completion counts only if the course's own prerequisites are also
        completed — otherwise the transitive requirement behind the goal is
        still missing (this is what keeps backward chaining in agreement
        with forward chaining and with rules.pl on broken records).
        """
        course = self.courses[code]
        is_completed = code in self.completed
        node = ProofNode(
            goal=f"completed({code})",
            success=is_completed,
            detail=(f"{course.label} is in the completed courses"
                    if is_completed else
                    f"{course.label} is NOT completed — missing prerequisite"),
        )
        if code in visiting:
            node.success = False
            node.detail += " (cycle guard: already being proved)"
            return node
        for prereq in course.prerequisites:
            if prereq in self.courses:
                node.children.append(
                    self._prove_prerequisite(prereq, visiting | {code}))
        if node.children and not all(c.success for c in node.children):
            node.success = False
            if is_completed:
                node.detail = (
                    f"{course.label} is marked completed, but its own "
                    "prerequisites below are missing (broken record), so "
                    "the transitive requirement is not satisfied")
        return node

    def prove_eligible(self, code: str) -> ProofNode:
        """Prove eligible(code). Returns the proof tree (success or failure)."""
        if code not in self.courses:
            return ProofNode(goal=f"eligible({code})", success=False,
                             detail="unknown course code")
        course = self.courses[code]
        root = ProofNode(goal=f"eligible({code}) — {course.label}", success=True)

        not_done = ProofNode(
            goal=f"not completed({code})",
            success=code not in self.completed,
            detail=("already completed; eligibility does not apply"
                    if code in self.completed else "not yet completed"),
        )
        root.children.append(not_done)

        if not course.prerequisites:
            root.children.append(ProofNode(
                goal=f"prerequisites of {code}", success=True,
                detail="course has no prerequisites"))
        for prereq in course.prerequisites:
            if prereq in self.courses:
                root.children.append(
                    self._prove_prerequisite(prereq, frozenset({code})))

        root.success = all(child.success for child in root.children)
        root.detail = (
            "all prerequisites satisfied" if root.success
            else "proof failed; failed leaves are the missing prerequisites")
        return root

    def missing_for(self, code: str) -> tuple[list[str], list[str]]:
        """(direct, transitive) missing prerequisites for `code`."""
        course = self.courses[code]
        direct = [p for p in course.prerequisites
                  if p not in self.completed]
        transitive_all = requires_transitive(self.courses, code)
        transitive = sorted(
            p for p in transitive_all
            if p not in self.completed and p not in direct)
        return direct, transitive

    def prove_missing(self, code: str, prereq: str) -> ProofNode:
        """Prove missing_prerequisite(code, prereq)."""
        required = prereq in requires_transitive(self.courses, code)
        missing = prereq not in self.completed
        return ProofNode(
            goal=f"missing_prerequisite({code}, {prereq})",
            success=required and missing,
            detail=(f"{prereq} is required by {code} and not completed"
                    if required and missing else
                    f"required={required}, not_completed={missing}"),
            children=[
                ProofNode(f"requires_transitive({code}, {prereq})", required),
                ProofNode(f"not completed({prereq})", missing),
            ],
        )
