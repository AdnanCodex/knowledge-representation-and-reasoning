"""Generate the Prolog fact view from `data/` (Step 3/5 support).

Writes `reasoning/facts.pl`. The hand-authored rules live in
`reasoning/rules.pl`; facts are generated so Prolog, OWL, and RDF always
describe the same curriculum.

Run:  python -m knowledge_base.generate_facts
"""

from __future__ import annotations

import re
from pathlib import Path

from knowledge_base.kb_loader import load_courses, load_programs

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT = PROJECT_ROOT / "reasoning" / "facts.pl"


def atom(text: str) -> str:
    """Turn a display string into a safe Prolog atom."""
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return slug


def course_atom(code: str) -> str:
    return code.lower()


def generate() -> str:
    courses = load_courses()
    programs_data = load_programs()
    lines: list[str] = [
        "% facts.pl - GENERATED from data/courses.csv and data/programs.json.",
        "% Do not edit by hand. Regenerate: python -m knowledge_base.generate_facts",
        "% Smart University Course Advisor (KRR-Based) - Author: Muhammad Adnan",
        "",
        ":- discontiguous course/1, course_title/2, credit_hours/2,",
        "   recommended_semester/2, category/2, department_of/2,",
        "   offered_in/2, prerequisite/2, covers_subject/2,",
        "   department/1, program/1, subject/1.",
        "",
        "% ---- Departments and programs ----",
    ]
    for dept in programs_data["departments"]:
        lines.append(f"department({atom(dept['name'])}).")
    for prog in programs_data["programs"]:
        lines.append(f"program({atom(prog['name'])}).")
    lines += ["", "% ---- Courses ----"]
    subjects: set[str] = set()
    for record in courses.values():
        c = course_atom(record.code)
        lines.append(f"course({c}).")
        title = record.title.replace("'", "\\'")
        lines.append(f"course_title({c}, '{title}').")
        lines.append(f"credit_hours({c}, {record.credit_hours}).")
        lines.append(f"recommended_semester({c}, {record.recommended_semester}).")
        lines.append(f"category({c}, {atom(record.category)}).")
        lines.append(f"department_of({c}, {atom(record.department)}).")
        for prog_name in record.programs:
            lines.append(f"offered_in({c}, {atom(prog_name)}).")
        for subj in record.subjects:
            subjects.add(subj)
            lines.append(f"covers_subject({c}, {atom(subj)}).")
        lines.append("")
    lines += ["% ---- Subjects ----"]
    for subj in sorted(subjects):
        lines.append(f"subject({atom(subj)}).")
    lines += ["", "% ---- Direct prerequisites: prerequisite(Course, Prereq) ----"]
    for record in courses.values():
        for prereq in record.prerequisites:
            lines.append(
                f"prerequisite({course_atom(record.code)}, {course_atom(prereq)}).")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    text = generate()
    OUT.write_text(text, encoding="utf-8")
    courses = load_courses()
    n_prereq = sum(len(c.prerequisites) for c in courses.values())
    print(f"Prolog facts written: {OUT}")
    print(f"  courses={len(courses)} prerequisite_facts={n_prereq}")


if __name__ == "__main__":
    main()
