% facts.pl - GENERATED from data/courses.csv and data/programs.json.
% Do not edit by hand. Regenerate: python -m knowledge_base.generate_facts
% Smart University Course Advisor (KRR-Based) - Author: Muhammad Adnan

:- discontiguous course/1, course_title/2, credit_hours/2,
   recommended_semester/2, category/2, department_of/2,
   offered_in/2, prerequisite/2, covers_subject/2,
   department/1, program/1, subject/1.

% ---- Departments and programs ----
department(department_of_artificial_intelligence).
department(department_of_computer_science).
department(department_of_mathematics).
program(bs_artificial_intelligence).
program(bs_computer_science).

% ---- Courses ----
course(cs101).
course_title(cs101, 'Programming Fundamentals').
credit_hours(cs101, 3).
recommended_semester(cs101, 1).
category(cs101, core).
department_of(cs101, department_of_computer_science).
offered_in(cs101, bs_artificial_intelligence).
offered_in(cs101, bs_computer_science).
covers_subject(cs101, programming).
covers_subject(cs101, software_engineering).

course(cs102).
course_title(cs102, 'Introduction to Computing').
credit_hours(cs102, 2).
recommended_semester(cs102, 1).
category(cs102, core).
department_of(cs102, department_of_computer_science).
offered_in(cs102, bs_artificial_intelligence).
offered_in(cs102, bs_computer_science).
covers_subject(cs102, computing_fundamentals).
covers_subject(cs102, programming).

course(mth101).
course_title(mth101, 'Calculus I').
credit_hours(mth101, 3).
recommended_semester(mth101, 1).
category(mth101, core).
department_of(mth101, department_of_mathematics).
offered_in(mth101, bs_artificial_intelligence).
offered_in(mth101, bs_computer_science).
covers_subject(mth101, mathematics).

course(cs201).
course_title(cs201, 'Object-Oriented Programming').
credit_hours(cs201, 3).
recommended_semester(cs201, 2).
category(cs201, core).
department_of(cs201, department_of_computer_science).
offered_in(cs201, bs_artificial_intelligence).
offered_in(cs201, bs_computer_science).
covers_subject(cs201, programming).
covers_subject(cs201, software_engineering).

course(mth201).
course_title(mth201, 'Linear Algebra').
credit_hours(mth201, 3).
recommended_semester(mth201, 2).
category(mth201, core).
department_of(mth201, department_of_mathematics).
offered_in(mth201, bs_artificial_intelligence).
offered_in(mth201, bs_computer_science).
covers_subject(mth201, mathematics).
covers_subject(mth201, machine_learning).

course(cs202).
course_title(cs202, 'Discrete Structures').
credit_hours(cs202, 3).
recommended_semester(cs202, 2).
category(cs202, core).
department_of(cs202, department_of_computer_science).
offered_in(cs202, bs_artificial_intelligence).
offered_in(cs202, bs_computer_science).
covers_subject(cs202, mathematics).
covers_subject(cs202, algorithms).

course(cs301).
course_title(cs301, 'Data Structures and Algorithms').
credit_hours(cs301, 3).
recommended_semester(cs301, 3).
category(cs301, core).
department_of(cs301, department_of_computer_science).
offered_in(cs301, bs_artificial_intelligence).
offered_in(cs301, bs_computer_science).
covers_subject(cs301, algorithms).
covers_subject(cs301, programming).

course(mth301).
course_title(mth301, 'Probability and Statistics').
credit_hours(mth301, 3).
recommended_semester(mth301, 3).
category(mth301, core).
department_of(mth301, department_of_mathematics).
offered_in(mth301, bs_artificial_intelligence).
offered_in(mth301, bs_computer_science).
covers_subject(mth301, mathematics).
covers_subject(mth301, data_science).

course(cs302).
course_title(cs302, 'Database Systems').
credit_hours(cs302, 3).
recommended_semester(cs302, 3).
category(cs302, core).
department_of(cs302, department_of_computer_science).
offered_in(cs302, bs_artificial_intelligence).
offered_in(cs302, bs_computer_science).
covers_subject(cs302, databases).
covers_subject(cs302, data_science).

course(cs303).
course_title(cs303, 'Computer Networks').
credit_hours(cs303, 3).
recommended_semester(cs303, 4).
category(cs303, core).
department_of(cs303, department_of_computer_science).
offered_in(cs303, bs_artificial_intelligence).
offered_in(cs303, bs_computer_science).
covers_subject(cs303, networks).
covers_subject(cs303, cybersecurity).

course(cs401).
course_title(cs401, 'Operating Systems').
credit_hours(cs401, 3).
recommended_semester(cs401, 4).
category(cs401, core).
department_of(cs401, department_of_computer_science).
offered_in(cs401, bs_artificial_intelligence).
offered_in(cs401, bs_computer_science).
covers_subject(cs401, operating_systems).
covers_subject(cs401, software_engineering).

course(cs402).
course_title(cs402, 'Theory of Automata').
credit_hours(cs402, 3).
recommended_semester(cs402, 4).
category(cs402, core).
department_of(cs402, department_of_computer_science).
offered_in(cs402, bs_artificial_intelligence).
offered_in(cs402, bs_computer_science).
covers_subject(cs402, algorithms).
covers_subject(cs402, artificial_intelligence).

course(cs403).
course_title(cs403, 'Software Engineering').
credit_hours(cs403, 3).
recommended_semester(cs403, 4).
category(cs403, core).
department_of(cs403, department_of_computer_science).
offered_in(cs403, bs_artificial_intelligence).
offered_in(cs403, bs_computer_science).
covers_subject(cs403, software_engineering).

course(cs501).
course_title(cs501, 'Artificial Intelligence').
credit_hours(cs501, 3).
recommended_semester(cs501, 5).
category(cs501, core).
department_of(cs501, department_of_artificial_intelligence).
offered_in(cs501, bs_artificial_intelligence).
offered_in(cs501, bs_computer_science).
covers_subject(cs501, artificial_intelligence).
covers_subject(cs501, machine_learning).

course(cs502).
course_title(cs502, 'Machine Learning').
credit_hours(cs502, 3).
recommended_semester(cs502, 5).
category(cs502, core).
department_of(cs502, department_of_artificial_intelligence).
offered_in(cs502, bs_artificial_intelligence).
offered_in(cs502, bs_computer_science).
covers_subject(cs502, machine_learning).
covers_subject(cs502, data_science).
covers_subject(cs502, artificial_intelligence).

course(cs503).
course_title(cs503, 'Data Mining').
credit_hours(cs503, 3).
recommended_semester(cs503, 5).
category(cs503, elective).
department_of(cs503, department_of_artificial_intelligence).
offered_in(cs503, bs_artificial_intelligence).
covers_subject(cs503, data_science).
covers_subject(cs503, machine_learning).

course(cs601).
course_title(cs601, 'Deep Learning').
credit_hours(cs601, 3).
recommended_semester(cs601, 6).
category(cs601, core).
department_of(cs601, department_of_artificial_intelligence).
offered_in(cs601, bs_artificial_intelligence).
covers_subject(cs601, deep_learning).
covers_subject(cs601, machine_learning).
covers_subject(cs601, artificial_intelligence).

course(cs602).
course_title(cs602, 'Natural Language Processing').
credit_hours(cs602, 3).
recommended_semester(cs602, 6).
category(cs602, elective).
department_of(cs602, department_of_artificial_intelligence).
offered_in(cs602, bs_artificial_intelligence).
covers_subject(cs602, natural_language_processing).
covers_subject(cs602, artificial_intelligence).

course(cs603).
course_title(cs603, 'Computer Vision').
credit_hours(cs603, 3).
recommended_semester(cs603, 6).
category(cs603, elective).
department_of(cs603, department_of_artificial_intelligence).
offered_in(cs603, bs_artificial_intelligence).
covers_subject(cs603, computer_vision).
covers_subject(cs603, artificial_intelligence).

course(cs604).
course_title(cs604, 'Knowledge Representation and Reasoning').
credit_hours(cs604, 3).
recommended_semester(cs604, 6).
category(cs604, core).
department_of(cs604, department_of_artificial_intelligence).
offered_in(cs604, bs_artificial_intelligence).
covers_subject(cs604, knowledge_representation).
covers_subject(cs604, artificial_intelligence).

course(cs701).
course_title(cs701, 'Generative AI').
credit_hours(cs701, 3).
recommended_semester(cs701, 7).
category(cs701, elective).
department_of(cs701, department_of_artificial_intelligence).
offered_in(cs701, bs_artificial_intelligence).
covers_subject(cs701, generative_ai).
covers_subject(cs701, deep_learning).

course(cs702).
course_title(cs702, 'Reinforcement Learning').
credit_hours(cs702, 3).
recommended_semester(cs702, 7).
category(cs702, elective).
department_of(cs702, department_of_artificial_intelligence).
offered_in(cs702, bs_artificial_intelligence).
covers_subject(cs702, reinforcement_learning).
covers_subject(cs702, machine_learning).

course(cs703).
course_title(cs703, 'Big Data Analytics').
credit_hours(cs703, 3).
recommended_semester(cs703, 7).
category(cs703, elective).
department_of(cs703, department_of_artificial_intelligence).
offered_in(cs703, bs_artificial_intelligence).
covers_subject(cs703, data_science).
covers_subject(cs703, big_data).

course(cs704).
course_title(cs704, 'Cyber Security').
credit_hours(cs704, 3).
recommended_semester(cs704, 7).
category(cs704, elective).
department_of(cs704, department_of_computer_science).
offered_in(cs704, bs_artificial_intelligence).
offered_in(cs704, bs_computer_science).
covers_subject(cs704, cybersecurity).
covers_subject(cs704, networks).

course(cs801).
course_title(cs801, 'AI Agents and Intelligent Systems').
credit_hours(cs801, 3).
recommended_semester(cs801, 8).
category(cs801, elective).
department_of(cs801, department_of_artificial_intelligence).
offered_in(cs801, bs_artificial_intelligence).
covers_subject(cs801, ai_agents).
covers_subject(cs801, generative_ai).
covers_subject(cs801, artificial_intelligence).

course(cs802).
course_title(cs802, 'Final Year Project').
credit_hours(cs802, 6).
recommended_semester(cs802, 8).
category(cs802, core).
department_of(cs802, department_of_artificial_intelligence).
offered_in(cs802, bs_artificial_intelligence).
offered_in(cs802, bs_computer_science).
covers_subject(cs802, software_engineering).
covers_subject(cs802, artificial_intelligence).

course(cs803).
course_title(cs803, 'Robotics').
credit_hours(cs803, 3).
recommended_semester(cs803, 8).
category(cs803, elective).
department_of(cs803, department_of_artificial_intelligence).
offered_in(cs803, bs_artificial_intelligence).
covers_subject(cs803, robotics).
covers_subject(cs803, artificial_intelligence).

% ---- Subjects ----
subject(ai_agents).
subject(algorithms).
subject(artificial_intelligence).
subject(big_data).
subject(computer_vision).
subject(computing_fundamentals).
subject(cybersecurity).
subject(data_science).
subject(databases).
subject(deep_learning).
subject(generative_ai).
subject(knowledge_representation).
subject(machine_learning).
subject(mathematics).
subject(natural_language_processing).
subject(networks).
subject(operating_systems).
subject(programming).
subject(reinforcement_learning).
subject(robotics).
subject(software_engineering).

% ---- Direct prerequisites: prerequisite(Course, Prereq) ----
prerequisite(cs201, cs101).
prerequisite(mth201, mth101).
prerequisite(cs202, mth101).
prerequisite(cs301, cs201).
prerequisite(cs301, cs202).
prerequisite(mth301, mth101).
prerequisite(cs302, cs201).
prerequisite(cs303, cs301).
prerequisite(cs401, cs301).
prerequisite(cs402, cs202).
prerequisite(cs403, cs201).
prerequisite(cs403, cs302).
prerequisite(cs501, cs301).
prerequisite(cs501, mth301).
prerequisite(cs502, cs501).
prerequisite(cs502, mth201).
prerequisite(cs502, mth301).
prerequisite(cs503, cs302).
prerequisite(cs503, mth301).
prerequisite(cs601, cs502).
prerequisite(cs602, cs502).
prerequisite(cs602, cs402).
prerequisite(cs603, cs502).
prerequisite(cs603, mth201).
prerequisite(cs604, cs501).
prerequisite(cs604, cs402).
prerequisite(cs701, cs601).
prerequisite(cs702, cs502).
prerequisite(cs702, mth301).
prerequisite(cs703, cs503).
prerequisite(cs703, cs302).
prerequisite(cs704, cs401).
prerequisite(cs704, cs303).
prerequisite(cs801, cs604).
prerequisite(cs801, cs601).
prerequisite(cs802, cs403).
prerequisite(cs802, cs501).
prerequisite(cs803, cs501).
prerequisite(cs803, mth201).
