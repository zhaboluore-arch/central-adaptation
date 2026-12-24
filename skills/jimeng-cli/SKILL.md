---
name: jimeng-cli
description: 即梦（jimeng-novel CLI 1.0.11）只读适配器 jimeng.py：查询版本、登录状态、模型列表/说明、积分余额与报价、画布与节点、空间/账户/活动/节点 schema，以及本地免费的 frames 抽帧审片拼图、compose 合成（两者已实测通过，class=local-free）；对 init/login/logout/generate-*/node run/upload 等写入或付费命令一律拒绝（退出码 3）。失败时把 CLI 包络的 error.code/message 带进 error。需要先确认即梦登录态/余额/模型 key/报价，或离线审片拼图、离线合成时使用。真正发起图片/视频/音频生成走已有 jimeng-drama 技能流程（先 credit estimate、用户同意、登录+积分；本机实测余额 0）。
---

# 即梦 CLI 只读入口 · `jimeng-cli`

- 入口：`C:/中枢核心/中央/能力库/tools/desktop/jimeng.py`（Python 3.11，仅标准库；stdout 单个 UTF-8 JSON）
- CLI：`C:/Users/Administrator/.local/share/jimeng-novel/releases/jimeng-novel-1.0.11-windows-amd64-4232f12d5ff9/jimeng-novel.EXE`（`jimeng-novel 1.0.11`，commit `f5d83015…`；环境变量 `JIMENG_NOVEL_EXE` 可覆盖，否则自动选 `releases/*` 里最高版本）
- 即梦桌面本体（dreamina-desktop，Electron GUI）：无 CLI/API、无技能机制 → 不单独适配；云端火山引擎 API 需 AK/SK 计费，未接线路。
- 已有技能：`jimeng-drama`（~/.claude/skills/jimeng-drama，即梦短剧全流程：画布节点、角色场景、生成、合成）。本技能只做「只读查询 + 本地免费」这一层，**不替代** jimeng-drama。
- 证据：`C:/中枢核心/中央/施工/桌面适配/evidence/jimeng/`
  - 第一波：`status.json`（logged_in=true）、`model_list.json`（20 个图片模型）、`credit_get.json`（balance=0）、`canvas_list.json`（空）、`deny_*.json`（4 个拒绝用例 exit 3）
  - 本轮只读：`model_list_video.json`、`model_list_audio.json`、`model_describe_image.json`、`model_describe_video.json`、`space_list.json`、`account_get.json`、`promotion_get.json`、`schema_get_node_create.json`、`credit_estimate_image.json`、`credit_estimate_video.json`、`canvas_get_noproject.json`、`node_get_noproject.json`
  - 本轮本地免费：`frames_smoke.json` + `frames_smoke/orbit.sheet.png`、`compose_smoke.json` + `compose_smoke/composed.mp4`

## 何时用

- 确认即梦 CLI 是否登录、凭据到期时间：`status`（只读，自动续期提示见返回）。
- 查模型 key（创建节点/生成前选模型）：`model list --type image|video|audio`、`model describe <key>`。
- 查积分余额/报价：`credit get`、`credit estimate --model-id <key> …`（只读报价，不提交）。
- 查画布/节点：`canvas list`、`canvas get --project-id ...`、`node list --project-id ...`、`node get ...`（无项目时 CLI 返回 `INVALID_ARGUMENT: no project`，属正常）。
- 查空间/账户/活动/节点 schema：`run space list`、`run account get`、`run promotion get`、`run schema get node create`。
- **本地免费**：`run frames --video <视频> --count 4 --sheet <png>`（抽帧拼带时间码审片图）、`run compose --clip <视频> --trim <名:起-止> --out <mp4>`（裁切/拼接/字幕成片，不花积分、不读创作文件）。

## 何时不用 / 生成怎么办

- **不发起付费生成、不改画布、不登录**：`init`、`login`、`logout`、`canvas create|update|delete`、`node create|run|result|reset|finalize|update|delete|batch|tool`、`generate-image|generate-video|generate-audio`、`query-result`、`upscale`、`transcribe`、`script`、`edge`、`group`、`layout`、`resource`、`space use`、`watermark` 等 → `jimeng.py` 直接拒绝（`ok:false, denied:true`，退出码 3）。
- 真要生成：按 `jimeng-drama` 技能流程，在对话里直接用 jimeng-novel（先 `credit estimate` 报总价与余额，用户明确同意后再 `node run`）；本机当前 `logged_in=true`、`credit balance=0`。
- 不要去逆向即梦桌面 Electron 包；它没有 Agent 接口。

## 调用（绝对路径）

```bash
PY="C:/Program Files/Python311/python.exe"
J="C:/中枢核心/中央/能力库/tools/desktop/jimeng.py"

"$PY" -I -S -B -X utf8 "$J" --help
"$PY" -I -S -B -X utf8 "$J" exe
"$PY" -I -S -B -X utf8 "$J" version
"$PY" -I -S -B -X utf8 "$J" status
"$PY" -I -S -B -X utf8 "$J" model list --type image
"$PY" -I -S -B -X utf8 "$J" model describe seedream_5.5
"$PY" -I -S -B -X utf8 "$J" credit get
"$PY" -I -S -B -X utf8 "$J" canvas list
"$PY" -I -S -B -X utf8 "$J" node list --project-id <id>
"$PY" -I -S -B -X utf8 "$J" run model list --type video
"$PY" -I -S -B -X utf8 "$J" run model describe Seedance_2.6
"$PY" -I -S -B -X utf8 "$J" run credit estimate --model-id seedream_5.5 --count 1
"$PY" -I -S -B -X utf8 "$J" run space list
"$PY" -I -S -B -X utf8 "$J" run frames --video "D:/media/clip.mp4" --count 4 --sheet "D:/out/clip.sheet.png"
"$PY" -I -S -B -X utf8 "$J" run compose --clip "D:/media/clip.mp4" --trim "clip.mp4:0-2" --out "D:/out/clip_2s.mp4"
"$PY" -I -S -B -X utf8 "$J" help node            # 透传 jimeng-novel help
```

PowerShell：`& 'C:\Program Files\Python311\python.exe' -I -S -B -X utf8 'C:\中枢核心\中央\能力库\tools\desktop\jimeng.py' status`。

- 默认给只读命令追加 `-j`（`jimeng-novel` 的 JSON 模式）；加 `--text` 不追加。`-j` 输出为 `{status,data,error,context}` 包络（`status` 子命令例外：直接是扁平对象）；`ok = exit_code==0 and not timed_out`。
- 通用入口：`jimeng.py run <子命令...>` 按白名单校验后原样转给 jimeng-novel，被拒不执行。
- 白名单（只读）：`version` `status` `help` `model list|describe` `credit get|estimate` `canvas list|get` `node list|get` `space list` `account get` `promotion get` `schema get`；本地免费：`frames` `compose`。其余拒绝。
- 返回：`{ok, command, exe, class:"read-only"|"local-free", exit_code, timed_out, data(解析 JSON 或 null), raw(文本输出), stderr_tail}`；失败时 `error` 为 `jimeng-novel exit code <rc>: <error.code>: <error.message>`（无包络时退回 `jimeng-novel exit code <rc>`，超时为 `timed out after <n>s`）。被拒：`{ok:false, denied:true, error, hint, command}`，退出码 3。

## 实测（2026-12-20）

- 只读：`status` logged_in=true；`model list --type video` 含 `Seedance_2.6`、`Seedance_2.6_flash`、`Seedance_2.5_flash` 等；`--type audio` 含 `seedaudio_1.5`、`seed_audio`、`elevenlabs-v4` 等；`model describe seedream_5.5`：defaultResolution 1.5K，resolutions 1.5K/2K/3K，6 种画幅，priceHint 4 credits/张（1.5K），reference image 10；`model describe Seedance_2.6`：default 720p，duration default 10 / min 4 / max 30 / step 1，resolutions 720p/1080p/4k，priceHint 260 credits/秒（720p），references audio 10 / image 30 / video 10 / total 50。
- `space list` → 个人空间 team_id 0；`account get` → ok；`promotion get` → active false；`schema get node create` → ok（`schema_get_node_create.json`）。
- 报价：`credit estimate --model-id seedream_5.5 --count 1` → estimatedCredits 4，affordable true，priceStatus available；`--model-id Seedance_2.6 --duration 5` → estimatedCredits 130，affordable false，priceStatus reference。`credit get` 余额仍为 0。
- 无项目上下文：`canvas get` / `node get --key E01/S01` → ok false，rc 2，`error: "jimeng-novel exit code 2: INVALID_ARGUMENT: no project: pass --project-id or run jimeng-novel init in this directory"`（`data.error.hint` 同义）。
- `frames`：`run frames --video evidence/ooosplat/orbit.mp4 --count 4 --sheet …/frames_smoke/orbit.sheet.png` → ok true，class local-free；sheet 1470×282 PNG（551,647 B），抽帧时间 0.5/1.5/2.5/3.5 s（4.0 s 640×480 视频）。
- `compose`：`run compose --clip evidence/ooosplat/orbit.mp4 --trim orbit.mp4:0-2 --out …/compose_smoke/composed.mp4` → ok true，class local-free；输出 640×480 30 fps 2.0 s，437,153 B，ffmpeg `D:\video-studio\bin\ffmpeg.exe` 9.1-full，subtitles burned=false。
- 拒绝用例（第一波）：`generate-image`、`init`、`node run`、`login` 4 例 → `denied:true`，exit 3。

## 坑与限制（实测）

1. 只读命令也会触发本机凭据自动续期（CLI 说明：到期前任意命令会刷新），不改变登录状态；`status` 不完成待授权交换。
2. `node list`/`canvas get`/`node get` 等需要项目上下文（`--project-id` 或当前目录 `.jimeng/config.json`），否则 CLI 返回 rc 2 `INVALID_ARGUMENT: no project`（wrapper 现在把 message 带进 `error`）。
3. `node result` 会等待/下载结果文件，本 wrapper 未放行（不是纯查询）；需要时在 jimeng-drama 流程里直接调用 CLI。
4. 本轮修过两处 wrapper 缺陷：① `frames`/`compose` 曾被误拒（白名单判断写成 `rest[0] in LOCAL_FREE`，集合元素是元组，恒为 False）→ 改为 `(rest[0],) in LOCAL_FREE`，现正确归类 `class:"local-free"`；② 失败时只报 `jimeng-novel exit code N` → 现从 `-j` 包络提取 `error.code/message`。
5. `account get` 的返回含账号展示名、头像 URL 等字段——不要把该 JSON 原样外发或贴进文档。
6. 不读取/不打印凭据文件；所有调用只走 CLI。付费生成仍未验证（余额 0，按纪律不发起付费）。

## 返回协议

stdout 单个 JSON；`help` 输出 CLI 原始帮助文本。退出码：0=ok，1=失败（CLI 自身非零退出，含 rc 2 参数/项目错误），3=被只读策略拒绝。
