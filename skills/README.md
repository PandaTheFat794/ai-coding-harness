# Domain Router Skills (Progressive Disclosure)

This directory contains the 9 lightweight domain router skills generated from `skills/manifest.json` by `scripts/lite_pool.py`, following the `skills/<name>/SKILL.md` Agent Skills layout.

Instead of injecting 120+ skill descriptions into every prompt (~`39,295 B` / ~`11,557 tok/request`), the agent only sees 9 domain routers (~`3,495 B` / ~`1,028 tok/request` together with 7 core skills, `-91.1%` measured) and opens one concrete `SKILL.md` on demand.

## Included Routers

| Router | Scope |
|---|---|
| `agents-meta` | MCP servers, context optimization, memory systems, prompt caching |
| `arch-devops` | API design, security review, Docker, Cloud Run, production audits |
| `docs-data` | PDF/PPTX/DOCX (VN formatting), slides, research, i18n |
| `ecc-workflow` | Code review, PR/CI workflows, architecture refactors, `/teach` |
| `embedded-iot` | Edge AI (ONNX/TensorRT/OpenVINO/ESP32), C++17/20, Windows desktop |
| `ml-ai` | Python/FastAPI patterns, PyTorch, data pipelines |
| `pool-misc` | Content-hash caching, `edge-tts`, `ffmpeg` |
| `stack-web-js` | Frontend UI, React/Next/Vite/Nest, Postgres/Prisma/Redis, a11y |
| `testing-qa` | Playwright E2E, click-path audits, coverage gaps, eval harnesses |

## Upstream Core Skills (Not Redistributed Here)

The 7 core skills referenced in `skills/manifest.json` are maintained by their upstream authors and intentionally not vendored verbatim into this repo:

- `brainstorming`, `systematic-debugging`, `tdd-workflow`, `writing-plans` — [obra/superpowers](https://github.com/obra/superpowers)
- `verification-loop` — [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code)
- `karpathy-guidelines` — [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills)
- `impeccable` — [pbakaus/impeccable](https://github.com/pbakaus/impeccable)
