# 官方 Toy CLI 工作流

本文件把 B 站官方 `toy` CLI 接入 `ty-toy-dev`。它负责创作者侧的发布、更新、查询和平台运营；SDK 接入、玩法逻辑、任务奖励与宿主适配仍按本 Skill 的其他参考文档处理。

官方资料：

- CLI 页面：<https://www.bilibili.com/toy/publish/sdk/cli>
- 官方 Toy Skill：<https://github.com/bilibili/toy/tree/main/skills/toy>
- 官方 CLI Skill 的安装命令：`npx -y skills add bilibili/toy --skill toy -g -y`

## 触发边界

以下请求优先走官方 `toy` CLI 工作流：

- 发布、更新、预览、提交审核；
- 查看我的 Toy、访问统计、发布记录和通知；
- 绑定或解绑视频；
- 管理共享存档；
- 创建、查看或撤销 Deploy Token；
- 查看广场、审核沟通信息或升级 CLI。

以下请求继续走 `ty-toy-dev` 的 SDK 工作流：

- 设计或修改 Toy 页面、玩法和任务；
- 接入 SDK、账号、云存档、排行榜、AI 接口或传感器；
- 排查宿主布局、页面运行和项目代码；
- 生成项目构建产物并进行项目专用验收。

如果一个请求同时包含代码修改和发布，先完成 SDK/项目修改，再使用本文件的发布流程。

## 前置检查

1. 读取项目的 `AGENTS.md`、`PROJECT_CONTEXT.md`、构建入口和当前发布记录。
2. 检测 CLI：

   ```powershell
   Get-Command toy -ErrorAction SilentlyContinue
   toy version
   ```

   macOS/Linux 使用 `command -v toy`。

3. CLI 不存在时，只把官方安装命令给用户；安装脚本会从远端下载二进制，拿到用户同意后再执行。安装和升级不能由 Skill 静默完成。
4. 登录或版本不确定时，先运行：

   ```text
   toy --help-json
   toy <command> --help-json
   ```

   不凭记忆构造参数。命令树、位置参数、flag、choices、writes 和风险标记以当前 JSON 为准。
5. AI 调用 CLI 时统一加 `--json`。`toy version`、`toy upgrade` 和 `toy --help-json` 按 CLI 当前输出处理。

## 发布与更新

### 带包体的创建或更新

1. 先运行 `scripts/toy_doctor.py <path> --json`。
2. 有 `ERROR` 时停止，先修复再上传。
3. 只有 `WARN` 时逐条告诉用户，仍可生成预览。
4. 运行不带 `--yes` 的 `toy create <path> --json` 或 `toy update <id> <path> --json`。
5. 读取 `preview_url`，原样交给用户检查。
6. 明确询问是否提交审核。只有用户明确确认后，才用相同参数再次运行并加 `--yes`。
7. 成功后记录 `id`、`status`、`preview_url` 和本次包体校验结果。

`--yes` 是提交审核的闸门，不是普通的“继续执行”参数。用户没有明确确认、确认内容含糊或要求继续修改时，不得添加。

### 只改元信息

不带包体的 `update` 没有 `preview_url`，可能直接提交审核。执行前要先列出将要改变的字段，取得明确确认后再加 `--yes`。

### 创建与更新的判断

用户只说“把这个项目发布到 Toy”时：

1. 先运行 `toy history <path> --json`；
2. 查到记录后，用 `toy mylist --json` 核对对应作品仍属于当前账号；
3. 没有记录时，再查线上列表，不能只凭路径或旧 `toy.yaml` 猜测；
4. 不为修改地址而删除重建，发布后的 slug 应保持不变。

## 其他官方 CLI 能力

具体参数始终以 `--help-json` 为准，不在本 Skill 中复制易漂移的 flag 矩阵。

- 查询：`mylist`、`stats`、`history`、`whoami`、`notify`、`plaza`、`review-info`、`version`；
- 账户：`login`、`logout`；
- 发布：`init`、`create`、`update`、`upgrade`；
- 运营：`video`、`shared-storage`、`token`。

以下操作需要根据当前 `--help-json` 的风险标记确认对象和影响范围：清空本地历史、共享存档授权/撤销/删除、Deploy Token 撤销，以及其他 CLI 标记为高风险的写操作。

## 登录、错误和敏感信息

- 会话失效时执行 `toy login`，登录完成后只重试原命令一次；仍失败就停止并报告脱敏后的错误。
- 账号没有 Toy 权限时，先用 `toy whoami` 核对账号，再让用户处理权限申请；不要循环重试。
- 保留业务错误码和必要原因，隐藏密码、Token、URL 查询参数、片段和无关本机路径。
- Deploy Token 只在创建成功后完整展示一次，并提醒用户立即放入 CI 密钥；之后不复述、不写入文件、日志、提交或记忆。
- CI 使用 Deploy Token 时，说明它会绕过交互式预览，更新会直接进入提交审核流程。

## 官方 Skill 的共存方式

官方 Skill 名称是 `toy`，本 Skill 名称是 `ty-toy-dev`。两者可以共存：

- 官方 `toy` Skill 负责 CLI 命令和创作者操作；
- `ty-toy-dev` 负责 SDK、项目实现、项目专用预检和宿主验收；
- 同一任务同时需要二者时，先按 `ty-toy-dev` 修改并验证项目，再按本文件调用官方 CLI；
- 不要把官方命令矩阵复制进本 Skill；只记录工作流、确认闸门和来源。
