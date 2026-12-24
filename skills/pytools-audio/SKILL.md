---
name: pytools-audio
description: pytools 音频三件套（pt.py tts / transcribe / fx）——edge-tts 文本转语音（需联网，可出 SRT 字幕）；faster-whisper 本地语音转写（small/medium 模型在 D:/models/huggingface，默认不下载，输出 JSON/TXT/SRT，可转调 video-studio 脚本）；pedalboard 音频效果链（reverb/compressor/gain/lowpass/highpass/delay/chorus/distortion/limiter 等，预设 voice/podcast/telephone/lofi/loud）。需要 TTS、ASR、效果器时使用；音频探测/转码/裁切/混音/响度用 audio-workbench。
---

# pytools-audio · pt.py tts / transcribe / fx

- 入口：`C:/中枢核心/中央/能力库/tools/pytools/pt.py`
- 运行：`& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\tools\pytools\pt.py' <命令> ...`
- 与 `audio-workbench`（wb.py：probe/convert/trim/concat/mix/loudnorm/waveform/reaper）分工：本技能只做 **TTS / 语音转写 / 效果器链**。

## 1) tts（edge-tts，需联网）

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$PT = 'C:\中枢核心\中央\能力库\tools\pytools\pt.py'

& $PY -B -X utf8 $PT tts "你好，这是测试。" -o out/say.mp3 --voice zh-CN-XiaoxiaoNeural --rate +0% --overwrite
& $PY -B -X utf8 $PT tts --file script.txt --subtitles out/say.srt -o out/say.mp3 --overwrite
& $PY -B -X utf8 $PT tts --list-voices --locale zh-CN
```

- 语音默认 `zh-CN-XiaoxiaoNeural`；`--rate +10%`、`--volume`、`--pitch -5Hz`；`--subtitles` 同时写 `.srt`。
- 需访问微软在线 TTS：离线/网络失败返回 `error.type="network_error"`。
- 已验证（worked）：实际联网合成 41 字符中英混排 → mp3 35,568 字节 / 5.93s / 24kHz 单声道，同时写 11 条 SRT 字幕；`--list-voices --locale zh-CN` 返回 8 个语音。

## 2) transcribe（faster-whisper，本地离线）

```powershell
& $PY -B -X utf8 $PT transcribe speech.wav -o out/transcript.json --overwrite
& $PY -B -X utf8 $PT transcribe lecture.mp3 --model medium --language zh --initial-prompt "使用简体中文" -o out/lecture.srt --overwrite
& $PY -B -X utf8 $PT transcribe speech.wav --engine script -o out/transcript.txt --overwrite
```

- 默认 `--model small`，自动在 `D:/models/huggingface/models--Systran--faster-whisper-<name>/snapshots/*` 找本地目录（本机已有 `small`、`medium`）；**默认不自动下载**，找不到返回 `model_missing`（确需下载加 `--allow-download`）。
- 输出：`-o *.json`（segments + words）、`*.srt`、`*.txt`；`facts` 含 `language`、`duration_s`、`segment_count`、`text`、`load_s`/`decode_s`。`--word-timestamps`、`--vad`、`--task translate`、`--beam-size`、`--device cpu`、`--compute-type int8`。
- `--engine script` 转调 `D:/video-studio/scripts/transcribe.py`，默认用 `D:/video-studio/.venv/Scripts/python.exe`（可用 `--python` 指定；主环境已补装 `srt 3.5.3`，`--python 'C:/Program Files/Python311/python.exe'` 也可）；输出实际是 SRT 字幕文本。
- 已验证（worked）：`speech.wav`（6s 英文）small 模型 → 文本逐字正确；`--engine script` 经 venv 与主环境 Python 均通过。

## 3) fx（pedalboard 效果链）

```powershell
& $PY -B -X utf8 $PT fx --list-effects
& $PY -B -X utf8 $PT fx in.wav --preset voice -o out/voice.wav --overwrite
& $PY -B -X utf8 $PT fx in.wav --preset lofi -o out/lofi.wav --overwrite
& $PY -B -X utf8 $PT fx in.wav --chain "reverb:room_size=0.6,wet_level=0.3;compressor:threshold_db=-20,ratio=4;gain:gain_db=3;limiter:threshold_db=-1" -o out/chain.wav --overwrite
```

- 预设：`reverb` `compress`（默认） `voice` `podcast` `telephone` `lofi` `loud` `clean`；`--preset` 与 `--chain` 可叠加（先预设后链）。
- 链语法：`效果名:参数=值,参数=值;效果名:...`；效果名与可用参数见 `--list-effects`（reverb/compressor|compress/gain/lowpass/highpass/delay/distortion/chorus/limiter/pitch_shift/phaser/clipping）。
- 输出格式按扩展名（`.wav`/`.flac`/`.mp3`/`.ogg`）；采样率、声道、帧数保持不变（帧数读回核对）；`facts.peak`/`facts.rms` 给出处理后的电平。
- 已验证（worked）：16k 单声道 `tone.wav` 套 `lofi` 与自定义链、22.05k `speech.wav` 套 `voice` 输出 flac，帧数一致。
- 证据：`C:/中枢核心/中央/施工/pytools适配/evidence/out/`（`transcribe*.json`、`fx-*.json`）。
