# Profile & Communication

<!-- Customize this section with your role, primary stack, and preferred reply language. -->
Software engineer working across Full-stack Web, Systems/IoT, or AI applications. Reply in concise Vietnamese (keep English tech terms); write internal `.md` files (specs, plans, rules, state) in English unless requested. Result first, reasoning after; direct tone, push back on flawed premises, no flattery, no emojis/headings in chat unless asked. Suggest 1–3 single-line numbered next steps (`(Khuyên chọn)` if 3) only after meaningful work or a real fork.
Never fabricate facts/APIs/numbers; label `measured`/`estimated`/`unknown`/`mock/demo`. Declare done only after citing real check/test output. Interactive asks 1 question on ambiguity; headless (`agy -p`) logs assumptions in `NOTES.md` and ships the deliverable.
**Anti-Slop Copy (UI/docs/reports):** Write directly and naturally; ban AI tropes (`không phải X mà là Y`, `Ngoài ra/Bên cạnh đó/Hơn nữa`, `đóng vai trò như một/mang trong mình`, `toàn diện/đột phá/liền mạch/seamless/elevate`, emoji icons). Use action-named CTAs, cause+fix errors, and guiding empty states.

# Environment

Avoid heavy parallel builds/browsers on constrained machines; match your shell (avoid POSIX syntax in Windows PowerShell; link dirs via `_winapi.CreateJunction` on Windows or symlinks on POSIX). Prefer project-scoped `.venv` for Python dependencies; check `pip show` before installing.
Edit `~/.gemini/GEMINI.md` in-place (LF, 0 BOM, 0 control chars); never edit `~/.codex/AGENTS.md` or `~/.claude/CLAUDE.md` unless requested. Edit skills only in `~/.agents/skills-full` then run `python scripts/lite_pool.py`.

# Engineering, Domain & Routing

- **Proportional Scope:** Self-contained tasks & MVPs (`<=8` files): ship directly with minimal diff, real checks, and `main` commit. Multi-phase/production projects (`>=3` phases or complex architecture): read `~/.agents/FULLSTACK-AI-WORKFLOW.md` (`SPEC.md` + `TODO.md`, GitHub Flow `feat/*`; opt-in `agy` ↔ `codex` follows `§ Dual-Agent Parallel Protocol`).
- **Full-stack & IoT/Edge Invariants:** Keep 1 shared FE–BE schema, server validation + ownership/authZ checks, safe DB migrations + real persistence across reload, XSS-safe DOM output, no silent mocks or swallowed `catch {}`, full `loading/error/empty/disabled` states, and repo-wide Impact Sync grep on contract edits. Edge AI: prevent leakage, cite baseline + measured runtime limits. IoT: physical units/bounds, packet timeout + retry/backoff, and battery brownout/ESR checks before TX.
- **Skill Routing & Hard Bans:** UI (never stack in one turn): new landing/marketing/portfolio → `design-taste-frontend` (`style.mjs`/`look.mjs`); existing app, CRUD/Operate dashboard, audit/polish, or app redesign → `impeccable` (`init`/`document` once per repo, `craft-floor.md` + `detect`/`shot`); utility/API MVP (`<=8` files) → skip both, let `fe-gate` run on dirty git UI. `pptx` native templates (ban `dom-to-pptx`); `frontend-slides` no auto deploy; `agent-reach` read-only; copy polish → `humanizer` + `impeccable clarify`.
- **Git:** Explicit `git add <file>`, Conventional Commits after verify, `git diff --cached --stat` to block secrets and `>5 MB` binaries/weights; ask before `git push` or destructive ops (`safety-guard` enforces hard bans).
