"""Smart University Course Advisor — Streamlit frontend (Step 8).

Presentation layer only: every verdict, rank, explanation, and conflict
shown here comes from the Advising Service / Inference Engine. No
eligibility or ranking logic lives in this file (Step 1, Section 4.2).

Run from the project root:
    streamlit run frontend/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402

from frontend.graph_view import LEGEND, build_dot  # noqa: E402
from knowledge_base.kb_loader import (  # noqa: E402
    load_courses,
    load_programs,
    load_sample_students,
)
from ontology.build_ontology import build_ontology, validate_ontology  # noqa: E402
from reasoning import prolog_bridge  # noqa: E402
from src import knowledge_graph as kg  # noqa: E402
from src.advisor import Advisor  # noqa: E402
from src.explainer import explain_proof  # noqa: E402
from src.models import StudentProfile  # noqa: E402
from src.report import build_report  # noqa: E402

st.set_page_config(
    page_title="CourseCompass — Smart University Course Advisor (KRR)",
    page_icon="🧭",
    layout="wide",
)

# CourseCompass white colour scheme (matches the demo web UI)
st.markdown(
    """
    <style>
    .stApp { background: radial-gradient(720px 460px at 6% -80px, rgba(45,212,191,.20), transparent 62%), radial-gradient(680px 440px at 96% -60px, rgba(124,58,237,.22), transparent 62%), #070b14; }
    h1 { color: #eef4ff !important; letter-spacing: -.5px; }
    h1 .gold { color: #2dd4bf; }
    h2, h3 { color: #2dd4bf !important; }
    .stButton > button { background: linear-gradient(92deg,#0d9488,#2dd4bf); color: #04211d; border: 0; border-radius: 9px; font-weight: 700; box-shadow: 0 4px 16px rgba(45,212,191,.40); }
    .stButton > button:hover { background: #5eead4; color: #04211d; }
    div[data-testid="stMetric"] { background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.13); border-top: 2px solid rgba(45,212,191,.55); border-radius: 12px; padding: 10px 12px; }
    div[data-testid="stMetric"] label { color: #9fb0c9; }
    section[data-testid="stSidebar"] { background: rgba(255,255,255,.04); border-right: 1px solid rgba(45,212,191,.35); }
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [aria-selected="true"] { color: #2dd4bf !important; border-bottom-color: #2dd4bf !important; }
    code { color: #99f6e4; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_advisor() -> Advisor:
    return Advisor(load_courses())


@st.cache_resource
def get_kg_stats() -> dict:
    courses = load_courses()
    graph = kg.build_graph(courses, load_programs())
    asserted = len(graph)
    inferred = kg.materialize_inferences(graph)
    stats = kg.graph_stats(graph)
    stats["asserted"] = asserted
    stats["inferred"] = inferred
    ontology = build_ontology(courses, load_programs())
    stats["ontology_triples"] = len(ontology)
    stats["ontology_problems"] = validate_ontology(ontology)
    return stats


advisor = get_advisor()
courses = advisor.courses
samples = load_sample_students()
course_options = sorted(courses, key=lambda c: (courses[c].recommended_semester, c))

st.markdown("# Course<span class=\"gold\">Compass</span>", unsafe_allow_html=True)
st.caption("Smart University Course Advisor (KRR-Based)")
st.caption(
    "Knowledge Representation and Reasoning (KRR) based advising — OWL "
    "ontology · RDF knowledge graph · Prolog rules · forward & backward "
    "chaining. No machine learning: every verdict is proved from facts "
    "and rules. Sample curriculum data."
)

# ---------------------------------------------------------------------------
# Sidebar: student profile input (FR-01)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Student Profile")
    scenario_names = ["Custom profile"] + [
        f"{i + 1}. {s.name} (semester {s.current_semester})"
        for i, s in enumerate(samples)
    ]
    choice = st.selectbox("Load a sample scenario", scenario_names)
    if choice == "Custom profile":
        default = StudentProfile("BSAI-2026-100", "New Student", (), 1)
    else:
        default = samples[int(choice.split(".")[0]) - 1]
        st.info(samples[int(choice.split(".")[0]) - 1].student_id
                + " — sample scenario loaded. You can edit any field.")

    name = st.text_input("Student name", value=default.name)
    student_id = st.text_input("Student ID", value=default.student_id)
    semester = st.slider("Current semester", 1, 8,
                         value=default.current_semester)
    completed = st.multiselect(
        "Completed courses",
        options=course_options,
        default=[c for c in default.completed_courses if c in courses],
        format_func=lambda c: f"{c} — {courses[c].title}",
    )
    run_clicked = st.button("Run Advising", type="primary", width="stretch")

profile = StudentProfile(
    student_id=student_id, name=name,
    completed_courses=tuple(completed),
    current_semester=int(semester),
)

try:
    result = advisor.advise(profile)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

for warning in result.validation_warnings:
    st.warning(warning)

# ---------------------------------------------------------------------------
# Summary metrics
# ---------------------------------------------------------------------------
cols = st.columns(5)
cols[0].metric("Eligible", len(result.eligible))
cols[1].metric("Blocked", len(result.blocked))
cols[2].metric("Completed", len(result.completed))
cols[3].metric("Conflicts", len(result.conflicts))
cols[4].metric("Suggested load", f"{result.suggested_credits} cr")

if result.conflicts:
    st.subheader("⚠️ Prerequisite Conflicts")
    for conflict in result.conflicts:
        st.error(f"**{conflict.kind}** — {conflict.message}")

tabs = st.tabs([
    "Recommendations", "Eligibility", "Blocked & Missing",
    "Goal Query (Backward Chaining)", "Dependency Graph",
    "Knowledge Base", "Reasoning Trace", "Report",
])

# ---------------------------------------------------------------------------
with tabs[0]:
    st.subheader("Recommended Courses (ranked by rules R4–R8)")
    if not result.eligible:
        st.info("No eligible courses yet. Complete the missing "
                "prerequisites in the Blocked tab first.")
    for advice in result.eligible:
        c = advice.course
        with st.expander(
                f"#{advice.rank}  {c.label} — {c.credit_hours} credit hours · "
                f"semester {c.recommended_semester} · {c.category}",
                expanded=advice.rank is not None and advice.rank <= 3):
            for reason in advice.reasons:
                st.write(f"- {reason}")
    if result.suggested_load:
        st.subheader(
            f"Suggested next-semester load ({result.suggested_credits} "
            "credit hours, cap 18)")
        st.write(", ".join(a.course.label for a in result.suggested_load))

# ---------------------------------------------------------------------------
with tabs[1]:
    st.subheader("Eligibility for Every Course")
    rows = []
    for advice in sorted(result.all_advice,
                         key=lambda a: (a.course.recommended_semester,
                                        a.course.code)):
        rows.append({
            "Code": advice.course.code,
            "Course": advice.course.title,
            "Semester": advice.course.recommended_semester,
            "Credits": advice.course.credit_hours,
            "Status": advice.status.capitalize(),
            "Rank": str(advice.rank) if advice.rank else "—",
            "Missing prerequisites": ", ".join(advice.missing_all) or "—",
            "Unlocks": advice.unlock_value,
        })
    st.dataframe(rows, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
with tabs[2]:
    st.subheader("Blocked Courses and Missing Prerequisites")
    if not result.blocked:
        st.success("Nothing is blocked: every remaining course is eligible.")
    for advice in result.blocked:
        c = advice.course
        with st.expander(
                f"{c.label} — missing: {', '.join(advice.missing_all)}"):
            for reason in advice.reasons:
                st.write(f"- {reason}")

# ---------------------------------------------------------------------------
with tabs[3]:
    st.subheader("Backward Chaining: Can I Take This Course?")
    goal_code = st.selectbox(
        "Goal course", course_options,
        index=course_options.index("CS601") if "CS601" in course_options else 0,
        format_func=lambda c: f"{c} — {courses[c].title}")
    tree = advisor.prove(profile, goal_code)
    if tree.success:
        st.success(f"eligible({goal_code}) is PROVED.")
    else:
        st.error(f"eligible({goal_code}) cannot be proved. "
                 "The FAIL leaves are the missing prerequisites.")
    st.code(explain_proof(tree), language="text")
    check = prolog_bridge.cross_check(
        profile, [a.course.code for a in result.eligible])
    st.subheader("SWI-Prolog Cross-Check (Step 7)")
    if check.available:
        if check.agree:
            st.success(check.detail)
        else:
            st.error(check.detail)
    else:
        st.info(check.detail)

# ---------------------------------------------------------------------------
with tabs[4]:
    st.subheader("Course Dependency Graph")
    st.write(LEGEND)
    st.graphviz_chart(build_dot(advisor.graph_data(result)),
                      width="stretch")

# ---------------------------------------------------------------------------
with tabs[5]:
    st.subheader("Knowledge Base, Ontology, and RDF Graph")
    stats = get_kg_stats()
    kcols = st.columns(4)
    kcols[0].metric("Courses", stats["courses"])
    kcols[1].metric("RDF triples", stats["triples"])
    kcols[2].metric("Inferred triples", stats["inferred"])
    kcols[3].metric("Ontology triples", stats["ontology_triples"])
    st.write(
        f"Asserted triples: {stats['asserted']} · RDFS/property-chain "
        f"inferences: {stats['inferred']} · direct prerequisite edges: "
        f"{stats['direct_prerequisite_edges']} · transitive requirement "
        f"edges: {stats['transitive_requirement_edges']} · ontology "
        f"validation problems: {len(stats['ontology_problems'])}")
    rows = [{
        "Code": c.code, "Course": c.title, "Semester": c.recommended_semester,
        "Credits": c.credit_hours, "Department": c.department,
        "Prerequisites": ", ".join(c.prerequisites) or "—",
        "Subjects": ", ".join(c.subjects), "Category": c.category,
    } for c in sorted(courses.values(),
                      key=lambda c: (c.recommended_semester, c.code))]
    st.dataframe(rows, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
with tabs[6]:
    st.subheader(f"Reasoning Trace ({len(result.trace)} rule firings)")
    st.write("Forward-chaining trace: each row is one rule firing with its "
             "premises and conclusion. This trace is the raw explanation "
             "behind every verdict in this app.")
    rows = [{
        "#": i + 1, "Rule": step.rule,
        "Premises": "; ".join(step.premises),
        "Conclusion": step.conclusion,
    } for i, step in enumerate(result.trace)]
    st.dataframe(rows, width="stretch", hide_index=True)

# ---------------------------------------------------------------------------
with tabs[7]:
    st.subheader("Advising Report")
    report = build_report(result)
    st.download_button(
        "Download report (Markdown)", data=report,
        file_name=f"advising-report-{profile.student_id}.md",
        mime="text/markdown")
    st.markdown(report)

st.caption("CourseCompass — Smart University Course Advisor (KRR-Based) — Muhammad Adnan · "
           "Sample data; verify against the official curriculum before "
           "enrollment.")
