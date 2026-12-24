---
name: pytools-ocr
description: pytools OCR（pt.py ocr，RapidOCR/ONNX）——把图片（png/jpg/bmp/webp/tif）或 PDF 扫描页直接识别成文本，返回每行文本、置信度与四点多边形框；支持页码范围与 DPI、置信度过滤、输出 txt 或带框 JSON、--plain 纯文本。适合扫描件、截图、含字插图取字，或 PDF 无文本层时。普通带文本层的 PDF 抽取请用 research-docs-workbench。
---

# pytools-ocr · pt.py ocr（RapidOCR）

- 入口：`C:/中枢核心/中央/能力库/tools/pytools/pt.py`
- 依赖：`rapidocr-onnxruntime 1.4.4` + `onnxruntime`（本机已装，模型随包内置，离线）；PDF 输入用 `pypdfium2` 渲染每页
- 运行：`& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\tools\pytools\pt.py' ocr ...`
- 输出：stdout 单个 JSON `{ok, command, artifacts, facts, error}`；退出码 0/1。

## 何时用

- 扫描件 PDF / 图片 → 文本（中英文混排实测可识别）。
- 只需要文字：`-o out.txt` 或 `--plain`；需要定位（行框 + 置信度）：`-o out.json`，或读 `facts.lines[]`（`{text, score, box:[[x,y]×4], page}`）。
- 先判断 PDF 有没有文本层可用 `research-docs-workbench` 的 `pdf_text`；没有文本层再走本命令。

## 命令

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$PT = 'C:\中枢核心\中央\能力库\tools\pytools\pt.py'

# 图片 → 文本
& $PY -B -X utf8 $PT ocr scan.png -o out/scan.txt --overwrite
& $PY -B -X utf8 $PT ocr scan.png --plain

# 带框与置信度 JSON
& $PY -B -X utf8 $PT ocr scan.png -o out/scan.json --overwrite

# 扫描 PDF（逐页渲染后识别；--pages all|1-3,5；--dpi 默认 150）
& $PY -B -X utf8 $PT ocr scanned.pdf --pages 1-3 -o out/scanned.txt --overwrite
& $PY -B -X utf8 $PT ocr scanned.pdf --dpi 220 --min-score 0.6 -o out/scanned.json --overwrite
```

## 要点

- `--min-score` 过滤低置信度行；`--dpi` 越高越准越慢（扫描件建议 200-300）。
- PDF 多页时 `facts.text` 以 `--- page N ---` 分段；`facts.pages[]` 每页 `{page, width, height, lines, text}`。
- 中文识别偶有空格差异（例：`OCR smoke line 12345` 识别为 `OCR / smoke / line / 345`），需要精确数字/编号时建议提高 DPI 并查看 `score`。
- 只支持上面列出的图片与 PDF；其它格式先转换。
- 证据：`C:/中枢核心/中央/施工/pytools适配/evidence/out/ocr-*.json`（图片 + 2 页 PDF 实测通过）。
