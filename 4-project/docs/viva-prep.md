# Viva Prep — CourseCompass

**What is it?** A Smart University Course Advisor that answers "Can I take
this course?" by logical inference over a prerequisite knowledge base —
every answer ships with its proof. No machine learning.

**Knowledge representation, three ways:** the same facts and rules exist
as First Order Logic (`knowledge-base/fol/`), Prolog
(`knowledge-base/prolog/`), and an OWL ontology for Protégé
(`knowledge-base/protege/`). The executable engine
(`reasoning-engine/`) mirrors rules R1–R8 in JavaScript.

**Key inference:** transitive prerequisite closure (R1). Eligibility (R3)
is negation as failure over missing prerequisites (R2). Recommendations
(R8) rank by semester fit, unlock value, and core priority. Broken
records (R7) are detected and warned about, never silently trusted.

**Data:** 27 courses, 39 prerequisite links, 5 sample students —
identical in Prolog, OWL, SQL seed, and the app's IndexedDB store.

**Demo flow:** pick Ali Raza → Query "Can I take this course?" → CS501 =
YES with proof; CS502 = NOT YET, missing CS501; Recommend ranks CS501 #1.
