# Reasoning Rules in First Order Logic

Predicates: `Course(c)`, `Prereq(c, p)` (p is a direct prerequisite of c),
`Completed(s, c)`, `Semester(c, n)`, `CurrentSemester(s, n)`, `Core(c)`.

**R1 — Transitive prerequisites**
`Requires(c, p) ↔ Prereq(c, p) ∨ ∃m (Prereq(c, m) ∧ Requires(m, p))`

**R2 — Missing prerequisite**
`Missing(s, c, p) ↔ Requires(c, p) ∧ ¬Completed(s, p)`

**R3 — Eligible / locked**
`Eligible(s, c) ↔ Course(c) ∧ ¬Completed(s, c) ∧ ¬∃p Missing(s, c, p)`
`Locked(s, c) ↔ Course(c) ∧ ¬Completed(s, c) ∧ ∃p Missing(s, c, p)`

**R4 — Semester fit**
`SemesterFit(s, c) ↔ ∃n,m (Semester(c, n) ∧ CurrentSemester(s, m) ∧ n ≤ m + 1)`

**R5 — Unlock value**
`Unlocks(c, d) ↔ Requires(d, c)` — unlock value is the count of such `d`.

**R6 — Core priority**
`Core(c)` courses rank before electives at equal semester fit and unlock value.

**R7 — Broken record**
`Broken(s, c) ↔ Completed(s, c) ∧ ∃p Missing(s, c, p)` — the record is
flagged with a warning, never silently trusted.

**R8 — Ranking**
Recommendations sort eligible courses by: semester fit, unlock value (descending), core before elective, then course code.

The same eight rules exist in three representations in this project:
FOL (this file), Prolog (`../prolog/rules.pl`), OWL (`../protege/`),
and executable JavaScript (`../../reasoning-engine/`).
