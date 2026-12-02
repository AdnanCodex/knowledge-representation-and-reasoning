"use strict";
/* Smart University Course Advisor — browser reasoning engine.
   Mirrors the Python/Prolog rules clause for clause:
   R1 transitive closure, R2 missing, R3 eligible/blocked,
   R4 semester fit, R5 unlock value, R6 core priority,
   R7 conflicts, R8 ranking (semester fit, unlock, core, code).
   (demo/test_advisor.js) against the Python engine's results. */

function buildIndex(courses) {
  const byCode = {};
  for (const c of courses) byCode[c.code] = c;
  return byCode;
}

function requiresTransitive(byCode, code) {
  const seen = new Set();
  const stack = [...byCode[code].prerequisites];
  while (stack.length) {
    const cur = stack.pop();
    if (seen.has(cur) || !byCode[cur]) continue;
    seen.add(cur);
    stack.push(...byCode[cur].prerequisites);
  }
  return seen;
}

function unlockValue(byCode, code) {
  const reverse = {};
  for (const c of Object.values(byCode)) {
    for (const p of c.prerequisites) {
      (reverse[p] = reverse[p] || new Set()).add(c.code);
    }
  }
  const seen = new Set();
  const stack = [...(reverse[code] || [])];
  while (stack.length) {
    const cur = stack.pop();
    if (seen.has(cur)) continue;
    seen.add(cur);
    stack.push(...(reverse[cur] || []));
  }
  return seen.size;
}

function longestIncompleteChain(byCode, code, completed) {
  if (completed.has(code)) return 0;
  const memo = {};
  function chain(cur, visiting) {
    if (completed.has(cur)) return 0;
    if (memo[cur] !== undefined) return memo[cur];
    if (visiting.has(cur)) return 0;
    const next = new Set(visiting); next.add(cur);
    let best = 0;
    for (const p of byCode[cur].prerequisites) {
      if (byCode[p]) best = Math.max(best, chain(p, next));
    }
    memo[cur] = best + 1;
    return memo[cur];
  }
  return chain(code, new Set());
}

function findCycles(byCode) {
  const cycles = [];
  const state = {};
  const stack = [];
  function visit(code) {
    state[code] = 1; stack.push(code);
    for (const p of byCode[code].prerequisites) {
      if (!byCode[p]) continue;
      if (state[p] === 1) cycles.push([...stack.slice(stack.indexOf(p)), p]);
      else if (!state[p]) visit(p);
    }
    stack.pop(); state[code] = 2;
  }
  for (const code of Object.keys(byCode)) if (!state[code]) visit(code);
  return cycles;
}

function missingFor(byCode, completed, code) {
  const direct = byCode[code].prerequisites.filter(p => !completed.has(p));
  const all = requiresTransitive(byCode, code);
  const transitive = [...all]
    .filter(p => !completed.has(p) && !direct.includes(p)).sort();
  return { direct, transitive, all: [...direct, ...transitive] };
}

function advise(courses, profile) {
  const byCode = buildIndex(courses);
  const completed = new Set(profile.completed_courses);
  const trace = [];
  const requires = {}, missing = {}, eligibleSet = new Set(), blockedSet = new Set();
  const semesterOk = {}, unlocks = {}, earliest = {};

  for (const c of courses) {
    requires[c.code] = requiresTransitive(byCode, c.code);
    for (const p of requires[c.code]) {
      trace.push({ rule: "R1 requires_transitive", conclusion: `requires_transitive(${c.code}, ${p})` });
    }
  }
  for (const c of courses) {
    const m = [...requires[c.code]].filter(p => !completed.has(p));
    missing[c.code] = m;
    for (const p of m) trace.push({ rule: "R2 missing_prerequisite", conclusion: `missing_prerequisite(${c.code}, ${p})` });
    if (!completed.has(c.code)) {
      if (m.length === 0) { eligibleSet.add(c.code); trace.push({ rule: "R3 eligible", conclusion: `eligible(${c.code})` }); }
      else { blockedSet.add(c.code); trace.push({ rule: "R3 blocked", conclusion: `blocked(${c.code})` }); }
    }
    semesterOk[c.code] = c.recommended_semester <= profile.current_semester + 1;
    trace.push({ rule: "R4 semester_appropriate", conclusion: `semester_appropriate(${c.code}, ${semesterOk[c.code]})` });
    unlocks[c.code] = unlockValue(byCode, c.code);
    trace.push({ rule: "R5 unlock_value", conclusion: `unlock_value(${c.code}, ${unlocks[c.code]})` });
    if (c.category === "Core") trace.push({ rule: "R6 core priority", conclusion: `core_priority(${c.code})` });
    const chainLen = longestIncompleteChain(byCode, c.code, completed);
    earliest[c.code] = chainLen === 0 ? profile.current_semester : profile.current_semester + chainLen - 1;
  }

  const ranked = [...eligibleSet].sort((a, b) => {
    const ca = byCode[a], cb = byCode[b];
    return ((semesterOk[a] ? 0 : 1) - (semesterOk[b] ? 0 : 1))
      || (-unlocks[a] + unlocks[b])
      || ((ca.category === "Core" ? 0 : 1) - (cb.category === "Core" ? 0 : 1))
      || a.localeCompare(b);
  });
  ranked.forEach((code, i) => trace.push({ rule: "R8 ranking", conclusion: `rank(${code}, ${i + 1})` }));
  const rankOf = {}; ranked.forEach((code, i) => { rankOf[code] = i + 1; });

  const conflicts = [];
  for (const cycle of findCycles(byCode)) {
    conflicts.push({ kind: "circular_prerequisite", course_code: cycle[0],
      message: `Circular prerequisite chain in the knowledge base: ${cycle.join(" -> ")}.` });
  }
  for (const code of [...completed].sort()) {
    if (!byCode[code]) continue;
    const broken = [...requires[code]].filter(p => !completed.has(p)).sort();
    if (broken.length) {
      conflicts.push({ kind: "broken_completion_record", course_code: code,
        message: `${code} is marked completed, but its prerequisites ${broken.join(", ")} are not completed. Verify the completion record.`,
        related: broken });
    }
  }
  function reasonsFor(code, status) {
    const c = byCode[code];
    const names = codes => codes.map(x => `${x} ${byCode[x] ? byCode[x].title : ""}`.trim()).join(", ");
    const reasons = [];
    if (status === "completed") {
      reasons.push(`${c.code} ${c.title} is already completed, so it is not recommended again (rule R3).`);
      return reasons;
    }
    const mf = missingFor(byCode, completed, code);
    if (status === "eligible") {
      reasons.push(c.prerequisites.length
        ? `Eligible: every prerequisite is completed — ${names([...c.prerequisites].sort())} (rule R3).`
        : "Eligible: this course has no prerequisites (rule R3).");
      reasons.push(semesterOk[code]
        ? `Semester-appropriate: recommended for semester ${c.recommended_semester} (rule R4).`
        : `Ahead of schedule: recommended for semester ${c.recommended_semester}; allowed but ranked lower (rule R4).`);
      reasons.push(`Unlock value: completing it opens ${unlocks[code]} later course(s) (rule R5).`);
      if (c.category === "Core") reasons.push("Core priority: compulsory courses rank before electives at equal unlock value (rule R6).");
      reasons.push(`Ranked #${rankOf[code]} among eligible courses by semester fit, unlock value, then core priority (rule R8).`);
    } else {
      if (mf.direct.length) reasons.push(`Not eligible: missing direct prerequisite(s) ${names(mf.direct)} (rule R2).`);
      if (mf.transitive.length) reasons.push(`Also missing indirect prerequisite(s) ${names(mf.transitive)} via the transitive closure (rule R1).`);
      reasons.push(`Earliest reachable in semester ${earliest[code]} if the missing chain is taken one course per semester.`);
    }
    return reasons;
  }

  const eligible = [], blocked = [], completedList = [];
  for (const c of courses) {
    const status = completed.has(c.code) ? "completed" : (eligibleSet.has(c.code) ? "eligible" : "blocked");
    const mf = missingFor(byCode, completed, c.code);
    const advice = {
      course: c, status,
      missing_direct: status === "completed" ? [] : mf.direct,
      missing_transitive: status === "completed" ? [] : mf.transitive,
      missing_all: status === "completed" ? [] : mf.all,
      semester_appropriate: semesterOk[c.code],
      unlock_value: unlocks[c.code],
      rank: rankOf[c.code] || null,
      earliest_semester: earliest[c.code],
      reasons: reasonsFor(c.code, status),
    };
    if (status === "eligible") eligible.push(advice);
    else if (status === "blocked") blocked.push(advice);
    else completedList.push(advice);
  }
  eligible.sort((a, b) => a.rank - b.rank);
  blocked.sort((a, b) => (a.earliest_semester - b.earliest_semester) || a.course.code.localeCompare(b.course.code));

  const suggested = []; let credits = 0;
  for (const a of eligible) {
    if (credits + a.course.credit_hours <= 18) { suggested.push(a); credits += a.course.credit_hours; }
  }
  return { profile, eligible, blocked, completed: completedList, conflicts, trace,
           suggested_load: suggested, suggested_credits: credits };
}

function proveEligible(courses, profile, code) {
  const byCode = buildIndex(courses);
  const completed = new Set(profile.completed_courses);
  function provePrereq(cur, visiting) {
    const c = byCode[cur];
    const isDone = completed.has(cur);
    const node = { goal: `completed(${cur})`, success: isDone,
      detail: isDone ? `${c.code} ${c.title} is in the completed courses`
                     : `${c.code} ${c.title} is NOT completed — missing prerequisite`,
      children: [] };
    if (visiting.has(cur)) { node.success = false; node.detail += " (cycle guard)"; return node; }
    const next = new Set(visiting); next.add(cur);
    for (const p of c.prerequisites) if (byCode[p]) node.children.push(provePrereq(p, next));
    if (node.children.length && !node.children.every(ch => ch.success)) {
      node.success = false;
      if (isDone) node.detail = `${c.code} ${c.title} is marked completed, but its own prerequisites below are missing (broken record), so the transitive requirement is not satisfied`;
    }
    return node;
  }
  const course = byCode[code];
  const root = { goal: `eligible(${code}) — ${course.code} ${course.title}`, success: true, detail: "", children: [] };
  root.children.push({ goal: `not completed(${code})`, success: !completed.has(code),
    detail: completed.has(code) ? "already completed" : "not yet completed", children: [] });
  if (!course.prerequisites.length) {
    root.children.push({ goal: `prerequisites of ${code}`, success: true, detail: "course has no prerequisites", children: [] });
  }
  for (const p of course.prerequisites) if (byCode[p]) root.children.push(provePrereq(p, new Set([code])));
  root.success = root.children.every(ch => ch.success);
  root.detail = root.success ? "all prerequisites satisfied" : "proof failed; failed leaves are the missing prerequisites";
  return root;
}

/* ---------------- Knowledge-base CRUD (v3) ----------------
   Pure helpers for editing the KB in the demo: add / update / delete
   courses and prerequisite edges. Every helper validates first and
   returns { ok, courses?, errors[] } without mutating its input.
   The cycle guard keeps the prerequisite graph acyclic, so the
   reasoning rules above always run on a consistent knowledge base. */

function ancestorsOf(courses, code) {
  const byCode = {}; courses.forEach(c => byCode[c.code] = c);
  const seen = new Set(), stack = [...(byCode[code] ? byCode[code].prerequisites : [])];
  while (stack.length) {
    const cur = stack.pop();
    if (seen.has(cur) || !byCode[cur]) continue;
    seen.add(cur); stack.push(...byCode[cur].prerequisites);
  }
  return seen;
}

function wouldCreateCycle(courses, courseCode, prereqCode) {
  if (courseCode === prereqCode) return true;
  return ancestorsOf(courses, prereqCode).has(courseCode);
}

function validateCourseInput(courses, input, editingCode) {
  const errors = [];
  const code = String(input.code || "").trim().toUpperCase();
  if (!/^[A-Z]{2,4}\d{3}$/.test(code)) errors.push("Course code must look like CS601 or AI311 (2-4 letters + 3 digits).");
  if (code !== editingCode && courses.some(c => c.code === code)) errors.push(`Course code ${code} already exists in the knowledge base.`);
  if (!String(input.title || "").trim()) errors.push("Course title is required.");
  const cr = Number(input.credit_hours);
  if (!Number.isInteger(cr) || cr < 1 || cr > 6) errors.push("Credit hours must be a whole number between 1 and 6.");
  const sem = Number(input.recommended_semester);
  if (!Number.isInteger(sem) || sem < 1 || sem > 8) errors.push("Recommended semester must be between 1 and 8.");
  const known = new Set(courses.map(c => c.code));
  for (const p of input.prerequisites || []) {
    if (p === code) errors.push("A course cannot be its own prerequisite.");
    else if (!known.has(p)) errors.push(`Prerequisite ${p} does not exist in the knowledge base.`);
    else if (wouldCreateCycle(courses.filter(c => c.code !== code), code, p) ||
             ancestorsOf(courses, p).has(code)) {
      errors.push(`Adding ${p} as a prerequisite of ${code} would create a prerequisite cycle (${code} is already required, directly or indirectly, before ${p}). The knowledge base must stay acyclic.`);
    }
  }
  return errors;
}

function normaliseCourse(input) {
  return {
    code: String(input.code).trim().toUpperCase(),
    title: String(input.title).trim(),
    credit_hours: Number(input.credit_hours),
    recommended_semester: Number(input.recommended_semester),
    department: String(input.department || "Computer Science").trim() || "Computer Science",
    programs: input.programs && input.programs.length ? input.programs : ["BS Artificial Intelligence"],
    prerequisites: [...new Set((input.prerequisites || []).map(p => String(p).trim().toUpperCase()))],
    subjects: [...new Set((input.subjects || []).map(s => String(s).trim()).filter(Boolean))],
    category: input.category === "Elective" ? "Elective" : "Core",
  };
}

function addCourse(courses, input) {
  const errors = validateCourseInput(courses, input, null);
  if (errors.length) return { ok: false, errors };
  return { ok: true, errors: [], courses: [...courses, normaliseCourse(input)] };
}

function updateCourse(courses, code, input) {
  const errors = validateCourseInput(courses, { ...input, code }, code);
  if (!courses.some(c => c.code === code)) errors.push(`Course ${code} does not exist.`);
  if (errors.length) return { ok: false, errors };
  const updated = normaliseCourse({ ...input, code });
  return { ok: true, errors: [], courses: courses.map(c => c.code === code ? updated : c) };
}

function deleteCourse(courses, code) {
  if (!courses.some(c => c.code === code)) return { ok: false, errors: [`Course ${code} does not exist.`] };
  const removedEdges = [];
  const next = courses.filter(c => c.code !== code).map(c => {
    if (c.prerequisites.includes(code)) removedEdges.push(`${c.code} <- ${code}`);
    return { ...c, prerequisites: c.prerequisites.filter(p => p !== code) };
  });
  return { ok: true, errors: [], courses: next, removedEdges };
}

function addPrerequisite(courses, courseCode, prereqCode) {
  const course = courses.find(c => c.code === courseCode);
  if (!course) return { ok: false, errors: [`Course ${courseCode} does not exist.`] };
  if (!courses.some(c => c.code === prereqCode)) return { ok: false, errors: [`Prerequisite ${prereqCode} does not exist.`] };
  if (course.prerequisites.includes(prereqCode)) return { ok: false, errors: [`${prereqCode} is already a prerequisite of ${courseCode}.`] };
  if (wouldCreateCycle(courses, courseCode, prereqCode)) {
    return { ok: false, errors: [`Rejected: ${courseCode} <- ${prereqCode} would create a prerequisite cycle. ${courseCode} is already required before ${prereqCode}, so the reverse edge is inconsistent.`] };
  }
  return { ok: true, errors: [], courses: courses.map(c => c.code === courseCode ? { ...c, prerequisites: [...c.prerequisites, prereqCode] } : c) };
}

function removePrerequisite(courses, courseCode, prereqCode) {
  const course = courses.find(c => c.code === courseCode);
  if (!course) return { ok: false, errors: [`Course ${courseCode} does not exist.`] };
  if (!course.prerequisites.includes(prereqCode)) return { ok: false, errors: [`${prereqCode} is not a prerequisite of ${courseCode}.`] };
  return { ok: true, errors: [], courses: courses.map(c => c.code === courseCode ? { ...c, prerequisites: c.prerequisites.filter(p => p !== prereqCode) } : c) };
}

function triplesFor(courses, code) {
  const c = courses.find(x => x.code === code);
  if (!c) return [];
  const t = [
    `${code} rdf:type Course`,
    `${code} hasTitle "${c.title}"`,
    `${code} hasCreditHours ${c.credit_hours}`,
    `${code} recommendedInSemester ${c.recommended_semester}`,
    `${code} belongsToDepartment "${c.department}"`,
    `${code} hasCategory ${c.category}`,
  ];
  c.prerequisites.forEach(p => t.push(`${code} hasPrerequisite ${p}`));
  c.subjects.forEach(s => t.push(`${code} coversSubject "${s}"`));
  [...ancestorsOf(courses, code)].sort().forEach(a => {
    if (!c.prerequisites.includes(a)) t.push(`${code} requiresTransitively ${a}  (inferred)`);
  });
  return t;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { advise, proveEligible, requiresTransitive, unlockValue, missingFor, buildIndex, buildStudentReport,
    ancestorsOf, wouldCreateCycle, validateCourseInput, addCourse, updateCourse, deleteCourse,
    addPrerequisite, removePrerequisite, triplesFor };
}

function buildStudentReport(courses, profile) {
  const r = advise(courses, profile);
  const byCode = {}; courses.forEach(c => { byCode[c.code] = c; });
  const totalCr = courses.reduce((t, c) => t + c.credit_hours, 0);
  const doneCr = r.completed.reduce((t, a) => t + a.course.credit_hours, 0);
  const L = [];
  L.push(`# CourseCompass — Student Report`);
  L.push(``);
  L.push(`**Student:** ${profile.name} (${profile.student_id}) · Semester ${profile.current_semester}`);
  L.push(`**Progress:** ${r.completed.length}/${courses.length} courses · ${doneCr}/${totalCr} credits (${totalCr ? Math.round(doneCr / totalCr * 100) : 0}%)`);
  L.push(``);
  L.push(`## Recommended next (ranked)`);
  if (!r.eligible.length) L.push(`No eligible courses right now.`);
  r.eligible.forEach(a => {
    L.push(`${a.rank}. **${a.course.code} — ${a.course.title}** (${a.course.credit_hours} cr, Semester ${a.course.recommended_semester}) — unlocks ${a.unlock_value} course(s)`);
    a.reasons.forEach(x => L.push(`   - ${x}`));
  });
  L.push(``);
  L.push(`## Suggested semester load (${r.suggested_credits} credits)`);
  L.push(r.suggested_load.length ? r.suggested_load.map(a => `${a.course.code} (${a.course.credit_hours} cr)`).join(", ") : "—");
  L.push(``);
  L.push(`## Blocked courses`);
  if (!r.blocked.length) L.push(`None.`);
  r.blocked.forEach(a => L.push(`- **${a.course.code} — ${a.course.title}**: missing ${a.missing_direct.join(", ") || "—"} (earliest semester ${a.earliest_semester})`));
  L.push(``);
  L.push(`## Completed`);
  L.push(r.completed.length ? r.completed.map(a => a.course.code).join(", ") : "None yet.");
  if (r.conflicts.length) {
    L.push(``); L.push(`## Conflicts`);
    r.conflicts.forEach(c => L.push(`- ${c.message}`));
  }
  L.push(``);
  L.push(`Generated by CourseCompass (KRR-Based Smart University Course Advisor) — Muhammad Adnan. Every verdict above is proved from the prerequisite knowledge base; no ML/DL used.`);
  return L.join("\n");
}
