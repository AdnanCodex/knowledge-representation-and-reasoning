# Groundwork: Hazara University Curriculum Grounding + Tooling Verification

**Project:** Smart University Course Advisor (KRR-Based)
**Prepared:** 1 December 2026 (after Step 1, before Step 2 approval)
**Status:** Groundwork only. This document does not start Step 2 or Step 3. It prepares verified inputs so both steps can begin immediately once Step 1 is approved.

---

## 1. Why This Groundwork Exists

Step 1 used illustrative course codes (CS-101, CS-301, CS-401) in its sample input/output preview. Invented codes are acceptable for a preview, but a knowledge base built on invented courses is weak in a viva: an examiner can ask "where did this curriculum come from?" and there is no answer.

The fix is to ground the Step 3 knowledge base in a real, citable curriculum: the **BS (Artificial Intelligence) program of Hazara University, Mansehra** — the author's own program (4 years, 8 semesters, approximately 133 credit hours, Department of Computer Science and Information Technology).

## 2. Verified Source: Hazara University BS(AI) Course List

Source: Hazara University BS(AI) OBE curriculum document (program vision, PEOs, and the full course list with codes, titles, credit hours, and categories), retrieved 2026-12-01.

The document lists 40 courses. The computing and AI core relevant to this project:

| Code | Course Title | Credits | Category |
|---|---|---|---|
| CS100 | Programming Fundamentals | 3+1 | Computing Core |
| CS102 | Object Oriented Programming | 3+1 | Computing Core |
| CS200 | Data Structure and Algorithms | 3+1 | Computing Core |
| CS201 | Discrete Structures | 3 | Computing Core |
| CS202 | Operating System | 3+1 | Computing Core |
| SE300 | Database Systems | 3+1 | Computing Core |
| SE301 | Software Engineering | 3 | Computing Core |
| CS302 | Computer Networks | 2+1 | Computing Core |
| CS402 | Information Security | 3 | Computing Core |
| CS400 | FYP-I | 3 | Computing Core |
| CS401 | FYP-II | 3 | Computing Core |
| MTH101 | Mathematics (Calculus) | 3 | Maths & Science Foundation |
| STAT202 | Probability & Statistics | 3 | Maths & Science Foundation |
| MTH210 | Linear Algebra | 3 | Maths & Science Foundation |
| MTH202 | Differential Equation | 3 | Maths & Science Foundation |
| CS312 | Artificial Intelligence | 3+1 | Computer Science Core |
| CS211 | Digital Logic Design | 3+1 | Computer Science Core |
| CS311 | Analysis of Algorithms | 3 | Computer Science Core |
| CS210 | Computer Organization & Assembly Language | 3+1 | Computer Science Core |
| CS410 | Parallel & Distributed Computing | 2+1 | Computer Science Core |
| AI210 | Programming for Artificial Intelligence | 2+1 | AI Core |
| AI310 | Artificial Neural Networks | 2+1 | AI Core |
| AI311 | Knowledge Representation & Reasoning | 3 | AI Core |
| AI312 | Machine Learning | 2+1 | AI Core |
| AI313 | Computer Vision | 2+1 | AI Core |
| AI314 | Natural Language Processing | 3 | AI Core |
| CS220 | Cloud Computing | 3 | Elective |
| CS322 | Digital Image Processing | 3+1 | Elective |
| AI322 | Deep Learning | 3 | Elective |
| AI325 | Knowledge Based Systems | 3 | Elective |

General-education and university-elective courses (English 1–3, Islamic Studies, Sociology, Psychology, Principles of Management, Basic Economics, Professional Practices) are also in the source list and can be added to the knowledge base if a larger KB is wanted; they carry no prerequisite chains and add little reasoning value, so the draft selection below focuses on courses with dependency structure.

**Officially stated prerequisites in the source document** (most course entries do not state prerequisites; only these were found):

- CS100 Programming Fundamentals — Prerequisites: **None**
- CS311 Analysis of Algorithms — Prerequisites: **Data Structures & Algorithms**
- AI210 Programming for AI — Prerequisites: **Artificial Intelligence**

All other prerequisite links in Section 3 are therefore labeled **Proposed**: standard academic dependencies, consistent with the course contents in the same document (for example, AI210's stated purpose is to prepare students for Machine Learning, ANN/Deep Learning, and NLP). Each proposed link must be confirmed or corrected at Step 3 review — ideally against the author's own semester experience.

## 3. Draft Knowledge-Base Selection for Step 3 (27 Courses)

Selection principle: every course that participates in a prerequisite chain, so that forward chaining, backward chaining, transitive prerequisites, unlock-value ranking, and conflict detection all have real structure to work on. Credit hours below are total credits (theory + lab combined where the source splits them).

| Code | Title | Credits | Rec. Sem | Prerequisites | Source |
|---|---|---|---|---|---|
| CS100 | Programming Fundamentals | 4 | 1 | — | Official (None) |
| MTH101 | Calculus | 3 | 1 | — | Proposed |
| CS102 | Object Oriented Programming | 4 | 2 | CS100 | Proposed |
| CS201 | Discrete Structures | 3 | 2 | — | Proposed |
| MTH210 | Linear Algebra | 3 | 2 | MTH101 | Proposed |
| CS200 | Data Structures & Algorithms | 4 | 3 | CS102 | Proposed |
| CS211 | Digital Logic Design | 4 | 3 | — | Proposed |
| STAT202 | Probability & Statistics | 3 | 3 | MTH101 | Proposed |
| CS210 | Computer Organization & Assembly Language | 4 | 4 | CS211 | Proposed |
| CS202 | Operating Systems | 4 | 4 | CS200 | Proposed |
| SE300 | Database Systems | 4 | 4 | CS200 | Proposed |
| CS312 | Artificial Intelligence | 4 | 4 | CS200, CS201 | Proposed |
| CS311 | Analysis of Algorithms | 3 | 5 | CS200 | **Official** |
| AI210 | Programming for AI | 3 | 5 | CS312 | **Official** |
| SE301 | Software Engineering | 3 | 5 | CS102 | Proposed |
| CS302 | Computer Networks | 3 | 5 | CS202 | Proposed |
| AI312 | Machine Learning | 3 | 6 | AI210, STAT202, MTH210 | Proposed |
| AI311 | Knowledge Representation & Reasoning | 3 | 6 | CS312, CS201 | Proposed |
| AI310 | Artificial Neural Networks | 3 | 6 | AI312 | Proposed |
| CS402 | Information Security | 3 | 6 | CS302 | Proposed |
| AI322 | Deep Learning | 3 | 7 | AI310 | Proposed |
| AI314 | Natural Language Processing | 3 | 7 | AI312 | Proposed |
| AI313 | Computer Vision | 3 | 7 | AI312, MTH210 | Proposed |
| AI325 | Knowledge Based Systems | 3 | 7 | AI311 | Proposed |
| CS410 | Parallel & Distributed Computing | 3 | 7 | CS202, CS302 | Proposed |
| CS400 | FYP-I | 3 | 7 | SE301 | Proposed |
| CS401 | FYP-II | 3 | 8 | CS400 | Proposed |

**Verified graph properties of this draft** (computed 2026-12-01, transitive closure over the table above):

- 27 courses, 29 prerequisite edges
- **Acyclic** — no course (transitively) requires itself, so the draft contains no circular-prerequisite defect
- Longest chain: **7 edges** — CS100 → CS102 → CS200 → CS312 → AI210 → AI312 → AI310 → AI322 (Deep Learning). AI322 has **11 transitive prerequisites**, which makes it an ideal backward-chaining demonstration case
- Highest unlock values (courses that open the most future courses): CS100 unlocks 20, CS102 unlocks 19, CS200 unlocks 15, CS201 unlocks 9, CS312 unlocks 8. These feed ranking rule 3 in Step 5 directly

**Proposed interest/subject taxonomy** (for FR-05 interest matching; each course maps to 1–3 subjects at Step 3): Programming, Mathematics, Algorithms, Systems, Databases, Software Engineering, Artificial Intelligence, Machine Learning, Deep Learning, Natural Language Processing, Computer Vision, Security, Knowledge Systems.

**One design note for Step 3 review:** FYP-I eligibility in real universities usually also requires a minimum completed credit-hour threshold, not only SE301. The Step 1 architecture already supports this as an additional rule form; whether to include it is a Step 3 decision.

## 4. Tooling Verification (Step 2/4 Readiness)

Verified in the build environment on 2026-12-01:

| Check | Result |
|---|---|
| SWI-Prolog (`swipl`) | **Absent** — confirms the Step 1 decision (D3): Python engine mirrors the Prolog rules; Prolog bridge optional |
| RDFLib install + OWL round-trip | **Passed** — RDFLib 7.6.0 in a clean Python 3.12 venv: built a test graph (OWL class, subclass, instance, prerequisite property, credit-hours literal), serialized to OWL/XML, parsed it back (5 triples intact), and ran a SPARQL query returning the expected course. The Step 2 → Step 4 toolchain (generate OWL, parse with RDFLib, query with SPARQL) works end to end |
| System `pip install` | Blocked by PEP 668 (externally-managed environment) in this Linux VM — expected; a venv or conda env avoids it. On the author's Windows laptop, the conda env below is the correct route |

**Ready-to-run setup for the author's laptop** (run once, before Step 2):

```powershell
conda create -n course-advisor python=3.12 -y
conda activate course-advisor
pip install rdflib streamlit
python -c "import rdflib; print(rdflib.__version__)"
```

Expected output: a version number (7.x). SWI-Prolog, if wanted for Step 5/7, installs separately from swi-prolog.org; the project runs without it.

## 5. Draft Competency Questions for Step 2 (Groundwork)

Competency questions are the standard ontology-engineering device for fixing scope: the ontology is correct if it can answer these. Draft set, to be finalized at Step 2:

1. Which courses does a given program contain, grouped by category (Computing Core, AI Core, Elective)?
2. What are the direct prerequisites of a course? Its transitive prerequisites?
3. Which courses belong to a given subject (e.g., Machine Learning)?
4. Which courses are offered/recommended in a given semester?
5. What is the credit-hour load of a set of courses?
6. Which courses does completing course X unlock (directly and transitively)?
7. Is a course a core course or an elective? (Tests subclass inference: `AICoreCourse ⊑ Course`.)
8. Which department offers a course, and which programs include it?

Questions 2, 6, and 7 deliberately exercise RDFS/OWL inference (transitive property, subclass reasoning), so the ontology demonstrates reasoning rather than only storage.

## 6. Decisions This Groundwork Puts to the Author

1. **Ground the KB in the real HU BS(AI) curriculum** (27-course draft above) instead of invented courses? Recommendation: yes — real codes, real credit hours, citable source, and the author can validate proposed prerequisites from his own experience.
2. **Update the Step 1 sample preview** to real codes (e.g., AI312 Machine Learning, AI322 Deep Learning) once the KB is grounded? Recommendation: yes, as a small Step 1 erratum at Step 3, so the documentation never shows codes the KB does not contain.

---

*Sources: Hazara University BS(AI) OBE curriculum document (course list, categories, stated prerequisites), retrieved 2026-12-01; Hazara University BS AI program page (4 years / 8 semesters / ~133 credit hours). Draft prerequisite links marked "Proposed" are the preparer's academic-dependency proposals, not source claims, and are labeled as such everywhere they appear.*
