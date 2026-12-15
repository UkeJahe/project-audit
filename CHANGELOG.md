# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses
[Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-15

### Added

- `project-audit` skill: a full codebase audit that fixes band-aid fixes,
  security holes, privacy and compliance gaps, bugs and performance problems
  at the root cause, and forbids hiding errors.
- Claude Code plugin and marketplace (`/plugin marketplace add UkeJahe/project-audit`).
- Standalone `project-audit/` folder for manual installs.
- `project-audit.zip` release asset for upload to claude.ai.
- CI that validates the skill frontmatter, the plugin and marketplace JSON,
  that both SKILL.md copies match, and lints Markdown.

[1.0.0]: https://github.com/UkeJahe/project-audit/releases/tag/v1.0.0
