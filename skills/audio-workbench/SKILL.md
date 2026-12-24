---
name: audio-workbench
description: 音频工作台（audio.ffmpeg-reaper）——本机单文件 CLI（wb.py，14 个动作）+ ffmpeg 9.1 + REAPER 7.85 无头批渲染：探测音频/视频的规格与 EBU R128 响度（probe），转码/改采样率/声道/位深（convert），按时间精确裁切（trim），拼接与交叉淡化（concat，1–8 声道），淡入淡出（fade），多轨混音（mix：每轨增益/延迟/声像或 channel_map，输出 mono/stereo/5.1 等 1–8 声道），两遍 loudnorm 响度归一（loudnorm），从视频抽音轨（extract），静音检测（silence）与去静音（desilence），波形图/频谱图 PNG（waveform / spectrogram），生成原生 .rpp 工程（reaper_project，支持 JSFX 效果链与 VOLENV2 音量包络），REAPER 批渲染 WAV（reaper_render）。需要处理 wav/mp3/flac/ogg/opus/m4a 等音频、测响度、混音到 5.1、去静音、出波形或频谱图、把 .rpp 渲染成音频时使用。不做 TTS、语音转写、VST 插件、VAD/说话人切分（TTS/ASR/效果器见 pytools 的 pt.py）。
---

# 音频工作台 · audio-workbench

- 入口（绝对路径）：`C:/中枢核心/中央/能力库/workbenches/audio/ffmpeg-reaper/wb.py`（单文件 CLI；不联网、不调用模型、不读 `线路/私库/`）
- 契约：同目录 `workbench.json`（14 个动作的 input/output/verify + `limits` + `requires`）、`README.md`（每个动作的参数、读回方式、REAPER 实测记录）
- 证据：`C:/中枢核心/中央/档案馆/evidence/audio-wb/manifest.json`（证据等级 `worked`：27/27 步 ok 且 verify.ok，90 个文件 sha256；契约测试 `C:/中枢核心/中央/施工/音频工作台/test_wb.py` 28 个 unittest）
- 运行环境：`C:/Program Files/Python311/python.exe`（Python 3.11.4）；ffmpeg / ffprobe 9.1-full（`D:/video-studio/bin`，在 PATH 上；wb.py 找不到时回退该目录）；REAPER 7.85（`D:/DAW/reaper.exe`，仅 `reaper_render` 用）
- 动作（14）：`probe` `convert` `trim` `concat` `fade` `mix` `loudnorm` `extract` `silence` `desilence` `waveform` `spectrogram` `reaper_project` `reaper_render`（另 `list`、`--list-actions`、`--help`）

## 何时用

- 测一段音频/视频的规格与响度：时长、采样率、声道、编解码、码率，EBU R128 integrated LUFS / LRA / true peak → `probe`
- 转格式、改采样率/声道/位深/码率、加简单滤镜（`af`）→ `convert`
- 精确裁出某一段；截掉尾巴；按秒裁 → `trim`
- 把多段首尾拼起来，或带交叉淡化拼接；目标声道 1–8（mono/stereo/2.1/quad/5.0/5.1/6.1/7.1）→ `concat`
- 淡入/淡出（可选曲线）+ 增益 → `fade`
- 多轨混音：每轨增益（dB）、延迟（ms/s）、声像（pan）或显式声道映射 `channel_map`；输出 channels 1–8（默认立体声；5.1 = channels 6 + 每轨 channel_map）→ `mix`
- 把响度归一到目标 LUFS / 真峰值（播客 −16 LUFS、平台 −14 LUFS 等），两遍实测 → `loudnorm`
- 从 mp4/mov/mkv 等视频里抽音轨（重编码或 `copy=true` 直拷）→ `extract`
- 找出音频里的静音区间（阈值/最短时长可调，与 ffmpeg silencedetect 交叉核对）→ `silence`
- 剪掉静音段得到更紧凑的音频（可留余量 pad_s、剪口淡边 fade_ms、可选保留首尾静音）→ `desilence`
- 出波形图 PNG、频谱图 PNG（给报告、封面、核对素材）→ `waveform` / `spectrogram`
- 生成可编辑的原生 REAPER 工程 `.rpp`（轨道/片段/增益/声像；可选每轨 JSFX 效果链 `fx` 与 VOLENV2 音量包络 `envelope`）→ `reaper_project`
- 无头批渲染 `.rpp` → WAV（24-bit，读回验证）→ `reaper_render`（先看下面「REAPER 限制与风险」）

### 何时不用（交叉引用 pytools）

- 文本转语音（TTS）、语音转写/字幕（ASR）、VST3/AU 效果器链、PDF 表格抽取、OCR、任意格式→Markdown、网页正文抽取等不在本工作台。相关 pip 包已装（见文末「相关能力」），由 pytools 组统一封装在 `C:/中枢核心/中央/能力库/tools/pytools/pt.py`（以该处实物为准；未就绪时对应库可直接 import）。本工作台不重复封装。
- 静音检测/去静音/VAD、字幕与时间码对齐、5.1/多声道混音、MIDI/自动化包络渲染：本工作台不做。

## 调用

```powershell
# 绝对路径；JSON 用单引号包住（PowerShell 与 bash 通用）
& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\workbenches\audio\ffmpeg-reaper\wb.py' --list-actions
& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\workbenches\audio\ffmpeg-reaper\wb.py' probe --args '{"in":"C:/tmp/aud/in.wav"}'
```

```bash
# bash 同等写法（python 在 PATH 上即 3.11.4）
"C:/Program Files/Python311/python.exe" -B -X utf8 "C:/中枢核心/中央/能力库/workbenches/audio/ffmpeg-reaper/wb.py" trim --args '{"in":"C:/tmp/aud/in.wav","out":"C:/tmp/aud/out.wav","start":1.0,"duration":2.0}'
```

- 参数 JSON 的三种传法：`--args '<json>'`、`--args-file <path>`、`--args -`（从 stdin 读）；不传时若 stdin 不是 tty 也会读 stdin。顶层必须是 JSON 对象。
- 输入路径用 `in`（也认 `input` / `path`），输出用 `out`（也认 `output`）；相对当前目录或绝对路径均可。JSON 里 Windows 反斜杠要写 `\\`，建议直接用 `/`。
- 动作发现：`wb.py --list-actions`（机器可读 JSON，含 14 个动作的 desc/input/output/verify、limits、requires）或 `wb.py list`（既有输出，未改）。

## 返回契约

stdout 恰好一个 JSON（UTF-8，`allow_nan=False`），退出码 `ok=true → 0`，`ok=false → 1`（失败时 stdout 仍是完整 JSON）：

```json
{
  "ok": true,
  "artifacts": [{"path": "C:/…/out.wav", "sha256": "…", "kind": "audio", "bytes": 12345}],
  "facts": {"…": "…"},
  "verify": {"method": "…", "checks": {"…": true}, "ok": true},
  "error": null
}
```

- `ok` 恒等于 `verify.ok`；验证不过 → `ok=false`，`error="verification failed: <未通过的检查名>"`。
- 可预期错误（参数错、输入不存在、ffmpeg 失败等）：`ok=false, artifacts=[], error="<消息>"`，退出码 1。
- **只写新文件**：`out` 已存在且未传 `"overwrite": true` → 拒绝（`output already exists: …`）；`out` 与任一输入相同 → 一律拒绝（`output path equals input path`）。原件不会被覆盖。
- 每个动作都**真实读回产物**后才报 ok：ffprobe 规格/时长、ffmpeg `volumedetect` / `ebur128` 电平与响度、numpy 逐样本比对、PIL 读图、soundfile/FFT 交叉核对。`verify.checks` 是逐项布尔，`verify.method` 写明读回手段。
- `artifacts[].path` 是绝对路径，可直接给流程 runner 的 `$step.<id>.artifacts[0].path`；`kind` 取 `audio` / `image` / `reaper-project`。
- 变更型动作的 `facts.command` 保留完整 ffmpeg / REAPER 命令行，可复现。

### `--list-actions`（只读）

```json
{"ok": true, "action": "list-actions", "id": "audio.ffmpeg-reaper", "name": "音频工作台（ffmpeg 音频处理 + REAPER 无头批渲染）",
 "domain": "audio", "version": "1.0.0", "evidence": "worked", "entry": "wb.py", "invocation": "…", "protocol": "…",
 "readme": "README.md", "skill": "SKILL.md", "skill_name": "audio-workbench", "count": 12,
 "actions": [{"name": "probe", "desc": "…", "input": "{in}", "output": "…", "verify": "…"}],
 "requires": {"…": "…"}, "limits": ["…"]}
```

必须单独使用；与动作名、`--list`、`--args`、`--args-file` 同用 → `ok=false`，退出码 1。输出形状与 `modeling.blender`、`research.docs` 工作台一致。

## 动作一览

| 动作 | 输入（`--args`） | 产物 | verify 怎么读回 |
|---|---|---|---|
| `probe` | `{in, loudness?}`（`loudness` 默认 true） | 无（facts 即结果） | ffprobe + ffmpeg ebur128 |
| `convert` | `{in, out, sample_rate?, channels?, bit_depth?, bitrate?, quality?, codec?, af?, overwrite?}` | 新音频文件 | ffprobe 读回时长/采样率/声道/编码 + volumedetect |
| `trim` | `{in, out, start?=0, duration\|end（二选一，必填）, bit_depth?, sample_rate?, channels?, codec?, overwrite?}` | 新音频文件 | ffprobe 时长 + 与输入逐样本比对 + FFT 主频 |
| `concat` | `{inputs:[…≥2], out, sample_rate?, channels?(1..8), crossfade?, bit_depth?, codec?, overwrite?}` | 新音频文件 | ffprobe 时长 + 与输入拼接逐样本比对 |
| `fade` | `{in, out, fade_in?=0, fade_out?=0, curve?="tri", gain_db?, bit_depth?, codec?, overwrite?}` | 新音频文件 | 首尾归零、淡区 RMS 衰减、中段逐样本不变、时长不变 |
| `mix` | `{tracks:[{in, gain_db?=0, pan?=0, delay_ms?\|delay_s?, channel_map?}], out, channels?(1..8)=2, sample_rate?=48000, bit_depth?=24, normalize?=false, overwrite?}` | 新音频文件（1–8 声道） | numpy 重建期望混音逐样本比对 + ffprobe + 削波统计 |
| `loudnorm` | `{in, out, target_i?=-14, target_tp?=-1.0, target_lra?=11, sample_rate?, bit_depth?=24, dual_mono?, tolerance_lu?=0.5, tolerance_tp?=0.3, overwrite?}` | 新音频文件 | ffmpeg ebur128 读回 integrated LUFS / true peak 对照目标 |
| `extract` | `{in, out, stream_index?\|audio_stream?=0, copy?=false, sample_rate?, channels?, bit_depth?, bitrate?, codec?, overwrite?}` | 新音频文件 | ffprobe 读回：无视频流、单音轨、时长/规格对照源音轨 |
| `silence` | `{in, threshold_db?=-50, min_duration?=0.3, frame_ms?=10}`（别名 `noise_db` / `min_silence_s`） | 无（facts 即结果：intervals） | numpy 逐帧峰值重算 + ffmpeg silencedetect 交叉核对 |
| `desilence` | `{in, out, threshold_db?=-50, min_duration?=0.3, frame_ms?=10, pad_s?=0.05, fade_ms?=5, remove_head?=true, remove_tail?=true, bit_depth?, codec?, overwrite?}` | 新音频文件 | numpy 重建期望输出逐样本比对 + 输出端静音复检 |
| `waveform` | `{in, out(.png), width?=1200, height?=240, color?="#2E86DE", scale?="lin", split_channels?, filter?="peak", draw?="scale", overwrite?}` | PNG | PIL 读回尺寸/模式/着色像素占比 + numpy 电平 |
| `spectrogram` | `{in, out(.png), engine?="ffmpeg", width?=1200, height?=512, scale?="log", color?="intensity", fscale?="lin", legend?=true, f_start?, f_stop?, drange?, n_fft?=2048, hop_length?=512, y_axis?="log", cmap?="magma", overwrite?}` | PNG | PIL 读回尺寸/内容 + numpy FFT 主频 |
| `reaper_project` | `{out(.rpp), tracks:[{in, position?, length?, gain_db?, pan?, name?, fx?:[name\|{name,params?,bypass?}], envelope?:[[t,gain],…]\|{points,unit}}], sample_rate?=48000, channels?=2, overwrite?}` | `.rpp` 工程（纯文本） | 回读文本：头/轨数/片段数/FILE 引用/FXCHAIN JS 块/VOLENV2 包络点 |
| `reaper_render` | `{project(.rpp), out_dir, name?, channels?=2, srate?=48000, bounds?="project", timeout_s?=120, audio_config?="dummy", cfgfile?, reaper_exe?, allow_existing_instance?=false, overwrite?}` | 渲染 `{name}.wav`（24-bit）+ 准备好的 `{name}.render.rpp` 副本 | ffprobe 读回 24-bit/采样率/声道/时长 + volumedetect + ebur128 + 可见窗口/前台窗口采样 |

（更细的参数语义与默认值见同目录 `README.md` 与 `workbench.json`。）

## 示例

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$WB = 'C:\中枢核心\中央\能力库\workbenches\audio\ffmpeg-reaper\wb.py'

# 1) 探测规格 + 响度（视频也可以）
& $PY -B -X utf8 $WB probe --args '{"in":"D:/素材/voice.wav"}'

# 2) 转成 44.1 kHz 单声道 16-bit FLAC；再转 mp3 192k
& $PY -B -X utf8 $WB convert --args '{"in":"D:/素材/voice.wav","out":"C:/tmp/aud/voice.flac","sample_rate":44100,"channels":1,"bit_depth":16}'
& $PY -B -X utf8 $WB convert --args '{"in":"D:/素材/voice.wav","out":"C:/tmp/aud/voice.mp3","bitrate":"192k"}'

# 3) 裁切：从 1.0 s 起取 2.0 s；或 start=0.5, end=3.0
& $PY -B -X utf8 $WB trim --args '{"in":"D:/素材/voice.wav","out":"C:/tmp/aud/seg.wav","start":1.0,"duration":2.0}'

# 4) 拼接（两段）+ 0.1 s 交叉淡化
& $PY -B -X utf8 $WB concat --args '{"inputs":["C:/tmp/aud/a.wav","C:/tmp/aud/b.wav"],"out":"C:/tmp/aud/ab.wav","crossfade":0.1}'

# 5) 淡入 0.3 s / 淡出 0.5 s（tri 曲线）+ 增益 -3 dB
& $PY -B -X utf8 $WB fade --args '{"in":"C:/tmp/aud/ab.wav","out":"C:/tmp/aud/ab_fade.wav","fade_in":0.3,"fade_out":0.5,"curve":"tri","gain_db":-3}'

# 6) 多轨混音：人声居中、伴奏偏右并延迟 120 ms、−6 dB
& $PY -B -X utf8 $WB mix --args '{"tracks":[{"in":"C:/tmp/aud/voice.wav","gain_db":0,"pan":0.0},{"in":"C:/tmp/aud/bgm.wav","gain_db":-6,"pan":0.4,"delay_ms":120}],"out":"C:/tmp/aud/mix.wav"}'

# 7) 响度归一：−16 LUFS，真峰值 −1.5 dBTP（两遍）
& $PY -B -X utf8 $WB loudnorm --args '{"in":"C:/tmp/aud/mix.wav","out":"C:/tmp/aud/mix_norm.wav","target_i":-16,"target_tp":-1.5}'

# 8) 从视频抽音轨（重编码为 wav；或 copy=true 直拷到 m4a）
& $PY -B -X utf8 $WB extract --args '{"in":"D:/素材/clip.mp4","out":"C:/tmp/aud/clip.wav"}'

# 9) 波形图 / 频谱图 PNG
& $PY -B -X utf8 $WB waveform --args '{"in":"C:/tmp/aud/mix_norm.wav","out":"C:/tmp/aud/wave.png","width":1200,"height":240}'
& $PY -B -X utf8 $WB spectrogram --args '{"in":"C:/tmp/aud/mix_norm.wav","out":"C:/tmp/aud/spec.png","engine":"ffmpeg","scale":"log"}'

# 10) 生成 .rpp 工程 → REAPER 批渲染（先读「REAPER 限制与风险」）
& $PY -B -X utf8 $WB reaper_project --args '{"out":"C:/tmp/aud/proj.rpp","tracks":[{"in":"C:/tmp/aud/voice.wav","gain_db":-6,"pan":0.0,"position":0.0},{"in":"C:/tmp/aud/bgm.wav","gain_db":-6,"pan":0.0,"position":1.0}]}'
& $PY -B -X utf8 $WB reaper_render --args '{"project":"C:/tmp/aud/proj.rpp","out_dir":"C:/tmp/aud/render","name":"mix","channels":2,"srate":48000}'

# 11) 5.1 混音：channels=6 + 每轨 channel_map（声道名 → 线性增益）；mono 输出用 channels=1
& $PY -B -X utf8 $WB mix --args '{"tracks":[{"in":"C:/tmp/aud/voice.wav","gain_db":-6,"channel_map":{"FL":0.5,"FR":0.5}},{"in":"C:/tmp/aud/bgm.wav","gain_db":-3,"channel_map":{"FC":0.7,"LFE":0.2,"BL":0.3,"BR":0.3}}],"out":"C:/tmp/aud/mix_5_1.wav","channels":6}'

# 12) 静音检测 → 去静音（输出更紧凑；pad_s 留余量、fade_ms 防爆音）
& $PY -B -X utf8 $WB silence --args '{"in":"C:/tmp/aud/mix_norm.wav","threshold_db":-50,"min_duration":0.3}'
& $PY -B -X utf8 $WB desilence --args '{"in":"C:/tmp/aud/mix_norm.wav","out":"C:/tmp/aud/mix_norm_trim.wav","pad_s":0.05,"fade_ms":5}'

# 13) REAPER 工程带 JSFX 效果链 + 音量包络，再渲染（JSFX 名相对 D:/DAW/Effects；包络为线性增益点）
& $PY -B -X utf8 $WB reaper_project --args '{"out":"C:/tmp/aud/fxenv.rpp","tracks":[{"in":"C:/tmp/aud/voice.wav","gain_db":0,"fx":[{"name":"utility/volume_pan","params":[-12,0,0]}],"envelope":[[0,1.0],[1.0,0.25]]}]}'
& $PY -B -X utf8 $WB reaper_render --args '{"project":"C:/tmp/aud/fxenv.rpp","out_dir":"C:/tmp/aud/render_fx","name":"fxenv"}'
```

返回示例（`trim`，节选；`bytes`/`sha256` 以实际返回为准）：

```json
{"ok": true, "artifacts": [{"path": "C:\\tmp\\aud\\seg.wav", "sha256": "…", "kind": "audio", "bytes": 12345}],
 "facts": {"input": "…", "start_s": 1.0, "end_s": 3.0, "duration_s": 2.0, "clamped": false, "input_duration_s": 5.0,
           "output_duration_s": 2.0, "filter": ["atrim=start=1.0:end=3.0", "asetpts=PTS-STARTPTS"], "command": ["…"]},
 "verify": {"ok": true, "method": "…", "checks": {"duration_ok": true, "pcm_match": true, "…": true}, "…": "…"},
 "error": null}
```

## 参数与行为要点

- **输出格式由 `out` 扩展名决定**：`wav`（默认 24-bit `pcm_s24le`；`bit_depth` 16/24/32/32f）、`flac`（16/24）、`mp3`（默认 192k，或 `quality` → `-q:a`）、`ogg`（默认 q5）、`opus`（默认 128k）、`m4a`/`aac`（默认 192k）、`aiff`（默认 16-bit）、`w64`。也可显式给 `codec`（ffmpeg 编码器名）。
- **`probe`**：`facts` 含 `path, sha256, size_bytes, format_name, duration_s, bit_rate, audio_streams[…], video_streams[…], loudness{integrated_lufs, threshold_lufs, lra_lu, true_peak_dbtp}`。无音频流时不报响度；输入不存在 → `ok=false`。
- **`convert`**：`af` 可追加任意 ffmpeg `-af` 滤镜串（如 `"highpass=f=80"`、`"loudnorm=I=-16:TP=-1.5"`）；`sample_rate` / `channels` / `bit_depth` / `bitrate` / `quality` 均可选。
- **`trim`**：`start` 默认 0；`duration` 与 `end` 二选一（都给 → 报错）。超出输入结尾会自动截到结尾并在 `facts.clamped=true` 记明；`start` 超过时长 → 报错。
- **`concat`**：至少 2 段；目标采样率默认取第一段；`channels` 1..8（mono/stereo/2.1/quad/5.0/5.1/6.1/7.1；默认取各段最大声道数）；`crossfade` 秒数（可选，acrossfade，6 声道可用）。输入声道数 ≠ 目标时由 ffmpeg 默认矩阵重混（此时不做逐样本比对）。
- **`fade`**：`curve` 取 ffmpeg afade 曲线名（默认 `tri`；另有 `qsin/esin/hsin/log/ipar/qua/cub/squ/cbr/par` 等）；`gain_db` 可选。
- **`mix`**：`channels` 1..8（默认 2）。`channels=2` 且未给 `channel_map`：`tracks[].pan` ∈ [−1, 1]，mono 轨等功率声像、stereo 轨线性平衡（既有行为，未改）。`channel_map`（任何 channels 可用，与 `pan` 互斥）：dict（键为声道名 `FL/FR/FC/LFE/BL/BR/…` 或下标，未列出的为 0）或长度 = channels 的 list；每个输出声道一个线性增益，mono 源写数字 `g`（`g·c0`），stereo 源写 `[gl, gr]`（`gl·c0+gr·c1`）或数字 `g`。`channels=1` 未给 map 时 mono 直通、stereo 取 `0.5·L+0.5·R`。`channels>2` 未给 map 时要求源声道数 == channels（直通），否则报错。`delay_ms`/`delay_s` 二选一；`normalize=false`（默认）线性求和，固定点位深下溢出会被饱和并在 `facts.clipping` 记明；`sample_rate` 默认 48000，`bit_depth` 默认 24。`verify` 按每轨映射逐声道逐样本比对。
- **`loudnorm`**：两遍（先测 `input_i/input_tp/input_lra/input_thresh`，再按实测值归一到目标）；范围：`target_i` ∈ [−70, −5]、`target_tp` ∈ [−9, 0]、`target_lra` ∈ [1, 50]；`verify` 用 ffmpeg `ebur128` 读回 integrated LUFS 与 true peak 对照目标（容差 `tolerance_lu=0.5`、`tolerance_tp=0.3`）。
- **`extract`**：`stream_index`（别名 `audio_stream`，默认 0）选第几条音轨；`copy=false`（默认）按输出扩展名重编码，`copy=true` 直拷码流（容器要兼容，如 mp4 → m4a）。
- **`silence`**：按帧（默认 10 ms）取 `max |sample|`（跨声道最大），低于 `threshold_db`（默认 −50 dBFS）记为静音帧，合并后只保留 ≥ `min_duration`（默认 0.3 s）的段；与 `ffmpeg silencedetect=noise=<thr>dB:d=<min_dur>` 交叉核对（`verify.checks.ffmpeg_crosscheck`）。`facts.intervals[{start_s,end_s,duration_s}]`、`count`、`total_silence_s`、`non_silent_s`。只读，无产物。
- **`desilence`**：用同样的检测取静音区间 → 补集为保留段 → 每段向静音侧扩 `pad_s`（默认 0.05 s，重叠合并）→ numpy 按样本边界拼接并在非原文件边界的剪口加 `fade_ms`（默认 5 ms）线性淡边 → `ffmpeg -f f32le` 管道编码。`remove_head`/`remove_tail=false` 时保留首/尾静音。保留输入采样率/声道数（改采样率/声道用 `convert`）。`verify`：ffprobe + 重建期望输出逐样本比对（无损 `pcm_match`）+ 输出端静音复检 `silence_reduced`；`facts.kept_segments`、`removed_silence_s`、`output_silence`。
- **`waveform`**：ffmpeg `showwavespic`；`scale` ∈ lin/log/sqrt/cbrt；`filter` ∈ peak/average；`draw` ∈ scale/full；`split_channels=true` 左右声道分开画。
- **`spectrogram`**：`engine="ffmpeg"`（`showspectrumpic`，默认；`legend=true` 时画布在 `width/height` 上另加 +284/+128 px 图例区；`height` 需为 2 的幂）或 `engine="librosa"`（STFT + matplotlib，带频率/时间轴；需要 librosa + matplotlib）。`scale` / `fscale` / `color` / `f_start` / `f_stop` 等见 README。
- **`reaper_project`**：生成可编辑原生 `.rpp`（纯文本，`<REAPER_PROJECT …>`，每轨 `<TRACK>`、每个片段 `<ITEM>`、`FILE` 为输入音频的绝对路径、WAV 24-bit 渲染配置）。`tracks[].in` 必须是存在的音频文件；`position` 秒（默认 0）、`length` 秒（默认取源时长）、`gain_db`、`pan`(−1…1)、`name`。
  - `fx`（可选列表）：JSFX 效果链，元素为 REAPER 自带 `Effects/` 下的 JSFX 名（如 `"utility/volume_pan"`，`.jsfx` 可省）或 `{name, params?, bypass?}`（`params` 为滑块值数组）；名字不存在 → 报错 `JSFX effect not found`。写成 `<FXCHAIN>`：每个 FX 一行 `BYPASS 0|1 0 0` + `<JS <名> "">` + 一行滑块值 + `>` + `MULTIFXLINK/FLOATPOS/FXID/WAK`。仅 JSFX，不支持 VST/VSTi。
  - `envelope`（可选）：轨道音量包络 `<VOLENV2>`（线性增益）：`[[t, gain], …]` 或 `{points, unit:"linear"|"db"}`，至少 2 点、时间递增；渲染按时间线性插值、末点后保持。实测 0 s→1.0、1 s→0.25 与期望逐 0.5 s 窗口差 < 0.25 dB。
- **`reaper_render`**：见下节；产物是 `out_dir/{name}.wav` 与 `out_dir/{name}.render.rpp`（实际送进 REAPER 的副本，`kind="reaper-project"`）；`name` 默认取工程文件名（stem）。工程里的 JSFX 效果链 / VOLENV2 包络随渲染生效（`facts.stock_effects_linked` 记临时目录 Effects 联接方式）。

## REAPER 限制与风险（`reaper_render`）

- **默认 `audio_config="dummy"`**：wb.py 在系统临时目录自建最小配置（`[REAPER] renderclosewhendone=4` / `[audioconfig] mode=4 dummy_srate=48000 dummy_blocksize=1024`，Dummy Audio），以 `-cfgfile` 传入本次进程；并在该临时目录建目录联接 `Effects` → `<REAPER 目录>/Effects`（只读引用 REAPER 自带 JSFX，失败则复制一份约 1.5 MB），使 `.rpp` 里的 JSFX 效果链可加载（`facts.stock_effects_linked="junction"|"copy"|null`）。清理时先 `os.rmdir` 删联接本身再删目录（`facts.temp_cfg_dir_removed=true`）。**不读取、不复制、不修改 `D:/DAW` 的 ini / Effects**（前后 sha256 / 目录指纹一致）。没有这一步时，临时 resource 目录缺 `Effects/`，带 JSFX 的工程会弹 “Project Load Warning” 并卡住（实测）。
- **不要改成 `audio_config="user"`**：本机 `D:/DAW/reaper.ini` 的 `[audioconfig]` 是 `mode=2`（ASIO 未选驱动）——不带 `-cfgfile` 直接启动会弹 `#32770` 模态框 “You have not yet selected an audio device…”，无人点击则渲染永不开始（实测两次 150 s 超时）。`user` 仅留给已选好音频设备的机器。
- **会弹可见窗口并可能短暂抢占前台**（本机 REAPER 7.85 为 EVALUATION LICENSE 状态）：即使 `SW_HIDE + CREATE_NO_WINDOW + -nosplash -noactivate`，渲染期间仍会出现 `REAPER` 启动画面、`REAPER v7.85 - EVALUATION LICENSE` 主窗、`Rendering to file...` 进度窗；前台采样多次为 4/20、10/18、221/227（`facts.foreground_observed.focus_stolen=true`），也出现过 0/83、0/25、0/25（`false`）——是概率性的，**不是严格“不抢窗口”**。不要与用户正在前台操作时并发调用；批量渲染请串行。`facts.visible_windows_observed` / `foreground_observed` 如实记录每次采样。
- **耗时波动**：无需交互、自动退出；实测 4.01 s、16.71 s、5.03 s、5.02 s，`timeout_s` 默认 120，可按需加大。
- **产物哈希不可复现**：渲染 WAV 带 `bext` 时间戳块（渲染时刻）→ 整文件 sha256 每次不同（均 864690 字节）；不要按哈希比对渲染产物，验证以读回（ffprobe + volumedetect + ebur128 + soundfile 解码/分窗 FFT）为准。
- **支持的工程范围**：`reaper_project` 生成的 `.rpp`：轨道/片段/增益/声像 + 每轨 JSFX 效果链（`fx`，仅 REAPER 自带 `Effects/` 下的 JSFX）+ 轨道音量包络（`envelope` → VOLENV2，线性）；不支持 VST/VSTi 插件、`.RPP-PROX`、MIDI 工程、pan/width 等其他包络类型与 region 之外的复杂渲染边界。渲染设置只注入临时副本（`<project>.__wb_render_<pid>_<ms>.rpp`，渲染后删除），不改原 `.rpp`。
- **已有 REAPER 实例时默认拒绝**：`allow_existing_instance=false`（默认）——检测到已有 `reaper.exe` 在运行会报错，避免抢用户正在用的实例；确需并发才传 `true`。`reaper_exe` 参数或环境变量 `REAPER_EXE` 可覆盖 `D:/DAW/reaper.exe`。

## 相关能力（pytools 交叉引用，本工作台不封装）

以下 pip 包已装在本机用户级 site-packages（Python 3.11），由 pytools 组统一封装在 `C:/中枢核心/中央/能力库/tools/pytools/pt.py`（2026-12-20 核对：pt.py 已就绪，含 `tts` / `transcribe` / `fx` 子命令）：

| 包 | 版本 | 用途 |
|---|---|---|
| pedalboard | 0.9.26 | VST3/AU 音频效果器链（均衡、混响、压缩等） |
| edge-tts | 7.4.2 | 文本转语音（TTS，运行时需联网） |
| faster-whisper | 1.2.1 | 语音转写 / 字幕（ASR；依赖 ctranslate2 4.9.4、onnxruntime 1.32.0、av 18.1.1、tokenizers 0.23.3、huggingface_hub 2.8.0；首次用某模型需下载权重） |
| camelot-py | 2.3.0 | PDF 表格抽取（非音频；依赖 ghostscript 等运行环境） |

- 需要 TTS、语音转写、VST 效果器或 PDF 表格时：先看 `能力库/tools/pytools/`（pt.py）；不要在本工作台里重复封装。本工作台只做 ffmpeg 音频处理与 REAPER 批渲染。

## 自描述与校验

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$WB = 'C:\中枢核心\中央\能力库\workbenches\audio\ffmpeg-reaper\wb.py'

# 机器可读动作清单（id=audio.ffmpeg-reaper，count=14，含 limits/requires/skill）
& $PY -B -X utf8 $WB --list-actions
# 既有 list（输出未改）
& $PY -B -X utf8 $WB list

# 契约测试（28 个 unittest；设 WB_TEST_REAPER=1 才跑 REAPER 实机用例，约 30–65 s）
$env:WB_TEST_REAPER = '1'; & $PY -B -X utf8 'C:\中枢核心\中央\施工\音频工作台\test_wb.py' -v

# 重跑全部演练证据（约 1 分钟；会重建 档案馆/evidence/audio-wb/ 的 inputs/outputs/steps/reaper 与 manifest.json）
& $PY -B -X utf8 'C:\中枢核心\中央\施工\音频工作台\run_evidence.py' --force --with-tests
```

- 证据等级：14 个动作全部 `worked`（本机实测 + 读回验证；尚未跨任务复用）。
- 证据目录：`C:/中枢核心/中央/档案馆/evidence/audio-wb/`（`manifest.json` + `README.md` + `steps/` + `inputs/` + `outputs/` + `reaper/`）。

## 限制（摘要）

- `mix`/`concat` 支持 1–8 声道（mono/stereo/2.1/quad/5.0/5.1/6.1/7.1）；>2 声道混音须给每轨 `channel_map`（源限 mono/stereo），不做自动上下混矩阵。
- `silence`/`desilence` 基于帧峰值阈值，不做 VAD/说话人切分；`desilence` 不改采样率/声道数。
- `reaper_project fx` 仅 JSFX（不支持 VST/VSTi）；`envelope` 仅 VOLENV2 音量包络（线性）；不支持 `.RPP-PROX`、MIDI 工程。
- 无时间码/字幕对齐。
- 有损编码（mp3/ogg/opus/m4a）只做时长/规格/电平读回，不做逐样本比对；PCM/WAV 与无损路线做逐样本比对（`max_abs_diff < 1e-3` 视为一致）。
- `spectrogram`（ffmpeg）在 `legend=1` 时的 +284/+128 px 画布偏移是 ffmpeg 9.1 的实测行为，换 ffmpeg 版本需复核。
- 完整 `limits` 列表见 `wb.py --list-actions` 的 `limits` 字段或 `workbench.json`。
