---
name: pytools-docs
description: pytools 文档补全（pt.py：md / pdf-tables / web-text）——与 research-docs-workbench 互补：markitdown 任意文档/HTML/CSV/PDF → Markdown；pdfplumber/camelot 抽取 PDF 表格与文本（带页码、表格二维数据、Markdown 输出）；trafilatura 抽取网页正文（URL 或本地 HTML，txt/markdown/json 带元数据）。需要 PDF 表格结构、网页正文、非 Office 格式统一转 Markdown 时使用。普通 PDF 文本/DOCX/XLSX 的读写仍走 research-docs-workbench；扫描件 OCR 走 pytools-ocr。
---

# pytools-docs · pt.py 文档三件套

- 入口：`C:/中枢核心/中央/能力库/tools/pytools/pt.py`（单文件；Python 3.11）
- 运行：`& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\tools\pytools\pt.py' <命令> ...`
- 协议：stdout 只输出一个 JSON `{ok, command, artifacts, facts, error}`；退出码 0/1；`--plain` 只打印纯文本。
- 不读 `线路/私库/`，不打印密钥；除 `web-text <URL>` 外全部离线。

## 何时用 / 不用（与 research-docs-workbench 的分工）

| 需求 | 走哪里 |
|---|---|
| PDF 文本/元数据/TOC/检索/渲染 PNG/合并拆分、DOCX/XLSX/PPTX 读写、PDF→MD(doc) | `research-docs-workbench` 的 `wb.py` |
| **PDF 表格结构抽取**（单元格二维数组） | 本技能 `pt.py pdf-tables`（pdfplumber 默认；复杂表格用 `--engine camelot`） |
| **网页正文**（新闻/博客/公告，去导航页脚） | 本技能 `pt.py web-text` |
| **任意文档 → Markdown**（HTML、CSV、PDF 表格版、其它 markitdown 支持的格式） | 本技能 `pt.py md` |
| 扫描件/图片 → 文本 | `pytools-ocr` 的 `pt.py ocr` |

## 命令速查

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$PT = 'C:\中枢核心\中央\能力库\tools\pytools\pt.py'

# 1) 任意文档 → Markdown（markitdown；HTML/CSV/PDF 实测可用；纯图片自动回退 RapidOCR 取字）
& $PY -B -X utf8 $PT md in.html -o out.md --overwrite
& $PY -B -X utf8 $PT md in.csv --plain
& $PY -B -X utf8 $PT md scan.png -o out/scan.md --overwrite   # facts.ocr_fallback=true 表示走了 OCR

# 2) PDF 表格 + 文本（pdfplumber 默认；输出 .json / .md / .txt）
& $PY -B -X utf8 $PT pdf-tables in.pdf -o out/tables.json --overwrite
& $PY -B -X utf8 $PT pdf-tables in.pdf -o out/tables.md --overwrite
& $PY -B -X utf8 $PT pdf-tables in.pdf --pages 1-3,5 --tables-only
# 复杂表格（有表格线用 lattice，无表格线用 stream）：
& $PY -B -X utf8 $PT pdf-tables in.pdf --engine camelot --flavor lattice -o out/camelot.json --overwrite

# 3) 网页正文（trafilatura；URL 需联网，本地 .html 离线）
& $PY -B -X utf8 $PT web-text "https://example.com/article" -o out/article.md --format markdown --overwrite
& $PY -B -X utf8 $PT web-text local.html --format json
& $PY -B -X utf8 $PT web-text "https://…" --plain --no-comments
```

## 要点

- `pdf-tables`：`facts.tables[]` 每项 `{page, table_index, rows, cols, data[][]}`；`facts.pages[]` 每页文本；`facts.markdown` 为文本 + GFM 表格。`pdfplumber` 快且不依赖 ghostscript；`camelot` 对表格线敏感（lattice），实测 3×3 线框表 accuracy 100%。`--table-settings '<json>'` 可透传 pdfplumber 表格策略。
- `web-text`：`--format txt|markdown|json`；`json` 含 title/date/text 等元数据；`--favor-precision` / `--favor-recall` 权衡；URL 抓取先试 `trafilatura.fetch_url`，返回空时自动回退 `requests`（带浏览器 UA，`facts.fetcher` 标明来源；本机实测 wikipedia/example.com 均走 requests 成功）；JS 渲染页抓不到正文会报 `empty`（换用浏览器抓取或离线 HTML）。
- `md`：markitdown 对 HTML/CSV/PDF 有效；对纯图片（无 exiftool/LLM 客户端）结果为空的场景，默认自动回退 RapidOCR 取字并设 `facts.ocr_fallback=true`（`--no-ocr-fallback` 可关闭）；需要按行定位/更多参数仍用 `pytools-ocr`。
- 通用：输出文件已存在需 `--overwrite`；`-o` 扩展名决定产物类型（`.json`/`.md`/`.txt`）；`artifacts[]` 带 `sha256` 与 `bytes`。
- 证据：`C:/中枢核心/中央/施工/pytools适配/evidence/out/`（`md-*.json`、`pdftables-*.json`、`webtext-*.json`）。
