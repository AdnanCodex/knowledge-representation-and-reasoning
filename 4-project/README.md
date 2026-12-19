<p align="center">
  <img src="logo.svg" alt="CourseCompass logo" width="420">
</p>

# CourseCompass: Smart University Course Advisor

CourseCompass is a Smart University Course Advisor and course prerequisite checker. I built it for my Knowledge Representation and Reasoning course. The knowledge base is written in Prolog, and the same courses are also modelled as a Protégé ontology.

The idea is simple. A student selects a course and asks, can I take this course? The app checks the prerequisites and gives a clear answer with the reason. It also shows which courses are ready to take, which ones are still locked, and what a course will unlock later.

There is no machine learning in it. Everything works on facts and rules, the same way we studied in class.

## Live website

You can try the web app here: https://coursecompass-psi.vercel.app

## Windows app

I also made a Windows version of the same app. Download `CourseCompass-Setup.exe` from the [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0) and run it. It installs like a normal Windows program and works offline.

## How it works

The knowledge base has facts about 27 courses and 39 prerequisite links between them. The Prolog rules use these facts to find missing prerequisites, check if a student is eligible for a course, and recommend the next courses. The Protégé ontology holds the same knowledge in OWL form, with courses, students and prerequisites as classes.

The database folder has the SQL schema and the sample data, with 27 courses and 5 students. The web app saves students and courses in the browser, so your data stays on your own device.

## Project structure

```
4-project/
├── README.md
├── logo.svg
├── knowledge-base/
│   ├── courses.pl          Prolog facts: courses and prerequisites
│   ├── rules.pl            Prolog rules for eligibility and recommendation
│   └── coursecompass.owl   Protégé ontology
├── database/
│   ├── schema.sql          table structure
│   └── seed-data.sql       sample courses and students
├── web/
│   └── index.html          the website
└── desktop/
    ├── main.js             Windows app window
    ├── package.json
    └── installer.nsi       script that builds the Setup file
```

## Created by

Created by Muhammad Adnan, BS Artificial Intelligence student at Hazara University, Mansehra.
