# Smart University Course Advisor — Advising Report

**Student:** Fatima Noor (BSAI-2022-009)  
**Current semester:** 8  
**Completed courses:** 3

> Sample knowledge base. Recommendations are derived by logical rules (KRR), not by a trained model. Every verdict below names the rules behind it.

## Recommended Courses (4 eligible)

### #1 CS201 Object-Oriented Programming — 3 credit hours, semester 2
- Eligible: every prerequisite is completed — CS101 Programming Fundamentals (rule R3: no missing prerequisite in the transitive closure).
- Semester-appropriate: recommended for semester 2, and the student is entering semester 9 (rule R4).
- Unlock value: completing it opens 19 later course(s) in the prerequisite graph (rule R5).
- Core priority: compulsory courses rank before electives at equal unlock value (rule R6).
- Ranked #1 among eligible courses by semester fit, unlock value, then core priority (rule R8).

### #2 CS202 Discrete Structures — 3 credit hours, semester 2
- Eligible: every prerequisite is completed — MTH101 Calculus I (rule R3: no missing prerequisite in the transitive closure).
- Semester-appropriate: recommended for semester 2, and the student is entering semester 9 (rule R4).
- Unlock value: completing it opens 16 later course(s) in the prerequisite graph (rule R5).
- Core priority: compulsory courses rank before electives at equal unlock value (rule R6).
- Ranked #2 among eligible courses by semester fit, unlock value, then core priority (rule R8).

### #3 MTH301 Probability and Statistics — 3 credit hours, semester 3
- Eligible: every prerequisite is completed — MTH101 Calculus I (rule R3: no missing prerequisite in the transitive closure).
- Semester-appropriate: recommended for semester 3, and the student is entering semester 9 (rule R4).
- Unlock value: completing it opens 13 later course(s) in the prerequisite graph (rule R5).
- Core priority: compulsory courses rank before electives at equal unlock value (rule R6).
- Ranked #3 among eligible courses by semester fit, unlock value, then core priority (rule R8).

### #4 MTH201 Linear Algebra — 3 credit hours, semester 2
- Eligible: every prerequisite is completed — MTH101 Calculus I (rule R3: no missing prerequisite in the transitive closure).
- Semester-appropriate: recommended for semester 2, and the student is entering semester 9 (rule R4).
- Unlock value: completing it opens 8 later course(s) in the prerequisite graph (rule R5).
- Core priority: compulsory courses rank before electives at equal unlock value (rule R6).
- Ranked #4 among eligible courses by semester fit, unlock value, then core priority (rule R8).

## Suggested Next-Semester Load (12 credit hours)

- CS201 Object-Oriented Programming (3 cr)
- CS202 Discrete Structures (3 cr)
- MTH301 Probability and Statistics (3 cr)
- MTH201 Linear Algebra (3 cr)

## Not Eligible (20 blocked)

### CS301 Data Structures and Algorithms — missing: CS201, CS202
- Not eligible: missing direct prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures (rule R2: required and not completed).
- Earliest reachable in semester 9 if the missing chain is taken one course per semester starting now.

### CS302 Database Systems — missing: CS201
- Not eligible: missing direct prerequisite(s) CS201 Object-Oriented Programming (rule R2: required and not completed).
- Earliest reachable in semester 9 if the missing chain is taken one course per semester starting now.

### CS402 Theory of Automata — missing: CS202
- Not eligible: missing direct prerequisite(s) CS202 Discrete Structures (rule R2: required and not completed).
- Earliest reachable in semester 9 if the missing chain is taken one course per semester starting now.

### CS303 Computer Networks — missing: CS301, CS201, CS202
- Not eligible: missing direct prerequisite(s) CS301 Data Structures and Algorithms (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 10 if the missing chain is taken one course per semester starting now.

### CS401 Operating Systems — missing: CS301, CS201, CS202
- Not eligible: missing direct prerequisite(s) CS301 Data Structures and Algorithms (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 10 if the missing chain is taken one course per semester starting now.

### CS403 Software Engineering — missing: CS201, CS302
- Not eligible: missing direct prerequisite(s) CS201 Object-Oriented Programming, CS302 Database Systems (rule R2: required and not completed).
- Earliest reachable in semester 10 if the missing chain is taken one course per semester starting now.

### CS501 Artificial Intelligence — missing: CS301, MTH301, CS201, CS202
- Not eligible: missing direct prerequisite(s) CS301 Data Structures and Algorithms, MTH301 Probability and Statistics (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 10 if the missing chain is taken one course per semester starting now.

### CS503 Data Mining — missing: CS302, MTH301, CS201
- Not eligible: missing direct prerequisite(s) CS302 Database Systems, MTH301 Probability and Statistics (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 10 if the missing chain is taken one course per semester starting now.

### CS502 Machine Learning — missing: CS501, MTH201, MTH301, CS201, CS202, CS301
- Not eligible: missing direct prerequisite(s) CS501 Artificial Intelligence, MTH201 Linear Algebra, MTH301 Probability and Statistics (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 11 if the missing chain is taken one course per semester starting now.

### CS604 Knowledge Representation and Reasoning — missing: CS501, CS402, CS201, CS202, CS301, MTH301
- Not eligible: missing direct prerequisite(s) CS501 Artificial Intelligence, CS402 Theory of Automata (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 11 if the missing chain is taken one course per semester starting now.

### CS703 Big Data Analytics — missing: CS503, CS302, CS201, MTH301
- Not eligible: missing direct prerequisite(s) CS503 Data Mining, CS302 Database Systems (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 11 if the missing chain is taken one course per semester starting now.

### CS704 Cyber Security — missing: CS401, CS303, CS201, CS202, CS301
- Not eligible: missing direct prerequisite(s) CS401 Operating Systems, CS303 Computer Networks (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 11 if the missing chain is taken one course per semester starting now.

### CS802 Final Year Project — missing: CS403, CS501, CS201, CS202, CS301, CS302, MTH301
- Not eligible: missing direct prerequisite(s) CS403 Software Engineering, CS501 Artificial Intelligence (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS302 Database Systems, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 11 if the missing chain is taken one course per semester starting now.

### CS803 Robotics — missing: CS501, MTH201, CS201, CS202, CS301, MTH301
- Not eligible: missing direct prerequisite(s) CS501 Artificial Intelligence, MTH201 Linear Algebra (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 11 if the missing chain is taken one course per semester starting now.

### CS601 Deep Learning — missing: CS502, CS201, CS202, CS301, CS501, MTH201, MTH301
- Not eligible: missing direct prerequisite(s) CS502 Machine Learning (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS501 Artificial Intelligence, MTH201 Linear Algebra, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 12 if the missing chain is taken one course per semester starting now.

### CS602 Natural Language Processing — missing: CS502, CS402, CS201, CS202, CS301, CS501, MTH201, MTH301
- Not eligible: missing direct prerequisite(s) CS502 Machine Learning, CS402 Theory of Automata (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS501 Artificial Intelligence, MTH201 Linear Algebra, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 12 if the missing chain is taken one course per semester starting now.

### CS603 Computer Vision — missing: CS502, MTH201, CS201, CS202, CS301, CS501, MTH301
- Not eligible: missing direct prerequisite(s) CS502 Machine Learning, MTH201 Linear Algebra (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS501 Artificial Intelligence, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 12 if the missing chain is taken one course per semester starting now.

### CS702 Reinforcement Learning — missing: CS502, MTH301, CS201, CS202, CS301, CS501, MTH201
- Not eligible: missing direct prerequisite(s) CS502 Machine Learning, MTH301 Probability and Statistics (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS501 Artificial Intelligence, MTH201 Linear Algebra — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 12 if the missing chain is taken one course per semester starting now.

### CS701 Generative AI — missing: CS601, CS201, CS202, CS301, CS501, CS502, MTH201, MTH301
- Not eligible: missing direct prerequisite(s) CS601 Deep Learning (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS501 Artificial Intelligence, CS502 Machine Learning, MTH201 Linear Algebra, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 13 if the missing chain is taken one course per semester starting now.

### CS801 AI Agents and Intelligent Systems — missing: CS604, CS601, CS201, CS202, CS301, CS402, CS501, CS502, MTH201, MTH301
- Not eligible: missing direct prerequisite(s) CS604 Knowledge Representation and Reasoning, CS601 Deep Learning (rule R2: required and not completed).
- Also missing indirect prerequisite(s) CS201 Object-Oriented Programming, CS202 Discrete Structures, CS301 Data Structures and Algorithms, CS402 Theory of Automata, CS501 Artificial Intelligence, CS502 Machine Learning, MTH201 Linear Algebra, MTH301 Probability and Statistics — prerequisites of prerequisites, found through the transitive closure (rule R1).
- Earliest reachable in semester 13 if the missing chain is taken one course per semester starting now.

## Prerequisite Conflicts (0)

No conflicts detected for this profile.


## Completed Courses (3)

- CS101 Programming Fundamentals
- CS102 Introduction to Computing
- MTH101 Calculus I

## Reasoning Trace (summary)

The inference engine fired 341 recorded rule steps to reach these conclusions (transitive closure, missing prerequisites, eligibility, semester/unlock/core signals, conflicts, ranking). Full traces are available in the app under the Reasoning Trace tab.

---
Generated by the Smart University Course Advisor (KRR-Based) — Muhammad Adnan. Sample data; verify against the official curriculum before enrollment.