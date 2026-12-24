---
name: dtools-voice
description: 本机语音工具统一入口 dt.py（C:/中枢核心/中央/能力库/tools/dtools/dt.py）：tts（Neiroha CosyVoice3，OpenAI 兼容 HTTP，固定 9881，按需启动）、clone-voice（GPT-SoVITS 克隆配音，inference_cli 子进程不占 9880）、separate（audio-separator 人声/伴奏分轨）、clean-audio（DeepFilterNet3 降噪，自动转 48k 单声道 16-bit 避开 24-bit panic）、digital-human（数字人一条龙）、edge-tts（在线）。需要文字转语音、声音克隆、分轨、对白降噪、数字人说话视频时使用。
---

# dtools-voice · 语音工具（dt.py）

统一入口（Python 3.11，仅 stdlib，子命令输出 JSON）：

```
python C:/中枢核心/中央/能力库/tools/dtools/dt.py <子命令> --help
python C:/中枢核心/中央/能力库/tools/dtools/dt.py status        # 先看端口/二进制/模型
```

先 `status`：`ports.cosyvoice_tts(9881)`、`ports.gpt_sovits_api(9880)` 是否在跑；二进制与解释器是否就绪。

## tts —— Neiroha CosyVoice3（OpenAI 兼容 HTTP，固定端口 9881）
- 服务默认不常驻（2026-12-20 实测 9880/9881 均关闭）。**按需启动，用完即停，别擅自常驻**：
  - `dt.py tts start --port 9881 [--wait 240]`（后台起 `D:/tools/Neiroha-Cosyvoice/.pixi/envs/default/python.exe scripts/launch_engine.py --surface api --host 127.0.0.1 --api-port 9881`，日志在 `能力库/tools/dtools/.state/logs/neiroha_9881.log`，pid 在 `.state/neiroha_9881.pid`；首次加载约 2 分钟，已加载时 `--wait` 轮询 `/health`）
  - `dt.py tts status` / `dt.py tts voices` / `dt.py tts stop --port 9881`（taskkill 进程树并确认端口关闭）
- 合成：`dt.py tts speak --text "你好" --voice prompt-clone --out out.wav [--model default] [--format wav|mp3|flac] [--instruction ...] [--speed 1.0]`
- 端口 9881 是为避开 GPT-SoVITS 默认 9880（configs/server.toml 里默认是 9880，dt.py 用 `--api-port 9881` 覆盖，不改原配置）。手动启动：`cd D:/tools/Neiroha-Cosyvoice && start_portable.bat` 选 2，或带 `--api-port 9881`。
- 实测 worked：`tts start` 115s 就绪（pid 存活，/health ok）；`tts voices` 列出 prompt-clone / cross-lingual-clone / instruct-clone；`tts speak --voice prompt-clone` 8.6s → `冒烟/tts_test.wav`（167KB，24kHz 单声道 3.48s，响应头 x-neiroha-audio-seconds/rtf）；`tts stop` 后 status 端口 closed。未启动时 speak 提示 rc=4。

## clone-voice —— GPT-SoVITS 克隆配音
- `dt.py clone-voice --ref ref.wav --text "要说的话" --out out.wav [--ref-text "参考音原文"] [--model v2Pro|v2] [--lang 中文|英文|日文]`
- 走 `D:/video-studio/scripts/clone_voice.py` → GPT-SoVITS `inference_cli.py` 子进程（**不占 9880 HTTP**；api.py 的 HTTP 路径有早停缺陷）。参考音频 5–10s 干净人声（可用 separate 去伴奏）。不给 `--ref-text` 会自动用 faster-whisper medium 转写。
- 实测 worked：`D:/tools/GPT-SoVITS/ref_test.wav` + 短句 → `施工/dtools适配/冒烟/clone_test.wav`（57s，含自动转写）。

## separate —— 人声/伴奏分轨
- `dt.py separate <音频或视频> [--model Kim_Vocal_2.onnx] [--out stems_dir] [--format WAV|MP3|FLAC]`
- 本地 `D:/tools/audio-sep/models/` 只有 `model_bs_roformer_ep_317_sdr_12.9755.ckpt`（639MB）；默认 `Kim_Vocal_2.onnx` **本地没有**，用它会尝试联网下载（本工具不下载大模型）→ 离线请显式 `--model model_bs_roformer_ep_317_sdr_12.9755.ckpt`。
- 实测 worked（bs_roformer 本地模型，0.74s 小样 → Vocals/Instrumental 两个 wav，45s）。

## clean-audio —— DeepFilterNet3 对白降噪
- `dt.py clean-audio <音频或视频> [--out x_clean.wav] [--source-type dialogue|archive|reference|tts|unknown] [--atten-db 30] [--post-filter] [--force]`
- dt.py 先用 ffmpeg 预转 48kHz 单声道 **pcm_s16le 16-bit** 再交给 `audio_clean.py`（避开 deep-filter 对 24-bit wav 的 panic）；输出 48k 单声道 WAV。
- `--source-type tts` 默认拒绝（退出 3，避免水下/塑料感），确需处理加 `--force`（衰减钳到 12dB）；dialogue 建议 `--atten-db 20–40`。
- 实测 worked：`D:/tools/GPT-SoVITS/api_short.wav` → `施工/dtools适配/冒烟/api_short_clean.wav`（0.55s）。

## digital-human —— 数字人一条龙
- `dt.py digital-human --image 人像.png --ref 参考.wav --text "..." --out talk.mp4 [--ref-text 参考原文] [--no-lipsync] [--size 512] [--fps 25] [--model v2Pro|v2] [--timeout 3600]`
- 链路：clone-voice（GPT-SoVITS inference_cli）→ ffmpeg 静图微推底片（时长=配音）→ FaceFusion `lip_syncer/wav2lip_96`（CPU）→ 合入 AAC。
- 实测 worked：`--no-lipsync` 61s（配音 2.06s + 512² 底片 → `冒烟/dh_nolipsync.mp4`）；整链 136s（配音 2.30s → 底片 → FaceFusion CPU 96.8s/65 帧 → AAC，输出 512×512 25fps h264+aac → `冒烟/dh_test.mp4`）。配音时长越长 FaceFusion 越久（约 1.5s/帧）；`--ref-text` 不给时自动转写参考音（可能为空串，不影响合成）。人像要正面、五官清晰、嘴部无遮挡；FaceFusion 偶发 ffmpeg 管道错误重跑即可。

## edge-tts —— 在线语音（需联网）
- `dt.py edge-tts "文字" [--voice zh-CN-XiaoxiaoNeural] [--rate +0%] --out a.mp3`：scripts/tts.py → 微软在线语音。实测 worked：短句 2.3s → `冒烟/edge_test.mp3`（15KB）。离线时不可用。

## 纪律
- 不下载大模型/大权重；不改 D:/tools 原件；不常驻拉起服务（先探测端口，再按需 start，用完 stop）。
- 冒烟证据目录：`C:/中枢核心/中央/施工/dtools适配/冒烟/`。
