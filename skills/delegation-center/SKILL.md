---
name: delegation-center
description: 搜集委派中心（delegation-center）的只读查询与新方向入队接口。用户提到 搜集委派中心/委派中心/搜集进度/挂单/子方向/短报/情报库/发现/看板/候选/待查，或要找工具·插件·仓库·素材·教程·工作流复盘·线索，或要给新方向挂单时使用：用 委派.py status --json / board / briefs / find / show / tasks 读状态与结果，用 委派.py order add 给新方向入队。
---

# delegation-center · 搜集委派中心

本机「搜集委派中心」：挂单 → 子方向 → 12 槽位下级 worker（廉价模型池）→ `情报库/intel.jsonl` / `短报/` / `看板.md`。
目录：`C:\中枢核心\中央\搜集委派中心\`；入口：`委派.py`（从任意目录用绝对路径调用即可）。

约定：下文 `$D` = `C:\中枢核心\中央\搜集委派中心\委派.py`，`$PY` = `C:\Program Files\Python311\python.exe`（或 PATH 里的 `python`）。
PowerShell：`& $PY -X utf8 $D status --json`；bash：`"C:/Program Files/Python311/python.exe" -X utf8 "C:/中枢核心/中央/搜集委派中心/委派.py" status --json`。

## 1. 查状态（只读）
- `委派.py status` — 人读：守护进程 / 预算闸 / 队列 / 在跑 worker / 累计 / 最近退避 / 状态文件更新时间。
- `委派.py status --json` — 机读单行 JSON：
  - `ok`, `ts`
  - `daemon`: `{running, pid, pid_file, stale_pid_file, heartbeat_age_s}`
  - `state`: `状态.json` 原样（`heartbeat_at`、`gate{blocked,reasons,total_model_calls,first_round_cap,hour_calls,hour_cap,vision_calls,vision_cap}`、`queue{queued,leased,deferred,done,failed,held}`、`busy[]`、`slots`、`counters`）
  - `counters`: `队列/计数.json`（最新累计：`total_model_calls`、`tasks_done/tasks_failed/tasks_deferred/deferred_events`、`findings_new/findings_dup/briefs`、`searches/fetches`、`by_model/by_line`、`resume_used` 等）
  - `lines`: `队列/线路状态.json`（各模型线 ok/fail 计数、`circuit_until`、`circuit_kind`、`last_error`）
  - `ledger`: 各账本行数 `{orders, tasks, queries, urls, calls, intel, briefs}`
- 解读：`daemon.running=false` 时 `state` 只是最后一次心跳的快照（看 `heartbeat_at` / `heartbeat_age_s`）；`state.gate.blocked=true` 表示预算闸到闸暂停派工（滚动窗口或放行后自动恢复），不是故障。
- 预算详情：`委派.py budget show`（只读）。**不要**执行 `budget set`。

## 2. 看结果（只读）
| 想看什么 | 命令 | 文件 |
|---|---|---|
| 看板：挂单进度、待查/候选、需总设计师取舍、最近短报、线路冷却 | `委派.py board` | `看板.md` |
| 短报（宁缺毋滥，每条约 6 行） | `委派.py briefs --last 10` 或 `--since 2h`（30m / 2h / 1d / ISO 时间） | `短报/最新.md`、`短报/短报.jsonl` |
| 检索发现 | `委派.py find 关键词… [--limit 20] [--domain 绘画] [--status 候选\|待查] [--kind 仓库]` | `情报库/intel.sqlite`（FTS5）、`情报库/intel.jsonl` |
| 看一条发现的全部字段 | `委派.py show F-YYYYMMDD-NNNN` | 同上 |
| 任务队列 | `委派.py tasks [--status queued\|leased\|deferred\|done\|failed] [--order O-…] [--last 20]` | `队列/tasks.jsonl` |
| 挂单列表 / 详情 | `委派.py order list` ｜ `委派.py order show O-…` | `挂单.jsonl`、`挂单.md` |
| 运行证据 / 日志 | — | `运行/<run_id>/run.json`、`运行/<run_id>/任务/<task_id>/`、`日志/中心.jsonl` |
| 逐次模型调用账本 | — | `队列/calls.jsonl`（只含元数据，不含密钥） |

- 发现 id `F-YYYYMMDD-NNNN`；`status` 为 `候选` / `待查`；`evidence.strength` 为 `推荐 / 有演示 / 有源码 / 有实测`；`briefed=true` 表示已发短报；`dup_count` 为被重复推荐次数；`incomplete` 列出缺项。
- 领域仅：`绘画 / 视频 / 建模 / 音频 / 编程 / 其他`；类型仅：`工具 / 插件 / 脚本 / 仓库 / 模型权重 / 素材 / 教程 / 资源表 / 工作流复盘 / 制作分享 / 线索 / 工序需求`。
- 检索短词（<3 字符）或带过滤条件时自动走 LIKE 回退，输出会标注「（FTS 全文）」或「（LIKE 回退）」。

## 3. 给新方向 / 入队新任务（写 `挂单.jsonl`）
挂单 = 一张需求；每张挂单下有若干子方向。守护进程（若在跑）1 秒内自动重读挂单并按 `target_queue` 水位生成任务（日志 `orders_reloaded` / `planned` 事件），**无需重启**。

```powershell
# 新方向（探索单；定向单用 --type directed）
& $PY -X utf8 $D order add --type explore --priority 2 --domain 建模 --title "方向标题" --need "为什么要做/要解决什么" `
  --sub "子方向名|english search terms|github short query|说明" --sub "第二个子方向|en|gh|说明" `
  --kw 关键词1 关键词2 --exclude 排除词 --note "备注"
```
- `--type directed|explore`；`--priority 0–3` 或 `P0–P3`（0 最高；权重：定向 ×3、探索 ×1）；`--domain` 六选一；`--sub` 可重复（`名称|英文检索词|GitHub短词|说明`，子方向 id 自动编号）；`--kw` / `--exclude` 空格分隔；`--id O-…` 可指定挂单号。
- 调整已有挂单：
  - `委派.py order sub add O-… "名称|en|gh|说明"` ｜ `委派.py order sub pause|resume|done O-… <子方向id>`
  - `委派.py order kw add O-… 词…` ｜ `order kw exclude O-… 词…` ｜ `order kw rm-exclude O-… 词…`
  - `委派.py order priority O-… P1` ｜ `order pause|resume|done O-…` ｜ `order note O-… 备注文字…`
- 入队确认：`委派.py tasks --order O-… --last 10`，或 `status --json` 的 `ledger.orders` / `ledger.tasks` 增长；`planned` 事件见 `日志/中心.jsonl`。

## 4. 红线
- 只读命令（`status [--json]`、`board`、`briefs`、`find`、`show`、`tasks`、`order list|show`、`budget show`）随时可调。
- 写操作（`order add` / `sub` / `kw` / `pause` 等）改共享的 `挂单.jsonl`：先确认用户要的方向与参数再用；`order pause|done` 只影响派新任务，不杀在跑任务。
- **不要** `start` / `stop` / 重启守护、**不要** `budget set`、**不要**改 `配置.json`（总设计师/用户的事，除非用户明确要求）。
- 不读 `线路/私库/`，不打印或落盘任何密钥；不手工改 `队列/`、`日志/`、`情报库/` 下的账本与状态文件；不要用 claude/codex CLI 批量跑。
