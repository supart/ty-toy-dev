#!/usr/bin/env python3
"""Verify the bundled official Toy CLI reference snapshot."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


def verify(skill_root: Path) -> dict:
    manifest_path = skill_root / "knowledge" / "official-cli-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    findings: list[dict] = []

    for entry in manifest.get("bundled_files", []):
        rel = entry["path"]
        path = skill_root / rel
        if not path.is_file():
            findings.append({"path": rel, "ok": False, "error": "missing file"})
            continue
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        ok = digest == entry["sha256"] and len(data) == entry["bytes"]
        findings.append(
            {
                "path": rel,
                "ok": ok,
                "expected_sha256": entry["sha256"],
                "actual_sha256": digest,
                "expected_bytes": entry["bytes"],
                "actual_bytes": len(data),
            }
        )

    return {
        "ok": bool(findings) and all(item["ok"] for item in findings),
        "manifest": str(manifest_path),
        "snapshot_date": manifest.get("snapshot_date"),
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skill-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="ty-toy-dev skill directory",
    )
    args = parser.parse_args(argv)
    report = verify(args.skill_root.resolve())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
