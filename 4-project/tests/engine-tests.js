'use strict';
/* Run: node tests/engine-tests.js  (from 4-project/) */
const assert = require('assert');
const { indexCourses, missingPrerequisites, isEligible, eligibleCourses,
        unlocks, brokenRecords, recommend } = require('../reasoning-engine/engine');
const { proofFor } = require('../reasoning-engine/proof');
const data = require('./sample-data.json');
const byCode = indexCourses(data.courses);
const student = id => data.students.find(s => s.student_id === id);
const done = s => new Set(s.completed_courses);
let n = 0; const t = (name, fn) => { fn(); n++; console.log('PASS', name); };

t('catalogue has 27 courses and 5 students', () => {
  assert.strictEqual(data.courses.length, 27);
  assert.strictEqual(data.students.length, 5);
});
t('fresh student: only no-prerequisite courses eligible', () => {
  assert.deepStrictEqual(eligibleCourses(data.courses, done(student('BSAI-2026-001'))).sort(),
    ['CS101', 'CS102', 'MTH101']);
});
t('Ali Raza can take CS501', () =>
  assert.strictEqual(isEligible(byCode, done(student('BSAI-2024-017')), 'CS501'), true));
t('CS502 missing for Ali Raza is exactly CS501', () =>
  assert.deepStrictEqual(missingPrerequisites(byCode, done(student('BSAI-2024-017')), 'CS502'), ['CS501']));
t('CS601 transitive missing is CS501 + CS502', () =>
  assert.deepStrictEqual(missingPrerequisites(byCode, done(student('BSAI-2024-017')), 'CS601'), ['CS501', 'CS502']));
t('recommend ranks CS501 first for Ali Raza, load within 18 credits', () => {
  const r = recommend(data.courses, student('BSAI-2024-017'));
  assert.strictEqual(r.ranked[0].code, 'CS501');
  assert.ok(r.suggestedCredits <= 18 && r.suggestedCredits > 0);
});
t('CS501 unlocks CS502 and CS604', () => {
  const u = unlocks(data.courses, 'CS501');
  assert.ok(u.includes('CS502') && u.includes('CS604'));
});
t('broken record detected for Bilal Ahmed (CS502)', () => {
  const b = brokenRecords(byCode, done(student('BSAI-2023-042')));
  assert.deepStrictEqual(b, [{ code: 'CS502', missing: ['CS202', 'CS301', 'CS501', 'MTH201', 'MTH301'] }]);
});
t('final-semester student: CS801, CS802, CS803 eligible', () =>
  assert.deepStrictEqual(eligibleCourses(data.courses, done(student('BSAI-2022-003'))).sort(),
    ['CS801', 'CS802', 'CS803']));
t('proof verdict YES for CS501 / NOT YET for CS502 (Ali Raza)', () => {
  assert.strictEqual(proofFor(byCode, student('BSAI-2024-017'), 'CS501').verdict, 'YES');
  assert.strictEqual(proofFor(byCode, student('BSAI-2024-017'), 'CS502').verdict, 'NOT YET');
});
t('unknown prerequisite blocks eligibility', () => {
  const cs = [{ code: 'X1', title: 'X', credit_hours: 3, recommended_semester: 1,
                category: 'Core', prerequisites: ['NOPE'] }];
  assert.strictEqual(isEligible(indexCourses(cs), new Set(), 'X1'), false);
});
console.log(`\n${n}/${n} tests passed`);
