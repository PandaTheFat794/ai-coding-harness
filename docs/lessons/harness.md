# Domain Lessons — Harness & Win11 Tooling

> Read only when editing rules/skills/workflows or debugging Win11 + Antigravity tooling. Max 3 lines per entry (`Symptom` → `Fix` → `Measured Proof`).

## 1. PowerShell 5.1 Quote Stripping in `python -c`
- **Symptom:** Inline `python -c "..."` with nested quotes or Windows paths fails with `SyntaxError` in PowerShell 5.1.
- **Fix:** Pipe multiline Python scripts through a single-quoted here-string: `@' ... '@ | python -`.
- **Measured Proof:** Verified on paths with Unicode (`C:\Rác`) and `$` (`$Recycle.Bin`) without escaping failures.

## 2. Unlinking NTFS Junctions in `skills-full` / `skills-lite`
- **Symptom:** `shutil.rmtree` on Windows junctions reports `still exists` or risks traversing external targets if reparse attributes aren't checked.
- **Fix:** Check `GetFileAttributesW(path) & 0x400` first; remove junctions with `os.rmdir(path)` so target source repos stay untouched.
- **Measured Proof:** Removed `32` junctions + `318` regular folders cleanly (`105` valid skills left, `missing_keep=[]` in `lite_pool.py`).

## 3. Safe Drive C Cleanup vs Installed CLI Globals
- **Symptom:** Deleting `AppData\Roaming\npm` (`1.16 GB`) or `Roaming\uv` (`0.48 GB`) wipes installed global CLIs (`@anthropic-ai`, `@qoder-ai`, `rea-agents`, `uv` tools).
- **Fix:** Clean only verified caches (`Local\Temp`, `antigravity-updater`, `zalo-updater`, `Local\pip`, `Code\CachedExtensionVSIXs`, `OpenAI.Codex\LocalCache\primary-download`) and check `extensions.json` before removing old VS Code extensions.
- **Measured Proof:** Reclaimed `~4.1 GB` (`1,101 MB` caches + `3,090 MB` obsolete VS Code/Codex files) with `0` CLI tools lost; Drive C free space rose from `13.9 GB` to `17.8 GB`.

## 4. Global Rule Ablation (Rules-as-Code)
- **Symptom:** Stuffing edge-case reminders into global `GEMINI.md` bloats every session and dilutes core rules.
- **Fix:** Lock recurring technical checks in repo typecheck/linter/pre-commit/CI or log 3 lines in `lessons/<domain>.md`; validate rule changes with `eval-mini.md`.
- **Measured Proof:** Kept `GEMINI.md` compact (`43–44` lines) with zero extra framework installs.

## 5. Re-trim `impeccable/SKILL.md` Description After Upstream Updates
- **Symptom:** Upstream `impeccable/SKILL.md` ships a `466 B` description claiming `"PRIMARY for Web Apps, Dashboards..."`, conflicting with `GEMINI.md` routing (`design-taste-frontend` 2.6 first for new landing/app/dashboard) and adding ~79 tok/request.
- **Fix:** After updating `impeccable`, trim `description:` in `~/.agents/skills-full/impeccable/SKILL.md` to `"Existing UI audit, polish, redesign, hardening, UX review, copy clarity, and DESIGN.md (craft-floor.md + detect/shot). For new landing/app/dashboard prototypes, run design-taste-frontend first."`, then run `python ~/.agents/lite_pool.py` (keep `fe-gate` `Stop` hook in `~/.gemini/config/hooks.json`).
- **Measured Proof:** `skills-lite` index dropped `3666 B (~1078 tok/request)` -> `3395 B (~999 tok/request)` (`91.1%` saved); `look.mjs` uses `--kind dashboard` while `gate.mjs` accepts only `tech|software|gaming|product|place|service`.
