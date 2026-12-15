# project-audit

[![License](https://img.shields.io/github/license/UkeJahe/project-audit)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/UkeJahe/project-audit)](https://github.com/UkeJahe/project-audit/releases/latest)
[![Validate](https://github.com/UkeJahe/project-audit/actions/workflows/validate.yml/badge.svg)](https://github.com/UkeJahe/project-audit/actions/workflows/validate.yml)

A Claude skill that audits a whole codebase and fixes band-aid fixes, security holes, privacy gaps, bugs and performance issues at the root cause, without hiding errors.

## Why

AI fixes often make errors disappear instead of fixing them: swallowed exceptions, `ts-ignore`, skipped tests, default values returned to hide a failure. This skill forbids that. A fix has to remove the cause. If something can't be fixed properly right now, it stays failing loudly, gets an `AUDIT:` comment and goes in the report.

## What it checks

- **Band-aids:** finds and properly fixes existing workarounds, ignores, skipped tests, TODO/FIXME/HACK comments and dead code paths.
- **Security:** secrets, injection, auth and permissions, input validation, rate limiting, dependencies, config and crypto.
- **Privacy and legal compliance:** data inventory, privacy laws and platform rules that likely apply, consent, payments and accessibility.
- **Correctness:** race conditions, missing awaits, resource leaks, idempotency, timezones, money math and missing transactions.
- **Performance:** N+1 queries, blocking I/O, unneeded API calls and memory growth, with before and after numbers.
- **Cleanup:** dead code, unused dependencies and files, duplicate logic and inconsistent naming.

## Install

### Claude Code (plugin)

In a Claude Code session:

```text
/plugin marketplace add UkeJahe/project-audit
/plugin install project-audit@project-audit
```

Or from your shell:

```bash
claude plugin marketplace add UkeJahe/project-audit
claude plugin install project-audit@project-audit
```

Installed as a plugin, the skill can also be invoked explicitly as `/project-audit:project-audit`.

### Claude Code (manual)

Copy the `project-audit/` folder (which contains `SKILL.md`) to `~/.claude/skills/project-audit/`:

```bash
git clone https://github.com/UkeJahe/project-audit.git
mkdir -p ~/.claude/skills
cp -r project-audit/project-audit ~/.claude/skills/
```

To install it for a single project only, copy it to `.claude/skills/project-audit/` in that project instead.

It is then available as `/project-audit`, or triggers automatically when you ask for an audit.

### claude.ai

1. Download [`project-audit.zip`](https://github.com/UkeJahe/project-audit/releases/latest/download/project-audit.zip) from the latest release. It contains a `project-audit/` folder with `SKILL.md` inside. Upload it as is; don't unzip it.
2. Make sure code execution is enabled under **Settings → Capabilities** ("Code execution and file creation", or "Create and edit files").
3. Upload the zip. Skills used to live under Settings → Skills, but the menu has moved:
   - Current layout: **Plugins** in the sidebar ([claude.ai/plugins](https://claude.ai/plugins)) → **Add** → **Upload plugin**.
   - Older layout: **Customize → Skills** ([claude.ai/customize/skills](https://claude.ai/customize/skills)) → **+** → **Create skill** → **Upload a skill**.

UI labels change over time; if these don't match, look for the skills or plugins upload option.

## Usage

Open your project and say:

```text
audit this project
```

## Output

- **`AUDIT.md`:** every finding ranked Critical, High, Medium or Low with `file:line`, written before any fix is made.
- **Final report:**
  1. Fixed: severity, file:line, issue, root cause, fix and how it was verified
  2. Security: what was found and fixed, plus secrets you need to rotate
  3. Privacy and compliance: what likely applies and why, what was fixed, drafts created, and what needs a lawyer or your decision
  4. Needs your decision: each item with a recommendation
  5. Couldn't fix: why, and what's needed
  6. Performance: before and after numbers
  7. Checks: baseline results compared with final results

## Safety

- Never pushes, deploys, runs destructive commands, rotates secrets or makes irreversible changes without asking.
- Asks first before changing a database schema or data, changing a public API or command interface, deleting files it's unsure about, or touching anything in production.

## Disclaimer

The compliance checks are not legal advice. Anything that needs legal judgment is flagged as "needs review", never as "compliant".

## Contributing

1. Edit the skill in both copies: `project-audit/SKILL.md` and `plugins/project-audit/skills/project-audit/SKILL.md`. They must be identical; CI enforces it.
2. Bump the version in `plugins/project-audit/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and `CHANGELOG.md`.
3. Open a pull request.

To release, publish a GitHub release tagged `vX.Y.Z` matching the plugin version. The Release workflow builds `project-audit.zip`, attaches it and copies the notes from `CHANGELOG.md`.

## License

[MIT](LICENSE) © Jahe Ukehaxhaj
