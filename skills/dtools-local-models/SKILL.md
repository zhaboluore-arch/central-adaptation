---
name: dtools-local-models
description: 本机本地模型脚本统一入口 dt.py（C:/中枢核心/中央/能力库/tools/dtools/dt.py）：transcribe（faster-whisper 音视频转 SRT，.venv）、read-image（像素+RapidOCR+Florence-2 读图，.vlmvenv，--light 快速/--detailed Qwen2.5-VL，可 serve 9890）、understand-video（Qwen2.5-VL-7B 4-bit 视频时序理解，.vlmvenv，可 serve 9891）、generate-image（Stable Diffusion 1.5 文生图）、style-match（CLIP 风格相似度）。需要本地离线语音转写、读图/OCR/看图描述、视频内容理解、文生图、风格匹配时使用。
---

# dtools-local-models · 本地模型脚本（dt.py）

```
python C:/中枢核心/中央/能力库/tools/dtools/dt.py status   # 看模型缓存/解释器/端口 9890/9891
python C:/中枢核心/中央/能力库/tools/dtools/dt.py <transcribe|read-image|understand-video|generate-image|style-match> --help
```

模型都在 `D:/models/huggingface`（已缓存，不下载）；常规脚本用 `D:/video-studio/.venv`，**Florence-2 / Qwen-VL 必须用 `D:/video-studio/.vlmvenv`**（transformers 4.51.3；.venv 的 5.x 与 Florence-2 不兼容）。dt.py 已按脚本选好解释器，并设 `PYTHONIOENCODING=utf-8`。

## transcribe —— faster-whisper → SRT
- `dt.py transcribe audio.wav [--model small|medium|large-v3] [--lang zh] [--out x.srt] [--device cpu] [--compute int8]`
- 脚本 `D:/video-studio/scripts/transcribe.py`；默认 medium（缓存有 small/medium），输出 SRT + stdout 逐句时间戳。实测 worked：0.74s 小样 small 模型 4s。

## read-image —— 读图（像素 + RapidOCR + Florence-2 / Qwen2.5-VL）
- `dt.py read-image img.png [--light] [--detailed] [--port 9890]`；`dt.py read-image status|stop`；常驻服务：
  - 前台：`dt.py read-image serve --port 9890`（模型只加载一次，之后每张 4–5s；**按需启动，别擅自常驻**）
  - 后台：`dt.py read-image serve --background --port 9890 [--wait 120]` → 就绪返回 pid/waited_s，日志 `.state/logs/read_image_9890.log`，pid `.state/read_image_9890.pid`；用完 `dt.py read-image stop --port 9890`（taskkill 进程树并确认端口关闭）
- 默认：Florence-2-large 描述 + 物体框 + OCR + 主色；`--light` 跳过 Florence-2 只做颜色+OCR（快，6s 含启动）；`--detailed` 改用 Qwen2.5-VL 五维度描述（慢，与 Florence 不同时占显存，实测 133s 含 Qwen 冷加载）。
- 若 9890 已有服务，非 --detailed 调用会自动走 HTTP 复用。实测 worked：默认模式 29s（含加载）、--light 6s、后台 serve 启动 17.5s 后读图 4.97s、--detailed 133s。
- 读图主路径仍是 Read 直读 PNG/JPG；本工具作批量/量化补充。

## understand-video —— Qwen2.5-VL-7B-Instruct（4-bit）视频时序理解
- `dt.py understand-video video.mp4 [--frames 12] [--prompt "..."] [--port 9891]`；`dt.py understand-video status|stop`；常驻：
  - 前台 `dt.py understand-video serve --port 9891` 或 `dt.py understand-video --serve --port 9891`
  - 后台 `dt.py understand-video serve --background --port 9891 [--wait 180]` → 就绪返回 pid/waited_s（加载约 40–50s），日志 `.state/logs/understand_video_9891.log`；用完 `dt.py understand-video stop --port 9891`
- 抽 N 帧按时间顺序理解「发生了什么 + 镜头怎么动 + 字幕 + 色调」；模型目录 `D:/models/huggingface/Qwen2.5-VL-7B-Instruct`，4-bit 加载后显存约 7.7GB/8GB。
- 实测：onepiece_demo.mp4 `--frames 4` 冷跑 56.8s → 中文六维度描述（worked）；后台 serve 启动 39–48s，`/ping` 健康，单图 POST 14.8s 成功；**视频请求在显存吃紧时很慢**：同日 GPU 空闲显存被桌面占用升高后，4/6/12 帧请求 280–600s 未返回（GPU 100% 但只剩 ~0.3–0.6GB 余量，疑似 WDDM 共享内存换页）。建议 `--frames 4–6`，先关占显存的程序；长任务随时可 `stop`。

## generate-image —— Stable Diffusion 1.5
- `dt.py generate-image "english prompt" [--negative "..."] [--steps 25] [--size 512x512] [--seed 42] [--out x.png]`
- 模型 `runwayml/stable-diffusion-v1-5`（本地 fp16 缓存），原生 512×512，建议英文提示词。实测 worked：8 步/seed 42 → `冒烟/sd_test.png`（512×512，24s 含加载）。

## style-match —— CLIP 风格相似度
- `dt.py style-match <参考图或目录> <目标图或视频> [--frames 5]` → JSON `scores:[{label, similarity}]`（0–1，越高越接近；目录取平均风格指纹；视频抽 N 帧逐一比）。
- 模型 `openai/clip-vit-base-patch32`（本地缓存）。实测 worked：两图相似度 0.3057，13.5s。

## 纪律
- 不下载模型；不改 D:/tools / D:/video-studio 原件；不擅自常驻 9890/9891；冒烟证据在 `施工/dtools适配/冒烟/`。
