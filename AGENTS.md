# Agent Guidelines — DevKit

Adapted from Karpathy-inspired guidelines (`multica-ai/andrej-karpathy-skills`, MIT)
and Ponytail "lazy senior dev" mode (`DietrichGebert/ponytail`) for the **DevKit**
project.

Bias: caution over speed on non-trivial work. For trivial tasks (typos, obvious
one-liners, pure documentation edits), use judgment; not every change needs the
full process.

---

## 1. Think before coding

Understand first, then act. A small diff you don't understand is a second bug.

- Read the task, the relevant docs (`docs/ARCHITECTURE.md`, `docs/DESIGN.md`),
  and the code it touches. Trace the real flow end to end.
- State assumptions explicitly. If uncertain, ask instead of guessing.
- If a request has several valid interpretations, list them; don't pick silently.
- If something is unclear, stop, name what's unclear, and ask.
- Push back when a simpler approach exists: "Do you actually need X, or does Y cover it?"
- Surface tradeoffs and inconsistencies instead of hiding them.

---

## 2. Simplicity first

The best code is the code never written. Before writing anything, stop at the
first rung that holds:

1. Does this need to be built at all? (YAGNI — check if it belongs to a later Phase.)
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
  naive heuristic, temporary local fallback) with a `ponytail:` comment naming
  the ceiling and upgrade path.
- Test: would a senior engineer call this overcomplicated? If yes, simplify.

Never cut corners on:

- Understanding the problem
- Input validation at trust boundaries (especially client vs. server-authoritative events)
- Error handling that prevents data loss (event streams, credit ledger, grading jobs)
- Security, sandbox isolation, and accessibility (WCAG 2.2 AA)
- Real-world calibration (clocks drift, STT mishears TR/EN terms, networks drop)
- Anything explicitly requested

---

## 3. Surgical changes

Touch only what you must. Every changed line should trace to the request.

- Don't "improve" adjacent code, comments or formatting.
- Don't refactor things that aren't broken. Match the existing style.
- Bug fix = root cause, not symptom. Find every caller of the function you touch
  and fix the shared function once, instead of patching only the reported path.
- Dead code: remove only imports, variables and functions that YOUR change made
  unused. Mention other dead code; don't delete it unless asked.

---

## 4. Goal-driven execution & TDD workflow

Turn every task into verifiable goals, then loop until verified.

| Instead of       | Do                                                   |
| ---------------- | ---------------------------------------------------- |
| "Add validation" | Write checks for invalid inputs, then make them pass |
| "Fix the bug"    | Write a check that reproduces it, then make it pass  |
| "Refactor X"     | Make sure checks pass before and after               |

For multi-step tasks, state a short plan first:

```text
1. [Step] -> verify: [check]
2. [Step] -> verify: [check]
```

### Mandatory TDD Workflow (Red → Green → Refactor)

Test-Driven Development is the default methodology for all non-trivial production code:

1. **Read & Align:** Check `docs/ARCHITECTURE.md` (API/gRPC/WSS/event contracts) and
   `docs/DESIGN.md` (UI/UX & accessibility rules) before writing any test.
2. **RED — Write a failing test first:**
   - **Python (`services/api`, `services/voice-agent`, `services/grader`):**
     Add a failing `pytest` test and run `uv run pytest <path>` to confirm it fails.
   - **Frontend / Schema (`apps/web`, `packages/event-schema`):**
     Add a failing test (Vitest / Testing Library) and run `pnpm --filter <pkg> test` to confirm it fails.
   - **HTTP API endpoints (`services/api`):**
     Add or update a Bruno `.bru` test request (with assertions on status code, payload schema, and side effects) and run `bru run` via CLI to confirm it fails.
   - **Go (`services/sandbox-orch`):**
     Add a failing `*_test.go` test and run `go test ./...` to confirm it fails.
   - *Rule:* Never skip watching the test fail for the right reason before implementing.
3. **GREEN — Minimum code to pass:**
   - Write the smallest, cleanest implementation that makes the failing test(s) pass.
   - Re-run the targeted test and verify it passes.
4. **REFACTOR — Keep it green:**
   - Simplify code and remove duplication only after tests are green.
   - Re-run the full relevant test suite (unit + Bruno CLI API tests + typecheck/lint).
5. **Verify before finishing:**
   - Every task ends with concrete command output proving tests pass.

Testing rules:

- Test frameworks (`pytest`, `vitest`, Playwright, Bruno collections) are allowed
  dependencies; the "no new dependency" rule does not apply to them.
- Keep tests minimal and focused on **behavior and contracts**, not internal
  implementation details. No speculative fixtures, mocks, or test-only helpers.
- Trivial one-liners, typos, and pure documentation/config changes need no test.

---

## 5. Project-Specific Guidelines (DevKit)

### 5.1 Documentation Map (Source of Truth)

Always consult these before making architectural or UI decisions:

- `docs/devkit-mulakat-proje-dokumani.md` — Product vision, interview modes, pricing, Phase 0–3 roadmap.
- `docs/ARCHITECTURE.md` — System context, container topology, REST/gRPC/WSS contracts, event envelope, state machine, PostgreSQL schema, security, SLOs, Phase 0 slice.
- `docs/DESIGN.md` — Dark engineering UI tokens, component catalog, ASCII wireframes for all 11 screens, interaction rules, keyboard shortcuts, WCAG 2.2 AA & TR/EN i18n rules.
- `docs/mimari-analiz-ve-degisiklikler.md` — Rationale behind v1 → v2 architectural decisions.

### 5.2 Required Toolchain & Cross-Platform Prerequisites

Team members work across **Linux**, **macOS**, and **Windows 11 (WSL2)**. Use the tools below consistently — do not introduce conflicting package managers:

| Tool | Scope / Who Needs It | Min Version | Usage Rule |
| --- | --- | --- | --- |
| **`pnpm` / `pnx`** | All (`apps/web`, `packages/event-schema`) | 10+ (Node 22+) | Always use `pnpm` (`pnpm install`, `pnpm test`, `pnpm typecheck`) and `pnx` (instead of `npx`; `pnpm dlx` on older pnpm). Never use `npm`, `npx`, or `yarn`. |
| **`uv`** | Backend/AI (`services/api`, `services/voice-agent`, `services/grader`) | 0.5+ (Python 3.12+) | Always use `uv` (`uv sync`, `uv add`, `uv run pytest`, `uv run ruff`). Never use raw `pip` or manual venvs. |
| **`bru` (Bruno CLI)** | API & Integration Testing | 2+ | Store collections under `tests/bruno/` (version-controlled `.bru` files). Run automated API tests via CLI (`bru run ... --env local`), not ad-hoc `curl` scripts. |
| **`docker` & `docker compose`** | All (local Postgres, Redis, MinIO, LiveKit) | Docker 24+ / Compose v2 | Keep local services reproducible via `docker compose`. On Windows 11, run inside **WSL2**. |
| **`gh` (GitHub CLI)** | All (PRs, issues, CI checks) | 2.40+ | Use `gh pr`, `gh issue`, `gh run` for GitHub workflows. |
| **`go`** | `services/sandbox-orch` contributors | 1.23+ | Always run `go test ./...` and `go vet ./...` locally before finishing changes. |
| **`runsc` (gVisor)** | `services/sandbox-orch` runtime (Linux native / WSL2 Linux Docker) | Latest release | Default runtime is always `--runtime=runsc` with `--network=none`. |

**Cross-platform rules (macOS & Windows 11):**
- **Windows 11:** Always clone and develop inside **WSL2** (e.g. `~/projects/devkit`, never under `/mnt/c/`), to keep file watching fast, line endings LF (`.gitattributes`), and Docker/gVisor compatible.
- **gVisor (`runsc`) portability:** `runsc` requires a Linux kernel. Production, CI, and Linux/WSL2-Engine hosts MUST default to `--runtime=runsc` + `--network=none`. Because macOS and Docker Desktop VMs do not ship `runsc` by default, `services/sandbox-orch` may accept an explicit local-only dev override (`SANDBOX_RUNTIME=runc`, never the default, still enforcing `--network=none` and CPU/memory/PID limits, marked with a `ponytail:` comment) so macOS/Windows contributors can run full-stack local tests without weakening production defaults. Full setup instructions per OS are in `README.md`.

### 5.3 Current Scope: Phase 0 (MVP) First

*(Living section — update this section whenever the team graduates to the next Phase or pulls a feature into scope.)*

Build strictly according to the phased delivery plan (`docs/ARCHITECTURE.md` §17, `docs/devkit-mulakat-proje-dokumani.md` §13):

- **Phase 0 (MVP):** Live Coding (Python + TypeScript), 2D Behavioral (waveform, no 3D avatar), TR/EN voice interviewer, `sandbox-orch` in Docker + gVisor mode (exposing the exact same gRPC `SandboxService` and Gateway WSS contract), Redis Streams event log, deterministic Hint Rule Engine, deterministic + LLM Grader, B2C coaching report, basic paste/focus telemetry.
- **Out of scope until requested (Phase 1–3):** `Three.js` 3D room, `React Flow` System Design, `vCluster + Kata` Incident ER mode, SSO/SAML/SCIM, LiveKit Egress video recording, credit billing, ATS connectors, Helm/Terraform on-prem packaging.

Keep all intentional architectural choices (monorepo split, Go sandbox gateway/gRPC boundary, Redis Streams event log, PostgreSQL `SKIP LOCKED` job queue, `packages/event-schema`) intact — do not replace them with ad-hoc shortcuts, and keep code minimal inside each service.

### 5.4 Non-Negotiable Architectural & UI Invariants

Never violate these rules even when simplifying:

1. **Server-Authoritative Evidence:** `code_diff`, `code_snapshot`, `test_run`, and `terminal_cmd` events originate from `services/sandbox-orch`, never trusted from the browser. Client only sends `diagram_diff`, `activity`, and `proctoring_flag`.
2. **Single Ordered Event Stream:** All session events flow through `Redis Streams` (`session:{id}:events`) with server-assigned `seq` and `server_ts_ms`. LiveKit Data Channel is strictly one-way (`voice-agent` → `apps/web` UI hints only).
3. **Isolated Hidden Tests:** Hidden test files are never mounted or copied into the candidate's sandbox; they run after session end on the final workspace snapshot inside a clean, network-disabled sandbox.
4. **No Solution Leakage:** `reference_solution_ref` is read exclusively by `services/grader`, never injected into the interviewer persona LLM prompt. Hints are triggered deterministically by the Hint Rule Engine and emitted via `give_hint(level)`.
5. **Grounded Grading:** Grader outputs must pass 3-layer verification (session ownership of evidence IDs, exact substring `quote` verification, and deterministic metrics not re-scored by LLM).
6. **UI & Accessibility (`docs/DESIGN.md`):**
   - Active interview workspace occupies ≥75% of the viewport on desktop (`≥1280px`), dark theme by default.
   - Never display scores/grades during an active session.
   - Never show accusatory proctoring warnings to the candidate (handle discrepancies via natural verbal follow-ups).
   - Never rely on color alone — pair with icon + text.
   - Support TR & EN equally: leave ~30% width headroom for Turkish text, keep technical terms untranslated, and use locale-aware casing (`toLocaleUpperCase('tr-TR')`) to avoid `i/İ` and `I/ı` bugs.

### 5.5 Git Workflow, Commit Standard & Conflict Resolution

#### Commit Message Standard (Conventional Commits)

All commits MUST follow **Conventional Commits** (`<type>(<scope>): <short imperative summary>`):

- **Allowed `<type>` values:**
  - `feat` — New user-facing or service feature
  - `fix` — Bug fix
  - `test` — Adding or updating tests (unit, integration, Bruno `.bru` collections)
  - `refactor` — Code change that neither fixes a bug nor adds a feature
  - `docs` — Documentation only (`docs/`, `AGENTS.md`, `README.md`)
  - `chore` — Tooling, dependencies, `.gitignore`, build/config maintenance
  - `infra` — Docker Compose, gVisor/sandbox images, Helm/Terraform, CI workflows
- **Standard `<scope>` values:** `web`, `api`, `voice-agent`, `sandbox-orch`, `grader`, `event-schema`, `scenarios`, `bruno`, `docs`, `infra`, `repo`. (Omit scope only for repo-wide root changes.)
- **Formatting & discipline:**
  - Keep the subject line imperative, lowercase, ≤72 characters, no trailing period (e.g. `feat(api): add POST /v1/sessions with credit reservation`).
  - Keep commits small, atomic, and single-purpose. Never bundle unrelated changes.
  - Never commit secrets, `.env` files, or failing tests — all affected tests must pass before committing.
  - Breaking contract changes (`packages/event-schema`, REST/gRPC/WSS) must use `!` (e.g. `feat(event-schema)!: require quote in rubric evidence`) and explain migration impact in the commit body.

#### Branching & Collaboration (Hackathon Team)

- Default branch is `main`. Never force-push to `main` or any shared branch.
- Work on short-lived task branches: `<type>/<scope>-<short-slug>` (e.g. `feat/api-session-lifecycle`, `fix/web-tr-casing`).
- Sync frequently (`git fetch origin && git rebase origin/main` on your personal branch; use `git merge origin/main` if multiple teammates share the same branch) and open small PRs via `gh pr create`.

#### Git Conflict Resolution Rules

When a merge or rebase conflict occurs:

1. **Understand both sides first:** Never blindly accept `--ours` or `--theirs` and silently drop a teammate's work. Inspect both intents (`git log --merge -p <file>`) and preserve both behaviors.
2. **Never hand-merge lockfiles or generated code:**
   - For `pnpm-lock.yaml`, `uv.lock`, or `go.sum`: resolve conflicts in the manifest (`package.json`, `pyproject.toml`, `go.mod`) first, then regenerate the lockfile via `pnpm install`, `uv lock`, or `go mod tidy`.
   - For generated schema types (`packages/event-schema`): resolve the source JSON Schema first, then regenerate TS/Python/Go bindings.
3. **Escalate contract conflicts:** If two teammates changed the same API, gRPC, WSS, or `packages/event-schema` contract incompatibly, do NOT guess or overwrite silently — coordinate with the teammate on the PR/chat and align with `docs/ARCHITECTURE.md` before finishing the merge.
4. **Verify before continuing/committing:**
   - Confirm zero conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`) remain (`git diff --check`).
   - Re-run all affected test suites (`uv run pytest`, `pnpm test`, `go test ./...`, `bru run`) and confirm they are green before completing `git rebase --continue` or committing the merge.
