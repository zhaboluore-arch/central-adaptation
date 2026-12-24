---
name: pytools-image
description: pytools 图像处理（pt.py trace / cutout）——vtracer 把位图转成可编辑 SVG 矢量（photo/logo/binary/pixel 预设，可调颜色精度/层差/去噪点）；rembg 抠图输出透明背景 PNG（u2net 等模型，只查本地模型，不自动下载）。需要矢量化图标/插画/扫描线稿或去除背景时使用。可编辑分层 SVG 绘画稿请用 paint-svg-layers 工作台。
---

# pytools-image · pt.py trace / cutout

- 入口：`C:/中枢核心/中央/能力库/tools/pytools/pt.py`
- 依赖：`vtracer 1.0.0`；`rembg 2.0.91`（抠图模型 `~/.u2net/u2net.onnx` 已在位，175,997,641 字节，实测可用）
- 运行：`& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\tools\pytools\pt.py' <trace|cutout> ...`

## trace（位图 → SVG，vtracer）

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$PT = 'C:\中枢核心\中央\能力库\tools\pytools\pt.py'

& $PY -B -X utf8 $PT trace logo.png -o out/logo.svg --preset logo --overwrite
& $PY -B -X utf8 $PT trace photo.jpg -o out/photo.svg --preset photo --overwrite
& $PY -B -X utf8 $PT trace lineart.png --preset binary -o out/lineart.svg --overwrite
```

- 预设：`photo`（默认，彩色堆叠样条）/ `logo`（高色准、去更多噪点）/ `binary`（二值，适合线稿印章）/ `pixel`（多边形像素风）。
- 细调：`--mode spline|polygon|none`、`--clustering color-cluster|binary`、`--hierarchical stacked|cutout`、`--filter-speckle`、`--color-precision`、`--layer-difference`、`--corner-threshold`、`--length-threshold`、`--path-precision` 等；`facts.path_count` 是生成的 `<path>` 数。
- 不传 `-o` 时输出与输入同名的 `.svg`。输入支持 png/jpg/bmp/webp/gif/tif。

## cutout（抠图 → RGBA PNG，rembg）

```powershell
# 先查本地模型（不联网、不下载）
& $PY -B -X utf8 $PT cutout --model u2net --check-only
# 处理（模型存在时）
& $PY -B -X utf8 $PT cutout photo.jpg -o out/photo_cutout.png --overwrite
& $PY -B -X utf8 $PT cutout photo.jpg --model bria-rmbg --alpha-matting --post-process -o out/c.png --overwrite
```

- **模型纪律**：本命令只查本地模型文件，**不会自动下载**。当前本机 `u2net` 模型在旧布局 `C:/Users/Administrator/.u2net/u2net.onnx`（rembg 兼容读取 `~/.u2net` 与新布局 `~/.rembg/models/<name>/<name>.onnx`）；模型缺失时返回 `ok:false, error.type="model_missing"` 并给出期望路径，可把对应 `.onnx` 放到 `~/.rembg/models/<name>/<name>.onnx` 或设 `REMBG_HOME`/`U2NET_HOME`。`--check-only` 可单独查询状态。
- 模型名：`u2net`（默认）、`u2netp`、`u2net_human_seg`、`u2net_cloth_seg`、`bria-rmbg`、`silueta`、`birefnet-general` 等（`--check-only --model 任意错误名` 会列出全部可用名）。
- 输出：RGBA PNG；`facts.alpha` 给出透明/不透明/半透明像素数与覆盖率；`--only-mask` 只出蒙版，`--bgcolor R,G,B[,A]` 合成底色。
- 证据：`C:/中枢核心/中央/施工/pytools适配/evidence/out/trace-*.json`、`cutout-check.json`、`cutout-run.json`（u2net 实测：720×220 样例 → RGBA，透明 135,524px / 不透明 607px / 半透明 22,269px，覆盖率 0.1444，1.5s，均 worked）。
