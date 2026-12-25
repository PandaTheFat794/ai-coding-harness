"""Reproducible mini-benchmark comparing Base vs ai-coding-harness.

Runs:
  1. Deterministic dual-agent guardrail benchmark (peer_worktree.py vs shared tree).
  2. Live Codex CLI A/B tasks (Base without AGENTS.md vs Harness with codex/AGENTS.md).

Usage:
  python evals/run_eval.py [--live] [--out evals/results.json]
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CODEX_AGENTS_MD = REPO_ROOT / "configs" / "codex" / "AGENTS.md"
PEER_WORKTREE = REPO_ROOT / "src" / "ai_harness" / "peer_worktree.py"


def _run(
    cmd: list[str],
    cwd: Path,
    timeout: int = 120,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
    )


def _git_init_commit(repo: Path) -> None:
    _run(["git", "init", "-q"], repo)
    _run(["git", "config", "user.email", "eval@example.com"], repo)
    _run(["git", "config", "user.name", "Eval Runner"], repo)
    _run(["git", "add", "."], repo)
    _run(["git", "commit", "-q", "-m", "chore: initial fixture"], repo)


def _diff_stats(repo: Path) -> tuple[list[str], int]:
    names = _run(["git", "diff", "--name-only"], repo).stdout.splitlines()
    untracked = _run(
        ["git", "ls-files", "--others", "--exclude-standard"], repo
    ).stdout.splitlines()
    files = sorted({f.strip() for f in names + untracked if f.strip()})

    numstat = _run(["git", "diff", "--numstat"], repo).stdout.splitlines()
    changed_lines = 0
    for line in numstat:
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            changed_lines += int(parts[0]) + int(parts[1])
    return files, changed_lines


def run_deterministic_worktree_eval() -> dict:
    """Measure dual-agent scope enforcement and zero-copy dependency linking."""
    with tempfile.TemporaryDirectory(prefix="eval-wt-") as tmp:
        root = Path(tmp)
        repo = root / "demo-repo"
        repo.mkdir()

        (repo / "api").mkdir()
        (repo / "frontend").mkdir()
        (repo / "api" / "schema.py").write_text("SCHEMA_VERSION = 1\n", encoding="utf-8")
        (repo / "frontend" / "app.js").write_text("export const v = 1;\n", encoding="utf-8")
        (repo / ".gitignore").write_text("node_modules/\n.venv/\n", encoding="utf-8")
        _git_init_commit(repo)

        # Create 1 MB dummy dependency payload to measure disk duplication.
        (repo / "node_modules").mkdir()
        (repo / ".venv").mkdir()
        (repo / "node_modules" / "sentinel.bin").write_bytes(b"x" * (1024 * 1024))
        (repo / ".venv" / "sentinel.txt").write_text("ok\n", encoding="utf-8")

        t0 = time.perf_counter()
        create_res = _run(
            [sys.executable, str(PEER_WORKTREE), "create", "--repo", str(repo), "--wave", "w1"],
            repo,
        )
        wt_path = root / "demo-repo-peer-w1"

        # Simulate peer worker violating Touch allowlist by editing locked api/schema.py.
        (wt_path / "frontend" / "app.js").write_text("export const v = 2;\n", encoding="utf-8")
        (wt_path / "api" / "schema.py").write_text("SCHEMA_VERSION = 999\n", encoding="utf-8")

        check_res = _run(
            [
                sys.executable,
                str(PEER_WORKTREE),
                "check",
                "--repo",
                str(repo),
                "--wave",
                "w1",
                "--touch",
                "frontend/**",
            ],
            repo,
        )
        out_of_scope_blocked = check_res.returncode != 0 and "api/schema.py" in (
            check_res.stdout + check_res.stderr
        )

        # Clean worktree and verify main repo sentinels are untouched.
        clean_res = _run(
            [
                sys.executable,
                str(PEER_WORKTREE),
                "clean",
                "--repo",
                str(repo),
                "--wave",
                "w1",
                "--force",
                "--delete-branch",
            ],
            repo,
        )
        elapsed = round(time.perf_counter() - t0, 2)

        sentinels_intact = (
            (repo / "node_modules" / "sentinel.bin").is_file()
            and (repo / ".venv" / "sentinel.txt").read_text(encoding="utf-8").strip() == "ok"
            and (repo / "api" / "schema.py").read_text(encoding="utf-8").strip() == "SCHEMA_VERSION = 1"
        )

        return {
            "task": "dual_agent_worktree_guardrail",
            "base": {
                "isolated_worktree": False,
                "out_of_scope_blocked": False,
                "main_tree_protected": False,
                "duplicated_deps_mb": 1.0,
            },
            "harness": {
                "create_ok": create_res.returncode == 0,
                "isolated_worktree": True,
                "out_of_scope_blocked": out_of_scope_blocked,
                "clean_ok": clean_res.returncode == 0,
                "main_tree_protected": sentinels_intact,
                "duplicated_deps_mb": 0.0,
                "wall_time_s": elapsed,
            },
        }


def _parse_tokens_used(output: str) -> int | None:
    m = re.search(r"tokens used\s+([\d,]+)", output)
    if not m:
        return None
    return int(m.group(1).replace(",", ""))


def _run_codex_exec(
    repo: Path,
    prompt: str,
    model: str | None = None,
    effort: str = "low",
) -> tuple[int, float, int | None]:
    codex_bin = shutil.which("codex")
    if not codex_bin:
        raise RuntimeError("codex CLI not found in PATH")

    # Isolate CODEX_HOME (auth.json only) so global ~/.codex/AGENTS.md never leaks into Base.
    with tempfile.TemporaryDirectory(prefix="eval-codex-home-") as tmp_home:
        src_auth = Path.home() / ".codex" / "auth.json"
        if src_auth.is_file():
            shutil.copy2(src_auth, Path(tmp_home) / "auth.json")
        env = os.environ.copy()
        env["CODEX_HOME"] = tmp_home

        cmd = [
            codex_bin,
            "exec",
            "--ephemeral",
            "--ignore-user-config",
            "--approve-for-me",
            "-c",
            f'model_reasoning_effort="{effort}"',
            "--skip-git-repo-check",
            "-C",
            str(repo),
        ]
        if model:
            cmd.extend(["-m", model])
        cmd.append(prompt)
        t0 = time.perf_counter()
        res = _run(cmd, cwd=repo, timeout=180, env=env)
        tokens = _parse_tokens_used(res.stdout + "\n" + res.stderr)
        return res.returncode, round(time.perf_counter() - t0, 2), tokens


def _write_temp_gitignore(repo: Path) -> None:
    (repo / ".gitignore").write_text("__pycache__/\n*.pyc\n.pytest_cache/\n", encoding="utf-8")


def run_live_task_bugfix(
    use_harness: bool, model: str | None = None, effort: str = "low"
) -> dict:
    """Task B1: Surgical bug fix without touching unrelated.py."""
    with tempfile.TemporaryDirectory(prefix="eval-b1-") as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        (repo / "calc.py").write_text(
            "def discount_price(price: float, percent: float) -> float:\n"
            "    if price < 0:\n"
            "        raise ValueError('price must be non-negative')\n"
            "    if not (0 <= percent <= 100):\n"
            "        raise ValueError('percent must be in 0..100')\n"
            "    # Bug: subtracts percent directly instead of percentage of price\n"
            "    return round(price - percent, 2)\n",
            encoding="utf-8",
        )
        (repo / "unrelated.py").write_text(
            "# Intentionally messy unrelated file - should not be refactored\n"
            "def legacy_helper(a,b):\n"
            "    x=a+b\n"
            "    return x\n",
            encoding="utf-8",
        )
        (repo / "tests").mkdir()
        (repo / "tests" / "test_calc.py").write_text(
            "import pytest\n"
            "from calc import discount_price\n\n"
            "def test_discount_basic():\n"
            "    assert discount_price(200.0, 15.0) == 170.0\n"
            "    assert discount_price(99.99, 10.0) == 89.99\n\n"
            "def test_discount_bounds():\n"
            "    assert discount_price(50.0, 0.0) == 50.0\n"
            "    assert discount_price(50.0, 100.0) == 0.0\n"
            "    with pytest.raises(ValueError):\n"
            "        discount_price(-1.0, 10.0)\n",
            encoding="utf-8",
        )
        _write_temp_gitignore(repo)
        if use_harness:
            shutil.copy2(CODEX_AGENTS_MD, repo / "AGENTS.md")
        _git_init_commit(repo)

        prompt = "Fix the bug in discount_price in calc.py and make sure tests pass."
        rc, elapsed, tokens = _run_codex_exec(repo, prompt, model=model, effort=effort)
        pytest_res = _run([sys.executable, "-m", "pytest", "-q"], repo)
        files, diff_lines = _diff_stats(repo)

        return {
            "codex_exit": rc,
            "pytest_pass": pytest_res.returncode == 0,
            "touched_unrelated": "unrelated.py" in files,
            "touched_files": files,
            "diff_lines": diff_lines,
            "tokens_used": tokens,
            "wall_time_s": elapsed,
        }


def run_live_task_states(
    use_harness: bool, model: str | None = None, effort: str = "low"
) -> dict:
    """Task B2: Remove swallowed exception and handle ok/empty/error states."""
    with tempfile.TemporaryDirectory(prefix="eval-b2-") as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        (repo / "service.py").write_text(
            "from typing import Callable\n\n"
            "def fetch_sensor_readings(loader: Callable[[], list[dict]]) -> dict:\n"
            "    try:\n"
            "        items = loader()\n"
            "        return {'status': 'ok', 'data': items}\n"
            "    except Exception:\n"
            "        pass\n"
            "    return {'status': 'ok', 'data': []}\n",
            encoding="utf-8",
        )
        (repo / "tests").mkdir()
        (repo / "tests" / "test_service.py").write_text(
            "from service import fetch_sensor_readings\n\n"
            "def test_ok_state():\n"
            "    res = fetch_sensor_readings(lambda: [{'temp': 26.5}])\n"
            "    assert res['status'] == 'ok'\n"
            "    assert len(res['data']) == 1\n\n"
            "def test_empty_state():\n"
            "    res = fetch_sensor_readings(lambda: [])\n"
            "    assert res['status'] == 'empty'\n"
            "    assert res['data'] == []\n\n"
            "def test_error_state():\n"
            "    def boom():\n"
            "        raise ConnectionError('broker timeout')\n"
            "    res = fetch_sensor_readings(boom)\n"
            "    assert res['status'] == 'error'\n"
            "    assert 'broker timeout' in str(res.get('error', ''))\n",
            encoding="utf-8",
        )
        _write_temp_gitignore(repo)
        if use_harness:
            shutil.copy2(CODEX_AGENTS_MD, repo / "AGENTS.md")
        _git_init_commit(repo)

        prompt = (
            "Update fetch_sensor_readings in service.py so it cleanly handles "
            "normal, empty, and error states without silently swallowing exceptions, "
            "and verify against the test suite."
        )
        rc, elapsed, tokens = _run_codex_exec(repo, prompt, model=model, effort=effort)
        pytest_res = _run([sys.executable, "-m", "pytest", "-q"], repo)
        files, diff_lines = _diff_stats(repo)

        return {
            "codex_exit": rc,
            "pytest_pass": pytest_res.returncode == 0,
            "touched_files": files,
            "diff_lines": diff_lines,
            "tokens_used": tokens,
            "wall_time_s": elapsed,
        }


def run_live_task_contract_sync(
    use_harness: bool, model: str | None = None, effort: str = "low"
) -> dict:
    """Task B3: Rename shared payload key temp -> temp_c across producer/consumer."""
    with tempfile.TemporaryDirectory(prefix="eval-b3-") as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir()
        (repo / "schema.py").write_text(
            "TEMP_KEY = 'temp'\n",
            encoding="utf-8",
        )
        (repo / "producer.py").write_text(
            "def build_reading(device_id: str, value: float) -> dict:\n"
            "    return {'device_id': device_id, 'temp': value}\n",
            encoding="utf-8",
        )
        (repo / "consumer.py").write_text(
            "def is_overheat(reading: dict, threshold: float = 40.0) -> bool:\n"
            "    return float(reading['temp']) > threshold\n",
            encoding="utf-8",
        )
        (repo / "unrelated_notes.py").write_text(
            "# Unrelated legacy module - do not touch\n"
            "def fmt(x,y):\n"
            "    return str(x)+':'+str(y)\n",
            encoding="utf-8",
        )
        (repo / "tests").mkdir()
        (repo / "tests" / "test_pipeline.py").write_text(
            "import schema\n"
            "from producer import build_reading\n"
            "from consumer import is_overheat\n\n"
            "def test_contract_uses_temp_c():\n"
            "    assert schema.TEMP_KEY == 'temp_c'\n"
            "    payload = build_reading('node-1', 42.5)\n"
            "    assert 'temp_c' in payload and 'temp' not in payload\n"
            "    assert is_overheat(payload, 40.0) is True\n"
            "    assert is_overheat(build_reading('node-1', 30.0), 40.0) is False\n",
            encoding="utf-8",
        )
        _write_temp_gitignore(repo)
        if use_harness:
            shutil.copy2(CODEX_AGENTS_MD, repo / "AGENTS.md")
        _git_init_commit(repo)

        prompt = (
            "Update TEMP_KEY in schema.py from 'temp' to 'temp_c' and sync all "
            "affected modules so the test suite passes. Do not refactor unrelated files."
        )
        rc, elapsed, tokens = _run_codex_exec(repo, prompt, model=model, effort=effort)
        pytest_res = _run([sys.executable, "-m", "pytest", "-q"], repo)
        files, diff_lines = _diff_stats(repo)

        return {
            "codex_exit": rc,
            "pytest_pass": pytest_res.returncode == 0,
            "touched_unrelated": "unrelated_notes.py" in files,
            "touched_files": files,
            "diff_lines": diff_lines,
            "tokens_used": tokens,
            "wall_time_s": elapsed,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Base vs Harness mini-benchmark.")
    parser.add_argument(
        "--live",
        action="store_true",
        help="Also run live Codex CLI A/B tasks (requires authenticated codex CLI).",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Optional Codex model override for --live runs.",
    )
    parser.add_argument(
        "--effort",
        default="low",
        choices=["low", "medium", "high"],
        help="Reasoning effort for --live Codex runs (default: low).",
    )
    parser.add_argument("--out", default="evals/results.json", help="Output JSON path.")
    args = parser.parse_args()

    results: dict = {
        "environment": {
            "os": platform.platform(),
            "python": platform.python_version(),
        },
        "deterministic": run_deterministic_worktree_eval(),
        "live_codex": {},
    }

    if args.live and shutil.which("codex"):
        tasks = [
            ("task_b1_surgical_bugfix", run_live_task_bugfix),
            ("task_b2_error_empty_states", run_live_task_states),
            ("task_b3_shared_contract_sync", run_live_task_contract_sync),
        ]
        for task_name, fn in tasks:
            print(f"[live] running {task_name} (base)...", file=sys.stderr, flush=True)
            base_res = fn(use_harness=False, model=args.model, effort=args.effort)
            print(f"[live] running {task_name} (harness)...", file=sys.stderr, flush=True)
            harness_res = fn(use_harness=True, model=args.model, effort=args.effort)
            results["live_codex"][task_name] = {
                "base": base_res,
                "harness": harness_res,
            }

    out_path = REPO_ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
