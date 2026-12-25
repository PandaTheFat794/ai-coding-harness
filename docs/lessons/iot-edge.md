# Domain Lessons — Embedded / IoT / Edge AI

> Read only for Embedded, IoT, or Edge AI work. Log only concrete tooling/hardware gotchas not already covered by `GEMINI.md` or CI (max 3 lines: `Symptom` → `Fix` → `Measured Proof`; mark `[LOCKED-BY-TOOL]` or prune once enforced by repo tests/CI).

## 1. Win11 16 GB RAM Environment & C/C++ AST Parsing
- **Symptom:** Parallel Docker/Playwright/builds exhaust 16 GB RAM; Graphify or AST parsers misclassify C/C++ `.h` headers.
- **Fix:** Install `fastapi`/`pydantic`/`onnx`/`ruff`/`pyright` inside project `.venv`, run heavy jobs sequentially, and configure `.graphifyrc` grammars when parsing C/C++ repos.
- **Measured Proof:** `pip show` confirms isolated `.venv`; sequential builds/tests finish with zero OOM.
