# Sample Input and Output

All outputs below were produced by the actual system (`python -m src.cli --scenario N`) on the shipped sample knowledge base (27 courses). Full Markdown reports: `docs/sample_outputs/scenario1.md` … `scenario5.md`.

## Scenario Summary (measured)

| # | Student | Semester | Completed | Eligible | Blocked | Conflicts | Trace steps |
|---|---|---|---|---|---|---|---|
| 1 | Ayesha Khan (fresh) | 1 | 0 | 3 | 24 | 0 | 384 |
| 2 | Ali Raza (mid-program) | 4 | 9 | 6 | 12 | 0 | 263 |
| 3 | Bilal Ahmed (broken record) | 5 | 4 | 5 | 18 | 1 | 317 |
| 4 | Fatima Noor (long chain) | 8 | 3 | 4 | 20 | 0 | 341 |
| 5 | Hassan Tariq (final semester) | 8 | 24 | 3 | 0 | 0 | 219 |

Every scenario's eligible set and ranking were cross-checked against SWI-Prolog 10.0.0 running `reasoning/rules.pl`: **5/5 agree** on both.

## Scenario 2 in Detail

**Input**

```
Student: Ali Raza (BSAI-2024-017), current semester 4
Completed: CS101, CS102, MTH101, CS201, MTH201, CS202, CS301, MTH301, CS302
```

**Output (ranked recommendations)**

Ranking key: semester fit (R4), unlock value (R5), Core before Elective (R6), course code (R8).

```
#1 CS501 Artificial Intelligence — unlocks 10 later courses
#2 CS402 Theory of Automata     — unlocks 3
#3 CS303 Computer Networks      — unlocks 1
#4 CS401 Operating Systems      — unlocks 1
#5 CS403 Software Engineering   — unlocks 1
#6 CS503 Data Mining            — unlocks 1; Elective, so Core courses rank first
Suggested load: all six = 18 credit hours (cap 18)
```

**Blocked with exact missing prerequisites (excerpt)**

```
CS502 Machine Learning: missing CS501 (direct)
CS601 Deep Learning: missing CS502 (direct), CS501 (transitive)
CS801 AI Agents: missing CS604, CS601 (direct), CS402, CS501, CS502 (transitive)
```

**Backward-chaining proof for `eligible(CS601)` (excerpt)**

```
[FAIL] eligible(CS601) — Deep Learning
  [PASS] not completed(CS601)
  [FAIL] completed(CS502) — NOT completed — missing prerequisite
    [FAIL] completed(CS501) — NOT completed — missing prerequisite
      [PASS] completed(CS301)
      [PASS] completed(MTH301)
    [PASS] completed(MTH201)
    [PASS] completed(MTH301)
```

The FAIL leaves (CS502, CS501) are exactly the missing prerequisites reported by forward chaining — the two strategies agree, which `tests/test_chaining.py` asserts for every course × every scenario.

## Scenario 3: Broken Record Handling

Bilal's record marks CS502 completed while CS501, MTH201, MTH301, CS301, CS202 are missing. The system raises one `broken_completion_record` conflict and — importantly — does **not** let the bad record manufacture eligibility: CS601 stays blocked because its transitive requirements are still missing. The backward proof shows `completed(CS502)` failing with the detail "marked completed, but its own prerequisites below are missing (broken record)".

## Scenario 4: Long Prerequisite Chain

Fatima (semester 8, only semester-1 courses done) cannot reach CS701 Generative AI: its prerequisite chain needs until semester 13. The system reports CS701 as **blocked** with the earliest reachable semester and the exact missing chain, instead of recommending a course she cannot reach. A long chain is a blocked verdict, not a conflict — conflicts are reserved for circular prerequisites and broken completion records.

## Reproduce

```bash
python -m src.cli --scenario 2 --prove CS601
python -m src.cli --scenario 3 --report report.md
python -m src.cli --scenario 2 --prolog-check   # needs swipl on PATH
```
