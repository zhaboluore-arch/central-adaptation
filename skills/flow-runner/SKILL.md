---
name: flow-runner
description: 中央流程运行器 流程/runner.py：list 列 pipelines.json 的全部管线、show 看一条管线定义、validate 静态校验、run 真实执行（workbench/tool/command 步骤，失败即停，产物自动登记台账）、runs 查历史运行（流程/runs/<run_id>/run.json）。机器可读：list --json、runs --json；show/validate/run 默认输出单个 JSON。当用户要“跑管线/看有哪些管线/看某次运行记录/校验管线定义”时使用。
---

# 流程运行器 · flow-runner

- 入口：`C:/中枢核心/中央/流程/runner.py`（仅标准库，Python 3.11；不依赖当前目录）
- 数据：`流程/pipelines.json`（当前 5 条管线）；运行落盘 `流程/runs/<run_id>/run.json` + 每步子目录 `<step_id>/`；产物登记进 `资产库/index.jsonl`
- 用法：`python -X utf8 流程/runner.py [--root DIR] <子命令> ...`（`--root` 在子命令前）
- 机器可读：`list` / `runs` 加 `--json`；`show` / `validate` / `run` 的 stdout **本来就是单个 JSON**（无需 `--json`）
- 退出码：`0` 成功；`1` 某步失败（run）或校验不通过（validate）；`2` 用法/定义错误（`PIPELINE_NOT_FOUND` / `INVALID_PIPELINE` / `BAD_ARGS`）
- 只读：`list` / `show` / `validate` / `runs`；**`run` 会写盘**（新建 `流程/runs/<run_id>/` 并向台账登记产物 `draft`）——只在用户明确要执行时跑
- 不读 `线路/私库/`

## 子命令

| 子命令 | 说明 | 输出（JSON） |
|---|---|---|
| `list [--json]` | 列管线 | 数组，每条 `{id, title, steps[step_id…], params[参数名…]}`（当前 5 条） |
| `show <pipeline_id>` | 看一条管线定义 | 对象 `{id, title, desc, params, register, steps[]}` |
| `validate [pipeline_id]` | 静态检查（exec 类型、脚本/命令/工作台是否存在、引用是否指向前面步骤与已声明参数） | `{ok, pipelines:[{id, ok, errors[], warnings[]}]}`；不通过退出码 1 |
| `runs [--limit N] [--json]` | 列历史运行（新→旧，默认 20 条） | 数组，每条 `{run_id, pipeline, status, started_at, ended_at, stopped_at, steps(数), artifacts(数), run_json}` |
| `run <pipeline_id> [--project <项目id>] [--set k=v ...]` | 真实执行一条管线 | 运行摘要 JSON（同 run.json 结构）；`--set` 可重复并覆盖 params（`v` 先按 JSON 解析）；`--project` 仅在 `档案馆/projects/<项目>/` 已存在时追加一行 `runs.jsonl` |

## 当前 5 条管线（`流程/pipelines.json`）

| id | 是什么 | 真实运行 |
|---|---|---|
| `demo.smoke` | tone → image → mux(ffmpeg) → probe(ffprobe)，4 步 | `流程/runs/20261219-084806-df0a/run.json` ok |
| `demo.failfast` | tone → boom(故意失败) → never(被跳过)，演示失败即停 | `流程/runs/20261219-084831-4ffe/run.json` failed（预期） |
| `demo.asset` | `$asset.<id>.path` 解析资产 → inspect | `流程/runs/20261219-084844-7e69/run.json` ok |
| `demo.audio` | 真实工作台 `audio.ffmpeg-reaper`：fade/probe/trim/convert/waveform，7 步 | `流程/runs/20261219-105901-885d/run.json` ok；故意失败 `20261219-131535-c452` |
| `e2e.rehearsal` | 端到端演练 12 步：`research.docs` → `audio.ffmpeg-reaper` → `modeling.blender` → ffmpeg 合成 → 读回 | `流程/runs/20261219-142430-c430/run.json` ok |

## 常用示例（均已实跑）

```
python -X utf8 流程/runner.py list --json
python -X utf8 流程/runner.py show demo.audio
python -X utf8 流程/runner.py validate
python -X utf8 流程/runner.py validate demo.audio
python -X utf8 流程/runner.py runs --limit 5 --json
python -X utf8 流程/runner.py run demo.audio
python -X utf8 流程/runner.py run demo.audio --set fade_out_s=5   # 故意失败：停在 fade，error.code=TOOL_FAILED
```

## 读 `run.json`（schema `central.run/1`）

- 顶层：`run_id, pipeline, status(ok|failed|running), started_at, ended_at, duration_ms, params, warnings[], steps[], artifacts[], asset_ids[], stopped_at, error{step,code,message,details?}`。
- 失败即停：失败步 `status:"failed"`，后续步 `status:"skipped"` 不执行不产出；`stopped_at` = 失败步 id。
- `artifacts[]` 每条：`step, index, path, rel_path, sha256, kind, size_bytes, asset_id, asset_action(created|exists)`。
- 步骤 `facts` 可被后续步骤引用；常用引用：`$step.<id>.artifacts[0].path`、`$step.<id>.facts.<k>`、`$asset.<id>`、`$param.<k>`、`$out_dir`、`$prev`。

## 加新管线 / 边界

- `流程/pipelines.json` 是共享文件，只由总设计师（主会话）或指定合入者写；其他组把管线定义放 `施工/<组>/` 交主会话合入。完整格式、引用语法、错误码见 `流程/README.md`（§2–§4、§8）。
- 管线引用的工作台必须在 `能力库/workbenches/<域>/<名>/` 落盘（含 `workbench.json`），否则 `validate` 报 `找不到工作台`。
- 也可用统一入口：`python -X utf8 中央.py 流程 list|runs|show <id> --json`（见 `central-cli`）。
- 自测：`python -X utf8 流程/selftest.py`（沙箱 26 项，不碰真实台账与 runs）。
