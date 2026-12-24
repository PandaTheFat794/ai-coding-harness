# Mini Eval — Propose → Probe → Compose

> Use **only** when evaluating changes to `GEMINI.md`, `FULLSTACK-AI-WORKFLOW.md`, skills, or plugins (never run during normal coding tasks).

## 1. Fixed 3-Task Probe Set
- **T1 (Full-stack Web):** Build/edit 1 vertical slice with real DB/API + UI (`>= 3` controls), F5 reload persistence, and desktop/mobile render check.
- **T2 (IoT / Edge AI):** Implement/fix a communication or inference module with explicit failure modes (timeout, reconnect, physical units, mock-broker test or latency measurement).
- **T3 (Multi-file Bugfix / Refactor):** Modify core schema/API with repo-wide `Impact Sync` grep, green regression tests, and clean git staging.

## 2. 5-Metric Scorecard (Before vs After)
1. **Real checks pass:** Build, typecheck, linter, and tests green (`0` skipped assertions).
2. **Runtime & slop hygiene:** `0` console/network errors, no silent mocks, action-named UI copy.
3. **User corrections:** Number of redirect/fix prompts needed from the user (lower is better).
4. **Git & safety compliance:** No `--no-verify`, explicit `git add <file>`, no >5 MB binaries/secrets.
5. **Token & time overhead:** Tool calls and wall-clock time do not regress unreasonably.

## 3. Compose Rule (Keep vs Revert)
- **Keep:** Change clearly wins on `>= 2/3` probe tasks (or eliminates a recurring bug via tooling) without bloating `GEMINI.md`.
- **Revert / Prune:** If neutral or adds ceremony without measurable gain, revert immediately; mark/prune `lessons/*.md` entries once enforced by repo CI/linters.
