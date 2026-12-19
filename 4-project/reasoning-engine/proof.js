'use strict';
/* Step-by-step proof for a Query -> Prediction answer. */
const { missingPrerequisites, isEligible } = require('./engine');

function proofFor(byCode, student, code) {
  const completed = new Set(student.completed_courses || []);
  const course = byCode.get(code);
  if (!course) return { verdict: 'UNKNOWN', steps: [`${code} is not in the course catalogue.`] };
  const steps = [];
  if (completed.has(code)) {
    steps.push(`${code} ${course.title} is already marked completed for ${student.name}.`);
    return { verdict: 'DONE', steps };
  }
  for (const p of course.prerequisites || []) {
    steps.push(completed.has(p)
      ? `Direct prerequisite ${p} — completed. PASS`
      : `Direct prerequisite ${p} — not completed. FAIL`);
  }
  const missing = missingPrerequisites(byCode, completed, code);
  if (missing.length) steps.push(`All missing prerequisites (transitive): ${missing.join(', ')}.`);
  const ok = isEligible(byCode, completed, code);
  steps.push(ok
    ? `Every prerequisite is completed, so ${student.name} can take ${code} now.`
    : `${code} stays locked until ${missing.join(', ')} ${missing.length === 1 ? 'is' : 'are'} completed.`);
  return { verdict: ok ? 'YES' : 'NOT YET', missing, steps };
}

module.exports = { proofFor };
