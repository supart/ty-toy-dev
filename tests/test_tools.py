"""Portable public-package behavior, with synthetic archives and temporary installs."""
import contextlib
from copy import deepcopy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/ty-toy-dev"
SCRIPT = SKILL / "scripts/lookup_sdk.py"
VERIFY_SCRIPT = SKILL / "scripts/verify_toy_package.py"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


LOOKUP = module(SCRIPT, "toy_lookup_test")
INSTALL = module(ROOT / "tools/install.py", "toy_install_test")
BUILD = module(ROOT / "tools/build_release.py", "toy_build_test")
CHECK = module(ROOT / "tools/check_repo.py", "toy_check_test")
VERIFY = module(VERIFY_SCRIPT, "toy_package_verify_test")


def command(*args, script=SCRIPT, cwd=None, env=None):
    values = os.environ.copy()
    values.pop("TOY_KNOWLEDGE_BASE", None)
    values["PYTHONUTF8"] = "1"
    if env:
        values.update({key: str(value) for key, value in env.items()})
    return subprocess.run([sys.executable, "-X", "utf8", str(script), *map(str, args)],
                          cwd=cwd, env=values, capture_output=True, text=True,
                          encoding="utf-8", timeout=30)


def query(*args, **kwargs):
    result = command(*args, "--json", **kwargs)
    return result.returncode, json.loads(result.stdout)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def summary_copy(parent):
    return Path(shutil.copytree(SKILL, Path(parent) / "relocated-skill",
                               ignore=shutil.ignore_patterns("__pycache__", "*.pyc")))


def archive_fixture(parent):
    """All original bytes in this fixture are handwritten test text."""
    root = Path(parent) / "archive"
    knowledge = root / "knowledge"
    snapshot = root / "sources/2026-12-19"
    snapshot.mkdir(parents=True)
    knowledge.mkdir()
    (knowledge / "manual.md").write_text("Synthetic manual\n", encoding="utf-8")
    for filename in ("sdk.md", "types.txt", "announcement.txt"):
        (snapshot / filename).write_text("Synthetic fixture " + filename + "\n", encoding="utf-8")
    sources = [{"id": name, "path": filename,
                "sha256": hashlib.sha256((snapshot / filename).read_bytes()).hexdigest()}
               for name, filename in (("sdk-markdown", "sdk.md"),
                                      ("sdk-types", "types.txt"), ("announcement", "announcement.txt"))]
    write(snapshot / "manifest.json", {"baseline_date": "2026-12-19", "sources": sources})
    index = read(SKILL / "knowledge/SDK能力索引.json")
    item = deepcopy(index["capabilities"][0])
    item["source"] = {"markdown": "../sources/2026-12-19/sdk.md", "markdown_line": 1,
                      "declarations": "../sources/2026-12-19/types.txt", "declaration_line": 1}
    platform = deepcopy(index["platform_capabilities"][0])
    platform["source"] = {"announcement": "../sources/2026-12-19/announcement.txt", "announcement_line": 1}
    index.update(source_mode="archive", api_count=1, capabilities=[item],
                 source_manifest="../sources/2026-12-19/manifest.json", manual="manual.md",
                 official_declarations="../sources/2026-12-19/types.txt", platform_capabilities=[platform])
    write(knowledge / "SDK能力索引.json", index)
    return root


class LookupTests(unittest.TestCase):
    def test_overview_and_counts(self):
        code, data = query()
        self.assertEqual(code, 0)
        self.assertEqual(data["mode"], "overview")
        self.assertEqual(data["metadata"]["api_count"], 43)
        self.assertEqual(data["metadata"]["platform_capability_count"], 5)
        self.assertEqual(data["metadata"]["source_mode"], "summary")
        self.assertEqual(data["metadata"]["integrity_scope"], "bundled_summaries")

    def test_exact_method_and_official_reference(self):
        code, data = query("getUserProfile")
        self.assertEqual(code, 0)
        self.assertEqual([i["name"] for i in data["capabilities"]], ["getUserProfile"])
        self.assertEqual(data["capabilities"][0]["source"]["markdown"],
                         "https://www.bilibili.com/toy/publish/sdk")
        self.assertNotIn("minimal_example", data["capabilities"][0])

    def test_three_actions(self):
        code, data = query("三连")
        self.assertEqual(code, 0)
        self.assertEqual(data["capabilities"][0]["name"], "getVideoUserActions")

    def test_sensor_aliases_and_backend_workflows(self):
        for topic, name, kind in (("陀螺仪", "direction-motion-sensors", "browser_api"),
                                  ("摇一摇", "direction-motion-sensors", "browser_api"),
                                  ("审核申诉", "review-appeals", "publishing_workflow"),
                                  ("作者补分", "author-score-backfill", "publishing_workflow")):
            with self.subTest(topic=topic):
                code, data = query(topic)
                self.assertEqual(code, 0)
                self.assertEqual(data["platform_capabilities"][0]["name"], name)
                self.assertEqual(data["platform_capabilities"][0]["kind"], kind)
                self.assertNotIn(name, [i["name"] for i in data["capabilities"]])

    def test_ai_navigation_and_list(self):
        self.assertEqual(query("大模型")[1]["capabilities"][0]["name"], "llmChat")
        self.assertEqual(query("收藏集")[1]["capabilities"][0]["name"], "navigate")
        _, data = query("--list")
        self.assertEqual(len(data["capabilities"]), 43)
        self.assertEqual(len(data["platform_capabilities"]), 5)

    def test_limit_and_unknown(self):
        self.assertEqual(len(query("三连", "--limit", "1")[1]["capabilities"]), 1)
        code, data = query("no-such-method-zzzz")
        self.assertEqual(code, 1)
        self.assertFalse(data["ok"])
        self.assertEqual(command("--limit", "0").returncode, 2)
        self.assertEqual(command("--list", "三连").returncode, 2)

    def test_sources_integrity(self):
        code, data = query("--check-sources")
        self.assertEqual(code, 0)
        self.assertEqual(len(data["integrity"]), 2)
        self.assertTrue(all(i["ok"] for i in data["integrity"]))

    def test_independent_working_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            code, data = query("三连", cwd=temp)
            self.assertEqual(code, 0)
            self.assertEqual(data["metadata"]["knowledge_root"], str(SKILL.resolve()))

    def test_relocated_default_and_explicit_precedence(self):
        with tempfile.TemporaryDirectory() as temp:
            moved = summary_copy(temp)
            relocated_script = moved / "scripts/lookup_sdk.py"
            self.assertEqual(query("--check-sources", script=relocated_script, cwd=temp)[0], 0)
            self.assertEqual(query("--kb", moved, env={"TOY_KNOWLEDGE_BASE": temp})[0], 0)
            self.assertEqual(query(env={"TOY_KNOWLEDGE_BASE": moved})[0], 0)
            code, data = query("--kb", Path(temp) / "missing")
            self.assertEqual(code, 2)
            self.assertIn("error", data)
            self.assertEqual(query(env={"TOY_KNOWLEDGE_BASE": temp})[0], 2)

    def test_read_only_and_offline(self):
        before = {p.relative_to(SKILL): p.read_bytes() for p in SKILL.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts}
        with mock.patch.dict(os.environ, {"TOY_KNOWLEDGE_BASE": str(SKILL)}), \
             mock.patch("socket.create_connection", side_effect=AssertionError("Network access")), \
             mock.patch.object(Path, "write_text", side_effect=AssertionError("File write")), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(LOOKUP.main(["三连", "--check-sources", "--json"]), 0)
        after = {p.relative_to(SKILL): p.read_bytes() for p in SKILL.rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(before, after)


class InvalidKnowledgeTests(unittest.TestCase):
    def mutate(self, which, change, check_sources=False):
        with tempfile.TemporaryDirectory() as temp:
            root = summary_copy(temp)
            path = root / "knowledge" / which
            data = read(path)
            change(data)
            write(path, data)
            args = ["--kb", root]
            if check_sources:
                args.append("--check-sources")
            return query(*args)

    def test_invalid_index_metadata(self):
        for key, value in (("schema_version", "2.0.0"), ("baseline_date", "2026-02-30"),
                           ("api_count", 99), ("source_mode", "unknown"), ("capabilities", []),
                           ("manual", "../../escape.md")):
            with self.subTest(key=key):
                code, data = self.mutate("SDK能力索引.json", lambda d: d.update({key: value}))
                self.assertEqual(code, 2)
                self.assertFalse(data["ok"])

    def test_duplicate_and_mixed_method_sources(self):
        def duplicate(d):
            d["capabilities"][1]["name"] = d["capabilities"][0]["name"]
        def mixed(d):
            d["capabilities"][0]["source"]["markdown_id"] = "sdk-types"
        def bad_line(d):
            d["capabilities"][0]["source"]["declaration_line"] = 0
        for change in (duplicate, mixed, bad_line):
            with self.subTest(change=change.__name__):
                self.assertEqual(self.mutate("SDK能力索引.json", change)[0], 2)

    def test_manifest_role_url_date_and_fingerprints(self):
        changes = (
            lambda d: d.update(baseline_date="2026-12-18"),
            lambda d: d.update(schema_version="1.0.0"),
            lambda d: d["sources"].append(deepcopy(d["sources"][0])),
            lambda d: d["sources"][0].update(url="https://example.invalid/sdk"),
            lambda d: d["sources"][0].update(url="https://www.bilibili.com:444/sdk"),
            lambda d: d["sources"][0].update(original_bytes_bundled=True),
            lambda d: d["sources"][0].update(sha256="invalid"),
            lambda d: d["sources"][0].update(retrieved_at="invalid"),
            lambda d: d["local_summaries"][0].update(path="../../outside"),
            lambda d: d.update(local_summaries=[]),
        )
        for number, change in enumerate(changes):
            with self.subTest(number=number):
                self.assertEqual(self.mutate("source-manifest.json", change)[0], 2)

    def test_platform_source_and_kind(self):
        for key, value in (("kind", "toy_method"), ("source", {"announcement_id": "sdk-types"})):
            with self.subTest(key=key):
                def change(d):
                    d["platform_capabilities"][0][key] = value
                self.assertEqual(self.mutate("SDK能力索引.json", change)[0], 2)

    def test_missing_malformed_and_modified_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = summary_copy(temp)
            manifest = root / "knowledge/source-manifest.json"
            original = manifest.read_bytes()
            manifest.write_text("{", encoding="utf-8")
            self.assertEqual(query("--kb", root)[0], 2)
            manifest.unlink()
            self.assertEqual(query("--kb", root)[0], 2)
            manifest.write_bytes(original)
            manual = root / "knowledge/SDK能力摘要.md"
            manual.write_text(manual.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
            code, data = query("--kb", root, "--check-sources")
            self.assertEqual(code, 2)
            self.assertFalse(data["integrity"][0]["ok"])
            manual.unlink()
            self.assertEqual(query("--kb", root)[0], 2)

    def test_invalid_local_hash(self):
        def change(d):
            d["local_summaries"][0]["sha256"] = "invalid"
        self.assertEqual(self.mutate("source-manifest.json", change, True)[0], 2)


class ArchiveCompatibilityTests(unittest.TestCase):
    def test_archive_and_newer_snapshot_warning(self):
        with tempfile.TemporaryDirectory() as temp:
            root = archive_fixture(temp)
            code, data = query("--kb", root, "isSupport", "--check-sources")
            self.assertEqual(code, 0)
            self.assertEqual(data["metadata"]["source_mode"], "archive")
            self.assertEqual(len(data["integrity"]), 3)
            newer = root / "sources/2026-12-20"
            newer.mkdir()
            write(newer / "manifest.json", {})
            self.assertTrue(any("2026-12-20" in w for w in query("--kb", root)[1]["metadata"]["warnings"]))

    def test_archive_rejects_unlisted_sources_and_escaping(self):
        with tempfile.TemporaryDirectory() as temp:
            root = archive_fixture(temp)
            p = root / "knowledge/SDK能力索引.json"
            original = read(p)
            for source in ("../sources/2026-12-19/unlisted.md", "../../outside.md"):
                data = deepcopy(original)
                data["capabilities"][0]["source"]["markdown"] = source
                write(p, data)
                self.assertEqual(query("--kb", root)[0], 2)


class InstallAndPackageTests(unittest.TestCase):
    def test_install_refusal_and_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            destination, backup = INSTALL.install(Path(temp) / "skills")
            self.assertIsNone(backup)
            marker = destination / "local-note.txt"
            marker.write_text("preserve me", encoding="utf-8")
            with self.assertRaises(ValueError):
                INSTALL.install(destination.parent)
            destination, backup = INSTALL.install(destination.parent, replace=True)
            self.assertEqual((backup / "local-note.txt").read_text(encoding="utf-8"), "preserve me")
            self.assertFalse((destination / "local-note.txt").exists())
            self.assertEqual(query("--check-sources", script=destination / "scripts/lookup_sdk.py")[0], 0)

    def test_default_install_respects_codex_home(self):
        with tempfile.TemporaryDirectory() as temp:
            result = command(script=ROOT / "tools/install.py", env={"CODEX_HOME": temp})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(temp) / "skills/ty-toy-dev/SKILL.md").is_file())

    def test_failed_replacement_restores_existing_install(self):
        with tempfile.TemporaryDirectory() as temp:
            destination, _ = INSTALL.install(Path(temp) / "skills")
            marker = destination / "local-note.txt"
            marker.write_text("keep", encoding="utf-8")
            rename = Path.rename
            def fail_staged(path, target):
                if path.parent.name.startswith(".toy-install-"):
                    raise OSError("simulated staged rename failure")
                return rename(path, target)
            with mock.patch.object(Path, "rename", fail_staged):
                with self.assertRaises(OSError):
                    INSTALL.install(destination.parent, replace=True)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_install_refuses_self(self):
        with self.assertRaises(ValueError):
            INSTALL.install(SKILL.parent)

    def test_install_cli_selected_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            result = command("--skills-dir", Path(temp) / "skills", script=ROOT / "tools/install.py")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(temp) / "skills/ty-toy-dev/SKILL.md").is_file())

    def test_repo_checker_and_privacy_patterns(self):
        errors, report = CHECK.check(ROOT)
        self.assertEqual(errors, [])
        self.assertGreater(report["public_files"], 25)
        for sensitive in ("Q" + ":\\" + "private\\project", "ghp_" + "a" * 36):
            self.assertTrue(CHECK.scan_text(sensitive))
        self.assertEqual(CHECK.scan_text("~/skills and official HTTPS links"), [])

    def test_packages_are_reproducible_and_self_contained(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            first, second = temp / "build1", temp / "build2"
            report = BUILD.build(first)
            BUILD.build(second)
            self.assertFalse(report["uploaded"])
            for name in report["archives"]:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
                with zipfile.ZipFile(first / name) as archive:
                    names = archive.namelist()
                    self.assertTrue(all(not p.startswith("/") and ".." not in Path(p).parts for p in names))
                    self.assertTrue(all("__pycache__" not in p and "/work/" not in p and "/records/" not in p
                                        and "PROJECT_CONTEXT.md" not in p for p in names))
                    self.assertIn("ty-toy-dev/LICENSE", names)
                    destination = temp / name.removesuffix(".zip")
                    archive.extractall(destination)
                moved = destination / "ty-toy-dev"
                if "-skill-" not in name:
                    result = command("--skills-dir", destination / "installed", script=moved / "tools/install.py")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    moved = moved / "skills/ty-toy-dev"
                self.assertEqual(query("三连", "--check-sources", script=moved / "scripts/lookup_sdk.py", cwd=temp)[0], 0)
            for line in (first / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
                digest, filename = line.split("  ")
                self.assertEqual(digest, hashlib.sha256((first / filename).read_bytes()).hexdigest())


class ToyPackageVerificationTests(unittest.TestCase):
    @staticmethod
    def make_zip(path, entries):
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, value in entries:
                archive.writestr(name, value)

    def test_valid_root_and_single_directory_packages(self):
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            root_zip = temp / "root.zip"
            self.make_zip(root_zip, [("index.html", "<!doctype html>"), ("assets/app.js", "console.log(1)")])
            root_report = VERIFY.verify(root_zip)
            self.assertTrue(root_report["ok"], root_report)
            self.assertEqual(root_report["root_prefix"], "")
            nested_zip = temp / "nested.zip"
            self.make_zip(nested_zip, [("dist/index.html", "<!doctype html>"), ("dist/app.js", "ok")])
            nested_report = VERIFY.verify(nested_zip)
            self.assertTrue(nested_report["ok"], nested_report)
            self.assertEqual(nested_report["root_prefix"], "dist")

    def test_rejects_release_hazards(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.zip"
            self.make_zip(path, [
                ("index.html", '<main data-dev-test="true"></main>'),
                ("src/main.js", "source"),
                ("../escape.js", "escape"),
                ("app.js.map", "{}"),
                ("run.exe", "bad"),
            ])
            report = VERIFY.verify(path)
            self.assertFalse(report["ok"])
            joined = "\n".join(report["errors"])
            self.assertIn("development or dependency files", joined)
            self.assertIn("parent traversal path", joined)
            self.assertIn("SourceMap", joined)
            self.assertIn("blocked file extensions", joined)
            self.assertIn("release debug markers", joined)

    def test_rejects_missing_index_and_duplicate_names(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.zip"
            self.make_zip(path, [("one.txt", "1"), ("one.txt", "2"), ("other/two.txt", "2")])
            report = VERIFY.verify(path)
            self.assertFalse(report["ok"])
            joined = "\n".join(report["errors"])
            self.assertIn("index.html is missing", joined)
            self.assertIn("duplicate file names", joined)


if __name__ == "__main__":
    unittest.main()
