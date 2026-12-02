% facts_hu.pl - GENERATED from data/courses_hu.csv (HU BS AI curriculum).
:- discontiguous course/1, prerequisite/2, covers_subject/2, recommended_semester/2, credit_hours/2.

course(cs100).
credit_hours(cs100, 4).
recommended_semester(cs100, 1).
covers_subject(cs100, programming).
covers_subject(cs100, software_engineering).
course(mth101).
credit_hours(mth101, 3).
recommended_semester(mth101, 1).
covers_subject(mth101, mathematics).
course(cs102).
credit_hours(cs102, 4).
recommended_semester(cs102, 2).
covers_subject(cs102, programming).
covers_subject(cs102, software_engineering).
prerequisite(cs102, cs100).
course(cs201).
credit_hours(cs201, 3).
recommended_semester(cs201, 2).
covers_subject(cs201, mathematics).
covers_subject(cs201, algorithms).
course(mth210).
credit_hours(mth210, 3).
recommended_semester(mth210, 2).
covers_subject(mth210, mathematics).
covers_subject(mth210, machine_learning).
prerequisite(mth210, mth101).
course(cs200).
credit_hours(cs200, 4).
recommended_semester(cs200, 3).
covers_subject(cs200, algorithms).
covers_subject(cs200, programming).
prerequisite(cs200, cs102).
course(cs211).
credit_hours(cs211, 4).
recommended_semester(cs211, 3).
covers_subject(cs211, systems).
course(stat202).
credit_hours(stat202, 3).
recommended_semester(stat202, 3).
covers_subject(stat202, mathematics).
covers_subject(stat202, machine_learning).
prerequisite(stat202, mth101).
course(cs210).
credit_hours(cs210, 4).
recommended_semester(cs210, 4).
covers_subject(cs210, systems).
prerequisite(cs210, cs211).
course(cs202).
credit_hours(cs202, 4).
recommended_semester(cs202, 4).
covers_subject(cs202, systems).
covers_subject(cs202, software_engineering).
prerequisite(cs202, cs200).
course(se300).
credit_hours(se300, 4).
recommended_semester(se300, 4).
covers_subject(se300, databases).
prerequisite(se300, cs200).
course(cs312).
credit_hours(cs312, 4).
recommended_semester(cs312, 4).
covers_subject(cs312, artificial_intelligence).
covers_subject(cs312, machine_learning).
prerequisite(cs312, cs200).
prerequisite(cs312, cs201).
course(cs311).
credit_hours(cs311, 3).
recommended_semester(cs311, 5).
covers_subject(cs311, algorithms).
prerequisite(cs311, cs200).
course(ai210).
credit_hours(ai210, 3).
recommended_semester(ai210, 5).
covers_subject(ai210, artificial_intelligence).
covers_subject(ai210, machine_learning).
prerequisite(ai210, cs312).
course(se301).
credit_hours(se301, 3).
recommended_semester(se301, 5).
covers_subject(se301, software_engineering).
prerequisite(se301, cs102).
course(cs302).
credit_hours(cs302, 3).
recommended_semester(cs302, 5).
covers_subject(cs302, systems).
covers_subject(cs302, security).
prerequisite(cs302, cs202).
course(ai312).
credit_hours(ai312, 3).
recommended_semester(ai312, 6).
covers_subject(ai312, machine_learning).
covers_subject(ai312, artificial_intelligence).
prerequisite(ai312, ai210).
prerequisite(ai312, stat202).
prerequisite(ai312, mth210).
course(ai311).
credit_hours(ai311, 3).
recommended_semester(ai311, 6).
covers_subject(ai311, knowledge_systems).
covers_subject(ai311, artificial_intelligence).
prerequisite(ai311, cs312).
prerequisite(ai311, cs201).
course(ai310).
credit_hours(ai310, 3).
recommended_semester(ai310, 6).
covers_subject(ai310, deep_learning).
covers_subject(ai310, machine_learning).
prerequisite(ai310, ai312).
course(cs402).
credit_hours(cs402, 3).
recommended_semester(cs402, 6).
covers_subject(cs402, security).
covers_subject(cs402, systems).
prerequisite(cs402, cs302).
course(ai322).
credit_hours(ai322, 3).
recommended_semester(ai322, 7).
covers_subject(ai322, deep_learning).
covers_subject(ai322, machine_learning).
prerequisite(ai322, ai310).
course(ai314).
credit_hours(ai314, 3).
recommended_semester(ai314, 7).
covers_subject(ai314, natural_language_processing).
covers_subject(ai314, artificial_intelligence).
prerequisite(ai314, ai312).
course(ai313).
credit_hours(ai313, 3).
recommended_semester(ai313, 7).
covers_subject(ai313, computer_vision).
covers_subject(ai313, artificial_intelligence).
prerequisite(ai313, ai312).
prerequisite(ai313, mth210).
course(ai325).
credit_hours(ai325, 3).
recommended_semester(ai325, 7).
covers_subject(ai325, knowledge_systems).
covers_subject(ai325, artificial_intelligence).
prerequisite(ai325, ai311).
course(cs410).
credit_hours(cs410, 3).
recommended_semester(cs410, 7).
covers_subject(cs410, systems).
prerequisite(cs410, cs202).
prerequisite(cs410, cs302).
course(cs400).
credit_hours(cs400, 3).
recommended_semester(cs400, 7).
covers_subject(cs400, software_engineering).
covers_subject(cs400, artificial_intelligence).
prerequisite(cs400, se301).
course(cs401).
credit_hours(cs401, 3).
recommended_semester(cs401, 8).
covers_subject(cs401, software_engineering).
covers_subject(cs401, artificial_intelligence).
prerequisite(cs401, cs400).
