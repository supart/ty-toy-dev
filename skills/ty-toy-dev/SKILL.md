---
name: ty-toy-dev
description: 为 B站 Toy 游戏核对官方 SDK、CLI 和平台规则，开发或排查通用任务、账号云档、解锁、榜单分享、传感器、AI 接口、发布适配，以及游戏配音、音效和配乐的整理与接入。用于 Toy 游戏设计、接入、调试、CLI 发布和平台运营，普通 B站视频制作投稿使用对应投稿技能。
---

# B站 Toy 游戏与 CLI 开发助手

版本见 [VERSION](VERSION)，更新记录见 [CHANGELOG.md](CHANGELOG.md)。依据本机 Toy 发布知识库、官方 CLI 工作流和真实项目经验开展工作。先确认项目现状，再查询所需接口。按用户要求完成设计、实现或排查，优先进行最小改动。

## 从资料进入项目

1. 读取目标项目的 `AGENTS.md`、`PROJECT_CONTEXT.md` 和相关入口，确认工作目录、现有修改、运行脚本及用户已经授权的范围。
2. 默认读取本 Skill 的 `knowledge/SDK能力索引.json`、`SDK能力摘要.md` 和 `official-cli-manifest.json`，安装后可独立离线检索。已有完整知识库可通过 `--kb` 或 `TOY_KNOWLEDGE_BASE` 指定，先读其交接。指定路径失效应明确报错，不静默换回随包摘要。
3. 用本 Skill 的 `scripts/lookup_sdk.py` 搜索能力。随包摘要返回官方页面及当时导出的参考行号，完整归档返回原文文件位置。需要完整 DTO 时打开官方页下载原件，不能把摘要当完整 SDK。脚本只读本地文件，使用 Python 3.10 及以上标准库，不调用 SDK 或自动更新知识库。
4. CLI 参考快照由 `knowledge/official-cli-manifest.json` 记录；需要确认随包文件未被改写时运行 `scripts/verify_official_cli_snapshot.py`。
5. 每次开始涉及 SDK 或平台能力的设计、接入、修复任务，以及发布前，按 [资料定位与更新](references/knowledge-source.md) 在线核对官方 SDK、Toy CLI 和小站官方日志。同一工作批次复用已核查的证据，发现新公告、基线差异或准备发布时重新核对。官方固定文章只是历史公告，继续更新要查官方日志列表。网络不可用时明确本地基线和未完成的在线核查，继续完成已有资料支持的工作。
6. 新增、删除、限制变化分开记录。方法、DTO、错误、环境、CLI 命令树与公告平台规则一起检查，不能以 API 数量不变推定规则未变。浏览器传感器和发布后台流程不计入 toy 方法，先查平台能力结果，禁止根据方法未匹配就宣称不支持。

Skill 被调用时执行上述核查，本地检索脚本保持只读离线。它没有后台定时监控，也不会在未运行时自行更新资料。

## 问题闭环

用户报告问题时，先按 [问题闭环与交接](references/problem-solving-and-handoff.md) 复现和定位，再修改代码。

1. 先读取项目上下文、当前差异和已有验证记录；已标记通过的检查不重复运行，除非源码、构建输入、官方资料或运行环境发生变化。
2. 用 Codex 内置浏览器或项目已有测试入口复现，判断问题属于产品规则、SDK 能力、页面状态、宿主布局、构建产物、发布后台还是正式宿主差异。
3. 能从代码、配置、文档或测试确定的事实直接处理；只对任务数量、视频池、权限期限、奖励形式等产品选择提问。不要把可发现的仓库事实变成用户问题。
4. 采用最小改动，保留已有入口和奖励规则；完成后按对应层级验证，记录未验证的 App、真实账号、审核或真机边界。
5. 有意义的批次完成后更新目标项目的 `PROJECT_CONTEXT.md` 和带日期的变更记录，写明分支、提交、包哈希、验证结果和断点。

## Toy 上传默认

用户说“上传 Toy”“更新 Toy”“上架 Toy”时，先判断用户要求的是官方 CLI 还是发布网页：

- 用户提到 `toy`、CLI、命令行、自动发布、CI 或本地路径时，按 [官方 CLI 工作流](references/official-cli-workflow.md) 执行。
- 用户明确要求打开发布网页或填写网页表单时，按 [发布流程](references/publish-workflow.md) 的网页分支执行。
- 未指明时优先使用官方 CLI；CLI 不可用时说明原因，再使用网页流程。

CLI 和网页流程都默认使用“链接访问/仅链接可见”，但 CLI 发布必须先“预览 → 明确确认 → 提交审核”，不能把上传预览直接写成已提交。

- 新 Toy 默认选择“链接访问/仅链接可见”；网页流程提交审核，CLI 流程必须先生成预览并取得明确确认。
- 已有 Toy 如果当前是公开或密码访问，先确认是否要改成仅链接可见；不自动改变原作品可见性。
- 不点击公开发布，除非用户明确授权公开发布。
- 平台显示“已接收”“生成预览链接”或“审核中”只能按页面原文记录，不能写成“审核通过”或“已公开”。
- CLI 发布、更新和审核流程按 [官方 CLI 工作流](references/official-cli-workflow.md) 执行；网页表单按 [发布流程](references/publish-workflow.md) 执行。
- CLI 带包体发布前先用 `scripts/toy_doctor.py` 检查目录、ZIP 或 HTML；项目专用的 ZIP 结构检查再运行 `scripts/verify_toy_package.py`。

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
| Toy CLI 安装、登录、预览、提交、查询和风险确认 | [官方 CLI 工作流](references/official-cli-workflow.md) |
| CLI 安装、升级和登录细节 | [官方 CLI 安装说明](references/official-cli-installation.md) |
| CLI 错误码、提交闸门和恢复方式 | [官方 CLI 错误码](references/official-cli-error-codes.md) |
| Toy 包路径、HTML 体积、资源引用和限流预检 | [官方 CLI 内容清单](references/official-cli-content-checklist.md) |
| 登录、资料授权、OpenID、私有云档、跨 Toy 连通、后端身份 | [账号与云存档](references/account-and-cloud.md) |
| 首页任务、关注、视频三连、累计互动、跳转返回 | [作者互动与任务](references/author-and-tasks.md) |
| 通用任务定义、进度状态、本机领奖、主动云同步、幂等回执 | [通用任务设计](references/task-design-and-progress.md) |
| 角色或道具解锁、永久回执、重复领取、规则迁移 | [奖励与解锁](references/rewards-and-unlocks.md) |
| 成绩、官方榜单、分享、图片、二维码 | [榜单与分享](references/ranking-and-sharing.md) |
| 本地放行、任务验收、宿主安全区、打包保护 | [调试与发布检查](references/debug-and-release.md) |
| Toy 新建、更新、可见性、审核与链接回查 | [发布流程](references/publish-workflow.md) |
| 问题复现、分层验证、交接记录 | [问题闭环与交接](references/problem-solving-and-handoff.md) |
| 复用项目经验、追查已踩过的坑 | [项目经验](references/project-lessons.md) |

## 保持关键边界

- 移动端固定工具栏与弹层统一避开 B 站宿主的顶部交互栏；用共享安全上边距处理所有游戏页面，并按发布预览和实际宿主核验遮挡。
- 区分官方明示规则、接口能力、项目产品约定及尚未验证的推断。支持查询三连不代表任意奖励或强制引流设计已获平台认可。
- 登录、资料授权、Toy OpenID 和后端可信鉴权分别设计。SDK 不提供通用 `login()`，`toyOpenId` 只标识当前 Toy 内的用户。
- 官方能力探测与真实可用性分开验证。设备方向与运动采用浏览器事件和设备权限检查，不能编造 `toy.gyroscope()`。AI 失败按 `error.llmCode` 处理，预览明确不可用。
- API 有直接数据、业务 `status`、同步订阅等返回形式。按具体声明调用，批量结果逐项核对，未知不当作未完成。能力探测成功后仍处理实际失败。
- 导航和授权保留用户手势，SDK 没有替玩家自动关注、投币、点赞或收藏的通用接口。
- 以目标项目配置为准，示例的 BV、作品 ID、作者 MID、角色数量、奖励期限、二维码禁用均不设为通用要求。
- 区分官方 SDK 能力、平台政策、项目产品约定、本地 Mock、Codex 预览和正式 Toy 宿主；本地成功不能代替正式验收。
- 区分官方 CLI 的创作者操作和本 Skill 的 SDK 开发操作；CLI 参数以 `toy --help-json` 为准，不把当前版本的 flag 矩阵写死。
- `toy create` / `toy update` 带包体时必须经过预检、预览和明确确认；只有确认后才能加 `--yes` 提交审核。
- 官方 `toy` Skill 可以独立安装并与本 Skill 共存。本 Skill 只记录 CLI 工作流和边界，不复制官方命令矩阵。

## 交付与验证

按变更选择测试，重点验证账号切换、异步过期、部分响应、重复领取、写入结果不明、限流、CLI 预览提交闸门及调试配置是否进入发布包。参考 [宿主验收场景](references/validation.md) 选择对应验收。

浏览器验证优先使用可用的内置浏览器，并遵循用户选择。只有实际需要真机能力时才说明真机测试边界，不因缺少真机而停下可完成的本地工作。模拟 SDK、localhost、预览、正式 Toy 的结果分别记录。

完成有意义的批次后更新目标项目的 `PROJECT_CONTEXT.md`，详细过程与证据存入日期记录。新增可复用经验时更新对应参考文档，标明来源和验证状态。上传、公开发布、发送内容和真实支付沿用当前会话的授权，不由调用 Skill 自动授权。

## 通用任务能力

凡是“完成行为 → 获得道具、角色、车辆或收藏”的设计，先按 [通用任务设计](references/task-design-and-progress.md) 建模，再接入具体 Toy。任务能力必须把任务定义、进度核验、奖励领取、本机状态、云端同步和界面状态分开，不能把一次 SDK 查询直接当成领奖结果。

默认采用以下产品边界：

1. 基础玩法和任务入口对游客开放；登录只用于需要 B 站身份核验、跨设备恢复或云端保存的部分。
2. 打开任务页、完成任务或点击领取不会自动调用登录专用接口、云存档或站内导航，也不弹出必须跳转的遮挡层。
3. 玩家点击“登录后同步”“验证进度”或同义按钮后，才在该用户手势中执行关系、互动和云存档查询；导航保留在单独的明确点击入口。
4. 领奖先写本机确定状态并展示奖励。云端写入失败、未登录、超时或返回不明时，保留本机奖励并显示“待同步”，不能阻断继续游玩。
5. 本机已领取、云端已同步、任务完成、账号已核验和任务状态未知使用不同字段与文案；错误或未知不能显示为“未完成”。
6. 永久奖励使用稳定的任务 ID、规则版本和奖励 ID，写入后回读确认；重复领取必须幂等，规则改版必须声明旧回执兼容或迁移方式。
