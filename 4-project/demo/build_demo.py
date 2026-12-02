"""Build the self-contained demo web app (demo/index.html) — v6 student-CRUD progress graph.

v6 direction (2026-12-01, on the author's feedback): students are
first-class data with full CRUD (add / read / update / delete); the
graph is the selected student's progress graph (completed path,
next eligible courses, progress bar); interests removed as irrelevant
(ranking = semester fit + unlock value + core-first); students and
graph persist in the browser. Logic: demo/advisor.js (Node-tested).

Earlier designs kept for comparison: demo/index_v1_static.html,
demo/index_v2_dynamic.html, demo/index_v3_crud.html, demo/index_v4_query.html,
demo/index_v5_easy.html.

Run:  python demo/build_demo.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load_data() -> dict:
    courses = []
    with (ROOT / "data" / "courses.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            courses.append({
                "code": row["code"].strip(),
                "title": row["title"].strip(),
                "credit_hours": int(row["credit_hours"]),
                "recommended_semester": int(row["recommended_semester"]),
                "department": row["department"].strip(),
                "programs": [p.strip() for p in row["programs"].split(";") if p.strip()],
                "prerequisites": [p.strip() for p in row["prerequisites"].split(";") if p.strip()],
                "subjects": [s.strip() for s in row["subjects"].split(";") if s.strip()],
                "category": row["category"].strip(),
            })
    students = json.loads((ROOT / "data" / "sample_students.json").read_text(encoding="utf-8"))
    subjects = sorted({s for c in courses for s in c["subjects"]})
    return {"courses": courses, "students": students, "subjects": subjects}


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CourseCompass — Smart University Course Advisor</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231b1f5c'/%3E%3Ccircle cx='30' cy='34' r='17' fill='none' stroke='%23f2c14e' stroke-width='3.5'/%3E%3Cpath d='M30 34 L42 20 L34 36 Z' fill='%23f2c14e'/%3E%3Cpath d='M30 34 L19 47 L27 32 Z' fill='%23f2c14e'/%3E%3Ccircle cx='47' cy='17' r='4.5' fill='%23f2c14e'/%3E%3C/svg%3E">
<meta name="description" content="KRR course advisor: build the knowledge graph from your input, ask a query, get a proved prediction. By Muhammad Adnan.">
<style>
:root{color-scheme:dark;--bg:#070b14;--card:rgba(255,255,255,.05);--line:rgba(255,255,255,.13);--ink:#eef4ff;--muted:#9fb0c9;--navy:#070b14;--teal:#2dd4bf;--gold:#fbbf24;--green:#34d399;--blue:#22d3ee;--amber:#fbbf24;--red:#f87171;--radius:16px}
*{box-sizing:border-box}
body{margin:0;font-family:"Segoe UI",system-ui,-apple-system,Arial,sans-serif;font-weight:500;background:radial-gradient(720px 460px at 6% -80px,rgba(45,212,191,.20),transparent 62%),radial-gradient(680px 440px at 96% -60px,rgba(124,58,237,.22),transparent 62%),radial-gradient(560px 380px at 55% 110%,rgba(34,211,238,.12),transparent 62%),var(--bg);background-attachment:fixed;color:var(--ink)}
.wrap{max-width:1280px;margin:0 auto;padding:0 14px}
.wordmark{font-size:34px;font-weight:800;letter-spacing:-.5px;margin:0;line-height:1.1}
.wordmark .w1{color:#ffffff}
.wordmark .w2{background:linear-gradient(92deg,#d99a16,#f2c14e);-webkit-background-clip:text;background-clip:text;color:transparent}
.wordmark .o-compass{display:inline-block;vertical-align:-3px;margin:0 1px}
.brand p{margin:4px 0 0}
header{background:linear-gradient(92deg,#050605 0%,#101208 55%,#171a10 100%);color:#fff;padding:18px 0 15px;border-bottom:3px solid var(--gold);box-shadow:0 8px 26px rgba(0,0,0,.55)}
h1{margin:0;font-size:clamp(21px,3.4vw,29px)}
header p{margin:3px 0 0;color:#cdd6bf;font-size:13.5px}
.strip{display:flex;gap:8px;flex-wrap:wrap;align-items:end;margin:13px 0}
.strip .field{min-width:170px}
label{font-size:12.5px;color:var(--ink);display:block;margin:0 0 4px;font-weight:800}
input[type=text],select,textarea{width:100%;padding:10px;border:1px solid rgba(255,255,255,.22);border-radius:9px;font:inherit;background:#0d1526;color:#eef4ff}input[type=text]::placeholder{color:#7d8ea9}select option{background:#0d1526;color:#eef4ff}input[type=text]:focus,select:focus{outline:2px solid #2dd4bf;border-color:#2dd4bf}
button{font:inherit;cursor:pointer}
.btn{background:linear-gradient(92deg,#0d9488,#2dd4bf);color:#04211d;box-shadow:0 4px 16px rgba(45,212,191,.40);border:0;border-radius:9px;padding:10px 14px;font-weight:800;font-size:14px}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
.btn.danger{background:linear-gradient(92deg,#dc2626,#f87171);color:#ffffff}
.btn.small{padding:7px 11px;font-size:13px}
.btn:disabled{opacity:.5;cursor:not-allowed}
.layout{display:grid;grid-template-columns:330px 1fr;gap:14px;align-items:start;padding-bottom:24px}
.layout>div{min-width:0}
@media(max-width:940px){.layout{display:flex;flex-direction:column}.layout>div{display:contents}.c-build{order:1}.c-graph{order:2}.c-node{order:3}.c-query{order:4}}
.card{background:var(--card);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border:1px solid var(--line);border-top:2px solid rgba(45,212,191,.55);border-radius:var(--radius);padding:15px;margin-bottom:14px;min-width:0;box-shadow:0 10px 34px rgba(0,0,0,.45)}
h2{margin:0 0 10px;font-size:18px;font-weight:800;color:#eef4ff}
h3{margin:13px 0 7px;font-size:14px}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.small{font-size:13.5px;font-weight:600;color:var(--muted)}
.err{color:#fecaca;background:#3a1620;border:1px solid #7f2d3d;border-radius:9px;padding:8px 11px;font-size:13px;margin-top:8px}
.ok{color:#bbf7d0;background:#0e2b1f;border:1px solid #1f5c3d;border-radius:9px;padding:8px 11px;font-size:13px;margin-top:8px}
.prebox{border:1px solid var(--line);border-radius:9px;padding:7px 10px;max-height:150px;overflow:auto}
.prebox label{display:flex;gap:7px;align-items:center;color:var(--ink);font-size:13px;font-weight:400;margin:0;padding:3px 0}
.prebox input{width:16px;height:16px}
.chips{display:flex;flex-wrap:wrap;gap:5px}
.chip{border:1px solid var(--line);background:rgba(255,255,255,.06);color:var(--ink);border-radius:999px;padding:5px 10px;font-size:12.5px}
.chip.on{background:linear-gradient(92deg,#f59e0b,#fbbf24);color:#231400;border-color:transparent;font-weight:700}
.donechip{background:rgba(52,211,153,.14);border:1px solid rgba(52,211,153,.5);color:#a7f3d0;border-radius:999px;padding:4px 10px;font-size:12.5px}
.donechip button{background:none;border:0;color:var(--red);font-weight:700;padding:0 0 0 5px}
.graphwrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:radial-gradient(500px 260px at 30% 0%,rgba(45,212,191,.10),transparent 65%),rgba(255,255,255,.03);padding:6px}
.gnode{cursor:pointer}.gnode circle{filter:drop-shadow(0 0 7px rgba(45,212,191,.45))}
.gnode circle{transition:all .15s}
.gnode:hover circle{stroke:#ffffff;stroke-width:2}
.gnode.sel circle{stroke:#ffffff;stroke-width:3}
.gnode.dim{opacity:.22}
.gedge{transition:opacity .15s}
.gedge.dim{opacity:.07}
.gedge.hot{stroke:var(--teal);stroke-width:2.6;stroke-dasharray:6 4;animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-10}}
.legend{display:flex;gap:12px;flex-wrap:wrap;font-size:12.5px;color:var(--muted);margin:8px 0}
.dot{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}
.stats{display:flex;gap:7px;flex-wrap:wrap;margin:8px 0}
.stat{background:rgba(45,212,191,.12);border:1px solid rgba(45,212,191,.4);border-radius:999px;padding:4px 12px;font-size:12.5px;font-weight:700;color:#99f6e4}
.pill{display:inline-block;border-radius:999px;padding:2px 9px;font-size:12px;font-weight:700}
.p-eligible{background:#fbbf24;color:#231400}
.p-blocked{background:#475569;color:#e2e8f0}
.p-completed{background:#34d399;color:#04231a}
.verdict{font-size:20px;font-weight:800;margin:4px 0}
.verdict.yes{color:#34d399} .verdict.no{color:#f87171}
.pred ul{margin:6px 0;padding-left:17px;font-size:13.5px;line-height:1.55}
.proof{font-family:Consolas,Menlo,monospace;font-size:12.5px;font-weight:600;line-height:1.65;overflow-x:auto;white-space:nowrap;margin-top:8px}
.pass{color:var(--green);font-weight:700}.fail{color:var(--red);font-weight:700}
.triples{font-family:Consolas,Menlo,monospace;font-size:11.5px;background:rgba(0,0,0,.35);color:#99f6e4;border:1px solid var(--line);border-radius:9px;padding:10px 12px;line-height:1.65;overflow-x:auto;white-space:nowrap;margin-top:8px}
.toast{position:fixed;top:14px;right:14px;z-index:9;background:#2dd4bf;color:#04211d;color:#fff;border-radius:11px;padding:11px 14px;font-size:13.5px;box-shadow:0 12px 28px #0004;opacity:0;transform:translateY(-8px);transition:all .25s;pointer-events:none;max-width:360px}
.toast.show{opacity:1;transform:translateY(0)}
footer{padding:14px;text-align:center;color:var(--muted);font-size:12.5px}
.tapchips{display:flex;flex-wrap:wrap;gap:6px}
.tapchip{border:1px solid var(--line);background:rgba(255,255,255,.06);color:var(--ink);border-radius:999px;padding:8px 13px;font-size:13.5px;min-height:38px}
.tapchip.on{background:linear-gradient(92deg,#0d9488,#2dd4bf);color:#04211d;box-shadow:0 2px 12px rgba(45,212,191,.45);border-color:transparent;font-weight:700}
.tapchip.pre.on{background:linear-gradient(92deg,#f59e0b,#fbbf24);color:#231400;box-shadow:0 2px 12px rgba(251,191,36,.40)}
.preview{display:flex;gap:12px;align-items:center;border:1px dashed var(--line);border-radius:11px;padding:10px 12px;margin-top:10px;background:rgba(255,255,255,.05)}
details{border:1px solid var(--line);border-radius:10px;padding:4px 12px 12px;margin-top:12px}
details:not([open])>*:not(summary){display:none}
summary{padding:8px 0;cursor:pointer;font-weight:700;font-size:14px}
.addsem{cursor:pointer}
.elabel{opacity:0;font-size:9px;fill:var(--teal);font-weight:700}
.elabel.hot{opacity:1}
.gedge.donepath{stroke:#34d399;stroke-width:3}
.pulse-ring{fill:none;stroke:#fbbf24;stroke-width:2;opacity:.7;animation:pulseR 1.8s ease-out infinite}
@keyframes pulseR{0%{opacity:.8}100%{opacity:0}}
.progress{height:12px;background:rgba(255,255,255,.10);border-radius:99px;overflow:hidden;margin:8px 0 4px}
.progress i{display:block;height:100%;background:linear-gradient(90deg,#2dd4bf,#fbbf24);transition:width .5s ease}
.stuform{border:1px solid var(--line);border-radius:11px;padding:12px;margin-top:10px;background:rgba(255,255,255,.05)}
.c-build{padding:12px}
.c-build h2{font-size:15px;margin:0 0 4px}
.c-build h3{font-size:13px;margin:8px 0 4px}
.c-build label{font-size:10.5px;text-transform:uppercase;letter-spacing:.4px;margin:7px 0 3px}
.c-build input[type=text],.c-build select{padding:6px 8px;font-size:13px;border-radius:7px}
.c-build .tapchips{gap:4px}
.c-build .tapchip{padding:3px 8px;font-size:12px;min-height:26px;border-radius:7px}
.c-build .semchips{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
.c-build .semchips .tapchip{padding:3px 0;text-align:center}
.c-build .prewrap{max-height:92px;overflow-y:auto;border:1px solid var(--line);border-radius:8px;padding:5px;background:rgba(255,255,255,.05)}
.c-build .preview{padding:6px 9px;margin-top:8px;gap:8px}
.c-build .btn{padding:8px 11px;font-size:13px}
.c-build details{margin-top:8px;padding:2px 10px 9px}
.c-build summary{font-size:13px;padding:5px 0}
.c-node{padding:12px}
.c-node h2{font-size:15px;margin:0 0 4px}
.c-node .btn{padding:6px 9px;font-size:12px}
.nhead{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.nhead .ncode{font-size:19px;font-weight:800;color:var(--teal)}
.nhead .ntitle{font-size:14px;font-weight:700}
.nclose{margin-left:auto;background:none;border:1px solid var(--line);color:var(--muted);border-radius:7px;width:26px;height:26px;font-size:14px;line-height:1}
.nmeta{font-size:12.5px;font-weight:600;color:var(--muted);margin:3px 0 7px}
.nlabel{font-size:11px;text-transform:uppercase;letter-spacing:.4px;color:var(--ink);font-weight:800;margin:7px 0 3px}
.nchip{border:1px solid var(--line);background:rgba(255,255,255,.06);color:var(--ink);border-radius:7px;padding:3px 8px;font-size:12px;font-weight:600}
.nchip.done{background:#34d399;border-color:#34d399;color:#04231a}
.nchip.miss{background:#fbbf24;border-color:#fbbf24;color:#231400}
.nreason{font-size:13px;font-weight:600;line-height:1.55;margin-top:7px;color:var(--ink)}
.card{box-shadow:0 2px 10px rgba(15,60,55,.06)}
.semgrid{display:grid;grid-template-columns:repeat(8,1fr);gap:6px;margin-top:8px}
.semcell{text-align:center}
.semcell .bar{height:8px;background:rgba(255,255,255,.10);border-radius:99px;overflow:hidden}
.semcell .bar i{display:block;height:100%;background:linear-gradient(90deg,#2dd4bf,#fbbf24)}
.semcell .lab{font-size:11px;color:var(--muted);margin-top:3px}
.savechip{display:inline-block;font-size:12px;padding:2px 9px;border-radius:99px;background:#34d399;color:#04231a;font-weight:700;margin-left:8px}
.savechip.warn{background:#fbbf24;color:#231400}
.topbar{position:sticky;top:0;z-index:20;background:rgba(7,11,20,.82);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-bottom:1px solid rgba(45,212,191,.35)}
.topinner{max-width:1180px;margin:0 auto;padding:12px 16px 0;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.topinner .wordmark{font-size:25px}
.topinner .tagline{font-size:12px;color:#cdd6bf;font-weight:600}
.topstudent{margin-left:auto;text-align:right}
.topstudent .sname{font-weight:800;font-size:14.5px}
.topstudent .small{font-size:12px}
.tabbar{max-width:1180px;margin:10px auto 0;padding:0 16px 11px;display:flex;gap:7px;overflow-x:auto}
.tabbtn{flex:0 0 auto;background:rgba(255,255,255,.06);border:1px solid var(--line);color:var(--ink);font-size:14.5px;font-weight:800;padding:9px 16px;border-radius:999px}
.tabbtn:hover{border-color:#2dd4bf}
.tabbtn.on{background:linear-gradient(92deg,#0d9488,#2dd4bf);color:#04211d;border-color:transparent;box-shadow:0 3px 14px rgba(45,212,191,.40)}
.content{max-width:1180px;margin:0 auto;padding:16px 16px 26px}
.view{display:none}
.view.on{display:block}
.viewtitle{font-size:21px;font-weight:800;margin:2px 0 12px}
.viewtitle .gold{color:#2dd4bf}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.kpi{background:var(--card);backdrop-filter:blur(14px);border:1px solid var(--line);border-top:2px solid rgba(45,212,191,.55);border-radius:14px;padding:13px 15px}
.kpi .num{font-size:26px;font-weight:800;line-height:1.1}
.kpi .lbl{font-size:12px;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.4px;margin-top:2px}
.kpi.amber .num{color:#fbbf24}.kpi.green .num{color:#34d399}.kpi.teal .num{color:#2dd4bf}.kpi.slate .num{color:#cbd5e1}
.ctable thead th{position:sticky;top:0;background:#0d1526}
.ctable tbody tr:nth-child(even) td{background:rgba(255,255,255,.03)}
.ctable td .acts{display:flex;gap:4px;flex-wrap:wrap}
.pagefoot{text-align:center;font-size:12px;color:var(--muted);font-weight:600;padding:14px 0 4px}
@media(max-width:640px){.topstudent{display:none}.topinner .wordmark{font-size:21px}}
</style>
</head>
<body>
<div class="toast" id="toast"></div>
<div class="topbar">
<div class="topinner">
<div>
<h1 class="wordmark"><span class="w1">Course</span><span class="w2">C<svg class="o-compass" width="21" height="21" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="26" fill="none" stroke="#2dd4bf" stroke-width="7"/><path d="M32 32 L47 17 L37 35 Z" fill="#2dd4bf"/><path d="M32 32 L18 47 L27 29 Z" fill="#eef4ff"/></svg>mpass</span></h1>
<div class="tagline">Smart University Course Advisor · KRR</div>
</div>
<div class="topstudent"><div class="sname" id="sideStudent">—</div><div class="small" id="sideProgress"></div></div>
</div>
<nav class="tabbar">
<button class="tabbtn navbtn on" data-view="overview">🗺 Overview</button>
<button class="tabbtn navbtn" data-view="students">🎓 Students</button>
<button class="tabbtn navbtn" data-view="build">🧩 Build Graph</button>
<button class="tabbtn navbtn" data-view="courses">📚 Courses</button>
<button class="tabbtn navbtn" data-view="query">🔍 Query</button>
</nav>
</div>
<main class="content">
<section class="view" id="view-students">
<div class="viewtitle">🎓 <span class="gold">Students</span></div>
<div class="card">
  <h2>Students</h2>
  <div class="row">
    <div style="flex:1;min-width:200px"><label>Select student</label><select id="studentSel"></select></div>
    <div style="min-width:160px"><label>Search student</label><input type="text" id="studentSearch" placeholder="Name or ID…"></div>
    <button class="btn" id="newStudentBtn">＋ New Student</button>
    <button class="btn ghost" id="editStudentBtn">Edit</button>
    <button class="btn danger" id="deleteStudentBtn">Delete</button>
    <button class="btn ghost" id="sampleStudentsBtn">Sample Students</button>
  </div>
  <div class="small" id="studentInfo" style="margin-top:9px"></div>
  <div class="progress"><i id="progressFill" style="width:0%"></i></div>
  <div class="small" id="progressText"></div>
  <div class="semgrid" id="semProgress"></div>
  <div class="row" style="margin-top:10px">
    <button class="btn ghost" id="reportBtn">⬇ Student Report</button>
    <button class="btn ghost" id="exportBtn">⬇ Export Data</button>
    <button class="btn ghost" id="importBtn">⬆ Import Data</button>
    <input type="file" id="importFile" accept=".json,application/json" style="display:none">
    <span id="saveStatus"></span>
  </div>
  <div id="studentFormBox"></div>
</div>
<div class="card">
  <h2>Quick Complete</h2>
  <p class="small">Tap a course to mark it completed or not completed for the selected student.</p>
  <div class="row">
    <div style="flex:1;min-width:180px"><label>Search courses</label><input type="text" id="quickSearch" placeholder="Code or title…"></div>
    <button class="btn ghost" id="dupStudentBtn">Duplicate Student</button>
    <button class="btn danger" id="clearProgressBtn">Clear Progress</button>
  </div>
  <div id="quickMsg"></div>
  <div class="tapchips" id="quickDone" style="margin-top:9px"></div>
</div>
</section>
<section class="view" id="view-build">
<div class="viewtitle">🧩 <span class="gold">Build Graph</span></div>
  <div class="card c-build">
    <h2>Build Graph</h2>
    <h3 id="nodeFormTitle">Add Node</h3>
    <div class="grid2">
      <div><label>1 · Code</label><input type="text" id="f_code" placeholder="CS601"></div>
      <div><label>2 · Title</label><input type="text" id="f_title" placeholder="Deep Learning"></div>
    </div>
    <label>3 · Semester</label><div class="tapchips semchips" id="f_sem"></div>
    <div class="grid2">
      <div><label>4 · Credits</label><div class="tapchips" id="f_cr"></div></div>
      <div><label>5 · Category</label><div class="tapchips" id="f_cat"></div></div>
    </div>
    <label>6 · Subjects (comma separated)</label><input type="text" id="f_subj" placeholder="Deep Learning, AI">
    <label>7 · Prerequisites — tap to link</label>
    <input type="text" id="f_pre_search" placeholder="Search courses…">
    <div class="prewrap" style="margin-top:5px"><div class="tapchips" id="f_pre"></div></div>
    <div class="preview"><svg width="38" height="38" viewBox="0 0 58 58"><circle id="pv_circle" cx="29" cy="29" r="24" fill="#fbbf24"/><text id="pv_code" x="29" y="33" text-anchor="middle" font-size="11" font-weight="700" fill="#3a2a02">?</text></svg><div class="small" id="pv_text">Node preview.</div></div>
    <div id="nodeMsg"></div>
    <div class="row" style="margin-top:10px"><button class="btn" id="saveNode" style="flex:1">Add Node to Graph</button><button class="btn ghost" id="cancelNode" style="display:none">Cancel</button></div>
    <details>
      <summary>Add Link</summary>
      <div class="grid2">
        <div><label>Course</label><select id="link_course"></select></div>
        <div><label>Prerequisite</label><select id="link_pre"></select></div>
      </div>
      <div id="linkMsg"></div>
      <div class="row" style="margin-top:10px"><button class="btn small" id="addLink">Add Link</button></div>
    </details>
    <h3>Graph</h3>
    <div class="row"><button class="btn ghost small" id="emptyBtn">Empty Graph</button><button class="btn ghost small" id="sampleBtn">Sample Graph</button><button class="btn ghost small" id="exportCsvBtn">Export CSV</button></div>
  </div>
</section>
<section class="view on" id="view-overview">
<div class="viewtitle">🗺 <span class="gold">Progress Graph</span></div>
  <div class="kpis" id="kpis"></div>
  <div class="card c-graph">
    <h2>Graph</h2>
    <div class="legend"><span><span class="dot" style="background:#34d399"></span>Completed</span><span><span class="dot" style="background:#fbbf24"></span>Eligible</span><span><span class="dot" style="background:#475569"></span>Blocked</span><span>✓ done · #rank can take now · ! blocked · green path = completed route · arrow = must complete first</span></div>
    <div class="row"><div style="flex:1;min-width:180px"><label>Find course</label><input type="text" id="graphSearch" placeholder="Type code or title, e.g. CS601"></div></div>
    <div class="stats" id="stats"></div>
    <div class="graphwrap" id="graphBox"></div>
  </div>
  <div class="card c-node" id="nodeCard" style="display:none">
    <div id="nodePanel"></div>
  </div>
</section>
<section class="view" id="view-courses">
<div class="viewtitle">📚 <span class="gold">Courses — CRUD</span></div>
<div class="card">
  <div class="row">
    <div style="flex:1;min-width:180px"><label>Search</label><input type="text" id="cSearch" placeholder="Code or title…"></div>
    <div><label>Semester</label><select id="cSem"><option value="">All</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option><option>6</option><option>7</option><option>8</option></select></div>
    <div><label>Category</label><select id="cCat"><option value="">All</option><option>Core</option><option>Elective</option></select></div>
    <div><label>Status</label><select id="cStatus"><option value="">All</option><option value="eligible">Eligible</option><option value="blocked">Blocked</option><option value="completed">Completed</option></select></div>
    <button class="btn" id="cAddBtn">＋ Add Course</button>
  </div>
  <div id="cMsg"></div>
  <div class="tablewrap"><table class="ctable"><thead><tr><th>Code</th><th>Title</th><th>Sem</th><th>Cr</th><th>Category</th><th>Needs</th><th>Unlocks</th><th>Status</th><th>Actions</th></tr></thead><tbody id="courseRows"></tbody></table></div>
</div>
<div class="card">
  <h2>Prerequisite Links</h2>
  <div class="grid2">
    <div><label>Course</label><select id="lm_course"></select></div>
    <div><label>Prerequisite (must complete first)</label><select id="lm_pre"></select></div>
  </div>
  <div class="row" style="margin-top:9px"><button class="btn small" id="lm_add">Add Link</button><span class="small" id="lm_count"></span></div>
  <div id="lmMsg"></div>
  <div id="linkList" style="margin-top:10px"></div>
</div>
</section>
<section class="view" id="view-query">
<div class="viewtitle">🔍 <span class="gold">Query → Prediction</span></div>
  <div class="card c-query">
    <h2>Query → Prediction</h2>
    <div class="grid2">
      <div><label>Query</label><select id="q_type">
        <option value="eligible">Can I take this course?</option>
        <option value="missing">Missing prerequisites?</option>
        <option value="recommend">Recommend courses</option>
        <option value="unlocks">What does it unlock?</option>
      </select></div>
      <div id="q_course_wrap"><label>Course</label><select id="q_course"></select></div>
    </div>
    <div class="row" style="margin-top:10px"><button class="btn" id="predictBtn">Predict</button></div>
    <div id="prediction" style="margin-top:12px"></div>
  </div>
</section>
<div class="pagefoot">CourseCompass — Smart University Course Advisor (KRR-Based) · Muhammad Adnan · sample data</div>
</main>
<script>
const DATA = __DATA_JSON__;
__ADVISOR_JS__
</script>
<script>
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
const clone = x => JSON.parse(JSON.stringify(x));
let courses = clone(DATA.courses);
let students = DATA.students.map(s=>({ student_id:s.student_id, name:s.name, current_semester:s.current_semester, completed_courses:[...s.completed_courses] }));
let currentStudentId = students[1] ? students[1].student_id : students[0].student_id;
let selected = null, editing = null, showTriples = false;
let stuEditing = null, stuSem = 1, stuDone = new Set();
const LS_KEY = "courseAdvisorV6";
let storageOK = (()=>{ try{ localStorage.setItem("__cc_test","1"); localStorage.removeItem("__cc_test"); return true; }catch(e){ return false; } })();
function save(){ if(!storageOK){ renderSaveStatus(); return; } try{ localStorage.setItem(LS_KEY, JSON.stringify({ courses, students, currentStudentId })); }catch(e){ storageOK=false; } renderSaveStatus(); }
function renderSaveStatus(){ const el=$("saveStatus"); if(!el) return;
  el.innerHTML = storageOK ? `<span class="savechip">✓ Saved in browser</span>` : `<span class="savechip warn">Session only — use Export Data to keep a backup</span>`; }
function loadSaved(){ if(!storageOK) return false; try{ const raw=localStorage.getItem(LS_KEY); if(!raw) return false; const d=JSON.parse(raw);
  if(!Array.isArray(d.courses)||!Array.isArray(d.students)||!d.students.length) return false;
  courses=d.courses; students=d.students; currentStudentId=d.currentStudentId;
  if(!students.some(s=>s.student_id===currentStudentId)) currentStudentId=students[0].student_id;
  return true; }catch(e){ return false; } }
function curStudent(){ return students.find(s=>s.student_id===currentStudentId) || students[0]; }
function showView(v){ document.querySelectorAll(".view").forEach(el=>el.classList.toggle("on", el.id==="view-"+v)); document.querySelectorAll(".navbtn").forEach(b=>b.classList.toggle("on", b.dataset.view===v)); }
document.querySelectorAll(".navbtn").forEach(b=>b.onclick=()=>showView(b.dataset.view));
function completedSet(){ return new Set(curStudent().completed_courses.filter(code=>courses.some(c=>c.code===code))); }
let toastTimer = null;
function toast(msg){ const t=$("toast"); t.textContent=msg; t.classList.add("show"); clearTimeout(toastTimer); toastTimer=setTimeout(()=>t.classList.remove("show"),2800); }
function profile(){ const s=curStudent(); return { student_id:s.student_id, name:s.name, current_semester:s.current_semester, completed_courses:[...completedSet()] }; }
function setStudentCompleted(code,val){ const s=curStudent(); const set=new Set(s.completed_courses); val?set.add(code):set.delete(code); s.completed_courses=[...set]; save(); }
function renderStudentBar(result){
  const q=(($("studentSearch")||{}).value||"").toLowerCase();
  const visible=students.filter(s=>!q||s.name.toLowerCase().includes(q)||s.student_id.toLowerCase().includes(q));
  $("studentSel").innerHTML=(visible.length?visible:students).map(s=>`<option value="${esc(s.student_id)}"${s.student_id===currentStudentId?" selected":""}>${esc(s.name)} (${esc(s.student_id)})</option>`).join("");
  const s=curStudent(); const done=completedSet();
  const totalCr=courses.reduce((t,c)=>t+c.credit_hours,0);
  const doneCr=courses.filter(c=>done.has(c.code)).reduce((t,c)=>t+c.credit_hours,0);
  $("studentInfo").innerHTML=`<b>${esc(s.name)}</b> · ${esc(s.student_id)} · Semester ${s.current_semester} · ${done.size} of ${courses.length} courses completed`;
  $("sideStudent").textContent=s.name+" · Sem "+s.current_semester;
  $("sideProgress").textContent=done.size+" of "+courses.length+" courses completed";
  const sf=$("sideFill"); if(sf) sf.style.width=(courses.length?Math.round(done.size/courses.length*100):0)+"%";
  $("progressFill").style.width=(totalCr?Math.round(doneCr/totalCr*100):0)+"%";
  $("progressText").textContent=`Progress: ${doneCr} of ${totalCr} credits (${totalCr?Math.round(doneCr/totalCr*100):0}%) · Next eligible: ${result.eligible.slice(0,3).map(a=>a.course.code).join(", ")||"none"}`;
  $("semProgress").innerHTML=[1,2,3,4,5,6,7,8].map(sem=>{
    const inSem=courses.filter(c=>c.recommended_semester===sem);
    const doneIn=inSem.filter(c=>done.has(c.code)).length;
    const pct=inSem.length?Math.round(doneIn/inSem.length*100):0;
    return `<div class="semcell"><div class="bar"><i style="width:${pct}%"></i></div><div class="lab">Sem ${sem}<br>${doneIn}/${inSem.length}</div></div>`;
  }).join("");
  renderSaveStatus();
}
function buildStuDoneChips(){
  const q=($("s_done_search").value||"").toLowerCase();
  const list=sortedCourses().filter(c=>!q||c.code.toLowerCase().includes(q)||c.title.toLowerCase().includes(q));
  $("s_done").innerHTML=list.length?list.map(c=>`<button class="tapchip pre${stuDone.has(c.code)?" on":""}" data-sdone="${c.code}">${c.code}</button>`).join(""):`<span class="small">No courses match.</span>`;
  $("s_done").querySelectorAll("[data-sdone]").forEach(b=>b.onclick=()=>{ const code=b.dataset.sdone; stuDone.has(code)?stuDone.delete(code):stuDone.add(code); buildStuDoneChips(); });
}
function openStudentForm(editingId){
  stuEditing=editingId;
  const s=editingId?students.find(x=>x.student_id===editingId):null;
  stuSem=s?s.current_semester:1; stuDone=new Set(s?s.completed_courses:[]);
  $("studentFormBox").innerHTML=`<div class="stuform">
    <h3 style="margin-top:0">${s?"Edit Student":"New Student"}</h3>
    <div class="grid2">
      <div><label>Name</label><input type="text" id="s_name" value="${s?esc(s.name):""}" placeholder="Student name"></div>
      <div><label>Student ID</label><input type="text" id="s_id" value="${s?esc(s.student_id):""}" placeholder="BSAI-2026-001"></div>
    </div>
    <label>Current semester (tap)</label><div class="tapchips" id="s_sem"></div>
    <label>Courses studied — tap to mark completed</label>
    <input type="text" id="s_done_search" placeholder="Search courses…">
    <div class="tapchips" id="s_done" style="margin-top:7px"></div>
    <div id="s_msg"></div>
    <div class="row" style="margin-top:10px"><button class="btn" id="s_save">${s?"Save Student":"Add Student"}</button><button class="btn ghost" id="s_cancel">Cancel</button></div>
  </div>`;
  const drawSem=()=>{ $("s_sem").innerHTML=[1,2,3,4,5,6,7,8].map(v=>`<button class="tapchip${v===stuSem?" on":""}" data-ssem="${v}">Sem ${v}</button>`).join("");
    $("s_sem").querySelectorAll("[data-ssem]").forEach(b=>b.onclick=()=>{ stuSem=+b.dataset.ssem; drawSem(); }); };
  drawSem(); buildStuDoneChips();
  $("s_done_search").addEventListener("input",buildStuDoneChips);
  $("s_cancel").onclick=()=>{ $("studentFormBox").innerHTML=""; stuEditing=null; };
  $("s_save").onclick=()=>{ const name=$("s_name").value.trim(), id=$("s_id").value.trim();
    const errors=[];
    if(!name) errors.push("Student name is required.");
    if(!id) errors.push("Student ID is required.");
    if(id && id!==stuEditing && students.some(x=>x.student_id===id)) errors.push(`Student ID ${id} already exists.`);
    if(errors.length){ $("s_msg").innerHTML=`<div class="err">${errors.map(esc).join("<br>")}</div>`; return; }
    const rec={ student_id:id, name, current_semester:stuSem, completed_courses:[...stuDone] };
    if(stuEditing){ students=students.map(x=>x.student_id===stuEditing?rec:x); currentStudentId=id; }
    else { students.push(rec); currentStudentId=id; }
    $("studentFormBox").innerHTML=""; stuEditing=null; save(); toast(`Student ${name} saved.`); render(); defaultQueryCourse(); renderPrediction(); };
}
function descendantsOf(code){ const rev={}; courses.forEach(c=>c.prerequisites.forEach(p=>{(rev[p]=rev[p]||[]).push(c.code);})); const seen=new Set(), stack=[...(rev[code]||[])]; while(stack.length){ const c=stack.pop(); if(seen.has(c)) continue; seen.add(c); stack.push(...(rev[c]||[])); } return seen; }
function sortedCourses(){ return courses.slice().sort((a,b)=>a.recommended_semester-b.recommended_semester||a.code.localeCompare(b.code)); }

function graphSvg(result){
  if(!courses.length) return `<p class="small" style="padding:18px;text-align:center">Empty graph. Add a node on the left.</p>`;
  const status={}; result.eligible.forEach(a=>status[a.course.code]=["eligible",a.rank]); result.blocked.forEach(a=>status[a.course.code]=["blocked",null]); result.completed.forEach(a=>status[a.course.code]=["completed",null]);
  const colors={completed:["#34d399","#04231a"],eligible:["#fbbf24","#231400"],blocked:["#475569","#e2e8f0"]};
  const R=25,colW=108,rowH=66,pad=18;
  const bySem={}; courses.forEach(c=>{(bySem[c.recommended_semester]=bySem[c.recommended_semester]||[]).push(c);});
  Object.values(bySem).forEach(v=>v.sort((a,b)=>a.code.localeCompare(b.code)));
  const maxRows=Math.max(1,...Object.values(bySem).map(v=>v.length));
  const width=pad*2+8*colW, height=pad*2+18+maxRows*rowH, pos={};
  let svg=`<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Knowledge graph"><defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><polygon points="0 0, 7 3.5, 0 7" fill="#64748b"/></marker></defs>`;
  for(let s=1;s<=8;s++){ const x=pad+(s-1)*colW+colW/2; svg+=`<g class="addsem" data-addsem="${s}"><text x="${x}" y="${pad}" text-anchor="middle" font-size="12" font-weight="700" fill="#9fb0c9">Sem ${s}</text><text x="${x}" y="${pad+13}" text-anchor="middle" font-size="10" font-weight="700" fill="#2dd4bf">+ add</text></g>`; (bySem[s]||[]).forEach((c,i)=>{pos[c.code]={x,y:pad+16+i*rowH+R};}); }
  for(const c of courses) for(const p of c.prerequisites){ if(!pos[p]||!pos[c.code]) continue; const a=pos[p],b=pos[c.code];
    const dx=b.x-a.x, dy=b.y-a.y, len=Math.hypot(dx,dy)||1, ux=dx/len, uy=dy/len;
    const donePath = status[p] && status[p][0]==="completed" && status[c.code][0]==="completed";
    svg+=`<line class="gedge${donePath?" donepath":""}" data-from="${p}" data-to="${c.code}" x1="${a.x+ux*R}" y1="${a.y+uy*R}" x2="${b.x-ux*(R+3)}" y2="${b.y-uy*(R+3)}" stroke="#334155" stroke-width="1.4" marker-end="url(#arr)"/><text class="elabel" data-from="${p}" data-to="${c.code}" x="${(a.x+b.x)/2}" y="${(a.y+b.y)/2-4}" text-anchor="middle">requires</text>`; }
  for(const c of courses){ const p=pos[c.code],st=status[c.code][0],rank=status[c.code][1],[fill,fg]=colors[st];
    const badge = st==="completed" ? "✓" : st==="eligible" ? "#"+rank : "!";
    const shortTitle = c.title.length>17 ? c.title.slice(0,16)+"…" : c.title;
    svg+=`<g class="gnode${selected===c.code?" sel":""}" data-code="${c.code}">${st==="eligible"?`<circle class="pulse-ring" cx="${p.x}" cy="${p.y}" r="${R+6}"/>`:""}<circle cx="${p.x}" cy="${p.y}" r="${R}" fill="${fill}"/><text x="${p.x}" y="${p.y+4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="${fg}">${c.code}</text><circle cx="${p.x+R-4}" cy="${p.y-R+4}" r="9" fill="#0b1220" stroke="#eef4ff" stroke-width="1.2"/><text x="${p.x+R-4}" y="${p.y-R+8}" text-anchor="middle" font-size="9" font-weight="800" fill="#eef4ff">${badge}</text><text x="${p.x}" y="${p.y+R+12}" text-anchor="middle" font-size="8.5" fill="#9fb0c9">${esc(shortTitle)}</text></g>`; }
  return svg+"</svg>";
}
function proofHtml(node,depth){ let h=`<div style="margin-left:${depth*18}px"><span class="${node.success?"pass":"fail"}">[${node.success?"PASS":"FAIL"}]</span> ${esc(node.goal)}${node.detail?" — "+esc(node.detail):""}</div>`; node.children.forEach(ch=>h+=proofHtml(ch,depth+1)); return h; }

function renderPrediction(){
  const type=$("q_type").value, code=$("q_course").value;
  const box=$("prediction");
  if(!courses.length){ box.innerHTML=`<p class="small">Graph is empty. Add nodes first.</p>`; return; }
  const result=advise(courses,profile());
  const find=c=>[...result.eligible,...result.blocked,...result.completed].find(a=>a.course.code===c);
  if(type==="recommend"){
    box.innerHTML=`<div class="pred"><div class="verdict ${result.eligible.length?"yes":"no"}">${result.eligible.length?`Predicted next courses (${result.eligible.length} eligible)`:"No eligible course predicted"}</div>`+
      (result.eligible.length?`<ul>${result.eligible.map(a=>`<li><b>#${a.rank} ${a.course.code} ${esc(a.course.title)}</b> — ${esc(a.reasons[a.reasons.length-1]||"")}</li>`).join("")}</ul><p class="small">Suggested load: ${result.suggested_load.map(a=>a.course.code).join(", ")} (${result.suggested_credits} cr)</p>`:`<p class="small">Complete prerequisites or add nodes/links, then predict again.</p>`)+`</div>`;
    return;
  }
  const a=find(code); if(!a){ box.innerHTML=`<p class="small">Select a course.</p>`; return; }
  if(type==="eligible"){
    if(a.status==="completed"){ box.innerHTML=`<div class="pred"><div class="verdict yes">Already completed — ${code}</div><p class="small">${a.course.code} ${esc(a.course.title)} is in this student's completed courses, so no prediction is needed. Pick another course or use Recommend.</p></div>`; return; }
    const tree=proveEligible(courses,profile(),code);
    box.innerHTML=`<div class="pred"><div class="verdict ${tree.success?"yes":"no"}">${tree.success?`YES — you can take ${code}`:`NO — ${code} is blocked`}</div>
    <p class="small">${a.course.code} ${esc(a.course.title)} · ${a.course.credit_hours} cr · semester ${a.course.recommended_semester}</p>
    <ul>${a.reasons.slice(0,4).map(r=>`<li>${esc(r)}</li>`).join("")}</ul>
    <h3>Proof</h3><div class="proof">${proofHtml(tree,0)}</div></div>`;
  } else if(type==="missing"){
    box.innerHTML=`<div class="pred"><div class="verdict ${a.missing_all.length?"no":"yes"}">${a.missing_all.length?`${a.missing_all.length} missing prerequisite(s) for ${code}`:`Nothing missing for ${code}`}</div>`+
      (a.missing_all.length?`<p class="small">Tap a chip to mark it completed and re-predict:</p><div class="chips">${a.missing_all.map(m=>`<button class="chip" data-done="${m}">✓ ${m}</button>`).join("")}</div><p class="small">Direct: ${a.missing_direct.join(", ")||"—"} · Indirect: ${a.missing_transitive.join(", ")||"—"} · Earliest semester: ${a.earliest_semester}</p>`:`<p class="small">Status: ${a.status}. All prerequisites satisfied.</p>`)+`</div>`;
    box.querySelectorAll("[data-done]").forEach(b=>b.onclick=()=>{ setStudentCompleted(b.dataset.done,true); render(); renderPrediction(); });
  } else if(type==="unlocks"){
    const desc=[...descendantsOf(code)].sort();
    box.innerHTML=`<div class="pred"><div class="verdict yes">${code} unlocks ${desc.length} course(s)</div>`+
      (desc.length?`<div class="chips">${desc.map(d=>`<button class="chip" data-sel="${d}">${d}</button>`).join("")}</div>`:`<p class="small">No course depends on ${code} yet. Add a link to extend the graph.</p>`)+`</div>`;
    box.querySelectorAll("[data-sel]").forEach(b=>b.onclick=()=>{ selected=b.dataset.sel; render(); });
  }
}
function renderNode(result){
  const panel=$("nodePanel"); const c=courses.find(x=>x.code===selected);
  if(!c){ $("nodeCard").style.display="none"; panel.innerHTML=""; return; }
  $("nodeCard").style.display="";
  const a=[...result.eligible,...result.blocked,...result.completed].find(x=>x.course.code===selected);
  const anc=[...ancestorsOf(courses,selected)].sort(), desc=[...descendantsOf(selected)].sort();
  const done=completedSet();
  const chip=code=>`<button class="nchip ${done.has(code)?"done":"miss"}" data-jump="${code}">${done.has(code)?"✓ ":""}${code}</button>`;
  panel.innerHTML=`
    <div class="nhead"><span class="ncode">${c.code}</span><span class="ntitle">${esc(c.title)}</span><span class="pill p-${a.status}">${a.status}${a.rank?" #"+a.rank:""}</span><button class="nclose" id="n_close" title="Close">×</button></div>
    <div class="nmeta">${c.credit_hours} credits · Semester ${c.recommended_semester} · ${c.category} · unlocks ${desc.length} course(s)</div>
    <div class="nlabel">Must complete first (tap to open)</div>
    <div class="tapchips">${anc.length?anc.map(chip).join(""):`<span class="small">Nothing — no prerequisites</span>`}</div>
    <div class="nlabel">Unlocks (tap to open)</div>
    <div class="tapchips">${desc.length?desc.map(chip).join(""):`<span class="small">Nothing yet</span>`}</div>
    <div class="nreason">${esc(a.reasons[0]||"")}</div>
    <div class="row" style="margin-top:8px">
      <button class="btn small" id="n_done">${a.status==="completed"?"Mark not completed":"✓ Mark completed"}</button>
      <button class="btn ghost small" id="n_query">Query</button>
      <button class="btn ghost small" id="n_edit">Edit</button>
      <button class="btn ghost small" id="n_triples">${showTriples?"Hide triples":"Triples"}</button>
      <button class="btn danger small" id="n_delete">Delete</button>
    </div>
    <div id="n_del"></div>
    ${showTriples?`<div class="triples">${triplesFor(courses,c.code).map(esc).join("<br>")}</div>`:""}`;
  panel.querySelectorAll("[data-jump]").forEach(b=>b.onclick=()=>{ selected=b.dataset.jump; render(); });
  $("n_close").onclick=()=>{ selected=null; render(); };
  $("n_done").onclick=()=>{ setStudentCompleted(selected, !completedSet().has(selected)); render(); };
  $("n_edit").onclick=()=>{ startEdit(c); showView("build"); };
  $("n_query").onclick=()=>{ $("q_course").value=selected; $("q_type").value="eligible"; renderPrediction(); showView("query"); };
  $("n_triples").onclick=()=>{ showTriples=!showTriples; renderNode(result); };
  $("n_delete").onclick=()=>{ const dep=descendantsOf(selected).size;
    $("n_del").innerHTML=`<div class="err"><b>Delete ${c.code}?</b> ${dep?`${dep} course(s) depend on it; their links to ${c.code} will be removed.`:"No course depends on it."}<div class="row" style="margin-top:8px"><button class="btn danger small" id="n_delyes">Yes, delete</button><button class="btn ghost small" id="n_delno">Cancel</button></div></div>`;
    $("n_delno").onclick=()=>renderNode(result);
    $("n_delyes").onclick=()=>{ const r=deleteCourse(courses,selected); if(!r.ok){ toast(r.errors[0]); return; }
      courses=r.courses; setStudentCompleted(selected,false); selected=null; showTriples=false; buildBuildPanel();
      toast(`${c.code} deleted${r.removedEdges.length?`; ${r.removedEdges.length} link(s) removed`:""}.`); render(); }; };
}
let formSem=1, formCr=3, formCat="Core", formPre=new Set();
function tapChips(elId, values, current, onPick, fmt){
  $(elId).innerHTML=values.map(v=>`<button class="tapchip${v===current?" on":""}" data-v="${v}">${fmt?fmt(v):v}</button>`).join("");
  $(elId).querySelectorAll(".tapchip").forEach(b=>b.onclick=()=>{ onPick(isNaN(+b.dataset.v)?b.dataset.v:+b.dataset.v); });
}
function buildFormChips(){
  tapChips("f_sem",[1,2,3,4,5,6,7,8],formSem,v=>{formSem=v;buildFormChips();updatePreview();},v=>"Sem "+v);
  tapChips("f_cr",[1,2,3,4,5,6],formCr,v=>{formCr=v;buildFormChips();updatePreview();},v=>v+" cr");
  tapChips("f_cat",["Core","Elective"],formCat,v=>{formCat=v;buildFormChips();updatePreview();});
  buildPreChips();
}
function buildPreChips(){
  const q=($("f_pre_search").value||"").toLowerCase();
  const list=sortedCourses().filter(c=>c.code!==editing && (!q || c.code.toLowerCase().includes(q) || c.title.toLowerCase().includes(q)));
  $("f_pre").innerHTML = list.length? list.map(c=>`<button class="tapchip pre${formPre.has(c.code)?" on":""}" data-pre="${c.code}">${c.code}</button>`).join("") : `<span class="small">No courses match.</span>`;
  $("f_pre").querySelectorAll("[data-pre]").forEach(b=>b.onclick=()=>{ const code=b.dataset.pre; formPre.has(code)?formPre.delete(code):formPre.add(code); buildPreChips(); updatePreview(); });
}
function updatePreview(){
  const code=($("f_code").value.trim().toUpperCase())||"?"; const title=$("f_title").value.trim();
  $("pv_code").textContent=code.slice(0,7);
  $("pv_text").innerHTML=`<b>${esc(code)}</b>${title?" — "+esc(title):""}<br>Semester ${formSem} · ${formCr} cr · ${formCat}<br>${formPre.size?`Links from: ${[...formPre].sort().join(", ")}`:"No prerequisite links"}`;
}
function startEdit(c){
  editing=c.code; $("nodeFormTitle").textContent=`Edit Node ${c.code}`;
  $("f_code").value=c.code; $("f_code").disabled=true; $("f_title").value=c.title;
  formSem=c.recommended_semester; formCr=c.credit_hours; formCat=c.category; formPre=new Set(c.prerequisites);
  $("f_subj").value=c.subjects.join(", "); $("f_pre_search").value="";
  buildFormChips(); updatePreview();
  $("saveNode").textContent="Save Node"; $("cancelNode").style.display=""; $("nodeMsg").innerHTML="";
  $("nodeFormTitle").scrollIntoView({behavior:"smooth"});
}
function resetNodeForm(){
  editing=null; $("nodeFormTitle").textContent="Add Node";
  $("f_code").value=""; $("f_code").disabled=false; $("f_title").value=""; $("f_subj").value=""; $("f_pre_search").value="";
  formSem=1; formCr=3; formCat="Core"; formPre=new Set();
  buildFormChips(); updatePreview();
  $("saveNode").textContent="Add Node to Graph"; $("cancelNode").style.display="none"; $("nodeMsg").innerHTML="";
}
function buildBuildPanel(){
  const opts=sortedCourses().map(c=>`<option value="${c.code}">${c.code} — ${esc(c.title)}</option>`).join("");
  buildPreChips();
  $("link_course").innerHTML=opts; $("link_pre").innerHTML=opts; $("q_course").innerHTML=opts;
  /* interests removed in v6 */
}
function courseStatusMap(result){ const m={}; [...result.eligible,...result.blocked,...result.completed].forEach(x=>m[x.course.code]=x); return m; }
function renderCourses(result){
  const sm=courseStatusMap(result), done=completedSet();
  const q=($("cSearch").value||"").toLowerCase(), sem=$("cSem").value, cat=$("cCat").value, st=$("cStatus").value;
  const rows=courses.filter(c=>(!q||c.code.toLowerCase().includes(q)||c.title.toLowerCase().includes(q))&&(!sem||c.recommended_semester===+sem)&&(!cat||c.category===cat)&&(!st||(sm[c.code]&&sm[c.code].status===st)))
    .sort((a,b)=>a.recommended_semester-b.recommended_semester||a.code.localeCompare(b.code));
  $("courseRows").innerHTML=rows.length?rows.map(c=>{ const a=sm[c.code]||{status:"blocked"};
    return `<tr><td><b>${c.code}</b></td><td>${esc(c.title)}</td><td>${c.recommended_semester}</td><td>${c.credit_hours}</td><td>${c.category}</td><td>${c.prerequisites.join(", ")||"—"}</td><td>${descendantsOf(c.code).size}</td><td><span class="pill p-${a.status}">${a.status}${a.rank?" #"+a.rank:""}</span></td>
    <td><div class="acts"><button class="actbtn${done.has(c.code)?" doneon":""}" data-act="done" data-code="${c.code}">${done.has(c.code)?"✓ Done":"Mark done"}</button><button class="actbtn" data-act="edit" data-code="${c.code}">Edit</button><button class="actbtn" data-act="dup" data-code="${c.code}">Duplicate</button><button class="actbtn del" data-act="del" data-code="${c.code}">Delete</button></div></td></tr>`; }).join("")
    : `<tr><td colspan="9" class="small">No courses match. Clear the filters or add a course.</td></tr>`;
  $("courseRows").querySelectorAll("[data-act]").forEach(b=>b.onclick=()=>{
    const code=b.dataset.code, act=b.dataset.act, c=courses.find(x=>x.code===code);
    if(act==="done"){ setStudentCompleted(code,!completedSet().has(code)); render(); renderPrediction(); }
    else if(act==="edit"){ startEdit(c); showView("build"); }
    else if(act==="dup"){ let n=2, nc=code+"-"+n; while(courses.some(x=>x.code===nc)){ n++; nc=code+"-"+n; }
      const r=addCourse(courses,{...c,code:nc,title:c.title+" (copy)",prerequisites:[...c.prerequisites]});
      if(!r.ok){ $("cMsg").innerHTML=`<div class="err">${esc(r.errors[0])}</div>`; return; }
      courses=r.courses; buildBuildPanel(); render(); renderPrediction(); toast(`${nc} created as a copy of ${code}. Edit it in Build Graph.`); }
    else if(act==="del"){ const dep=descendantsOf(code).size;
      $("cMsg").innerHTML=`<div class="err"><b>Delete ${code}?</b> ${dep?`${dep} course(s) depend on it; their links to ${code} will be removed.`:"No course depends on it."}<div class="row" style="margin-top:8px"><button class="btn danger small" id="c_delyes">Yes, delete</button><button class="btn ghost small" id="c_delno">Cancel</button></div></div>`;
      $("c_delno").onclick=()=>{ $("cMsg").innerHTML=""; };
      $("c_delyes").onclick=()=>{ const r=deleteCourse(courses,code); if(!r.ok){ toast(r.errors[0]); return; }
        courses=r.courses; setStudentCompleted(code,false); if(selected===code) selected=null; buildBuildPanel(); $("cMsg").innerHTML=""; render(); renderPrediction(); toast(`${code} deleted.`); }; }
  });
}
function renderLinks(){
  const edges=[]; courses.forEach(c=>c.prerequisites.forEach(p=>edges.push([p,c.code])));
  edges.sort((a,b)=>a[1].localeCompare(b[1])||a[0].localeCompare(b[0]));
  $("lm_count").textContent=edges.length+" link(s) in the graph";
  $("linkList").innerHTML=edges.length?edges.map(([p,c])=>`<div class="linkrow"><span>${p}</span><span class="arr">→ must complete before →</span><span>${c}</span></div>`).join(""):`<p class="small">No links yet. Add the first prerequisite link above.</p>`;
  const opts=courses.map(c=>`<option value="${c.code}">${c.code} — ${esc(c.title)}</option>`).join("");
  const keep=(id)=>{ const el=$(id), v=el.value; el.innerHTML=opts; if(courses.some(c=>c.code===v)) el.value=v; };
  keep("lm_course"); keep("lm_pre");
}
function renderQuickDone(){
  const q=($("quickSearch").value||"").toLowerCase(), done=completedSet();
  const list=courses.filter(c=>!q||c.code.toLowerCase().includes(q)||c.title.toLowerCase().includes(q)).sort((a,b)=>a.code.localeCompare(b.code));
  $("quickDone").innerHTML=list.length?list.map(c=>`<button class="tapchip${done.has(c.code)?" on":""}" data-qdone="${c.code}">${done.has(c.code)?"✓ ":""}${c.code}</button>`).join(""):`<span class="small">No courses match.</span>`;
  $("quickDone").querySelectorAll("[data-qdone]").forEach(b=>b.onclick=()=>{ setStudentCompleted(b.dataset.qdone,!completedSet().has(b.dataset.qdone)); render(); renderPrediction(); });
}
function render(){
  const result=advise(courses,profile());
  renderStudentBar(result); save();
  const edges=courses.reduce((s,c)=>s+c.prerequisites.length,0);
  let transitive=0; courses.forEach(c=>transitive+=ancestorsOf(courses,c.code).size);
  $("stats").innerHTML=`<span class="stat">${transitive} transitive links</span><span class="stat">${result.trace.length} rule firings</span>`;
  const pct=courses.length?Math.round(result.completed.length/courses.length*100):0;
  $("kpis").innerHTML=`<div class="kpi teal"><div class="num">${courses.length}</div><div class="lbl">Courses</div></div><div class="kpi slate"><div class="num">${edges}</div><div class="lbl">Prerequisite links</div></div><div class="kpi amber"><div class="num">${result.eligible.length}</div><div class="lbl">Can take now</div></div><div class="kpi green"><div class="num">${result.completed.length}</div><div class="lbl">Completed</div></div><div class="kpi teal"><div class="num">${pct}%</div><div class="lbl">Degree progress</div></div>`;
  $("graphBox").innerHTML=graphSvg(result);
  document.querySelectorAll(".gnode").forEach(g=>g.onclick=()=>{ selected=g.dataset.code; showTriples=false; render(); });
  document.querySelectorAll(".addsem").forEach(g=>g.onclick=()=>{ formSem=+g.dataset.addsem; buildFormChips(); updatePreview(); $("f_code").focus(); $("nodeFormTitle").scrollIntoView({behavior:"smooth"}); toast(`Adding a node in Semester ${formSem}. Type the code and title.`); });
  if(selected && courses.some(c=>c.code===selected)){ const anc=ancestorsOf(courses,selected), desc=descendantsOf(selected);
    document.querySelectorAll(".gnode").forEach(g=>{ const code=g.dataset.code; g.classList.toggle("dim", !(code===selected||anc.has(code)||desc.has(code))); });
    document.querySelectorAll(".gedge").forEach(e=>{ const onPath=(e.dataset.to===selected&&anc.has(e.dataset.from))||(anc.has(e.dataset.to)&&anc.has(e.dataset.from))||e.dataset.from===selected; e.classList.toggle("hot",onPath); e.classList.toggle("dim",!onPath); });
    document.querySelectorAll(".elabel").forEach(e=>{ const onPath=(e.dataset.to===selected&&anc.has(e.dataset.from))||(anc.has(e.dataset.to)&&anc.has(e.dataset.from))||e.dataset.from===selected; e.classList.toggle("hot",onPath); }); }
  renderNode(result);
  renderCourses(result); renderLinks(); renderQuickDone();
}
function defaultQueryCourse(){ const r=advise(courses,profile()); if(r.eligible[0]) $("q_course").value=r.eligible[0].course.code; }
function selectStudent(id){ currentStudentId=id; selected=null; save(); render(); defaultQueryCourse(); renderPrediction(); }
function init(){
  loadSaved();
  buildFormChips(); updatePreview();
  $("f_code").addEventListener("input",updatePreview); $("f_title").addEventListener("input",updatePreview);
  $("f_pre_search").addEventListener("input",buildPreChips);
  $("studentSel").onchange=()=>selectStudent($("studentSel").value);
  $("studentSearch").addEventListener("input",()=>render());
  $("reportBtn").onclick=()=>{ const md=buildStudentReport(courses,profile());
    const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([md],{type:"text/markdown"}));
    a.download=`coursecompass-${curStudent().student_id}-report.md`; a.click(); URL.revokeObjectURL(a.href); toast("Student report downloaded."); };
  $("exportBtn").onclick=()=>{ const data=JSON.stringify({ app:"CourseCompass", version:6, courses, students, currentStudentId },null,2);
    const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([data],{type:"application/json"}));
    a.download="coursecompass-data.json"; a.click(); URL.revokeObjectURL(a.href); toast("Data exported — keep this file as your backup."); };
  $("importBtn").onclick=()=>$("importFile").click();
  $("importFile").onchange=()=>{ const f=$("importFile").files[0]; if(!f) return;
    f.text().then(t=>{ try{ const d=JSON.parse(t);
      if(!Array.isArray(d.courses)||!Array.isArray(d.students)||!d.students.length) throw new Error("bad file");
      courses=d.courses; students=d.students; currentStudentId=d.currentStudentId||students[0].student_id;
      if(!students.some(s=>s.student_id===currentStudentId)) currentStudentId=students[0].student_id;
      selected=null; buildBuildPanel(); save(); render(); renderPrediction(); toast("Data imported.");
    }catch(e){ toast("Import failed: not a CourseCompass data file."); } }); };
  $("newStudentBtn").onclick=()=>openStudentForm(null);
  $("editStudentBtn").onclick=()=>openStudentForm(currentStudentId);
  $("deleteStudentBtn").onclick=()=>{ if(students.length<=1){ toast("Keep at least one student."); return; }
    const s=curStudent();
    $("studentFormBox").innerHTML=`<div class="err"><b>Delete student ${esc(s.name)} (${esc(s.student_id)})?</b> Their completed-course record will be removed.<div class="row" style="margin-top:8px"><button class="btn danger small" id="delStuYes">Yes, delete</button><button class="btn ghost small" id="delStuNo">Cancel</button></div></div>`;
    $("delStuNo").onclick=()=>{ $("studentFormBox").innerHTML=""; };
    $("delStuYes").onclick=()=>{ students=students.filter(x=>x.student_id!==currentStudentId); currentStudentId=students[0].student_id; $("studentFormBox").innerHTML=""; save(); toast(`Student ${s.name} deleted.`); render(); renderPrediction(); }; };
  $("sampleStudentsBtn").onclick=()=>{ students=DATA.students.map(s=>({ student_id:s.student_id, name:s.name, current_semester:s.current_semester, completed_courses:[...s.completed_courses] })); currentStudentId=students[1].student_id; save(); toast("Sample students restored."); render(); renderPrediction(); };
  $("graphSearch").addEventListener("input",()=>{ const q=$("graphSearch").value.trim().toLowerCase(); if(!q) return;
    const hit=sortedCourses().find(c=>c.code.toLowerCase()===q)||sortedCourses().find(c=>c.code.toLowerCase().includes(q)||c.title.toLowerCase().includes(q));
    if(hit){ selected=hit.code; render(); } });
  $("saveNode").onclick=()=>{ const input={ code:$("f_code").value, title:$("f_title").value, credit_hours:$("f_cr").value,
      recommended_semester:$("f_sem").value, department:"Computer Science", category:$("f_cat").value,
      subjects:$("f_subj").value.split(",").map(s=>s.trim()).filter(Boolean),
      prerequisites:[...document.querySelectorAll(".f_pre:checked")].map(cb=>cb.value), programs:["BS Artificial Intelligence"] };
    input.credit_hours=formCr; input.recommended_semester=formSem; input.category=formCat; input.prerequisites=[...formPre];
    const r = editing? updateCourse(courses,editing,input) : addCourse(courses,input);
    if(!r.ok){ $("nodeMsg").innerHTML=`<div class="err">${r.errors.map(esc).join("<br>")}</div>`; return; }
    courses=r.courses; selected=input.code.trim().toUpperCase(); const wasEdit=!!editing;
    buildBuildPanel(); resetNodeForm(); toast(wasEdit?`Node ${selected} saved.`:`Node ${selected} added — graph extended.`); render(); };
  $("cancelNode").onclick=resetNodeForm;
  $("addLink").onclick=()=>{ const r=addPrerequisite(courses,$("link_course").value,$("link_pre").value);
    $("linkMsg").innerHTML=r.ok?`<div class="ok">Link added: ${$("link_course").value} ← ${$("link_pre").value}</div>`:`<div class="err">${r.errors.map(esc).join("<br>")}</div>`;
    if(r.ok){ courses=r.courses; render(); } };
  ["cSearch","cSem","cCat","cStatus"].forEach(id=>$(id).oninput=()=>render());
  $("cAddBtn").onclick=()=>{ resetNodeForm(); showView("build"); $("f_code").focus(); };
  $("lm_add").onclick=()=>{ const c=$("lm_course").value, p=$("lm_pre").value; if(!c||!p) return;
    const r=addPrerequisite(courses,c,p); if(!r.ok){ $("lmMsg").innerHTML=`<div class="err">${esc(r.errors[0])}</div>`; return; }
    courses=r.courses; $("lmMsg").innerHTML=""; buildBuildPanel(); render(); renderPrediction(); toast(`Link ${p} → ${c} added.`); };
  $("quickSearch").oninput=()=>renderQuickDone();
  $("dupStudentBtn").onclick=()=>{ const s=curStudent(); let n=2, nid=s.student_id+"-"+n; while(students.some(x=>x.student_id===nid)){ n++; nid=s.student_id+"-"+n; }
    students.push({student_id:nid,name:s.name+" (copy)",current_semester:s.current_semester,completed_courses:[...s.completed_courses]}); currentStudentId=nid; save(); render(); renderPrediction(); toast(`Student duplicated as ${nid}.`); };
  $("clearProgressBtn").onclick=()=>{ const s=curStudent();
    $("quickMsg").innerHTML=`<div class="err"><b>Clear all completed courses for ${esc(s.name)}?</b><div class="row" style="margin-top:8px"><button class="btn danger small" id="cp_yes">Yes, clear</button><button class="btn ghost small" id="cp_no">Cancel</button></div></div>`;
    $("cp_no").onclick=()=>{ $("quickMsg").innerHTML=""; };
    $("cp_yes").onclick=()=>{ s.completed_courses=[]; save(); $("quickMsg").innerHTML=""; render(); renderPrediction(); toast(`Progress cleared for ${s.name}.`); }; };
  $("emptyBtn").onclick=()=>{ courses=[]; selected=null; resetNodeForm(); buildBuildPanel(); render(); renderPrediction(); toast("Empty graph. Add your first node."); };
  $("sampleBtn").onclick=()=>{ courses=clone(DATA.courses); selected=null; resetNodeForm(); buildBuildPanel(); render(); renderPrediction(); toast("Sample graph loaded (27 nodes)."); };
  $("exportCsvBtn").onclick=()=>{ const head="code,title,credit_hours,recommended_semester,department,programs,prerequisites,subjects,category";
    const rows=courses.map(c=>[c.code,`"${c.title.replace(/"/g,'""')}"`,c.credit_hours,c.recommended_semester,c.department,c.programs.join(";"),c.prerequisites.join(";"),c.subjects.join(";"),c.category].join(","));
    const blob=new Blob([[head,...rows].join("\n")],{type:"text/csv"}); const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download="courses_edited.csv"; a.click(); URL.revokeObjectURL(a.href); toast("Graph exported as CSV."); };
  $("q_type").onchange=()=>{ $("q_course_wrap").style.display=$("q_type").value==="recommend"?"none":""; };
  $("predictBtn").onclick=renderPrediction;
  buildBuildPanel(); render(); defaultQueryCourse(); renderPrediction();
}
init();
</script>
</body>
</html>
"""


def main() -> None:
    data = load_data()
    advisor_js = (HERE / "advisor.js").read_text(encoding="utf-8")
    (HERE / "data.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    html = (TEMPLATE
            .replace("__DATA_JSON__", json.dumps(data))
            .replace("__ADVISOR_JS__", advisor_js))
    out = HERE / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Demo v6 written: {out} ({out.stat().st_size} bytes)")
    print(f"  courses={len(data['courses'])} students={len(data['students'])} "
          f"subjects={len(data['subjects'])}")


if __name__ == "__main__":
    main()
