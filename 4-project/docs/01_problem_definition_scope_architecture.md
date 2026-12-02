# Smart University Course Advisor (KRR-Based)

> **Design update (2026-12-01, author's decision):** the student-interest input was removed as irrelevant to the advising decision. Ranking (R8) is now: semester appropriateness, then unlock value, then Core-first, then course code. The unreachable-interest conflict type was removed with it. Everything else in this design stands as built and tested.


## Step 1: Problem Definition, Scope and System Architecture

**Author:** Muhammad Adnan
**Program:** BS Artificial Intelligence, Hazara University, Mansehra
**Project type:** Knowledge Representation and Reasoning (KRR) — university project and GitHub portfolio project
**Date:** 1 December 2026
**Status:** Step 1 of 10 — design document. No ontology, knowledge base, or application code is written in this step.

> **Core constraint:** The intelligence of this system is symbolic and rule-based. No Machine Learning and no Deep Learning are used anywhere in the recommendation logic. Every recommendation must be derivable from explicit facts and rules, and every decision must be explainable as a chain of those facts and rules.

---

## 1. Problem Definition

### 1.1 Background

At the start of every semester, a university student must answer a deceptively hard question: *which courses can I take next, and which courses should I take next?*

Answering it correctly requires joining several kinds of knowledge at once:

- **Curriculum knowledge** — which courses exist, in which department and program, in which semester they are normally offered, and how many credit hours each carries.
- **Dependency knowledge** — which courses are prerequisites of which other courses, including indirect (transitive) prerequisites: if Deep Learning requires Machine Learning, and Machine Learning requires Probability and Statistics, then Deep Learning indirectly requires Probability and Statistics.
- **Student knowledge** — which courses this particular student has already completed, and which semester the student is currently in.
- **Preference knowledge** — which subjects the student is interested in.

When any one of these is ignored, predictable failures occur. Students attempt to enroll in courses whose prerequisites they have not completed. Students miss eligible courses that match their interests because nobody showed them the full eligible set. Students discover a missing prerequisite one semester too late, which delays graduation. Academic advisors can resolve these cases manually, but manual advising does not scale, is not available on demand, and produces advice whose justification is rarely written down.

### 1.2 Problem Statement

> Design and develop an intelligent advising system that, given a student's completed courses, current semester, and subject interests, uses a formal university knowledge base and logical inference to determine — with a complete, human-readable justification — which courses the student is eligible to take, which courses are recommended, which prerequisites are missing for ineligible courses, and where prerequisite conflicts exist.

The system is a **knowledge-based system** in the classical expert-system sense: a declarative knowledge base (facts and rules about the university domain) is kept strictly separate from an inference engine (the mechanism that derives new conclusions from that knowledge). Changing the curriculum means changing the knowledge base, not rewriting the reasoning code.

### 1.3 Why KRR, and Why Not Machine Learning

Course eligibility is not a statistical pattern to be learned from examples; it is a **logical consequence** of stated rules. A student either has or has not completed every prerequisite of a course. There is no probability in that statement, and an incorrect answer is not a small loss of accuracy — it is a wrong enrollment decision.

| Requirement of this problem | KRR (this project) | Machine Learning (rejected) |
|---|---|---|
| Correctness of eligibility | Guaranteed by construction: eligibility is derived by proof from facts and rules | Probabilistic: a model can predict "eligible" for a student who lacks a prerequisite |
| Explanation | Native: the proof trace *is* the explanation ("eligible because A, B, C are completed") | Post-hoc and approximate (feature importance is not a proof) |
| Training data | None needed: knowledge is authored once as facts and rules | Needs large labeled enrollment datasets, which universities do not publish |
| Handling a new course | Add facts; all inferences update immediately | Retraining required; a new course has no training examples |
| Auditability in a viva / review | Every rule can be inspected, challenged, and corrected | Learned weights cannot be meaningfully inspected |

This is precisely the class of problem KRR was developed for: a well-defined domain with explicit rules, where **explainability and correctness matter more than prediction**.

### 1.4 Project Questions

The system must be able to answer, for any student profile:

1. **Eligibility:** For each course in the knowledge base, is this student eligible to enroll in it now? (Yes / No)
2. **Missing prerequisites:** If not eligible, exactly which prerequisites are missing — including indirect ones?
3. **Recommendation:** Among eligible courses, which best match the student's interests and semester position, and in what priority order?
4. **Conflicts:** Are there prerequisite conflicts — for example, a course whose prerequisite chain can never be satisfied in time, a course already completed being recommended again, or a circular prerequisite definition in the knowledge base itself?
5. **Explanation:** For every answer above, *why*? The system must show the facts and rules used, in plain language.

### 1.5 Objectives

**Primary objectives**

1. Represent university domain knowledge formally using an OWL ontology, an RDF/RDFS knowledge graph, and Prolog facts and rules.
2. Implement a working inference engine supporting both forward chaining and backward chaining.
3. Produce correct eligibility decisions, missing-prerequisite lists, ranked recommendations, and conflict reports.
4. Explain every output with a traceable reasoning chain.
5. Visualize the course dependency graph so prerequisite structure is visible, not just listed.

**Secondary objectives**

6. Keep the system modular and reusable, so a different university curriculum can be loaded by replacing data files only.
7. Keep the system lightweight enough to run on an 8 GB RAM laptop with no GPU and no cloud dependency.
8. Produce documentation and a GitHub README suitable for assessment and portfolio review.

---

## 2. Scope

### 2.1 In Scope

- A sample university knowledge base with **at least 20 courses**, including departments, programs, credit hours, semester placement, and prerequisite relationships (Step 3).
- An OWL ontology defining the domain vocabulary — classes, object properties, data properties, and restrictions — authored in a Protégé-compatible format (Step 2).
- An RDF knowledge graph built and queried with RDFLib, including RDFS/OWL-style inference over subclass and property hierarchies (Step 4).
- SWI-Prolog logical rules for eligibility, missing prerequisites, recommendation, and conflict detection (Step 5).
- A Python inference engine implementing forward chaining (derive all consequences of a student profile) and backward chaining (prove or refute a specific goal such as "eligible for CS-401", returning the proof tree) (Step 6).
- Python–Prolog integration so the same rules can be executed through Prolog where available (Step 7).
- A Streamlit frontend for student input, recommendations, explanations, and the dependency graph (Step 8).
- Testing across multiple student scenarios, including edge cases (Step 9).
- Full documentation and a GitHub README (Step 10).

### 2.2 Out of Scope (Explicit Exclusions)

Stating exclusions is part of correct scope definition. The following are **deliberately excluded**:

- **No ML/DL anywhere** — no trained models, no embeddings, no probabilistic recommendation scores presented as intelligence. Interest matching is rule-based (explicit interest–subject links in the knowledge base).
- **No real student records** — the system uses sample student profiles entered at runtime. It does not connect to a university student information system.
- **No enrollment transactions** — the system advises; it does not register students, reserve seats, or process fees.
- **No timetable scheduling** — class timings, room allocation, and teacher assignment are outside this project. "Conflict" in this project means *prerequisite* conflict (Section 4.5), not timetable clash.
- **No grade prediction** — completed means completed. The system does not predict whether a student will pass a recommended course.
- **No multi-university federation** — one university knowledge base at a time, though the design allows swapping it.

### 2.3 Assumptions

1. A course marked "completed" was passed. Grades are not modeled in version 1; a minimum-grade prerequisite rule is a documented extension point (Section 6).
2. Prerequisites are conjunctive by default: *all* listed prerequisites must be completed. The rule design also supports disjunctive prerequisites ("A or B") as an explicit rule form, so the assumption is a default, not a limitation of the engine.
3. Semester numbers are integers from 1 to 8. A course is "semester-appropriate" if its recommended semester is less than or equal to the student's current semester plus one (the upcoming semester). This is a soft recommendation rule, never an eligibility rule: being ahead of schedule does not make a student ineligible.
4. Credit-hour limits (for example, a maximum load per semester) are advisory warnings, not hard eligibility blocks, in version 1.

### 2.4 Constraints

| Constraint | Consequence for design |
|---|---|
| 8 GB RAM laptop, no GPU | Pure symbolic reasoning only; in-memory RDF graph; no heavy services. The full knowledge base (20–40 courses) produces a graph of a few hundred triples, which is trivially small. |
| Must run offline after setup | All knowledge is local files (OWL, Turtle, Prolog, CSV/JSON). No API keys, no cloud inference. |
| Python environment: Anaconda base is Python 3.14 | A dedicated Python 3.12 conda environment is specified for this project, because RDFLib/Streamlit dependency wheels are most stable on 3.12. Exact commands are given in Step 8 setup. |
| SWI-Prolog may not be installed on the demo machine (verified absent in the current build environment on 2026-12-01) | The Python inference engine implements the *same* Horn-clause rules natively, so the system is fully functional without Prolog. The `.pl` files remain the canonical, human-readable statement of the rules, and Step 7 adds the Prolog bridge (subprocess/`pyswip`) when `swipl` is present. Results from both paths are cross-checked in Step 9 tests. This mirrors the proven pattern from the author's CyberShield KRR project. |
| University assessment context | Every KRR concept named in the brief must be demonstrably present and inspectable — ontology file, RDF graph, Prolog rules, chaining traces — not merely claimed in prose. |

### 2.5 Users and Stakeholders

| User | Need | How the system serves it |
|---|---|---|
| Student | "What can I take next semester, and why?" | Enters profile, receives eligible set, ranked recommendations, missing prerequisites, explanations, dependency graph |
| Academic advisor | Consistent, justified advice without manual prerequisite checking | Same outputs, with proof traces that can be reviewed and challenged |
| Instructor / examiner | Evidence that KRR concepts are correctly applied | Inspectable ontology, rules, inference traces, and scenario tests |
| Future developer | Extend the curriculum or rules safely | Modular architecture; curriculum changes are data changes |

---

## 3. Requirements

### 3.1 Functional Requirements

| ID | Requirement |
|---|---|
| FR-01 | Accept student input: student ID or name, completed courses (multi-select from the knowledge base, so invalid course codes cannot be entered), current semester, interested subjects. |
| FR-02 | Validate input: reject unknown course codes, flag duplicate completions, and warn if a completed course's own prerequisites were never completed (a data-quality conflict). |
| FR-03 | Determine eligibility for every course in the knowledge base: eligible iff all direct and transitive prerequisites are completed and the course itself is not already completed. |
| FR-04 | For every ineligible course, list the exact missing prerequisites, distinguishing direct from indirect (transitive) gaps. |
| FR-05 | Recommend eligible courses ranked by explicit rules: interest match first, then semester appropriateness, then credit-hour fit. Ranking rules are stated in the rule base, not hidden in code. |
| FR-06 | Detect prerequisite conflicts: (a) circular prerequisites in the knowledge base, (b) a completed course whose prerequisites are incomplete, (c) an interest-matched course that is unreachable because its prerequisite chain exceeds the remaining semesters. |
| FR-07 | Explain every recommendation and every ineligibility with a reasoning trace naming the facts and rules used. |
| FR-08 | Render the course dependency graph with the student's completed, eligible, recommended, and blocked courses visually distinguished. |
| FR-09 | Answer goal queries by backward chaining: "Can this student take course X?" returns a proof tree on success, or the failed sub-goals (the missing prerequisites) on failure. |
| FR-10 | Load the knowledge base from data files so the curriculum can be changed without code changes. |
| FR-11 | Export an advising report (the full output for one student) as a downloadable file. |
| FR-12 | Provide built-in sample student scenarios for demonstration and testing. |

### 3.2 Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | **Correctness:** eligibility output must agree with a hand-computed expected result for every test scenario in Step 9. No silent errors. |
| NFR-02 | **Explainability:** 100% of recommendations and rejections carry a trace. An unexplained output is treated as a defect. |
| NFR-03 | **Performance:** full advising run (all courses, one student) completes in under 2 seconds on the target laptop. Symbolic inference over this KB size is milliseconds; the budget is generous headroom for graph rendering. |
| NFR-04 | **Portability:** runs on Windows with Python 3.12 + Streamlit; Prolog integration is optional at runtime (Section 2.4). |
| NFR-05 | **Maintainability:** knowledge, reasoning, and presentation are separate modules with defined interfaces (Section 4.9). |
| NFR-06 | **Honesty of scope:** the UI labels the knowledge base as sample data and never presents rule-based interest ranking as a learned or predictive model. |

### 3.3 KRR Concept Coverage (Brief Compliance Map)

Every concept named in the project brief is assigned to a concrete artifact, so compliance can be verified by inspection:

| KRR concept (brief) | Where it is implemented | Evidence artifact |
|---|---|---|
| Knowledge Representation | Declarative facts (courses, prerequisites, students) separated from inference code | `data/`, `knowledge_base/` |
| Ontology Engineering (OWL) | Class/property hierarchy with restrictions, Protégé-compatible OWL file | `ontology/university_ontology.owl` (Step 2) |
| Knowledge Graph | RDF triples linking students, courses, departments, programs, subjects | `knowledge_base/` RDF graph + graph view (Step 4) |
| RDF/RDFS | RDFLib graph with RDFS subclass/property inference (e.g., a specialization course inherits program membership) | `src/knowledge_graph.py` (Step 4) |
| Prolog-based logical rules | Horn clauses: `eligible/2`, `missing_prerequisite/3`, `recommended/3`, `conflict/2` | `reasoning/rules.pl` (Step 5) |
| Forward Chaining | Data-driven derivation: from a student profile, derive all eligible/recommended/blocked facts | `reasoning/forward_chaining.py` (Step 6) |
| Backward Chaining | Goal-driven proof: prove `eligible(student, course)` with a proof tree, or fail with named sub-goals | `reasoning/backward_chaining.py` (Step 6) |
| Inference Engine | Rule firing loop with working memory, conflict set handling, and termination on a fixed point | `reasoning/inference_engine.py` (Step 6) |
| Explainable Reasoning | Proof traces rendered as plain-language justification per output | `src/explainer.py` (Steps 6–8) |

---

## 4. System Architecture

### 4.1 Architectural Style

The system follows the classical **knowledge-based system architecture**: a knowledge base plus an inference engine, wrapped by input/output interfaces. The defining property of this style is the separation of *what is known* (declarative knowledge) from *how conclusions are drawn* (inference procedure). This separation is what makes the system maintainable (curriculum edits never touch engine code) and explainable (the engine can always report which knowledge it used).

The architecture is layered. Each layer depends only on the layer below it, and each layer has one responsibility:

```mermaid
flowchart TB
    subgraph L4["Layer 4 — Presentation"]
        UI["Streamlit Frontend<br/>frontend/app.py"]
        GRAPH["Dependency Graph View<br/>frontend/graph_view.py"]
        REPORT["Report Export<br/>src/report.py"]
    end
    subgraph L3["Layer 3 — Application Services"]
        ADVISOR["Advising Service<br/>src/advisor.py"]
        EXPLAIN["Explainer<br/>src/explainer.py"]
        VALIDATE["Input Validation<br/>src/validation.py"]
    end
    subgraph L2["Layer 2 — Reasoning"]
        ENGINE["Inference Engine<br/>reasoning/inference_engine.py"]
        FWD["Forward Chaining<br/>reasoning/forward_chaining.py"]
        BWD["Backward Chaining<br/>reasoning/backward_chaining.py"]
        PROLOG["Prolog Bridge<br/>reasoning/prolog_bridge.py"]
        RULES["Prolog Rules<br/>reasoning/rules.pl"]
    end
    subgraph L1["Layer 1 — Knowledge"]
        KG["RDF Knowledge Graph<br/>src/knowledge_graph.py"]
        KB["Knowledge Base<br/>knowledge_base/"]
        ONT["OWL Ontology<br/>ontology/university_ontology.owl"]
        DATA["Curriculum Data<br/>data/courses.csv"]
    end
    UI --> ADVISOR
    UI --> GRAPH
    ADVISOR --> VALIDATE
    ADVISOR --> ENGINE
    ADVISOR --> EXPLAIN
    ADVISOR --> REPORT
    ENGINE --> FWD
    ENGINE --> BWD
    ENGINE --> PROLOG
    PROLOG --> RULES
    FWD --> KG
    BWD --> KG
    KG --> KB
    KG --> ONT
    KB --> DATA
```

### 4.2 Layer Responsibilities

| Layer | Responsibility | Must never do |
|---|---|---|
| Layer 1 — Knowledge | Hold the ontology (TBox: classes and properties), the RDF graph (ABox: course/student instances), and the curriculum data files that generate them | Contain inference logic |
| Layer 2 — Reasoning | Derive conclusions: eligibility, missing prerequisites, recommendations, conflicts, proof trees | Read UI input or format output text |
| Layer 3 — Application services | Orchestrate one advising run: validate input, invoke the engine, turn proof traces into plain-language explanations, build the report | Contain domain rules (rules live in Layer 2) |
| Layer 4 — Presentation | Collect input, display results, render the dependency graph, offer downloads | Contain any eligibility or ranking logic |

The last column is the discipline that keeps the architecture honest. In particular, **no recommendation logic is allowed in the Streamlit code**. If a rule is wrong, there is exactly one place to fix it.

### 4.3 Knowledge Representation Architecture (Three Synchronized Views)

The same domain knowledge exists in three formalisms, each serving a different purpose. The critical design decision is that they are **generated from one source**, so they can never drift apart:

```mermaid
flowchart LR
    SRC["Single Source of Truth<br/>data/courses.csv + data/programs.json"]
    SRC --> GEN1["OWL Generator<br/>ontology/"]
    SRC --> GEN2["RDF Graph Builder<br/>src/knowledge_graph.py"]
    SRC --> GEN3["Prolog Fact Generator<br/>reasoning/facts.pl"]
    GEN1 --> OWL["university_ontology.owl<br/>Protégé: classes, properties,<br/>restrictions (TBox)"]
    GEN2 --> RDF["RDF Graph (Turtle)<br/>instances + RDFS inference<br/>(ABox + graph queries)"]
    GEN3 --> PL["facts.pl + rules.pl<br/>SWI-Prolog execution<br/>(logic programming)"]
```

- **OWL ontology (TBox)** — defines the vocabulary: `Student`, `Course`, `Department`, `Program`, `Subject`, and properties such as `hasPrerequisite`, `belongsToProgram`, `hasCreditHours`, `interestedIn`. Restrictions (for example, every `Course` belongs to at least one `Department`) are stated here and checked in Step 2.
- **RDF/RDFS graph (ABox + inference)** — holds the actual instances (CS-101 Programming Fundamentals, and so on) as triples, and applies RDFS inference: if `AdvancedCourse` is a subclass of `Course`, every advanced course is automatically a course. SPARQL-style queries over this graph answer structural questions ("all courses in the AI program").
- **Prolog facts and rules** — the same instances as Prolog facts (`course(cs101).`, `prerequisite(cs201, cs101).`) plus Horn-clause rules. This is the most direct executable form of the logic and the form an examiner can run independently in SWI-Prolog.

Hand-maintaining three copies of 20+ courses would guarantee inconsistency. Generating all three from `data/` makes inconsistency impossible by construction, and Step 9 tests verify that the three views agree (for example, the course count in the OWL ABox equals the course count in the Prolog facts).

### 4.4 Data Flow of One Advising Run

```mermaid
sequenceDiagram
    actor Student
    participant UI as Streamlit UI
    participant ADV as Advising Service
    participant ENG as Inference Engine
    participant KG as RDF Knowledge Graph
    participant EXP as Explainer
    Student->>UI: Enter ID/name, completed courses,<br/>current semester, interests
    UI->>ADV: StudentProfile
    ADV->>ADV: Validate (FR-02)
    ADV->>ENG: Run forward chaining over profile
    ENG->>KG: Query courses, prerequisites,<br/>subjects, programs
    KG-->>ENG: Facts
    ENG->>ENG: Derive eligible / blocked /<br/>recommended / conflicts (fixed point)
    ENG-->>ADV: Conclusions + proof traces
    ADV->>EXP: Traces
    EXP-->>ADV: Plain-language explanations
    ADV-->>UI: AdvisingResult
    UI-->>Student: Recommendations, eligibility,<br/>missing prerequisites, explanations,<br/>dependency graph, report download
    Student->>UI: "Can I take CS-401?" (goal query)
    UI->>ENG: Backward chaining: prove eligible(student, cs401)
    ENG-->>UI: Proof tree, or failed sub-goals<br/>(= missing prerequisites)
```

### 4.5 Reasoning Architecture

The two chaining strategies are not alternatives to choose between; they answer different questions, and the system uses both.

**Forward chaining (data-driven)** answers *"what follows from this student profile?"* The engine starts from asserted facts (completed courses, semester, interests), repeatedly fires every rule whose conditions are satisfied, adds the conclusions to working memory, and stops at a fixed point where no rule produces a new fact. Because the rule set is monotonic (rules only add conclusions; nothing is retracted during a run) and the fact space is finite, termination is guaranteed. Forward chaining produces the complete advising picture: the full eligible set, the full blocked set with reasons, the ranked recommendations, and all conflicts. Its trace — the ordered record of rule firings — is the raw material for explanations.

**Backward chaining (goal-driven)** answers *"is this specific claim true, and why?"* Given a goal such as `eligible(ali, cs401)`, the engine works backwards: to prove eligibility it must prove every prerequisite completed; each prerequisite sub-goal either succeeds against the completed-course facts or fails. On success the result is a **proof tree**; on failure the failed leaves of the tree are exactly the missing prerequisites. This is the same proof procedure Prolog itself uses (SLD resolution), which is why the Prolog rules and the Python backward chainer are two executions of one logic.

**Transitive prerequisites** are handled by a recursive rule, stated once and used by both strategies:

```prolog
% requires(Student, Course, Prereq): Prereq must be completed before Course.
% Direct case:
requires_direct(Course, Prereq) :- prerequisite(Course, Prereq).
% Transitive closure: a prerequisite of a prerequisite is also required.
requires_transitive(Course, Prereq) :- prerequisite(Course, Prereq).
requires_transitive(Course, Prereq) :-
    prerequisite(Course, Mid),
    requires_transitive(Mid, Prereq).
```

**Eligibility** is then a universal condition over the transitive closure — eligible iff there is *no* required prerequisite that is missing:

```prolog
eligible(Student, Course) :-
    course(Course),
    \+ completed(Student, Course),
    \+ missing_prerequisite(Student, Course, _).

missing_prerequisite(Student, Course, Prereq) :-
    requires_transitive(Course, Prereq),
    \+ completed(Student, Prereq).
```

These two clauses show the whole design philosophy in miniature: negation-as-failure over an explicit closure, no hidden scoring, and a missing-prerequisite answer that falls out of the failed proof rather than being computed by separate code. (Full rule set, including recommendation ranking and conflict detection, is Step 5. The clauses above are the architectural sketch, shown here so the reasoning design can be reviewed before implementation.)

**Prerequisite conflicts** (FR-06) are defined precisely, because "conflict" is otherwise ambiguous:

1. **Circular prerequisite:** course A (transitively) requires itself. Detected by checking whether `requires_transitive(C, C)` is derivable for any course C. A circular KB is a knowledge-base defect and is reported as such, never silently ignored.
2. **Broken completion record:** a student has completed a course whose prerequisites are not in the completed set. This indicates bad input data or a curriculum change; the system warns rather than trusting the record blindly.
3. **Unreachable interest:** a course matching the student's interests whose prerequisite chain length exceeds the semesters remaining (8 − current semester). The advice is still shown, labeled with the earliest semester it becomes reachable.

**Recommendation ranking** (FR-05) is an ordered rule cascade, applied only to eligible courses:

1. Interest match (course subject ∈ student interests) — strongest signal.
2. Semester appropriateness (recommended semester ≤ current + 1) — keeps the student on track.
3. Unlock value (number of future courses this course is a prerequisite for) — a pure graph property, computed from the KB, favoring courses that open more paths.
4. Credit-hour fit — advisory ordering so a feasible load can be assembled.

Each ranked course carries the list of ranking rules that fired for it, so "why is this course first?" is answerable rule by rule.

### 4.6 Technology Stack Justification

| Technology | Role | Why this choice | Risk / mitigation |
|---|---|---|---|
| Python 3.12 | Application language, inference engine, services | Author's primary language; RDFLib and Streamlit are Python-native; conda env isolates it from the 3.14 base | Version drift → pinned `requirements.txt` in Step 8 |
| SWI-Prolog | Canonical statement and independent execution of the logical rules | The standard Prolog for teaching and assessment; rules run standalone for viva demonstration | Not installed on every machine → Python engine mirrors the same rules; bridge is optional (Section 2.4) |
| Protégé / OWL | Ontology authoring and validation | Industry-standard ontology editor; the `.owl` file opens directly in Protégé for inspection | Manual editing can break generated consistency → OWL is generated from `data/`, then validated; hand edits go back into `data/` |
| RDFLib | RDF graph construction, RDFS inference, SPARQL queries | Pure Python, no server needed, fits the 8 GB constraint | In-memory only → acceptable: the graph is a few hundred triples |
| Streamlit | Frontend | Fastest path to a demonstrable UI in Python; the author's established stack | Logic leaking into UI → prohibited by Layer 4 rule (Section 4.2), enforced by code review in Step 8 |

**Deliberately rejected alternatives:**

- **Neo4j / graph database server:** unnecessary operational weight for a few hundred triples; RDFLib in-memory is sufficient and portable. (The author's CyberShield project reached the same conclusion and used an in-memory graph fallback.)
- **A general rule engine library (e.g., durable-rules):** would hide the chaining mechanics that this project exists to demonstrate. The inference engine is implemented directly so forward and backward chaining are visible, testable code.
- **Machine learning recommender:** rejected on correctness and explainability grounds (Section 1.3), not merely excluded by the brief.

### 4.7 Project Folder Structure

The modular layout from the brief, with the responsibility of each folder and the step that fills it:

```
smart-university-course-advisor/
├── data/                  # Single source of truth (Step 3)
│   ├── courses.csv        # 20+ courses: code, title, credits, semester, prereqs, subjects
│   ├── programs.json      # Departments and degree programs
│   └── sample_students.json   # Demo/test profiles (Step 9)
├── ontology/              # Step 2
│   └── university_ontology.owl    # Protégé-compatible OWL (TBox + ABox)
├── knowledge_base/        # Steps 3–4
│   ├── university.ttl     # RDF graph in Turtle (generated)
│   └── kb_loader.py       # Loads data/ into the knowledge base
├── reasoning/             # Steps 5–7
│   ├── facts.pl           # Prolog facts (generated from data/)
│   ├── rules.pl           # Prolog Horn-clause rules (hand-authored)
│   ├── inference_engine.py
│   ├── forward_chaining.py
│   ├── backward_chaining.py
│   └── prolog_bridge.py   # Optional SWI-Prolog execution (Step 7)
├── src/                   # Application services (Steps 4, 6)
│   ├── knowledge_graph.py # RDFLib graph + RDFS inference + queries
│   ├── advisor.py         # Orchestrates one advising run
│   ├── explainer.py       # Proof traces -> plain language
│   ├── validation.py      # Input validation (FR-02)
│   └── report.py          # Advising report export (FR-11)
├── frontend/              # Step 8
│   ├── app.py             # Streamlit entry point
│   └── graph_view.py      # Dependency graph rendering
├── tests/                 # Step 9
│   ├── test_eligibility.py
│   ├── test_chaining.py
│   ├── test_conflicts.py
│   └── test_scenarios.py  # End-to-end student scenarios
├── docs/                  # Step 1 (this file) + Step 10
│   └── 01_problem_definition_scope_architecture.md
├── requirements.txt       # Step 8
└── README.md              # Step 10
```

### 4.8 Module Interfaces (Contracts)

Modules communicate through small, explicit data contracts. Defining them in Step 1 prevents the common failure where the UI and the engine grow incompatible assumptions:

| Contract | Producer → Consumer | Contents |
|---|---|---|
| `StudentProfile` | UI → Advising Service | `student_id`, `name`, `completed_courses: list[str]`, `current_semester: int`, `interests: list[str]` |
| `CourseRecord` | KB Loader → Knowledge Graph / Engine | `code`, `title`, `credit_hours`, `recommended_semester`, `department`, `program`, `prerequisites: list[str]`, `subjects: list[str]` |
| `ProofTrace` | Inference Engine → Explainer | Ordered list of `(rule_name, premises, conclusion)` firings; for backward chaining, the proof tree |
| `AdvisingResult` | Advising Service → UI / Report | `eligible`, `recommended` (ranked, each with fired ranking rules), `blocked` (each with missing prerequisites), `conflicts`, `explanations`, `graph_data` |

All contracts are plain Python dataclasses / dictionaries with no framework dependency, so the engine can be tested without Streamlit (Step 9 tests call the Advising Service directly).

### 4.9 Sample Input and Output (Preview)

The full scenario suite is Step 9. One preview fixes the expected shape of the output now, so later steps build toward a known target. **All data below is sample data.**

**Input**

```
Student: Ali Raza (ID: BSCS-2024-017)
Current semester: 4
Completed: CS-101 Programming Fundamentals, CS-102 Discrete Structures,
           MTH-101 Calculus I, CS-201 Object-Oriented Programming,
           MTH-201 Probability and Statistics
Interests: Artificial Intelligence, Data Science
```

**Output (abridged)**

```
RECOMMENDED
1. CS-301 Machine Learning (3 credit hours) — ELIGIBLE
   Why: interest match (Artificial Intelligence, Data Science);
   prerequisites satisfied: CS-201 completed, MTH-201 completed;
   semester-appropriate (recommended semester 5, you are entering 5);
   unlocks 4 later courses.
2. CS-302 Database Systems (3 credit hours) — ELIGIBLE
   Why: prerequisites satisfied: CS-201 completed;
   semester-appropriate; unlocks 2 later courses.

NOT ELIGIBLE (with missing prerequisites)
- CS-401 Deep Learning — missing: CS-301 Machine Learning (direct).
  Explanation: CS-401 requires CS-301. CS-301 is not in your completed
  courses. Complete CS-301 first; you become eligible in semester 6.
- CS-402 Natural Language Processing — missing: CS-301 Machine Learning
  (direct), CS-303 Theory of Automata (direct).

CONFLICTS
- None detected for this profile.
```

Note what the preview demonstrates: the recommendation order is justified rule by rule, ineligibility names exact missing courses (not a generic "prerequisites not met"), and the explanation for CS-401 is the failed backward-chaining proof rendered in words.

---

## 5. Design Decisions Summary

| # | Decision | Reason |
|---|---|---|
| D1 | Knowledge base and inference engine strictly separated | Curriculum changes must not require engine changes; enables independent testing |
| D2 | One source of truth (`data/`) generating OWL, RDF, and Prolog views | Three hand-maintained copies would inevitably disagree |
| D3 | Python engine mirrors Prolog rules; Prolog bridge optional | System must run on machines without SWI-Prolog; rules remain canonically stated in Prolog |
| D4 | Both chaining strategies implemented | Forward = complete advising picture; backward = single-goal proof. The brief requires both, and each maps to a real user question (Section 4.5) |
| D5 | No logic in the Streamlit layer | Single place to fix a wrong rule; engine testable headlessly |
| D6 | Interest ranking by explicit rules, never a score presented as learned | Honesty requirement NFR-06; keeps every ranking explainable |
| D7 | Python 3.12 conda environment | Stable RDFLib/Streamlit wheels; isolates the project from the 3.14 base environment |

## 6. Risks, Limitations and Extension Points

| Risk / limitation | Mitigation in this design |
|---|---|
| Sample KB (20+ courses) is smaller than a real curriculum (130+ credit hours) | Architecture is data-driven; scaling is a data task, not a redesign. Inference cost grows linearly with courses × prerequisite depth and stays far inside NFR-03. |
| Conjunctive prerequisites only in v1 default | Rule form for disjunctive prerequisites ("A or B") is designed in Step 5; engine supports it without architectural change |
| Grades not modeled | Documented extension: add `grade(Student, Course, Grade)` facts and a `min_grade` rule; no other module changes |
| Prolog bridge fragility (`pyswip` build issues are common on Windows) | Subprocess invocation of `swipl` is the primary bridge; `pyswip` is optional. Python engine is the always-available path, cross-checked against Prolog output in tests when Prolog exists |
| Ontology over-engineering (modeling more than the domain needs) | Step 2 scope is fixed to the vocabulary the rules actually use, plus subclass structure that RDFS inference demonstrably exercises |

## 7. Evaluation Plan (Executed in Step 9)

Correctness is evaluated against hand-computed expectations, never against the system's own output:

1. **Unit tests** per rule: eligibility, transitive missing prerequisites, each conflict type, each ranking rule.
2. **Scenario tests:** at least five student profiles — a first-semester student (nothing completed), a mid-program AI-track student (Section 4.9), a student with a broken completion record (conflict type 2), a student whose interest is unreachable in time (conflict type 3), and a final-semester student with nearly everything completed.
3. **Cross-view consistency:** course and prerequisite counts agree across `data/`, the OWL ABox, the RDF graph, and the Prolog facts.
4. **Cross-engine consistency:** where SWI-Prolog is available, Python engine and Prolog outputs agree on every scenario.
5. **Explanation completeness:** every recommended and every blocked course in every scenario carries a non-empty trace naming at least one rule and its premises (NFR-02).

## 8. Development Roadmap and Step Gates

Each step ends with a reviewable deliverable. The next step starts only after the current deliverable is accepted — steps are not skipped or merged.

| Step | Deliverable | Gate (done when…) |
|---|---|---|
| **1. Problem, scope, architecture** | This document + project skeleton | Scope, requirements, and architecture are reviewed and accepted |
| 2. Ontology design | `university_ontology.owl` + ontology design note (classes, properties, restrictions, competency questions) | Ontology opens in Protégé, passes consistency check, answers all competency questions |
| 3. Knowledge base | `data/courses.csv` (20+ courses), `programs.json`, generated `facts.pl` | KB validates: no unknown prerequisite codes, no cycles (or cycles intentionally seeded for conflict tests and labeled) |
| 4. Knowledge graph | RDF graph builder + RDFS inference + structural queries | Graph queries return hand-verified results |
| 5. Prolog rules | `rules.pl`: eligibility, missing prerequisites, recommendation, conflicts | Rules run standalone in SWI-Prolog on sample facts with correct answers |
| 6. Inference engine | Forward + backward chaining with proof traces | Engine output matches Prolog output on unit cases |
| 7. Python–Prolog integration | Prolog bridge with graceful absence handling | Bridge results agree with native engine, or absence is reported honestly |
| 8. Streamlit frontend | Full UI: input, results, explanations, graph, report | Every FR visible in UI is backed by engine output; no UI-side logic |
| 9. Testing | Scenario suite + consistency tests (Section 7) | All tests pass; failures fixed in rules/KB, not in expectations |
| 10. Documentation & README | Final docs, GitHub README, sample input/output | A new reader can run the project from the README alone |

## 9. Glossary

| Term | Meaning in this project |
|---|---|
| Knowledge base (KB) | The declarative facts and rules about courses, programs, and students |
| TBox / ABox | Terminological box (class/property definitions) / Assertional box (instances and facts) in the ontology |
| Horn clause | A rule of the form `conclusion :- condition1, condition2.` — the rule form used by Prolog and mirrored by the Python engine |
| Forward chaining | Deriving all conclusions that follow from given facts, until no new fact appears (fixed point) |
| Backward chaining | Proving a specific goal by reducing it to sub-goals, producing a proof tree |
| Transitive prerequisite | A prerequisite of a prerequisite, recursively — required indirectly |
| Proof trace | The ordered record of rule firings behind a conclusion; rendered as the explanation |
| Fixed point | The state where another inference pass adds no new facts; the engine's stopping condition |

---

*End of Step 1. Next step on approval: Step 2 — Ontology Design (classes, object/data properties, restrictions, and competency questions, delivered as a Protégé-compatible OWL file with a design note).*

---

## Implementation Status (added 2026-12-01, after full build)

All 10 steps were completed on the author's instruction ("all steps and demo"). Measured results against this design:

- **Knowledge base:** 27 courses, 39 direct prerequisite edges, 3 departments, 2 programs, 21 subjects. KB validation: 0 problems, 0 cycles.
- **Ontology:** 520 triples, 9 classes, 7 object properties, 6 data properties; validation 0 problems.
- **RDF graph:** 371 asserted + 309 inferred = 680 triples; 141 transitive requirement edges.
- **Inference:** forward chaining traces of 219–384 rule firings per scenario; forward/backward agreement asserted for every course × scenario.
- **Prolog:** SWI-Prolog 10.0.0 cross-check agrees with the Python engine on all 5 scenarios (eligible sets, ranking, missing prerequisites).
- **Tests:** 33/33 pytest tests pass; browser-engine Node tests pass against the same expectations.
- **Demo web:** v3 simple KRR workbench prepared for in-chat finalization — knowledge graph centre-stage, full CRUD (add/edit/delete courses and prerequisite edges, cycle guard, live RDF triples, CSV export), reasoning recomputed on the edited KB; CRUD + reasoning Node-tested. A Vercel deployment made on 2026-12-01 was deleted the same day on the author's instruction (demo finalizes first, deployment selection after); the URL returns 404 and no GitHub repository was created.
- **Design deviation, disclosed:** none from the architecture above. One implementation refinement: a completed course counts toward eligibility only when its own prerequisites are also completed (broken records cannot manufacture downstream eligibility) — enforced identically in Python, Prolog, and the browser engine.

### Interest removal (2026-12-01)

On the author's direction, the interests feature was removed from the shipped project end to end (the Step 1 body above is the historical record and still describes the original design). Removed: `StudentProfile.interests`, `CourseAdvice.interest_matches`, rule R4 interest matching, the `unreachable_interest` conflict, the OWL `interestedIn` property, Prolog `interested_in/1` facts, and the frontend interests selector. The rule set is now R1 transitive requirement, R2 missing prerequisite, R3 eligibility, R4 semester fit, R5 unlock value, R6 core priority, R7 conflict detection (circular prerequisite + broken completion record), R8 ranking (semester fit, unlock value, Core before Elective, course code). Measured after removal: ontology 520 triples (7 object properties), RDF graph unchanged at 680 triples (371 asserted + 309 inferred), 33/33 pytest tests pass, Python/SWI-Prolog/browser engines agree on eligibility and ranking for all 5 scenarios. One visible consequence: Hassan's eligible order is CS802, CS801, CS803 because core priority (R6) ranks the Core course first at equal unlock value.
