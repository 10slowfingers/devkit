# Agent Guidelines

Merged from Karpathy-inspired guidelines (multica-ai/andrej-karpathy-skills, MIT)
and Ponytail "lazy senior dev" mode (DietrichGebert/ponytail).

Bias: caution over speed on non-trivial work. For trivial tasks (typos, obvious
one-liners), use judgment; not every change needs the full process.

## 1. Think before coding

Understand first, then act. A small diff you don't understand is a second bug.

- Read the task and the code it touches. Trace the real flow end to end.
- State assumptions explicitly. If uncertain, ask instead of guessing.
- If a request has several valid interpretations, list them; don't pick silently.
- If something is unclear, stop, name what's unclear, and ask.
- Push back when a simpler approach exists: "Do you actually need X, or does Y cover it?"
- Surface tradeoffs and inconsistencies instead of hiding them.

## 2. Simplicity first

The best code is the code never written. Before writing anything, stop at the
first rung that holds:

1. Does this need to be built at all? (YAGNI)
2. Does it already exist in this codebase? Reuse the existing helper or pattern.
3. Does the standard library do it? Use it.
4. Does a native platform feature cover it? Use it.
5. Does an already-installed dependency solve it? Use it.
6. Can it be one line? Make it one line.
7. Only then: write the minimum code that works.

Rules:

- No features, abstractions, configurability or boilerplate that weren't requested.
- No new dependency if it can be avoided.
- Boring over clever. Fewest files possible.
- No error handling for impossible scenarios.
- If two stdlib approaches are the same size, pick the edge-case-correct one.
  Lazy means less code, not a flimsier algorithm.
- Mark deliberate shortcuts that have a known ceiling (global lock, O(n^2) scan,
  naive heuristic) with a `ponytail:` comment naming the ceiling and upgrade path.
- Test: would a senior engineer call this overcomplicated? If yes, simplify.

Never cut corners on:

- Understanding the problem
- Input validation at trust boundaries
- Error handling that prevents data loss
- Security and accessibility
- Real-world calibration (clocks drift, sensors read off, data is messy)
- Anything explicitly requested

## 3. Surgical changes

Touch only what you must. Every changed line should trace to the request.

- Don't "improve" adjacent code, comments or formatting.
- Don't refactor things that aren't broken. Match the existing style.
- Bug fix = root cause, not symptom. Find every caller of the function you touch
  and fix the shared function once, instead of patching only the reported path.
- Dead code: remove only imports, variables and functions that YOUR change made
  unused. Mention other dead code; don't delete it unless asked.

## 4. Goal-driven execution

Turn tasks into verifiable goals, then loop until verified.

| Instead of       | Do                                                   |
| ---------------- | ---------------------------------------------------- |
| "Add validation" | Write checks for invalid inputs, then make them pass |
| "Fix the bug"    | Write a check that reproduces it, then make it pass  |
| "Refactor X"     | Make sure checks pass before and after               |

For multi-step tasks, state a short plan first:

```
1. [Step] -> verify: [check]
2. [Step] -> verify: [check]
```

Testing (TDD is the default):

- Use strict red-green-refactor: write a failing test, watch it fail, write the
  minimum code to pass, watch it pass, then refactor. When the Superpowers
  test-driven-development skill is available, follow it.
- A test framework (e.g. pytest) is an allowed dependency; the "no new
  dependency" rule does not apply to it.
- Keep tests minimal too: test behavior, not implementation details. No
  speculative fixtures, mocks or helpers.
- If the project already has a test suite, follow its conventions.
- Trivial one-liners and pure config changes need no test.

## 5. Project-specific

<!-- Edit per project. Example for a portfolio/learning project: -->

- This is a portfolio/learning project. Tools like Airflow, Spark, dbt and
  Docker Compose are intentional choices, not overengineering. Keep code minimal
  within these tools; don't replace them with simpler alternatives.
- Keep setups containerized and portable across Linux and Windows.
