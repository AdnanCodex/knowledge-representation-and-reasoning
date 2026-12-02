"""OWL ontology builder (Step 2).

Generates `university_ontology.owl` (RDF/XML, opens directly in Protege) and
a Turtle copy from the single source of truth in `data/`. The ontology
contains:

- TBox: classes (Student, Course, CoreCourse, ElectiveCourse, AdvancedCourse,
  Department, Program, Subject), object properties (hasPrerequisite,
  requiresTransitive with an OWL property-chain axiom, belongsToDepartment,
  offeredInProgram, coversSubject, completedCourse, enrolledInProgram), data
  properties (courseCode, creditHours, recommendedSemester, ...), subclass
  axioms, a disjointness axiom (CoreCourse vs ElectiveCourse), and property
  restrictions on Course.
- ABox: one individual per department, program, subject, and course.

Run:  python -m ontology.build_ontology
"""

from __future__ import annotations

from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, XSD

from knowledge_base.kb_loader import load_courses, load_programs
from src.models import CourseRecord

UCA = Namespace("http://example.org/smart-university-course-advisor#")
ONTOLOGY_IRI = URIRef("http://example.org/smart-university-course-advisor")
HERE = Path(__file__).resolve().parent


def _slug(text: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in text).strip("_")


def _add_class(graph: Graph, name: str, label: str, comment: str,
               parent: URIRef | None = None) -> URIRef:
    cls = UCA[name]
    graph.add((cls, RDF.type, OWL.Class))
    graph.add((cls, RDFS.label, Literal(label, lang="en")))
    graph.add((cls, RDFS.comment, Literal(comment, lang="en")))
    if parent is not None:
        graph.add((cls, RDFS.subClassOf, parent))
    return cls


def _add_object_property(graph: Graph, name: str, label: str, comment: str,
                         domain: URIRef, range_: URIRef) -> URIRef:
    prop = UCA[name]
    graph.add((prop, RDF.type, OWL.ObjectProperty))
    graph.add((prop, RDFS.label, Literal(label, lang="en")))
    graph.add((prop, RDFS.comment, Literal(comment, lang="en")))
    graph.add((prop, RDFS.domain, domain))
    graph.add((prop, RDFS.range, range_))
    return prop


def _add_data_property(graph: Graph, name: str, label: str, comment: str,
                       domain: URIRef, range_: URIRef) -> URIRef:
    prop = UCA[name]
    graph.add((prop, RDF.type, OWL.DatatypeProperty))
    graph.add((prop, RDFS.label, Literal(label, lang="en")))
    graph.add((prop, RDFS.comment, Literal(comment, lang="en")))
    graph.add((prop, RDFS.domain, domain))
    graph.add((prop, RDFS.range, range_))
    return prop


def _restriction(graph: Graph, on_property: URIRef, kind: URIRef,
                 value: URIRef | Literal) -> BNode:
    node = BNode()
    graph.add((node, RDF.type, OWL.Restriction))
    graph.add((node, OWL.onProperty, on_property))
    graph.add((node, kind, value))
    return node


def build_ontology(courses: dict[str, CourseRecord], programs_data: dict) -> Graph:
    graph = Graph()
    graph.bind("uca", UCA)
    graph.bind("owl", OWL)
    graph.add((ONTOLOGY_IRI, RDF.type, OWL.Ontology))
    graph.add((ONTOLOGY_IRI, RDFS.label,
               Literal("Smart University Course Advisor Ontology", lang="en")))
    graph.add((ONTOLOGY_IRI, RDFS.comment, Literal(
        "Ontology for a KRR-based university course advisor: students, "
        "courses, prerequisites, programs, departments, and subjects. "
        "Author: Muhammad Adnan.", lang="en")))

    # ---------------- TBox: classes ----------------
    person = _add_class(graph, "Person", "Person", "A person in the university domain.")
    student = _add_class(graph, "Student", "Student",
                         "A student seeking course advice.", parent=person)
    course = _add_class(graph, "Course", "Course",
                        "A university course that a student may enroll in.")
    core = _add_class(graph, "CoreCourse", "Core Course",
                      "A compulsory course in a program.", parent=course)
    elective = _add_class(graph, "ElectiveCourse", "Elective Course",
                          "An optional course a student may choose.", parent=course)
    advanced = _add_class(graph, "AdvancedCourse", "Advanced Course",
                          "A course recommended for semester 5 or later. "
                          "RDFS inference classifies every AdvancedCourse "
                          "individual as a Course.", parent=course)
    graph.add((core, OWL.disjointWith, elective))
    department = _add_class(graph, "Department", "Department",
                            "An academic department offering courses.")
    program = _add_class(graph, "Program", "Program",
                         "A degree program such as BS Artificial Intelligence.")
    subject = _add_class(graph, "Subject", "Subject",
                         "A subject area a course covers, e.g. Machine Learning.")

    # ---------------- TBox: object properties ----------------
    has_prereq = _add_object_property(
        graph, "hasPrerequisite", "has prerequisite",
        "Direct prerequisite: the object course must be completed before "
        "the subject course.", course, course)
    requires_trans = _add_object_property(
        graph, "requiresTransitive", "requires (transitive)",
        "Transitive prerequisite closure, inferred by the property chain "
        "hasPrerequisite o hasPrerequisite -> requiresTransitive.",
        course, course)
    graph.add((requires_trans, RDF.type, OWL.TransitiveProperty))
    chain = BNode()
    Collection(graph, chain, [has_prereq, has_prereq])
    graph.add((requires_trans, OWL.propertyChainAxiom, chain))
    graph.add((has_prereq, RDFS.subPropertyOf, requires_trans))

    belongs = _add_object_property(
        graph, "belongsToDepartment", "belongs to department",
        "The department that offers the course.", course, department)
    offered = _add_object_property(
        graph, "offeredInProgram", "offered in program",
        "A degree program whose curriculum includes the course.",
        course, program)
    covers = _add_object_property(
        graph, "coversSubject", "covers subject",
        "A subject area taught by the course.", course, subject)
    completed = _add_object_property(
        graph, "completedCourse", "completed course",
        "A course the student has passed.", student, course)
    enrolled = _add_object_property(
        graph, "enrolledInProgram", "enrolled in program",
        "The degree program the student is enrolled in.", student, program)

    # ---------------- TBox: data properties ----------------
    code_p = _add_data_property(graph, "courseCode", "course code",
                                "Unique course code, e.g. CS502.", course, XSD.string)
    title_p = _add_data_property(graph, "courseTitle", "course title",
                                 "Full course title.", course, XSD.string)
    credits_p = _add_data_property(graph, "creditHours", "credit hours",
                                   "Credit hours carried by the course.",
                                   course, XSD.integer)
    semester_p = _add_data_property(
        graph, "recommendedSemester", "recommended semester",
        "Semester (1-8) in which the course is normally taken.",
        course, XSD.integer)
    _add_data_property(graph, "studentId", "student ID",
                       "University registration ID of the student.",
                       student, XSD.string)
    _add_data_property(graph, "currentSemester", "current semester",
                       "Semester the student is currently in (1-8).",
                       student, XSD.integer)

    # ---------------- TBox: restrictions on Course ----------------
    graph.add((course, RDFS.subClassOf,
               _restriction(graph, belongs, OWL.someValuesFrom, department)))
    graph.add((course, RDFS.subClassOf,
               _restriction(graph, has_prereq, OWL.allValuesFrom, course)))
    graph.add((course, RDFS.subClassOf,
               _restriction(graph, credits_p, OWL.cardinality,
                            Literal(1, datatype=XSD.nonNegativeInteger))))
    graph.add((course, RDFS.subClassOf,
               _restriction(graph, semester_p, OWL.cardinality,
                            Literal(1, datatype=XSD.nonNegativeInteger))))
    graph.add((student, RDFS.subClassOf,
               _restriction(graph, enrolled, OWL.someValuesFrom, program)))

    # ---------------- ABox: individuals ----------------
    dept_nodes: dict[str, URIRef] = {}
    for dept in programs_data["departments"]:
        node = UCA[f"dept_{_slug(dept['name'])}"]
        graph.add((node, RDF.type, department))
        graph.add((node, RDFS.label, Literal(dept["name"], lang="en")))
        dept_nodes[dept["name"]] = node

    program_nodes: dict[str, URIRef] = {}
    for prog in programs_data["programs"]:
        node = UCA[f"program_{prog['code']}"]
        graph.add((node, RDF.type, program))
        graph.add((node, RDFS.label, Literal(prog["name"], lang="en")))
        program_nodes[prog["name"]] = node

    subject_nodes: dict[str, URIRef] = {}

    def subject_node(name: str) -> URIRef:
        if name not in subject_nodes:
            node = UCA[f"subject_{_slug(name)}"]
            graph.add((node, RDF.type, subject))
            graph.add((node, RDFS.label, Literal(name, lang="en")))
            subject_nodes[name] = node
        return subject_nodes[name]

    course_nodes: dict[str, URIRef] = {}
    for record in courses.values():
        node = UCA[f"course_{record.code}"]
        course_nodes[record.code] = node
        graph.add((node, RDF.type, core if record.category == "Core" else elective))
        if record.recommended_semester >= 5:
            graph.add((node, RDF.type, advanced))
        graph.add((node, RDFS.label, Literal(record.label, lang="en")))
        graph.add((node, code_p, Literal(record.code)))
        graph.add((node, title_p, Literal(record.title)))
        graph.add((node, credits_p, Literal(record.credit_hours, datatype=XSD.integer)))
        graph.add((node, semester_p,
                   Literal(record.recommended_semester, datatype=XSD.integer)))
        graph.add((node, belongs, dept_nodes[record.department]))
        for prog_name in record.programs:
            graph.add((node, offered, program_nodes[prog_name]))
        for subj in record.subjects:
            graph.add((node, covers, subject_node(subj)))

    for record in courses.values():
        for prereq in record.prerequisites:
            graph.add((course_nodes[record.code], has_prereq,
                       course_nodes[prereq]))

    return graph


def validate_ontology(graph: Graph) -> list[str]:
    """Lightweight consistency checks (full DL reasoning is done in Protege)."""
    problems: list[str] = []
    courses = set(graph.subjects(RDF.type, UCA.CoreCourse)) | set(
        graph.subjects(RDF.type, UCA.ElectiveCourse))
    if not courses:
        problems.append("Ontology contains no course individuals")
    for node in courses:
        if not list(graph.objects(node, UCA.belongsToDepartment)):
            problems.append(f"{node} has no department (violates restriction)")
        if len(list(graph.objects(node, UCA.creditHours))) != 1:
            problems.append(f"{node} must have exactly one creditHours value")
        if (node, UCA.hasPrerequisite, node) in graph:
            problems.append(f"{node} is its own prerequisite")
    return problems


def main() -> None:
    courses = load_courses()
    programs_data = load_programs()
    graph = build_ontology(courses, programs_data)
    problems = validate_ontology(graph)
    owl_path = HERE / "university_ontology.owl"
    ttl_path = HERE / "university_ontology.ttl"
    graph.serialize(destination=str(owl_path), format="xml")
    graph.serialize(destination=str(ttl_path), format="turtle")
    n_classes = len(set(graph.subjects(RDF.type, OWL.Class)))
    n_obj = len(set(graph.subjects(RDF.type, OWL.ObjectProperty)))
    n_data = len(set(graph.subjects(RDF.type, OWL.DatatypeProperty)))
    n_courses = len(set(graph.subjects(RDF.type, UCA.CoreCourse))) + len(
        set(graph.subjects(RDF.type, UCA.ElectiveCourse)))
    print(f"Ontology written: {owl_path} ({len(graph)} triples)")
    print(f"  classes={n_classes} object_properties={n_obj} "
          f"data_properties={n_data} course_individuals={n_courses}")
    if problems:
        print("VALIDATION PROBLEMS:")
        for problem in problems:
            print(f"  - {problem}")
        raise SystemExit(1)
    print("  validation: OK (no problems)")


if __name__ == "__main__":
    main()
