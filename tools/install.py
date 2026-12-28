#!/usr/bin/env python3
"""Copy the portable skill to a selected skills directory. No network access."""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil
import tempfile

SKILL_NAME = "ty-toy-dev"
SOURCE = Path(__file__).resolve().parents[1] / "skills" / SKILL_NAME


def install(skills_dir, replace=False):
    skills_dir = Path(skills_dir).expanduser().resolve()
    destination = skills_dir / SKILL_NAME
    if destination == SOURCE.resolve() or skills_dir.is_relative_to(SOURCE.resolve()):
        raise ValueError("安装目标不能位于源 Skill 内")
    if destination.is_symlink():
        raise ValueError("安装目标为符号链接，请选择独立目录")
    if destination.exists() and (not destination.is_dir() or not replace):
        raise ValueError("已有同名安装；使用其他目录，或用 --replace 备份后替换")
    if not (SOURCE / "SKILL.md").is_file():
        raise ValueError("源 Skill 不完整")
    skills_dir.mkdir(parents=True, exist_ok=True)
    backup = None
    with tempfile.TemporaryDirectory(prefix=".toy-install-", dir=skills_dir) as temp:
        staged = Path(temp) / SKILL_NAME
        shutil.copytree(SOURCE, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        if destination.exists():
            backups = skills_dir / ".skill-backups"
            backups.mkdir(exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            backup = backups / (SKILL_NAME + "-" + stamp)
            destination.rename(backup)
        try:
            staged.rename(destination)
        except OSError:
            if backup is not None and not destination.exists():
                backup.rename(destination)
            raise
    return destination, backup


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(os.environ["CODEX_HOME"]) / "skills" if os.environ.get("CODEX_HOME") else Path.home() / ".codex" / "skills"
    parser.add_argument("--skills-dir", type=Path, default=default)
    parser.add_argument("--replace", action="store_true", help="备份已有安装后替换")
    args = parser.parse_args(argv)
    try:
        destination, backup = install(args.skills_dir, args.replace)
    except (OSError, ValueError) as error:
        parser.exit(2, str(error) + "\n")
    print("Installed " + str(destination))
    if backup:
        print("Backup " + str(backup))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
