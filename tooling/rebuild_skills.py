"""Rebuild standalone Codex skill routers in ~/.codex/skills from ~/.codex/skills-pool.

Completely isolated from ~/.agents/ and ~/.gemini/:
  - ~/.codex/skills         7 directly indexed core skills + 9 generated routers + .system
  - ~/.codex/skills-pool    routed/muted skills (standalone copies, zero junctions)
  - ~/.codex/skills-manifest.json  audit manifest
"""
import argparse
import json
import os
import re
from pathlib import Path
import tempfile

HOME = os.path.expanduser("~")
CODEX = os.path.join(HOME, ".codex")
POOL = os.path.join(CODEX, "skills-pool")
SKILLS = os.path.join(CODEX, "skills")

KEEP = [
    "karpathy-guidelines", "tdd-workflow", "verification-loop",
    "impeccable", "systematic-debugging", "brainstorming", "writing-plans",
]

ROUTERS = [
    ("docs-data",
     "Docs, office & research: PDF/PPTX/XLSX, frontend-slides (16:9 HTML/4K PPTX), docx-vn/docx-format-vn (Word), academic-writing-skills, cvsteps-*, humanizer/humanizer-vi, agent-reach, deep-research, search-first, i18n-sync, regex-vs-llm.",
     r"^(docx$|docx-vn$|docx-format-vn$|academic-writing-skills$|cvsteps-|humanizer$|humanizer-vi$|elite-powerpoint-designer$|ppt-visual$|pdf$|pptx$|xlsx$|agent-reach|deep-research|worklog-md|search|i18n|regex)"),
    ("stack-web-js",
     "Web/JS-TS, DB/Cache & UI: design-taste-frontend (new landing/app/dashboard), web-design-guidelines (audit), React/Next/Vite/Nest/Bun/TS, react-testing, backend, Postgres/Prisma/MySQL/Redis, a11y, motion/gsap, CLS, SiwG.",
     r"^(impeccable|react|next|vite|nestjs|bun|typescript|backend-patterns|database-migrations|postgres|prisma|mysql|redis|motion|frontend|web-design|ui-|accessibility|design-system|design-taste|fix-layout-shift|animation-performance|choreograph)"),
    ("ml-ai",
     "Python, ML & AI: Python patterns/testing/review, FastAPI patterns/review, PyTorch, ml-adoption-playbook, data-throughput-accelerator, iterative-retrieval, recursive-decision-ledger.",
     r"^(python|pytorch|fastapi|data-|ml-|mle|recursive|iterative)"),
    ("embedded-iot",
     "Edge AI, IoT & Windows desktop: edge-ai-deployment (ONNX/TensorRT/OpenVINO/ESP32-MQTT), latency-critical-systems (realtime dashboard/p95/freshness), cpp-coding-standards, cpp-build/testing/review, generating-python-installer (Nuitka), windows-desktop-e2e.",
     r"^(embedded|iot|edge|latency-critical|reverse-engineer|generating-python|windows-desktop-e2e|cpp|rust)"),
    ("testing-qa",
     "Testing & QA: Playwright E2E suites (e2e-testing), local headless runs (playwright-cli), UI side effects (click-path-audit), coverage gaps (test-coverage), demo video (playwright-recording), eval-harness, module-regression.",
     r"^(playwright-cli|playwright-recording|e2e|click-path-audit|test-|eval-harness|module-)"),
    ("arch-devops",
     "Architecture, API, DevOps & security: api-design, security-review, security-threat-model, contract-first, ADR, change-impact, api-connector-builder, docker-patterns, benchmark-optimization-loop, production-audit, cloud-run-basics.",
     r"^(architecture|contract-first|change-impact|api-connector-builder|docker|deployment-patterns|benchmark|production|security)"),
    ("agents-meta",
     "Agents, MCP & context: mcp-builder, mcp-dependency-review, memory-systems, prompt-caching-strategy, cost-aware-llm-pipeline, context-optimization, find-skills.",
     r"^(mcp|memory|context|cost|prompt|find-skills)"),
    ("ecc-workflow",
     "Dev, GitHub & review workflows: code-review, receiving-code-review, pr, gh-fix-ci, github-ops, codebase-design, domain-modeling, improve-codebase-architecture, build-fix, refactor-clean, update-docs, plan-canvas, codebase-onboarding, teach (/teach tutor).",
     r"^(code-review|codebase-design|domain-modeling|gh-fix-ci|github-ops|improve-codebase|pr$|receiving-code-review|teach$)"),
]

CATCH_ALL = ("pool-misc", "Misc utilities: content-hash-cache-pattern, edge-tts, ffmpeg.")

OVERRIDES = {
    "api-design": "arch-devops",
    "edge-tts": "pool-misc",
    "sign-in-with-google-web": "stack-web-js",
    "cloud-run-basics": "arch-devops",
    "gsap-core": "stack-web-js",
    "gsap-scrolltrigger": "stack-web-js",
    "gsap-react": "stack-web-js",
    "gsap-timeline": "stack-web-js",
    "frontend-slides": "docs-data",
    "codebase-onboarding": "ecc-workflow",
    "plan-canvas": "ecc-workflow",
    "build-fix": "ecc-workflow",
    "refactor-clean": "ecc-workflow",
    "update-docs": "ecc-workflow",
}

MUTED = {
    "docx",
    "reverse-engineer-anything",
    "rust-patterns",
    "rust-testing",
    "finding-google-skills",
    "data-scraper-agent",
    "mle-workflow",
    "ui-ux-pro-max",
    "elite-powerpoint-designer",
    "ppt-visual",
    "presentation-design",
    "shipping-and-launch",
    "webapp-testing",
}


def frontmatter(path_md):
    txt = Path(path_md).read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    if not m:
        return None, ""
    body = m.group(1)
    name, desc = None, ""
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("name:"):
            name = ln[5:].strip().strip("\"'")
        elif ln.startswith("description:"):
            v = ln[12:].strip()
            if re.match(r"^[|>][-+]?$", v):
                buf = []
                i += 1
                while i < len(lines) and (lines[i].startswith((" ", "\t")) or lines[i].strip() == ""):
                    buf.append("" if lines[i].strip() == "" else lines[i].strip())
                    i += 1
                v = " ".join(buf).strip()
                i -= 1
            desc = v
        i += 1
    return name, desc


def safe_output(path, root):
    root = Path(root).absolute()
    path = Path(path).absolute()
    relative = path.relative_to(root)
    if root.resolve() != root or path.resolve() != root / relative:
        raise ValueError(f"Output path redirects outside its configured location: {path}")
    return path


def replace_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
    ) as stream:
        temp = Path(stream.name)
        try:
            stream.write(content)
        except BaseException:
            stream.close()
            temp.unlink()
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def main(check=False):
    entries = sorted(d for d in os.listdir(POOL) if os.path.isdir(os.path.join(POOL, d)))
    meta = {}
    problems = []
    for folder, skill_names in ((POOL, entries), (SKILLS, KEEP)):
        for skill in skill_names:
            path = Path(folder) / skill / "SKILL.md"
            try:
                name, description = frontmatter(path)
            except (OSError, UnicodeError) as exc:
                problems.append(f"{path}: {exc}")
                continue
            if not name or not description:
                problems.append(f"{path}: SKILL.md requires name and description")
                continue
            if folder == POOL:
                meta[skill] = re.sub(r"\s+", " ", description).strip()
    if problems:
        raise ValueError("\n".join(problems))

    assigned = {}
    muted_present = []
    for d in entries:
        if d in MUTED:
            assigned[d] = "MUTED"
            muted_present.append(d)
            continue
        if d in KEEP:
            assigned[d] = "KEEP"
            continue
        if d in OVERRIDES:
            assigned[d] = OVERRIDES[d]
            continue
        hit = None
        for rname, _rd, rx in ROUTERS:
            if re.match(rx, d):
                hit = rname
                break
        assigned[d] = hit or CATCH_ALL[0]

    groups = {}
    for d, r in assigned.items():
        if r in ("KEEP", "MUTED"):
            continue
        groups.setdefault(r, []).append(d)

    pool_posix = Path(POOL).as_posix()
    outputs = {}
    for rname, rdesc, _rx in ROUTERS + [CATCH_ALL + (None,)]:
        members = groups.get(rname, [])
        target = safe_output(Path(SKILLS) / rname / "SKILL.md", SKILLS)
        if not members:
            outputs[target] = None
            continue
        head = "Router — " + (rdesc if len(rdesc) <= 260 else rdesc[:257].rsplit(" ", 1)[0])
        lines = [
            "---",
            "name: " + rname,
            "description: " + json.dumps(head, ensure_ascii=False),
            "---",
            "",
            "# " + rname + " (%d members)" % len(members),
            "",
            "Base: `" + pool_posix + "/<name>/SKILL.md`",
            "Router only. Pick ONE relevant member, read its SKILL.md under Base, then follow it.",
            "",
        ]
        for m in sorted(members):
            desc = meta[m]
            dd = desc[:70]
            lines.append("- **" + m + "** — " + dd + ("…" if len(desc) > 70 else ""))
        outputs[target] = "\n".join(lines) + "\n"

    manifest = {
        "pool_codex": pool_posix,
        "skills_active": Path(SKILLS).as_posix(),
        "keep": KEEP,
        "missing_keep": [],
        "muted": sorted(muted_present),
        "routers": {k: sorted(v) for k, v in groups.items()},
        "skill_to_router": assigned,
    }
    manifest_path = safe_output(Path(CODEX) / "skills-manifest.json", CODEX)
    outputs[manifest_path] = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"

    drift = []
    for path, content in outputs.items():
        try:
            current = path.read_bytes()
        except FileNotFoundError:
            current = None
        desired = None if content is None else content.encode("utf-8")
        if current != desired:
            drift.append((path, content))

    if check and drift:
        for path, _content in drift:
            print(f"DRIFT {path}")
        return 1

    for path, content in drift:
        if content is None:
            path.unlink(missing_ok=True)
        else:
            replace_file(path, content)

    print("CODEX STANDALONE SKILLS " + ("CHECK PASSED" if check else "READY"))
    print(f"  active={len(KEEP) + len(groups)} (core={len(KEEP)}, routers={len(groups)})")
    print(f"  pool={len(entries)} (routed={sum(len(v) for v in groups.values())}, muted={len(muted_present)})")
    for router in sorted(groups, key=lambda key: -len(groups[key])):
        print(f"  {router:<18} {len(groups[router]):3}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check skill sources and outputs without writing")
    args = parser.parse_args()
    try:
        raise SystemExit(main(check=args.check))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
