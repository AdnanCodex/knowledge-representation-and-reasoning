"use strict";
/* Node tests for the browser engine. Expectations are the Python
   engine's measured results (tests/ in the project root). */
const assert = require("assert");
const { advise, proveEligible, addCourse, updateCourse, deleteCourse,
  addPrerequisite, removePrerequisite, wouldCreateCycle, triplesFor, buildStudentReport } = require("./advisor.js");
const DATA = require("./data.json");

const S = i => DATA.students[i - 1]; // ranking = semester fit + unlock + core priority + code
const codes = list => list.map(a => a.course.code);

let r = advise(DATA.courses, S(1));
assert.deepStrictEqual(new Set(codes(r.eligible)), new Set(["CS101", "CS102", "MTH101"]));
assert.strictEqual(r.blocked.length, 24);
assert.strictEqual(r.conflicts.length, 0);

r = advise(DATA.courses, S(2));
assert.deepStrictEqual(codes(r.eligible), ["CS501", "CS402", "CS303", "CS401", "CS403", "CS503"]);
assert.strictEqual(r.suggested_credits, 18);
const cs601 = r.blocked.find(a => a.course.code === "CS601");
assert.deepStrictEqual(cs601.missing_direct, ["CS502"]);
assert.deepStrictEqual(cs601.missing_transitive, ["CS501"]);
assert.strictEqual(cs601.earliest_semester, 6);

r = advise(DATA.courses, S(3));
assert.strictEqual(r.conflicts.length, 1);
assert.strictEqual(r.conflicts[0].kind, "broken_completion_record");
assert.deepStrictEqual(new Set(r.conflicts[0].related),
  new Set(["CS501", "MTH201", "MTH301", "CS301", "CS202"]));
assert.strictEqual(r.blocked.find(a => a.course.code === "CS601").status, "blocked");

r = advise(DATA.courses, S(4));
assert.strictEqual(r.conflicts.length, 0, "Fatima has no conflicts");
assert.strictEqual(r.blocked.find(a => a.course.code === "CS701").earliest_semester, 13);

r = advise(DATA.courses, S(5));
assert.deepStrictEqual(codes(r.eligible), ["CS802", "CS801", "CS803"]); // Core priority (R6) puts CS802 first
assert.strictEqual(r.suggested_credits, 12);

const tree = proveEligible(DATA.courses, S(2), "CS601");
assert.strictEqual(tree.success, false);
const okTree = proveEligible(DATA.courses, S(2), "CS501");
assert.strictEqual(okTree.success, true);

// Forward/backward agreement for every course x scenario (mirrors Python test)
for (const s of DATA.students) {
  const res = advise(DATA.courses, s);
  const elig = new Set(codes(res.eligible));
  for (const c of DATA.courses) {
    assert.strictEqual(proveEligible(DATA.courses, s, c.code).success, elig.has(c.code),
      `${s.name}/${c.code} forward-backward disagreement`);
  }
  for (const a of [...res.eligible, ...res.blocked, ...res.completed]) {
    assert.ok(a.reasons.length > 0, `${a.course.code} lacks explanation`);
  }
}
// ---- CRUD: graph extends from user input, reasoning follows ----
let kb = DATA.courses;
// Create: new course CS802-dependent elective becomes eligible for Hassan
let res = addCourse(kb, { code: "CS804", title: "AI Agents Lab", credit_hours: 3,
  recommended_semester: 8, department: "Computer Science", category: "Elective",
  subjects: ["AI Agents"], prerequisites: ["CS801", "CS803"] });
assert.strictEqual(res.ok, true, res.errors.join(";"));
kb = res.courses;
assert.strictEqual(kb.length, 28);
r = advise(kb, S(5));
assert.ok(codes(r.eligible).includes("CS804") === false, "CS804 blocked until CS801/CS803 done");
const hassanPlus = { ...S(5), completed_courses: [...S(5).completed_courses, "CS801", "CS803"] };
assert.ok(codes(advise(kb, hassanPlus).eligible).includes("CS804"), "CS804 eligible after prereqs");
// Create rejects duplicate code and bad format
assert.strictEqual(addCourse(kb, { code: "CS804", title: "Dup", credit_hours: 3, recommended_semester: 8, prerequisites: [] }).ok, false);
assert.strictEqual(addCourse(kb, { code: "X1", title: "Bad", credit_hours: 3, recommended_semester: 8, prerequisites: [] }).ok, false);
// Cycle guard: CS101 <- CS801 would cycle (CS801 transitively requires CS101)
assert.strictEqual(wouldCreateCycle(kb, "CS101", "CS801"), true);
res = addPrerequisite(kb, "CS101", "CS801");
assert.strictEqual(res.ok, false);
assert.ok(res.errors[0].includes("cycle"));
// Edge add/remove changes eligibility live
res = addPrerequisite(kb, "CS403", "CS501");
assert.strictEqual(res.ok, true);
kb = res.courses;
r = advise(kb, S(2));
assert.ok(!codes(r.eligible).includes("CS403"), "CS403 blocked after adding CS501 edge");
res = removePrerequisite(kb, "CS403", "CS501");
assert.strictEqual(res.ok, true);
kb = res.courses;
assert.ok(codes(advise(kb, S(2)).eligible).includes("CS403"), "CS403 eligible again after edge removal");
// Update: change CS601 prerequisites to CS501 only -> Ali still blocked (CS501 not done)
res = updateCourse(kb, "CS601", { title: "Deep Learning", credit_hours: 3, recommended_semester: 6,
  department: "Computer Science", category: "Core", subjects: ["Deep Learning"], prerequisites: ["CS501"] });
assert.strictEqual(res.ok, true, res.errors.join(";"));
kb = res.courses;
assert.deepStrictEqual(advise(kb, S(2)).blocked.find(a => a.course.code === "CS601").missing_direct, ["CS501"]);
// Update rejects cycle-creating prerequisite set
res = updateCourse(kb, "CS101", { title: "Programming Fundamentals", credit_hours: 3, recommended_semester: 1,
  department: "Computer Science", category: "Core", subjects: [], prerequisites: ["CS601"] });
assert.strictEqual(res.ok, false);
// Delete: removing CS502 removes dangling edges and unblocks dependents' edge
res = deleteCourse(kb, "CS502");
assert.strictEqual(res.ok, true);
assert.ok(res.removedEdges.length >= 1);
kb = res.courses;
assert.ok(!kb.some(c => c.code === "CS502"));
assert.ok(kb.every(c => !c.prerequisites.includes("CS502")), "no dangling prerequisite references");
// Triples view reflects the edited KB
const tr = triplesFor(kb, "CS601");
assert.ok(tr.some(t => t.includes("hasPrerequisite CS501")));
assert.ok(tr.some(t => t.includes("requiresTransitively CS301")));
// ---- student report ----
{
  const rep = buildStudentReport(DATA.courses, S(2));
  assert.ok(rep.includes("Ali Raza"), "report names the student");
  assert.ok(rep.includes("CS501"), "report lists top recommendation");
  assert.ok(rep.includes("Suggested semester load (18 credits)"), "report load");
  assert.ok(!rep.includes("undefined"), "report has no undefined values");
}
console.log("demo advisor.js: all Node tests passed (reasoning + CRUD + report)");
