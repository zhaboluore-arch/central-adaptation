---
name: ooosplat
description: OOOSplat（splatstudio.exe 0.8.1）本地 3D 高斯泼溅管线 CLI 适配（ooosplat.py）：health 校验内置引擎（ffmpeg/ffprobe、CUDA COLMAP 4.2.1、Brush 1.0.0、RTX 5070 8GB 探测），probe 读视频元数据，plan 看帧计划，extract 抽帧/准备图片序列并列出产物，generate 端到端重建（COLMAP+Brush，已实测：4 秒合成环绕视频 --quality fast 约 143–171 秒出 final.ply 约 5.3–5.5 万 splats；多 GPU 机器自动 --gpu，自动把 --out-dir 设为 --projects-root；-- --inspect 只读看 GPU/策略），version 看版本。需要从视频/图片重建 3DGS、校验 OOOSplat 引擎、抽帧规划时使用。不提供 SfM 参数细调；不做 mesh/点云处理（走 dtools/blender）。
---

# OOOSplat 高斯泼溅管线 · `ooosplat`

- 入口：`C:/中枢核心/中央/能力库/tools/desktop/ooosplat.py`（Python 3.11，仅标准库；stdout 单个 UTF-8 JSON）
- 底层：`C:/Program Files/OOOSplat/splatstudio.exe`（`splatstudio 0.8.1`；环境变量 `SPLATSTUDIO_EXE` 可覆盖）
- 引擎：`C:/Program Files/OOOSplat/engines/{ffmpeg,colmap,brush}`（`--engine-dir` / `OOOSPLAT_ENGINE_DIR` 覆盖）；GUI 本体 `ooo-splat.exe`
- 证据：`C:/中枢核心/中央/施工/桌面适配/evidence/ooosplat/`
  - 第一波：`health.json`（四引擎 exists+canStart 全 true，COLMAP GPU ready RTX 5070 8151 MB）、`probe.json`、`plan.json`、`extract.json`、`gen_inspect.json`
  - 本轮：`orbit.mp4`（Blender 5.2 无头 EEVEE 渲染的 4.0 s 640×480 30 fps 合成环绕片段，脚本 `make_orbit_clip.py`）、`orbit_probe.json` / `orbit_plan.json` / `orbit_inspect.json`、`gen_run_nogpu.json`（未给 --gpu 失败）、`gen_run.json`（显式 `--gpu`，170.62 s）、`gen_run_auto.json`（适配器自动注入 `--gpu`/`--projects-root`，143.47 s）、`gen_out/`、`gen_out_auto/`（各约 80 MB 工程 + `final.ply`）、`probe_err_path.json`（不存在输入）

## 何时用

- 先自检：`health` 看 ffmpeg/ffprobe/COLMAP/Brush 是否可启动、GPU 驱动是否满足。
- 读规格：`probe <视频>` → `{duration,width,height,fps,totalFrames,codec,rotation,pixelFormat,hasAlpha}`；图片目录也行。
- 规划抽帧：`plan <视频>` → `{retentionRatio,samplingFps,estimatedFrames,...}`。
- 抽帧：`extract <视频> --out-dir <目录>` → 返回 `artifacts`（新生成文件 + sha256）+ `verify`。
- 端到端重建：`generate <视频> --out-dir <工程根> --timeout 2400 -- --quality fast`（占 GPU 2–3 分钟起；先 `-- --inspect` 可只读看 GPU/计划）。

## 何时不用

- 只想抽帧做审片拼图/普通转码：`ffmpeg-media` 或 `video-workbench` 的 `frames`（更轻）。
- 需要 SfM/COLMAP 细参数、相机标定、mesh 后处理：本 wrapper 不透传 COLMAP 参数，直调引擎或换工具。
- 需要 GUI 交互（`ooo-splat.exe`）：不在本技能范围。

## 调用（绝对路径）

```bash
PY="C:/Program Files/Python311/python.exe"
O="C:/中枢核心/中央/能力库/tools/desktop/ooosplat.py"

"$PY" -I -S -B -X utf8 "$O" --help
"$PY" -I -S -B -X utf8 "$O" version
"$PY" -I -S -B -X utf8 "$O" health                      # ~2 s，四引擎
"$PY" -I -S -B -X utf8 "$O" probe "D:/media/clip.mp4"
"$PY" -I -S -B -X utf8 "$O" plan  "D:/media/clip.mp4"
"$PY" -I -S -B -X utf8 "$O" extract "D:/media/clip.mp4" --out-dir "D:/out/frames"
"$PY" -I -S -B -X utf8 "$O" generate "D:/media/clip.mp4" --out-dir "D:/out/proj" -- --inspect   # 只读
"$PY" -I -S -B -X utf8 "$O" generate "D:/media/clip.mp4" --out-dir "D:/out/proj" --timeout 2400 -- --quality fast
"$PY" -I -S -B -X utf8 "$O" probe --help                # 透传 splatstudio 原始子命令帮助
```

PowerShell：`& 'C:\Program Files\Python311\python.exe' -I -S -B -X utf8 'C:\中枢核心\中央\能力库\tools\desktop\ooosplat.py' <子命令> ...`。

### 参数与返回

- 公共选项（写在 `--` 之前）：`--engine-dir <dir>`、`--out-dir <dir>`、`--timeout <秒>`（health 120 / probe/plan 300 / extract/generate 3600）、`--json`（保留 splatstudio 原始 JSON 在 `raw`）。
- `--` 之后原样追加给 splatstudio（如 `-- --inspect`、`-- --quality fast|balanced|high`、`-- --frame-sampling-fps 5`、`-- --gpu <deviceId>`、`-- --projects-root <dir>`）。
- 常用透传（`splatstudio generate --help` 可见）：`--auto-retry true|false`、`--frame-sampling-ratio 0.001..=1`、`--frame-sampling-fps`、`--quality fast|balanced|high`（默认 balanced）、`--gpu <device-id>`、`--projects-root <dir>`、`--video-projection auto|perspective|equirectangular`、`--model-condition good|appearance|geometry|unsure`、`--camera-relation same|different|unsure`、`--input-manifest`；`--colmap-model` 在 0.8.1 标为 Temporarily unavailable。
- 返回：`{ok, action, command, exit_code, timed_out, elapsed_s, data(解析出的 JSON 或 null), stdout_tail, stderr_tail, artifacts:[{path,bytes,sha256}], verify:{ok, method, ...}}`；退出码 0/1。
- `generate` 真实运行（非 inspect）额外返回：
  - `summary`：`{projectId, projectPath, finalPly, fileSize, splatCount, inputImages, registeredImages, registeredRatio, points3d, durationMs, warning}`（只取 splatstudio 实际给出的键）
  - `auto`：`{projects_root: <自动注入的 --projects-root 或 null>, gpu: <自动重试用的 --gpu 或 null>, gpu_note: null|原因}`
  - `verify.outputs_non_empty`：out_dir 下本次新增的非空产物（最多列 1000 个）
  - `command`：实际执行的 argv（含自动追加的参数）
- `extract` 的 `verify` 要求 out_dir 下出现新文件（`outputs_non_empty`）；`generate --inspect` 只读，不建工程不训练。

## 实测（2026-12-20，RTX 5070 Laptop 8 GB，`--quality fast`）

输入 `evidence/ooosplat/orbit.mp4`：4.0 s、640×480、30 fps、120 帧（Blender EEVEE 渲染的合成环绕场景：地面/砖墙/几何体，相机绕中心一圈；见 `make_orbit_clip.py`）。

| 步骤 | 证据 | 结果 |
|---|---|---|
| probe | `orbit_probe.json` | 0.23 s，duration 4.0，640×480，30 fps，120 帧 |
| plan | `orbit_plan.json` | 1.09 s，retentionRatio 0.2667，samplingFps 8.0，estimatedFrames 32（rescueMaxFrames 48） |
| generate --inspect | `orbit_inspect.json` | 7.32 s，推荐 `gpu-95bd09817d3d9703`（NVIDIA GeForce RTX 5070 Laptop GPU），另一设备 `gpu-e57ed46adace02d4`（Intel Graphics） |
| 未给 --gpu | `gen_run_nogpu.json` | 4.04 s 失败 rc 1：`CONFIRMATION_REQUIRED: multiple GPUs are available; pass --gpu <device-id>…` |
| 显式 `-- --projects-root … --gpu gpu-95bd09817d3d9703 --quality fast` | `gen_run.json` | **170.62 s ok**：projectId `c727e5fd-…`，final.ply 13,020,319 B，splatCount 55,164，inputImages 33（初抽 30 + rescue），registeredImages 24（72.7%），points3d 1662，durationMs 155,898，268 个产物 |
| 适配器自动路径：只给 `--out-dir` + `-- --quality fast`（不给 --gpu/--projects-root） | `gen_run_auto.json` | **143.47 s ok**：实际 argv 含 `--projects-root …\gen_out_auto --gpu gpu-95bd09817d3d9703`；`auto:{projects_root:…, gpu:"gpu-95bd09817d3d9703"}`；projectId `b839b017-…`，final.ply 12,502,536 B，splatCount 52,970，inputImages 33，registeredImages 24，points3d 1620，durationMs 134,359；`verify.outputs_non_empty=true` |
| 不存在的输入 | `probe_err_path.json` | rc 1：`splatstudio returned exit code 1: 文件读写失败：系统找不到指定的文件。 (os error 2)` |

产物细节：`final.ply` 为 `binary_little_endian`，`element vertex 55164`，`SH degree: 3`，属性 `x y z scale_0..2 opacity rot_0..3 f_dc_0..2 f_rest_*`（Brush 导出）；工程 `state.json` stage `completed`、`gpuSelection.localDeviceId=gpu-95bd09817d3d9703`、`deviceKind=discreteGpu`；`logs/brush.log` 有 `GPU initialization completed in 0.791s: backend=Vulkan device=NVIDIA GeForce RTX 5070…`；Brush 训练 8000 步。跑完 `tasklist` 无 splatstudio/brush/colmap 残留。

## 坑与限制（实测）

1. **多 GPU 必须显式选卡**：`generate` 不给 `--gpu` 会 4 秒内失败（`CONFIRMATION_REQUIRED`）。适配器现在会自动处理：首次失败且 stderr 含 `CONFIRMATION_REQUIRED`、argv 里没有 `--gpu` 时，调用 `generate <input> --inspect` 取 `data.gpu.recommendedDeviceId`，在剩余超时内带 `--gpu <id>` 重试一次，`auto.gpu` 记录所用设备。也可以自己写 `-- --gpu gpu-95bd09817d3d9703`（设备 ID 用 `generate <input> -- --inspect` 查，不要硬编码）。
2. **`--projects-root` 决定工程落点**：splatstudio 只把 `--projects-root` 当工程根；`--out-dir` 本身不传给 splatstudio。适配器在 `generate`（非 `--inspect`、且用户没在 `--` 后给 `--projects-root`）时自动追加 `--projects-root <out_dir>`（`auto.projects_root` 记录）；否则工程会写到 splatstudio 记住的默认根，out_dir 扫不到产物。用户自己传了 `--projects-root` 时以用户为准。
3. **耗时/规模**：4 s / 120 帧 / 640×480 的合成片段 fast 档 143–171 s（含抽帧、COLMAP 注册 24 帧、Brush 8000 步）；8 GB 显存够用。更长/更高清的真实视频会更久，后台任务建议 `--timeout 2400`；默认 3600。训练期间占 GPU。
4. **`--inspect` 要放在 `--` 之后**（`ooosplat.py generate x.mp4 --out-dir d -- --inspect`），直接写在适配器参数里会被 argparse 拒绝。inspect 只读，不建工程、不训练（7.32 s）。
5. 报错信息：失败时 `error` 为 `splatstudio returned exit code <rc>: <stderr 最后一行>`（如 `文件读写失败：…`）；超时/无产物有单独文案。完整 stderr 在 `stderr_tail`（训练进度很长，只留尾部）。
6. `extract` 输出的是文本（`json_parsed:false` 正常），产物在 out_dir 里按 `frame_*.jpg` 编号；`health`/`probe`/`plan`/`generate` 输出 JSON。
7. sha256 计算只在产物 ≤512 MB 时做（大产物为 null；本轮 final.ply 约 13 MB 有 sha256）。
8. wrapper 不做任意透传子命令；未知子命令会走到 argparse 报错。真实场景（非环绕合成视频）的注册率/质量未评估——本轮的 72.7% 注册率只代表合成片段。

## 返回协议

stdout 单个 JSON；`--help`/`<子命令> --help` 输出纯文本（子命令帮助直接来自 splatstudio）。退出码 0=ok，1=失败。
