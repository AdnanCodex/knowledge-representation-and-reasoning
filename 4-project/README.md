# 🧭 CourseCompass — Smart University Course Advisor (KRR-Based)

**CourseCompass** points every student to their next course: a compass needle aimed at the next node in the prerequisite graph.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![SWI-Prolog](https://img.shields.io/badge/SWI--Prolog-10.0-orange) ![OWL](https://img.shields.io/badge/OWL-Protégé--compatible-green) ![RDF](https://img.shields.io/badge/RDF-RDFLib-purple) ![Streamlit](https://img.shields.io/badge/Streamlit-frontend-red) ![Tests](https://img.shields.io/badge/tests-33%20passed-brightgreen)

A pure **Knowledge Representation and Reasoning (KRR)** system that recommends university courses to students based on completed courses, current semester, prerequisites, and academic eligibility.

**No Machine Learning. No Deep Learning.** Every recommendation is *proved* from explicit facts and logical rules — and delivered with its proof.

**Author:** Muhammad Adnan — BS Artificial Intelligence, Hazara University, Mansehra

## 🔗 Live Demo

**▶ Try it live: https://coursecompass-psi.vercel.app**

Dark Glass Premium design with sticky top tabs (Overview · Students · Build Graph · Courses · Query): **students are first-class data with full CRUD** (add / read / update / delete student records with their completed courses, Quick Complete chips, Duplicate Student, Clear Progress), the graph is the **selected student's progress graph** (completed route highlighted, next eligible courses pulsing, credit progress bar, KPI cards), a **Courses CRUD table** (search + semester/category/status filters; per-row Mark done / Edit / Duplicate / Delete) with a prerequisite link list, **interests removed** (ranking = semester fit + unlock value + core-first), students and graph persist in the browser (with Export/Import JSON backup when browser storage is unavailable), a downloadable per-student report, degree progress by semester, student search, circular nodes with titles/badges, easy node creation (tap chips, searchable prerequisites, live preview), and query-based prediction with proof. Full graph CRUD with cycle-safe validation, live RDF triples, CSV export; reasoning recomputed on the edited graph. CRUD + reasoning are unit-tested (`demo/test_advisor.js`). Local demo: open `demo/index.html` in a browser (self-contained, works offline).

## What It Does

Given a student profile (completed courses, current semester), the advisor answers:

| Question | How |
|---|---|
| Which courses am I eligible for? | Forward chaining over the transitive prerequisite closure |
| What is recommended, in what order? | Rule cascade: semester fit → unlock value → core priority |
| Why can't I take course X? | Backward-chaining proof tree; FAIL leaves = missing prerequisites |
| What conflicts exist? | Circular prerequisites, broken completion records |
| Why this verdict? | Every output carries its rule trace in plain language |

## KRR Concepts Implemented

| Concept | Implementation |
|---|---|
| Knowledge Representation | Declarative KB (`data/`) separated from the inference engine |
| Ontology Engineering (OWL) | `ontology/university_ontology.owl` — 9 classes, 7 object properties, 6 data properties, restrictions, disjointness, property-chain axiom (opens in Protégé) |
| Knowledge Graph | RDF graph built with RDFLib: 371 asserted + 309 inferred triples |
| RDF/RDFS | Subclass, subproperty, and transitive-chain inference; SPARQL queries |
| Prolog Logical Rules | `reasoning/rules.pl` — `eligible/1`, `missing_prerequisite/2`, `ranked_recommendations/1`, conflict rules |
| Forward Chaining | Fixed-point derivation of the full advising picture with a proof trace |
| Backward Chaining | Goal-driven proof trees for single-course queries |
| Inference Engine | `reasoning/inference_engine.py` over both strategies |
| Explainable Reasoning | Rule traces rendered as plain-language justification for 100% of verdicts |

The Python engine, the browser demo engine, and SWI-Prolog all implement the same rules. **Cross-check: Python and SWI-Prolog 10.0.0 agree on the eligible set for all 5 sample scenarios**, and forward/backward chaining agree for every course × scenario (asserted in tests).

## Architecture

```
Streamlit UI / Demo Web  →  Advising Service  →  Inference Engine
                                                    ├─ Forward Chaining
                                                    ├─ Backward Chaining
                                                    └─ Prolog Bridge (optional)
Knowledge:  data/ (single source of truth)
              ├─→ OWL ontology (Protégé)
              ├─→ RDF graph (RDFLib + RDFS inference)
              └─→ Prolog facts (facts.pl) + rules (rules.pl)
```

One source of truth (`data/courses.csv`) generates all three knowledge views, so the ontology, graph, and Prolog facts can never drift apart. Full design: [`docs/01_problem_definition_scope_architecture.md`](docs/01_problem_definition_scope_architecture.md) · Ontology: [`docs/02_ontology_design.md`](docs/02_ontology_design.md) · Sample I/O: [`docs/03_sample_input_output.md`](docs/03_sample_input_output.md)

## Quick Start

Requires Python 3.12 (a dedicated environment is recommended):

```bash
conda create -n course-advisor python=3.12 -y
conda activate course-advisor
pip install -r requirements.txt

# Generate the knowledge views (OWL, RDF graph, Prolog facts)
python -m ontology.build_ontology
python -m knowledge_base.generate_facts
python -m src.knowledge_graph

# Run the Streamlit app
streamlit run frontend/app.py
```

Headless CLI:

```bash
python -m src.cli --scenario 2 --prove CS601
python -m src.cli --scenario 3 --report report.md
python -m src.cli --scenario 2 --prolog-check   # needs swipl on PATH
```

Standalone Prolog (SWI-Prolog):

```prolog
?- [reasoning/facts, reasoning/rules].
?- assertz(completed(cs101)), assertz(completed(mth101)),
   assertz(completed(cs201)), assertz(current_semester(3)),
   eligible(C).
C = cs102 ; C = mth201 ; C = cs202 ; C = mth301 ; C = cs302.
```

Tests (33 tests: eligibility, chaining agreement, conflicts, ontology/graph consistency, Prolog cross-check):

```bash
python -m pytest tests/ -q
```

Demo web rebuild:

```bash
python demo/build_demo.py   # writes demo/index.html (self-contained)
node demo/test_advisor.js   # browser-engine tests vs Python results
```

## Sample Result

Scenario 2 — Ali Raza, semester 4, semesters 1–3 complete:

```
#1 CS501 Artificial Intelligence — unlocks 10 later courses
#2 CS402 Theory of Automata     — unlocks 3
#3 CS303 Computer Networks
#4 CS401 Operating Systems
#5 CS403 Software Engineering
#6 CS503 Data Mining            — Elective; Core courses rank first
Suggested load: 18 credit hours

CS601 Deep Learning: BLOCKED — missing CS502 (direct), CS501 (transitive)
```

Full scenario reports: [`docs/sample_outputs/`](docs/sample_outputs/)

## Project Structure

```
smart-university-course-advisor/
├── data/               # Single source of truth: courses.csv (27 courses),
│                       # programs.json, sample_students.json (5 scenarios)
├── ontology/           # OWL builder + university_ontology.owl/.ttl
├── knowledge_base/     # KB loader/validation, Prolog fact generator, university.ttl
├── reasoning/          # rules.pl, facts.pl, forward/backward chaining,
│                       # inference engine, Prolog bridge
├── src/                # RDF graph, advisor service, explainer, validation,
│                       # report export, CLI
├── frontend/           # Streamlit app + dependency-graph view
├── demo/               # Browser demo engine (Node-tested) + build script + index.html
├── tests/              # 33 pytest tests
├── docs/               # Step 1 design, ontology design, sample I/O, reports
└── requirements.txt
```

## Honest Limitations

- The curriculum is **sample data** (27 courses) — swap `data/` to advise for a real curriculum; no code changes needed.
- Prerequisites are conjunctive; grades are not modeled (a minimum-grade rule is a documented extension point).
- "Conflict" means prerequisite conflict, not timetable clash. The system advises; it does not enroll students.
- Prolog integration is optional at runtime: without `swipl`, the Python engine (same rules) carries the full workload and the bridge reports its absence honestly.

---

Built step by step (problem → ontology → knowledge base → graph → Prolog rules → inference engine → integration → frontend → tests → docs). Creator: **Muhammad Adnan**.
