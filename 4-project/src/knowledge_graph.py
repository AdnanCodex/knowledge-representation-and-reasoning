"""RDF knowledge graph with RDFS inference (Step 4).

Builds the university knowledge graph from `data/` with RDFLib, materializes
RDFS/OWL-style inferences, and answers structural questions with SPARQL:

- Subclass inference: every AdvancedCourse / CoreCourse / ElectiveCourse
  individual is inferred to be a Course.
- Subproperty inference: every hasPrerequisite triple also yields a
  requiresTransitive triple.
- Property-chain inference: requiresTransitive is closed transitively
  (hasPrerequisite o hasPrerequisite -> requiresTransitive).
- Inverse materialization: unlocks triples (the reverse of
  requiresTransitive) are added for graph display and unlock-value queries.

Inferred triples are counted and reported separately from asserted triples,
so the inference contribution is measurable (Step 9 checks it).
"""

from __future__ import annotations

from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL, XSD

from knowledge_base.kb_loader import load_courses, load_programs
from src.models import CourseRecord, StudentProfile

UCA = Namespace("http://example.org/smart-university-course-advisor#")
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _slug(text: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in text).strip("_")


def course_uri(code: str) -> URIRef:
    return UCA[f"course_{code}"]


def build_graph(courses: dict[str, CourseRecord], programs_data: dict) -> Graph:
    """Asserted triples only (TBox essentials + ABox). Inference is separate."""
    graph = Graph()
    graph.bind("uca", UCA)

    # TBox essentials needed for RDFS inference
    for sub in ("CoreCourse", "ElectiveCourse", "AdvancedCourse"):
        graph.add((UCA[sub], RDFS.subClassOf, UCA.Course))
    graph.add((UCA.Student, RDFS.subClassOf, UCA.Person))
    graph.add((UCA.hasPrerequisite, RDFS.subPropertyOf, UCA.requiresTransitive))

    dept_nodes = {}
    for dept in programs_data["departments"]:
        node = UCA[f"dept_{_slug(dept['name'])}"]
        graph.add((node, RDF.type, UCA.Department))
        graph.add((node, RDFS.label, Literal(dept["name"])))
        dept_nodes[dept["name"]] = node

    program_nodes = {}
    for prog in programs_data["programs"]:
        node = UCA[f"program_{prog['code']}"]
        graph.add((node, RDF.type, UCA.Program))
        graph.add((node, RDFS.label, Literal(prog["name"])))
        program_nodes[prog["name"]] = node

    subject_nodes = {}

    def subject_node(name: str) -> URIRef:
        if name not in subject_nodes:
            node = UCA[f"subject_{_slug(name)}"]
            graph.add((node, RDF.type, UCA.Subject))
            graph.add((node, RDFS.label, Literal(name)))
            subject_nodes[name] = node
        return subject_nodes[name]

    for record in courses.values():
        node = course_uri(record.code)
        graph.add((node, RDF.type,
                   UCA.CoreCourse if record.category == "Core" else UCA.ElectiveCourse))
        if record.recommended_semester >= 5:
            graph.add((node, RDF.type, UCA.AdvancedCourse))
        graph.add((node, RDFS.label, Literal(record.label)))
        graph.add((node, UCA.courseCode, Literal(record.code)))
        graph.add((node, UCA.creditHours,
                   Literal(record.credit_hours, datatype=XSD.integer)))
        graph.add((node, UCA.recommendedSemester,
                   Literal(record.recommended_semester, datatype=XSD.integer)))
        graph.add((node, UCA.belongsToDepartment, dept_nodes[record.department]))
        for prog_name in record.programs:
            graph.add((node, UCA.offeredInProgram, program_nodes[prog_name]))
        for subj in record.subjects:
            graph.add((node, UCA.coversSubject, subject_node(subj)))
        for prereq in record.prerequisites:
            graph.add((node, UCA.hasPrerequisite, course_uri(prereq)))
    return graph


def add_student(graph: Graph, profile: StudentProfile) -> URIRef:
    node = UCA[f"student_{_slug(profile.student_id)}"]
    graph.add((node, RDF.type, UCA.Student))
    graph.add((node, RDFS.label, Literal(profile.name)))
    graph.add((node, UCA.studentId, Literal(profile.student_id)))
    graph.add((node, UCA.currentSemester,
               Literal(profile.current_semester, datatype=XSD.integer)))
    for code in profile.completed_courses:
        graph.add((node, UCA.completedCourse, course_uri(code)))
    return node


def materialize_inferences(graph: Graph) -> int:
    """Apply RDFS/property-chain rules to a fixed point. Returns #inferred."""
    before = len(graph)
    changed = True
    while changed:
        changed = False
        # Subclass propagation: x type C, C subClassOf D  =>  x type D
        for sub, sup in list(graph.subject_objects(RDFS.subClassOf)):
            for instance in list(graph.subjects(RDF.type, sub)):
                if (instance, RDF.type, sup) not in graph:
                    graph.add((instance, RDF.type, sup))
                    changed = True
        # Subproperty propagation
        for sub, sup in list(graph.subject_objects(RDFS.subPropertyOf)):
            for s, o in list(graph.subject_objects(sub)):
                if (s, sup, o) not in graph:
                    graph.add((s, sup, o))
                    changed = True
        # Transitive closure of requiresTransitive (property chain)
        pairs = list(graph.subject_objects(UCA.requiresTransitive))
        by_subject: dict[URIRef, set[URIRef]] = {}
        for s, o in pairs:
            by_subject.setdefault(s, set()).add(o)  # type: ignore[arg-type]
        for s, mids in by_subject.items():
            for mid in mids:
                for o in by_subject.get(mid, set()):
                    if (s, UCA.requiresTransitive, o) not in graph:
                        graph.add((s, UCA.requiresTransitive, o))
                        changed = True
    # Inverse materialization: unlocks = inverse(requiresTransitive)
    for s, o in list(graph.subject_objects(UCA.requiresTransitive)):
        graph.add((o, UCA.unlocks, s))
    return len(graph) - before


# ---------------------------------------------------------------------------
# SPARQL queries
# ---------------------------------------------------------------------------

_PREFIX = "PREFIX uca: <http://example.org/smart-university-course-advisor#>\n"


def courses_in_program(graph: Graph, program_name: str) -> list[str]:
    query = _PREFIX + """
    SELECT ?code WHERE {
      ?course a uca:Course ; uca:courseCode ?code ;
              uca:offeredInProgram ?program .
      ?program <http://www.w3.org/2000/01/rdf-schema#label> ?name .
      FILTER(?name = ?pname)
    } ORDER BY ?code
    """
    rows = graph.query(query, initBindings={"pname": Literal(program_name)})
    return [str(row.code) for row in rows]


def direct_prerequisites(graph: Graph, code: str) -> list[str]:
    query = _PREFIX + """
    SELECT ?pcode WHERE {
      ?course uca:courseCode ?code ; uca:hasPrerequisite ?pre .
      ?pre uca:courseCode ?pcode .
    } ORDER BY ?pcode
    """
    rows = graph.query(query, initBindings={"code": Literal(code)})
    return [str(row.pcode) for row in rows]


def transitive_prerequisites(graph: Graph, code: str) -> list[str]:
    """Uses inferred requiresTransitive triples; call materialize first."""
    query = _PREFIX + """
    SELECT ?pcode WHERE {
      ?course uca:courseCode ?code ; uca:requiresTransitive ?pre .
      ?pre uca:courseCode ?pcode .
    } ORDER BY ?pcode
    """
    rows = graph.query(query, initBindings={"code": Literal(code)})
    return [str(row.pcode) for row in rows]


def courses_by_subject(graph: Graph, subject_name: str) -> list[str]:
    query = _PREFIX + """
    SELECT ?code WHERE {
      ?course uca:courseCode ?code ; uca:coversSubject ?subject .
      ?subject <http://www.w3.org/2000/01/rdf-schema#label> ?sname .
      FILTER(?sname = ?name)
    } ORDER BY ?code
    """
    rows = graph.query(query, initBindings={"name": Literal(subject_name)})
    return [str(row.code) for row in rows]


def graph_stats(graph: Graph) -> dict:
    return {
        "triples": len(graph),
        "courses": len(set(graph.subjects(RDF.type, UCA.Course))),
        "advanced_courses": len(set(graph.subjects(RDF.type, UCA.AdvancedCourse))),
        "subjects": len(set(graph.subjects(RDF.type, UCA.Subject))),
        "direct_prerequisite_edges": len(
            list(graph.subject_objects(UCA.hasPrerequisite))),
        "transitive_requirement_edges": len(
            list(graph.subject_objects(UCA.requiresTransitive))),
    }


def main() -> None:
    courses = load_courses()
    programs_data = load_programs()
    graph = build_graph(courses, programs_data)
    asserted = len(graph)
    inferred = materialize_inferences(graph)
    out = PROJECT_ROOT / "knowledge_base" / "university.ttl"
    graph.serialize(destination=str(out), format="turtle")
    stats = graph_stats(graph)
    print(f"Knowledge graph written: {out}")
    print(f"  asserted triples={asserted} inferred triples={inferred} "
          f"total={stats['triples']}")
    print(f"  courses={stats['courses']} subjects={stats['subjects']} "
          f"direct_edges={stats['direct_prerequisite_edges']} "
          f"transitive_edges={stats['transitive_requirement_edges']}")
    print(f"  CS801 transitive prerequisites: "
          f"{transitive_prerequisites(graph, 'CS801')}")


if __name__ == "__main__":
    main()
