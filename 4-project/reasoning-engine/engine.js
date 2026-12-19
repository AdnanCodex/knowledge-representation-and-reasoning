'use strict';
/* CourseCompass reasoning engine — rules R1-R8 (see knowledge-base/fol).
   Pure functions over plain data; used by tests and mirrored by the app. */

function indexCourses(courses) {
  const byCode = new Map(courses.map(c => [c.code, c]));
  return byCode;
}

/* R1: transitive prerequisite closure (unknown codes are kept, so a course
   with an unknown prerequisite is blocked, never silently eligible). */
function requiredSet(byCode, code, seen = new Set()) {
  const course = byCode.get(code);
  if (!course) return seen;
  for (const p of course.prerequisites || []) {
    if (!seen.has(p)) { seen.add(p); requiredSet(byCode, p, seen); }
  }
  return seen;
}

/* R2: missing prerequisites */
function missingPrerequisites(byCode, completed, code) {
  return [...requiredSet(byCode, code)].filter(p => !completed.has(p)).sort();
}

/* R3: eligible / locked */
function isEligible(byCode, completed, code) {
  return byCode.has(code) && !completed.has(code) &&
    missingPrerequisites(byCode, completed, code).length === 0;
}
function eligibleCourses(courses, completed) {
  const byCode = indexCourses(courses);
  return courses.filter(c => isEligible(byCode, completed, c.code)).map(c => c.code);
}

/* R5: unlock value */
function unlocks(courses, code) {
  const byCode = indexCourses(courses);
  return courses.filter(c => c.code !== code && requiredSet(byCode, c.code).has(code))
    .map(c => c.code).sort();
}

/* R7: broken records */
function brokenRecords(byCode, completed) {
  const out = [];
  for (const code of completed) {
    const missing = missingPrerequisites(byCode, completed, code);
    if (missing.length) out.push({ code, missing });
  }
  return out;
}

/* R8: ranked recommendations */
function recommend(courses, student, maxCredits = 18) {
  const byCode = indexCourses(courses);
  const completed = new Set(student.completed_courses || []);
  const ranked = courses
    .filter(c => isEligible(byCode, completed, c.code))
    .map(c => ({
      code: c.code, title: c.title, credit_hours: c.credit_hours,
      recommended_semester: c.recommended_semester, category: c.category,
      semesterFit: c.recommended_semester <= student.current_semester + 1,
      unlockCount: unlocks(courses, c.code).length
    }))
    .sort((a, b) =>
      (b.semesterFit - a.semesterFit) ||
      (b.unlockCount - a.unlockCount) ||
      ((a.category === 'Core' ? 0 : 1) - (b.category === 'Core' ? 0 : 1)) ||
      a.code.localeCompare(b.code));
  let load = 0; const suggested = [];
  for (const r of ranked) {
    if (load + r.credit_hours <= maxCredits) { suggested.push(r.code); load += r.credit_hours; }
  }
  return { ranked, suggested, suggestedCredits: load };
}

module.exports = { indexCourses, requiredSet, missingPrerequisites,
  isEligible, eligibleCourses, unlocks, brokenRecords, recommend };
