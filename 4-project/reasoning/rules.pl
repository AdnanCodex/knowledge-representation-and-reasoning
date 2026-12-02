% rules.pl - Logical rules for the Smart University Course Advisor.
% Hand-authored Horn clauses. Facts are in facts.pl (generated from data/).
% Smart University Course Advisor (KRR-Based) - Author: Muhammad Adnan
%
% Student facts are asserted at query time by the caller, e.g.:
%   completed(cs101). completed(mth101). current_semester(4).
% (Student is a single-student advising session, so completed/1 is used
%  instead of completed/2 to keep queries short. The Python engine mirrors
%  exactly these rules with an explicit StudentProfile.)

:- discontiguous completed/1.
:- dynamic completed/1, current_semester/1.

% ---------------------------------------------------------------------------
% Transitive prerequisite closure
% requires_transitive(Course, Prereq): Prereq must be completed before Course.
% ---------------------------------------------------------------------------

requires_transitive(Course, Prereq) :-
    prerequisite(Course, Prereq).
requires_transitive(Course, Prereq) :-
    prerequisite(Course, Mid),
    requires_transitive(Mid, Prereq).

% ---------------------------------------------------------------------------
% Missing prerequisites and eligibility
% eligible(Course): no required prerequisite is missing, course not done.
% ---------------------------------------------------------------------------

missing_prerequisite(Course, Prereq) :-
    requires_transitive(Course, Prereq),
    \+ completed(Prereq).

missing_direct(Course, Prereq) :-
    prerequisite(Course, Prereq),
    \+ completed(Prereq).

eligible(Course) :-
    course(Course),
    \+ completed(Course),
    \+ missing_prerequisite(Course, _).

blocked(Course) :-
    course(Course),
    \+ completed(Course),
    missing_prerequisite(Course, _).

% ---------------------------------------------------------------------------
% Recommendation signals
% R4 semester fit, R5 unlock value, R6 core priority.
% ---------------------------------------------------------------------------

semester_appropriate(Course) :-
    recommended_semester(Course, Rec),
    current_semester(Current),
    Rec =< Current + 1.

% unlock_value(Course, N): N courses transitively require Course.
unlock_value(Course, Count) :-
    findall(C, requires_transitive(C, Course), Unlocked),
    sort(Unlocked, Unique),
    length(Unique, Count).

% core_priority(Course): compulsory courses outrank electives at equal
% unlock value (rule R6).
core_priority(Course) :-
    category(Course, core).

% recommended(Course): every eligible course is a recommendation candidate.
% Ranking (semester fit, unlock value, core priority, code) is applied by
% ranked_recommendations/1 below so the order is rule-defined, not hidden.
recommended(Course) :-
    eligible(Course).

ranked_recommendations(Ranked) :-
    findall(
        score(NegSemester, NegUnlock, CoreRank, Course),
        ( eligible(Course),
          ( semester_appropriate(Course) -> Sem = 1 ; Sem = 0 ),
          unlock_value(Course, Unlock),
          ( core_priority(Course) -> CoreRank = 0 ; CoreRank = 1 ),
          NegSemester is -Sem,
          NegUnlock is -Unlock ),
        Scores),
    sort(Scores, Sorted),
    findall(C, member(score(_, _, _, C), Sorted), Ranked).

% ---------------------------------------------------------------------------
% Prerequisite conflicts (FR-06)
% ---------------------------------------------------------------------------

% (a) Circular prerequisite in the knowledge base itself.
circular_prerequisite(Course) :-
    requires_transitive(Course, Course).

% (b) Broken completion record: a completed course whose prerequisites
%     are not all completed.
broken_record(Course, Missing) :-
    completed(Course),
    requires_transitive(Course, Missing),
    \+ completed(Missing).

% (c) Earliest reachable semester: the incomplete prerequisite chain
%     needs one course per semester (explanation helper).
chain_length(Course, 0) :-
    completed(Course), !.
chain_length(Course, Length) :-
    findall(L,
        ( prerequisite(Course, P), chain_length(P, L) ),
        Lengths),
    ( Lengths = [] -> Length = 1
    ; max_list(Lengths, Max), Length is Max + 1 ).

earliest_semester(Course, Earliest) :-
    current_semester(Current),
    chain_length(Course, Length),
    Earliest is Current + Length - 1.

% ---------------------------------------------------------------------------
% Explanation helpers (used by the Python bridge for proof rendering)
% ---------------------------------------------------------------------------

why_eligible(Course, satisfied(Prereq)) :-
    requires_transitive(Course, Prereq),
    completed(Prereq).
why_eligible(Course, no_prerequisites) :-
    course(Course),
    \+ prerequisite(Course, _).
