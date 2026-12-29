# 维护资料与版本

本仓库采用随包摘要模式，检索脚本离线只读。维护者更新资料后才产生新基线，不将一次历史核查写成永久的“最新”。

## 官方核查

从 Skill 的 [官方入口](../skills/ty-toy-dev/references/knowledge-source.md) 打开 SDK 和官方日志列表。固定公告用于回溯，发现新公告须读取列表。记录采集时间、原文标注日期和页面 URL。网页缺少正文时可用已授权的浏览器读取官方提供的 Markdown 或声明文件，并在私人归档保留原始字节。

比较新增、移除、限制变化及 DTO、错误、配额和环境表。方法数量相同也可能存在实质变化。浏览器传感器、审核申诉、后台榜单补录分别记录，不添加虚构的 toy 方法。资料冲突写入 discrepancies，不静默覆盖其中一方。

## 摘要模式结构

Skill 内的 knowledge 目录包含以下文件。

| 文件 | 维护内容 |
| --- | --- |
| SDK能力索引.json | schema_version、source_mode、基线、43 项当前方法、平台能力及差异 |
| SDK能力摘要.md | 自行撰写的说明和稳定锚点，不能复制完整官方资料 |
| source-manifest.json | 官方来源 URL、日期与原件指纹，以及本地摘要的校验清单 |

当前支持 v1 索引结构。摘要模式将 source_mode 设为 summary，source_manifest 指向同目录清单，manual 指向摘要。每个方法通过 markdown_id 与 declarations_id 关联 sdk-markdown、sdk-types，通过正整数行号定位当时导出。平台能力通过 announcement_id 关联 announcement。原件未随包提供，清单明确 original_bytes_bundled 为 false。

更新原件指纹须根据实际采集字节计算 SHA-256 和 bytes，保留 retrieved_at，不能从格式化后的文本猜测原件哈希。原件标注日期与本仓库采集日期分别记录。更新索引 api_count、平台列表、摘要及相关测试，再计算本地摘要的 SHA-256，写入 local_summaries。清单本身不纳入自身哈希。

摘要文件哈希只证明文件与清单一致，不是签名或真实性证明。--check-sources 不联网，未持有原件时也不会声称已校验原件。原件历史行号不一定对应网页布局。

## 兼容本地原件归档

外部知识库根目录仍须包含 knowledge/SDK能力索引.json。未设置 source_mode 或设为 archive 时，source_manifest 指向本地来源清单，manual 与 official_declarations 指向存在的文件，每个方法的 source.markdown 与 source.declarations 须出现在清单 sources 中。平台能力的 source.announcement 也须指向清单内原件。路径相对所属 JSON 所在目录，并须留在知识库根目录内。

来源清单记录同一 baseline_date，每项包含 path 和 sha256。脚本不写归档，发现 sources 目录有较新日期快照时会提示当前索引可能滞后。命令行 --kb 优先于 TOY_KNOWLEDGE_BASE，二者均未指定才读取随包摘要。失效的显式路径报错，不回退。

## 发布前维护

同步根目录与 Skill 内 VERSION、LICENSE、NOTICE.md、CHANGELOG.md。运行 README 的全部本地检查，检查两个 ZIP 解压后的独立使用能力。GitHub 工作流的跨平台矩阵只有在远端实际执行后才能记作通过。

PROJECT_CONTEXT.md、日期记录、私人归档和构建产物不进入公开源文件列表。根目录的 .gitignore 及打包白名单共同控制范围，仍须检查 git 状态和最终 ZIP 清单。
