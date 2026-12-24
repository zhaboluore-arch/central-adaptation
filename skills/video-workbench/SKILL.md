---
name: video-workbench
description: 视频工作台（video.otio-ffmpeg）——本机单文件 CLI（wb.py：OpenTimelineIO .otio 原生时间线 + ffmpeg 渲染）的 13 个动作：probe 读媒体事实；timeline_new / timeline_build / timeline_inspect / timeline_edit 建、读、改多轨时间线（V 轨叠加、画中画 pip、透明 PNG 角标、58 种转场名（xfade 命名转场：wipeleft/circleopen/pixel_dissolve/fade 等）、片段关键帧动画 anim（x/y/width/height/opacity/gain_db 缓动）、音频淡入淡出 fade_in/fade_out、音频轨 gain_db 与多轨混音）；render 把 .otio 渲染成 mp4/mov/mkv（可加 master_gain_db 总增益与 loudnorm 响度归一）并自动读回验证；subtitles 导出 SRT 或把 SRT/ASS/items 烧进画面；cut 截取、concat 拼接、overlay 画中画/叠图、text 烧录中文字幕、frames 抽帧 PNG、audio_extract 抽音轨。需要多轨剪辑、动画、转场、混音、字幕、保留可继续编辑的 .otio 源、成片自动校验时使用。单步 ffmpeg 小活用 ffmpeg-media。不做 AE .aep（本机未装 AE）、口型/lip-sync、多机位、HDR、GPU 编码、>2 声道。
---

# 视频工作台 · video-workbench（id `video.otio-ffmpeg`）

- 入口：`C:/中枢核心/中央/能力库/workbenches/video/otio-ffmpeg/wb.py`（单文件；本机运行；不联网、不调用模型、不读 `线路/私库/`）
- 契约：同目录 `workbench.json`（动作表 + 证据详情）、`README.md`（每个动作的参数/返回/verify 细节）
- 证据：`C:/中枢核心/中央/档案馆/evidence/video-wb/manifest.json`（证据等级 `worked`：演练 24/24 步 ok 且 verify.ok，13/13 个动作真跑并读回通过；契约测试 75 项 OK）
- 运行环境：Python `C:/Program Files/Python311/python.exe`（3.11.4）。**不要加 `-I` / `-S`**——`opentimelineio` 0.18.1 装在用户 site-packages，加 `-I` 会 `ModuleNotFoundError: No module named 'opentimelineio'`
- ffmpeg / ffprobe：`D:/video-studio/bin/ffmpeg.exe` / `ffprobe.exe`（9.1-full；wb.py 取 PATH 上的，找不到回退该目录，只读调用）
- 字体：`text` 默认 `C:/Windows/Fonts/msyhbd.ttc`（微软雅黑粗体，中文可烧）；`subtitles` 烧录用 libass，字体靠 `force_style` 里的 `FontName`（需系统已装，如 `Microsoft YaHei`）

## 何时用

- 多轨时间线：视频轨叠加（V1/V2…）、画中画 `pip`、透明 PNG 角标、**多类型转场**（`wipeleft` / `circleopen` / `slideleft` / `pixel_dissolve` / `fade` … 共 58 种）、**关键帧/缓动动画** `anim`、音频轨 `gain_db`、淡入淡出 `fade_in/fade_out`、多轨混音、总增益 `master_gain_db` 与 `loudnorm`，并且要留**可继续编辑的原生源 `.otio`**。
- 把 `.otio` 渲染成片，并且要自动读回校验（ffprobe 规格 + 帧数 == 时间线帧数 + 全片解码 + 抽帧与期望合成帧比 MAE（非 fade 转场用 ffmpeg xfade 参考帧 + 4×4 块均值 MAE）+ 音频窗口 RMS/包络电平）。
- 字幕：`subtitles` 把 items 导出成 `.srt`，或把 `.srt` / `.ass` / items 烧进画面（libass，可 `force_style`）；短标题/单行文字用 `text`（drawtext，逐条位置/描边/底框）。
- 单文件小活也可以直接用对应动作：`cut` 截取、`concat` 拼接、`overlay` 画中画/叠图、`text` 烧字幕、`subtitles` 烧字幕文件、`frames` 抽帧、`audio_extract` 抽音轨。
- 纯 ffmpeg 一步到位的小活（转码 / 裁剪 / 拼接 / 烧字幕 / 调音量 / 抽帧）→ 用 `ffmpeg-media` 技能；要时间线、多轨、动画、改片重渲、产物自动校验 → 用本技能。
- 不做：After Effects（本机未安装；不产出 `.aep`、不操作 AE 原生对象）、口型/lip-sync（需外部模型）、多机位、HDR/色彩管理、GPU 编码、>2 声道混音、ASS 导出、双遍 loudnorm。

## 调用（PowerShell，绝对路径）

```powershell
$PY = "C:/Program Files/Python311/python.exe"
$WB = "C:/中枢核心/中央/能力库/workbenches/video/otio-ffmpeg/wb.py"

& $PY $WB --list-actions                  # 只读：输出动作表 JSON（ok/id/name/domain/evidence/entry/actions/count…，13 个动作）
& $PY $WB list                            # 只读：旧格式动作清单（{ok, artifacts, facts:{actions, workbench}, verify, error}）
& $PY $WB <动作名> --args '<json>'         # 主用法：一个 JSON 对象
& $PY $WB <动作名> --args-file args.json  # 从文件读参数（UTF-8；参数复杂/含中文引号时优先）
& $PY $WB <动作名> --args -               # 从 stdin 读 JSON（或直接管道 stdin）
```

- Git Bash 里把 Python 写成 `"/c/Program Files/Python311/python.exe"`，`$WB` 写成 `"/c/中枢核心/中央/能力库/workbenches/video/otio-ffmpeg/wb.py"`。
- stdout 是 UTF-8 的单行 JSON（`ensure_ascii=False`、`allow_nan=False`）。PowerShell 里中文若乱码，先 `[Console]::OutputEncoding = [Text.Encoding]::UTF8`，或把输出重定向到文件再读。
- 路径用**绝对路径**；JSON 里反斜杠要写 `\\`，所以正斜杠 `C:/work/a.mp4` 最省事。输入用 `in`（也认 `input` / `path` / `media`；overlay 用 `base` + `overlay`）；输出用 `out`（也认 `output`）。

## 输出契约

stdout 恰好一个 JSON（退出码 `ok=true → 0`，否则 `1`；失败时 stdout 仍是完整 JSON，`error` 为字符串、`artifacts=[]`）：

```json
{"ok": true, "artifacts": [{"path": "C:/work/tl_v1.mp4", "sha256": "…", "kind": "video", "bytes": 171111}], "facts": {"…": "…"}, "verify": {"ok": true, "method": "…", "checks": {"…": true}}, "error": null}
```

- `ok` 恒等于 `verify.ok`：每个动作写完都**真实读回产物**才报 ok（`.otio` 用 OTIO 重开逐项比对；成片用 ffprobe 读回 + 帧数 == 时间线帧数 + 全片解码 + 抽帧与按时间线语义推算的期望合成帧比 MAE + 音频 0.25s 窗口 RMS 与源/增益/包络比对；PNG ffprobe + 像素 MAE ≤ 3；SRT 重新解析逐条比对）。
- **只写新文件**：`out` 已存在且没传 `"overwrite": true` 会拒绝（`output already exists: …`）；`out` 与任一输入相同一律拒绝。`timeline_edit` 永远写新的 `.otio`，原文件不动（verify 里 `input_unchanged` 用 sha256 复核）。
- `artifacts[].kind`：`timeline`（`.otio`）/ `video` / `image`（PNG）/ `audio` / `subtitle`（导出的 `.srt`）。`probe`、`timeline_inspect` 只读，`artifacts=[]`，结果在 `facts`。
- 失败时看 `error` 字符串和 `verify.checks` 里为 false 的项；参数写错时 `facts.error` / `error` 会说明。

## 13 个动作

| 动作 | 做什么 | 关键参数（`--args`，其余见 README） | 产物 / facts |
|---|---|---|---|
| `probe` | ffprobe 读媒体事实 | `{in}` | 无产物；facts: `resolution, fps, nb_frames, duration_s, video_codec, audio_codecs[], video_streams[], audio_streams[]` |
| `timeline_new` | 新建空 `.otio` 骨架 | `{out, name?, fps?=30, width?=1280, height?=720, tracks?:[{name,kind}], sample_rate?=48000, channels?=2, background?="#000000"}` | `.otio` |
| `timeline_build` | 从片段清单建多轨时间线 | `{out, fps?, width?, height?, sample_rate?, channels?, background?, tracks?, clips:[{track, media, start?, in?, out?\|duration?, name?, id?, pip?, fit?, gain_db?, fade_in?, fade_out?, anim?, transition_in?}]}` | `.otio`；facts.report `{clips_added, gaps_added, transitions_added, auto_gaps}`、`summary`、`outline` |
| `timeline_inspect` | 只读读回 `.otio` 结构 | `{in}` | 无产物；facts: `summary`（fps/尺寸/时长/轨道 items，含 `fx`、`anim`、`fade_in/fade_out`）、`outline`、`raw_json_counts`、`media` |
| `timeline_edit` | 编辑后写出**新** `.otio` | `{in, out, ops:[…]}` | 新 `.otio`；facts: `report`（逐 op）、`dropped_transitions`、`notes` |
| `render` | `.otio` → 成片 | `{in, out(.mp4\|.mov\|.mkv), video_codec?=libx264\|libx265\|prores_ks, audio_codec?=aac\|pcm_s16le\|pcm_s24le\|none, crf?, preset?, pix_fmt?, audio_bitrate?, master_gain_db?, loudnorm?, verify_content?=true, mae_threshold?=14.0}` | 成片；facts.plan（帧数/转场/`master_gain_db`/`loudnorm`）、verify.expected / readback / content |
| `cut` | 按时间截取 | `{in, out, start?=0, end?\|duration?, copy?=false, video_codec?, audio_codec?, crf?, preset?}` | 新视频；默认重编码帧精确（`frames == round(时长×帧率)`），`copy:true` 流复制（关键帧对齐） |
| `concat` | 顺序拼接多段 | `{inputs:[视频…≥2], out, width?, height?, fps?, fit?, background?, audio?=true, sample_rate?, channels?}` | 新视频；画幅/帧率/背景自动统一，无声段补静音 |
| `overlay` | 画中画 / 叠透明图 | `{base, overlay(视频或图片), out, x?, y?, width?, height?, mode?: fit\|fill\|stretch, opacity?=1.0, start?, end?\|duration?, in?}` | 新视频；保留底片音频；叠加窗口 `[start,end)` |
| `text` | drawtext 烧录标题/字幕（中文可） | `{in, out, items:[{text, start?, end?, position?: top\|center\|bottom\|topleft\|topright\|bottomleft\|bottomright, x?, y?, fontsize?, font?, fontcolor?, borderw?, bordercolor?, box?, boxcolor?, boxborderw?}]}` | 新视频；facts.items 为解析后的秒/帧/字号 |
| `subtitles` | 导出 SRT / 烧录字幕文件或 items（libass） | 导出：`{out(.srt), items:[{text, start, end}]}`；烧录：`{in, out(.mp4\|.mov\|.mkv), srt?(.srt 路径) \| ass?(.ass/.ssa 路径) \| items, force_style?}` | `.srt`（kind=`subtitle`）或烧录后的视频；烧录 facts: `subtitle_source{type,cues}, force_style`，verify.content `cues[]/outside[]` 像素差 |
| `frames` | 按时间点抽帧 PNG | `{in, out_dir, times:[秒…], prefix?="frame", overwrite?}` | 逐张 PNG 为 `out_dir/<prefix>_001.png…`（kind=image）；facts.files 含每张的 `time_s, frame, sha256, mae_vs_source_frame` |
| `audio_extract` | 抽音轨 | `{in, out(.wav\|.m4a\|.aac\|.mp3\|.flac\|.ogg\|.opus), stream_index?, copy?, bit_depth?(wav 16\|24), sample_rate?, channels?, audio_bitrate?}` | 音频；facts.mode `copy`\|`re-encode` |

`timeline_edit` 的 `ops`（按顺序执行，最后整体重开验证）：

| op | 关键字段 |
|---|---|
| `add_clip` | `track, media, start, in?, out?\|duration?, mode?: error(默认)\|overwrite\|insert, pip?, fit?, name?, id?, gain_db?, fade_in?, fade_out?, anim?` |
| `set_clip` | `clip: <id\|name\|{track, clip_index\|name\|id\|at}>, in?, out?, duration?, start?, name?, pip?, fit?, gain_db?, fade_in?, fade_out?, anim?, enabled?, mode?`（`anim: null` 清除；改 pip 会重新校验 anim；改 in/out 时同轨后面的片段整体平移） |
| `remove_clip` | `clip, mode?: lift(留空隙，默认)\|ripple(后面前移)` |
| `add_transition` | `after: <clip\|name>` 或 `at: <帧> + track`, `type?:"fade"(默认，即 dissolve)\|<xfade 名>`, `in_offset, out_offset, replace?`；report 带 `type` |
| `remove_transition` | `after` / `at` (+`track?`) |
| `add_track` / `remove_track` / `set_track` | `name, kind, index?` / `name, force?` / `name, enabled?, new_name?` |

## 时间线与 `.otio` 约定（自己构造或改时间线时要懂）

- 轨道在 OTIO Stack 里**自下而上**：先出现的在底（`V1` 底、`V2` 叠在上面）。`video` 轨只出画面、`audio` 轨只出声音；同一素材要声画都用，就同时放进 V 轨和 A 轨（演练里 V1 + A1 都用了 a.mp4 / b.mp4）。
- 片段字段：`track, media, start?(轨道上起点秒), in?(源入点秒), out?(源出点秒) | duration?(秒), name?, id?, pip?:{x,y,width,height,opacity?,mode?}, fit?: fit|fill|stretch, gain_db?(仅音频轨), fade_in?(音频淡入秒), fade_out?(音频淡出秒), anim?:{…}, transition_in?:{type, in_offset?, out_offset?}, enabled?`。`media` 可以是视频或图片（图片必须给 `duration`/`out`）。
- `timeline_build` 只能**追加**：`start` 小于该轨当前末尾会报错（要覆盖/插入用 `timeline_edit`）；`start` 大于末尾自动补 gap；不给 `start` 就接在轨末尾。显式 gap：`{"track":"V1","gap":1.0}`。
- 转场需要两侧素材有余量：前片段出点之后有 ≥ `out_offset` 的 handle，后片段入点之前有 ≥ `in_offset` 的预卷，否则报错（不会生成没余量的转场）。`type` 取规范转场名 `WB_TRANSITION_TYPES`，共 58 种 = ffmpeg `xfade` 的 58 个命名转场（transition 0..57；ffmpeg 的 `custom`(-1) 表达式转场未接；唯一改名：ffmpeg 原生 `dissolve` 像素溶解在本工作台叫 `pixel_dissolve`，`dissolve` 这个名字沿用旧语义 = 交叉淡化 → xfade `fade`）：`fade`, `wipeleft`, `wiperight`, `wipeup`, `wipedown`, `slideleft/right/up/down`, `circlecrop`, `rectcrop`, `distance`, `fadeblack`, `fadewhite`, `radial`, `smoothleft/right/up/down`, `circleopen`, `circleclose`, `vertopen`, `vertclose`, `horzopen`, `horzclose`, `pixel_dissolve`, `pixelize`, `diagtl/tr/bl/br`, `hlslice`, `hrslice`, `vuslice`, `vdslice`, `hblur`, `fadegrays`, `wipetl/tr/bl/br`, `squeezeh`, `squeezev`, `zoomin`, `fadefast`, `fadeslow`, `hlwind`, `hrwind`, `vuwind`, `vdwind`, `coverleft/right/up/down`, `revealleft/right/up/down`（完整表见 README / 源码 `WB_TRANSITION_TYPES`）；别名 `dissolve` / `cross_dissolve` / `crossfade` / `smpte_dissolve` → 规范化成 `fade`（显示名仍叫 dissolve），`pixel_dissolve`（别名 `pixel-dissolve` / `pixeldissolve`）→ `pixel_dissolve`（渲染用 xfade `dissolve`）。下划线可省（`wipe_left` → `wipeleft`）。未知类型报错。`summary` 的 transition 条目里有 `fx` = 规范名。
- `pip`：`x,y,width,height` 是画幅内的像素盒，`opacity` ∈ (0,1]，`mode` `fit`（默认等比留透明边）| `fill`（等比铺满后裁切）| `stretch`；仅视频轨可用。
- **`anim` 关键帧**（写进 clip metadata `central_video.anim`）：`{prop: [[t, v], [t, v, ease?], …]}`，也接受 `[t, v, ease]` 或 `{"t","v","ease"}`；`t` = 相对片段在时间线上起点（clip start）的**秒**，≥0 严格递增，最多 500 键；`ease` 作用于“本键 → 下一键”一段：`linear`（默认）| `ease_in` | `ease_out` | `ease_in_out` | `step`。
  - pip 视频片段：`x` / `y` / `width` / `height` / `opacity`；非 pip 视频片段：只 `opacity`；音频片段：只 `gain_db`（−120..60 dB，别名 `gain` / `volume_db`；属性别名 `w`/`h`）。
  - `width`/`height` ≥ 2，且 `pip.mode:"fill"` 时不允许动画尺寸（`fit`/`stretch` 可以）。
  - 音频 `fade_in`/`fade_out`（秒，≥0，≤ 片段时长）与 `anim.gain_db`、`gain_db` 可叠加；静音判定与电平读回按包络（`10^(g_db/20)` × 线性淡入淡出因子）计算。
- `.otio` 是标准 OpenTimelineIO JSON（Timeline → Stack → Track → Clip / Gap / Transition）；自定义信息在 metadata 命名空间 `central_video`（schema `central_video.1`：fps/fps_rational/width/height/sample_rate/channels/background、clip_id/kind/fit/pip/gain_db/fade_in/fade_out/anim；Transition 的 `type` = 规范转场名，`fade` 即 dissolve）。素材引用为绝对路径 `ExternalReference`。
- 所有时间入参一律**秒**，量化到时间线帧栅格；`timeline_inspect` 的 summary 同时给 `*_frames` / `*_s`。

## 例子（入参形状均来自演练里真跑过的步骤；路径换成你的）

**1) 读素材事实**

```powershell
& $PY $WB probe --args '{"in": "C:/work/a.mp4"}'
```

**2) 建多轨时间线**（V1：开场A → dissolve → 主体B；V2：透明 PNG 角标 pip + 画中画C pip fill；A1：原声A gain −3 dB + 原声B）→ 存成 `build.json` 用 `--args-file`：

```powershell
& $PY $WB timeline_build --args-file build.json
```

```json
{
  "out": "C:/work/tl_v1.otio", "name": "我的时间线", "fps": 30, "width": 640, "height": 360,
  "sample_rate": 48000, "channels": 2, "background": "#101820",
  "clips": [
    {"track": "V1", "media": "C:/work/a.mp4", "duration": 3.5, "name": "开场A", "id": "A"},
    {"track": "V1", "media": "C:/work/b.mp4", "in": 0.5, "duration": 2.5, "name": "主体B", "id": "B",
     "transition_in": {"type": "dissolve", "in_offset": 0.3, "out_offset": 0.3}},
    {"track": "V2", "media": "C:/work/logo.png", "start": 1.0, "duration": 2.0, "name": "角标LOGO", "id": "LOGO",
     "pip": {"x": 420, "y": 30, "width": 180, "height": 90, "opacity": 0.85}},
    {"track": "V2", "media": "C:/work/c.mp4", "start": 5.0, "duration": 1.5, "name": "画中画C", "id": "CP",
     "pip": {"x": 20, "y": 20, "width": 320, "height": 240, "mode": "fill"}},
    {"track": "A1", "media": "C:/work/a.mp4", "duration": 4.0, "name": "原声A", "id": "AA", "gain_db": -3},
    {"track": "A1", "media": "C:/work/b.mp4", "start": 4.5, "duration": 2.5, "name": "原声B", "id": "BA"}
  ]
}
```

**3) 读回结构 → 渲染成片 → 读回成片**

```powershell
& $PY $WB timeline_inspect --args '{"in": "C:/work/tl_v1.otio"}'
& $PY $WB render --args '{"in": "C:/work/tl_v1.otio", "out": "C:/work/tl_v1.mp4"}'
& $PY $WB probe --args '{"in": "C:/work/tl_v1.mp4"}'
```

渲染后 `verify.expected` 给时间线帧数/时长，`verify.readback` 给 ffprobe 读回的帧数/时长/流数/容器，`verify.content` 给抽帧 MAE 与音频窗口 RMS 比对结果。

**4) 改时间线（写新 `.otio`，原文件不动）→ 重渲**

```powershell
& $PY $WB timeline_edit --args-file edit.json
& $PY $WB render --args '{"in": "C:/work/tl_v2.otio", "out": "C:/work/tl_v2.mp4"}'
```

`edit.json`（改 B 入出点、删再加 dissolve、V1 尾部加 尾段C、角标移左下并降 opacity、裁音频）：

```json
{
  "in": "C:/work/tl_v1.otio", "out": "C:/work/tl_v2.otio",
  "ops": [
    {"op": "set_clip", "clip": "B", "in": 0.6, "out": 2.6},
    {"op": "remove_transition", "after": "B"},
    {"op": "add_transition", "after": "A", "in_offset": 0.2, "out_offset": 0.3},
    {"op": "add_clip", "track": "V1", "media": "C:/work/c.mp4", "start": 6.5, "duration": 1.5, "name": "尾段C", "id": "TAIL"},
    {"op": "set_clip", "clip": "LOGO", "pip": {"x": 20, "y": 250, "width": 120, "height": 60, "opacity": 0.6}, "name": "角标LOGO-左下"},
    {"op": "set_clip", "clip": "AA", "in": 0.5, "out": 3.5}
  ]
}
```

**5) 进阶：多类型转场 + 关键帧动画 + 音频淡入淡出/增益包络**（演练 v3，`--args-file build_v3.json`）：

```json
{
  "out": "C:/work/tl_v3.otio", "name": "进阶v3", "fps": 30, "width": 640, "height": 360,
  "sample_rate": 48000, "channels": 2, "background": "#101820",
  "clips": [
    {"track": "V1", "media": "C:/work/a.mp4", "duration": 2.5, "name": "开场A", "id": "A"},
    {"track": "V1", "media": "C:/work/b.mp4", "in": 0.5, "duration": 2.5, "name": "主体B", "id": "B",
     "transition_in": {"type": "wipeleft", "in_offset": 0.3, "out_offset": 0.3}},
    {"track": "V1", "media": "C:/work/c.mp4", "in": 0.5, "duration": 2.0, "name": "尾段C", "id": "C",
     "transition_in": {"type": "circleopen", "in_offset": 0.25, "out_offset": 0.25}},
    {"track": "V2", "media": "C:/work/logo.png", "start": 0.5, "duration": 2.5, "name": "移动角标", "id": "MOVE",
     "pip": {"x": 30, "y": 30, "width": 160, "height": 80},
     "anim": {"x": [[0, 0], [2.5, 320]], "y": [[0, 0], [1.25, 180], [2.5, 0]],
              "opacity": [[0, 0], [0.4, 1], [2.0, 1], [2.5, 0.5]],
              "width": [[0, 160], [2.5, 240]], "height": [[0, 80], [2.5, 120]]}},
    {"track": "A1", "media": "C:/work/a.mp4", "duration": 2.5, "name": "淡入A", "id": "FA", "gain_db": -3, "fade_in": 0.8},
    {"track": "A1", "media": "C:/work/b.mp4", "in": 0.5, "start": 2.5, "duration": 2.5, "name": "包络B", "id": "EB",
     "anim": {"gain_db": [[0, -18], [1.25, 0, "ease_in_out"], [2.5, -18]]}, "fade_out": 0.5},
    {"track": "A1", "media": "C:/work/a.mp4", "start": 5.0, "duration": 2.0, "name": "尾A", "id": "TA"}
  ]
}
```

```powershell
# 渲染 + 总增益 −2 dB + loudnorm −16 LUFS（传 loudnorm 时音频电平/静音内容检查跳过并在 content_note 注明）
& $PY $WB render --args '{"in": "C:/work/tl_v3.otio", "out": "C:/work/tl_v3_loudnorm.mp4", "master_gain_db": -2, "loudnorm": -16}'

# 事后改动画/淡化：timeline_edit 的 set_clip 也认 anim（null 清除）、fade_in、fade_out；add_transition 认 type
# {"op": "set_clip", "clip": "MOVE", "anim": {"opacity": [[0, 1], [1.0, 0.2, "ease_in_out"], [2.0, 1]]}}
# {"op": "add_transition", "after": "C", "type": "slideleft", "in_offset": 0.2, "out_offset": 0.2}
```

**6) 字幕：导出 SRT / 烧录 SRT 或 items**

```powershell
# 导出：两条字幕 → cues.srt（重新解析逐条核对）
& $PY $WB subtitles --args-file subs_export.json
# subs_export.json: {"out": "C:/work/cues.srt", "items": [{"text": "第一句 字幕", "start": 0.5, "end": 2.0}, {"text": "Second cue 第二行", "start": 2.2, "end": 3.5}]}

# 烧录已有 SRT / ASS：保留音频，逐句窗口内像素变化 ≥30、窗口外 ≤10
& $PY $WB subtitles --args '{"in": "C:/work/a.mp4", "out": "C:/work/subs_srt.mp4", "srt": "C:/work/cues.srt"}'
& $PY $WB subtitles --args '{"in": "C:/work/a.mp4", "out": "C:/work/subs_ass.mp4", "ass": "C:/work/style.ass"}'

# 直接烧 items + 样式（force_style 用 libass 语法；不能含单引号/换行；字体需系统已装）
& $PY $WB subtitles --args-file subs_burn.json
# subs_burn.json: {"in": "C:/work/a.mp4", "out": "C:/work/subs_items_style.mp4", "items": [...同上...], "force_style": "FontName=Microsoft YaHei,FontSize=26,Outline=1"}
```

**7) 单步动作**

```powershell
# 截取 1.0–3.0s（默认重编码帧精确；加 "copy": true 则流复制、关键帧对齐）
& $PY $WB cut --args '{"in": "C:/work/a.mp4", "out": "C:/work/cut.mp4", "start": 1.0, "end": 3.0}'

# 拼接 ≥2 段（画幅/帧率/音频自动统一）
& $PY $WB concat --args '{"inputs": ["C:/work/cut.mp4", "C:/work/b.mp4"], "out": "C:/work/concat.mp4"}'

# 视频画中画：1.0s 起 1.5s，叠进 200x112 的盒子
& $PY $WB overlay --args '{"base": "C:/work/a.mp4", "overlay": "C:/work/b.mp4", "out": "C:/work/pip.mp4", "x": 400, "y": 20, "width": 200, "height": 112, "start": 1.0, "duration": 1.5}'

# 叠透明 PNG（opacity 0.85）
& $PY $WB overlay --args '{"base": "C:/work/a.mp4", "overlay": "C:/work/logo.png", "out": "C:/work/logo.mp4", "x": 420, "y": 30, "width": 180, "height": 90, "opacity": 0.85, "start": 1.0, "duration": 1.5}'

# 烧录中文字幕（drawtext；两条；含 box 底框）
& $PY $WB text --args-file text.json
# text.json 的 items：
# [{"text": "原场 · 视频工作台 演练", "start": 0.5, "end": 2.5, "position": "top", "fontsize": 40, "fontcolor": "white", "borderw": 2, "bordercolor": "black"},
#  {"text": "字幕演练 Subtitle 640x360", "start": 1.0, "end": 3.0, "position": "bottom", "fontsize": 26, "fontcolor": "yellow", "box": true, "boxcolor": "black@0.5"}]

# 抽帧 PNG → out_dir/tl_v1_001.png …
& $PY $WB frames --args '{"in": "C:/work/tl_v1.mp4", "out_dir": "C:/work/frames", "times": [0.5, 2.0, 4.2, 6.0], "prefix": "tl_v1"}'

# 抽音轨：WAV（重编码 pcm_s16le / 48k） / m4a（流复制）
& $PY $WB audio_extract --args '{"in": "C:/work/tl_v1.mp4", "out": "C:/work/tl_v1_audio.wav"}'
& $PY $WB audio_extract --args '{"in": "C:/work/c.mp4", "out": "C:/work/c_audio.m4a", "copy": true}'
```

## 限制 / 不做

- 视频编码 `libx264` / `libx265` / `prores_ks`；音频编码 `aac` / `pcm_s16le` / `pcm_s24le` / `none`；容器 `mp4` / `mov` / `mkv`。
- 转场：58 种规范名 = ffmpeg `xfade` 的 58 个命名转场（`dissolve` 别名 → `fade` 交叉淡化；ffmpeg 原生 `dissolve` → `pixel_dissolve`；`custom` 表达式转场未接），需素材余量；一次只能一个转场在渲染。
- 关键帧动画只有 5 种缓动（`linear / ease_in / ease_out / ease_in_out / step`），不是任意贝塞尔；视频只动画 pip 盒（x/y/width/height）与 opacity，音频只动画 `gain_db`；每片段 ≤500 键；`width/height` 动画不能配 `pip.mode:"fill"`。
- 混音声道上限 2（mono/stereo）；`loudnorm` 单遍；`master_gain_db`、`fade_in/fade_out`、`anim.gain_db` 可叠加。
- 字幕：导出只写 SRT；烧录支持 SRT/ASS/items，样式靠 libass `force_style` 字符串（不支持单引号/换行），字体依赖系统已装字体；`subtitles` 与 `text` 不能在同一次渲染里组合。`text` 中文依赖 `C:/Windows/Fonts/msyhbd.ttc`（可用 item 的 `font` 指定其它字体）。
- **没有 After Effects**：本机未安装 AE；不产出 `.aep`、不操作 AE 原生对象。原生可编辑源是 `.otio`。
- 未做：口型/lip-sync（需外部模型/仓库，如情报库里的 waifu-method、mmdance；本机未接）、多机位、HDR/色彩管理、GPU 硬件编码（nvenc 未接）、>2 声道混音、双遍 loudnorm。
- `render` 等动作同步阻塞（几秒到几十秒）；大时间线请预留超时或放后台跑。
- 不需要也不要 `pip install`（本机已有 opentimelineio 0.18.1、numpy 2.4.6、ffmpeg 9.1-full）。

## 证据与源码

- 演练证据：`C:/中枢核心/中央/档案馆/evidence/video-wb/` —— `manifest.json`（24 步、全部文件 sha256；其中 18–24 步覆盖 wipeleft/circleopen 转场、pip 关键帧动画、音频 fade/包络、master_gain_db+loudnorm、SRT 导出、SRT/items 烧录）、`README.md` 总表、`steps/<id>.args.json` + `<id>.out.json`（wb.py 原样 stdout）、`inputs/`、`outputs/`（含 `outputs/drill/tl_v3.otio` / `tl_v3.mp4` / `tl_v3_loudnorm.mp4`、`outputs/extras/cues.srt` / `subs_srt.mp4` / `subs_items_style.mp4`）。复现：`"C:/Program Files/Python311/python.exe" "C:/中枢核心/中央/能力库/workbenches/video/otio-ffmpeg/tests/drill.py"`（约 50–60 秒，重建证据；运行时 cwd 不要停在证据目录里）。
- 契约测试：`tests/test_wb.py`（unittest，75 项，约 2.5 分钟）。
- 详细参数 / 返回字段 / verify 检查名：同目录 `README.md`；动作表：`workbench.json` 或 `wb.py --list-actions`。
