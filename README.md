# AI Coding Harness

A personal AI coding harness for working across Full-Stack Web, Embedded/IoT, and Edge AI on a constrained Windows 11 laptop (`16 GB RAM`, single NVMe). This repository packages the live rules, Tier 2–3 workflows, progressive-disclosure skill routers, and dual-agent worktree tooling used with Google Antigravity (`agy`) and OpenAI Codex (`codex`) for external architecture and prompt-engineering review.

Vietnamese readers can start with [docs/rules-vi-summary.md](docs/rules-vi-summary.md).

## Context & Constraints

- **Host:** Windows 11, PowerShell 5.1, `16 GB RAM`, single NVMe SSD (heavy jobs, Docker builds, and headless browser QA run sequentially).
- **Domains:** Full-Stack Web (React/Next/Vite, FastAPI/Node, SQL), Embedded/IoT (C/C++, MCU limits, MQTT, timeouts/brownout), Edge AI (ONNX/PyTorch/YOLO, leakage checks, measured latency).
- **Agents:** Antigravity (`agy`) and OpenAI Codex (`codex`), each maintaining standalone global rules and skills while sharing an opt-in Dual-Agent Parallel Protocol.
- **Sanitization note:** Local user-home paths (`C:\Users\<user>`) were replaced with `~` in these exported copies. No API keys, tokens, or personal emails are included.

## Repository Map

| Path | Size (measured) | Lines | Purpose |
|---|---|---|---|
| `antigravity/GEMINI.md` | 7,062 B | 41 | Always-on global rules for Antigravity (`agy`): reasoning, communication, Win11 limits, UI/skill routing, Git safety, Edge/IoT checklists |
| `antigravity/FULLSTACK-AI-WORKFLOW.md` | 12,976 B | 91 | Tier 2–3 six-phase loop, approval gates, UI Phase 2b routing, autonomy boundaries, and Dual-Agent Protocol (`agy` as Lead) |
| `codex/AGENTS.md` | 5,089 B | 24 | Always-on global rules for Codex: parity with `GEMINI.md` plus Codex-specific sandbox, staged-size, and standalone skill checks |
| `codex/FULLSTACK-AI-WORKFLOW.md` | 12,551 B | 92 | Tier 2–3 workflow and Dual-Agent Protocol for Codex (`codex` as Lead, calling `agy -p`) |
| `tooling/peer_worktree.py` | 18,660 B | 555 | Python 3.12 stdlib helper for dual-agent `git worktree` lifecycle (`create`, `check`, `clean`) with Windows Junction safety |
| `tooling/lite_pool.py` | 16,956 B | 329 | Builds Antigravity's router-based `skills-lite` index from `~/.agents/skills-full` (keeps core + routers, mutes overlaps) |
| `tooling/rebuild_skills.py` | 10,837 B | 264 | Rebuilds and validates (`--check`) Codex's standalone skill layout (`skills` + `skills-pool`, zero junctions) |
| `tooling/skills-lite-manifest.json` | 7,759 B | 287 | Generated manifest mapping kept core skills, router buckets, and muted skills |
| `lessons/eval-mini.md` | 1,555 B | 19 | Fixed 3-task probe set and 5-metric scorecard (`Propose → Probe → Compose`) for validating rule/skill edits |
| `lessons/harness.md` | 3,142 B | 28 | Measured Win11 + Antigravity tooling lessons (PowerShell quoting, NTFS junction removal, rule ablation) |
| `lessons/iot-edge.md` | 766 B | 8 | Embedded/IoT/Edge AI environment notes |
| `lessons/fullstack-web.md` | 432 B | 5 | Placeholder log for future real-project Full-Stack bug post-mortems |
| `docs/rules-vi-summary.md` | 31,652 B | 145 | Vietnamese translation/summary of the active rules and workflows for quick human review |

## Key Design Decisions

1. **Tight always-on rule budgets:** Keep global rules loaded on every turn compact (`GEMINI.md` 7,062 B, `AGENTS.md` 5,089 B). Push multi-phase execution guides into on-demand `FULLSTACK-AI-WORKFLOW.md` files and push recurring technical checks to linters, typecheckers, tests, and CI.
2. **Progressive-disclosure skill routing:** Full skill libraries inflate prompt overhead every turn. `lite_pool.py` condenses `127` skills into `16` active entries (`7` core + `9` domain routers), reducing the index from `39,295 B` (~`11,557 tok/request`) to `3,495 B` (~`1,028 tok/request`, `91.1%` reduction, measured via `lite_pool.py`). Codex mirrors this standalone layout (`7` core + `9` routers, `103` routed + `8` muted).
3. **Contract-first 6-phase loop:** Tier 2–3 tasks follow `[1] Define → [2] Design (BE/Contract · UI) → [3] Plan & Bootstrap → [4] Build → [5] Verify (4 layers) → [6] Review & Ship`. Project state is consolidated to `SPEC.md` + `TODO.md` (with `## Status` ≤15 lines for Tier 3 and `git log` replacing separate done/progress files).
4. **Opt-in Dual-Agent Parallel Protocol (`agy` ↔ `codex`):** Activated only on explicit user request. The Lead locks `SPEC.md`, executable contracts, and dependencies first, then calls `peer_worktree.py create` to isolate the Peer Worker in `<repo>-peer-<wave>` (`feat/peer-<wave>`):
   - Links `node_modules` and `.venv` via Windows NTFS Junctions (root + 1 level deep, zero duplicate disk).
   - Copies `.env.peer` to `.env` for offset test ports and isolated test DBs.
   - Enforces the `Touch:` allowlist via `peer_worktree.py check` before sequential merge.
   - Unlinks junctions via `os.rmdir` before `git worktree remove` in `peer_worktree.py clean --delete-branch` so main repo dependencies are never traversed or deleted.
5. **Cross-model review & sequential verification:** Heavy checks (builds, Playwright, full test suites) never run in parallel on `16 GB RAM`. The Lead diffs and integrates the Worker branch sequentially, treating the cross-model diff check as an independent review gate.

## Questions for Reviewers

1. **Signal-to-noise vs. instruction budget:** Are `GEMINI.md` (41 lines, 7,062 B) and `AGENTS.md` (24 lines, 5,089 B) still carrying rules that models follow poorly unless moved into hooks, CI, or repo-local templates? What should be cut or merged?
2. **Cross-model portability:** How well do the phrasing, hard bans, and dual-role instructions transfer across different model families and reasoning-effort levels without favoring one specific model's habits?
3. **`git worktree` + NTFS Junctions on 16 GB RAM:** Where can Junction-shared `node_modules`/`.venv` still leak mutable state between `agy` and `codex` (e.g., `.vite`/`.next` caches, bytecode, lockfiles, SQLite WAL files, or monorepos nested 2+ levels deep)?
4. **Router granularity vs. direct skill loading:** Does the 7-core + 9-router pattern (two-step lookup) outperform loading fewer, slightly larger curated skills directly when models miss or misroute a sub-skill?
5. **Missing production guardrails for Full-Stack × IoT/Edge AI:** What high-impact failure modes are still absent from Phase 2a/5/6 and `lessons/` (for example, structured observability/OpenTelemetry, MQTT/WebSocket backpressure, time-series DB retention, GitHub Actions CI, or AuthN/AuthZ/RBAC defaults)?
