#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = [
    ROOT / "project-audit" / "SKILL.md",
    ROOT / "plugins" / "project-audit" / "skills" / "project-audit" / "SKILL.md",
]
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
PLUGIN = ROOT / "plugins" / "project-audit" / ".claude-plugin" / "plugin.json"
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9-]{1,64}$")
XML_RE = re.compile(r"<[^>]+>")

errors = []


def fail(path, message):
    errors.append(f"{path.relative_to(ROOT)}: {message}")


def non_empty_str(value):
    return isinstance(value, str) and value.strip() != ""


def check_skill(path):
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    if lines[0] != "---":
        fail(path, "line 1 must be '---'")
        return
    try:
        end = lines.index("---", 1)
    except ValueError:
        fail(path, "frontmatter has no closing '---'")
        return
    try:
        meta = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as exc:
        fail(path, f"frontmatter is not valid YAML: {exc}")
        return
    if not isinstance(meta, dict):
        fail(path, "frontmatter must be a YAML mapping")
        return
    extra = sorted(set(meta) - ALLOWED_KEYS)
    if extra:
        fail(path, f"frontmatter keys not allowed: {', '.join(extra)} (allowed: {', '.join(sorted(ALLOWED_KEYS))})")
    name = meta.get("name")
    description = meta.get("description")
    if not non_empty_str(name):
        fail(path, "'name' must be a non-empty string")
    else:
        if not NAME_RE.match(name):
            fail(path, f"'name' {name!r} must match {NAME_RE.pattern}")
        if "anthropic" in name or "claude" in name:
            fail(path, "'name' must not contain 'anthropic' or 'claude'")
        if name != path.parent.name:
            fail(path, f"'name' {name!r} must equal the folder name {path.parent.name!r}")
        if XML_RE.search(name):
            fail(path, "'name' must not contain XML tags")
    if not non_empty_str(description):
        fail(path, "'description' must be a non-empty string")
    else:
        if len(description) > 1024:
            fail(path, f"'description' is {len(description)} characters, max 1024")
        if XML_RE.search(description):
            fail(path, "'description' must not contain XML tags")


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(path, f"not valid JSON: {exc}")
        return None


def get(data, dotted):
    for key in dotted.split("."):
        if not isinstance(data, dict) or key not in data:
            return None
        data = data[key]
    return data


def require_strings(path, data, fields):
    for field in fields:
        if not non_empty_str(get(data, field)):
            fail(path, f"'{field}' must be a non-empty string")


def check_json():
    market = load_json(MARKETPLACE)
    plugin = load_json(PLUGIN)
    entries = []
    if isinstance(market, dict):
        require_strings(MARKETPLACE, market, ["name", "owner.name"])
        plugins = market.get("plugins")
        if not isinstance(plugins, list) or not plugins:
            fail(MARKETPLACE, "'plugins' must be a non-empty array")
        else:
            for i, entry in enumerate(plugins):
                if not isinstance(entry, dict):
                    fail(MARKETPLACE, f"plugins[{i}] must be an object")
                    continue
                require_strings(MARKETPLACE, entry, ["name"])
                source = entry.get("source")
                if not (non_empty_str(source) or isinstance(source, dict) and source):
                    fail(MARKETPLACE, f"plugins[{i}].source is required")
                entries.append(entry)
    elif market is not None:
        fail(MARKETPLACE, "must be a JSON object")
    if isinstance(plugin, dict):
        require_strings(PLUGIN, plugin, ["name", "version", "description", "author.name", "repository", "license"])
        if not isinstance(plugin.get("keywords"), list):
            fail(PLUGIN, "'keywords' must be an array")
    elif plugin is not None:
        fail(PLUGIN, "must be a JSON object")
    if isinstance(plugin, dict) and entries:
        match = [e for e in entries if e.get("name") == plugin.get("name")]
        if not match:
            fail(MARKETPLACE, f"no plugin entry named {plugin.get('name')!r} (the name in plugin.json)")
        for entry in match:
            if entry.get("version") != plugin.get("version"):
                fail(MARKETPLACE, f"plugin {entry.get('name')!r} version {entry.get('version')!r} != plugin.json version {plugin.get('version')!r}")


def main():
    targets = sys.argv[1:] or ["skills", "json"]
    if "skills" in targets:
        for path in SKILLS:
            if path.is_file():
                check_skill(path)
            else:
                fail(path, "file is missing")
    if "json" in targets:
        check_json()
    for error in errors:
        print(f"::error::{error}")
    if errors:
        return 1
    print(f"OK: {', '.join(targets)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
