#!/usr/bin/env python3
"""Manage isolated git worktrees for Dual-Agent (agy <-> codex) parallel waves.

Subcommands:
  create  Create feat/peer-<wave> worktree, link deps via Windows Junctions, copy .env.peer & brief.
  check   Verify changed/untracked files in worktree stay within Touch: glob allowlist.
  clean   Safely unlink junctions (os.rmdir only), remove worktree, prune, optionally delete branch.
"""

from __future__ import annotations

import argparse
import codecs
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if sys.platform == "win32":
    import _winapi

META_FILENAME = ".peer-worktree.json"
DEFAULT_LINKS = ("node_modules", ".venv")
DEFAULT_ENV_FILE = ".env.peer"
WAVE_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
TOUCH_LINE_RE = re.compile(
    r"(?:^|[\s\[(*])Touch:\**\s*([^\r\n\]]+)",
    re.IGNORECASE,
)


def run_git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise RuntimeError(f"git {' '.join(args)} failed in {cwd}: {detail}")
    return proc


def normalize_wave(raw: str) -> str:
    wave = raw.strip().lower()
    if not wave or not WAVE_RE.match(wave):
        raise ValueError(
            f"Invalid --wave {raw!r}; use lowercase letters, digits, '-' or '_'."
        )
    return wave


def resolve_repo_root(repo_arg: str) -> Path:
    candidate = Path(repo_arg).resolve()
    if not candidate.is_dir():
        raise FileNotFoundError(f"Repo directory does not exist: {candidate}")
    proc = run_git(candidate, "rev-parse", "--show-toplevel")
    return Path(proc.stdout.strip()).resolve()


def resolve_worktree(repo: Path, wave: str, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    return (repo.parent / f"{repo.name}-peer-{wave}").resolve()


def is_junction(path: Path) -> bool:
    checker = getattr(os.path, "isjunction", None)
    if checker is not None:
        return bool(checker(path))
    return False


def create_dir_link(src: Path, dst: Path) -> None:
    if sys.platform == "win32":
        _winapi.CreateJunction(str(src), str(dst))
    else:
        os.symlink(str(src), str(dst), target_is_directory=True)


def unlink_dir_link(path: Path) -> None:
    if is_junction(path):
        os.rmdir(path)
    elif path.is_symlink():
        os.unlink(path)


def discover_link_candidates(repo: Path, link_names: list[str]) -> list[Path]:
    found: list[Path] = []
    name_set = {n.strip() for n in link_names if n.strip()}
    if not name_set:
        return found

    for name in sorted(name_set):
        root_item = repo / name
        if root_item.is_dir():
            found.append(Path(name))

    try:
        children = sorted(repo.iterdir(), key=lambda p: p.name.lower())
    except OSError:
        return found

    for child in children:
        if child.name == ".git" or child.name in name_set or not child.is_dir():
            continue
        if is_junction(child) or child.is_symlink():
            continue
        for name in sorted(name_set):
            nested = child / name
            if nested.is_dir():
                found.append(Path(child.name) / name)

    return found


def write_meta(worktree: Path, data: dict[str, object]) -> Path:
    meta_path = worktree / META_FILENAME
    meta_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return meta_path


def read_meta(worktree: Path) -> dict[str, object]:
    meta_path = worktree / META_FILENAME
    if not meta_path.is_file():
        return {}
    try:
        loaded = json.loads(meta_path.read_text(encoding="utf-8"))
        return loaded if isinstance(loaded, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def unquote_git_path(raw: str) -> str:
    text = raw.strip()
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        inner = text[1:-1]
        try:
            decoded = codecs.escape_decode(inner.encode("utf-8"))[0]
            return decoded.decode("utf-8", errors="replace")
        except (ValueError, UnicodeDecodeError):
            return inner
    return text


def normalize_rel(path: str) -> str:
    cleaned = path.replace("\\", "/").strip()
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def parse_touch_globs(text: str) -> list[str]:
    globs: list[str] = []
    for line in text.splitlines():
        for match in TOUCH_LINE_RE.finditer(line):
            segment = match.group(1)
            for item in segment.split(","):
                token = item.strip().strip("`'\";").strip()
                token = normalize_rel(token)
                if token:
                    globs.append(token)
    return globs


def compile_glob(pattern: str) -> re.Pattern[str]:
    norm = normalize_rel(pattern)
    if not norm:
        return re.compile(r"(?!x)x")
    parts: list[str] = ["^"]
    i = 0
    length = len(norm)
    while i < length:
        if norm[i : i + 3] == "**/":
            parts.append("(?:.*/)?")
            i += 3
        elif norm[i : i + 3] == "/**" and i + 3 == length:
            parts.append("(?:/.*)")
            i += 3
        elif norm[i : i + 2] == "**":
            parts.append(".*")
            i += 2
        elif norm[i] == "*":
            parts.append("[^/]*")
            i += 1
        elif norm[i] == "?":
            parts.append("[^/]")
            i += 1
        else:
            parts.append(re.escape(norm[i]))
            i += 1
    parts.append("$")
    return re.compile("".join(parts))


def glob_match(rel_path: str, pattern: str) -> bool:
    return bool(compile_glob(pattern).match(normalize_rel(rel_path)))


def is_excluded(rel_path: str, wave: str, junctions: set[str]) -> bool:
    norm = normalize_rel(rel_path).rstrip("/")
    reserved = {
        META_FILENAME,
        f"scratch/peer-brief-{wave}.md",
        f"scratch/peer-report-{wave}.md",
    }
    if norm in reserved:
        return True
    for junc in junctions:
        j_norm = normalize_rel(junc).rstrip("/")
        if norm == j_norm or norm.startswith(j_norm + "/"):
            return True
    return False


def is_within_dir(target: Path, root: Path) -> bool:
    try:
        root_resolved = root.resolve(strict=False)
        abs_target = Path(os.path.abspath(str(target)))
        rel = abs_target.relative_to(root_resolved)
    except ValueError:
        return False
    if not rel.parts:
        return False
    # Ensure no parent directory between root and target is a junction/symlink.
    cur = root_resolved
    for part in rel.parts[:-1]:
        cur = cur / part
        if is_junction(cur) or cur.is_symlink():
            return False
    return True


def cmd_create(args: argparse.Namespace) -> int:
    repo = resolve_repo_root(args.repo)
    wave = normalize_wave(args.wave)
    branch = f"feat/peer-{wave}"
    worktree = resolve_worktree(repo, wave, args.worktree)

    run_git(repo, "rev-parse", "--verify", f"{args.base}^{{commit}}")

    if worktree.exists():
        print(f"ERROR: worktree path already exists: {worktree}", file=sys.stderr)
        return 1

    ref_check = run_git(repo, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}", check=False)
    if ref_check.returncode == 0:
        print(f"ERROR: branch already exists: {branch}", file=sys.stderr)
        return 1

    worktree.parent.mkdir(parents=True, exist_ok=True)
    run_git(repo, "worktree", "add", "-b", branch, str(worktree), args.base)

    link_names = [item.strip() for item in args.link.split(",") if item.strip()]
    junctions_created: list[str] = []
    for rel in discover_link_candidates(repo, link_names):
        src = repo / rel
        dst = worktree / rel
        if src.is_dir() and dst.parent.is_dir() and not dst.exists() and not is_junction(dst) and not dst.is_symlink():
            create_dir_link(src, dst)
            junctions_created.append(rel.as_posix())

    write_meta(
        worktree,
        {
            "wave": wave,
            "branch": branch,
            "repo": str(repo),
            "junctions": junctions_created,
        },
    )

    env_src = repo / args.env_file
    env_dst = worktree / ".env"
    env_status = "none"
    if env_src.is_file():
        shutil.copy2(env_src, env_dst)
        env_status = f"copied {args.env_file} -> .env"
    elif (repo / ".env").is_file():
        env_status = f"warning: {args.env_file} not found (main .env exists; create {args.env_file} with offset ports/test DB for parallel integration tests)"

    scratch_dir = worktree / "scratch"
    scratch_dir.mkdir(parents=True, exist_ok=True)
    brief_src = repo / "scratch" / f"peer-brief-{wave}.md"
    brief_dst = scratch_dir / f"peer-brief-{wave}.md"
    brief_status = "not found in main repo"
    if brief_src.is_file():
        shutil.copy2(brief_src, brief_dst)
        brief_status = str(brief_dst)

    print(f"WORKTREE: {worktree}")
    print(f"BRANCH: {branch}")
    print(f"BASE: {args.base}")
    print(f"JUNCTIONS: {', '.join(junctions_created) if junctions_created else '(none)'}")
    print(f"ENV: {env_status}")
    print(f"BRIEF: {brief_status}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    repo = resolve_repo_root(args.repo)
    wave = normalize_wave(args.wave)
    worktree = resolve_worktree(repo, wave, args.worktree)

    if not worktree.is_dir():
        print(f"ERROR: worktree not found: {worktree}", file=sys.stderr)
        return 1

    globs: list[str] = []
    if args.touch:
        for item in args.touch.split(","):
            token = normalize_rel(item.strip().strip("`'\""))
            if token:
                globs.append(token)

    brief_path: Path | None = None
    if args.brief:
        brief_path = Path(args.brief).resolve()
        if not brief_path.is_file():
            print(f"ERROR: brief file not found: {brief_path}", file=sys.stderr)
            return 1
        globs.extend(parse_touch_globs(brief_path.read_text(encoding="utf-8")))
    elif not globs:
        auto_brief = worktree / "scratch" / f"peer-brief-{wave}.md"
        if auto_brief.is_file():
            brief_path = auto_brief
            globs.extend(parse_touch_globs(auto_brief.read_text(encoding="utf-8")))

    # Deduplicate while preserving order
    seen_globs: set[str] = set()
    unique_globs: list[str] = []
    for g in globs:
        if g not in seen_globs:
            seen_globs.add(g)
            unique_globs.append(g)

    if not unique_globs:
        print(
            "ERROR: no Touch globs provided. Pass --touch <csv_globs> or --brief <path>.",
            file=sys.stderr,
        )
        return 1

    meta = read_meta(worktree)
    junctions: set[str] = set()
    raw_junctions = meta.get("junctions", [])
    if isinstance(raw_junctions, list):
        for item in raw_junctions:
            if isinstance(item, str) and item.strip():
                junctions.add(normalize_rel(item))

    changed: set[str] = set()
    repo_head_proc = run_git(repo, "rev-parse", "--verify", "HEAD", check=False)
    if repo_head_proc.returncode == 0:
        repo_head = repo_head_proc.stdout.strip()
        mb_proc = run_git(worktree, "merge-base", "HEAD", repo_head, check=False)
        if mb_proc.returncode == 0:
            merge_base = mb_proc.stdout.strip()
            diff_proc = run_git(worktree, "diff", "--name-only", f"{merge_base}..HEAD")
            for line in diff_proc.stdout.splitlines():
                rel = normalize_rel(unquote_git_path(line))
                if rel and not is_excluded(rel, wave, junctions):
                    changed.add(rel)

    uncommitted_files: set[str] = set()
    status_proc = run_git(worktree, "status", "--porcelain=v1", "-uall")
    for line in status_proc.stdout.splitlines():
        if len(line) < 4:
            continue
        payload = line[3:]
        paths_in_line = payload.split(" -> ") if " -> " in payload else [payload]
        for raw_p in paths_in_line:
            rel = normalize_rel(unquote_git_path(raw_p))
            if rel and not is_excluded(rel, wave, junctions):
                changed.add(rel)
                uncommitted_files.add(rel)

    allowed: list[str] = []
    violations: list[str] = []
    for rel in sorted(changed):
        if any(glob_match(rel, pat) for pat in unique_globs):
            allowed.append(rel)
        else:
            violations.append(rel)

    print(f"TOUCH_GLOBS: {', '.join(unique_globs)}")
    print("ALLOWED:")
    if allowed:
        for item in allowed:
            print(f"  - {item}")
    else:
        print("  (none)")

    print("VIOLATIONS:")
    if violations:
        for item in violations:
            print(f"  - {item}")
    else:
        print("  (none)")

    print(f"UNCOMMITTED_COUNT: {len(uncommitted_files)}")
    return 1 if violations else 0


def find_junctions_to_unlink(worktree: Path, recorded: list[str]) -> list[Path]:
    targets: list[Path] = []
    seen: set[Path] = set()

    def add_if_link(p: Path) -> None:
        if p in seen:
            return
        if not is_within_dir(p, worktree):
            return
        if is_junction(p) or p.is_symlink():
            seen.add(p)
            targets.append(p)

    for rel in recorded:
        add_if_link(worktree / normalize_rel(rel))

    if worktree.is_dir():
        try:
            root_entries = sorted(worktree.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            root_entries = []
        for entry in root_entries:
            if entry.name == ".git":
                continue
            if is_junction(entry) or entry.is_symlink():
                add_if_link(entry)
                continue
            if entry.is_dir():
                try:
                    sub_entries = sorted(entry.iterdir(), key=lambda p: p.name.lower())
                except OSError:
                    sub_entries = []
                for sub in sub_entries:
                    if is_junction(sub) or sub.is_symlink():
                        add_if_link(sub)

    return targets


def cmd_clean(args: argparse.Namespace) -> int:
    repo = resolve_repo_root(args.repo)
    wave = normalize_wave(args.wave)
    worktree = resolve_worktree(repo, wave, args.worktree)

    meta = read_meta(worktree) if worktree.is_dir() else {}
    branch = str(meta.get("branch") or f"feat/peer-{wave}")
    recorded_raw = meta.get("junctions", [])
    recorded = [item for item in recorded_raw if isinstance(item, str)] if isinstance(recorded_raw, list) else []

    unlinked: list[str] = []
    if worktree.is_dir():
        for link_path in find_junctions_to_unlink(worktree, recorded):
            rel = link_path.relative_to(worktree).as_posix()
            unlink_dir_link(link_path)
            unlinked.append(rel)

        meta_path = worktree / META_FILENAME
        if meta_path.is_file():
            meta_path.unlink()

        remove_args = ["worktree", "remove"]
        if args.force:
            remove_args.append("--force")
        remove_args.append(str(worktree))
        run_git(repo, *remove_args)

    run_git(repo, "worktree", "prune")

    branch_status = "kept"
    if args.delete_branch:
        run_git(repo, "branch", "-d", branch)
        branch_status = f"deleted {branch}"

    print(f"UNLINKED_JUNCTIONS: {', '.join(unlinked) if unlinked else '(none)'}")
    print(f"WORKTREE_REMOVED: {worktree}")
    print(f"BRANCH: {branch_status}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage isolated git worktrees for Dual-Agent parallel waves on Windows/POSIX."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_create = sub.add_parser("create", help="Create peer worktree with dependency junctions.")
    p_create.add_argument("--repo", required=True, help="Path to main git repository.")
    p_create.add_argument("--wave", required=True, help="Wave identifier (lowercase [a-z0-9_-]).")
    p_create.add_argument("--base", default="HEAD", help="Base git ref (default: HEAD).")
    p_create.add_argument("--worktree", default=None, help="Optional explicit worktree path.")
    p_create.add_argument(
        "--link",
        default=",".join(DEFAULT_LINKS),
        help="Comma-separated directory names to link via junction (default: node_modules,.venv).",
    )
    p_create.add_argument(
        "--env-file",
        default=DEFAULT_ENV_FILE,
        help="Env file in main repo copied to worktree .env (default: .env.peer).",
    )

    p_check = sub.add_parser("check", help="Check worktree diffs against Touch allowlist.")
    p_check.add_argument("--repo", required=True, help="Path to main git repository.")
    p_check.add_argument("--wave", required=True, help="Wave identifier.")
    p_check.add_argument("--worktree", default=None, help="Optional explicit worktree path.")
    p_check.add_argument("--touch", default=None, help="Comma-separated Touch glob allowlist.")
    p_check.add_argument("--brief", default=None, help="Optional peer-brief markdown path to parse Touch: lines.")

    p_clean = sub.add_parser("clean", help="Safely unlink junctions, remove worktree, and prune.")
    p_clean.add_argument("--repo", required=True, help="Path to main git repository.")
    p_clean.add_argument("--wave", required=True, help="Wave identifier.")
    p_clean.add_argument("--worktree", default=None, help="Optional explicit worktree path.")
    p_clean.add_argument("--force", action="store_true", help="Pass --force to git worktree remove.")
    p_clean.add_argument(
        "--delete-branch",
        action="store_true",
        help="Safely delete feat/peer-<wave> via git branch -d (never -D).",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "create":
            return cmd_create(args)
        if args.command == "check":
            return cmd_check(args)
        if args.command == "clean":
            return cmd_clean(args)
        parser.error(f"Unknown command: {args.command}")
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
