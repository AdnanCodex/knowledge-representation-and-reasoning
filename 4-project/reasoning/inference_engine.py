"""Inference engine facade (Step 6).

One entry point over the two chaining strategies:

- `run_forward(profile)`  -> complete advising picture with a proof trace
- `prove_eligible(profile, code)` -> backward-chaining proof tree
- `prove_missing(profile, code, prereq)` -> single missing-prerequisite proof

The engine holds the knowledge base and nothing else: no UI, no formatting.
"""

from __future__ import annotations

from reasoning.backward_chaining import BackwardChainer
from reasoning.forward_chaining import ForwardChainer
from src.models import CourseRecord, ProofNode, StudentProfile


class InferenceEngine:
    def __init__(self, courses: dict[str, CourseRecord]):
        self.courses = courses

    def run_forward(self, profile: StudentProfile) -> ForwardChainer:
        return ForwardChainer(self.courses, profile).run()

    def prove_eligible(self, profile: StudentProfile, code: str) -> ProofNode:
        return BackwardChainer(self.courses, profile).prove_eligible(code)

    def prove_missing(
        self, profile: StudentProfile, code: str, prereq: str
    ) -> ProofNode:
        return BackwardChainer(self.courses, profile).prove_missing(code, prereq)

    def missing_for(
        self, profile: StudentProfile, code: str
    ) -> tuple[list[str], list[str]]:
        return BackwardChainer(self.courses, profile).missing_for(code)
