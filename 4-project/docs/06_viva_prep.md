# Viva Preparation — Smart University Course Advisor (KRR-Based)

**Author:** Muhammad Adnan · BS Artificial Intelligence, Hazara University
All numbers below are measured from the actual build (1 December 2026). Answer from these, not from memory of the design.

## 2-Minute Pitch

"This project is a Smart University Course Advisor built purely with Knowledge Representation and Reasoning — no machine learning. The knowledge base holds 27 courses with 39 prerequisite links. From one source of truth I generate three knowledge views: an OWL ontology with 9 classes and a property-chain axiom, an RDF knowledge graph with 680 triples of which 309 are inferred, and SWI-Prolog facts and rules. The inference engine runs forward chaining to compute the full advising picture — eligible courses, blocked courses, missing prerequisites, conflicts — and backward chaining to prove a single goal like eligible(CS601) with a proof tree. Every recommendation carries its rule trace, so the system explains itself. Python and SWI-Prolog agree on all five test scenarios, and 32 automated tests pass."

## Likely Questions

**Q1. Why KRR and not machine learning?**
Eligibility is a logical consequence of prerequisites, not a statistical pattern. A rule either proves eligibility or names the exact missing prerequisite. ML would need training data, could not guarantee prerequisite correctness, and could not produce a proof. KRR gives correctness, explainability, and zero training data.

**Q2. What is the difference between forward and backward chaining here?**
Forward chaining starts from facts (completed courses) and derives everything: transitive requirements, eligibility, missing sets, conflicts, ranking — one fixed-point run produces the whole advising picture, with 149–322 rule firings per scenario. Backward chaining starts from a goal — eligible(CS601) — and recursively proves its prerequisites; failed leaves are exactly the missing courses. Tests assert both strategies agree for every course × scenario.

**Q3. How does the transitive prerequisite closure work?**
39 direct edges expand to 141 transitive requirement edges. In RDF this is the property-chain axiom `hasPrerequisite ∘ hasPrerequisite ⊑ requiresTransitively`; in Prolog it is the recursive `requires_transitively/2` clause; in Python it is a graph reachability computation. All three produce the same 141 edges.

**Q4. What does your ontology contain?**
9 classes (Course, CoreCourse, ElectiveCourse, AdvancedCourse, Department, Program, Subject, Student, Semester), 7 object properties, 6 data properties, subclass and disjointness axioms, cardinality restrictions, and the transitive property chain. 520 triples, validation 0 problems. It opens in Protégé.

**Q5. How do you detect prerequisite conflicts?**
Two types: (1) circular prerequisites — detected by cycle search at load time; (2) broken completion records — a course marked completed while its own prerequisites are missing, e.g. Bilal's CS502 with 5 missing prerequisites. A course whose chain outlasts the program (e.g. Fatima's CS701, earliest semester 13) is reported as blocked with its earliest reachable semester, not as a conflict.

**Q6. A student completed CS502 without its prerequisites. Can they take CS601?**
No — and this is a deliberate design decision. A completed course counts only when its own prerequisites are also completed, so a broken record cannot manufacture downstream eligibility. CS601 stays blocked, the conflict is reported, and the proof tree shows the broken branch explicitly.

**Q7. How are recommendations ranked without ML?**
A rule cascade: semester appropriateness first (R4), then unlock value — how many later courses the course opens (R5) — then core priority, compulsory courses before electives at equal unlock value (R6), with course-code order as the deterministic tie-break (R8). Example: CS501 ranks #1 for Ali because it is semester-appropriate and unlocks 10 later courses, the highest unlock value in his eligible set.

**Q8. Why three implementations (Python, Prolog, browser)?**
One source of truth (`data/`) generates all views, so they cannot drift. Prolog is the declarative specification; Python mirrors the same Horn clauses for the app; the browser engine mirrors them for the demo. Cross-checking Python against real SWI-Prolog 10.0.0 (5/5 scenarios agree) proves the mirror is faithful.

**Q9. What is the role of RDF/RDFS inference?**
371 asserted triples become 680 after inference: subclass expansion (a semester-5+ course is inferred an AdvancedCourse — 14 such courses), subproperty and property-chain materialisation. SPARQL queries over the inferred graph answer competency questions like "which courses require CS501 transitively?" — 10 courses.

**Q10. How is explainability implemented?**
Every verdict stores its rule trace: which rules fired, with which facts. The explainer renders the trace as plain language ("CS501 is eligible because CS301 and MTH301 are completed (R3); it unlocks 10 further courses (R8)…"). Tests assert 100% of verdicts carry at least one reason.

**Q11. What are the limitations?**
The curriculum is sample data (27 courses) — swap `data/` for a real curriculum with no code change. Prerequisites are conjunctive; grades are not modelled. "Conflict" means prerequisite conflict, not timetable clash. The system advises; it does not enrol students.

**Q12. How would you extend it?**
Minimum-grade prerequisites (a data property + one rule), co-requisites, timetable-aware scheduling as a constraint layer, and a real curriculum import (the HU edition is already prepared and verified: 27 courses, ontology 471 triples, Python/Prolog agreement).

## Demo Walkthrough Order (viva)

1. Load Ali Raza → show Eligible 6 / Blocked 12, #1 CS501 (unlocks 10), #2 CS402 with reasons.
2. Query "Can I take CS601?" → NO verdict, proof tree FAILs on CS502/CS501.
3. Load Bilal Ahmed → broken-record conflict appears; CS601 still blocked.
4. Build Graph: add a node (CS804, prerequisites CS801+CS803) → graph extends; try a cycle link (CS101 ← CS801) → rejected with explanation.
5. Show RDF triples for CS601 (inferred lines marked) and the KB stats (141 transitive, 102 inferred).
