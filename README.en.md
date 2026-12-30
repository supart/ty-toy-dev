# Bilibili Toy Development Assistant

[中文](README.md) · MIT · Python 3.10+

`ty-toy-dev` is a community-maintained Skill for Codex and other assistants that support `SKILL.md`. It helps developers locate official Toy SDK documentation, compare platform updates, and implement account linking, author interaction tasks, unlocks, cloud saves, rankings and sharing. This project is independent of Bilibili.

**Version 0.4.0** aligns the Skill with the official Toy CLI and official Toy Skill. It adds installation, login, `--help-json` discovery, preview and review submission, creator statistics, video binding, shared saves and CI credential workflows, plus content prechecks and an official source snapshot verifier. This repository contains the Skill, reference documents, tools, and Chinese detail page; no Toy game package has been uploaded or publicly released. The bundled SDK baseline was collected on December 19, 2026 and the CLI reference baseline on December 30, 2026. These dates do not establish that the live documentation is unchanged.

## Install

From the repository root, using Python 3.10 or newer and its standard library.

```sh
python -X utf8 tools/install.py
```

The default destination is `~/.codex/skills/ty-toy-dev`, or `$CODEX_HOME/skills/ty-toy-dev` when `CODEX_HOME` is set. Existing installations are refused unless `--replace` is explicit. Replacement first creates a timestamped backup in `.skill-backups` under the selected skills directory.

```sh
python -X utf8 tools/install.py --skills-dir ./work/test-skills
python -X utf8 tools/install.py --replace
```

Start a new assistant session after installing. For another compatible assistant, copy the complete [skills/ty-toy-dev](skills/ty-toy-dev) directory to its supported location. The standalone ZIP contains the same directory and its license.

## Use

```text
Use $ty-toy-dev to check the official SDK and update feed, review my Toy account and unlock design, and implement it using the current project structure.
```

The offline lookup works from any working directory. These examples run from the repository root.

```sh
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py getUserProfile --json
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py 三连
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py 陀螺仪
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py --list
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py --check-sources
```

Exit codes are `0` for success, `1` for no match, and `2` for argument or knowledge errors. `--limit` caps each result category independently. References and knowledge content are primarily in Chinese.

## Sources and updates

Official entry points are listed in [knowledge-source.md](skills/ty-toy-dev/references/knowledge-source.md). The package contains original summaries, factual method metadata, official links and original-source fingerprints. It excludes the official SDK, complete documentation, declaration files, announcement text, private projects and game assets. See [NOTICE.md](NOTICE.md) for third-party rights.

When invoked, the Skill directs the assistant to check the live SDK page and official update feed. The lookup script only reads local files. It performs no network requests, background monitoring or automatic updates. An unavailable live check must be reported with the baseline and remaining uncertainty. A fixed announcement is historical evidence, while new announcements must be discovered through the feed.

In the default summary mode, `--check-sources` verifies bundled summary hashes only. It does not verify live originals or runtime behavior. A compatible local archive can be selected with `--kb PATH` or `TOY_KNOWLEDGE_BASE`. Precedence is command line, environment, bundled knowledge. Invalid explicit locations fail without fallback. Archive mode checks listed local originals, which also does not prove online freshness. See [maintenance](docs/MAINTAINING.md).

Directions and motion sensors are browser capabilities. Appeals and author score backfill are publishing workflows. Their absence from the method list does not establish removal. An interaction query also does not grant permission for every incentive design.

Check a Toy ZIP without extracting or changing it:

```sh
python -X utf8 skills/ty-toy-dev/scripts/verify_toy_package.py \
  "<path-to-toy.zip>" \
  --json-out "<report.json>"
```

The report includes file count, byte size, and SHA-256. See the [publishing workflow](skills/ty-toy-dev/references/publish-workflow.md) for link-only defaults and update steps.

Before a Toy CLI publish, run the content precheck and official snapshot verifier:

```sh
python -X utf8 skills/ty-toy-dev/scripts/toy_doctor.py \
  "<toy-directory-or-zip>"
python -X utf8 skills/ty-toy-dev/scripts/verify_official_cli_snapshot.py
```

See the [official CLI workflow](skills/ty-toy-dev/references/official-cli-workflow.md) for installation, command discovery, preview confirmation and recovery.

## Verify and package locally

```sh
python -X utf8 -m unittest discover -s tests -v
python -X utf8 tools/check_repo.py
python -X utf8 tools/build_release.py
```

The build writes repository and standalone Skill ZIPs, `SHA256SUMS.txt` and a report under `work/releases`. The repository checker covers structure, local links, knowledge integrity and common private-path or credential patterns. It is not an exhaustive secret detector. See [local preparation](docs/LOCAL_RELEASE.md) and [contributing](CONTRIBUTING.md). The GitHub workflow runs checks and builds locally without publishing or uploading artifacts.
