"""Build a token-cheap skill pool for Claude Code without deleting anything.

Progressive disclosure:
  - ~/.agents/skills        canonical full pool, untouched (source of truth).
  - ~/.agents/skills-lite   small pool: curated daily skills (junctions) + domain ROUTER
                            skills whose body lists members with absolute SKILL.md paths.
  - manifest.json           skill -> router map, for audit and revert.
Links + generated router files are created; nothing is deleted from the full pool.
Exception: COPY_INSTEAD_OF_JUNCTION entries are copied (agy's scanner skips fresh junctions).
"""
import argparse
import json
import os
import re
import shutil
import sys

try:
    import _winapi
except ImportError:
    _winapi = None  # POSIX uses os.symlink

HOME = os.path.expanduser("~")
# When the lite pool is live, ~/.agents/skills is a junction to skills-lite and the
# real full pool lives in skills-full. Always build from the full pool, never the link.
FULL = os.path.join(HOME, ".agents", "skills-full")
DEFAULT_POOL = FULL if os.path.isdir(FULL) else os.path.join(HOME, ".agents", "skills")
DEFAULT_LITE = os.path.join(HOME, ".agents", "skills-lite")

# Curated: top daily cross-cutting workflow & primary app UI skills kept directly indexed.
KEEP = [
    "karpathy-guidelines", "tdd-workflow", "verification-loop",
    "impeccable", "systematic-debugging", "brainstorming", "writing-plans",
    # Demoted to 1-hop routers to cut per-turn index tax (~400+ tok/request):
    # design-taste-frontend, react-patterns, backend-patterns -> stack-web-js
    # api-design, security-review -> arch-devops
    # code-review -> ecc-workflow
]

# All 7 KEEP skills are registered directly in ~/.gemini/config/skills.json for agy,
# so junctions in skills-lite work cleanly across tools with zero 35MB duplicate copies or drift.
COPY_INSTEAD_OF_JUNCTION = set()

# Skills that live outside the canonical pool but must stay directly indexed.
EXTRA_SRC = {
    "karpathy-guidelines": "D:/Code/andrej-karpathy-skills/skills/karpathy-guidelines",
}

# First matching router wins. Descriptions must match actual members (no stale claims).
ROUTERS = [
    ("docs-data",
     "Docs/research: PDF/PPTX/XLSX, frontend-slides (16:9 HTML/4K PPTX), pptx-*, docx-vn/format-vn, academic-writing, cvsteps-*, humanizer-vi, agent-reach, deep-research, search-first, i18n-sync.",
     r"^(docx$|docx-vn$|docx-format-vn$|academic-writing-skills$|cvsteps-|humanizer$|humanizer-vi$|ppt-visual$|pptx-deck-context$|pptx-quality-gates$|pptx-reference-deck-analysis$|presentation-design$|elite-powerpoint-designer$|pdf$|pptx$|xlsx$|dashi-ppt|agent-reach|deep-research|worklog-md|nutrient|documentation|search|i18n|regex|codehealth|research-ops|exa-search|plankton|master-agreement)"),
    ("stack-web-js",
     "Web/JS-TS, DB/Cache & UI: design-taste-frontend (new landing/app/dashboard), web-design-guidelines (audit), React/Next/Vite/Nest/Bun/TS, react-testing, backend, Postgres/Prisma/MySQL/Redis, a11y, motion/gsap, CLS, SiwG.",
     r"^(impeccable|react|next|nuxt|vite|vue|angular|nestjs|bun|typescript|backend-patterns|database-migrations|postgres|prisma|mysql|redis|motion|frontend|web-design|ui-|accessibility|dashboard|make-interfaces|design-system|design-taste|banner|icon|design$|fix-layout-shift|animation-performance|choreograph)"),
    ("ml-ai",
     "Python, ML & AI: Python patterns/testing/review, FastAPI patterns/review, PyTorch, ml-adoption-playbook, data-throughput-accelerator, iterative-retrieval, recursive-decision-ledger.",
     r"^(python|pytorch|django|fastapi|flask|data-|ml-|mle|recsys|gan-style|recursive|iterative|scientific-thinking)"),
    ("embedded-iot",
     "Edge AI, IoT & Windows desktop: edge-ai-deployment (ONNX/TensorRT/OpenVINO/ESP32-MQTT), latency-critical-systems (realtime dashboard/p95/freshness), cpp-coding-standards, cpp-build/testing/review, generating-python-installer (Nuitka), windows-desktop-e2e.",
     r"^(embedded|iot|firmware|rtos|edge|sensor|foundation-models|latency-critical|reverse-engineer|generating-python|windows-desktop-e2e|cpp|c-|rust)"),
    ("testing-qa",
     "Testing & QA: Playwright E2E suites (e2e-testing), local headless runs (playwright-cli), UI interactions/store/API (click-path-audit), coverage gaps (test-coverage), demo video (playwright-recording), eval-harness, module-regression.",
     r"^(playwright-cli|playwright-recording|e2e|webapp-testing|browser-qa|click-path-audit|test-|ai-regression|eval-harness|module-|quality-nonconformance|verification-before|dispatching|parallel-execution)"),
    ("arch-devops",
     "Architecture, API, DevOps & security: api-design, security-review, security-threat-model, contract-first, ADR, change-impact, api-connector-builder, docker-patterns, benchmark-optimization-loop, production-audit, cloud-run-basics.",
     r"^(hexagonal|architecture|contract-first|coding-standards|inherit-legacy|change-impact|knowledge-ops|living-docs|api-connector-builder|docker|kubernetes|deployment-patterns|benchmark|production|perf|error|logging|automation|energy|monitoring|observab|security|osint|pentest|defi|evm|crypto|customs|malware|nodejs-keccak|llm-trading|privacy|terminal|google-workspace|mailtrap|messages|notification|operator-approval|opensource|enterprise-agent|claude-devfleet|using-git-worktrees|email|unified-notifications)"),
    ("agents-meta",
     "Agents, MCP & context: mcp-builder, mcp-dependency-review, memory-systems, prompt-caching-strategy, cost-aware-llm-pipeline, context-optimization, find-skills, finding-google-skills.",
     r"^(agent|agentic|skill|mcp|memory|context|token|cost|hook|prompt|subagent|loop|continuous|claude|gateguard|rules|intent|plan-orchestrate|blueprint|ralphinho|council|santa|safety|spec|os-|team|unified-memory|openclaw|deepseek-harness|autonomous-|evaluation|advanced-evaluation|harness-engineering|multi-agent|ponytail|configure-ecc|ecc-|config-gc|ck|uncloud|dmux|hermes|strategic|dynamic-workflow|connections|workspace-surface|writing-skills|using-superpowers|diagnosing-superpowers|find-skills)"),
    ("ecc-workflow",
     "Dev, GitHub & review workflows: code-review, receiving-code-review, pr, gh-fix-ci, github-ops, codebase-design, domain-modeling, improve-codebase-architecture, build-fix, refactor-clean, update-docs, plan-canvas, codebase-onboarding, teach (/teach tutor).",
     r"^(ask-matt|chief-of-staff|claude-handoff|code-review|codebase-design|diagnosing-bugs|domain-modeling|git-guardrails|gh-fix-ci|grill|handoff|implement|improve-codebase|loop-me|migrate-to-shoehorn|pr$|prototype$|research$|retro$|scaffold-exercises|setup-|software-factory|tdd$|teach$|to-questionnaire|to-spec|to-tickets|triage$|wait-what|wayfinder|wizard$|writing-beats|writing-for-agents|writing-fragments|writing-shape|orch|epic|git|github|pr-|review|project|dev-team|brownfield|issue|delivery|canary|repo-scan|docs|conventional|finishing|receiving|requesting-code-review|executing-plans|constraint-driven|doubt-driven|interview-me)"),
]

CATCH_ALL = ("pool-misc", "Misc utilities: content-hash-cache-pattern, edge-tts, ffmpeg.")

# Hand fixes after regex pass (skill -> router name)
OVERRIDES = {
    "api-design": "arch-devops",
    "edge-tts": "pool-misc",
    "sign-in-with-google-web": "stack-web-js",
    "cloud-run-basics": "arch-devops",
    "finding-google-skills": "agents-meta",
    "gsap-core": "stack-web-js",
    "gsap-scrolltrigger": "stack-web-js",
    "gsap-react": "stack-web-js",
    "gsap-timeline": "stack-web-js",
    "frontend-slides": "docs-data",
    "plan-canvas": "ecc-workflow",
    "codebase-onboarding": "ecc-workflow",
    "build-fix": "ecc-workflow",
    "refactor-clean": "ecc-workflow",
    "update-docs": "ecc-workflow",
}

# Skills kept intact in skills-full but omitted from routers (duplicates or temporarily muted).
MUTED = {
    # Firmware / low-level (temporarily muted; keep in skills-full for future use)
    "reverse-engineer-anything",
    "rust-patterns",
    "rust-testing",
    # Redundant / outdated / low-fit for current stack (kept intact in skills-full)
    "data-scraper-agent",
    "mle-workflow",
    "ui-ux-pro-max",
    # Consolidated duplicates (kept in skills-full; canonical: accessibility, cpp-testing, react-testing)
    "accessibility-engineering",
    "cpp-test",
    "react-test",
    # Overlapping slide/QA/launch skills (canonical: frontend-slides, pptx, playwright-cli/e2e-testing, production-audit)
    "elite-powerpoint-designer",
    "ppt-visual",
    "presentation-design",
    "shipping-and-launch",
    "webapp-testing",
}


def frontmatter(path_md):
    try:
        with open(path_md, "r", encoding="utf-8", errors="replace") as fh:
            txt = fh.read()
    except OSError:
        return None, ""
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
                    if lines[i].strip() == "":
                        buf.append("")
                    else:
                        buf.append(lines[i].strip())
                    i += 1
                v = " ".join(buf).strip()
                i -= 1
            if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
                v = v[1:-1].strip()
            desc = v
        i += 1
    return name, desc


def _is_link_dir(p):
    if os.path.islink(p):
        return True
    if os.name == "nt" and os.path.isdir(p):
        attr = __import__("ctypes").windll.kernel32.GetFileAttributesW(p)
        return attr != -1 and bool(attr & 0x400)
    return False


def _link_dir(src, dst):
    if _winapi is not None:
        _winapi.CreateJunction(src, dst)
    else:
        os.symlink(src, dst, target_is_directory=True)


def clean(p):
    if not os.path.lexists(p):
        return
    if _is_link_dir(p):
        if os.path.islink(p) and os.name != "nt":
            os.unlink(p)
        else:
            os.rmdir(p)          # junction / symlink: link only, never target contents
    elif os.path.isdir(p):
        try:
            os.rmdir(p)
        except OSError:
            shutil.rmtree(p)     # only our own generated router dirs
    else:
        os.remove(p)


def remove_junctions_first(root):
    """Clear lite pool contents safely without removing root dir (preserves live junctions pointing to root)."""
    if not os.path.isdir(root):
        return
    for d in os.listdir(root):
        clean(os.path.join(root, d))


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Build a progressive-disclosure router skill pool from a full skills directory."
    )
    parser.add_argument(
        "--source",
        default=DEFAULT_POOL,
        help="Path to the full skills directory (default: ~/.agents/skills-full or ~/.agents/skills).",
    )
    parser.add_argument(
        "--out",
        default=DEFAULT_LITE,
        help="Output directory for the lite router pool (default: ~/.agents/skills-lite).",
    )
    parser.add_argument(
        "--manifest",
        default=None,
        help="Path to write manifest JSON (default: <out_parent>/skills-lite-manifest.json).",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Clear existing entries inside --out before rebuilding (same as LITE_RESET=1).",
    )
    parser.add_argument(
        "--no-sync-agy",
        action="store_true",
        help="Do not update ~/.gemini/config/skills.json.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    pool = os.path.abspath(os.path.expanduser(args.source))
    lite = os.path.abspath(os.path.expanduser(args.out))
    manifest_path = (
        os.path.abspath(os.path.expanduser(args.manifest))
        if args.manifest
        else os.path.join(os.path.dirname(lite), "skills-lite-manifest.json")
    )
    if not os.path.isdir(pool):
        sys.exit(f"Source skills directory not found: {pool}")

    if args.reset or os.environ.get("LITE_RESET") == "1":
        remove_junctions_first(lite)
    entries = sorted(d for d in os.listdir(pool) if os.path.isdir(os.path.join(pool, d)))

    meta, idx_cost = {}, {}
    for d in entries:
        p = os.path.join(pool, d, "SKILL.md")
        nm, desc = frontmatter(p)
        nm = nm or d
        meta[d] = {"name": nm, "desc": re.sub(r"\s+", " ", desc).strip(),
                   "path": p.replace("\\", "/"), "src": os.path.join(pool, d)}
        idx_cost[d] = len(nm.encode("utf-8")) + len(desc.encode("utf-8"))

    for d, src in EXTRA_SRC.items():
        if not os.path.isdir(src):
            continue
        p = os.path.join(src, "SKILL.md")
        nm, desc = frontmatter(p)
        meta[d] = {"name": nm or d, "desc": re.sub(r"\s+", " ", desc or "").strip(),
                   "path": p.replace("\\", "/"), "src": src.replace("/", os.sep)}
        idx_cost[d] = len(meta[d]["name"].encode("utf-8")) + len(meta[d]["desc"].encode("utf-8"))

    before = sum(v for k, v in idx_cost.items() if k in entries)

    assigned = {}
    muted_present = []
    for d in entries:
        if d in MUTED:
            assigned[d] = "MUTED"
            muted_present.append(d)
            continue
        if d in OVERRIDES:
            assigned[d] = OVERRIDES[d]
            continue
        if d in KEEP:
            assigned[d] = "KEEP"
            continue
        hit = None
        for rname, _rd, rx in ROUTERS:
            if re.match(rx, d):
                hit = rname
                break
        assigned[d] = hit or CATCH_ALL[0]

    for d in EXTRA_SRC:
        if d in KEEP and d in meta:
            assigned[d] = "KEEP"

    keep_present = [d for d in KEEP if d in meta]
    missing_keep = [d for d in KEEP if d not in meta]

    groups = {}
    for d, r in assigned.items():
        if r in ("KEEP", "MUTED"):
            continue
        groups.setdefault(r, []).append(d)

    os.makedirs(lite, exist_ok=True)
    for rname, rdesc, _rx in ROUTERS + [CATCH_ALL + (None,)]:
        members = groups.get(rname, [])
        dstdir = os.path.join(lite, rname)
        clean(dstdir)
        if not members:
            continue
        os.makedirs(dstdir, exist_ok=True)
        head = "Router — " + (rdesc if len(rdesc) <= 260 else rdesc[:257].rsplit(" ", 1)[0])
        pool_posix = pool.replace("\\", "/")
        lines = ["---", "name: " + rname, "description: " + json.dumps(head, ensure_ascii=False), "---", "",
                 "# " + rname + " (%d members)" % len(members), "",
                 "Base: `" + pool_posix + "/<name>/SKILL.md`",
                 "Router only. Pick ONE member, read its SKILL.md under Base, then follow it.", ""]
        for m in sorted(members):
            dd = meta[m]["desc"][:70]
            lines.append("- **" + m + "** — " + dd + ("…" if len(meta[m]["desc"]) > 70 else ""))
        with open(os.path.join(dstdir, "SKILL.md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")

    for d in keep_present:
        dstdir = os.path.join(lite, d)
        clean(dstdir)
        if d in COPY_INSTEAD_OF_JUNCTION:
            shutil.copytree(meta[d]["src"], dstdir)   # agy scanner cannot see new junctions
        else:
            _link_dir(meta[d]["src"], dstdir)

    expected_lite = set(keep_present) | {r for r, ms in groups.items() if ms}
    pruned_orphans = 0
    for name in os.listdir(lite):
        if name in expected_lite:
            continue
        clean(os.path.join(lite, name))
        pruned_orphans += 1
    if pruned_orphans:
        print("PRUNED orphans: %d" % pruned_orphans)

    lite_total, lite_rows, lite_body = 0, [], 0
    for d in sorted(os.listdir(lite)):
        p = os.path.join(lite, d, "SKILL.md")
        if not os.path.isfile(p):
            continue
        nm, desc = frontmatter(p)
        lite_total += len((nm or d).encode("utf-8")) + len(desc.encode("utf-8"))
        lite_body += os.path.getsize(p)
        lite_rows.append((d, len((nm or d).encode("utf-8")) + len(desc.encode("utf-8"))))

    # manifest lives OUTSIDE the loader dir: stray files inside a skill pool confuse loaders
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"pool_canonical": pool.replace("\\", "/"), "pool_lite": lite.replace("\\", "/"),
                   "keep": keep_present, "missing_keep": missing_keep,
                   "muted": sorted(muted_present),
                   "routers": {k: sorted(v) for k, v in groups.items()},
                   "skill_to_router": assigned}, fh, indent=1, ensure_ascii=False)
        fh.write("\n")

    # Keep ~/.gemini/config/skills.json in sync with KEEP when building the default local pool.
    is_default_out = os.path.normcase(lite) == os.path.normcase(os.path.abspath(DEFAULT_LITE))
    skills_json_path = os.path.join(HOME, ".gemini", "config", "skills.json")
    if is_default_out and not args.no_sync_agy and os.path.isdir(os.path.dirname(skills_json_path)):
        entries_json = [{"path": meta[d]["src"].replace("\\", "/")} for d in sorted(keep_present)]
        with open(skills_json_path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"entries": entries_json}, fh, indent=2)
            fh.write("\n")

    tok = lambda b: round(b / 3.4)
    pct_saved = 100.0 * (1 - lite_total / float(before)) if before else 0.0

    # Codex is isolated in ~/.codex/skills + ~/.codex/skills-pool (rebuilt via ~/.codex/rebuild_skills.py).
    # Do not sync or create junctions inside ~/.codex from here.
    print("FULL : %3d skills | index %6d B | ~%5d tok/request" % (len(entries), before, tok(before)))
    print("LITE : %3d entries | index %6d B | ~%5d tok/request" % (len(lite_rows), lite_total, tok(lite_total)))
    print("SAVED: ~%d tok/request (%.1f%%) | router bodies on disk %d B (read only on demand)"
          % (tok(before) - tok(lite_total), pct_saved, lite_body))
    print("keep=%d routers=%d missing_keep=%s" % (len(keep_present), len(lite_rows) - len(keep_present), missing_keep))
    print("--- members per router ---")
    for k in sorted(groups, key=lambda x: -len(groups[x])):
        print("  %-24s %3d" % (k, len(groups[k])))


if __name__ == "__main__":
    main()
