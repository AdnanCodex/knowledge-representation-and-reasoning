"""Dependency-graph rendering for the Streamlit frontend (Step 8).

Builds a Graphviz DOT string from the advisor's graph_data contract.
Node color encodes the reasoning verdict: completed (green), eligible
(blue, with rank), blocked (amber). Layout is layered by semester.
"""

from __future__ import annotations

STATUS_STYLE = {
    "completed": ('fillcolor="#1b7a43", fontcolor="white", style="filled"'),
    "eligible": ('fillcolor="#1f5fb4", fontcolor="white", style="filled"'),
    "blocked": ('fillcolor="#f3e2c7", fontcolor="#5c3d05", style="filled"'),
}


def build_dot(graph_data: dict) -> str:
    lines = [
        "digraph prerequisites {",
        '  rankdir="TB";',
        '  graph [bgcolor="transparent", nodesep="0.35", ranksep="0.55"];',
        '  node [shape="box", style="rounded,filled", fontname="Helvetica",'
        ' fontsize="10", margin="0.08,0.04"];',
        '  edge [color="#8a8a8a", arrowsize="0.7"];',
    ]
    by_semester: dict[int, list[dict]] = {}
    for node in graph_data["nodes"]:
        by_semester.setdefault(node["semester"], []).append(node)
    for semester in sorted(by_semester):
        lines.append(f'  subgraph cluster_sem{semester} {{')
        lines.append(f'    label="Semester {semester}"; fontsize="11";'
                     ' color="#cccccc"; style="rounded";')
        lines.append('    rank="same";')
        for node in by_semester[semester]:
            rank_label = (f"\\nRank #{node['rank']}"
                          if node["status"] == "eligible" and node["rank"]
                          else "")
            status_label = {
                "completed": "Completed",
                "eligible": "Eligible",
                "blocked": "Blocked",
            }[node["status"]]
            lines.append(
                f'    "{node["code"]}" [label="{node["code"]}\\n'
                f'{status_label}{rank_label}", {STATUS_STYLE[node["status"]]}];')
        lines.append("  }")
    for edge in graph_data["edges"]:
        lines.append(f'  "{edge["from"]}" -> "{edge["to"]}";')
    lines.append("}")
    return "\n".join(lines)


LEGEND = (
    "**Legend:** green = completed · blue = eligible (rank shown) · "
    "amber = blocked (missing prerequisites). Arrows point from a "
    "prerequisite to the course that requires it."
)
