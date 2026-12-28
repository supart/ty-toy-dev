#!/usr/bin/env python3
"""Read-only Toy SDK lookup. Python 3.10+, standard library only."""

import argparse
from datetime import date, datetime
import hashlib
import json
import os
from pathlib import Path
import sys
from urllib.parse import urlparse


DEFAULT_KB = Path(__file__).resolve().parents[1]
TOPICS = (
    (("三连", "点赞", "投币", "收藏", "视频互动"),
     ("getVideoUserActions", "getAuthorVideos", "navigate")),
    (("作者", "关注", "粉丝"),
     ("getAuthorRelation", "getAuthorProfile", "getAuthorVideos", "getAuthorVideoRange")),
    (("账号", "账户", "登录", "openid", "头像", "昵称", "资料授权"),
     ("getUserProfile", "getIdentityToken", "getCloudStorage")),
    (("身份", "鉴权", "令牌", "后端"),
     ("getIdentityToken", "getUserProfile")),
    (("云档", "云存档", "云存储", "跨设备", "换手机"),
     ("getCloudStorage", "setCloudStorage", "removeCloudStorage")),
    (("共享存档", "跨作品", "跨游戏", "跨toy", "共享云档"),
     ("getSharedStorage", "setSharedStorage", "removeSharedStorage")),
    (("永久奖励", "角色解锁", "永久解锁", "回执", "领奖"),
     ("getUserProfile", "getVideoUserActions", "getCloudStorage", "setCloudStorage")),
    (("榜单", "排名", "排行榜", "成绩", "计分"),
     ("submitScore", "getRankList", "getMyRank", "getRankInfo", "clearScore")),
    (("分享", "海报", "图片", "二维码"),
     ("share", "sharePicture", "saveImageToAlbum", "getQrCode", "saveMediaToAlbum")),
    (("跳转", "导航", "站内"),
     ("navigate", "isSupport")),
    (("安全区", "横屏", "竖屏", "容器", "沉浸"),
     ("getContainerState", "onContainerChange", "setContainerMode", "onPageClose")),
    (("充电", "支付", "付费"),
     ("getChargeUnlock", "openChargePanel", "onChargeUnlockChange")),
    (("站友", "小站"),
     ("getTribeeMembership", "navigate")),
    (("ai对话", "ai 对话", "大模型", "人工智能", "llm"),
     ("llmChat",)),
    (("装扮", "收藏集"),
     ("navigate", "isSupport")),
    (("内容检测", "公开输入", "输入安全"),
     ("checkInputSafety",)),
)


class KnowledgeError(Exception):
    """A local knowledge source is missing or inconsistent."""


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise KnowledgeError(f"无法读取 JSON {path}，{exc}") from exc


def resolve_ref(root, base, value):
    if not isinstance(value, str) or not value:
        raise KnowledgeError(f"资料路径缺失，所在目录 {base}")
    path = (base / value).resolve()
    if not path.is_relative_to(root):
        raise KnowledgeError(f"资料引用超出知识库目录，{path}")
    return path


def load_summary_knowledge(root, index_path, index):
    manifest_path = resolve_ref(root, index_path.parent, index.get("source_manifest"))
    manifest = read_json(manifest_path)
    if (not isinstance(manifest, dict) or manifest.get("source_mode") != "summary"
            or not isinstance(manifest.get("sources"), list)):
        raise KnowledgeError("摘要来源清单结构无效")
    baseline = index.get("baseline_date")
    try:
        date.fromisoformat(baseline)
    except (TypeError, ValueError) as exc:
        raise KnowledgeError("索引 baseline_date 不是有效日期") from exc
    if manifest.get("baseline_date") != baseline:
        raise KnowledgeError("索引与来源清单的基线日期不一致")
    if manifest.get("schema_version") != index.get("schema_version"):
        raise KnowledgeError("摘要与索引的 schema_version 不一致")
    sources = {}
    for entry in manifest["sources"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str):
            raise KnowledgeError("摘要来源缺少有效 id")
        if entry["id"] in sources:
            raise KnowledgeError("摘要来源 id 重复")
        parsed = urlparse(entry.get("url", ""))
        if (parsed.scheme != "https" or parsed.hostname != "www.bilibili.com"
                or parsed.netloc != "www.bilibili.com" or not parsed.path):
            raise KnowledgeError("摘要来源必须为 B站官方 HTTPS 页面")
        if entry.get("original_bytes_bundled") is not False:
            raise KnowledgeError("摘要清单必须明确不含官方原件")
        digest = entry.get("sha256")
        if (not isinstance(digest, str) or len(digest) != 64
                or any(c not in "0123456789abcdefABCDEF" for c in digest)
                or type(entry.get("bytes")) is not int or entry["bytes"] < 1):
            raise KnowledgeError("官方来源缺少有效的历史指纹")
        try:
            datetime.fromisoformat(entry.get("retrieved_at"))
        except (TypeError, ValueError) as exc:
            raise KnowledgeError("官方来源采集时间无效") from exc
        sources[entry["id"]] = entry
    if not {"sdk-markdown", "sdk-types", "announcement"} <= sources.keys():
        raise KnowledgeError("摘要来源缺少 SDK、声明或公告")
    manual = resolve_ref(root, index_path.parent, index.get("manual"))
    local = manifest.get("local_summaries")
    if not isinstance(local, list) or not local:
        raise KnowledgeError("摘要缺少本地文件校验清单")
    local_paths = set()
    for entry in local:
        if not isinstance(entry, dict):
            raise KnowledgeError("本地摘要校验条目无效")
        path = resolve_ref(root, manifest_path.parent, entry.get("path"))
        if path in local_paths:
            raise KnowledgeError("本地摘要路径重复")
        local_paths.add(path)
    if not {index_path.resolve(), manual} <= local_paths or not manual.is_file():
        raise KnowledgeError("本地摘要清单必须包含索引及存在的手册")
    for item in index["capabilities"]:
        refs = item.get("source")
        if not isinstance(refs, dict):
            raise KnowledgeError(f"{item['name']} 缺少摘要来源")
        resolved = dict(refs, source_type="official_online_reference")
        for id_key, url_key, line_key in (("markdown_id", "markdown", "markdown_line"),
                                          ("declarations_id", "declarations", "declaration_line")):
            expected_id = "sdk-markdown" if id_key == "markdown_id" else "sdk-types"
            if refs.get(id_key) != expected_id:
                raise KnowledgeError(f"{item['name']} 的来源 id 无效")
            if type(refs.get(line_key)) is not int or refs[line_key] < 1:
                raise KnowledgeError(f"{item['name']} 的来源行号无效")
            resolved[url_key] = sources[refs[id_key]]["url"]
        item["source"] = resolved
    platforms = index.get("platform_capabilities", [])
    if not isinstance(platforms, list):
        raise KnowledgeError("platform_capabilities 必须为列表")
    names = set()
    for item in platforms:
        if (not isinstance(item, dict) or not isinstance(item.get("name"), str)
                or item["name"] in names
                or item.get("kind") not in ("browser_api", "platform_policy", "publishing_workflow")):
            raise KnowledgeError("平台能力名称或类别无效或重复")
        names.add(item["name"])
        refs = item.get("source")
        if not isinstance(refs, dict) or refs.get("announcement_id") != "announcement":
            raise KnowledgeError(f"{item['name']} 缺少公告来源")
        if type(refs.get("announcement_line")) is not int or refs["announcement_line"] < 1:
            raise KnowledgeError(f"{item['name']} 的公告行号无效")
        url = sources[refs["announcement_id"]]["url"]
        item["source"] = dict(refs, source_type="official_online_reference", announcement=url, url=url)
    metadata = {
        "knowledge_root": str(root), "index_path": str(index_path),
        "baseline_date": baseline, "api_count": len(index["capabilities"]),
        "source_mode": "summary", "source_manifest": str(manifest_path),
        "official_document_url": index.get("official_document_url"),
        "official_announcement_url": index.get("official_announcement_url"),
        "official_updates_url": index.get("official_updates_url"),
        "last_online_verification": index.get("last_online_verification"),
        "document_updated_date": sources["sdk-markdown"].get("source_updated_date"),
        "platform_capability_count": len(platforms), "manual_path": str(manual),
        "declarations_path": sources["sdk-types"]["url"],
        "integrity_scope": "bundled_summaries",
        "warnings": ["本次检索只读随包摘要，没有联网或调用真实 SDK。摘要基线不保证官方此刻未更新。",
                     "来源行号对应当时官方导出；--check-sources 只校验本地摘要，未验证在线原件。"],
    }
    return index, manifest, metadata


def load_knowledge(root):
    index_path = root / "knowledge" / "SDK能力索引.json"
    index = read_json(index_path)
    if not isinstance(index, dict) or not str(index.get("schema_version", "")).startswith("1."):
        raise KnowledgeError(f"不支持的索引结构，{index_path}")
    capabilities = index.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities:
        raise KnowledgeError("索引没有可读取的 capabilities")
    if any(not isinstance(item, dict) or not isinstance(item.get("name"), str)
           for item in capabilities):
        raise KnowledgeError("能力目录包含缺少方法名称的条目")
    if len({item["name"] for item in capabilities}) != len(capabilities):
        raise KnowledgeError("能力目录存在重名方法")
    if index.get("api_count") != len(capabilities):
        raise KnowledgeError("api_count 与实际能力数量不一致")
    if index.get("source_mode") == "summary":
        return load_summary_knowledge(root, index_path, index)
    if index.get("source_mode") not in (None, "archive"):
        raise KnowledgeError("不支持的 source_mode")
    manifest_path = resolve_ref(root, index_path.parent, index.get("source_manifest"))
    manifest = read_json(manifest_path)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list):
        raise KnowledgeError(f"来源 manifest 结构无效，{manifest_path}")
    baseline = index.get("baseline_date")
    try:
        baseline_date = date.fromisoformat(baseline)
    except (TypeError, ValueError) as exc:
        raise KnowledgeError("索引 baseline_date 不是有效日期") from exc
    if manifest.get("baseline_date") != baseline:
        raise KnowledgeError("索引与 source_manifest 的基线日期不一致")
    if not manifest["sources"]:
        raise KnowledgeError("来源清单为空，不能证明资料完整")
    source_paths = set()
    entries = manifest.get("local_summaries", []) if manifest.get("source_mode") == "summary" else manifest["sources"]
    for entry in entries:
        if not isinstance(entry, dict):
            raise KnowledgeError("来源清单含无效条目")
        source_paths.add(resolve_ref(root, manifest_path.parent, entry.get("path")))
    manual = resolve_ref(root, index_path.parent, index.get("manual"))
    declarations = resolve_ref(root, index_path.parent, index.get("official_declarations"))
    for required in (manual, declarations):
        if not required.is_file():
            raise KnowledgeError(f"索引引用的资料不存在，{required}")
    if declarations not in source_paths:
        raise KnowledgeError("official_declarations 未包含在当前来源清单")
    for item in capabilities:
        refs = item.get("source")
        if not isinstance(refs, dict):
            raise KnowledgeError(f"{item['name']} 缺少来源引用")
        for key in ("markdown", "declarations"):
            source_path = resolve_ref(root, index_path.parent, refs.get(key))
            if source_path not in source_paths:
                raise KnowledgeError(f"{item['name']} 的 {key} 不属于当前来源清单")
            if not source_path.is_file():
                raise KnowledgeError(f"{item['name']} 的来源不存在，{source_path}")
    platform_capabilities = index.get("platform_capabilities", [])
    if not isinstance(platform_capabilities, list):
        raise KnowledgeError("platform_capabilities 必须为列表")
    platform_names = set()
    for item in platform_capabilities:
        if (not isinstance(item, dict) or not isinstance(item.get("name"), str)
                or item["name"] in platform_names
                or item.get("kind") not in ("browser_api", "platform_policy", "publishing_workflow")):
            raise KnowledgeError("平台能力条目缺少有效名称或类别，或存在重名")
        platform_names.add(item["name"])
        refs = item.get("source")
        if not isinstance(refs, dict):
            raise KnowledgeError(f"{item['name']} 缺少公告来源")
        path = resolve_ref(root, index_path.parent, refs.get("announcement"))
        if path not in source_paths:
            raise KnowledgeError(f"{item['name']} 的公告不属于当前来源清单")
        if not path.is_file():
            raise KnowledgeError(f"{item['name']} 的公告来源不存在，{path}")
    warnings = ["本次检索只读本地归档，没有联网，也没有调用真实宿主 SDK。历史在线核查不能保证此刻未发生变化。"]
    newer = []
    for candidate in (root / "sources").glob("*/manifest.json"):
        try:
            snapshot_date = date.fromisoformat(candidate.parent.name)
        except ValueError:
            continue
        if snapshot_date > baseline_date:
            newer.append(candidate.parent.name)
    if newer:
        warnings.append("发现较新快照 " + "、".join(sorted(newer))
                        + "，当前索引可能滞后，请同步核对，未自动混用新旧资料。")
    metadata = {
        "knowledge_root": str(root),
        "source_mode": "archive",
        "integrity_scope": "archived_originals",
        "index_path": str(index_path),
        "baseline_date": baseline,
        "api_count": len(capabilities),
        "source_manifest": str(manifest_path),
        "official_document_url": index.get("official_document_url"),
        "official_announcement_url": index.get("official_announcement_url"),
        "official_updates_url": index.get("official_updates_url"),
        "last_online_verification": index.get("last_online_verification"),
        "document_updated_date": next((entry.get("source_updated_date") for entry in manifest["sources"]
                                       if entry.get("id") == "sdk-markdown"), None),
        "platform_capability_count": len(platform_capabilities),
        "manual_path": str(manual),
        "declarations_path": str(declarations),
        "warnings": warnings,
    }
    return index, manifest, metadata


def select_capabilities(capabilities, query, limit):
    folded = query.casefold()
    tokens = folded.split()
    aliases = {}
    for keywords, names in TOPICS:
        if any(keyword in folded for keyword in keywords):
            for priority, name in enumerate(names):
                aliases[name] = max(aliases.get(name, 0), 80 - priority)
    ranked = []
    for position, item in enumerate(capabilities):
        name = item["name"]
        if name.casefold() == folded:
            return [item], 1
        core = " ".join(str(item.get(key, "")) for key in
                        ("name", "title", "category", "signature")).casefold()
        body = " ".join(str(item.get(key, "")) for key in
                        ("parameters", "limits", "login", "user_confirmation", "fallback")).casefold()
        score = aliases.get(name, 0)
        for token in tokens:
            if token in core:
                score += 30
            elif token in body:
                score += 5
        if score:
            ranked.append((-score, position, item))
    ranked.sort(key=lambda entry: (entry[0], entry[1]))
    return [entry[2] for entry in ranked[:limit]], len(ranked)


def select_platform_capabilities(items, query, limit):
    folded = query.casefold()
    tokens = folded.split()
    ranked = []
    for position, item in enumerate(items):
        labels = [str(item.get(key, "")) for key in ("name", "title", "kind", "description")]
        aliases = item.get("aliases", [])
        if isinstance(aliases, list):
            labels.extend(str(alias) for alias in aliases)
        body = " ".join(labels).casefold()
        score = sum(10 for token in tokens if token in body)
        score += 50 if folded in [label.casefold() for label in labels] else 0
        if score:
            ranked.append((-score, position, item))
    ranked.sort(key=lambda entry: (entry[0], entry[1]))
    return [entry[2] for entry in ranked[:limit]], len(ranked)


def with_platform_sources(root, index_path, item, rules):
    result = dict(item)
    result["source"] = dict(item["source"])
    if item["source"].get("source_type") != "official_online_reference":
        result["source"]["announcement"] = str(resolve_ref(
            root, index_path.parent, item["source"]["announcement"]))
    if item.get("platform_rules_key") in rules:
        result["platform_rule"] = rules[item["platform_rules_key"]]
    return result


def with_sources(root, index_path, capability):
    result = {key: value for key, value in capability.items()
              if key not in ("minimal_example", "example_origin")}
    refs = capability.get("source")
    if not isinstance(refs, dict):
        raise KnowledgeError(f"{capability['name']} 缺少来源引用")
    result["source"] = dict(refs)
    if refs.get("source_type") == "official_online_reference":
        return result
    for key in ("markdown", "declarations"):
        path = resolve_ref(root, index_path.parent, refs.get(key))
        if not path.is_file():
            raise KnowledgeError(f"{capability['name']} 的来源不存在，{path}")
        result["source"][key] = str(path)
    return result


def check_sources(root, manifest, manifest_path):
    reports = []
    entries = manifest.get("local_summaries", []) if manifest.get("source_mode") == "summary" else manifest["sources"]
    for entry in entries:
        if not isinstance(entry, dict):
            raise KnowledgeError("来源清单含无效条目")
        path = resolve_ref(root, manifest_path.parent, entry.get("path"))
        expected = entry.get("sha256")
        if (not isinstance(expected, str) or len(expected) != 64
                or any(char not in "0123456789abcdefABCDEF" for char in expected)):
            raise KnowledgeError(f"来源缺少有效 SHA-256，{path}")
        try:
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            reports.append({"path": str(path), "ok": actual == expected.lower(),
                            "expected_sha256": expected, "actual_sha256": actual})
        except OSError as exc:
            reports.append({"path": str(path), "ok": False, "error": str(exc)})
    if not reports:
        raise KnowledgeError("来源清单为空，不能证明资料完整")
    return reports


def render_text(result):
    if "error" in result:
        print(result["error"])
        return
    metadata = result["metadata"]
    print(f"知识库 {metadata['knowledge_root']}")
    print(f"归档基线 {metadata['baseline_date']}，共 {metadata['api_count']} 项 API")
    print(f"来源清单 {metadata['source_manifest']}")
    print(f"资料模式 {metadata.get('source_mode', 'archive')}，校验范围 {metadata.get('integrity_scope', 'archived_originals')}")
    print(f"官方入口 {metadata.get('official_document_url', '')}")
    if metadata.get("document_updated_date"):
        print(f"官方导出标注更新于 {metadata['document_updated_date']}")
    if metadata.get("official_updates_url"):
        print(f"官方日志 {metadata['official_updates_url']}")
    if metadata.get("last_online_verification"):
        print(f"历史在线核查 {metadata['last_online_verification'].get('checked_at', '未记录')}")
    for warning in metadata["warnings"]:
        print(f"提示 {warning}")
    if "integrity" in result:
        for entry in result["integrity"]:
            print(f"{'校验通过' if entry['ok'] else '校验失败'} {entry['path']}")
    if result["mode"] == "list":
        for item in result["capabilities"]:
            print(f"{item['name']}  {item.get('title', '')}  {item.get('category', '')}")
        for item in result.get("platform_capabilities", []):
            print(f"{item['name']}  {item.get('title', '')}  {item.get('kind', '')}")
    elif result["mode"] == "query":
        print(f"匹配 {result['total_matches']} 项，显示 {len(result['capabilities'])} 项")
        print(f"另匹配 {result.get('platform_total_matches', 0)} 项公告与平台能力")
        if not result["capabilities"] and not result.get("platform_capabilities"):
            print("没有匹配。尝试方法名、三连、账号、榜单、传感器或审核申诉。")
        for item in result["capabilities"]:
            print(f"\n{item['name']} · {item.get('title', '')}")
            for key, label in (("signature", "签名"), ("login", "登录"),
                               ("user_confirmation", "资料确认"), ("user_gesture", "用户手势"),
                               ("parameters", "参数"), ("limits", "限制"), ("fallback", "降级")):
                print(f"{label} {item.get(key, '索引未声明')}")
            for key, label in (("environment", "环境"), ("return", "返回"), ("failure", "失败")):
                print(f"{label} {json.dumps(item.get(key), ensure_ascii=False)}")
            source = item["source"]
            print(f"原文 {source['markdown']}:{source.get('markdown_line', '?')}")
            print(f"声明 {source['declarations']}:{source.get('declaration_line', '?')}")
            for discrepancy in result.get("discrepancies", []):
                if discrepancy["id"] in item.get("discrepancy_ids", []):
                    print(f"资料差异 {discrepancy['guidance']}")
        for item in result.get("platform_capabilities", []):
            print(f"\n{item['title']} · {item['kind']}")
            print(item.get("description", ""))
            if "platform_rule" in item:
                print(f"平台规则 {json.dumps(item['platform_rule'], ensure_ascii=False)}")
            source = item["source"]
            print(f"公告 {source['announcement']}:{source.get('announcement_line', '?')}")
            print(f"在线原文 {source.get('url', '')}")
    else:
        print(f"手册 {metadata['manual_path']}")
        print(f"声明 {metadata['declarations_path']}")
        print("查询方法名或主题，使用 --list 查看完整目录，--check-sources 校验本地摘要或归档文件。")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*", help="方法名或中文主题")
    parser.add_argument("--kb", type=Path, help="知识库根目录，覆盖环境变量和默认路径")
    parser.add_argument("--list", action="store_true", help="列出所有方法")
    parser.add_argument("--check-sources", action="store_true", help="校验当前清单中的本地摘要或归档原件，不联网")
    parser.add_argument("--limit", type=int, default=6, help="每类结果最多显示数量，默认 SDK 与平台能力各 6")
    parser.add_argument("--json", action="store_true", help="输出机器可读 JSON")
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error("--limit 必须大于 0")
    if args.list and args.query:
        parser.error("--list 与查询文字不能同时使用")
    root = (args.kb or Path(os.environ.get("TOY_KNOWLEDGE_BASE") or DEFAULT_KB)).expanduser().resolve()
    try:
        index, manifest, metadata = load_knowledge(root)
        query = " ".join(args.query).strip()
        mode = "list" if args.list else "query" if query else "overview"
        selected, total = (index["capabilities"], len(index["capabilities"])) if args.list else (
            select_capabilities(index["capabilities"], query, args.limit) if query else ([], 0))
        capabilities = ([{key: item.get(key) for key in ("name", "title", "category")} for item in selected]
                        if args.list else [with_sources(root, Path(metadata["index_path"]), item)
                                           for item in selected])
        platform_selected, platform_total = (index.get("platform_capabilities", []),
                                             len(index.get("platform_capabilities", []))) if args.list else (
            select_platform_capabilities(index.get("platform_capabilities", []), query, args.limit)
            if query else ([], 0))
        platform_results = [with_platform_sources(root, Path(metadata["index_path"]), item,
                                                index.get("platform_rules", {}))
                            for item in platform_selected]
        ids = {value for item in selected for value in item.get("discrepancy_ids", [])}
        result = {
            "ok": mode != "query" or bool(selected) or bool(platform_selected),
            "mode": mode,
            "query": query,
            "metadata": metadata,
            "total_matches": total,
            "capabilities": capabilities,
            "platform_total_matches": platform_total,
            "platform_capabilities": platform_results,
            "discrepancies": [entry for entry in index.get("discrepancies", [])
                              if entry.get("id") in ids],
            "interpretation_rules": index.get("interpretation_rules", []),
        }
        exit_code = 0 if result["ok"] else 1
        if args.check_sources:
            result["integrity"] = check_sources(root, manifest, Path(metadata["source_manifest"]))
            if not all(entry["ok"] for entry in result["integrity"]):
                result["ok"] = False
                exit_code = 2
    except (KnowledgeError, OSError) as exc:
        result, exit_code = {"ok": False, "error": str(exc)}, 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        render_text(result)
    return exit_code


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
