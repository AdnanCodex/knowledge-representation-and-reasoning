# CourseCompass — Smart University Course Advisor

A Knowledge Representation and Reasoning (KRR) project by **Muhammad Adnan**.
CourseCompass answers *"Can I take this course?"* by logical inference over a
prerequisite knowledge base — every verdict comes with its exact reason and a
step-by-step proof. No machine learning, no guesswork.

- **Live web app:** https://coursecompass-psi.vercel.app
- **Windows app:** download `CourseCompass-Setup.exe` from the
  [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0)
  — single-file installer, per-user, no admin needed
  (SmartScreen: **More info → Run anyway**)

## Features

- **Home** — short summary of all screens: progress, courses ready to take
  now, and a course map with nodes and prerequisite arrows
  (green = done, orange = ready, grey = locked)
- **Students** — progress tracking, course-name/code toggle, PDF report,
  backup download and student import
- **All Courses** — compact table with Semester / Status / Type dropdown
  filters and prerequisite-link management; course data is edited only
  from this screen
- **Check a Course** — full-width Query → Prediction: *Can I take it? /
  Missing prerequisites? / Recommend courses / What does it unlock?* —
  with ranked recommendations and a concise proof for every answer
- All data is stored in the browser database (IndexedDB) with Undo, and
  moves between devices through Download backup → Restore backup

## Folder structure

```
4-project/
├── README.md
├── knowledge-base/
│   ├── fol/
│   │   └── rules-fol.md            Rules R1–R8 in First Order Logic
│   ├── prolog/
│   │   ├── courses.pl              Course facts (27 courses)
│   │   ├── prerequisites.pl        Prerequisite facts (39 links)
│   │   ├── rules.pl                Inference rules R1–R8
│   │   └── queries.pl              Student facts + sample queries
│   └── protege/
│       ├── coursecompass.owl       OWL ontology for Protégé
│       └── ontology-notes.md       Classes and properties explained
├── database/
│   ├── schema.sql                  Tables: students, courses,
│   │                               prerequisites, student_progress
│   ├── seed-data.sql               Sample data (27 courses, 5 students)
│   └── database-notes.md           How the app stores the same data
├── reasoning-engine/
│   ├── engine.js                   Executable rules R1–R8
│   └── proof.js                    Step-by-step proof builder
├── web/
│   ├── index.html                  Website (deployed on Vercel)
│   ├── manifest.webmanifest
│   ├── icons/                      App icons (192 / 512)
│   ├── robots.txt
│   ├── sitemap.xml
│   └── vercel.json
├── desktop/
│   ├── main.js                     Windows app window (Electron)
│   ├── package.json
│   ├── installer.nsi               Single Setup.exe installer script
│   └── README.md                   Download and rebuild notes
└── docs/
    ├── viva-prep.md                Viva questions and demo flow
    ├── design-notes.md             Design decisions
    └── user-guide.md               How to use the app
```

## How each part works

The same 27 courses and 39 prerequisite links exist identically in every
representation, so the project shows one knowledge base in four forms:

- **Prolog** (`knowledge-base/prolog/`) — courses and prerequisites are
  facts; eligibility, missing prerequisites, recommendations and unlocks
  are rules. Eligibility is negation as failure: a course can be taken
  when no required prerequisite is missing.
- **Protégé / OWL** (`knowledge-base/protege/`) — `Course` and `Student`
  classes with a transitive `hasPrerequisite` property, so a reasoner
  (HermiT/Pellet) infers the full prerequisite chain by itself.
- **First Order Logic** (`knowledge-base/fol/`) — the same rules R1–R8
  written in formal FOL notation.
- **Database** (`database/`) — the relational form of the data. In the
  shipped web and Windows app the same records live in IndexedDB, so
  everything works offline with no server.
- **Reasoning engine** (`reasoning-engine/`) — rules R1–R8 in JavaScript:
  transitive prerequisites, missing, eligible/locked, semester fit,
  unlock value, core priority, broken-record detection, and ranking.
  `proof.js` turns each inference into the step-by-step explanation the
  app shows.
- **Web** (`web/`) — the white/orange website, deployed on Vercel at the
  live link above.
- **Windows app** (`desktop/`) — the same website in its own Electron
  window, installed by the single-file `CourseCompass-Setup.exe` from
  the Releases page. Data persists on the laptop; PDF and backup
  downloads get a Save dialog.

## Run / build

- **Web:** open the [live link](https://coursecompass-psi.vercel.app),
  or open `web/index.html` in a browser.
- **Windows:** download and run `CourseCompass-Setup.exe` from the
  [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0).
  To rebuild it, see [`desktop/README.md`](desktop/README.md).
- **Database:**
  ```bash
  sqlite3 coursecompass.db < database/schema.sql
  sqlite3 coursecompass.db < database/seed-data.sql
  ```
- **Prolog:** load `knowledge-base/prolog/courses.pl`,
  `prerequisites.pl`, `rules.pl` and `queries.pl` in SWI-Prolog, then run
  the sample queries in `queries.pl`.
- **Ontology:** open `knowledge-base/protege/coursecompass.owl` in
  Protégé and start a reasoner to see the inferred prerequisite chains.

## Author

**Muhammad Adnan** — BS Artificial Intelligence, Hazara University, Mansehra
