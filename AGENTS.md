# AGENTS.md — D:\Agent\deepseek 工作区

本目录是一个私有 git 仓库（远程 `git@github.com:ktons/dsh-im-bot.git`，本地台账 + 私有备份），围绕 DeepSeek Harness（dsh）做本地构建、插件集成与迭代：`dsh/` 为 git submodule 钉在上游 release tag；`plugins/` 下两个插件已收编为**源码快照**（无 `.git`，不再跟进上游，大改直接在本仓提交）。
本文件记录工作区现状与约定；进入子项目工作时遵循其自带的 AGENTS.md（如 `dsh/`、`plugins/DS-Bot/` 内各自的 AGENTS.md）。

## 目录布局与仓库状态（2026-11-23 快照）

| 路径 | 内容 | 仓库 / 远程 | 当前检出 |
|------|------|-------------|----------|
| `dsh/`（submodule） | DeepSeek Harness 主仓（pnpm monorepo） | 上游 `https://github.com/deepseek-ai/deepseek-harness.git`（只读，不 fork） | 分支 `stable` ← tag `dsh-v0.2.2-rc.5`（`9c2670d3`） |
| `plugins/dsh-im/` | IM 接入插件（微信/飞书/TG 等→DSH） | 源码快照，无 git | 上游 xmanrui/dsh-im `v5.10.0`（`c826bfa`），2026-11-23 收编 |
| `plugins/DS-Bot/` | DS-Bot 插件集（`ds-bot` + `link`） | 源码快照，无 git | 上游 Fei2411/DS-Bot `v0.3.10`（`d104d9c`），2026-11-23 收编；**2026-11-25 起本地大改已分歧**（P1 ask_user 退役、P2 IM 层废除，见 `docs/ds-bot-roadmap.md`） |
| `bin/` | 已部署的桌面端产物（绿色版，1.1GB） | 不入库，可由 `deploy-dsh-bin.ps1` 重建 | dsh v0.2.2-rc.5，win-x64，未签名 unpacked（2026-11-23 部署验证） |

插件上游出处与"不再跟上游"的一次性声明见根 `README.md`。

### plugins/DS-Bot 内部

- `ds-bot/` → 插件 `ds-bot` v0.3.10（Bot 团队/群聊/记忆）：`client.js` 为**本地构建产物**（2026-11-25 T5 重建，已不等于上游 tag 产物），只有改源码才需构建，改 `src/client/` 必须重建并同提交入库。安装/升级插件的流程与排障见 skill：**dsh-plugin-install**。
- `link/` → 插件 `ds-bot-link` v0.1.0（版本独立，落后于主插件）。

### 遗留物

- `dsh` 仓库 `stash@{0}`：2559 个已暂存改动（0.2.2-rc.1 时代的 `.agents/notes` 归档整理）。stable 现钉 0.2.2-rc.5（与 stash 同代），如需恢复先评估内容再 `git stash pop`。
- `.downloads/DS-Bot-local-backup-20261123.bundle`：收编重置前旧 DS-Bot 仓的全历史备份（含 `feat/standard-template` @ `ab6b2689`——standard 模板/退役 ask_user 那次提交）。确认不再需要可删。

## 版本兼容注意

- `ds-bot` 0.3.10 README 声明测试基线为 **dsh 0.2.2-rc.1**；工作区 dsh 钉在 **0.2.2-rc.5**（同线更新），满足基线。2026-11-23 桌面端已实测可用（启动、工作区加载、插件页正常）。
- 插件迭代规划见 `docs/ds-bot-roadmap.md`（已裁决：ask_user 全局拆、lane 跟随 agentPreset；"不重定基线"一条已随 0.2.2-rc.5 升级自然消化）。
- `dsh` 本地分支 `dsh-v0.2.1-rc.5` **名不副实**：它指向 master tip（`fcc0ad46`），与同名 tag（`b830ec95`）相差 3434 提交。引用该版本时务必用 `refs/tags/dsh-v0.2.1-rc.5` 消歧。

## 桌面端构建与部署（准则）

- 桌面端为 release 级**未签名 unpacked** 构建；产物经 `deploy-dsh-bin.ps1` 同步进 `bin/`，启动用 `start-dsh.cmd` / `start-dsh.ps1` 或直接双击 `bin\DeepSeek Harness.exe`（应用自包含、不依赖 CWD、单实例锁）。
- 插件迭代（改 `plugins/`）不涉及 bin/ 重打包：link 方式安装的插件改源码（必要时重建 `client.js`）后重启桌面端即生效；只有 dsh 本体升级（dsh-release-bump）才需要重建部署。
- 打包、部署、验证、排障的完整操作见 skill：**dsh-desktop-release**；**升级/换版本后重建前必先清过期编译缓存**（该 skill 第 0 节），否则 tsc 门读旧 `lib` 产物报假错。
- 温启动实测基线：窗口 ~2.1s，工作区可用 ~2.7s。

## 环境事实（排障时先核对这些）

- Node v22.23.3、pnpm 11.28.5（corepack 启用）；VS 18 Community 含 VC++ 工具链（打包预检需要）
- Git Bash 的 GNU tar 对 `D:\` 路径有远程主机误判 bug（System32 的 bsdtar 无此问题）
- 本机代理 `127.0.0.1:7897`（HTTP）；GitHub 直连超时（HTTPS 与 SSH:22 均需代理；SSH 密钥在 **Windows ssh-agent** 里，Git Bash 自带 ssh 连不上 agent——push 用 `git -c "core.sshCommand=C:/Windows/System32/OpenSSH/ssh.exe -o ProxyCommand=C:/PROGRA~1/Git/mingw64/bin/connect.exe\ -S\ 127.0.0.1:7897\ %h\ %p" push`），npmmirror 可用作 npm 源与 electron-builder 二进制源
- 内存 30.6GB；Host bundle 打包需大量 commit 内存，与大内存程序并存时会 OOM（exit 0xC0000409）
- `dsh/apps/desktop/.env.windows`：本地未签名打包配置（git 忽略），勿提交勿删除

### macOS 端（2026-12-07 部署）

- 桌面端为 dmg 安装版 `/Applications/DeepSeek Harness.app`，**v0.2.2-rc.5**（2026-12-07 升级，用户已在其他设备验证）；本机无 `bin/`（win-x64 产物不跨机同步）。app 内有 CLI：`/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin/dsh`（shell 脚本，自带 node/pnpm 调度）——但 **desktop profile 被 Electron 独占管理**，CLI 对它只报错 "managed exclusively by the Electron application"；`--dump-config-schema`（配 `--profile web`）可打印 patch 的 JSON Schema，是查配置字段的权威来源。桌面端模型/插件配置直接改 profile 文件（见下）。
- Harness home = `~/.dsh`，桌面端 profile = `~/.dsh/profiles/desktop`（pnpm 工程，`nodeLinker: hoisted`）；用户数据 `~/.dsh/bot/`（ds-bot）与 `~/.dsh/integrations/dsh-im/`（dsh-im）随重装自动保留。
- 本机 node v26.9.0 / pnpm 12.21.0，但 profile 安装用 **app 自带 runtime**：`~/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/{node,pnpm}`（pnpm 11.28.5，与锁文件版本一致，避免系统 pnpm 12 改锁格式）。
- 两插件已按本地 link 安装：profile `dependencies` 用 **`link:` 协议**指向本仓 `plugins/dsh-im` 与 `plugins/DS-Bot/ds-bot`（真符号链接，改源码重启即生效）；npm ci 用 npmmirror。`ds-bot-link`（可选）本机未装。
- `plugin-operations/operations.jsonl` 只记 GUI 安装/启停操作，**启动激活不写它**；验证激活看运行时痕迹（`~/.dsh/bot/state.lock`、`~/.dsh/integrations/dsh-im/*.sqlite-shm` 的 mtime）。
- 小坑：dsh-im 依赖 `@tencent-connect/qqbot-nodejs` 是 ESM-only exports，CJS `require.resolve` 探测会误报缺失，实际文件在即可。
- 模型路由在 `~/.dsh/profiles/desktop/cordis.patch.yml` 的 `llm-pi-ai` 段（provider `zai-coding-cn`：`glm-5.3-flash`、`glm-5.4`；路由级 **`reasoning: max`** = 该路由上未显式指定强度的请求的兜底，也是 GUI 选择器切模型时随选保存的强度）。patch 层 schema 要点：provider 需声明 **`api: openai-completions`**（compat 键按协议归属校验，缺了会报 "no model on the route speaks a protocol"）；模型条目档位字段是 **`reasoningEfforts`**（level→API 值映射；`thinkingLevelMap` 是加载后内部名，patch 里写了无效）；compat 可用键以 schema 为准（`zaiToolStream` 不是）。ZAI key 在 `~/.dsh/.credentials.yaml` 的 `refs.ZAI_CODING_CN_API_KEY`。
- **默认模型 = `agent-default-model.config`**（`provider`/`model`/`reasoningEffort`），2026-12-08 起 **GLM-5.3-Flash + max**。坑：GUI 每次在选择器选模型都会**整份重写**该 config，保存时不带强度就抹掉 `reasoningEffort`（12-08 一次 GUI 重写后该字段消失，推断即此机制）——靠路由级 `reasoning: max` 让保存值始终带强度。
- **子 agent 默认路由 = 内置 `preset-standard` → `delegation` 组 → `tool-subagent` 的 `agentOptions`**（已钉 `zai-coding-cn/glm-5.3-flash` + `max`）。patch 机制要点：patch 只按 id 索引顶层与 `group: true` 条目，**点改不到 preset 内部的行**（直接写 `id: tool-subagent` 改到的是 base 层那条被禁用的顶层行）；且 config **整体替换、不深合并**——所以 patch 里有一整块 `id: preset-standard` 覆盖，其 `plugins` 逐行取自 app 内 `dsh-web-app/presets/standard.patch.yml`（仅 `tool-subagent` 多 `agentOptions`）。**dsh 升级后必须对照上游重新生成这一块**（脚本：`.agents/scripts/dsh-preset-override.py`），否则 standard preset 停在旧工具清单。未覆盖的 `preset-ptc`/`preset-cordis` 的子 agent、以及 fork 子 agent（`subagent_fork`）跟随父会话路由；`preset-minimal` 无 subagent 工具。GUI"子智能体 → 模型选择"（`subagent-model-selection-settings`）只是**允许清单**（主模型可显式挑哪些路由），不是默认值。
- 改完 patch 的校验手段：desktop profile 无法用 CLI dump，用 `dsh --profile web --patch <该 patch 文件> --dump-config` 做合成校验（web 与 desktop 共用 `dsh-base`+`dsh-web-app` 两层，preset 行相同；`entry "soul-md" not found` 告警属预期，ds-bot bundle 不在 web profile）。查插件实现：app 包是普通 asar，`app.asar` 内 `dsh/node_modules/@deepseek-ai/<pkg>/{src,README.zh.md}` 与 `dsh/docs/`（含 `config-catalog.zh.md`）可用 `.agents/scripts/asar-extract.py` 只读解出来看。

## 迭代约定

1. dsh 以 **release tag 为基线**：`stable` 从 tag 创建；升级 = fetch 新 tag → `git switch -C stable refs/tags/<新tag>` → 超仓 `git add dsh` 更新 gitlink → 超仓提交推送。**gitlink 只能指向上游可达的提交**——确需本地修补 dsh 时（如打包门禁修复），在 `stable` 上本地提交并在此记录 hash，gitlink 仍钉在上游 tag 提交。插件为源码快照，没有"跟上游升级"概念，大改直接在本仓提交。
2. dsh 升级流程见 skill：**dsh-release-bump**；桌面端构建/部署/排障见 skill：**dsh-desktop-release**；插件安装见 skill：**dsh-plugin-install**；dsh-im 飞书过程卡视觉迭代/离线预览见 skill：**dsh-im-card-preview**（均位于工作区 `.agents/skills/`，跨 agent 通用）。
3. 完成一次状态变更（换版本、重打包、迁移目录）后，**更新本文件的快照表**，保持记录新鲜。
4. **Git 纪律**：每产生一段稳定内容（文档、脚本、skill、可用的新流程）就 `git commit`；**push 必须等用户明确号令，未经指令不得自行 push**（远程 `ktons/dsh-im-bot`，私有仓）。`bin/`、`.downloads/` 已 ignore 不入库。
5. 各插件安装进桌面端走 GUI（设置 → 插件）或 `dsh plugin --profile desktop add`；桌面端 profile 位于标准 Harness home 的 `profiles/desktop`（开发模式 dev:desktop 则在 `apps/desktop/.desktop-build/development/home`，两者隔离）。
