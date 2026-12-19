<p align="center">
  <img src="logo.svg" alt="CourseCompass logo, Smart University Course Advisor animated compass" width="520">
</p>

<p align="center">
  <img src="banner.svg" alt="CourseCompass course route animation, done to ready to locked courses" width="720">
</p>

<h1 align="center">CourseCompass: Smart University Course Advisor</h1>

<p align="center">
  A rule-based course prerequisite checker and student course advisor built with
  Knowledge Representation and Reasoning, Prolog, a Protégé OWL ontology,
  First Order Logic rules, a SQL database and a JavaScript reasoning engine.
</p>

<p align="center">
  <a href="https://coursecompass-psi.vercel.app"><img src="https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="CourseCompass live demo on Vercel"></a>
  <a href="https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0"><img src="https://img.shields.io/badge/Windows%20App-Download%20Setup.exe-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Download CourseCompass Windows app"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Knowledge%20Base-Prolog-orange?style=flat-square" alt="Prolog knowledge base">
  <img src="https://img.shields.io/badge/Ontology-Prot%C3%A9g%C3%A9%20OWL-blue?style=flat-square" alt="Protégé OWL ontology">
  <img src="https://img.shields.io/badge/Reasoning-Rule%20Based-green?style=flat-square" alt="Rule based reasoning">
  <img src="https://img.shields.io/badge/Database-SQL%20%2B%20IndexedDB-lightgrey?style=flat-square" alt="SQL and IndexedDB database">
  <img src="https://img.shields.io/badge/Web-JavaScript-yellow?style=flat-square&logo=javascript&logoColor=black" alt="JavaScript web app">
  <img src="https://img.shields.io/badge/Desktop-Electron-47848F?style=flat-square&logo=electron&logoColor=white" alt="Electron desktop app">
</p>

## Table of Contents

- [Overview](#overview)
- [Live Demo and Windows App](#live-demo-and-windows-app)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [How It Works](#how-it-works)
- [Sample Prolog Query](#sample-prolog-query)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Roadmap](#roadmap)
- [Author](#author)

## Overview

CourseCompass is a Smart University Course Advisor and course prerequisite checker. I built it for my Knowledge Representation and Reasoning course at Hazara University.

The idea is simple. A student selects a course and asks, can I take this course? The app checks the prerequisites and gives a clear answer with the reason and a step by step proof. It also shows which courses are done, which ones are ready to take, which ones are still locked, and what a course will unlock later.

There is no machine learning model in this project. Every answer comes from facts and rules, the same way we studied knowledge representation in class. The knowledge base is written in Prolog, the same courses are modelled as a Protégé OWL ontology, and the rules are also written in First Order Logic.

## Live Demo and Windows App

| Platform | Link |
| --- | --- |
| **Web app (live demo)** | https://coursecompass-psi.vercel.app |
| **Windows desktop app** | [Download CourseCompass-Setup.exe](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0) |

The web app runs in the browser on phone and laptop. The Windows version is the same app in its own window. It installs like a normal Windows program and works offline.

## Key Features

| Feature | What it does |
| --- | --- |
| **Course prerequisite checker** | Select a student and a course. The app answers yes or not yet, with the exact reason. |
| **Step by step proof** | Every answer shows the rule chain behind it, so the result is easy to explain in a viva. |
| **Missing prerequisites** | Lists all missing courses, including indirect ones through the prerequisite chain. |
| **Course recommendations** | Ranks the ready courses for the next semester by semester fit, core courses and unlock value. |
| **Course map** | Shows all courses as nodes with prerequisite arrows, coloured done, ready and locked. |
| **Student progress tracking** | Add students, mark completed courses, and see progress semester by semester. |
| **Course management** | Add, edit and delete courses and prerequisite links from the All Courses screen. |
| **PDF student report** | Generates a clean PDF report with progress, ready courses and completed courses. |
| **Local database storage** | All data is saved on your own device in IndexedDB. Backup download and restore is built in. |
| **Web and Windows app** | One design and one reasoning engine, available as a website and as a Windows Setup file. |

## Tech Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Knowledge base | **Prolog** | Course facts, prerequisite facts, eligibility and recommendation rules |
| Ontology | **Protégé, OWL** | The same courses and relations modelled as classes and properties |
| Logic | **First Order Logic** | The reasoning rules written in formal logic notation |
| Database | **SQL schema, IndexedDB** | Students, courses, prerequisites and progress tables, saved locally in the app |
| Reasoning engine | **JavaScript** | The Prolog rules running in the browser, with proof generation |
| Web app | **HTML, CSS, JavaScript, Vercel** | Responsive website with SEO meta tags, manifest, robots and sitemap |
| Desktop app | **Electron, NSIS** | Windows window and single file Setup installer |

## How It Works

The knowledge base holds facts about 27 courses and 39 prerequisite links between them, with 5 sample students. The reasoning works in four steps:

1. **Facts.** Courses, prerequisites and completed courses are stored as facts in Prolog, rows in the SQL database, and individuals in the OWL ontology.
2. **Rules.** Rules check if all prerequisites of a course are completed, find missing courses through the full chain, and rank ready courses for recommendation.
3. **Proof.** For every answer, the engine builds a short step by step proof that shows which facts and rules were used.
4. **Interface.** The web and Windows apps run the same JavaScript reasoning engine, so both give the same answers and the same proof.

## Sample Prolog Query

Load the knowledge base in SWI-Prolog and ask if a student can take Artificial Intelligence:

```prolog
?- [courses, prerequisites, rules, queries].

?- eligible(bsai_2024_017, cs501).
true.

?- missing_list(bsai_2024_017, cs601, M).
M = [cs501, cs502].
```

The first query checks eligibility for CS501 Artificial Intelligence. The second one shows that Deep Learning (CS601) is locked because CS501 and CS502 are still missing. More sample queries with expected answers are in `knowledge-base/prolog/queries.pl`.

## Project Structure

```
4-project/
├── README.md
├── logo.svg                  animated logo
├── banner.svg                animated course route
├── knowledge-base/
│   ├── prolog/
│   │   ├── courses.pl        course facts
│   │   ├── prerequisites.pl  prerequisite facts
│   │   ├── rules.pl          eligibility and recommendation rules
│   │   └── queries.pl        sample queries with answers
│   ├── protege/
│   │   └── coursecompass.owl Protégé OWL ontology
│   └── fol/
│       └── rules-fol.md      the rules in First Order Logic
├── database/
│   ├── schema.sql            table structure
│   └── seed-data.sql         sample courses and students
├── reasoning-engine/
│   ├── engine.js             the rules running in JavaScript
│   └── proof.js              step by step proof for each answer
├── web/
│   ├── index.html            the website
│   ├── manifest.webmanifest
│   ├── icons/                app icons
│   ├── vercel.json
│   ├── robots.txt
│   └── sitemap.xml
└── desktop/
    ├── main.js               Windows app window
    ├── package.json
    └── installer.nsi         script that builds the Setup file
```

## Getting Started

**Use the live website.** Open https://coursecompass-psi.vercel.app in any browser. No install needed.

**Use the Windows app.** Download `CourseCompass-Setup.exe` from the [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0), run it, and open CourseCompass from the Desktop icon.

**Run the web app locally.** Clone this repository and open `4-project/web/index.html` in a browser, or serve the folder:

```bash
cd 4-project/web
python -m http.server 8000
```

**Load the database.** The schema and sample data work in SQLite, MySQL and PostgreSQL:

```bash
sqlite3 coursecompass.db < database/schema.sql
sqlite3 coursecompass.db < database/seed-data.sql
```

**Run the Prolog knowledge base.** With SWI-Prolog installed:

```bash
cd 4-project/knowledge-base/prolog
swipl
?- [courses, prerequisites, rules, queries].
```

## Roadmap

- Connect a server database with login, so student data syncs between phone, laptop and the Windows app.
- Replace the sample courses with the confirmed Hazara University BS Artificial Intelligence curriculum.
- Add more sample students and elective course groups.

## Author

Created by **Muhammad Adnan**, BS Artificial Intelligence student at Hazara University, Mansehra.

- GitHub: https://github.com/AdnanCodex
- LinkedIn: https://www.linkedin.com/in/adnan-ai

Keywords: Smart University Course Advisor, course prerequisite checker, Knowledge Representation and Reasoning, Prolog knowledge base, Protégé OWL ontology, First Order Logic, rule based reasoning, student course recommendation, academic advising system, BS Artificial Intelligence project.
