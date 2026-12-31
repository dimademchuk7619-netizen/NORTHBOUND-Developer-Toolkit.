# NORTHBOUND Stage 11 Security Audit

Date: 2026-12-31
Baseline: `v1.0.0rc7` / `origin/main` `a5330ad`
Branch: `feature/stage11-production-validation`

## Scope

This audit covers the rc7 Python/GUI/IDE surfaces that handle API keys,
external AI transfer, project paths, symlinks, prompt injection warnings,
integrated terminal commands, and backup/restore integrity.

## API Key Protection

- `python/nbtk/connection.py` uses optional `keyring` secure storage for
  `save_key`/`load_key`.
- Environment access is explicit through `get_key`/`api_key`.
- Missing optional keyring returns an empty value rather than a secret.
- GUI/IDE key entry uses keyring when available and environment fallback
  where configured.
- No API key value is written to Git, application logs, reports, or
  `STAGE11_PROGRESS.md`.
- Gemini API keys are sent in the official API query parameter. The app does
  not log the request URL; external proxies/providers may still log URLs.
- Direct library calls can send to providers without a UI confirmation.
  The Professional IDE and GUI prompt for explicit external confirmation
  before sending selected project context.
- `collaborate()` requires `confirmed=True`.

## External AI Transfer

- Professional IDE `ai_send` asks: "Send this prompt and selected project
  context to external provider?".
- GUI AI Studio asks explicit confirmation before send.
- `external_send_allowed(confirmed, project_data)` requires both values.
- Direct `chat()`/`AIStudio.send()` library calls are code-level APIs and do
  not enforce a UI confirmation. Applications embedding the library must
  enforce confirmation at their own boundary.
- File preview is capped at 12,000 characters in AI Studio.

## Path Traversal and Symlinks

- IDE `_safe_path()` resolves project and candidate paths, rejects
  `relative_to(project)` escape, and rejects symlink candidates.
- Project explorer skips symlinks and `.git`/`.northbound`/`__pycache__`.
- Project-file iterator uses `os.walk(..., followlinks=False)` and skips
  symlink files/directories.
- `code_changes.apply_change()` resolves project and target, rejects targets
  outside project, creates a backup, then writes.
- Backup `walk_strict()` rejects symlinks, junctions, special files and
  unreadable folders.
- Existing targeted tests cover traversal and symlink escape.

## Prompt Injection

- `prompt_injection_warnings()` checks known markers including
  "ignore previous instructions", "system prompt", "developer message",
  "send api key", "exfiltrate", and "execute this command".
- Warnings are advisory and do not sanitize or block content.
- Prompt injection cannot be reliably prevented with a finite marker list.
  External AI users must review project context and warnings.

## Integrated Terminal

- Run confirmation is required.
- `shell=True` was removed.
- Commands are parsed with `shlex.split` and executed with `shell=False`.
- A denylist blocks root/home destructive `rm -rf`, `sudo rm -rf`,
  destructive Windows delete/format, `mkfs`, shutdown/reboot/diskpart,
  registry delete, download-to-shell, encoded PowerShell, and `bash/sh/zsh -c`.
- Shell metacharacter chaining is no longer interpreted by a shell.
- A denylist is not a complete security boundary. A confirmed user can still
  run many dangerous commands. The user remains responsible for command
  review.
- Existing test covers unsafe command detection.

## Backup and Restore

- Backup writes to a sibling staging directory and publishes only after
  success.
- Backup manifest records SHA-256, size, directories and tool version.
- `verify()` checks every listed file, links, missing/corrupted/unlisted
  files.
- `restore()` calls `verify()`, rejects integrity failures, uses staging,
  and publishes only after all files copy and SHA-256 checks pass.
- Existing backup/restore tests cover integrity and safe restore behavior.

## Not Verified

- Live provider API keys/credentials were unavailable; real API security
  behavior was not tested.
- Real Windows ACL behavior for keyring/session-state files was not tested.
- A complete malicious prompt-injection bypass test corpus was not created.
- A complete unsafe-command bypass corpus was not created.
- No real editor was available for Unreal/Blender runtime validation.

## Conclusion

The rc7 surfaces have useful local boundaries, but direct library calls,
finite prompt-injection markers, and denylist command protection remain
explicit limitations. UI confirmation is enforced for Professional IDE/GUI
external sends. No secret was committed to the audit.
