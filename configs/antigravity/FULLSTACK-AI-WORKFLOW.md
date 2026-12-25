# Senior Full-stack AI Coding Workflow — Tier 2–3 Guide

> Applies to **Antigravity (`agy`) and Claude Code** for Tier 2–3 work (Codex uses `~/.codex/FULLSTACK-AI-WORKFLOW.md`). Global rules (`GEMINI.md`) cover Tier 1 invariants, OS/resource limits, Git safety, and anti-slop copy; this file defines multi-phase execution only.

## Pick the right Tier

| Tier | Scope | Required artifacts | Git |
|---|---|---|---|
| **Tier 1** | Self-contained edit, landing, or utility MVP (`<= 8` files, single-phase) | Optional `NOTES.md` | Local commit on `main`, ask before `push` |
| **Tier 2** | Multi-module feature (`> 8` files) or complex Auth/DB/architecture | `SPEC.md` + `TODO.md` (+ `DESIGN.md` if new/redesigned UI, `NOTES.md` if needed, `ADR-*.md` for risky schema/arch changes) | `feat/*` or `fix/*` → `main` |
| **Tier 3** | ≥ 3 phases / multi-session / production | All 6 phases using `SPEC.md` + `TODO.md` (`## Status` ≤15 lines + `[ ]`/`[~]`/`[x]` slices with changed files & measured test proof; `git log` replaces extra status files) + `DESIGN.md` (`PRODUCT.md` only if `impeccable init` runs) + `ADR-*.md` + `scratch/` | GitHub Flow (`main` green + `vX.Y.Z` tags; `git worktree` for risky refactors) |

## 6-Phase Loop

`[1] Define → [2] Design (2a BE/Contract · 2b UI) → [3] Plan & Bootstrap → [4] Build ⟲ → [5] Verify (4 layers) → [6] Review & Ship`

**3 approval gates (Tier 2–3 interactive; `agy -p` logs assumptions in `NOTES.md`):** (1) after Phase 1: `SPEC.md`; (2) after Phase 2–3: API contract, DB schema, UI direction, and test list; (3) after Phase 5–6: real run outputs + Goldfish diff review before commit/merge.

| # | Phase | Skills (`skills.json` + 1 member/sub-step) | Done criteria | Cost |
|---|---|---|---|---|
| 1 | Define | `brainstorming` | `SPEC.md`: goals, user flows, out-of-scope, NFRs (auth, latency/RAM, failure modes) | low |
| 2a | Design BE/Data | `api-design` / `security-review` / `contract-first` / `architecture-decision-records` (`arch-devops`); `database-migrations` / `postgres-patterns` / `prisma-patterns` / `mysql-patterns` (`stack-web-js`) | Executable API contract (OpenAPI/Zod/TS/Pydantic), reversible DB migrations, auth boundaries, `ADR-*.md` for hard-to-reverse choices | med |
| 2b | Design UI | Follow **Phase 2b UI Routing** below | New landing/marketing/portfolio: `style.mjs <kind>` static HTML prototype + `:root` tokens locked before framework/API (`look.mjs`/`gate.mjs`); Existing app, CRUD/Operate dashboard, or Redesign: `DESIGN.md` + `craft-floor.md` checked | med |
| 3 | Plan & Bootstrap | `writing-plans` → `TODO.md`; `docker-patterns` (`arch-devops`) if needed | Vertical slices `DB→API→UI→Test`. Set up `.git`, `.gitignore`, `.env.example`, lint/typecheck, `dev/build/test` scripts, migration + seed. Tier 3 (or complex Tier 2): 1 fresh Goldfish subagent (`0%` chat history, given only `SPEC.md` + `TODO.md`) audits gaps before Phase 4 | low |
| 4 | Build (1 slice/turn) | `tdd-workflow` + `karpathy-guidelines`; UI per Phase 2b; copy via `humanizer` (`docs-data`) + `impeccable clarify`; domain skills (`react-patterns`/`react-testing`/`backend-patterns`, `fastapi-patterns`/`python-testing`/`pytorch-patterns`, `edge-ai-deployment`) | RED→GREEN→REFACTOR; 1 shared FE–BE schema, real DB/API persistence across F5 reload, server validation + ownership/authZ checks, no swallowed `catch {}`, full `loading/error/empty/disabled` states, Impact Sync on consumers | lowest |
| 5 | Verify (4 layers) | `verification-loop` + `systematic-debugging`; `build-fix` (`ecc-workflow`); `test-coverage` / `click-path-audit` / `e2e-testing` / `playwright-cli` (`testing-qa`) | (1) Unit/integration tests for happy + failure paths (4xx/5xx/empty/timeout); (2) Green build/typecheck/lint + dep scan (`npm audit --audit-level=high` / `pip-audit` in `.venv` if present); (3) **Visual & interactive gate:** `fe-gate` runs `gate.mjs --quick` (when `.taste-skill/build.json` is armed) or `impeccable detect --changed`; final QA runs `look.mjs`/`gate.mjs`/`impeccable shot` or Playwright desktop+mobile + `0` console/network errors + F5 reload + `click-path-audit` (run sequentially on constrained machines); (4) Restart app end-to-end, cleanly stop servers (avoid blind `Stop-Process`) | low |
| 6 | Review & Ship | `code-review` / `refactor-clean` / `update-docs` (`ecc-workflow`; Tier 2–3 Goldfish subagent reading `SPEC.md` + `git diff`) + `security-review` / `production-audit` (`arch-devops`) + `fastapi-review`/`python-review` (`ml-ai`) or `cpp-review` (`embedded-iot`) + `impeccable critique` / `web-design-guidelines` if UI | 5 axes (correct/read/arch/sec/perf) vs `SPEC.md`; inspect `git diff` for secrets (`VITE_*`/`NEXT_PUBLIC_*`, URL query keys, CORS `*`, upload size/magic bytes, MQTT auth/TLS, raw env access & separate encryption-key backups); update `TODO.md` `[x]` with measured proof; explicit `git add <file>` + commit | med |

**Phase 2b UI Routing (never stack both UI skills in one turn):**
- **New landing/marketing/portfolio:** `design-taste-frontend` 2.6 (0-hop core): run `node ~/.agents/skills-full/design-taste-frontend/scripts/style.mjs <kind>` to lock static HTML prototype + `:root` tokens before React/Next/Vite/API; keep `public/assets` + CSS order per `references/frameworks.md`; verify via `look.mjs --kind <kind>` / `gate.mjs`.
- **Existing app, CRUD/Operate dashboard, audit/polish, or Redesign:** `impeccable` (0-hop core; `~/.agents/skills-full/impeccable/scripts/impeccable.cmd`, read `craft-floor.md` before UI edits; `init`/`document` once per repo, or redesign via `context` → `init`/`new-work` → `concept-seed` + `serve-question` → `document` to 1 `DESIGN.md`, or adapt 1 `VoltAgent/awesome-design-md` template: `Supabase`/`Linear` IoT, `Vercel`/`Raycast` Edge AI/Dev, `Stripe`/`Claude` SaaS).
- **Mechanical gate & motion:** Antigravity `fe-gate` (`~/.gemini/config/hooks/fe_stop_gate.py`) auto-runs Taste `gate.mjs --hook antigravity --quick` or `impeccable detect --changed --json` (~420ms, max 1 continuation/turn). Use GSAP (`stack-web-js`) only for landing/portfolio scroll storytelling; apps/dashboards stick to CSS/Framer Motion. If the user pins a reference (e.g., `qiaomu-ui-learn`), preserve its style keeping only `craft-floor.md` hard bans and `humanizer` copy.

## Handoff & Quality Levers

On-disk artifacts are the **only interface** — never re-paste chat history or codebase dumps across steps:
`SPEC.md | TODO.md (## Status + slices) | DESIGN.md | ADR-*.md | NOTES.md (Tier 1–2 / headless) | scratch/`

Read `graphify-out/GRAPH_REPORT.md` (if fresh) before broad greps, and read only the matching domain file in `~/.agents/lessons/` (`fullstack-web.md`, `iot-edge.md`, `harness.md`).

- **Effort tiering:** medium/low model for CRUD/boilerplate; escalate upfront only for hard architecture/debugging (new session, subagent `Model: "pro"`, or `agy -p --model <model-id>-xhigh` — NEVER `--effort`).
- **1 vertical slice / turn:** narrow context keeps diffs contained and easy to revert.
- **Contract-first in real code:** keep FE–BE synced via one shared schema/types source instead of prose specs.
- **Propose → Probe → Compose:** log hard/recurring bugs as 3-line measured entries in `~/.agents/lessons/<domain>.md`; validate global rule/skill changes against `~/.agents/lessons/eval-mini.md`.

## Autonomy Boundaries (paste at start of large tasks)

```
ALWAYS : inspect + state planned edits; run real checks + update TODO.md (and NOTES.md for headless); keep SPEC/DESIGN/ADR unchanged without requirement shifts; commit locally after verify.
ASK    : git push, destructive local ops (reset --hard, checkout -- ., clean -fd, deleting unmerged branches), risky schema changes/deletions without ADR, heavy dependencies, long-running ops.
NEVER  : secrets in files/commits/URLs/prompts; write/delete MCP tools on prod/hardware before read-only smoke tests; code Tier 2–3 before SPEC.md; --no-verify, blind git add -A/., >5 MB binaries/weights, push --force; personal browser control.
```

> **Headless `agy -p`** converts `ASK` into: *stop before risky ops/push, log assumptions in `NOTES.md`, emit deliverable*.

## Dual-Agent Parallel Protocol (`agy` ↔ `codex`, Opt-in Hybrid)

> **Activation:** Strictly **opt-in** — run ONLY when the user explicitly asks to co-work with Codex (`agy` = **Lead**, `codex` = **Peer Worker**; roles invert when initiated from Codex).

1. **Pre-Split Gate (Phase 1–3, Lead sequential):**
   - Commit locked `SPEC.md`, executable contracts (DB schema/migrations, shared TS/Zod/Pydantic/OpenAPI types, `DESIGN.md` / `:root` tokens), and installed deps (`npm`/`pip`) before splitting; disarm `.taste-skill/build.json` during parallel waves so `fe-gate` does not spawn headless Chrome mid-wave on constrained machines.
   - Partition Phase 4 tasks into disjoint waves in `TODO.md`:
     `- [ ] T2 [Owner: codex] [Touch: src/features/alerts/**, tests/alerts/**] [Read: SPEC.md, src/types/api.ts] — <goal + check>`
   - **Role split:** `agy` Lead keeps architecture, UI/design (`design-taste-frontend`/`impeccable`), root wiring, and 4-layer verify; `codex` Peer handles disjoint backend/API/parser/Edge logic and unit tests.
   - **Lead-only files (never delegated in parallel):** `package.json`/lockfiles/`pyproject.toml`, `.env*`, DB schema & migrations, root entrypoint/router barrels (`App.tsx`, `main.ts`, `index.ts`), and project state docs (`SPEC.md`, `DESIGN.md`, `ADR-*.md`, `TODO.md`).
   - **Workspace isolation (default: isolated `git worktree` + Junctions):** Run `python "$env:USERPROFILE\.agents\peer_worktree.py" create --repo "<repo_root>" --wave "<wave>"` to create `<repo>-peer-<wave>` on `feat/peer-<wave>`, junction `node_modules`/`.venv` (`0` duplicate disk), and copy `.env.peer` → `.env` for offset test ports/DB. Same working tree is fallback-only for tiny 1–2 file non-overlapping edits.
2. **Hybrid Dispatch (Phase 4 Parallel Build):**
   - Write `<repo_root>/scratch/peer-brief-<wave>.md` first (or copy into `<worktree_path>/scratch/`): Task ID(s), exact `Touch:` allowlist, `Read:` contract paths, 1 lightweight unit/syntax check, and hard guardrails (*edit ONLY `Touch:` files; ignore out-of-scope findings; NO package install, dev server/Playwright/full build, or git add/commit/checkout/stash; report contract blockers in `scratch/peer-report-<wave>.md`*). `peer_worktree.py create` auto-copies the brief if created before `create`.
   - **Default (Background CLI):** Dispatch `codex exec` asynchronously in `<worktree_path>` (`WaitMsBeforeAsync: 5000`, `NotificationTimeoutSeconds: 300`; wait for completion wakeup, do not poll) while `agy` implements `Owner: agy` tasks:
     ```powershell
     Set-Location "<worktree_path>"
     Get-Content -Raw -Encoding UTF8 "<worktree_path>/scratch/peer-brief-<wave>.md" | codex exec -C "<worktree_path>" -s workspace-write -o "<worktree_path>/scratch/peer-report-<wave>.md" -
     ```
   - **Manual App UI Fallback (user preference or auth/quota block):** 1-line handoff prompt: `"In <worktree_path>, read scratch/peer-brief-<wave>.md and implement only your assigned Touch files."`
3. **Cross-Model Review, Wiring & Sequential Verify (Phase 5–6, Lead only):**
   - While Worker runs, run only targeted unit checks on `Owner: agy` files (avoid parallel full builds/browsers on constrained machines).
   - Once Worker exits, read `<worktree_path>/scratch/peer-report-<wave>.md`, run `python "$env:USERPROFILE\.agents\peer_worktree.py" check --repo "<repo_root>" --wave "<wave>" --touch "<globs>"` (must exit `0`), and inspect `git -C "<worktree_path>" status --short` + `git -C "<worktree_path>" diff` (serves as cross-model Goldfish review).
   - Integrate sequentially: commit Lead slice first if dirty, commit verified Worker files on `feat/peer-<wave>`, merge `feat/peer-<wave>` into Lead's branch (rebase & re-test semantically on conflicts), wire root imports/routes, clean up via `python "$env:USERPROFILE\.agents\peer_worktree.py" clean --repo "<repo_root>" --wave "<wave>" --delete-branch`, update `TODO.md`, run all 4 Phase 5 Verify layers **sequentially**, and stage explicit files (`git add <file>`) for commit.

## Appendix — `agy -p` headless

```bat
agy -p "Read SPEC.md + TODO.md. Implement ONLY task <ID> via TDD. Update TODO.md task [x] with changed files + real test output. Do not git push. Stop."
agy -p --model <model-id>-xhigh "Read SPEC.md. Implement task <ID>; run tests until green."
```

## Skill Pool Maintenance

- **Canonical source (`agy` & Claude Code):** edit/install in `~/.agents/skills-full`, rebuild with `python ~/.agents/lite_pool.py` (never edit `skills-lite`; auto-syncs `~/.gemini/config/skills.json`).
- **Active layout:** 3 core skills (`design-taste-frontend`, `impeccable`, `systematic-debugging`) + 9 routers in `~/.agents/skills-lite` (`tdd-workflow`/`verification-loop` under `testing-qa`; `brainstorming`/`writing-plans`/`karpathy-guidelines`/`code-review` under `ecc-workflow`).
- **Codex (standalone):** `~/.codex/skills` (7 core + `.system`) + `~/.codex/skills-pool` (9 routers), rebuilt/verified via `python ~/.codex/rebuild_skills.py --check`.
