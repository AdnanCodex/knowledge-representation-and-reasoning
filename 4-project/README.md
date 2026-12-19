# CourseCompass

CourseCompass is a Smart University Course Advisor. I built it for my Knowledge Representation and Reasoning course.

The idea is simple. A student picks a course and asks, can I take this course? The app checks the prerequisites and gives a clear answer with the reason. It also shows which courses are ready to take, which ones are still locked, and what a course will unlock later.

There is no machine learning in it. Everything works on facts and rules, the same way we studied in class.

You can try it here: https://coursecompass-psi.vercel.app

For Windows, download `CourseCompass-Setup.exe` from the [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0). It is one setup file. Double click it and the app installs like normal software. Windows may show a SmartScreen warning because the app is not signed. Click "More info" and then "Run anyway".

## What the app does

The Home screen gives a short summary. It shows the student progress, the courses ready to take now, and a course map. On the map, green means done, orange means ready, and grey means locked. Arrows show which course comes before which.

On the Students screen you can add students and mark the courses they have completed. You can also download a PDF report for a student. There is a switch to show course names or course codes, whichever you prefer.

The All Courses screen has a table of all courses. You can filter by semester, status and type using the dropdowns. Course data can only be changed from this screen. I kept this rule so the data does not get edited by mistake from somewhere else.

The Check a Course screen is where the reasoning happens. You select a question like "Can I take this course?" or "Recommend courses", press Predict, and the answer comes with a step by step proof. So the student can see exactly why a course is allowed or blocked.

All data is saved inside the browser using IndexedDB, so it stays there when you open the app again. If you want to move data to another device, download the backup from the Students screen and restore it on the other side.

## How I made it

I kept the same data in different forms because that is what this course is about. The sample data has 27 courses, 39 prerequisite links and 5 students.

In the `knowledge-base/prolog` folder, courses and prerequisites are written as facts. The rules check things like missing prerequisites and whether a course can be taken. A course is allowed when none of its required prerequisites are missing. This is negation as failure, which we also covered in the Prolog part of the course.

In the `knowledge-base/protege` folder there is an OWL ontology. It has Course and Student classes and a `hasPrerequisite` property. This property is transitive, so when you run a reasoner in Protégé, it finds the full prerequisite chain on its own.

The `knowledge-base/fol` folder has the same rules written in First Order Logic.

The `database` folder has the SQL schema and the sample data. The tables are students, courses, prerequisites and student_progress. In the actual web and Windows app, this same data is stored in IndexedDB, so the app works offline and does not need a server.

The `reasoning-engine` folder has the rules written in JavaScript. This is what the app actually runs. One file does the checking and ranking, and the other file builds the proof text that the app shows.

The `web` folder is the website that is deployed on Vercel. The `desktop` folder is the Windows app. It is the same website running in its own window using Electron, and `installer.nsi` is the script that makes the single setup file.

## Folder structure

```
4-project/
├── README.md
├── knowledge-base/
│   ├── fol/
│   │   └── rules-fol.md
│   ├── prolog/
│   │   ├── courses.pl
│   │   ├── prerequisites.pl
│   │   ├── rules.pl
│   │   └── queries.pl
│   └── protege/
│       ├── coursecompass.owl
│       └── ontology-notes.md
├── database/
│   ├── schema.sql
│   ├── seed-data.sql
│   └── database-notes.md
├── reasoning-engine/
│   ├── engine.js
│   └── proof.js
├── web/
│   ├── index.html
│   ├── manifest.webmanifest
│   ├── icons/
│   ├── robots.txt
│   ├── sitemap.xml
│   └── vercel.json
├── desktop/
│   ├── main.js
│   ├── package.json
│   ├── installer.nsi
│   └── README.md
└── docs/
    ├── viva-prep.md
    ├── design-notes.md
    └── user-guide.md
```

## Running it yourself

For the web version, just open the live link given above. You can also open `web/index.html` directly in a browser.

For the Windows version, download the setup file from the Releases page and run it. If you want to build it yourself, the steps are in `desktop/README.md`.

To try the database, run these two commands:

```bash
sqlite3 coursecompass.db < database/schema.sql
sqlite3 coursecompass.db < database/seed-data.sql
```

To try the Prolog part, load the four files in `knowledge-base/prolog` in SWI-Prolog and run the sample queries from `queries.pl`.

To see the ontology, open `knowledge-base/protege/coursecompass.owl` in Protégé and start the reasoner.

## Creator

Created by Muhammad Adnan, BS Artificial Intelligence student at Hazara University, Mansehra.
