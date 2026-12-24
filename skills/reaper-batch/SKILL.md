---
name: reaper-batch
description: REAPER 7.85 批处理 CLI（reaper.py）——本机 D:/DAW/reaper.exe 的桌面适配入口：info 只读解析 .rpp（轨道/片段/素材引用/渲染设置/缺失素材），project 生成最小可编辑 .rpp，render 批渲染 24-bit WAV（默认 hidden-desktop：私有 Win32 桌面启动，不弹窗不抢前台；范围 time/project/regions/items，ffprobe+ebur128 读回校验；JSFX/VST/VSTi/自动化包络已实测），batchconvert 调 reaper.exe -batchconvert 批转换。需要把 .rpp 渲染成 WAV、批量转换音频格式、或读回工程事实时使用。不做 VSTi 人声合成（VOCALOID）、不做 ffmpeg 单步转码（用 audio-workbench/ffmpeg-media）。
---

# REAPER 批处理 · `reaper-batch`

- 入口：`C:/中枢核心/中央/能力库/tools/desktop/reaper.py`（Python 3.11，仅标准库；stdout 单个 UTF-8 JSON）
- REAPER：`D:/DAW/reaper.exe`（7.85，`D:/DAW/reaper-install-rev.txt`；环境变量 `REAPER_EXE` 可覆盖）
- 底层：`render`/`batchconvert` 默认走内置直调（`--desktop hidden`：把 reaper.exe 启动在私有 Win32 桌面上，`-renderproject` / `-batchconvert`）；只有 `--via wb` 或 `--desktop current` 才转调 `C:/中枢核心/中央/能力库/workbenches/audio/ffmpeg-reaper/wb.py`（交互桌面、会弹窗）。`project` 始终转调 wb.py `reaper_project`（wb.py 缺失时报 `wb.py not found`）。
- 证据：`C:/中枢核心/中央/施工/桌面适配/evidence/reaper/`：`hidden/`（hidden-desktop 基础渲染/批转换）、`fxauto/`（JSFX/VST/VSTi/自动化/范围/长渲染/失败用例）、第一波的 `render.json`、`batchconvert.json`、`project.json`、`project_smoke.rpp`
- 相关技能：`audio-workbench`（ffmpeg 路线 11 动作：probe/convert/trim/concat/fade/mix/loudnorm/extract/waveform/spectrogram）、`ffmpeg-media`

## 何时用

- **只读看工程**：`info` 读 .rpp 头（版本/轨道名/片段数/时长/素材 FILE 引用及存在性/渲染设置/RENDER_CFG WAV 位深）。
- **生成最小 .rpp**：`project`（单轨/多轨、增益、声像、位置、长度）→ 可编辑原生工程。
- **把 .rpp 渲染成 WAV**：`render`（24-bit PCM、采样率/声道/范围可选、ffprobe+volumedetect+ebur128 读回校验；默认 hidden-desktop，不抢前台）。
- **批转换**：`batchconvert`（`--list-file` 传 REAPER Batch Converter 的 filelist.txt，或 `--in ... --out-dir ... --srate/--channels/--normalize` 自动生成）。

## 何时不用

- ffmpeg 单步小活（转码/裁切/拼接/响度/波形图）→ `audio-workbench`（`能力库/workbenches/audio/ffmpeg-reaper/wb.py`）或 `ffmpeg-media`。
- VSTi 人声合成（VOCALOID）：VOCALOID 挂载未证实/无无头入口，不走本技能（REAPER 自身渲染 VSTi 音源如 ReaSynth 已实测可行，见下）。
- 操作已打开的 REAPER GUI：本技能都是命令行批处理；同一时刻检测到已有 reaper.exe 时会拒绝再起（`--allow-existing-instance` 可覆盖）。

## 调用（绝对路径）

```bash
PY="C:/Program Files/Python311/python.exe"
R="C:/中枢核心/中央/能力库/tools/desktop/reaper.py"

"$PY" -I -S -B -X utf8 "$R" --help
"$PY" -I -S -B -X utf8 "$R" version
"$PY" -I -S -B -X utf8 "$R" info "D:/path/project.rpp"
"$PY" -I -S -B -X utf8 "$R" project --out "D:/out/new.rpp" --tracks '[{"in":"D:/media/a.wav","name":"a"}]'
# 整个工程（默认）；hidden-desktop，不弹窗
"$PY" -I -S -B -X utf8 "$R" render "D:/path/project.rpp" --out-dir "D:/out/audio" --name cue_01 --srate 48000 --channels 2 --bounds project --timeout 120
# 自定义时间区间（必须同时给 --start < --end）
"$PY" -I -S -B -X utf8 "$R" render "D:/path/project.rpp" --out-dir "D:/out/audio" --name seg --bounds time --start 0.5 --end 2.0
# 全部区域（每区域一个文件）/ 选中的媒体片段
"$PY" -I -S -B -X utf8 "$R" render "D:/path/project.rpp" --out-dir "D:/out/audio" --name byreg --bounds regions
"$PY" -I -S -B -X utf8 "$R" render "D:/path/project.rpp" --out-dir "D:/out/audio" --name sel --bounds items
# 旧路线：转调 wb.py（交互桌面，会弹窗/可能抢前台）
"$PY" -I -S -B -X utf8 "$R" render "D:/path/project.rpp" --out-dir "D:/out/audio" --name cue_01 --via wb
"$PY" -I -S -B -X utf8 "$R" batchconvert --in "D:/media/a.wav" --in "D:/media/b.wav" --out-dir "D:/out/bc" --srate 44100 --channels 1
"$PY" -I -S -B -X utf8 "$R" batchconvert --list-file "D:/path/filelist.txt" --out-dir "D:/out/bc"
```

PowerShell：`& 'C:\Program Files\Python311\python.exe' -I -S -B -X utf8 'C:\中枢核心\中央\能力库\tools\desktop\reaper.py' <子命令> ...`。

### 子命令要点

| 子命令 | 关键参数 | 输出/校验 |
|---|---|---|
| `info <rpp>` | 只读 | `{ok, track_count, tracks:[{name,item_count,fx_chain_blocks}], item_count, items, length_s, files:[{path,exists,bytes}], missing_files, render:{render_file,render_pattern,render_fmt,render_range,render_cfg_wav}, samplerate, tempo}` |
| `project` | `--out`、`--tracks`（JSON 字符串或 .json 文件）、`--sample-rate`、`--channels`、`--overwrite`；或 `--args '<wb.py 完整 args>'` | 返回 wb.py `reaper_project` JSON（artifacts + verify） |
| `render <rpp>` | `--out-dir`（必填）、`--name`（`[A-Za-z0-9_.-]+`）、`--channels 1\|2`、`--srate`、`--bounds time\|project\|regions\|items`（默认 project）、`--start`/`--end`（仅 time）、`--timeout`（5..900）、`--audio-config dummy\|user`、`--cfgfile`、`--overwrite`、`--via auto\|wb\|direct`、`--desktop hidden\|current`、`--allow-existing-instance` | 产物 `<name>.wav`（regions 多区域为 `<name>-001.wav`、`-002.wav`…）；`verify.checks`（output_exists/codec_ok pcm_s24le/sample_rate_ok/channels_ok/duration_ok/non_silent）+ 读回响度；`facts.desktop_launch`（`hidden-desktop` / `current-desktop` / `current-desktop (hidden-desktop fallback)`）、`facts.hidden_desktop`、`facts.jsfx_effects_junction`、`facts.dialog_detected`、`facts.foreground_observed.focus_stolen`、`facts.terminated_by_wrapper`；`reaper_still_running_pids` 应为 `[]` |
| `batchconvert` | `--in`（可多次）+ `--out-dir` + `--srate`/`--channels`/`--normalize "1 -6.0 0"`/`--outfmt-base64`/`--out-pattern`；或 `--list-file`；`--desktop hidden\|current` | `facts.exit_code/elapsed_s/desktop_launch/foreground_observed`、`artifacts`（out_dir 新增/修改文件）；默认命名 `<stem>-converted.wav` |

## 实测（2026-12-20，hidden-desktop 路线，除非注明）

| 场景 | 工程/输入 | 结果 |
|---|---|---|
| 基础 3 轨 3.0 s | `evidence/reaper/desktop_smoke.rpp` | `hidden/render_hidden.json`：3.91 s → `hd_smoke.wav` 864,690 B，-21.0 LUFS，verify 6/6，`focus_stolen=false`，用户桌面可见窗口 0 |
| 长渲染 36 s | `fxauto/long_test.rpp` | `fxauto/long_render.json`：4.14 s → `long_render.wav` 10,368,690 B（36.0 s），verify ok |
| JSFX `utility/volume` -12 dB | `fxauto/fx_js.rpp` | `fxauto/fx_js_render.json`：3.97 s → -29.8 LUFS（基础 -17.8，约 -12 dB），verify ok |
| VST `ReaLimit (Cockos)` | `fxauto/fx_vst.rpp` | `fxauto/fx_vst_render.json`：4.07 s → -24.5 LUFS，verify ok |
| 音量包络自动化 | `fxauto/fx_env.rpp` | `fxauto/fx_env_render.json`：4.58 s → -18.8 LUFS，verify ok |
| VSTi `ReaSynth`（只读输入 `D:/DAW/rtest/demo_cue.rpp`） | `fxauto/vsti_render.json` | 4.03 s → `demo_cue_vsti.wav` 2,304,690 B（8.0 s），-66.4 LUFS / true peak -45.9 dBTP，verify ok（non_silent 通过，默认音色偏轻） |
| 范围 project / items / regions / time | `fxauto/bounds_test.rpp`（3 片段：0–1.0 未选、1.5–2.5 选中、3.0–4.5；区域 R1 0.5–1.25）、`bounds_two_regions.rpp` | project 1,296,690 B（4.5 s）；items 288,690 B（1.0 s，只渲选中片段）；regions 单区域 216,690 B（0.75 s），两区域 `-001` 216,690 B + `-002` 144,690 B（0.75+0.5 s）；time 0.5–1.0 → 144,690 B（0.5 s）；均 4.0–4.6 s |
| 缺 FX 工程 | `fxauto/diag/missing_fx.rpp` | 4.1 s 失败，error 带回 `[Project Load Warning] … JS: nonexistent/missing_fx` |
| `--audio-config user` | `fxauto/audio_user.json` | 1.55 s 失败，error 带回 `[REAPER] You have not yet selected an audio device…` |
| `--via wb`（对照） | `fxauto/wb_via.json` | 4.53 s ok，但交互桌面出现 REAPER 窗口（最多 2 个可见窗口，含 `Rendering to file...`），`focus_stolen=true` |
| batchconvert hidden | `hidden/batchconvert_hidden.json` | 2.93 s → `hidden/bc/tone880_mono_2s-converted.wav` 576,690 B（ffprobe：pcm_s24le 48000 Hz 2ch 2.0 s），`focus_stolen=false` |

## 坑与限制（实测）

1. **默认 hidden-desktop**：`render`/`batchconvert` 用 `CreateDesktopW` 建私有桌面 `winsta0\reaper_cli_<pid>_<rand>`，`CreateProcessW` 的 `lpDesktop` 指向它。REAPER 窗口只在私有桌面上，用户桌面看不到、抢不到前台（上表 hidden 用例全部 `focus_stolen=false`、`visible_windows_on_user_desktop.max=0`）。私有桌面创建失败时自动回退交互桌面（`facts.desktop_launch` 标 `current-desktop (hidden-desktop fallback)`，原因在 `hidden_desktop_error`）。`--desktop current` 或 `--via wb` 走交互桌面（旧行为：会弹窗、可能抢前台）。
2. **阻塞对话框 fail-fast**：hidden 路线每 0.5 s 轮询私有桌面上属于 REAPER 的 `#32770` 对话框（忽略无害标题 `Scanning VST plugins...`、`Mixer`、`Rendering to file...`、`Rendering...`），连续 2 次发现即终止进程并返回 `ok:false`，error 里带对话框标题与正文。缺 FX 的 Project Load Warning、未选音频设备的提示都在 1.5–4 s 内失败，不再傻等到超时。`facts.dialog_detected` 保留原文。
3. **音频配置与 JSFX**：默认 `--audio-config dummy`：临时目录写 `dummy_audio.ini`（`[audioconfig] mode=4` Dummy Audio、`renderclosewhendone=4`）+ `-cfgfile`，不读不改 `D:/DAW`。注意 `-cfgfile <tmp>/x.ini` 会让 REAPER 把 `<tmp>` 当资源目录、只去 `<tmp>/Effects` 找 JSFX（工程引用内置 JSFX 会弹 Project Load Warning）；适配器因此在 `<tmp>` 放一个 NTFS 目录联接 `Effects` → 安装目录 `D:/DAW/Effects`（`facts.jsfx_effects_junction.linked=true`），用完只删联接本身，不复制不改 `D:/DAW`。显式 `--cfgfile` 时以该目录为资源目录（REAPER 可能原地重写该目录 ini），不自动建联接。`--audio-config user` 走 `D:/DAW/reaper.ini`，本机 ASIO 未选驱动 → 卡模态框（现已 fail-fast 报错）。
4. **bounds 语义**（REAPER `RENDER_RANGE` 标志实测）：`time`=0 自定义区间，必须 `--start < --end`（缺参/倒置直接报错，不启动 REAPER）；`project`=1 整个工程（默认）；`regions`=3 全部工程区域，单区域输出 `<name>.wav`，多区域输出 `<name>-001.wav`、`<name>-002.wav`…；`items`=4 只渲选中的媒体片段（`SEL 1`）。
5. **wb.py 路线（`--via wb`）的已知缺陷**：wb.py `reaper_render` 对 `regions`/`items` 的 RENDER_RANGE 边界映射不对，`time` 写 `0 0 0 0`（REAPER 报 Nothing to render）→ 适配器在 wb 路径直接拒绝 `--bounds time`（提示用默认 hidden 直调）。wb.py 属音频组，未修改；需要范围渲染时用默认路线。
6. **渲染 WAV 哈希每次不同**：带 `bext` 时间戳块 → 校验用读回（ffprobe/解码/响度），别按 sha256 比较两次渲染。
7. **单实例**：检测到已有 `reaper.exe` 会拒绝启动（`--allow-existing-instance` 覆盖）；跑完确认 `tasklist | grep reaper` 无本适配器残留。
8. **batchconvert 命名**：未给 `OUTPATTERN` 时输出 `<stem>-converted.wav`（默认 48 kHz 立体声 24-bit PCM，`pcm_s24le`）；目标已存在时 REAPER 自动加序号后缀（`-001`，不覆盖）；`OUTPATTERN '$name'` 实测被当字面文件名（`$name.wav`），默认不写 OUTPATTERN。
9. `render` 只改临时副本（`<name>.rpp` 落在临时目录），不动原 .rpp。只支持 1/2 声道混音与 24-bit WAV（wb.py 渲染配置固定 WAV24）。`.RPP-PROX` 未验证（无样本）；VST3i/第三方 VSTi 只验证了 ReaSynth（内置）+ ReaLimit（VST）+ JSFX。

## 返回协议

stdout 只有一个 JSON：成功 `ok:true`，失败 `ok:false, error`，退出码 0/1。`render` 的 `facts` 含 `desktop_mode_requested/desktop_launch/hidden_desktop/hidden_desktop_error/jsfx_effects_junction/dialog_detected/foreground_observed/visible_windows_on_user_desktop/terminated_by_wrapper/timed_out/exited_early`；`risk_note` 随启动方式变化（hidden-desktop 时说明窗口在私有桌面；`--via wb` 时说明会弹窗/抢前台）；`--via wb` 额外带 `_delegate`（`{"by":"wb.py","action":"reaper_render","rc":0}`）。stderr 打印一行风险提示（不影响解析）。
