---
name: central-gateway
description: 中央网关（central-gateway MCP 服务器，C:/中枢核心/中央/中央网关/server.py，v1.2.0，25 个工具）：把 C:/中枢核心/中央 的能力暴露为 MCP 工具——中央总览/检索/能力表/资产台账、5 个工作台、流程管线、模型线路与 model_ask、委派中心与免费算力池状态、自动化运行器、updream/dtools/pytools/Blender 只读探活。在 Claude Code / Claude Desktop 等已注册 central-gateway MCP 的应用里直接调用这些工具；没有 MCP 时用等价的 中央.py / 各组 CLI。
---

# 中央网关（central-gateway）

入口：`C:/中枢核心/中央/中央网关/server.py`（stdlib only，stdio MCP）。版本 v1.2.0。注册处：`C:/中枢核心/中央/.mcp.json`（server 名 `central-gateway`）。
所有工具返回 **JSON 文本**；只读为默认，写/生成类参数需显式给（见各工具）。

## 25 个工具（速查）

**中央查询（4）**
- `central_status` — 中央总览（能力/工作台/资产/流程/词典/索引/线路），等同 `中央.py 状态 --json`
- `central_search` — 全文检索（索引/map.sqlite），等同 `中央.py 找 <query> --json`
- `central_capability` — 能力表：传 id 看单条；不传列能力（可按 kind/domain/evidence/query 过滤）
- `central_asset` — 资产台账：action=list | find | show | stats

**工作台（2）**
- `workbench_list` — 列 5 个工作台（audio.ffmpeg-reaper / modeling.blender / paint.svg-layers / research.docs / video.otio-ffmpeg）的动作、参数与说明
- `workbench_call` — 调用工作台动作（子进程 `wb.py <action> --args '<json>'`）；长任务（render 等）给更大 timeout

**流程（6）**
- `flow_list` / `flow_show` / `flow_run`（同步，带超时，返回 run_id；可用 set 覆盖参数）/ `flow_status`（传 run_id 读 `流程/runs/<run_id>/run.json`，不传列最近）/ `flow_validate`（静态校验管线定义）/ `asset_verify`（重算资产哈希；传 id 只校验单条秒级，全量 104 条约 6+ 分钟，给足 timeout）

**模型线路（2）**
- `model_lines` — 列线路（名称/状态/类型/默认模型/档位；不读私库）
- `model_ask` — 单轮模型调用（子进程 `线路/mcall.py ask --stdin --json`）；遵循 tiers：批量用 `batch_cheap`，`flagship_reserved` 留给总设计师

**状态快照（2，只读）**
- `delegation_status` — 搜集委派中心状态（`委派.py status --json`）
- `pool_status` — 免费算力池状态（`池.py status --json`），可传 line 只看一条线

**技能与自动化（5）**
- `skills_list` — 列共享技能根里的技能名与说明
- `automation_list` / `automation_status` / `automation_logs`（只读）
- `automation_run` — 立即触发 `自动/jobs.json` 里登记过的 job（同步；不带 force 时遵守计划窗口）

**本机工具（4）**
- `updream_call` — updream.exe（默认只读白名单；写入/生成需 `allow_write=true`）
- `dtools_call` — dt.py（3D/媒体/本地模型）
- `pytools_call` — pt.py（md/ocr/trace/cutout/pdf-tables/web-text/tts/transcribe/fx/info）
- `blender_status` — 只读探测 Blender MCP addon（localhost:9876）；完整 3D 操作用 blender MCP

## 没有 MCP 时的等价入口

```powershell
$py = 'C:\Program Files\Python311\python.exe'
& $py -X utf8 C:\中枢核心\中央\中央.py 状态 --json
& $py -X utf8 C:\中枢核心\中央\流程\runner.py run <pipeline> [--set k=v]
& $py -X utf8 C:\中枢核心\中央\线路\mcall.py ask --line <线路> --model <模型> --stdin --json
```

## 边界

- 网关不读私库；`model_ask` 的密钥只由 `线路/mcall.py` 在调用时读取。任何明文密钥不得进聊天/文档/日志。
- `automation_run` 会真跑 job（可能调模型/免费池）；`flow_run`、`workbench_call` 会写 `流程/runs/` 或 out_dir——属正常产物，但不要对共享状态文件并发写。
- `updream_call` 默认只读；付费/写入/生成需 `allow_write=true` 且须有用户授权。
- 网关自身不改 `地图/capabilities*.jsonl`、`资产库/index.jsonl`、`索引/` 等共享文件。
