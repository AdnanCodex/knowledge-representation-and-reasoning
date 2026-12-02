# HU Curriculum Edition — Prepared and Verified

**Project:** Smart University Course Advisor (KRR-Based)
**Prepared:** 1 December 2026
**Status:** Ready to switch on the author's decision. The shipped sample curriculum and the dynamic v2 demo are untouched; nothing has been redeployed.

## Why

The shipped knowledge base uses a generic sample curriculum (CS101, CS502, …). It is correct and fully tested, but in a viva an examiner can ask "where did this curriculum come from?" The Hazara University edition answers that question with a citable source: the **HU BS (Artificial Intelligence) OBE curriculum document** (course list with codes, titles, credit hours, categories), retrieved 2026-12-01. Groundwork and source details: `docs/groundwork_hu_curriculum_tooling.md`.

Real codes also make the demo personal: **AI311 Knowledge Representation & Reasoning** — the author's own KRR course — is in the graph, and **AI322 Deep Learning** sits at the end of a 7-edge prerequisite chain with **11 transitive prerequisites**, the strongest backward-chaining demonstration case in either edition.

## What Was Prepared

| Artifact | Path |
|---|---|
| HU course data (27 courses) | `data/courses_hu.csv` |
| HU programs/departments | `data/programs_hu.json` |
| HU sample students (3) | `data/sample_students_hu.json` |
| HU ontology (471 triples) | `demo_hu/university_ontology_hu.owl` |
| HU RDF graph (560 triples) | `demo_hu/university_hu.ttl` |
| HU Prolog facts | `demo_hu/facts_hu.pl` |
| HU dynamic demo (v2 design, 53,303 bytes) | `demo_hu/index.html` |

Prerequisite honesty: only two links are official in the source document (CS311 ← Data Structures & Algorithms; AI210 ← Artificial Intelligence; CS100 = none). The remaining 26 links are labeled **Proposed** — standard academic dependencies consistent with the course contents — for the author to confirm or correct from his own semester experience before the switch is finalized.

## Verification (all measured 2026-12-01)

| Check | Sample edition (shipped) | HU edition (prepared) |
|---|---|---|
| Courses / prerequisite edges | 27 / 39 | 27 / 29 |
| KB validation | 0 problems | 0 problems, acyclic |
| Deepest demo case | CS601: 9 transitive prereqs | AI322: **11 transitive prereqs**, 7-edge chain |
| Ontology | 520 triples, 0 problems | 471 triples, 0 problems |
| RDF graph | 680 triples (309 inferred) | 560 triples (243 inferred), 108 transitive edges |
| Python vs SWI-Prolog ranked output | Agree (5/5 scenarios) | **Agree exactly**: AI210, AI311, CS302, SE301, CS311 |
| Browser engine vs Python | Agree (Node tests) | Agree (forward/backward, all courses) |
| Broken-record detection | Works | Works (AI312 record → 6 missing prerequisites named) |

HU mid-program scenario (semesters 1–4 complete, semester 5, interests Machine Learning + Knowledge Systems): eligible ranked **AI210 Programming for AI #1, AI311 Knowledge Representation & Reasoning #2**, CS302, SE301, CS311. AI322 Deep Learning is blocked with direct missing AI310 and transitive missing AI210, AI312 — earliest reachable semester 8.

## How the Switch Would Work (on approval)

1. Replace `data/courses.csv`, `data/programs.json`, `data/sample_students.json` with the `_hu` versions (sample versions kept as `*_sample` backups).
2. Regenerate the three knowledge views: `python -m ontology.build_ontology`, `python -m knowledge_base.generate_facts`, `python -m src.knowledge_graph`.
3. Update test expectations to HU codes and re-run the full suite (33 tests) + Prolog cross-check.
4. Rebuild the dynamic demo and the in-chat Space from the HU data.
5. Rebuild the project zip. **Deployment stays paused** until the demo design is finalized and a deployment option is selected, per the author's 2026-12-01 instruction.

Estimated effort: one working session; the reasoning code does not change at all — only data files and test expectations.

> Note (2026-12-01): this HU edition was prepared before the interests feature was removed from the shipped project; if the HU switch is chosen, the HU edition will be aligned to the interest-free rule set (semester fit, unlock value, core priority) as part of the switch.
