"""Data contracts shared by every layer of the Smart University Course Advisor.

These dataclasses are the module interfaces defined in Step 1 (Section 4.8).
They carry no framework dependency, so the reasoning engine can be tested
without Streamlit or RDFLib.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CourseRecord:
    """One course in the university knowledge base."""

    code: str
    title: str
    credit_hours: int
    recommended_semester: int
    department: str
    programs: tuple[str, ...]
    prerequisites: tuple[str, ...]  # direct prerequisites only
    subjects: tuple[str, ...]
    category: str  # "Core" or "Elective"

    @property
    def label(self) -> str:
        return f"{self.code} {self.title}"


@dataclass(frozen=True)
class StudentProfile:
    """Input contract: everything the advisor needs about one student."""

    student_id: str
    name: str
    completed_courses: tuple[str, ...]
    current_semester: int

    @property
    def completed_set(self) -> set[str]:
        return set(self.completed_courses)


@dataclass(frozen=True)
class ProofStep:
    """One rule firing recorded by the inference engine.

    The ordered list of ProofSteps behind a conclusion is its explanation:
    which rule fired, on which premises, producing which conclusion.
    """

    rule: str
    premises: tuple[str, ...]
    conclusion: str


@dataclass
class ProofNode:
    """One node of a backward-chaining proof tree."""

    goal: str
    success: bool
    detail: str = ""
    children: list["ProofNode"] = field(default_factory=list)

    def render(self, indent: int = 0) -> str:
        mark = "PASS" if self.success else "FAIL"
        line = f"{'  ' * indent}[{mark}] {self.goal}"
        if self.detail:
            line += f" — {self.detail}"
        lines = [line]
        for child in self.children:
            lines.append(child.render(indent + 1))
        return "\n".join(lines)


@dataclass
class CourseAdvice:
    """The advisor's verdict for one course and one student."""

    course: CourseRecord
    status: str  # "completed" | "eligible" | "blocked"
    missing_direct: list[str] = field(default_factory=list)
    missing_transitive: list[str] = field(default_factory=list)
    semester_appropriate: bool = False
    unlock_value: int = 0
    rank: int | None = None  # 1-based rank among eligible courses
    reasons: list[str] = field(default_factory=list)
    earliest_semester: int | None = None  # first semester the course becomes reachable

    @property
    def missing_all(self) -> list[str]:
        return self.missing_direct + self.missing_transitive


@dataclass(frozen=True)
class Conflict:
    """A prerequisite conflict detected by the reasoning rules (FR-06)."""

    kind: str  # "circular_prerequisite" | "broken_completion_record"
    course_code: str
    message: str
    related: tuple[str, ...] = ()


@dataclass
class AdvisingResult:
    """Output contract: the complete advising picture for one student."""

    profile: StudentProfile
    eligible: list[CourseAdvice]  # ranked, best first
    blocked: list[CourseAdvice]
    completed: list[CourseAdvice]
    conflicts: list[Conflict]
    trace: list[ProofStep]
    suggested_load: list[CourseAdvice]  # ranked eligible courses fitting the credit cap
    suggested_credits: int
    validation_warnings: list[str] = field(default_factory=list)

    @property
    def all_advice(self) -> list[CourseAdvice]:
        return self.eligible + self.blocked + self.completed

    def advice_for(self, code: str) -> CourseAdvice:
        for advice in self.all_advice:
            if advice.course.code == code:
                return advice
        raise KeyError(f"Unknown course code: {code}")
