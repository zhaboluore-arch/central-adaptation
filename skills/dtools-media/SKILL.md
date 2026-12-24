---
name: dtools-media
description: 本机媒体工具统一入口 dt.py（C:/中枢核心/中央/能力库/tools/dtools/dt.py）：upscale（Real-ESRGAN ncnn Vulkan 图片直调/视频拆帧超分）、interp（RIFE 插帧 2×/4×，可 encode 成 mp4）、exif（ExifTool 只读 JSON；写标签必须 --write 到 --out 副本，不改原件）、czkawka（重复/相似/大文件清理 CLI 原样转发）、bbdown（B 站下载，隔离目录运行不读 BBDown.data 凭据）。需要放大图片/视频、补帧、读写 EXIF、找重复文件、下 B 站视频时使用。
---

# dtools-media · 媒体工具（dt.py）

```
python C:/中枢核心/中央/能力库/tools/dtools/dt.py status
python C:/中枢核心/中央/能力库/tools/dtools/dt.py <upscale|interp|exif|czkawka|bbdown> --help
```

## upscale —— Real-ESRGAN
- 图片：`dt.py upscale in.jpg --scale 2 --out out.png [--model realesr-animevideov3|realesrgan-x4plus|realesrgan-x4plus-anime|realesrnet-x4plus] [--gpu 0] [--tile 0]`
  直调 `D:/tools/realesrgan-ncnn-vulkan/realesrgan-ncnn-vulkan.exe`（Vulkan GPU）。实测 worked：220×220 → 440×440，1.4s。
- 视频：`dt.py upscale video.mp4 --scale 2 --out out.mp4 [--model ...] [--crf 16] [--max-frames N] [--keep-frames]`
  走 `D:/video-studio/scripts/upscale_video.py`（ffmpeg 拆帧 → ESRGAN → 合帧 + 原音轨；临时帧在 `D:/video-studio/output/upscale_*`，结束自动清）。长片先 `--max-frames` 试跑或分段。实测 worked：2 帧试跑 640×480 → 1280×960。

## interp —— RIFE 插帧
- `dt.py interp video.mp4 --start 0 --dur 1.0 --mult 2 --width 960 --out out_dir [--fps 0] [--target N] [--encode] [--keep-frames]`
- 输出 `out_dir/in`、`out_dir/out/*.png`、`meta.json`（frames_in/out、mult、out_fps），`--encode` 另出 `interp.mp4`；`out` 目录可直接喂给 `dt.py track --frames-dir`。
- 依赖 `D:/tools/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-windows/rife-ncnn-vulkan.exe` + `rife-v4`。同目录 `rife-win.zip`(431MB) 是冗余压缩包，可清理（本工具不删）。实测 worked：0.4s/320px → 10→20 帧，1.85s。

## exif —— ExifTool 13.64
- 只读（默认，只读不改）：`dt.py exif file.jpg [--no-group]` → JSON（`-j -G1 -a -s`）。实测 worked。
- 写标签（**必须显式 --out 副本**，原件不动；副本已存在需 `--force`）：
  `dt.py exif src.jpg --write Artist=名字 --write "Comment=备注" --out copy.jpg`
  先 copy2 到副本再 `exiftool -overwrite_original -TAG=VALUE`，只对副本生效。实测 worked：写 Artist 后读回一致，源文件未变。
- 实现细节：exiftool 以文件所在目录为 cwd、只传文件名，避免中文路径编码告警。

## czkawka —— czkawka_cli 12.0.2（原样转发）
- `dt.py czkawka --version` / `dt.py czkawka <子命令> [参数...]`
- 子命令：dup（重复）、image（相似图）、big（大文件）、empty-folders、empty-files、temp、music、video、broken、ext、bad-names、exif-remover、video-optimizer。`dt.py czkawka dup -h` 看参数；结果用 `-f results.txt` / `-C out.json` / `-p pretty.json`。
- 原样转发，不拦截删除类参数——删文件前自己确认。实测 worked：`--version`、`big -d <dir> -n 3`（rc=11 表示有发现，属 czkawka 约定）。

## bbdown —— BBDown 1.6.3（B 站解析/下载）
- `dt.py bbdown <url|BV号> [BBDown 参数...]`，例：`dt.py bbdown -info BV1xx411c7mD`、`dt.py bbdown BV... --audio-only`。
- **不读凭据**：dt.py 每次把 `D:/tools/BBDown/BBDown.exe` 复制到 `能力库/tools/dtools/.state/tmp/bbdown_*/` 隔离目录运行（那里没有 `BBDown.data`），也不传 `-c/--cookie`、`-token`；PATH 前置 `D:/video-studio/bin` 以便合流找到 ffmpeg。
- 实测 worked：`bbdown --help` 输出 BBDown 1.6.3 帮助（GBK 控制台）。真实下载 **not_verified**（未联网下载）。

## 纪律
- 不改 D:/tools 原件；不删 rife-win.zip；不读/不打印 BBDown.data 或任何 token；冒烟证据在 `施工/dtools适配/冒烟/`。
