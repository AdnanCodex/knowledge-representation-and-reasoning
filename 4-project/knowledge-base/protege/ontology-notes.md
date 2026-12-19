# Ontology Notes

`coursecompass.owl` is an OWL 2 ontology that opens directly in Protégé.

- **Classes:** `Course`, `Student`, `CoreCourse`, `ElectiveCourse`
- **Object properties:** `hasPrerequisite` (transitive — the reasoner infers the full prerequisite chain), `completed`, `eligibleFor`
- **Data properties:** `courseCode`, `creditHours`, `recommendedSemester`, `category`
- **Individuals:** all 27 courses with 39 direct `hasPrerequisite` links, identical to the Prolog facts and the database seed.

Because `hasPrerequisite` is declared transitive, a reasoner (HermiT/Pellet) infers, for example, that CS701 requires CS101 even though only the direct link CS701 → CS601 is asserted. This is the same transitive closure the app computes as rule R1.
