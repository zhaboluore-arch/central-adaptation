---
name: automation-runner
description: 中央自动化运行器（自动/自动.py）：查看/触发本机定时任务（委派中心看门狗、免费算力池每日增产、算力常驻 compute-keeper、额度快照、重置前额度清扫、每日人工提醒），每 10 分钟 tick 一次（Windows 任务计划程序 中央\自动tick 已生效，HKCU Run pythonw 守护兜底）；含额度看板与额度重置日历。当需要看自动化跑了什么、手动触发某个 job、加定时任务、查免费额度余量与重置时刻、看本机算力常驻巡检时使用。
---

# 中央自动化运行器（automation-runner）

入口：`C:/中枢核心/中央/自动/自动.py`（stdlib only）。登记表 `自动/jobs.json`；状态 `自动/状态/`；日志 `自动/日志/`；数据 `自动/数据/`。
调度：每 10 分钟 `tick`。Windows 任务计划程序 `中央\自动tick` 已于 2026-12-22 05:4x 由用户以管理员身份 `自动.py install` 生效（每 10 分钟、只使用交互方式、上次结果 0）；HKCU Run 值 `CentralAutoDaemon`（`pythonw 自动.py daemon`，pid 见 `自动/状态/daemon.pid`、`daemon.json`）仍在跑作兜底；tick 锁保证不会同时跑。

## 常用命令

```powershell
$py = 'C:\Program Files\Python311\python.exe'
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py status      # 最近运行 + 告警 + 状态摘要
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py list        # 全部 job 与下次到期
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py due
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py run quota-snapshot   # 手动触发某个 job
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py tick        # 跑所有到期 job（计划任务调的就是它）
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py logs pool-grow -n 60
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py self-test   # 只读自检（编译）
& $py -I -S -B -X utf8 C:\中枢核心\中央\自动\自动.py install|uninstall
```

## 现有 job（详见 自动/jobs.json 与 自动/说明.md）

| job | 计划 CST | 作用 |
|---|---|---|
| `delegation-watchdog` | 每 10 分钟 | 委派中心守护巡检：在跑→OK（心跳超 1200s 告警）；不在跑→`auto_start:true`（12-22 起）时先 `委派.py start` 再复核，start 失败或到闸才告警 |
| `daily-reminder` | 08:00 | `状态/每日提醒.md`：智谱清言/MiniMax 签到、ModelScope 魔粒、Updream 会员到期等（只提醒不代登录） |
| `quota-snapshot` | 07:20 / 21:30 | `状态/额度快照.json` + `状态/额度看板.md`（免费池今日剩余/上限/重置） |
| `quota-sweep` | 07:20 | 08:00 重置前把免费池剩余额度用掉（`池.py run --max-seconds 900`） |
| `pool-grow` | 00:05 / 08:10 | 免费池每日增产（00:05 主跑 + 08:10 补跑，接 OpenRouter :free 08:00 重置的新额度）：队列空→`池.py ingest --limit 48 --kinds extract,tags,triage`→`池.py run --max-seconds 1500`→新结果入 `资产库/候选/免费算力增产-<日期>.jsonl`。12-22 起日常高频由 compute-keeper 接管，本 job 为每日兜底 |
| `compute-keeper` | 每 10 分钟 | 算力常驻：L0 采集（CPU/内存/GPU/磁盘/Ollama/委派/免费池）→ 无事件静默零推理；有事件调本机 Ollama `qwen3.5:4b` 单轮 JSON 分流 → 内核校验（白名单/冷却/预算/triggers）→ 插件 `delegation_guard`（守护掉线拉起）/`pool_local`（补料→云端免费线优先→本机 ollama 末位兜底→收成→卸载模型释放显存）→ 通知写 `算力常驻/状态/通知.md`。详见 `算力常驻/说明.md` |

## 读状态文件

- `自动/状态/额度看板.md`：今日各线路用量/剩余、会重置额度 AI 摘要、人工提醒。
- `自动/状态/额度快照.json`：机器可读；`自动/数据/额度日历.jsonl`：25 条额度日历（来自 2026-12-20 调研）。
- `自动/状态/watchdog.json` / `pool_grow.json` / `sweep.json` / `每日提醒.md` / `告警.md`。
- `资产库/候选/免费算力增产-<日期>.jsonl`：pool-grow 收成（未入正式台账的候选，见 `资产库/候选/README.md`）。

## 加 job / 改计划

1. 写 `自动/jobs/<id>.py`（stdlib；`Path(__file__).resolve().parent.parent.parent` 定位中央根；stdout 末行一行 JSON 摘要；rc=0 成功）。
2. 在 `自动/jobs.json` 的 `jobs` 加 `{id,title,script,schedule,timeout_s,enabled,note}`；`schedule.type`：`daily`(times) | `interval`(minutes, window) | `weekly`(weekday,t imes) | `manual`。
3. `自动.py self-test` → `自动.py run <id>` → 无需重装计划任务。

## 边界

- 不读 `线路/私库/`、不打印密钥；不代登录、不签到、不付费、不批量注册、不绕过人机验证。
- 只调 免费算力池/池.py 的既有命令（白名单免费线路 + `usage.cost==0` 护栏）。
- 委派中心自动拉起：`自动/数据/watchdog配置.json` `auto_start:true`（2026-12-22 起，按用户「需要常态化的运行机制让模块一直运行」）；到闸 `gate.blocked` 时永不拉起、只告警（预算闸只由人工 `委派.py budget` 放行）。
- 任务计划程序上下文（`-I -S`）里 psutil 不可导入：委派守护存活判定用 ctypes 命令行查询 + 心跳兜底；新 job 不要假设 psutil 可用。
- 算力常驻命令：`python -I -S -B -X utf8 算力常驻/常驻.py status | tick [--dry-run] | run-plugin <名> | self-test`；库 `算力常驻/状态/常驻.sqlite`。
- 调研底稿：`施工/自动化与免费额度/调研/00总览.md`；说明：`自动/说明.md`。
