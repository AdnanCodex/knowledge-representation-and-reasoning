"""End-to-end scenario, ontology, graph, and cross-view consistency tests."""

from pathlib import Path

from rdflib import Graph, RDF

from knowledge_base.kb_loader import load_courses, load_programs, load_sample_students
from ontology.build_ontology import UCA, build_ontology, validate_ontology
from reasoning import prolog_bridge
from src import knowledge_graph as kg
from src.advisor import Advisor
from src.report import build_report

COURSES = load_courses()
PROGRAMS = load_programs()
STUDENTS = load_sample_students()
ADVISOR = Advisor(COURSES)
ROOT = Path(__file__).resolve().parents[1]


def test_all_scenarios_run_and_partition_courses():
    for student in STUDENTS:
        result = ADVISOR.advise(student)
        total = (len(result.eligible) + len(result.blocked)
                 + len(result.completed))
        assert total == len(COURSES)
        assert len(result.completed) == len(set(student.completed_courses))


def test_report_contains_all_sections():
    report = build_report(ADVISOR.advise(STUDENTS[1]))
    for heading in ("Recommended Courses", "Suggested Next-Semester Load",
                    "Not Eligible", "Prerequisite Conflicts",
                    "Completed Courses", "Reasoning Trace"):
        assert heading in report
    assert "CS503" in report and "CS601" in report


def test_ontology_builds_and_validates():
    graph = build_ontology(COURSES, PROGRAMS)
    assert validate_ontology(graph) == []
    course_individuals = (
        set(graph.subjects(RDF.type, UCA.CoreCourse))
        | set(graph.subjects(RDF.type, UCA.ElectiveCourse)))
    assert len(course_individuals) == len(COURSES)


def test_owl_file_round_trips():
    graph = Graph()
    graph.parse(ROOT / "ontology" / "university_ontology.owl", format="xml")
    assert len(graph) > 400
    assert len(set(graph.subjects(RDF.type, UCA.CoreCourse))) == 18


def test_knowledge_graph_inference_and_sparql():
    graph = kg.build_graph(COURSES, PROGRAMS)
    asserted = len(graph)
    inferred = kg.materialize_inferences(graph)
    assert inferred > 0 and len(graph) > asserted
    stats = kg.graph_stats(graph)
    assert stats["courses"] == len(COURSES)
    assert stats["direct_prerequisite_edges"] == 39
    assert stats["transitive_requirement_edges"] > 39
    assert kg.direct_prerequisites(graph, "CS502") == [
        "CS501", "MTH201", "MTH301"]
    assert set(kg.transitive_prerequisites(graph, "CS601")) == {
        "CS502", "CS501", "CS301", "CS201", "CS202", "CS101",
        "MTH101", "MTH201", "MTH301"}
    assert "CS502" in kg.courses_by_subject(graph, "Machine Learning")
    assert len(kg.courses_in_program(graph, "BS Artificial Intelligence")) == 27
    assert len(kg.courses_in_program(graph, "BS Computer Science")) == 17


def test_cross_view_consistency():
    """data/, OWL ABox, RDF graph, and Prolog facts must agree."""
    facts_text = (ROOT / "reasoning" / "facts.pl").read_text(encoding="utf-8")
    prolog_courses = facts_text.count("\ncourse(") + (
        1 if facts_text.startswith("course(") else 0)
    assert prolog_courses == len(COURSES)
    assert facts_text.count("prerequisite(") >= 39
    graph = kg.build_graph(COURSES, PROGRAMS)
    assert len(set(graph.subjects(RDF.type, UCA.CoreCourse))) + len(
        set(graph.subjects(RDF.type, UCA.ElectiveCourse))) == len(COURSES)


def test_prolog_bridge_honest_when_unavailable_or_agrees():
    profile = STUDENTS[1]
    result = ADVISOR.advise(profile)
    check = prolog_bridge.cross_check(
        profile, [a.course.code for a in result.eligible])
    if check.available:
        assert check.agree, check.detail
        ranked = prolog_bridge.prolog_ranked(profile)
        assert ranked.values == [a.course.code for a in result.eligible]
        missing = prolog_bridge.prolog_missing(profile, "CS601")
        assert missing.values == ["CS501", "CS502"]
    else:
        assert check.detail  # absence is explained, never faked
