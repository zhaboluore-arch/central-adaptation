---
name: dtools-3d
description: 本机 3D/分割/跟踪工具统一入口 dt.py（C:/中枢核心/中央/能力库/tools/dtools/dt.py）：sf3d（Stable Fast 3D 单图生成带纹理 mesh.glb，D:/tools/stable-fast-3d/.venv + 本地权重快照）、segment（SAM2 单图分割，点/框提示输出 mask.png+overlay.png+meta.json）、track（CoTracker3 长程点轨迹，输出 tracks.npz+overlay）。需要单图转 3D 模型、按点/框抠物体掩码、视频点跟踪/运动分析时使用。
---

# dtools-3d · 3D / 分割 / 跟踪（dt.py）

```
python C:/中枢核心/中央/能力库/tools/dtools/dt.py status   # 看 sam2_ckpt / cotracker_ckpt / sf3d 模型
python C:/中枢核心/中央/能力库/tools/dtools/dt.py <sf3d|segment|track> --help
```

## sf3d —— Stable Fast 3D（单图 → 带纹理 GLB）
- `dt.py sf3d photo.png --out model.glb [--texture-resolution 1024] [--foreground-ratio 0.85] [--remesh none|triangle|quad] [--target-vertex-count -1] [--device cuda]`
- 解释器 `D:/tools/stable-fast-3d/.venv/Scripts/python.exe`，跑 `D:/tools/stable-fast-3d/run.py`；`--pretrained-model` 默认用 `D:/models/huggingface/models--stabilityai--stable-fast-3d/snapshots/<hash>` 本地快照（离线），输出临时目录 `0/mesh.glb` 复制到 `--out`。
- 实测 worked：220×220 图、纹理 512 → `施工/dtools适配/冒烟/sf3d_test.glb`（589KB，42.9s，峰值显存 6197MB）。注意：首次运行 rembg 会自动拉取约 176MB 分割模型（run.py 自身行为）。
- 显存 8GB 紧：纹理 1024 或大图可能 OOM，先用 512 / 小图。

## segment —— SAM2 单图分割
- `dt.py segment img.png --point 0.35,0.62 [--point ...] [--neg x,y] [--box x0,y0,x1,y1] --out seg_dir`
- 坐标 0–1 归一化（>1 当像素）；`--point`/`--neg` 可多次。输出 `mask.png`、`overlay.png`、`meta.json`（score/area_px/area_ratio/seconds/peak_mb）。
- 依赖 `D:/video-studio/.venv`（sam2 editable → `D:/tools/sam2`）+ `checkpoints/sam2.1_hiera_small.pt`；`D:/tools/sam2` 没有自己的 python。
- 实测 worked：input.jpg `--point 0.4,0.4` → 3 个文件，score 0.4483，7.0s（含加载）。

## track —— CoTracker3 长程点轨迹
- `dt.py track video.mp4 --start 0 --dur 1.0 --grid 20 --width 960 --out track_dir [--max-frames 60] [--video-overlay] [--frames-dir png_dir]`
- 输出 `tracks.npz`、`meta.json`（tracks / visible_ratio / path_len_*）、`tracks_overlay.png`；`--video-overlay` 另出 `tracks_overlay.mp4`。`--frames-dir` 可直接吃 `dt.py interp` 的 `out/` 插帧 PNG（先 interp 再 track 做高帧率运动分析）。
- 依赖 `D:/video-studio/.venv`（cotracker editable → `D:/tools/co-tracker`）+ `checkpoints/scaled_offline.pth`。`visible_ratio<0.3` 时脚本会 WARN（窗口内可能切镜/大位移）。
- 实测 worked：onepiece_demo.mp4 0.5s/320px/grid 10 → 100 条轨迹，visible_ratio 0.991，4.6s。

## 纪律
- 不下载大模型/权重；不改 D:/tools 原件；冒烟证据在 `施工/dtools适配/冒烟/`（seg/、track/、sf3d_test.glb、*.json）。
