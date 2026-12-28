---
name: ty-toy-dev
description: 为 B站 Toy 游戏核对官方 SDK 和平台规则，开发或排查任务、账号云档、解锁、榜单分享、传感器、AI 接口、发布适配，以及游戏配音、音效和配乐的整理与接入。用于 Toy 游戏设计、接入、调试和发布，普通 B站视频制作投稿使用对应投稿技能。
---

# B站 Toy 游戏开发助手

依据本机 Toy 发布知识库和真实项目经验开展工作。先确认项目现状，再查询所需接口。按用户要求完成设计、实现或排查，优先进行最小改动。

## 从资料进入项目

1. 读取目标项目的 `AGENTS.md`、`PROJECT_CONTEXT.md` 和相关入口，确认工作目录、现有修改、运行脚本及用户已经授权的范围。
2. 默认读取本 Skill 的 `knowledge/SDK能力索引.json` 与 `SDK能力摘要.md`，安装后可独立离线检索。已有完整知识库可通过 `--kb` 或 `TOY_KNOWLEDGE_BASE` 指定，先读其交接。指定路径失效应明确报错，不静默换回随包摘要。
3. 用本 Skill 的 `scripts/lookup_sdk.py` 搜索能力。随包摘要返回官方页面及当时导出的参考行号，完整归档返回原文文件位置。需要完整 DTO 时打开官方页下载原件，不能把摘要当完整 SDK。脚本只读本地文件，使用 Python 3.10 及以上标准库，不调用 SDK 或自动更新知识库。
4. 每次开始涉及 SDK 或平台能力的设计、接入、修复任务，以及发布前，按 [资料定位与更新](references/knowledge-source.md) 在线核对官方 SDK 和小站官方日志。同一工作批次复用已核查的证据，发现新公告、基线差异或准备发布时重新核对。官方固定文章只是历史公告，继续更新要查官方日志列表。网络不可用时明确本地基线和未完成的在线核查，继续完成已有资料支持的工作。
5. 新增、删除、限制变化分开记录。方法、DTO、错误、环境与公告平台规则一起检查，不能以 API 数量不变推定规则未变。浏览器传感器和发布后台流程不计入 toy 方法，先查平台能力结果，禁止根据方法未匹配就宣称不支持。

Skill 被调用时执行上述核查，本地检索脚本保持只读离线。它没有后台定时监控，也不会在未运行时自行更新资料。

## 问题闭环

用户报告问题时，先按 [问题闭环与交接](references/problem-solving-and-handoff.md) 复现和定位，再修改代码。

1. 先读取项目上下文、当前差异和已有验证记录；已标记通过的检查不重复运行，除非源码、构建输入、官方资料或运行环境发生变化。
2. 用 Codex 内置浏览器或项目已有测试入口复现，判断问题属于产品规则、SDK 能力、页面状态、宿主布局、构建产物、发布后台还是正式宿主差异。
3. 能从代码、配置、文档或测试确定的事实直接处理；只对任务数量、视频池、权限期限、奖励形式等产品选择提问。不要把可发现的仓库事实变成用户问题。
4. 采用最小改动，保留已有入口和奖励规则；完成后按对应层级验证，记录未验证的 App、真实账号、审核或真机边界。
5. 有意义的批次完成后更新目标项目的 `PROJECT_CONTEXT.md` 和带日期的变更记录，写明分支、提交、包哈希、验证结果和断点。

## Toy 上传默认

除非用户明确说“只预览”“先别提交”或指定其他可见性，用户说“上传 Toy”“更新 Toy”“上架 Toy”时按以下约定处理：

- 新 Toy 默认选择“链接访问/仅链接可见”，上传后提交审核，不公开发布。
- 已有 Toy 如果当前是公开或密码访问，先确认是否要改成仅链接可见；不自动改变原作品可见性。
- 不点击公开发布，除非用户明确授权公开发布。
- 平台显示“已接收”“生成预览链接”或“审核中”只能按页面原文记录，不能写成“审核通过”或“已公开”。
- 发布、更新和审核流程按 [发布流程](references/publish-workflow.md) 执行；上传前用只读的 `scripts/verify_toy_package.py` 检查 ZIP。

在 PowerShell 中使用脚本。将 `<skill-root>` 换为当前 `SKILL.md` 所在目录。

```powershell
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" 三连
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" getUserProfile --json
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" 跨作品存档
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" 陀螺仪
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" 审核申诉
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" --check-sources
python -X utf8 "<skill-root>/scripts/lookup_sdk.py" --list
```

## 按当前需求读取参考

| 需要处理的内容 | 读取资料 |
| --- | --- |
| 找 SDK、官方更新、传感器与后台流程、文档差异 | [资料定位与更新](references/knowledge-source.md) |
| 登录、资料授权、OpenID、私有云档、跨 Toy 连通、后端身份 | [账号与云存档](references/account-and-cloud.md) |
| 首页任务、关注、视频三连、累计互动、跳转返回 | [作者互动与任务](references/author-and-tasks.md) |
| 角色或道具解锁、永久回执、重复领取、规则迁移 | [奖励与解锁](references/rewards-and-unlocks.md) |
| 成绩、官方榜单、分享、图片、二维码 | [榜单与分享](references/ranking-and-sharing.md) |
| 本地放行、任务验收、宿主安全区、打包保护 | [调试与发布检查](references/debug-and-release.md) |
| Toy 新建、更新、可见性、审核与链接回查 | [发布流程](references/publish-workflow.md) |
| 问题复现、分层验证、交接记录 | [问题闭环与交接](references/problem-solving-and-handoff.md) |
| 复用项目经验、追查已踩过的坑 | [项目经验](references/project-lessons.md) |

## 保持关键边界

- 区分官方明示规则、接口能力、项目产品约定及尚未验证的推断。支持查询三连不代表任意奖励或强制引流设计已获平台认可。
- 登录、资料授权、Toy OpenID 和后端可信鉴权分别设计。SDK 不提供通用 `login()`，`toyOpenId` 只标识当前 Toy 内的用户。
- 官方能力探测与真实可用性分开验证。设备方向与运动采用浏览器事件和设备权限检查，不能编造 `toy.gyroscope()`。AI 失败按 `error.llmCode` 处理，预览明确不可用。
- API 有直接数据、业务 `status`、同步订阅等返回形式。按具体声明调用，批量结果逐项核对，未知不当作未完成。能力探测成功后仍处理实际失败。
- 导航和授权保留用户手势，SDK 没有替玩家自动关注、投币、点赞或收藏的通用接口。
- 以目标项目配置为准，示例的 BV、作品 ID、作者 MID、角色数量、奖励期限、二维码禁用均不设为通用要求。
- 区分官方 SDK 能力、平台政策、项目产品约定、本地 Mock、Codex 预览和正式 Toy 宿主；本地成功不能代替正式验收。

## 交付与验证

按变更选择测试，重点验证账号切换、异步过期、部分响应、重复领取、写入结果不明、限流及调试配置是否进入发布包。参考 [宿主验收场景](references/validation.md) 选择对应验收。

浏览器验证优先使用可用的内置浏览器，并遵循用户选择。只有实际需要真机能力时才说明真机测试边界，不因缺少真机而停下可完成的本地工作。模拟 SDK、localhost、预览、正式 Toy 的结果分别记录。

完成有意义的批次后更新目标项目的 `PROJECT_CONTEXT.md`，详细过程与证据存入日期记录。新增可复用经验时更新对应参考文档，标明来源和验证状态。上传、公开发布、发送内容和真实支付沿用当前会话的授权，不由调用 Skill 自动授权。
