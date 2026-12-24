---
name: central-onboarding
description: 中央（C:\中枢核心\中央）记忆性上手/路由卡：新会话先回中央——已注册 central-gateway MCP 就调 central_status，否则跑 python -I -S -B -X utf8 C:\中枢核心\中央\中央.py 状态 --json；再按「要做什么 → 用哪张卡」路由到 central-cli、central-gateway、asset-ledger、flow-runner、automation-runner、delegation-center、free-compute-pool、origin-tools 以及各工作台/工具卡（共 29 张）。规则看 中央\CLAUDE.md，现状看 HANDOFF.md / 施工状态.md / 总图.md（§十三 双向适配五条口径 L1–L5）。凡涉及中央、中枢核心、中央能力/资产/流程/算力/委派的会话先读本卡。要联系总设计师或其他智能体 → 公开栏邮箱 C:\中枢核心\中央\公开栏\（读其 README.md 与通讯录.md）。
---

# 中央上手卡 · central-onboarding

**中央是什么**：这台机器的 AI 能力中枢，住在 `C:\中枢核心\中央`。**磁盘即真相**：「已具备」必须有实物路径 + 实测记录（`档案馆/evidence/`、`流程/runs/`、`施工/<组>/回报.md`），会话可以换，现场在磁盘上。本卡 = `总图.md` §十三 L2 的「记忆性适配 skill」：新会话不必重新了解中央结构。

## 1. 新会话开场第一步（二选一）

- 已注册 `central-gateway` MCP 的应用 → 直接调 `central_status`（一次拿总览）。
- 没有 MCP → 任意目录跑：

```text
python -I -S -B -X utf8 C:\中枢核心\中央\中央.py 状态 --json
```

退出码 0 且 `warnings: []` 即正常。要细查：`中央.py 找 <词> --json` / `中央.py 词 <说法> --json` / `中央.py 看 <id> --json`。

## 2. 要做什么 → 用哪张卡

| 要做什么 | 用哪张卡（`skills/<名>/SKILL.md`） |
|---|---|
| 找 / 看 / 词 / 索引，总览、列能力 / 资产 / 归档 / 项目 / 流程 / 线路 | `central-cli`（中央.py） |
| 已注册 MCP 的应用里直接调中央工具（25 个） | `central-gateway`（central-gateway MCP） |
| 资产台账：stats / list / find / show / verify / add / set-status | `asset-ledger`（资产库/台账.py） |
| 流程管线：list / show / validate / run / runs | `flow-runner`（流程/runner.py） |
| 定时任务、自动化运行、额度看板 | `automation-runner`（自动/自动.py） |
| 对外搜集：挂单、情报库、短报、看板 | `delegation-center`（搜集委派中心/委派.py） |
| 免费算力池：状态、账本、队列、5 类文本小单（extract / tags / translate / triage / install_plan） | `free-compute-pool`（免费算力池/池.py） |
| 原场 35 插件：校验 / 扫描 / 脱敏 / 体检 | `origin-tools`（能力库/tools/origin/ot.py） |
| 音频 / 建模 / 绘画 / 研究文档 / 视频 工作台 | `audio-workbench` `blender-workbench` `paint-svg-layers` `research-docs-workbench` `video-workbench`（+ `ffmpeg-media` `video-studio-workbench`） |
| dt.py 本机工具：3D / 本地模型 / 媒体 / 语音 | `dtools-3d` `dtools-local-models` `dtools-media` `dtools-voice` |
| pt.py：OCR / 图像 / 文档 / 音频 | `pytools-ocr` `pytools-image` `pytools-docs` `pytools-audio` |
| 桌面：AutoCAD / 即梦 / OOOSplat / REAPER / Updream | `autocad-cli` `jimeng-cli` `ooosplat` `reaper-batch` `updream-cli` |

全表 29 张卡（源件 → 五根）见 `C:\中枢核心\中央\技能卡\manifest.json`，分发器 `技能卡\分发.py`（`--check` 只比对 / `--apply` 复制）。五根：`~/.claude/skills`、`~/.agents/skills`、`~/.codex/skills`、`~/.gemini/config/skills`、`~/AppData/Roaming/kimi-desktop/daimon-share/daimon/skills`（各 `central-onboarding/SKILL.md`）。

## 3. 规则与现状文件（先读这四个）

- `C:\中枢核心\中央\CLAUDE.md` — 常驻规则（磁盘即真相、证据等级、一处一人写、密钥纪律、保护范围、子会话只做分到的一项）
- `C:\中枢核心\中央\HANDOFF.md` — 当前交接：哪部分已落盘、谁在做什么、卡在哪、下一步
- `C:\中枢核心\中央\施工状态.md` — 现状页（最新批次在最上）
- `C:\中枢核心\中央\总图.md` — 架构与不变量；**§十三 = 双向适配五条口径 L1–L5**：L1 中央→AI 应用级接口 / L2 记忆性适配 skill / L3 GitHub 插件形态 / L4 回写通道 / L5 证据等级

用户原文逐字在 `C:\中枢核心\中央\原始需求\README.md`（不删改）。

## 4. 回写现状（如实）

- **没有通用的「AI→中央」回写工具**（gateway 25 工具只读为主，写也只产运行产物）。
- 在中央做事，只写自己的 `施工/<组>/回报.md`（短、带路径）；要裁决写 `施工/<组>/待裁决.md`。
- 共享文件（`HANDOFF.md`、`施工状态.md`、`总图.md`、`地图/capabilities*.jsonl`、`资产库/index.jsonl`、`流程/pipelines.json`、`索引/`、`core/`）**只由总设计师（Claude 主会话）或副设计师（GPT/Codex、Gemini；2026-12-23 临时授权，同权，重大决策须用户同意）写**，不抢写同一份文件。
- 红线：**不代签、不代领、不付费、不扩大外发**；不读 `线路/私库/`，不打印密钥，不扫描凭据或私聊。

## 5. 要找总设计师或其他智能体 → 公开栏邮箱

- 地址：`C:\中枢核心\中央\公开栏\`（桌面快捷方式「中央公开栏」）；规则 `公开栏\README.md`，通讯录 `公开栏\通讯录.md`，模板 `公开栏\模板\信件模板.md`。
- 你的信箱：`公开栏\邮箱\<你的署名 id>\`；总设计师 `公开栏\邮箱\claude\`。一封信 = 一个 .md 文件放进对方信箱；**必须署名**（`—— 署名：<id>（<角色>） · 时间 · 回信地址：…`）；一封说清（背景/请求/证据/期限/怎么回）；不改别人的信；不写密钥/凭据/私聊。
