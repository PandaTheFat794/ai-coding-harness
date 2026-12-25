# Senior Full-stack AI Coding Workflow — Tier 2–3 Guide (Codex Standalone)

> Standalone Tier 2–3 workflow for **Codex Desktop / CLI** (pairs with `agy` only on explicit request via **§ Dual-Agent Parallel Protocol**). Global rules (`~/.codex/AGENTS.md`) hold Tier 1 invariants, OS/resource limits, UI verification rules, and Git safety.

## Pick the right Tier

| Tier | Scope | Required artifacts | Git |
|---|---|---|---|
| **Tier 1** | Clear, reversible edit, static landing, or prototype | Optional `NOTES.md` | Commit `main` only when requested/verified, ask before `push` |
| **Tier 2** | MVP or feature spanning DB/API/UI with integration risk | `SPEC.md` + `TODO.md` (or repo equivalents) + `DESIGN.md` for new/redesigned UI + `ADR-*.md` for risky schema/arch changes | Repo branch workflow; commit only when requested/authorized |
| **Tier 3** | ≥ 3 phases / multi-session / production | All 6 phases using `SPEC.md` + `TODO.md` (`## Status` ≤15 lines + `[ ]`/`[~]`/`[x]` slices with changed files & measured test proof; `git log` replaces extra status files) + `DESIGN.md` (`PRODUCT.md` only if `impeccable init` runs) + `ADR-*.md` + `scratch/` | GitHub Flow (`main` green + `vX.Y.Z` tags; `git worktree` for risky refactors) |

## 6-Phase Loop

`[1] Define → [2] Design (2a BE/Contract · 2b UI) → [3] Plan & Bootstrap → [4] Build ⟲ → [5] Verify (4 layers) → [6] Review & Ship`

**Risk-based gates:** For Tier 2–3, resolve choices that change the product before coding; seek approval for hard-to-reverse schema, data, deployment, or external actions. Otherwise proceed from available requirements and record assumptions. Use an independent `reviewer` for high-risk diffs; present actual run outputs before an authorized commit or merge.

| # | Phase | Skills (`~/.codex/skills` + 1 member/sub-step in `~/.codex/skills-pool`) | Done criteria | Cost |
|---|---|---|---|---|
| 1 | Define | `brainstorming` when a product/design choice is open | `SPEC.md` (or repo equivalent): goals, user flows, out-of-scope, NFRs (auth, latency/RAM, failure modes) | low |
| 2a | Design BE/Data | `api-design` / `security-review` / `contract-first` / `architecture-decision-records` (`arch-devops`); `database-migrations` / `postgres-patterns` / `prisma-patterns` / `mysql-patterns` (`stack-web-js`) | Executable API contract (OpenAPI/Zod/TS/Pydantic), reversible DB migrations, auth boundaries, `ADR-*.md` for hard-to-reverse choices | med |
| 2b | Design UI | Follow **Phase 2b UI Routing** below | New UI: `style.mjs <kind>` static HTML prototype + `:root` tokens locked before framework/API (`look.mjs`/`gate.mjs`); Existing/Redesign: `DESIGN.md` + `craft-floor.md` checked | med |
| 3 | Plan & Bootstrap | `writing-plans` → `TODO.md`; `docker-patterns` (`arch-devops`) if needed | Vertical slices `DB→API→UI→Test`. Set up `.git`, `.gitignore`, `.env.example`, lint/typecheck, `dev/build/test` scripts, migration + seed. High-risk Tier 3 plans: 1 fresh `reviewer` audits gaps before Phase 4 | low |
| 4 | Build (1 slice/turn) | `tdd-workflow` + `karpathy-guidelines`; UI per Phase 2b; copy via `humanizer` or `impeccable clarify`; domain skills (`react-patterns`/`react-testing`/`backend-patterns`, `fastapi-patterns`/`python-testing`/`pytorch-patterns`, `edge-ai-deployment`) | RED→GREEN→REFACTOR; 1 shared FE–BE schema, real DB/API persistence across F5 reload, server validation + ownership/authZ checks, no swallowed `catch {}`, full `loading/error/empty/disabled` states, Impact Sync on consumers | lowest |
| 5 | Verify (4 layers) | `verification-loop` + `systematic-debugging`; `build-fix` (`ecc-workflow`); `test-coverage` / `click-path-audit` / `e2e-testing` / `playwright-cli` (`testing-qa`) | (1) Unit/integration tests for happy + failure paths (4xx/5xx/empty/timeout); (2) Green build/typecheck/lint + dep scan (`npm audit --audit-level=high` / `pip-audit` in `.venv` if present); (3) **Visual & interactive gate:** `look.mjs --kind <kind>` (supports `--kind dashboard`) or `gate.mjs` (`tech|software|gaming|product|place|service`, 1440/390 px + 320 px stress check); for apps, `impeccable shot` or desktop+mobile headless Playwright + `0` console/network errors + F5 reload when in scope (run sequentially on constrained machines); (4) Restart app end-to-end, cleanly stop servers | low |
| 6 | Review & Ship | `code-review` / `refactor-clean` / `update-docs` (`ecc-workflow`; `reviewer` for high-risk diffs) + `security-review` / `production-audit` (`arch-devops`) + `fastapi-review`/`python-review` (`ml-ai`) or `cpp-review` (`embedded-iot`) + `impeccable` / `web-design-guidelines` if UI | Check correctness/readability/arch/security/perf vs `SPEC.md`; inspect staged diff + size check + secret scanner; update `TODO.md` `[x]` with measured proof; explicit `git add <file>` only when requested/authorized | med |

**Phase 2b UI Routing:**
- **New landing/site/app/dashboard:** `design-taste-frontend` 2.6 (`stack-web-js`): run `style.mjs <kind>` first to lock a static HTML prototype + `:root` tokens before framework/API; verify via `look.mjs --kind <kind>` or `gate.mjs`.
- **Existing UI, polish, audit, or Redesign:** `impeccable` (`reference/craft-floor.md` before UI edits; full redesign runs `context` → `init`/`new-work` → `concept-seed` → `document` to 1 `DESIGN.md`, or adapts 1 [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) template). Use Codex `figma`/`browser` only during active UI design/inspection.
- **Motion:** Use GSAP (`stack-web-js`) only for landing/portfolio scroll storytelling; apps/dashboards stick to CSS/Framer Motion.

## Handoff & Quality Levers

Use existing repo docs as the handoff; otherwise keep:
`SPEC.md | TODO.md (## Status + slices) | DESIGN.md | ADR-*.md | NOTES.md (Tier 1–2) | scratch/`

Read `graphify-out/GRAPH_REPORT.md` (if fresh) before broad greps, and read only the matching domain file in `~/.agents/lessons/` (`fullstack-web.md`, `iot-edge.md`, `harness.md`).

- **Right-sized subagents:** use `explorer` (read-only trace), `docs_researcher` (primary docs), and `reviewer` (independent diff/risk review) only when clean context genuinely helps.
- **Small vertical slices & contract-first:** finish each slice with a targeted check; keep FE–BE synced via one shared schema/types source instead of prose specs.
- **Propose → Probe → Compose:** compare proposed Codex rule/skill changes against relevant probes in `~/.agents/lessons/eval-mini.md` and keep only clear wins.

## Dual-Agent Parallel Protocol (`codex` ↔ `agy`, Opt-in Hybrid)

> **Activation:** Strictly **opt-in** — run ONLY when the user explicitly asks to co-work with `agy`/Antigravity (`codex` = **Lead**, `agy` = **Peer Worker**; roles invert when initiated from `agy`).

1. **Pre-Split Gate (Phase 1–3, Lead sequential):**
   - Commit locked `SPEC.md`, executable contracts (DB schema/migrations, shared TS/Zod/Pydantic/OpenAPI types, `DESIGN.md` / `:root` tokens), and installed deps (`npm`/`pip`) before splitting; keep `.taste-skill/build.json` disarmed during parallel waves so `agy`'s `fe-gate` `Stop` hook does not spawn headless Chrome mid-wave on constrained machines.
   - Partition Phase 4 tasks into disjoint waves in `TODO.md`:
     `- [ ] T2 [Owner: agy] [Touch: src/features/alerts/**, tests/alerts/**] [Read: SPEC.md, src/types/api.ts] — <goal + check>`
   - **Role split:** `codex` Lead keeps contracts, core backend/tests, and diff review; `agy` Peer handles disjoint UI slices or independent feature modules.
   - **Lead-only files (never delegated in parallel):** `package.json`/lockfiles/`pyproject.toml`, `.env*`, DB schema & migrations, root entrypoint/router barrels (`App.tsx`, `main.ts`, `index.ts`), and project state docs (`SPEC.md`, `DESIGN.md`, `ADR-*.md`, `TODO.md`).
   - **Workspace isolation (default: isolated `git worktree` + Junctions):** Run `python "$env:USERPROFILE\.agents\peer_worktree.py" create --repo "<repo_root>" --wave "<wave>"` to create `<repo>-peer-<wave>` on `feat/peer-<wave>`, junction `node_modules`/`.venv` (`0` duplicate disk), and copy `.env.peer` → `.env` for offset test ports/DB. Same working tree is fallback-only for tiny 1–2 file non-overlapping edits.
2. **Hybrid Dispatch (Phase 4 Parallel Build):**
   - Write `<repo_root>/scratch/peer-brief-<wave>.md` first (or copy into `<worktree_path>/scratch/`): Task ID(s), exact `Touch:` allowlist, `Read:` contract paths, 1 lightweight unit/syntax check, instruction to write `scratch/peer-report-<wave>.md` directly to disk, and hard guardrails (*edit ONLY `Touch:` files; ignore any `fe-gate` findings outside `Touch:`; NO package install, dev server/Playwright/full build, or git add/commit/checkout/stash; report contract blockers in `scratch/peer-report-<wave>.md`*). `peer_worktree.py create` auto-copies the brief if created before `create`.
   - **Default (Background CLI):** Dispatch `agy -p` in `<worktree_path>` while Codex implements `Owner: codex` tasks (`agy.exe` writes logs to `~/.gemini/antigravity`, so in Codex `workspace-write` sandbox request outside-sandbox/escalated execution once via `on-request`):
     ```powershell
     [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
     Set-Location "<worktree_path>"
     $brief = Get-Content -Raw -Encoding UTF8 "<worktree_path>/scratch/peer-brief-<wave>.md"
     agy -p $brief --mode auto --add-dir "<worktree_path>"
     ```
   - **Manual App UI Fallback (user preference, declined escalation, or auth/quota block):** 1-line handoff prompt: `"In <worktree_path>, read scratch/peer-brief-<wave>.md and implement only your assigned Touch files."`
3. **Cross-Model Review, Wiring & Sequential Verify (Phase 5–6, Lead only):**
   - While Worker runs, run only targeted unit checks on `Owner: codex` files (avoid parallel full builds/browsers on constrained machines).
   - Once Worker exits, read `<worktree_path>/scratch/peer-report-<wave>.md`, run `python "$env:USERPROFILE\.agents\peer_worktree.py" check --repo "<repo_root>" --wave "<wave>" --touch "<globs>"` (must exit `0`), and inspect `git -C "<worktree_path>" status --short` + `git -C "<worktree_path>" diff` (serves as independent cross-model diff review).
   - Integrate sequentially: commit Lead slice first if dirty, commit verified Worker files on `feat/peer-<wave>`, merge `feat/peer-<wave>` into Lead's branch (rebase & re-test semantically on conflicts), wire root imports/routes, clean up via `python "$env:USERPROFILE\.agents\peer_worktree.py" clean --repo "<repo_root>" --wave "<wave>" --delete-branch`, update `TODO.md`, run all 4 Phase 5 Verify layers **sequentially**, and stage explicit files (`git add <file>`) when authorized to commit.

## Before an authorized commit

Use `git diff --cached --stat` to verify scope and run the repo's staged size/secret checks if present. Fallback blob-size check (fails > `5,000,000` bytes; reads Git index metadata):

```powershell
$stagedSizeCheck = Join-Path $env:USERPROFILE '.codex/skills-pool/code-review/scripts/check-staged-size.py'
python $stagedSizeCheck
```

## Autonomy Boundaries

```
ALWAYS : inspect + state planned edits; run proportionate checks + update TODO.md (and NOTES.md if used); keep SPEC/DESIGN/ADR unchanged without requirement shifts.
ASK    : git commit (unless requested/authorized by an approved Tier workflow), git push, destructive local ops (reset --hard, checkout -- ., clean -fd, deleting unmerged branches), risky schema changes/deletions, heavy dependencies, long-running ops, computer-use/personal browser control.
NEVER  : secrets in files/commits/URLs/prompts; write/delete MCP tools on prod/hardware before read-only smoke tests; code Tier 2–3 before requirements are clear (or new UI before direction is resolved); --no-verify, blind git add -A/., >5 MB binaries/weights, push --force; unpermitted personal desktop/browser control.
```

## Standalone Codex Skill Architecture

- **Core skills (7, `~/.codex/skills`):** `brainstorming`, `impeccable`, `karpathy-guidelines`, `systematic-debugging`, `tdd-workflow`, `verification-loop`, `writing-plans` (plus `.system`).
- **Routed skills (103 active + 8 muted, `~/.codex/skills-pool`):** organized into 9 routers (`agents-meta`, `arch-devops`, `docs-data`, `ecc-workflow`, `embedded-iot`, `ml-ai`, `pool-misc`, `stack-web-js`, `testing-qa`).
- **Maintenance:** edit in `~/.codex/skills` or `~/.codex/skills-pool`, then rebuild/verify with `python ~/.codex/rebuild_skills.py` and `--check`. Review `config.toml` disabled shared entries if any junction target changes.
