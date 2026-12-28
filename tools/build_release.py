#!/usr/bin/env python3
"""Create local repository and skill ZIPs using an explicit public file list."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ROOT_FILES = ("README.md", "README.en.md", "LICENSE", "NOTICE.md", "VERSION",
              "CONTRIBUTING.md", "CHANGELOG.md", ".gitignore", ".gitattributes")
PUBLIC_DIRS = ("skills", "tools", "tests", "docs", ".github")


def public_files(root=ROOT):
    paths = [root / name for name in ROOT_FILES]
    paths += [p for folder in PUBLIC_DIRS for p in (root / folder).rglob("*")
              if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo")]
    for path in paths:
        if not path.is_file() or path.is_symlink():
            raise ValueError("公开文件缺失或为符号链接 " + str(path))
    return sorted(paths, key=lambda p: p.relative_to(root).as_posix())


def write_zip(target, paths, prefix, root=ROOT):
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            name = ((prefix + "/") if prefix else "") + path.relative_to(root).as_posix()
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 19, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())


def build(output, root=ROOT):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    files = public_files(root)
    repo_zip = output / ("ty-toy-dev-" + version + ".zip")
    write_zip(repo_zip, files, "ty-toy-dev", root)
    skill_root = root / "skills"
    skill_files = [p for p in files if p.is_relative_to(skill_root)]
    skill_zip = output / ("ty-toy-dev-skill-" + version + ".zip")
    write_zip(skill_zip, skill_files, "", skill_root)
    checksums = "\n".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name for p in [repo_zip, skill_zip]) + "\n"
    (output / "SHA256SUMS.txt").write_text(checksums, encoding="utf-8")
    report = {"version": version, "repository_files": len(files), "skill_files": len(skill_files),
              "archives": [repo_zip.name, skill_zip.name], "uploaded": False}
    (output / "build-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "work" / "releases")
    args = parser.parse_args(argv)
    print(json.dumps(build(args.out), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
