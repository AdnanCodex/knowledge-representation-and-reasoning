<p align="center">
  <img src="logo.svg" alt="CourseCompass logo, animated compass" width="520">
</p>

<p align="center">
  <img src="banner.svg" alt="Animated course route from done to ready to locked" width="720">
</p>

<p align="center">
  <a href="https://coursecompass-psi.vercel.app"><b>Open the live website</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0"><b>Download the Windows app</b></a>
</p>

# CourseCompass: Smart University Course Advisor

CourseCompass is a Smart University Course Advisor and course prerequisite checker. I built it for my Knowledge Representation and Reasoning course. The knowledge base is written in Prolog, the same courses are modelled as a Protégé ontology, and the rules are also written in First Order Logic.

The idea is simple. A student selects a course and asks, can I take this course? The app checks the prerequisites and gives a clear answer with the reason and a step by step proof. It also shows which courses are done, which ones are ready to take, which ones are still locked, and what a course will unlock later.

There is no machine learning in it. Everything works on facts and rules, the same way we studied in class.

## Try it

The web app is live here: https://coursecompass-psi.vercel.app

I also made a Windows version of the same app. Download `CourseCompass-Setup.exe` from the [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0) and run it. It installs like a normal Windows program and works offline.

## What the app does

You can add students and mark the courses they have completed. For any course, the app tells you if the student can take it now, which prerequisites are missing, and what it will unlock. It can also recommend the next courses for the coming semester and make a PDF report for a student. Course data is edited only from the All Courses screen, and everything is saved in the browser on your own device.

## How it works

The knowledge base holds facts about 27 courses and 39 prerequisite links between them, with 5 sample students. The Prolog rules use these facts to find missing prerequisites, check eligibility and recommend courses. The Protégé ontology holds the same knowledge in OWL form. The reasoning engine is the same logic written in JavaScript, so the web and Windows apps can run it and show the proof. The database folder has the SQL schema and sample data with the same 27 courses and 5 students.

## Source code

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
│   │   └── coursecompass.owl Protégé ontology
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

## Created by

Created by Muhammad Adnan, BS Artificial Intelligence student at Hazara University, Mansehra.
