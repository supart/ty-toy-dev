#!/usr/bin/env python3
"""Offline structure, source-integrity and common privacy-pattern checks."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BINARY_EXTENSIONS = {".gif", ".jpeg", ".jpg", ".png", ".webp"}


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scan_text(text):
    patterns = {
        "absolute Windows path": r"(?i)(?<![a-z])[a-z]:[\\/]",
        "absolute user directory": r"/(?:Users|home)/[A-Za-z0-9_.-]+/",
        "GitHub token shape": r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
        "private key header": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "AWS access key shape": r"\bAKIA[0-9A-Z]{16}\b",
    }
    return [label for label, pattern in patterns.items() if re.search(pattern, text)]


def check(root=ROOT):
    root = Path(root).resolve()
    errors = []
    build = load_module(root / "tools/build_release.py", "toy_build_check")
    try:
        paths = build.public_files(root)
    except ValueError as error:
        return [str(error)], {"public_files": 0}
    skill = root / "skills/ty-toy-dev"
    required = (skill / "SKILL.md", skill / "agents/openai.yaml",
                skill / "scripts/lookup_sdk.py", root / ".github/workflows/tests.yml")
    for p in required:
        if not p.is_file():
            errors.append("Required file missing " + p.relative_to(root).as_posix())
    for p in paths:
        label = p.relative_to(root).as_posix()
        if p.suffix.lower() in BINARY_EXTENSIONS:
            if p.stat().st_size == 0:
                errors.append("Empty public binary file " + label)
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeError, OSError):
            errors.append("Unreadable UTF-8 public file " + label)
            continue
        errors.extend(label + " contains " + hit for hit in scan_text(text))
        if p.suffix == ".md":
            for link in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", text):
                target = link.strip().split(' "', 1)[0].strip("<>")
                if urlsplit(target).scheme or target.startswith("#"):
                    continue
                target = unquote(target.split("#", 1)[0])
                resolved = (p.parent / target).resolve()
                if not resolved.is_relative_to(root) or not resolved.exists():
                    errors.append(label + " has invalid local link " + target)
    for name in ("LICENSE", "NOTICE.md", "VERSION", "CHANGELOG.md"):
        if (root / name).read_bytes() != (skill / name).read_bytes():
            errors.append("Root and Skill differ in " + name)
    lookup = load_module(skill / "scripts/lookup_sdk.py", "toy_lookup_check")
    try:
        index, manifest, meta = lookup.load_knowledge(skill)
        reports = lookup.check_sources(skill, manifest, Path(meta["source_manifest"]))
        errors.extend("Knowledge checksum failed " + Path(r["path"]).name
                      for r in reports if not r["ok"])
        manual = Path(meta["manual_path"]).read_text(encoding="utf-8")
        for item in index["capabilities"]:
            anchor = item.get("manual_anchor")
            if not anchor or ('id="' + anchor + '"') not in manual:
                errors.append("Missing manual anchor for " + item["name"])
        if meta["source_mode"] != "summary":
            errors.append("Public Skill must default to bundled summaries")
    except (lookup.KnowledgeError, OSError) as error:
        errors.append(str(error))
    hashes = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in paths}
    return errors, {"public_files": len(paths), "sha256": hashes}


def main(argv=None):
    errors, report = check()
    print(json.dumps({"ok": not errors, "public_files": report["public_files"],
                      "errors": errors,
                      "scope": "offline checks; not an exhaustive secret detector"},
                     ensure_ascii=False, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
