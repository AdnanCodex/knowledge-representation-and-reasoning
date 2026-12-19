% CourseCompass course facts — 27 courses
% course(Code, Title, CreditHours, RecommendedSemester, Category).

course(cs101, 'Programming Fundamentals', 3, 1, core).
course(cs102, 'Introduction to Computing', 2, 1, core).
course(mth101, 'Calculus I', 3, 1, core).
course(cs201, 'Object-Oriented Programming', 3, 2, core).
course(mth201, 'Linear Algebra', 3, 2, core).
course(cs202, 'Discrete Structures', 3, 2, core).
course(cs301, 'Data Structures and Algorithms', 3, 3, core).
course(mth301, 'Probability and Statistics', 3, 3, core).
course(cs302, 'Database Systems', 3, 3, core).
course(cs303, 'Computer Networks', 3, 4, core).
course(cs401, 'Operating Systems', 3, 4, core).
course(cs402, 'Theory of Automata', 3, 4, core).
course(cs403, 'Software Engineering', 3, 4, core).
course(cs501, 'Artificial Intelligence', 3, 5, core).
course(cs502, 'Machine Learning', 3, 5, core).
course(cs503, 'Data Mining', 3, 5, elective).
course(cs601, 'Deep Learning', 3, 6, core).
course(cs602, 'Natural Language Processing', 3, 6, elective).
course(cs603, 'Computer Vision', 3, 6, elective).
course(cs604, 'Knowledge Representation and Reasoning', 3, 6, core).
course(cs701, 'Generative AI', 3, 7, elective).
course(cs702, 'Reinforcement Learning', 3, 7, elective).
course(cs703, 'Big Data Analytics', 3, 7, elective).
course(cs704, 'Cyber Security', 3, 7, elective).
course(cs801, 'AI Agents and Intelligent Systems', 3, 8, elective).
course(cs802, 'Final Year Project', 6, 8, core).
course(cs803, 'Robotics', 3, 8, elective).

% Prerequisite facts — 39 direct edges
% prerequisite(Course, RequiredCourse).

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
