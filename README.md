# Knowledge Representation and Reasoning

This repo has my work for the Knowledge Representation and Reasoning course. It is divided into four parts. The first three parts are the concepts we studied in class, and the fourth part is my project where I used those concepts in a real application.

The topics covered are First Order Logic, Prolog, OWL ontologies in Protégé, and knowledge based reasoning.

## My project: CourseCompass

<p align="center">
  <img src="4-project/logo.svg" alt="CourseCompass logo" width="360">
</p>

CourseCompass is a Smart University Course Advisor. A student can check if they can take a course, see which prerequisites are missing, and get recommendations for the next semester. Every answer comes with a reason and a step by step proof.

It does not use machine learning. The answers come from facts and rules. The same data is written in Prolog, in an OWL ontology, and in a SQL database with 27 courses, 39 prerequisite links and 5 students.

Live website: https://coursecompass-psi.vercel.app

Windows app: download `CourseCompass-Setup.exe` from the [Releases page](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/releases/tag/coursecompass-v1.0)

Project folder: [4-project](https://github.com/AdnanCodex/knowledge-representation-and-reasoning/tree/main/4-project)

Created by Muhammad Adnan, BS Artificial Intelligence student at Hazara University, Mansehra.

## What is in this repo

**Part 1: First Order Logic** (`1-first-order-logic/`)

Knowledge bases, propositional logic, truth tables, CNF, entailment, unification and resolution refutation. [Open in Colab](https://colab.research.google.com/github/AdnanCodex/knowledge-representation-and-reasoning/blob/main/1-first-order-logic/first_order_logic.ipynb)

**Part 2: Prolog** (`2-prolog/`)

Facts and rules, unification, SLD resolution, negation as failure and recursion. [Open in Colab](https://colab.research.google.com/github/AdnanCodex/knowledge-representation-and-reasoning/blob/main/2-prolog/prolog_logic_programming.ipynb)

**Part 3: Protégé and OWL** (`3-protege/`)

OWL ontologies, description logic, the HermiT reasoner, SPARQL, and open world vs closed world. [Open in Colab](https://colab.research.google.com/github/AdnanCodex/knowledge-representation-and-reasoning/blob/main/3-protege/protege_ontologies.ipynb)

**Part 4: Project** (`4-project/`)

CourseCompass, the Smart University Course Advisor. It has the full source code: the knowledge base in Prolog, Protégé OWL and First Order Logic, a SQL database, the reasoning engine, the web app and the Windows app.

One thing I liked in this course is that the same knowledge can be written in different ways. For example, "every human is mortal" can be written in FOL, as a Prolog rule `mortal(X) :- human(X).`, or in OWL as `Human ⊑ Mortal`. The meaning is the same, only the representation changes.

## Running the notebooks

```bash
git clone https://github.com/AdnanCodex/knowledge-representation-and-reasoning.git
cd knowledge-representation-and-reasoning
pip install sympy owlready2 rdflib jupyter
```

Then open the notebooks in Jupyter, or use the Colab links given above.

For the project, open the live website, or read `4-project/README.md` for the details.

## Repository structure

```
├── 1-first-order-logic/
├── 2-prolog/
├── 3-protege/
└── 4-project/
```

## Author

Muhammad Adnan, BS Artificial Intelligence, Hazara University, Mansehra. CGPA 3.95/4.0, 1st in class. COO at Capinex, Data Science Intern and QA Engineer at DigiSync.

GitHub: [AdnanCodex](https://github.com/AdnanCodex) | LinkedIn: [adnan-ai](https://www.linkedin.com/in/adnan-ai) | Email: adnan906132@gmail.com
