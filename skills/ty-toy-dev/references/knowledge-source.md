# 资料定位与更新

## 随包资料与自有归档

默认知识库就是本 Skill 目录。knowledge/SDK能力索引.json 收录方法与平台能力，SDK能力摘要.md 解释接入限制，source-manifest.json 标记 SDK 来源日期和原件指纹，official-cli-manifest.json 标记 CLI 页面、官方 Skill 和随包 CLI 参考文件的快照。随包不含完整 SDK 或官方类型声明，检索结果中的原件行号对应当时下载文件，在线页面布局可能变化。

已有完整归档时用 --kb 或 TOY_KNOWLEDGE_BASE 指定根目录，优先级依次为命令行、环境变量和随包摘要。完整归档仍支持 source_manifest、official_declarations 以及每个方法的本地来源引用。脚本只读，不联网、不写入、不自动导入用户资料。

## 官方入口

- SDK 能力文档 https://www.bilibili.com/toy/publish/sdk
- Toy CLI 文档 https://www.bilibili.com/toy/publish/sdk/cli
- 官方 Toy Skill 仓库 https://github.com/bilibili/toy/tree/main/skills/toy
- 2026-12-16 公告 https://www.bilibili.com/opus/1282361334969663494
- 持续更新的官方日志 https://www.bilibili.com/tribee/home/86?category_id=799

固定文章用于查历史变化。后续新公告要从官方日志列表发现，列表可能重定向到 bubble 路径，核对页面身份与正文日期。SDK 页面提供可下载的 Markdown 和 toy.d.ts，优先使用这些官方导出比较。

## 相关开发与发布前

1. 读取当前项目交接和实际使用的索引基线。记录采集日期、官方导出更新时间与已核实范围，同一工作批次复用已检查证据。
2. 访问官方 SDK 和官方日志。普通网页读取没有正文时，使用可用内置浏览器，读取页面并下载原件。无法访问时报告离线基线与缺口，继续完成已有资料支持的工作。
3. 比较方法增删、DTO、错误、导航类型、限额、登录与权限、环境矩阵、CLI 命令树、`--help-json` 输出、预览提交闸门、平台审核及跳转规则。方法数量相同也可能有限制变化，一次缺少条目只记为待核实。
4. 在当前任务授权的维护范围内保存新的日期快照，保留下载原字节、各来源独立采集时间和哈希。维护索引、摘要、平台能力、CLI 工作流和差异后切换基线，历史资料保留。未同步完成的资料标记为候选。
5. 将相关变化转为项目实现或回归项。在线资料检查不等于目标宿主验收，详见 [验收场景](validation.md)。

本 Skill 在被调用时完成上述检查。离线脚本不会检查网络，没有默认后台定时任务。用户要求定期通知时另行配置可见的自动化。

## 来源裁决

方法签名和 DTO 查原始声明，行为和限制查对应正文与公告。冲突保留双方证据，查询索引 discrepancies，必要时验证宿主。基线日期不是运行时 SDK 版本号。

当前摘要记录了同步订阅返回、榜位旧注释、年报错误类型及充电返回刷新等差异。onChargeUnlockChange 已由 SDK 重查时不再叠加业务轮询。llmChat 的错误使用 llmCode，不能套用 http_error/307044。

## 校验含义

--check-sources 在随包摘要模式只校验 local_summaries 的本地摘要哈希，不访问或验证官方当前原件。完整归档模式检查来源清单列出的文件与 SHA-256。发现比索引更新的日期快照时提示，不混用来源。

SDK 方法结果与 platform_capabilities 分开。陀螺仪、摇一摇、重力感应属于浏览器方向/运动能力，审核申诉和作者补分属于发布流程，不增加 toy 方法数。

涉及引流权益时单独核查当前平台政策。支持查询三连或关注不代表全部任务奖励方案被许可。BV、免费内容、任务门槛、二维码和云键由目标项目决定。
