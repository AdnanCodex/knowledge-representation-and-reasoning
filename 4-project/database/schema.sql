-- CourseCompass database schema (SQLite / MySQL / PostgreSQL compatible)
CREATE TABLE students (
    student_id       TEXT PRIMARY KEY,
    name             TEXT NOT NULL,
    current_semester INTEGER NOT NULL CHECK (current_semester BETWEEN 1 AND 8)
);
CREATE TABLE courses (
    code                 TEXT PRIMARY KEY,
    title                TEXT NOT NULL,
    credit_hours         INTEGER NOT NULL CHECK (credit_hours > 0),
    recommended_semester INTEGER NOT NULL CHECK (recommended_semester BETWEEN 1 AND 8),
    category             TEXT NOT NULL CHECK (category IN ('Core', 'Elective'))
);
CREATE TABLE prerequisites (
    course_code       TEXT NOT NULL REFERENCES courses(code),
    prerequisite_code TEXT NOT NULL REFERENCES courses(code),
    PRIMARY KEY (course_code, prerequisite_code),
    CHECK (course_code <> prerequisite_code)
);
CREATE TABLE student_progress (
    student_id  TEXT NOT NULL REFERENCES students(student_id),
    course_code TEXT NOT NULL REFERENCES courses(code),
    status      TEXT NOT NULL DEFAULT 'completed' CHECK (status IN ('completed')),
    PRIMARY KEY (student_id, course_code)
);
