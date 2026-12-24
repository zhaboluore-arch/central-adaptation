---
name: ffmpeg-media
description: 纯 ffmpeg / ffprobe 单步媒体处理配方（本机 ffmpeg 9.1-full：D:/video-studio/bin/ffmpeg.exe、ffprobe.exe，也在 PATH 上）——probe 读规格、转码（H.264 / H.265 / ProRes，AAC / PCM）、裁剪（重编码帧精确，或 -c copy 流复制）、拼接（concat demuxer 同参 / concat filter 混合规格）、抽帧 PNG（单帧 / 每秒 / 指定帧号 / 联系表）、烧字幕（.srt 的 subtitles 滤镜、drawtext 中文）、音量（volume dB 或倍率、loudnorm 到 -16 LUFS、淡入淡出）、抽音轨、缩放补边到 720p、overlay 叠透明图 / 视频画中画、GIF。需要一条命令做完单文件媒体小活时用。多轨时间线、可编辑 .otio 源、产物自动读回校验走 video-workbench 技能。不做 AE、关键帧动画、GPU 编码。
---

# ffmpeg-media · 纯 ffmpeg 配方

- ffmpeg：`D:/video-studio/bin/ffmpeg.exe`（ffmpeg 9.1-full_build-www.gyan.dev；在 PATH 上）
- ffprobe：`D:/video-studio/bin/ffprobe.exe`
- 中文字体：`C:/Windows/Fonts/msyhbd.ttc`（微软雅黑粗体）；其它字体也在 `C:/Windows/Fonts/`
- 本技能所有配方都在本机实跑过：`C:/中枢核心/中央/施工/视频管线/ffmpeg-media-smoke/`（27 条命令 rc=0、26 项读回检查全过，见 `summary.json`）

## 何时用

- 用：单文件一步到位的小活——转码、裁剪、拼接、抽帧、烧字幕、调音量、抽音轨、缩放补边、叠图/画中画、GIF。
- 不用：多轨时间线（dissolve 转场、多轨叠加、多轨混音）、要保留可编辑 `.otio` 源、要把时间线渲染成片并自动读回校验 → 用 `video-workbench` 技能（`wb.py`）。

## 通用约定

```powershell
$FF = "D:/video-studio/bin/ffmpeg.exe"
$FP = "D:/video-studio/bin/ffprobe.exe"
```

- 下面是 **PowerShell** 写法（Windows PowerShell 5.1 实测）。Git Bash 里把 `$FF` 换成 `D:/video-studio/bin/ffmpeg.exe`（或 `ffmpeg`）即可，参数完全相同。
- **路径用正斜杠** `C:/work/a.mp4`。ffmpeg 会直接覆盖已有输出文件（`-y`）——输出写新文件名，别指向源文件。
- `-hide_banner -nostdin -v error -y`：少噪音、不读 stdin、只报错、覆盖输出。想看进度/统计就去掉 `-v error`。
- 滤镜参数里有 `:`、`,`、`'` 时，整条滤镜串用**双引号**包住（如 `-vf "drawtext=...:x=(w-text_w)/2:..."`）；滤镜内部的单引号原样传给 ffmpeg。
- **Windows 路径写进滤镜**：正斜杠 + 冒号前加 `\` + 外层单引号 → `'C\:/Windows/Fonts/msyhbd.ttc'`。最省事是 `Set-Location` 到素材目录后用相对文件名（`subtitles=sub.srt`、`textfile=t.txt`）。
- 含中文路径的命令**存成 `.ps1` 文件时要存 UTF-8 with BOM**（PowerShell 5.1 会把无 BOM 文件当 ANSI 读，中文路径乱码）；直接粘贴到控制台里执行不受影响。
- 通用编码产物：`-pix_fmt yuv420p`（兼容播放器）；MP4 加 `-movflags +faststart`（索引挪到文件头）。
- 不确定参数就先查帮助：`& $FF -hide_banner -h filter=drawtext`、`& $FF -hide_banner -encoders`、`& $FF -hide_banner -filters`。
- 本机 ffmpeg 实测可用编码器：`libx264` `libx265` `prores_ks` `aac` `pcm_s16le` `pcm_s24le` `libmp3lame` `libopus` `flac` `libvorbis` `png` `gif` `mjpeg`；滤镜：`subtitles` `ass` `drawtext` `overlay` `xfade` `loudnorm` `volumedetect` `ebur128` `tile` `fps` `select` `palettegen`。

## 0. probe（读规格）

```powershell
# 全量 JSON：format + 全部流（format_name / duration / codec_name / width / height / r_frame_rate / nb_frames / sample_rate / channels …）
& $FP -v error -print_format json -show_format -show_streams C:/work/a.mp4
# 只看视频流关键字段
& $FP -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of default=nw=1 C:/work/a.mp4
# 只取时长（秒）
& $FP -v error -show_entries format=duration -of csv=p=0 C:/work/a.mp4
```

实测输出形状（640x360@30 的 4.0s 测试片 a.mp4）：`format_name="mov,mp4,m4a,3gp,3g2,mj2"`、`duration="4.000000"`；流：`video h264 640x360 30/1`、`audio aac 48000 1ch`。

## 1. 转码（transcode）

```powershell
# H.264 + AAC（通用分发；crf 越小越清晰，18–23 常用）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart C:/work/out_h264.mp4

# H.265/HEVC（更小体积；-tag:v hvc1 让 Apple 播放器认）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -c:v libx265 -preset veryfast -crf 28 -pix_fmt yuv420p -tag:v hvc1 -c:a aac -b:a 128k -movflags +faststart C:/work/out_h265.mp4

# ProRes 422（剪辑中间码；.mov + PCM）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -c:v prores_ks -profile:v 2 -pix_fmt yuv422p10le -c:a pcm_s16le C:/work/out_prores.mov
```

实测：h264+aac 4.0s；hevc（tag `hvc1`）4.0s；prores `yuv422p10le` + `pcm_s16le`。

## 2. 裁剪（trim）

```powershell
# 帧精确（重编码）：从 1.0s 起取 2.0s → 60 帧 @30fps
& $FF -hide_banner -nostdin -v error -y -ss 1.0 -i C:/work/a.mp4 -t 2.0 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 128k C:/work/trim.mp4

# 快速流复制（不重编码；关键帧对齐：实际起点/帧数可能与 -ss/-t 有出入）
& $FF -hide_banner -nostdin -v error -y -ss 1.0 -i C:/work/a.mp4 -t 2.0 -c copy C:/work/trim_copy.mp4
```

- `-ss` 放在 `-i` 前面是快速定位；重编码时仍然精确到帧。结束点也可以写成 `-to 3.0`（结束时刻）代替 `-t 2.0`（时长）。
- 实测：重编码 60 帧 / 2.000s；流复制 90 帧 / 2.008s（源 GOP 关键帧对齐所致）——**要精确裁剪就重编码，`-c copy` 只适合粗切**。

## 3. 拼接（concat）

**a) 各段编码参数相同 → concat demuxer 流复制**。先写列表文件 `list.txt`（路径相对列表文件本身；UTF-8）：

```
file 'inputs/a.mp4'
file 'inputs/b.mp4'
```

```powershell
& $FF -hide_banner -nostdin -v error -y -f concat -safe 0 -i list.txt -c copy C:/work/concat.mp4
```

**b) 各段分辨率/帧率/声道不同 → concat 滤镜**（先各自 scale + pad + fps + format、音频统一 48k 立体声，再 `concat=n=段数:v=1:a=1`）：

```powershell
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -i C:/work/c.mp4 -filter_complex "[0:v]scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps=30,format=yuv420p[v0];[1:v]scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps=30,format=yuv420p[v1];[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 128k C:/work/concat2.mp4
```

- 实测：demuxer copy → 240 帧 / 8.021s（h264）；filter → 240 帧 / 8.000s / 640x360 / AAC 48000 stereo。
- 段数更多：继续加 `-i` 与 `[vN][aN]`，并把 `concat=n=` 改成段数。
- 某段没有音轨：给它补静音源，如 `-f lavfi -t 4.0 -i anullsrc=r=48000:cl=stereo`（按该段时长），并在滤镜里把该路音频标成 `[aN]`。

## 4. 抽帧 PNG（frames）

```powershell
# 单帧（第 1.5s）
& $FF -hide_banner -nostdin -v error -y -ss 1.5 -i C:/work/a.mp4 -frames:v 1 C:/work/frame_1.5s.png

# 每秒 1 张 → frame_001.png … frame_004.png
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf fps=1 C:/work/frames/frame_%03d.png

# 指定帧号（第 30 帧，0 起）：逗号要转义 \, ，并用 -fps_mode passthrough 保证只出这一帧
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "select=eq(n\,30)" -fps_mode passthrough C:/work/frame_n30.png

# 联系表：每秒 1 帧、缩到宽 320（高 180）、4x1 拼图 → 1280x180
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "fps=1,scale=320:-1,tile=4x1" -frames:v 1 C:/work/sheet.png
```

- 实测：单帧 640x360 PNG；fps=1 出 4 张 640x360；`n=30` 出 1 张；tile 出 1280x180。
- 输出目录要先存在（ffmpeg 不建目录）。`%03d` 从 001 开始。

## 5. 字幕（subtitles / drawtext）

**a) 烧 `.srt` 字幕文件**（libass，自动换行+描边，中文正常）。`sub.srt`（UTF-8）：

```
1
00:00:00,500 --> 00:00:02,500
原场字幕测试 第一行

2
00:00:02,600 --> 00:00:03,800
Second cue 第二行
```

```powershell
# 相对路径（最省事：先 Set-Location 到 srt 所在目录）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "subtitles=sub.srt" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_subs.mp4

# 绝对路径：正斜杠 + 冒号前加反斜杠，外层单引号
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "subtitles='C\:/work/sub.srt'" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_subs.mp4
```

**b) `drawtext` 直接烧文字**（标题/角标；`enable='between(t,起,止)'` 控制显示时段）：

```powershell
# 文字写在滤镜串里
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "drawtext=fontfile='C\:/Windows/Fonts/msyhbd.ttc':text='原场字幕 中文测试':fontcolor=white:fontsize=36:borderw=2:bordercolor=black:x=(w-text_w)/2:y=h-text_h-48:enable='between(t,0.5,2.5)'" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_dt.mp4

# 长文字/带引号的文字放 UTF-8 文本文件（与 ffmpeg 工作目录同名用相对路径）；expansion=none 不解析 %{}
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "drawtext=fontfile='C\:/Windows/Fonts/msyhbd.ttc':textfile=t.txt:expansion=none:fontcolor=yellow:fontsize=32:box=1:boxcolor=black@0.5:boxborderw=8:x=(w-text_w)/2:y=24:enable='between(t,0.5,2.5)'" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_dt2.mp4
```

- 实测（逐帧与源帧比对，阈值差 >40）：SRT 字幕在 t=1.5 处 2131 像素变化、字幕区间（0.5–3.8s）外 0 像素变化；drawtext 9157 像素、textfile 22117 像素，窗口外均为 0；相对路径与转义绝对路径的 SRT 产物逐字节相同；中文渲染目检正常（无方框）。
- `drawtext` 常用键：`fontfile` 字体文件、`text` / `textfile` 文字、`fontsize` 字号、`fontcolor`（`white` / `yellow` / `0xRRGGBB` / `black@0.5`）、`borderw`+`bordercolor` 描边、`box=1`+`boxcolor`+`boxborderw` 底框、`x` / `y`（`(w-text_w)/2` 水平居中、`(h-text_h)/2` 垂直居中、`h-text_h-48` 垫底）、`enable='between(t,0.5,2.5)'`。
- 要同时烧 SRT 和 drawtext：把两段滤镜用逗号接起来 `-vf "subtitles=sub.srt,drawtext=..."`（未实跑组合写法，单独两段都已实跑）。

## 6. 音量（volume / loudnorm / afade）

```powershell
# 固定增益 -6 dB（音量 ×2 写成 "volume=2.0" ≈ +6 dB）；画面直接复制
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -c:v copy -af "volume=-6dB" -c:a aac -b:a 128k C:/work/vol_m6.mp4

# 响度归一到 -16 LUFS（单遍）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 128k C:/work/vol_ln.mp4

# 首尾各 0.5s 淡入淡出
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -c:v copy -af "afade=t=in:st=0:d=0.5,afade=t=out:st=3.5:d=0.5" -c:a aac -b:a 128k C:/work/vol_fade.mp4
```

测量（结果在 ffmpeg 的 stderr 里）：

```powershell
# 均值/峰值（dB）
& $FF -hide_banner -nostats -nostdin -i C:/work/out.mp4 -vn -af volumedetect -f null - 2>&1 | Select-String "mean_volume|max_volume"
# 综合响度 LUFS
& $FF -hide_banner -nostats -nostdin -i C:/work/out.mp4 -vn -af ebur128=framelog=quiet -f null - 2>&1 | Select-String "I:|LRA:"
```

- 实测（源：mean −21.1 dB / max −18.0 dB / 综合 −21.8 LUFS）：`volume=-6dB` → mean −27.1（Δ −6.0）；`volume=2.0` → mean −15.1（Δ +6.0）；`loudnorm` → 综合 −16.0 LUFS、mean −15.3 dB；淡入淡出后 mean −21.9 dB。
- `loudnorm` 单遍是动态模式（已实测）。严格两遍（先用 `print_format=json` 读 measured_*，再传 `measured_I=…`）本机未实跑。
- 只改音频不动画面用 `-c:v copy`；整条不要声音用 `-an`。

## 7. 其它常用

```powershell
# 抽音轨：WAV（重编码 pcm_s16le 48k 立体声）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vn -c:a pcm_s16le -ar 48000 -ac 2 C:/work/out.wav
# 抽音轨：保留原编码直接复制（m4a 内是 AAC）
& $FF -hide_banner -nostdin -v error -y -i C:/work/c.mp4 -vn -c:a copy C:/work/out.m4a

# 缩放 + 补黑边到 1280x720（保持比例不变形；800x600 的 c.mp4 → 960x720 居中 + 黑边）
& $FF -hide_banner -nostdin -v error -y -i C:/work/c.mp4 -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_720p.mp4

# 叠透明 PNG（右上角、距边 20px、1–3s 显示；透明通道自动参与）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -i C:/work/logo.png -filter_complex "[0:v][1:v]overlay=W-w-20:20:enable='between(t,1,3)'" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_logo.mp4

# 视频画中画（副画面缩到宽 200、高取偶数，右上角，1–3s）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -i C:/work/b.mp4 -filter_complex "[1:v]scale=200:-2[ov];[0:v][ov]overlay=W-w-20:20:enable='between(t,1,3)'" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a copy C:/work/out_pip.mp4

# GIF（10fps、宽 480、调色板优化、循环）
& $FF -hide_banner -nostdin -v error -y -i C:/work/a.mp4 -vf "fps=10,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" -loop 0 C:/work/a.gif
```

- 实测：WAV → `pcm_s16le / 48000 / 2ch / 4.0s` 无视频流；m4a → `aac / 44100 / 2ch / 4.0s` 无视频流；scale+pad → 1280x720；overlay 只在窗口内改像素（logo 窗口内 11520 px、pip 窗口内 22400 px，窗口外 0）；GIF → 480x270。
- 换其它音频编码：`-c:a libmp3lame`（mp3）、`-c:a libopus`（opus）、`-c:a flac`（flac）——编码器在本机存在，但本脚本未逐一实跑。
- overlay 默认保留底片音频（`-c:a copy`）；`scale=200:-2` 的 `-2` 表示高度按比例取偶数（编码器要求）。

## 限制 / 注意

- 只做单步单文件 ffmpeg。多轨时间线、dissolve 转场、多轨混音、可编辑 `.otio` 源、自动读回校验 → 用 `video-workbench` 技能。
- 不处理：DRM、硬件编码（未测）、AE 工程、关键帧动画。
- `-c copy` 类操作（trim/stream copy、concat demuxer）要求各段编码参数一致且按关键帧对齐；不满足就改用重编码或 concat 滤镜。
- 滤镜里的 Windows 路径：`C\:/dir/file`（冒号前加 `\`、正斜杠、外层单引号），或 `Set-Location` 后用相对名。`.ps1` 文件里出现中文路径/中文文字时用 UTF-8 with BOM 保存。

## 证据与复现

- 冒烟目录：`C:/中枢核心/中央/施工/视频管线/ffmpeg-media-smoke/`
  - `run_recipes.sh` —— 27 条配方命令（Git Bash 实跑，rc 全 0）；日志在 `logs/`（每条命令 + stderr + rc）。
  - `summarize.py` —— 逐项读回核对（ffprobe 规格、帧数、字幕/叠加像素差、volumedetect/ebur128 音量、抽帧尺寸），结果写 `summary.json`。
  - `summary.json` —— `all_rc0=true`，`checks` 26 项 `all_checks_ok=true`。
  - `ps_check.ps1` —— PowerShell 5.1 下带引号滤镜（drawtext / subtitles / overlay / volume / select）的实跑确认（5 条 rc=0）。
  - `out/` —— 全部产物；输入取自 `C:/中枢核心/中央/档案馆/evidence/video-wb/inputs/`（a.mp4 / b.mp4 / c.mp4 / logo.png）。
- 复跑：`bash C:/中枢核心/中央/施工/视频管线/ffmpeg-media-smoke/run_recipes.sh && "C:/Program Files/Python311/python.exe" C:/中枢核心/中央/施工/视频管线/ffmpeg-media-smoke/summarize.py`（约 15 秒）。
