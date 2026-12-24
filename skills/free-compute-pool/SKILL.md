---
name: free-compute-pool
description: >-
  免费算力池（free-compute-pool）：公共免费云端 AI 执行池的只读查询与小任务提交接口。查免费池状态、账本、队列、线路额度与重置用 池.py status --json（只读、不花额度）；
  需要免费模型做公开数据小任务（extract 摘录 / tags 标签 / translate 翻译 / triage 候选初筛 / install_plan 安装规划）时，先用程序 fetch 或 ingest 抓公开来源并去重，再 enqueue 入队、run 调度。
  触发：免费算力池、免费模型、免费额度、免费小任务、小任务队列、调用账本、线路额度、池.py、openrouter free、gemini-official、free-compute-pool。
  普通程序能做的（抓网页、去重、统计）不花模型额度；只喂公开数据；不切付费、不买额度、不自动充值。
---

# free-compute-pool · 免费算力池

本机「免费算力池」：用公共官方免费云端 AI（OpenRouter `:free` 模型、Gemini 官方直连、Groq 官方免费档）执行**公开数据**的小任务——摘录、标签、翻译、候选初筛；带队列、账本、限流退避、断点续跑。
目录：`C:\中枢核心\中央\免费算力池\`；入口：`池.py`（stdlib；从任意目录用绝对路径调用）。完整说明：`说明.md`；实验资源：`实验资源.md`。

约定：下文 `$PY` = `C:\Program Files\Python311\python.exe`，`$D` = `C:\中枢核心\中央\免费算力池\池.py`。
PowerShell：`& $PY -X utf8 $D status --json`；bash：`"C:/Program Files/Python311/python.exe" -X utf8 "C:/中枢核心/中央/免费算力池/池.py" status --json`。

## 0. 三句话记住

- **只读查询不花额度**：`status` / `status --json` 只读 `配置.json`、`账本/`、`队列/`、`结果/`，不改任何文件、不调任何模型。
- **唯一花（免费）额度的命令是 `run`**（内部经 `线路/mcall.py` 调免费线）。`fetch` / `ingest` 只联网抓公开来源（程序，0 模型额度）；`enqueue` 只入队（0 额度）；`report` 只统计（0 额度，会重写 `报告/首批报告.md/.json`）。
- **普通程序能做的别花模型额度**：抓网页、去重、哈希、计数、正则、格式校验 → 程序；模型只做分析类五件事：extract / tags / translate / triage / install_plan。

## 1. 查状态（只读，0 额度）

```powershell
& $PY -X utf8 $D status          # 人读总览
& $PY -X utf8 $D status --json   # AI 解析用（只读）
```

`status --json` 字段：
- `ts`、`today`（本地日期，`day_calls` 的计数日）、`line_order`（轮换顺序）
- `lines.<线路>`：`status`（`active` 才会派单；`pending`=缺密钥未接通）、`free`、`self_limits{max_concurrency,max_per_minute,max_per_day}`（本池自限，比公开限额保守）、`day_calls`（今日已用，本地自然日 00:00 CST 起，跨日自动 0）、`cooldown_until`（unix 秒，0=无）、`frozen`（null=未冻结；`{reason,until}`，`until=null` 须人工解冻）、`reset`（重置说明）、`rotation_text`（文本单模型轮换顺序）、`blocked_reason`（pending 原因）、`models{模型id: {cooldown_until, consecutive_429, ok, fail, invalid, last_error, last_ok_at, last_used_at}}`
- `queue`：`total`、`by_status{done,failed,skipped,queued,deferred,…}`、`by_kind{kind:{status:n}}`
- `ledger`：`calls`、`outcomes{accepted,invalid,rate_limited,…}`、`backoffs`、`line_cooldowns`、`freezes`、`paid_violations`
- `counters`：`backoff`、`line_cooldowns`、`freezes`、`deferred`、`lease_recovered`

怎么读：
- 某线现在能不能派单：`status=="active"` 且 `frozen==null` 且 `day_calls < self_limits.max_per_day` 且 `cooldown_until` 已过（< 当前 unix 秒）；模型是否冷却看 `models[*].cooldown_until`。
- `ledger.paid_violations` **必须为 0**；`lines[*].frozen` 非空说明有线路被冻结（看 `frozen.reason`）。
- 基线（仅作参照，实时以 `status --json` 为准）：2026-12-20 12:23 累计队列 502 单（done 497 / skipped 3 / failed 2）；`账本/调用.jsonl` 707 次（accepted 497 / invalid 163 / rate_limited 32 / transient 10 / bad_request 5）；12-20 当日 openrouter 400/400、gemini-official 60/60 均用满自限，groq 16/100；`paid_violations` 0。首批（12-19）为 141 单 / 231 次。

## 2. 线路、额度与重置

| 线路 | 状态 | 模型（`rotation_text` 顺序） | 自限 并发/每分/每日 | 重置 | 要点 |
|---|---|---|---|---|---|
| `openrouter` | active | 7 个 `:free`：`liquid/lfm-3-1.7b:free` → `nvidia/nemotron-3.5-super-vl:free` → `nvidia/nemotron-3-ultra-550b-a55b:free` → `nvidia/nemotron-3.5-lightning:free` → `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` → `recursive/flint-v1.1:free` → `~recursive/flint-latest:free` | 2 / 12 / 400 | 公开说法 UTC 日界（北京时间 08:00）重置，未实测；本池计数按本地自然日 00:00 CST | 护栏：模型 id 必须以 `:free` 结尾；响应 `usage.cost` 必须 == 0（缺失或 ≠0 → 冻结并记 `paid_violation`）；不传 plugins。7 个全是 reasoning 型，thinking 占输出 token，`max_tokens` 已按实测调好（见 `配置.json`），**别自行调小**（会被 thinking 吃光 → 空正文 → invalid） |
| `gemini-official` | active | `gemini-3.5-flash-lite`（无 thinking，~1.5s，最稳） | 2 / 6 / 60 | 未知（未核）；本池按本地自然日 00:00 CST 计数 | 是否免费档未核 → 保守限 60 次/日；Google 响应无 `usage.cost` 字段 |
| `groq` | active（2026-12-20 12:1x 接通） | 5 个对话模型：`qwen/qwen3.8-27b` → `openai/gpt-oss-20b` → `openai/gpt-oss-120b` → `allam-2-7b` → `openai/gpt-oss-safeguard-20b` | 2 / 3 / 100 | RPD 由响应头推断约 100/模型/日、持续回补约 14m24s/次；本池按本地自然日 00:00 CST 计数 | 用户提供为免费档密钥（总设计师 12:0x–12:13 probe 5 个全 200）；响应无 `usage.cost` 字段，是否计费无法从 API 证明。**OTPM 上限**：`qwen/qwen3.8-27b` 输出 token/分上限 1000 → `max_tokens` 必须 ≤1000（已设 900；设 1200 会被 429 拒 `Request too large … OTPM: Limit 1000, Requested 1200`）；gpt-oss 系 reasoning 型给 2000–2500；TPM 8000（safeguard-20b 2000、allam 6000）→ 自限压到 3 次/分。**别自行调大 `max_tokens`** |
| `cloudflare-workers-ai` | pending | — | 2 / 10 / 100 | 未知 | 缺密钥，同上 |

- 免费证据：openrouter 7 个模型实测 HTTP 200 且 `usage.cost==0`（首批 168 条 ok 响应逐条为 0；12-20 累计 525 条 ok 全部为 0）；groq 5 个对话模型 probe 全 200（无 cost 字段，用户提供为免费档密钥）。公开说法：OpenRouter 免费模型约 20 次/分，每日上限随账户档位（50/日 或 1000/日两档，未实测，本池自限 400/日）。**额度用完就排队**（任务 deferred 或留在 queued），之后 `run` 会接着跑。
- **不在池里的付费线**（代码按白名单拒调）：claude、gpt、gemini、grok、deepseek、deepseek-official、dashscope、zhipu、kimi、xai-official、siliconflow、ark、apix、apix-proxy。本机 ollama 属本机，不属云端免费池。
- **实验资源不接队列**：Colab / Kaggle / HF Spaces / 腾讯云 TokenHub 混元 3D 体验积分（见 `实验资源.md`）。`池.py` 调不到它们，别给它们 enqueue。TokenHub 已开通试用（2026-12-19 起，一次性 500 积分，仅跑过 `hy-3d-3.6` 首单 3D 生成，产物在 `实验/TokenHub-混元3D/`），不是每日额度、不接正式队列。
- 退避全自动，不用手调：模型 429 → 该模型退避 30→120→300→900s 并换下一模型；轮换内全冷却 → 整线冷却 60→300→900s；任务 deferred 退避 [20,60,180,600]s；每单最多 4 次尝试；401/402/403 → 线冻结 21600s；cost≠0 → 冻结到人工解冻。

## 3. 看账本与结果（只读）

目录 `C:\中枢核心\中央\免费算力池\`：

| 文件 | 一行是什么 | 关键字段 |
|---|---|---|
| `账本/调用.jsonl` | 一次模型调用 | `ts, run_id, task_id, kind, item_id, line, model, attempt, outcome, accepted, mcall_ok, exit, http_status, stop_reason, duration_ms, log_id, prompt_sha256, input_tokens, output_tokens, cost, cost_required_zero, free_check, text_chars, error`；`outcome` ∈ accepted / invalid / rate_limited / auth / model_not_found / bad_request / transient / paid_violation |
| `结果/结果.jsonl` | 一条被接受的结果 | `task_id, item_id, kind, line, model, text, parsed, log_id, duration_ms, usage`；`parsed` 为结构化结果（triage → `{verdict, reason}`，verdict ∈ 推荐/待查/不推荐） |
| `队列/任务.jsonl` | 一条任务 | `id, kind, item_id, status(queued/leased/deferred/done/failed/skipped), attempts, max_attempts, not_before, eligible_lines, input_ref, input{title,url,text,…}, output{…}` |
| `账本/事件.jsonl` | 调度事件 | `lease / backoff_429 / line_cooldown / line_frozen / enqueued / …` |
| `账本/线路状态.json` | 线路/模型实时状态 | 与 `status --json` 同源；**只读看，别手改** |
| `账本/运行.jsonl` | 每次 ingest/run 汇总 | — |
| `数据/来源.jsonl`、`数据/文本/<item>.txt` | 程序抓到的公开来源与文本 | `item_id, url, fetched_url, source, http_status, chars, sha256, text_file` |
| `报告/首批报告.md` / `.json` | 统计报告（含 paid_check 与 `线路/日志/calls.jsonl` 逐条核对） | — |
| `线路/日志/calls.jsonl` | mcall 全局调用日志（mcall 自动写，**不要改**） | 并发写入偶尔有坏行，解析要跳过 |

```powershell
# 最近 3 条结果
Get-Content 'C:\中枢核心\中央\免费算力池\结果\结果.jsonl' -Tail 3 -Encoding UTF8
# ledger 计数（outcomes / paid_violations 等）
$s = & $PY -X utf8 $D status --json | Out-String; ($s | ConvertFrom-Json).ledger
# 看某条任务的结果（把 T-… 换成 task_id）
& $PY -X utf8 -c "import json; rs=[json.loads(l) for l in open(r'C:\中枢核心\中央\免费算力池\结果\结果.jsonl',encoding='utf-8') if l.strip()]; r=[x for x in rs if x['task_id']=='T-…'][0]; print(r['kind'], r['line'], r['model']); print(r['parsed'] if r.get('parsed') is not None else r['text'])"
```

## 4. 提交小任务（其他模块 / AI 调用方）

四步：程序先做 → `enqueue` → `run` → 读结果。

### 4.1 程序先做（0 模型额度）

```powershell
# 抓一个公开 URL 成文本（GitHub raw README / Hugging Face raw README / 普通网页 HTML→文本）；不给 --out 就存到 数据/文本/fetch-<sha>.txt
& $PY -X utf8 $D fetch --url https://github.com/owner/repo
& $PY -X utf8 $D fetch --url https://github.com/owner/repo --out C:\中枢核心\中央\免费算力池\数据\文本\repo_readme.txt
# 批量：公开线索 → 程序去重（canonical URL + 标题 + sha256）→ 抓公开来源 → 拆小单入队
& $PY -X utf8 $D ingest --limit 30                               # 默认读 搜集委派中心/情报库/intel.jsonl
& $PY -X utf8 $D ingest --limit 20 --kinds extract,tags,triage   # 只派三样（不派 translate）
& $PY -X utf8 $D ingest --limit 10 --from-intel 其他.jsonl --no-fetch   # 不联网，用情报库元数据快照
```
- **抓取、去重、哈希、计数、正则、格式校验、截断都是程序的事，不花模型额度**；别为了"读一个网页"去调模型（模型不联网，托管搜索已禁用）。
- `ingest` 只写 `数据/来源.jsonl`、`数据/文本/`、`队列/任务.jsonl`——只是入队，不调模型；要真跑还得 `run`。
- 入队幂等：item / task id 由内容 sha 派生，已入库的不重复。

### 4.2 enqueue：提交一条小单（只入队，不调模型）

```powershell
& $PY -X utf8 $D enqueue --kind extract --text-file C:\path\公开摘录.txt --title "标题" --url https://example.org/x
& $PY -X utf8 $D enqueue --kind triage  --text-file C:\path\说明.txt --domain 建模 --why "…" --evidence "…"
& $PY -X utf8 $D enqueue --kind translate --text "English prose text …" --line openrouter
& $PY -X utf8 $D enqueue --kind tags --text-file C:\path\说明.txt
& $PY -X utf8 $D enqueue --kind install_plan --text-file C:\path\README.md --title "插件名" --url https://github.com/owner/repo
```
- `--kind` 只能五选一（见下表）；`--text` 或 `--text-file` 给一个（长文用文件）。可选：`--title --url --item-id --task-id --domain --source-kind --why --evidence --line`（`--line` 限定线路，默认按 `line_order` 轮换）。
- 成功输出 `已入队 T-<sha10>-<kind>（kind=…，N 字）`；同一文本同一 kind 重复提交会提示 `已存在任务（不重复入队）`。item id 默认 `X-<sha10>`。
- 模型看到的 `input.text` 只取**前 1800 字**（`queue.max_input_chars`）；长文先由程序截取/分段再提交。来源文本 `数据/文本/<item_id>.txt` 存前 8000 字。
- **只喂公开数据**：公开网页、公开仓库 README、公开元数据。不喂本机工程、私聊、凭据、个人数据（免费模型上游可能记录并用于训练）。

| kind | 用模型 | 输入 | 模型做什么 | 输出（`结果.jsonl` 的 `parsed`） |
|---|---|---|---|---|
| `extract` | 是 | 公开文本 | 摘录 2–4 条中文要点：是什么 / 能做什么 / 限制或平台 / 许可线索 | 要点列表 |
| `tags` | 是 | 公开文本 | 3–6 个简短标签：领域 / 用途 / 技术栈 / 许可 | 标签列表 |
| `translate` | 是 | 英文为主的公开**散文** | 译成简体中文，专有名词保留原文 | 译文。只对英文散文派单（需 ≥3 个句读标点、拉丁字母为主）；YAML 模型卡 / 徽章墙 / 纯链接不是散文 → 会 invalid，别派（模型卡用 extract 即可） |
| `triage` | 是 | 公开文本 + 可选 `--domain --why --evidence` | 候选初筛：`推荐 / 待查 / 不推荐` + ≤40 字理由（面向数字内容工作室：绘画/视频/建模/音频/编程，偏好开源免费、可编辑、有明确许可） | `{verdict, reason}` |
| `install_plan` | 是 | 公开 README/说明摘录（可选 `--title --url`） | 安装规划：判断适合哪些本机 AI 应用（`host_apps`，用 地图/apps.json 的 app id）+ 一条安装命令 + 一条验证命令 | `{host_apps, install_cmd, needs_token, risk, verify_cmd, summary}`（只出规划文字，不落盘安装；落盘只走 `安装/工单.jsonl` approved 工单 + 算力常驻 `install_landing` 执行器） |
| `dedupe` / `fetch` | **否** | — | 程序在 `ingest` / `fetch` 里完成 | 永远不花模型额度 |

### 4.3 run：调度执行（唯一消耗免费额度的一步）

```powershell
& $PY -X utf8 $D run --dry-run                      # 只看会跑什么，不调用
& $PY -X utf8 $D run --limit 4 --max-seconds 120    # 小批/冒烟
& $PY -X utf8 $D run                                # 直到队列清空或线路都不可用（可反复跑）
```
- `run` 内部只经 `线路/mcall.py` 调 `配置.json` 里 `free=true` 且 `status=active` 的线路；不切付费、不买额度、不自动充值。
- 可反复跑、可中断：`done` 不重跑；租约 180s，过期自动回收；429 退避后自动重试（最多 4 次）；`skipped` 是人工 `cancel` 的，不会跑。同一时间只允许一个 `run`（有进程锁，重复启动会提示已有进程在跑）。自动任务（`自动/jobs.json` 的 `pool-grow` 00:05、`quota-sweep` 07:20）也会调 `run`/`ingest`；撞上单实例锁时 `run` 直接退出（退出码 3），不是故障。
- 可能要跑很久（首批 231 次调用；单次超时 90s）；**只有确实要花免费额度时才跑**，只查状态别跑它。

### 4.4 取结果

- 已接受的结果：`结果/结果.jsonl` 按 `task_id` 查 `parsed` / `text`；任务状态：`队列/任务.jsonl` 或 `status --json` 的 `queue`。
- 要汇总：`& $PY -X utf8 $D report`（只读账本重算，写 `报告/首批报告.md` + `.json`，不调模型）。付费核查看其中 `paid_check`：openrouter 的 ok 响应应全部 `usage.cost==0`，`paid_violations` 应为 0。

## 5. 维护命令（只在用户 / 总设计师明确要求时用）

- `& $PY -X utf8 $D cancel <task_id> --reason "…"` — 取消未完成任务（→ skipped）。
- `& $PY -X utf8 $D requeue-failed [--all]` — 把 failed 重排回 queued（调过配置/参数后）。
- `& $PY -X utf8 $D unfreeze <line>` — 人工解冻线路。**自己不要解冻**：`frozen`（尤其 `paid_violation` / 402 / 401 / 403）表示可能出钱或凭据问题，停下来报告。

## 6. 红线

- 不改 `配置.json`、不改 `线路/`、不改账本/状态文件；不读 `线路/私库/`，不打印或落盘任何密钥。
- 不提交付费线路、不让模型联网搜索、不传 plugins、不用 `:online` 后缀（OpenRouter 插件搜索走 Exa，约 $0.007/次，已禁用）。
- 额度用尽就等（任务留在队列）；不要为了"快"去换线、充值、反复跑 `run` 空转。
- 证据等级：`账本/`、`结果/`、`报告/` 里的数字以磁盘为准；没真跑过的不说成"已完成"。
