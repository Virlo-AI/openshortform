# Security policy

## Supported versions

Only the latest commit on `main` is supported. Fixes go to `main`; there are no back-ported releases.

## What is in scope

- The skill files (`skills/*/SKILL.md`) and the scripts they run (`skills/*/scripts/`).
- The plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.agents/`).
- The repo scripts in `scripts/` and `evals/`.

The hosted Virlo API and MCP server (`api.virlo.ai`, `dev.virlo.ai`) are not part of this repo. Report issues with them the same way; we pass them to the right team.

## How to report a vulnerability

Use GitHub's private reporting: open the **Security** tab of this repo and click **Report a vulnerability**. Please do not open a public issue for a security problem.

Include what you found, the steps to reproduce it, and the impact you expect. We reply within 5 working days and tell you when a fix is on `main`.

## How the skills handle data and keys

- `shortform-audit` runs on your machine. Its scripts use the Python standard library only and read a CSV you provide. They send nothing anywhere, except `youtube_posts.py`, which calls the official YouTube Data API with your own `YOUTUBE_API_KEY`.
- The Virlo skills read `VIRLO_API_KEY` from your environment. No skill writes a key to a file or prints it.
- No skill bypasses platform login walls or bot protection.
