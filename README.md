# B站 Toy 游戏开发助手

[English](README.en.md) · MIT · Python 3.10+

![B站 Toy 游戏开发助手封面](docs/assets/cover.png)

`ty-toy-dev` 是给 Codex 等支持 `SKILL.md` 的助手使用的开发 Skill，帮助独立开发者查找 Toy 官方 SDK、核对平台更新，并把账号、作者互动、任务解锁、云存档和发布经验用于自己的游戏。本项目由社区独立维护，与哔哩哔哩无官方隶属关系。

> 适合把一次 Toy 开发任务从“看到问题”推进到“复现、修复、验证、交接和链接更新”。

项目详情页：[打开中文详情页](docs/index.html)

当前版本为 **0.4.0**。本次对照官方 Toy CLI 和官方 Toy Skill，补齐安装、登录、参数发现、预览审核、统计查询、视频绑定、共享存档和 CI 凭证等创作者工作流，并加入内容预检与官方资料快照校验。本仓库公开的是 Skill、参考文档、工具和中文详情页；Toy 游戏包仍未上传或公开发布。随包 SDK 知识基线为 2026-12-19，CLI 参考基线为 2026-12-30。基线日期不保证官方此刻未更新。

## 能做什么

- 在开始 SDK 开发及发布检查时，引导助手核对官方 SDK 和小站官方日志。
- 按方法名或中文主题离线检索参数摘要、登录授权、环境限制、错误与来源。
- 参考三连核验、返回刷新、账号隔离、跨设备回执、持续权益、榜单和原生分享的经验。
- 按通用任务模型实现游客本机领奖、明确点击后的云同步、幂等回执和旧存档迁移。
- 分别处理 SDK 方法、浏览器方向与运动传感器、平台政策和发布后台流程。
- 将玩法调试与真实任务权限分开，并把任务绑定检查接入项目已有构建流程。
- 按问题闭环复现、分类、最小修复、分层验证和交接，减少重复提问与重复检查。
- 上传或更新 Toy 默认采用“链接访问/仅链接可见”，并保留公开发布授权边界。
- 用只读 ZIP 工具检查入口、CRC、路径、SourceMap、调试标记、受限文件和包哈希。
- 按官方 Toy CLI 处理安装、登录、版本检查、`--help-json` 参数发现、创建、更新、预览和审核提交。
- 查询 CLI 支持的统计、通知、视频绑定、共享存档和 Deploy Token 工作流。
- 用 `toy_doctor.py` 预检 Toy 目录、ZIP、HTML 体积、资源路径、slug、封面和限流风险。
- 区分网页发布和 CLI 发布；CLI 提交必须经过“预检、预览、明确确认、提交审核”。

接口提供状态查询，不等于平台许可任意激励设计。Skill 会要求分别核实能力与政策，也会区分资料核对、本地 Mock 和真实宿主验收。

## 安装

在本仓库根目录运行，无须额外 Python 包。

```powershell
python -X utf8 tools/install.py
```

默认安装到 `~/.codex/skills/ty-toy-dev`。设置了 `CODEX_HOME` 时使用其 `skills` 子目录。已有同名安装会报错，明确使用 `--replace` 才会备份后替换。

```powershell
python -X utf8 tools/install.py --skills-dir "./work/test-skills"
python -X utf8 tools/install.py --replace
```

替换备份保存在目标 skills 目录的 `.skill-backups` 中。安装后新开一个助手会话以重新加载 Skill。其他助手可将 [skills/ty-toy-dev](skills/ty-toy-dev) 整个目录复制到其支持的 Skill 路径。独立 Skill ZIP 解压后也可直接复制 `ty-toy-dev` 文件夹。

## 使用

在支持 Skill 的助手中输入以下请求。

```text
使用 $ty-toy-dev，核对官方最新 SDK 与小站日志，检查我这个 Toy 的账号关联和任务解锁方案，再按项目现状实现。
```

离线脚本可从任意工作目录运行。以下示例从仓库根目录执行。

```powershell
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py 三连
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py getUserProfile --json
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py 陀螺仪
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py 审核申诉
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py --list
python -X utf8 skills/ty-toy-dev/scripts/lookup_sdk.py --check-sources
```

退出码为 `0` 成功、`1` 查询无匹配、`2` 参数或资料错误。`--limit` 分别限制 SDK 和平台能力结果数量，`--list` 显示完整目录。

## 知识来源与更新

官方入口见 [资料定位与更新](skills/ty-toy-dev/references/knowledge-source.md)。随包仅含自行编写的摘要、接口事实索引、官方链接和原件指纹，未包含官方 SDK、完整文档、完整声明文件、公告全文、私人项目源码或游戏素材。第三方权利见 [NOTICE.md](NOTICE.md)。

Skill 被调用时会要求助手在线核对。检索脚本始终离线只读，既不下载新资料，也不后台定时更新。无法联网时须明确已使用的基线和未完成的核查。固定公告保留作历史证据，新的公告从官方日志列表发现。

`--check-sources` 默认只验证随包摘要与清单的 SHA-256 一致，不验证在线原件或 SDK 实际运行。可用 `--kb "本地归档根目录"` 或环境变量 `TOY_KNOWLEDGE_BASE` 连接兼容归档，优先级为命令行、环境变量、随包资料。指定路径失效时明确报错，不会悄悄换用其他资料。归档模式校验清单内的本地原件，仍不证明在线新鲜度。维护方法见 [MAINTAINING.md](docs/MAINTAINING.md)。

发布包只读核验：

```powershell
python -X utf8 skills/ty-toy-dev/scripts/verify_toy_package.py `
  "<path-to-toy.zip>" `
  --json-out "<report.json>"
```

脚本不会解压或修改输入 ZIP；报告包含文件数量、字节数和 SHA-256。发布默认和新建/更新步骤见 [发布流程](skills/ty-toy-dev/references/publish-workflow.md)。

Toy CLI 发布前的内容预检和官方资料快照校验：

```powershell
python -X utf8 skills/ty-toy-dev/scripts/toy_doctor.py `
  "<toy-directory-or-zip>"
python -X utf8 skills/ty-toy-dev/scripts/verify_official_cli_snapshot.py
```

CLI 的安装、命令发现、预览确认和错误恢复见 [官方 CLI 工作流](skills/ty-toy-dev/references/official-cli-workflow.md)。

## 本地验证与打包

```powershell
python -X utf8 -m unittest discover -s tests -v
python -X utf8 tools/check_repo.py
python -X utf8 tools/build_release.py
```

打包生成仓库 ZIP、独立 Skill ZIP、`SHA256SUMS.txt` 和构建报告，默认位于 `work/releases`。检查脚本扫描公开文件的结构、内部链接、来源一致性和常见私人路径及凭据形态，不能保证识别所有敏感内容。

[本地发布准备说明](docs/LOCAL_RELEASE.md) 列出边界与排除项。[贡献指引](CONTRIBUTING.md) 说明如何提交资料变化和验证证据。GitHub 工作流仅执行检查及本地打包，不部署、不上传产物、不创建 release。
