"""CLI entry points for ai-coding-harness."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from ai_harness import __version__


def _find_assets_root() -> Path:
    """Locate bundled rule assets in editable checkout or installed wheel."""
    repo_root = Path(__file__).resolve().parent.parent
    if (repo_root / "antigravity" / "GEMINI.md").is_file():
        return repo_root

    shared_root = Path(sys.prefix) / "share" / "ai-coding-harness"
    if (shared_root / "antigravity" / "GEMINI.md").is_file():
        return shared_root

    raise FileNotFoundError(
        "Could not locate harness rule assets. Reinstall with `pip install -e .` "
        "from the repository root."
    )


def _cmd_doctor(_args: argparse.Namespace) -> int:
    print(f"ai-coding-harness v{__version__}")
    print(f"python: {sys.executable} ({sys.version.split()[0]})")
    for tool in ("git", "codex", "agy", "pytest"):
        found = shutil.which(tool)
        print(f"{tool}: {found if found else 'not found'}")
    try:
        root = _find_assets_root()
        print(f"assets: {root}")
        return 0
    except FileNotFoundError as exc:
        print(f"assets: ERROR ({exc})", file=sys.stderr)
        return 1


def _cmd_init(args: argparse.Namespace) -> int:
    assets_root = _find_assets_root()
    target = Path(args.target).expanduser().resolve()

    mapping: list[tuple[Path, Path]] = []
    if args.agent in ("antigravity", "both"):
        sub = target / "antigravity" if args.agent == "both" else target
        mapping.extend(
            [
                (assets_root / "antigravity" / "GEMINI.md", sub / "GEMINI.md"),
                (
                    assets_root / "antigravity" / "FULLSTACK-AI-WORKFLOW.md",
                    sub / "FULLSTACK-AI-WORKFLOW.md",
                ),
            ]
        )
    if args.agent in ("codex", "both"):
        sub = target / "codex" if args.agent == "both" else target
        mapping.extend(
            [
                (assets_root / "codex" / "AGENTS.md", sub / "AGENTS.md"),
                (
                    assets_root / "codex" / "FULLSTACK-AI-WORKFLOW.md",
                    sub / "FULLSTACK-AI-WORKFLOW.md",
                ),
            ]
        )

    for src, dst in mapping:
        if not src.is_file():
            print(f"MISSING source: {src}", file=sys.stderr)
            return 1
        if dst.exists() and not args.force:
            print(f"SKIP (exists, use --force to overwrite): {dst}")
            continue
        if args.dry_run:
            print(f"DRY-RUN copy: {src.name} -> {dst}")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"COPIED: {dst}")

    return 0


def worktree_main(argv: list[str] | None = None) -> int:
    """Delegate directly to tooling.peer_worktree."""
    from tooling import peer_worktree

    return peer_worktree.main(argv)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-harness",
        description="Install and manage ai-coding-harness rules and dual-agent worktrees.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check local Python, Git, and agent CLIs.")
    p_doc.set_defaults(func=_cmd_doctor)

    p_init = sub.add_parser("init", help="Copy rule and workflow templates into a target directory.")
    p_init.add_argument("--target", required=True, help="Destination directory for rule files.")
    p_init.add_argument(
        "--agent",
        choices=("antigravity", "codex", "both"),
        default="both",
        help="Which agent rule set to copy (default: both).",
    )
    p_init.add_argument("--dry-run", action="store_true", help="Print actions without writing files.")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing files.")
    p_init.set_defaults(func=_cmd_init)

    p_wt = sub.add_parser("worktree", help="Run peer_worktree.py subcommands (create/check/clean).")
    p_wt.add_argument("wt_args", nargs=argparse.REMAINDER)

    args = parser.parse_args(argv)
    if args.command == "worktree":
        return worktree_main(args.wt_args)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
