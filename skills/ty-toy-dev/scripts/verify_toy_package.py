#!/usr/bin/env python3
"""Read-only structural checks for a Bilibili Toy ZIP package.

The checker never extracts or modifies the input archive. It reports enough
metadata to attach to a release handoff: file count, byte size, SHA-256, the
effective package root, and every failed check.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import zipfile


BLOCKED_PARTS = {"src", "node_modules", ".git", ".svn", "__pycache__"}
BLOCKED_EXTENSIONS = {
    ".7z", ".bak", ".bat", ".cmd", ".dll", ".exe", ".gz", ".log", ".map",
    ".py", ".pyc", ".pyo", ".rar", ".sh", ".tar", ".tmp", ".zip",
}
TEXT_EXTENSIONS = {
    ".css", ".html", ".htm", ".js", ".json", ".md", ".mjs", ".txt", ".xml",
}
DEBUG_MARKERS = (
    re.compile(r"""data-dev-test\s*=\s*["']true["']""", re.I),
    re.compile(r"""data-release\s*=\s*["']false["']""", re.I),
    re.compile(r"""(?:TOY|VITE|APP)[_.-]?(?:DEBUG|DEV)[_.-]?(?:MODE)?\s*[:=]\s*true\b""", re.I),
    re.compile(r"""__TOY_DEV__\s*[:=]\s*true\b""", re.I),
)


def _is_unsafe_name(name: str) -> str | None:
    if not name or "\x00" in name:
        return "empty or NUL-containing path"
    if name.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", name):
        return "absolute path"
    parts = PurePosixPath(name.replace("\\", "/")).parts
    if ".." in parts:
        return "parent traversal path"
    if any(part in ("", ".") for part in parts):
        return "non-canonical path"
    return None


def _effective_root(files: list[str]) -> tuple[str | None, str | None]:
    if "index.html" in files:
        return "", None
    prefixes = {PurePosixPath(name).parts[0] for name in files if PurePosixPath(name).parts}
    if len(prefixes) == 1:
        prefix = next(iter(prefixes))
        if f"{prefix}/index.html" in files:
            return prefix, None
    return None, "index.html is missing at the ZIP root or its only top-level directory"


def _read_text_sample(archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> str | None:
    suffix = PurePosixPath(info.filename).suffix.lower()
    if suffix not in TEXT_EXTENSIONS or info.file_size > 4 * 1024 * 1024:
        return None
    try:
        return archive.read(info).decode("utf-8")
    except (UnicodeDecodeError, OSError, RuntimeError):
        return None


def verify(path: Path) -> dict:
    path = Path(path).expanduser()
    report: dict = {
        "ok": False,
        "path": str(path.resolve()),
        "zip_bytes": path.stat().st_size if path.is_file() else None,
        "sha256": None,
        "file_count": 0,
        "root_prefix": None,
        "errors": [],
        "warnings": [],
        "checks": {},
    }

    if not path.is_file():
        report["errors"].append("ZIP file does not exist")
        return report

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    report["sha256"] = digest.hexdigest()

    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as error:
        report["errors"].append(f"cannot open ZIP: {error}")
        return report

    with archive:
        infos = archive.infolist()
        file_infos = [info for info in infos if not info.is_dir() and not info.filename.endswith("/")]
        names = [info.filename for info in file_infos]
        report["file_count"] = len(names)

        duplicate_names = sorted({name for name in names if names.count(name) > 1})
        if duplicate_names:
            report["errors"].append("duplicate file names: " + ", ".join(duplicate_names[:10]))
        report["checks"]["duplicate_names"] = not duplicate_names

        unsafe = {name: _is_unsafe_name(name) for name in names}
        unsafe = {name: reason for name, reason in unsafe.items() if reason}
        if unsafe:
            report["errors"].extend(
                f"{name}: {reason}" for name, reason in list(unsafe.items())[:20]
            )
        report["checks"]["safe_paths"] = not unsafe

        root, index_error = _effective_root(names)
        report["root_prefix"] = root
        if index_error:
            report["errors"].append(index_error)
        report["checks"]["index_html"] = index_error is None

        blocked_paths = [
            name for name in names
            if any(part in BLOCKED_PARTS for part in PurePosixPath(name).parts)
            or PurePosixPath(name).name == ".DS_Store"
        ]
        if blocked_paths:
            report["errors"].append("development or dependency files: " + ", ".join(blocked_paths[:20]))
        report["checks"]["blocked_paths"] = not blocked_paths

        blocked_extensions = [
            name for name in names
            if PurePosixPath(name).suffix.lower() in BLOCKED_EXTENSIONS
        ]
        if blocked_extensions:
            report["errors"].append("blocked file extensions: " + ", ".join(blocked_extensions[:20]))
        report["checks"]["blocked_extensions"] = not blocked_extensions

        bad_markers: list[str] = []
        source_map_refs: list[str] = []
        for info in file_infos:
            text = _read_text_sample(archive, info)
            if text is None:
                continue
            if any(pattern.search(text) for pattern in DEBUG_MARKERS):
                bad_markers.append(info.filename)
            if re.search(r"sourceMappingURL\s*=", text):
                source_map_refs.append(info.filename)
        map_files = [name for name in names if PurePosixPath(name).suffix.lower() == ".map"]
        if bad_markers:
            report["errors"].append("release debug markers: " + ", ".join(bad_markers[:20]))
        if map_files or source_map_refs:
            report["errors"].append(
                "SourceMap files or references: " + ", ".join((map_files + source_map_refs)[:20])
            )
        report["checks"]["release_debug_markers"] = not bad_markers
        report["checks"]["source_maps"] = not (map_files or source_map_refs)

        try:
            bad_member = archive.testzip()
        except (OSError, RuntimeError, zipfile.BadZipFile) as error:
            report["errors"].append(f"ZIP CRC check failed: {error}")
            bad_member = True
        if bad_member:
            report["errors"].append("ZIP CRC check failed" if bad_member is True
                                    else f"ZIP CRC check failed: {bad_member}")
            report["checks"]["crc"] = False
        else:
            report["checks"]["crc"] = True

    if report["file_count"] == 0:
        report["errors"].append("ZIP contains no files")
    report["checks"]["non_empty"] = report["file_count"] > 0
    report["ok"] = not report["errors"]
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    parser.add_argument("--json-out", type=Path, help="write the same JSON report to this path")
    args = parser.parse_args(argv)
    try:
        report = verify(args.zip_path)
    except OSError as error:
        report = {
            "ok": False,
            "path": str(args.zip_path),
            "zip_bytes": None,
            "sha256": None,
            "file_count": 0,
            "root_prefix": None,
            "errors": [str(error)],
            "warnings": [],
            "checks": {},
        }
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(output, encoding="utf-8")
    sys.stdout.write(output)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
