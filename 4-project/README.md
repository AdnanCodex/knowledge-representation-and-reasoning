# CourseCompass — Smart University Course Advisor

A Knowledge Representation and Reasoning (KRR) project by **Muhammad Adnan**.
CourseCompass answers *"Can I take this course?"* by logical inference over a
prerequisite knowledge base — every verdict comes with its exact reason and a
step-by-step proof. No machine learning, no guesswork.

- **Live web app:** https://coursecompass-psi.vercel.app
- **Windows app:** download `CourseCompass-Setup.exe` from the
  [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases)
  (single-file installer, per-user, no admin; SmartScreen: More info → Run anyway)

## What it does

- Home summary with progress, ready courses, and a course map (nodes + prerequisite arrows)
- Students: progress tracking, course-name/code toggle, PDF report, backup export/import
- All Courses: compact table, Semester/Status/Type filters, prerequisite-link management
  (course data is edited only from this screen)
- Check a Course: full-width Query → Prediction — *Can I take it? / Missing
  prerequisites? / Recommend courses / What does it unlock?* — with ranked
  recommendations and concise proofs
- All CRUD stored in IndexedDB with Undo; works offline after first load

## Structure

```
4-project/
├── knowledge-base/     FOL rules, Prolog facts+rules+queries, Protégé OWL ontology
├── database/           SQL schema + seed (27 courses, 39 links, 5 students)
├── reasoning-engine/   Executable rules R1–R8 (engine.js) + proof builder
├── web/                Website deployed on Vercel (index.html, manifest, icons)
├── desktop/            Windows Electron app source + NSIS installer script
├── docs/               Viva prep, design notes, user guide
└── tests/              Engine test suite (node tests/engine-tests.js — 11/11)
```

The same 27 courses and 39 prerequisite links exist identically in the Prolog
facts, the OWL ontology, the SQL seed, and the app. Rules R1–R8 (transitive
prerequisites, missing, eligible/locked, semester fit, unlock value, core
priority, broken-record detection, ranking) are written in FOL, Prolog, OWL,
and JavaScript.

## Run / build

- **Web:** open `web/index.html`, or use the live link above.
- **Tests:** `node tests/engine-tests.js`
- **Database:** `sqlite3 coursecompass.db < database/schema.sql` then
  `sqlite3 coursecompass.db < database/seed-data.sql`
- **Prolog:** load `knowledge-base/prolog/courses.pl`, `prerequisites.pl`,
  `rules.pl`, `queries.pl` in SWI-Prolog and run the sample queries.
- **Ontology:** open `knowledge-base/protege/coursecompass.owl` in Protégé.
- **Desktop:** see `desktop/README.md`.
