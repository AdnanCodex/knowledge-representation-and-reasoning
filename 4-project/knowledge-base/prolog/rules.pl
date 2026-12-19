% CourseCompass reasoning rules (R1-R8)
% Load order: courses.pl, prerequisites.pl, student facts, then this file.
% Student facts use: completed(Student, Course). current_semester(Student, N).

% R1: transitive prerequisites
requires(Course, Req) :- prerequisite(Course, Req).
requires(Course, Req) :- prerequisite(Course, Mid), requires(Mid, Req).

% R2: missing prerequisites (direct and transitive)
missing(Student, Course, Req) :-
    requires(Course, Req), \+ completed(Student, Req).

missing_list(Student, Course, Missing) :-
    setof(Req, missing(Student, Course, Req), Missing), !.
missing_list(_, _, []).

% R3: eligible / locked
eligible(Student, Course) :-
    course(Course, _, _, _, _),
    \+ completed(Student, Course),
    \+ missing(Student, Course, _).

locked(Student, Course) :-
    course(Course, _, _, _, _),
    \+ completed(Student, Course),
    missing(Student, Course, _).

can_take(Student, Course) :- eligible(Student, Course).

% R4: semester fit (recommended semester within one of the student's)
semester_fit(Student, Course) :-
    current_semester(Student, Now),
    course(Course, _, _, Sem, _), Sem =< Now + 1.

% R5: unlock value = number of courses this course (transitively) opens
unlocks(Course, Other) :- requires(Other, Course).
unlock_count(Course, N) :-
    setof(Other, unlocks(Course, Other), L), !, length(L, N).
unlock_count(_, 0).

% R6: core priority
core(Course) :- course(Course, _, _, _, core).

% R7: broken record — completed course whose own prerequisites are missing
broken_record(Student, Course, Req) :-
    completed(Student, Course), missing(Student, Course, Req).

% R8: recommendation ranking mirrors the app:
% semester fit first, then unlock value (desc), core before elective, then code.
recommend(Student, Ranked) :-
    findall(C, eligible(Student, C), Eligible),
    maplist(rank_key(Student), Eligible, Keyed),
    keysort(Keyed, Sorted),
    pairs_values(Sorted, Ranked).

rank_key(Student, Course, Key-Course) :-
    (semester_fit(Student, Course) -> Fit = 0 ; Fit = 1),
    unlock_count(Course, U), NegU is -U,
    (core(Course) -> Core = 0 ; Core = 1),
    Key = key(Fit, NegU, Core, Course).
