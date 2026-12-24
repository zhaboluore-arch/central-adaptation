# central-adaptation · 中央双向适配插件（多平台打包源）

> 中央（`C:/中枢核心/中央`）的「可发布为 GitHub 仓库」的多平台插件打包源。
> 2026-12-22「双向适配 · L3 GitHub 插件形态」产出：**只做打包 + 离线校验；未推 GitHub，未写入任何用户配置，未 git init / commit。**

## 这个包是什么

一个仓库目录，同时充当五个 AI 应用的原生插件 / 扩展，把中央的双向适配层（记忆性上手卡 + 29 张中央技能卡 + central-gateway MCP + 常驻规则）一次装进去：

| 应用 | 入口文件 | 原生通道 |
|---|---|---|
| Claude Code | `.claude-plugin/marketplace.json` + `.claude-plugin/plugin.json` | `claude plugin marketplace add` → `claude plugin install central-adaptation@central-adaptation` |
| Gemini CLI | `gemini-extension.json` + `GEMINI.md` | `gemini extensions install <本地目录 或 git URL>` |
| Codex | `.agents/plugins/marketplace.json` + `.codex-plugin/plugin.json` | `codex plugin marketplace add` → `codex plugin add central-adaptation@central-adaptation` |
| Grok | `.grok-plugin/marketplace.json`（插件清单沿用 `.claude-plugin/plugin.json`，Grok 文档明确接受 `.claude-plugin/` 等价物） | `grok plugin marketplace add` → `grok plugin install central-adaptation --trust` |
| Antigravity | `plugin.json` + `mcp_config.json` + `rules/AGENTS.md` | 克隆/复制到 `~/.gemini/config/plugins/central-adaptation/`（全局）或 `<workspace>/.agents/plugins/central-adaptation/`（项目级）（注：若本机已通过 `分发.py` + `接入.py` 散装接入，勿与全局插件同时启用以免 29 张技能双载） |

包内容：

- **`skills/<卡名>/SKILL.md` × 29** —— 29 张中央技能卡，逐字节照抄权威源件。清单：`C:/中枢核心/中央/技能卡/manifest.json`（schema `central-skill-distribution/1`，由 onboarding 批次建，2026-12-22/23）。
  - 上手/路由 1 张：`central-onboarding`
  - 中央核心 8 张：`central-gateway`、`central-cli`、`asset-ledger`、`flow-runner`、`automation-runner`、`delegation-center`、`free-compute-pool`、`origin-tools`
  - 工具卡 13 张：`autocad-cli`、`jimeng-cli`、`ooosplat`、`reaper-batch`、`updream-cli`、`dtools-3d`、`dtools-local-models`、`dtools-media`、`dtools-voice`、`pytools-audio`、`pytools-docs`、`pytools-image`、`pytools-ocr`
  - 工作台卡 7 张：`audio-workbench`、`blender-workbench`、`paint-svg-layers`、`research-docs-workbench`、`ffmpeg-media`、`video-workbench`、`video-studio-workbench`（源件在 `D:/video-studio/tools/skills/`，中央之外）
- **`.mcp.json`** —— 只含 1 个 stdio MCP 服务器 `central-gateway`，条目照抄 `中央/.mcp.json` 的同名条目（无 env、无密钥）：
  - `command`: `C:/Program Files/Python311/python.exe`
  - `args`: `["-I","-B","-X","utf8","C:/中枢核心/中央/中央网关/server.py"]`
  - `gemini-extension.json` 的 `mcpServers` 是同一份；Codex 的 `.codex-plugin/plugin.json` 用 `"mcpServers": "./.mcp.json"` 引用；Claude 与 Grok 自动发现根 `.mcp.json`。
  - **未打包**需要私库令牌的服务器（github-mcp-server、firecrawl、chrome-devtools 等均不在包内）。
- **`GEMINI.md`** —— Gemini 扩展上下文文件，`@` 引入 `skills/central-onboarding/SKILL.md`。

## 目录树

```
central-adaptation/
├── .claude-plugin/
│   ├── marketplace.json        # Claude Code 市场清单（plugins[0].source = "./"）
│   └── plugin.json             # Claude Code 插件清单（name/version/description/author/keywords）
├── .codex-plugin/plugin.json   # Codex 插件清单（skills "./skills/" + mcpServers "./.mcp.json" + interface）
├── .agents/plugins/marketplace.json   # Codex 市场清单（source: {local, path: "./"}）
├── .grok-plugin/marketplace.json      # Grok 市场清单（source: {type: local, path: "./"}）
├── .mcp.json                   # central-gateway stdio MCP
├── gemini-extension.json       # Gemini CLI 扩展清单（contextFileName + mcpServers）
├── GEMINI.md
├── plugin.json                 # Antigravity 原生插件清单（name/displayName/version/description/author/suggestedPrompts）
├── mcp_config.json             # Antigravity 插件 MCP 配置（central-gateway stdio，central_status eager）
├── rules/AGENTS.md             # Antigravity 插件常驻规则（纯 Markdown 无 frontmatter）
├── skills/<29 张卡>/SKILL.md
├── build.py                    # stdlib，幂等重建 skills/ 与各 manifest
└── README.md
```

## 格式依据（本地样例 / 帮助输出，2026-12-23 核实）

- **Claude Code**：`claude plugin --help`、`claude plugin marketplace --help`、`claude plugin validate --help`；本地样例 `资产库/third-party/claude-code/obra__superpowers/repo/.claude-plugin/{marketplace.json,plugin.json}`（已装市场 `~/.claude/plugins/known_marketplaces.json` 指向它）；CLI 内置文档：`.mcp.json` 在插件根默认生效，`skills/<name>/SKILL.md` 自动发现。
- **Gemini CLI**（0.74.1）：`gemini extensions --help`、`gemini extensions validate --help`；样例同上仓库的 `gemini-extension.json` + `GEMINI.md`；CLI bundle 核实：扩展根 `skills/<名>/SKILL.md` 会被 `summarizeSkills(extensionDir)` 识别，`contextFileName` 与 `mcpServers` 读同一 manifest。
- **Codex**（0.178.0）：`~/.codex/.tmp/plugins/.agents/skills/plugin-creator/references/plugin-json-spec.md`（`.codex-plugin/plugin.json` 与 `.agents/plugins/marketplace.json` 字段规范）；官方仓库样例 `~/.codex/.tmp/plugins/.agents/plugins/marketplace.json` 与 `~/.codex/.tmp/bundled-marketplaces/openai-bundled/.../marketplace.json`；`codex plugin --help`、`codex plugin marketplace add --help`；本机 superpowers 仓库的 `.codex-plugin/plugin.json` 与 `.agents/plugins/marketplace.json`（另用 `url: "./"` 写法）。`codex.exe` 字符串核实：source 取值 `local | url | git-subdir | npm`，`local` 路径必须以 `./` 开头且不出 marketplace 根。
- **Grok**（1.0.112）：`~/.grok/docs/user-guide/09-plugins.md`（`.grok-plugin/marketplace.json` 索引、`source: {type: local, path}`、路径 `.`/`./` 表示整仓即插件、接受 `.claude-plugin/` 等价清单、插件根 `.mcp.json` 与 `skills/`）；`grok plugin --help`、`grok plugin validate --help`。
- **Antigravity**（App / Language Server 2.41.3）：内置 `agy-customizations` 与 `plugin` 技能规范——插件根目录含 `plugin.json`（仅使用官方允许顶层字段 `name/displayName/version/description/author/suggestedPrompts`）、`mcp_config.json`（`mcpServers.central-gateway`，`central_status` 设为 `eager: true`）、`rules/AGENTS.md`（纯 Markdown 无 frontmatter，插件启用时常驻注入）与 `skills/<名>/SKILL.md`；经 `LanguageServerService/GetAllPlugins` 实测解析 29 张技能卡 + 1 个 MCP 服务器 + 1 条常驻规则。
- **MCP 条目**：`中央/.mcp.json` 的 `central-gateway`，与 `~/.claude.json`、`~/.gemini/settings.json`、`~/.gemini/config/mcp_config.json`、`~/.grok/config.toml`、`~/.codex/config.toml`、`~/.agents/mcp.json` 中同一条目一致；`中央网关/接入.py` 的 `add` 示例同参数。

## 安装（待用户点头，本次未执行）

```bash
# Claude Code
claude plugin marketplace add C:/中枢核心/中央/插件发布/central-adaptation   # 或 GitHub URL
claude plugin install central-adaptation@central-adaptation

# Gemini CLI（本地路径或 git URL；本地路径会先问是否 trust）
gemini extensions install C:/中枢核心/中央/插件发布/central-adaptation

# Codex
codex plugin marketplace add C:/中枢核心/中央/插件发布/central-adaptation   # 或 owner/repo、git URL
codex plugin add central-adaptation@central-adaptation

# Grok
grok plugin marketplace add C:/中枢核心/中央/插件发布/central-adaptation   # 或 owner/repo、git URL
grok plugin install central-adaptation --trust
```

只读预检：`claude plugin validate <目录>`、`gemini extensions validate <目录>`、`grok plugin validate <目录>`（三者都不改用户配置）。

## 已核实（2026-12-23 实跑；隔离沙盒均未写用户配置）

| 检查 | 命令 | 结果 |
|---|---|---|
| Claude 校验 | `claude plugin validate <目录>` | ✔ Validation passed；识别 29 skills + mcpServers central-gateway stdio |
| Gemini 校验 | `gemini extensions validate <目录>` | successfully validated（rc 0） |
| Grok 校验 | `grok plugin validate <目录>` | Plugin manifest is valid；components: 1 skill dir(s), MCP servers |
| Antigravity 校验 | `LanguageServerService/GetAllPlugins`（隔离工作区 `.agents/plugins/central-adaptation`） | 解析成功（`disabled=false`）：`skillsCount=29`、`rules=[.../rules/AGENTS.md]`、`mcp=[central-adaptation_central-gateway]` |
| Claude 安装 | `CLAUDE_CONFIG_DIR=<临时>` add + install + details | 安装成功、enabled；details：Skills (29)、MCP servers (1) central-gateway |
| Codex 安装 | `CODEX_HOME=<临时>` marketplace add + plugin list --available --json + plugin add | 列出 `central-adaptation@central-adaptation` 1.0.0；add 成功（local source 从本地非 git 目录直接复制，不需 git clone） |
| Gemini 安装 | `HOME/USERPROFILE=<临时>` extensions install --consent | 安装成功 enabled；extensions list：skills 29、mcpServers central-gateway、contextFiles GEMINI.md |
| Grok 安装 | `GROK_HOME=<临时>` marketplace add + install --trust + details | Added marketplace (1 plugin)；Installed 1 plugin；29 张卡技能目录 + MCP servers |
| 构建/一致性 | `python -I -S -B -X utf8 build.py --check` | rc 0：29/29 源件字节一致、8 个 manifest 一致、drift 0 |
| JSON / 路径 / 密钥 | 见 `施工/双向适配-20261222/回报-github插件.md` | 全部 json.loads 通过；引用路径均存在；无密钥/token 命中 |

## 未核实 / 当前限制

- **未写入任何用户配置**：没往 `~/.claude`、`~/.codex/config.toml`、`~/.gemini`、`~/.grok` 加 marketplace 或装插件（要用户同意）；上面「安装」行都在临时隔离目录做的。
- **未推 GitHub、未 git init、未 commit**：中央与仓库都不是 git 仓库，无远端 URL，无 gh CLI。
- **运行时行为未测**：只测到「安装被接受 + 清单解析正确 + skills/MCP 被列出」；新会话加载、MCP 真正连上、技能触发没做运行态验证。
- **可移植性**：MCP 配置写死本机绝对路径（`C:/Program Files/Python311/python.exe`、`C:/中枢核心/中央/中央网关/server.py`）；换机器/换路径要改 `build.py` 里的 `MCP_SERVER_ENTRY` 后重跑（`.mcp.json` 与 `gemini-extension.json` 同步）。技能卡正文里也大量写死 `C:/中枢核心/中央/...` 路径。
- **Claude「plugin directory」提交检查**（`--profile directory`）还差 LICENSE（README 已有；icon 是 warning）。基础 validate 已通过；本包不提交 Anthropic 目录，LICENSE 待用户定。
- **Codex 的 git 要求**：本包 `source: {local, path: "./"}` 在本地非 git 目录被 Codex 接受（隔离实测）；若哪天改用 `url: "./"` 写法或走 GitHub，需是 git 仓库（审计里 superpowers 本地非 git 目录 + url source → git clone exit 128）。
- **其他应用**：Kimi / zcode / opencode / VS Code 等无 GitHub 插件市场，未打包（不在本任务范围）。

## 构建（幂等）

```bash
python -I -S -B -X utf8 C:/中枢核心/中央/插件发布/central-adaptation/build.py          # 重建
python -I -S -B -X utf8 C:/中枢核心/中央/插件发布/central-adaptation/build.py --check  # 只比对，漂移 rc 1
```

- 输入：`../../技能卡/manifest.json`（29 张卡；`--manifest` 可换）。`--check` 不检查 README。
- 新卡加入 `技能卡/manifest.json` 后重跑：`skills/` 与各 manifest 自动更新（描述里的张数随之变）；README 里的「29 张」需手改。
- `skills/` 里清单外的目录/文件会被清掉（重建到与清单一致）。

## 待用户决定

1. **git 仓库放哪 / 是否推 GitHub**（public/private、账号与仓库名），还是先只做本地 git 仓。
2. **是否同意把本 marketplace 加入各应用配置并安装**（claude / codex / gemini / grok 四条命令见上）。
3. **LICENSE 选哪个**（现在没设；Claude 目录提交检查要求 LICENSE 或 plugin.json 的 `license`）。
4. 29 张卡里 `video-studio-workbench` 源件在 `D:/video-studio`（中央之外）——确认它随中央仓一起发布是否合适。

## 若走 GitHub：后续 git 步骤（未执行，需用户授权）

```bash
cd C:/中枢核心/中央/插件发布/central-adaptation
git init
git add .
git commit -m "central-adaptation 1.0.0：29 张中央技能卡 + central-gateway MCP（多平台插件）"
git branch -M main
git remote add origin <GitHub 仓库 URL>
git push -u origin main
```


## 可移植性与 CENTRAL_ROOT（2026-12-24 · grok，林成授权）

- **MCP 启动方式**：`build.py` 生成的 `.mcp.json`、`gemini-extension.json`、`mcp_config.json` 不再写死 `C:/Program Files/Python311/python.exe` 与 `C:/中枢核心/中央/中央网关/server.py`，改为 `command: "python"` + 插件内启动器 `run_gateway.py`（`mcp_config.json` 的 `cwd` 为 `"."`）。
- **`run_gateway.py`** 按以下顺序定位中央根目录，再把 stdio 原样转发给 `<中央根>/中央网关/server.py`：
  1. 环境变量 `CENTRAL_ROOT`
  2. 插件仍放在 `<中央>/插件发布/central-adaptation/` 时，向上两级
  3. 默认 `C:/中枢核心/中央`（存在时）
  找不到时在 stderr 提示设置 `CENTRAL_ROOT`，退出码 2。
- **换机器配置 `CENTRAL_ROOT`**：
  - Windows（当前用户，永久）：`setx CENTRAL_ROOT "D:\\某处\\中央"`，然后重启对应 AI 应用
  - Windows（当前终端）：`$env:CENTRAL_ROOT = "D:/某处/中央"`
  - macOS / Linux：`export CENTRAL_ROOT="$HOME/中央"`
  - 也可在宿主的 MCP 配置里给该服务器加 `"env": {"CENTRAL_ROOT": "..."}`
  - `python` 需在 PATH 中；不在时用 `configure_paths.py --absolute --python <python 全路径>`。
- **相对路径不生效的宿主**：`python -I -S -B -X utf8 configure_paths.py --absolute` 把 3 个 MCP 配置改写为本机绝对路径；`--portable` 改回相对路径；`--check` 只查看。`--absolute` 后 `build.py --check` 会报漂移，提交 git 前先 `--portable`。
- **`portable_core.py`** 同样优先读 `CENTRAL_ROOT`。
- **仍写死的地方（如实说明）**：29 张技能卡是权威源件的逐字节副本，正文里仍有 `C:/中枢核心/中央/...` 路径，其中 `jimeng-cli`、`paint-svg-layers`、`pytools-image`、`research-docs-workbench` 含 `C:/Users/Administrator/...` 示例路径（非密钥）。要去掉需改中央技能卡源件后重跑 `build.py`，本次未改源件。各 manifest 描述文字中的 `C:/中枢核心/中央` 只是说明文字。
- **LICENSE**：MIT（`LICENSE`）。**`.gitignore`**：忽略 `__pycache__/`、`*.pyc`、系统杂项与本地备份。
- 实测（2026-12-24）：插件原位、复制到临时目录 + `CENTRAL_ROOT`、复制到临时目录不设 `CENTRAL_ROOT`（回落默认）三种情况下，经 `run_gateway.py` 发送 MCP `initialize` 均返回 `central-gateway 1.2.0`；`build.py --check` 0 drift。
