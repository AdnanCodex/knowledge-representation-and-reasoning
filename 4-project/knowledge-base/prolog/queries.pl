% Sample student facts + queries with expected answers.
% Load: ?- [courses, prerequisites, rules, queries].

completed(bsai_2024_017, cs101).
completed(bsai_2024_017, cs102).
completed(bsai_2024_017, mth101).
completed(bsai_2024_017, cs201).
completed(bsai_2024_017, mth201).
completed(bsai_2024_017, cs202).
completed(bsai_2024_017, cs301).
completed(bsai_2024_017, mth301).
completed(bsai_2024_017, cs302).
completed(bsai_2023_042, cs101).
completed(bsai_2023_042, mth101).
completed(bsai_2023_042, cs201).
completed(bsai_2023_042, cs502).
completed(bsai_2022_009, cs101).
completed(bsai_2022_009, cs102).
completed(bsai_2022_009, mth101).
completed(bsai_2022_003, cs101).
completed(bsai_2022_003, cs102).
completed(bsai_2022_003, mth101).
completed(bsai_2022_003, cs201).
completed(bsai_2022_003, mth201).
completed(bsai_2022_003, cs202).
completed(bsai_2022_003, cs301).
completed(bsai_2022_003, mth301).
completed(bsai_2022_003, cs302).
completed(bsai_2022_003, cs303).
completed(bsai_2022_003, cs401).
completed(bsai_2022_003, cs402).
completed(bsai_2022_003, cs403).
completed(bsai_2022_003, cs501).
completed(bsai_2022_003, cs502).
completed(bsai_2022_003, cs503).
completed(bsai_2022_003, cs601).
completed(bsai_2022_003, cs602).
completed(bsai_2022_003, cs603).
completed(bsai_2022_003, cs604).
completed(bsai_2022_003, cs701).
completed(bsai_2022_003, cs702).
completed(bsai_2022_003, cs703).
completed(bsai_2022_003, cs704).

current_semester(bsai_2026_001, 1).
current_semester(bsai_2024_017, 4).
current_semester(bsai_2023_042, 5).
current_semester(bsai_2022_009, 8).
current_semester(bsai_2022_003, 8).

% Q1. Can Ali Raza take Artificial Intelligence?
% ?- eligible(bsai_2024_017, cs501).
% Expected: true. (CS301 and MTH301 are completed.)

% Q2. Why is Machine Learning locked for Ali Raza?
% ?- missing_list(bsai_2024_017, cs502, M).
% Expected: M = [cs501]. (MTH201 and MTH301 are already completed.)

% Q3. What is missing for Deep Learning (transitive)?
% ?- missing_list(bsai_2024_017, cs601, M).
% Expected: M = [cs501, cs502].

% Q4. Which courses can Ali Raza take now?
% ?- findall(C, eligible(bsai_2024_017, C), L).
% Expected (set): ['CS303', 'CS401', 'CS402', 'CS403', 'CS501', 'CS503']

% Q5. Ranked recommendations for Ali Raza:
% ?- recommend(bsai_2024_017, R).
% Expected: CS501 first (semester fit, core, high unlock value).

% Q6. What does CS501 unlock?
% ?- setof(C, unlocks(cs501, C), L).
% Expected: every course that transitively requires CS501.

% Q7. Broken record check (Bilal Ahmed completed CS502 early):
% ?- broken_record(bsai_2023_042, cs502, Req).
% Expected: Req = cs202, cs301, cs501, mth201, mth301 (transitive).
