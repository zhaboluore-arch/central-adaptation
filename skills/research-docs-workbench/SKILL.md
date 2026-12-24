---
name: research-docs-workbench
description: 研究文档工作台（research.docs）——本机单文件 CLI（wb.py，17 个动作），处理 PDF/DOCX/XLSX/PPTX/Markdown：PDF 文本/元数据/检索/渲染 PNG/合并/拆分/转 Markdown/OCR（pdf_ocr 委托 pytools RapidOCR），DOCX 结构化读与写、DOCX↔Markdown、DOCX→PDF（本机 WPS），XLSX 读与写，PPTX 读与写。需要从 PDF/Word/Excel/PPT 提取内容、生成或修改 .docx/.xlsx/.pptx、合并拆分 PDF、扫描件取字、读回校验文档时使用。不做 PDF 表格抽取、网页正文抽取（这些走 pytools 的 pt.py）。
---

# 研究文档工作台 · research-docs-workbench

- 入口：`C:/中枢核心/中央/能力库/workbenches/research/docs/wb.py`（单文件；不联网、不调用模型、不读 `线路/私库/`）
- 契约：同目录 `workbench.json`（17 个动作的 input/output/verify 说明）、`README.md`（协议、参数、限制）
- 证据：`C:/中枢核心/中央/档案馆/evidence/research-wb/manifest.json`（证据等级 `worked`：35 步 / 302 断言 + 独立重开验证 PASS；`steps/edge_report.json` 107/107 边界用例；`regression_r2_report.json` 40/40）
- 运行环境：`C:/Program Files/Python311/python.exe`（Python 3.11；依赖已装，`-I -S -B -X utf8` 隔离模式也可用）
- 动作：`pdf_text` `pdf_meta` `pdf_pages` `pdf_search` `pdf_merge` `pdf_split` `pdf_to_md` `pdf_ocr` `docx_read` `docx_write` `docx_to_md` `md_to_docx` `docx_to_pdf` `xlsx_read` `xlsx_write` `pptx_read` `pptx_write`（另 `list`、`--list-actions`、`--help`）

## 何时用

- 从 PDF 取文本层 / 元数据 / 目录（TOC）/ 页尺寸 / 判断是否扫描件；在 PDF 里检索（纯文本或正则）；把 PDF 页渲染成 PNG；合并多个 PDF；按范围或每页拆分 PDF；PDF → Markdown。
- 读 .docx 成结构化 JSON（标题/段落/列表/表格/图片/分页符/超链接/run 样式）；用结构化 JSON 生成原生 .docx（自动重开验证）；把 Markdown 转成 .docx；用模板写 .docx；把 .docx 经本机 WPS 转成 PDF。
- 读 .xlsx（值/公式/缓存值/数字格式/合并/冻结/筛选/列宽/超链接）；用结构化 JSON 生成原生 .xlsx（多表/公式/格式/列宽/冻结/筛选/合并/表头样式/超链接）。
- 读 .pptx（版式/标题/形状/段落层级/表格/图片/备注）。
- 需要「写新文件、不覆盖原件、写后读回校验」的文档处理：所有变更型动作默认拒绝覆盖已有文件，并返回 sha256 与 `verify`。

## 何时不用 / 交给 pytools

本工作台**不做 PDF 表格抽取、不做网页正文抽取、不做任意格式转 Markdown**；OCR 由本工作台的 `pdf_ocr` 动作**委托** pytools 的 `pt.py ocr`（RapidOCR/ONNX）完成——wb.py 不重复实现 OCR（与 `docx_to_pdf` 委托 wpscli 同一模式；`pt.py` 缺失时 `pdf_ocr` 返回 `engine_unavailable`，可用环境变量 `PYTOOLS_CLI` 指定）。pytools 统一 CLI 在 `C:/中枢核心/中央/能力库/tools/pytools/pt.py`（协议 `{ok, command, artifacts, facts, error}`；技能名 `pytools-docs` / `pytools-ocr` / `pytools-image` / `pytools-audio`）：

| 场景 | 走哪里 | 说明 |
|---|---|---|
| 扫描件 PDF / 图片 → 文本 | 本工作台 `pdf_ocr`（内部调 `pt.py ocr`）；或直接 `pt.py ocr`（技能 `pytools-ocr`） | `pdf_ocr` 可存 JSON（逐页 lines+score+box 与 text）与纯文本；`pdf_text` 仍只取文本层 |
| PDF 表格抽取（复杂表格/多表） | `pt.py pdf-tables`（pdfplumber/camelot，技能 `pytools-docs`） | 本工作台 `pdf_text` 只取文本层，不识别表格结构 |
| 任意文档 → Markdown（HTML、图片、音频、多格式统一） | `pt.py md`（markitdown，技能 `pytools-docs`） | 本工作台有 `pdf_to_md`（pymupdf4llm）与 `docx_to_md`（正文块） |
| 网页正文抽取 | `pt.py web-text`（trafilatura，技能 `pytools-docs`） | 本工作台只处理本地文件 |
| 图片矢量化/抠图 | `pt.py trace` / `pt.py cutout`（技能 `pytools-image`） | 与本工作台无关 |
| 音频 TTS / 转写 / 效果链 | `pt.py tts` / `transcribe` / `fx`（技能 `pytools-audio`） | 与本工作台无关 |

判断规则：输入是本地 PDF/DOCX/XLSX/PPTX/MD 且要「抽取文本、生成/改写文档、读回校验」→ 用本工作台（扫描件取字用 `pdf_ocr`）；需要表格结构、网页、其它格式统一转 Markdown、图像/音频 → 用 pytools。

## 调用方式（绝对路径）

```bash
# Git Bash（本机 Bash 工具）——单引号包裹 JSON 可直接用
PY="/c/Program Files/Python311/python.exe"
WB="/c/中枢核心/中央/能力库/workbenches/research/docs/wb.py"
"$PY" -B -X utf8 "$WB" --list-actions                                  # 机器可读 JSON 动作清单（workbench.json 全量）
"$PY" -B -X utf8 "$WB" list                                            # 只列动作名
"$PY" -B -X utf8 "$WB" --help
"$PY" -B -X utf8 "$WB" pdf_meta --args '{"input":"C:/path/in.pdf"}'
"$PY" -B -X utf8 "$WB" pdf_text --args-file C:/path/args.json
printf '%s' '{"input":"C:/path/in.pdf"}' | "$PY" -B -X utf8 "$WB" pdf_meta --args -
```

```powershell
# Windows PowerShell 5.1（本机 powershell.exe 5.1，实测）：三个坑——① 给原生程序传参时内层双引号会被剥掉；
# ② 输出含中文时需把 OutputEncoding 设为 UTF-8 才能正确解码；③ 含中文的 .ps1 脚本文件要存为 UTF-8 with BOM。
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)   # 按 UTF-8 解码 wb.py 的输出
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)             # 管道给 stdin 时按 UTF-8 编码
$PY = 'C:\Program Files\Python311\python.exe'
$WB = 'C:\中枢核心\中央\能力库\workbenches\research\docs\wb.py'

& $PY -B -X utf8 $WB --list-actions
& $PY -B -X utf8 $WB list
& $PY -B -X utf8 $WB --help

# 方式 1（最稳，推荐）：--args-file —— 用哈希表生成 UTF-8 JSON 文件
@{ input = 'C:/path/in.pdf'; output = 'C:/path/out.json' } | ConvertTo-Json -Compress | Set-Content -Encoding UTF8 C:\path\args.json
& $PY -B -X utf8 $WB pdf_text --args-file C:\path\args.json

# 方式 2：--args 内层双引号写成 \"（Windows PowerShell 5.1 实测可用；PowerShell 7 请用方式 1 或 3）
& $PY -B -X utf8 $WB pdf_meta --args '{\"input\":\"C:/path/in.pdf\"}'

# 方式 3：stdin（先设好上面的 $OutputEncoding）
'{"input":"C:/path/in.pdf"}' | & $PY -B -X utf8 $WB pdf_meta --args -
```

**不要**在 Windows PowerShell 5.1 里写 `--args '{"input":"C:/path/in.pdf"}'`（内层引号会被剥掉 → `bad_args: --args 不是合法 JSON`）；`--args "{\`"input\`":…}"` 的反引号转义同样不行。Git Bash / bash 里单引号形式没问题。

- `--list-actions` 只读、单独使用（与动作名或 `--args`/`--args-file` 同用 → `bad_args`）。
- 路径参数：相对路径相对**当前工作目录**，或绝对路径（推荐绝对路径，正斜杠或反斜杠均可）。输出父目录会自动创建。
- 推荐总是加 `-B -X utf8`；隔离模式 `-I -S -B -X utf8` 也可（wb.py 启动时自动把 `_vendor/` 与用户级 site-packages 加回 `sys.path`）。

## 返回协议

stdout **只输出一个 JSON**（库的杂散输出会被捕获）：

```json
{
  "ok": true,
  "action": "pdf_text",
  "artifacts": [
    {"path": "C:/…/out/paper_text.json", "sha256": "…", "kind": "json", "bytes": 12345, "rel": "中央/档案馆/…/out/paper_text.json"}
  ],
  "facts": {"…": "动作的实际结果"},
  "verify": {"reopened": true, "page_count_match": true, "chars_match": true},
  "error": null
}
```

- 退出码：`ok=true` → 0；`ok=false` → 1。
- `artifacts[].path` 是**绝对 POSIX 路径**（可直接给上游/流程 runner 的 `$step.<id>.artifacts[0].path`）；`rel` 是相对 `C:/中枢核心` 的路径；`sha256` 是写盘后重新读文件的哈希。
- `facts` 字段见 `--list-actions` 里各动作的 `output.facts`；`verify` 是写后重开读回的结果（`verify.passed` 仅写入型动作有；为 false 时 `ok=false`、`error.type=verify_failed`，`verify.mismatches` 列出差异）。
- 失败时 `error={"type","message"}`；若已写盘但在验证阶段失败，`artifacts` 仍会带上产物以便追查。

| error.type | 含义 |
|---|---|
| `bad_args` | 参数缺失/类型错/越界（如 dpi 5、缺 input、缺 output、`--args` 非 JSON 对象、`--list-actions` 与其它参数同用） |
| `not_found` | 输入文件、document_path、图片、`--args-file` 不存在 |
| `invalid_input` | 输入内容不合法：不是 PDF/DOCX/XLSX、页码越界/无法解析、非法正则、未知样式/块类型、`.xls` 不支持、重复/非法工作表名、未知或越界的 `formats`/`widths` 键、PDF 加密 |
| `output_exists` | 输出已存在且未传 `overwrite:true` |
| `output_conflict` | 输出路径与某个输入相同（一律拒绝，即使 `overwrite:true`；输入含主输入、`template`、docx 块引用的图片 `path`、`embedded` 图片的 `source`/`_source.path`） |
| `unknown_action` | 动作名不在清单中 |
| `verify_failed` | 写后重开读回与预期不一致 |
| `engine_unavailable` | 缺外部引擎（`docx_to_pdf` 找不到 wpscli.exe；`pdf_ocr` 找不到 pytools 的 pt.py；`pptx_read`/`pptx_write` 缺 python-pptx） |
| `conversion_failed` | 外部引擎运行失败或超时（WPS 转换） |
| `exception` | 未预期异常（带 `trace` 前几行） |

**不覆盖原则**：所有变更型动作写新文件；输出已存在且未 `overwrite:true` → `output_exists`；输出与任一输入相同 → `output_conflict`；写文件先写同目录临时文件再 `os.replace` 原子替换。`docx_write`/`md_to_docx` 的 `template` 只读（模板原有正文/表格/图片/分页符原样保留在前，新增块追加其后）。

## 动作一览

| 动作 | 用途 | 必填 | 主要可选参数 | 产物 kind |
|---|---|---|---|---|
| `pdf_text` | 逐页抽取文本层（无 OCR） | `input` | `pages`、`output`、`txt_output`、`max_chars_per_page`、`include_text`、`overwrite` | `json`、`text` |
| `pdf_meta` | 元数据、TOC、页尺寸、文本页统计、`scanned_suspect` | `input` | `output`、`overwrite` | `json` |
| `pdf_pages` | 渲染页面为 PNG（30..600 dpi，rgb/gray，alpha），统计非白像素 | `input` + `out_dir` 或 `output`（单页） | `pages`、`dpi`、`colorspace`、`alpha`、`prefix`、`overwrite` | `png` |
| `pdf_search` | 逐页检索（纯文本按空白拆词 / regex / ignore_case / context / max_hits） | `input`、`query` | `regex`、`ignore_case`、`context`、`max_hits`、`pages`、`output`、`overwrite` | `json` |
| `pdf_merge` | 按顺序合并，每源一个一级书签 | `inputs`（≥2）、`output` | `bookmarks`、`meta`、`overwrite` | `pdf` |
| `pdf_split` | 三种拆分：`parts` / `each_page` / `pages`+`output` | `input` + 模式 | `out_dir`、`parts`、`each_page`、`pages`、`output`、`overwrite` | `pdf` × N |
| `pdf_to_md` | pymupdf4llm 转 Markdown（页块以 `---` 分隔） | `input`、`output` | `pages`、`overwrite` | `markdown` |
| `pdf_ocr` | 扫描件/图片 OCR（委托 pytools `pt.py ocr`，RapidOCR） | `input`（PDF 或 png/jpg/bmp/webp/tif） | `pages`（仅 PDF）、`dpi`（72..600，默认 150）、`min_score`、`output`、`txt_output`、`include_text`、`include_lines`、`timeout`、`overwrite` | `json`、`text` |
| `docx_read` | 按正文顺序读成结构化块（可输出可再消费的 JSON） | `input` | `output`、`include_runs`、`facts_level`、`overwrite` | `json` |
| `docx_write` | 结构化 JSON → 原生 .docx（写后重开验证） | `output`、`document` 或 `document_path` | `base_dir`、`template`、`overwrite` | `docx` |
| `docx_to_md` | .docx → Markdown（标题/段落/列表/引用/代码块/管道表/图片/超链接；图片提取到媒体目录） | `input`、`output` | `media_dir`（默认 `<输出名>_media/`）、`include_tables`、`include_images`、`overwrite` | `markdown` + `image` × N |
| `md_to_docx` | Markdown → DOCX（标题/段落/列表/引用/代码/表格/图片/超链接） | `output`、`input` 或 `markdown`（只能给一个） | `base_dir`、`title`、`author`、`template`、`overwrite` | `docx` |
| `docx_to_pdf` | 本机 WPS clitool 转 PDF | `input`、`output` | `overwrite`、`timeout` | `pdf` |
| `xlsx_read` | 读工作簿（值/公式/缓存/格式/合并/冻结/筛选/列宽/超链接） | `input` | `sheets`、`max_rows`、`output`、`overwrite` | `json` |
| `xlsx_write` | 结构化 JSON → 原生 .xlsx（写后重开验证） | `output`、`workbook` 或 `workbook_path` | `overwrite` | `xlsx` |
| `pptx_read` | 读幻灯片：版式/标题/形状/段落层级/表格/图片/备注 | `input` | `output`、`include_notes`、`overwrite` | `json` |
| `pptx_write` | 结构化 JSON → 原生 .pptx（标题/要点/表格/图片/文本框/备注/核心属性；写后重开验证） | `output`、`presentation` 或 `presentation_path` | `base_dir`、`overwrite` | `pptx` |

各动作的完整参数、`facts` 字段与 `verify` 键以 `wb.py --list-actions` / `workbench.json` 为准。

## 常用示例

```bash
# Git Bash：以下全部实测通过（样例在 档案馆/evidence/research-wb/samples，输出到 /c/temp/out，可自行改路径）
PY="/c/Program Files/Python311/python.exe"
WB="/c/中枢核心/中央/能力库/workbenches/research/docs/wb.py"
S="C:/中枢核心/中央/档案馆/evidence/research-wb/samples"   # 自造样例，可直接试
O="C:/temp/out"                                              # 输出目录（自动创建）

# PDF 元数据 / 逐页文本 / 检索 / 渲染
"$PY" -B -X utf8 "$WB" pdf_meta  --args "{\"input\":\"$S/research_paper.pdf\"}"
"$PY" -B -X utf8 "$WB" pdf_text  --args "{\"input\":\"$S/research_paper.pdf\",\"output\":\"$O/paper_text.json\",\"txt_output\":\"$O/paper_text.txt\"}"
"$PY" -B -X utf8 "$WB" pdf_search --args "{\"input\":\"$S/research_paper.pdf\",\"query\":\"the\",\"max_hits\":3}"
"$PY" -B -X utf8 "$WB" pdf_pages --args "{\"input\":\"$S/research_paper.pdf\",\"pages\":\"1\",\"output\":\"$O/page1.png\",\"dpi\":72}"

# 合并 / 拆分 / 转 Markdown
"$PY" -B -X utf8 "$WB" pdf_merge  --args "{\"inputs\":[\"$S/research_paper.pdf\",\"$S/appendix.pdf\"],\"output\":\"$O/merged.pdf\"}"
"$PY" -B -X utf8 "$WB" pdf_split  --args "{\"input\":\"$S/research_paper.pdf\",\"parts\":\"1-2;3\",\"out_dir\":\"$O/split\"}"
"$PY" -B -X utf8 "$WB" pdf_to_md  --args "{\"input\":\"$S/research_paper.pdf\",\"output\":\"$O/paper.md\"}"
# OCR（扫描件/图片；委托 pytools pt.py ocr，RapidOCR）
"$PY" -B -X utf8 "$WB" pdf_ocr    --args "{\"input\":\"$S/scan_like.pdf\",\"output\":\"$O/scan_ocr.json\",\"txt_output\":\"$O/scan_ocr.txt\"}"

# DOCX：结构化 JSON → docx → 读回 → 转 Markdown / PDF；Markdown → docx
"$PY" -B -X utf8 "$WB" docx_write --args "{\"output\":\"$O/report.docx\",\"document_path\":\"$S/report_spec.json\"}"
"$PY" -B -X utf8 "$WB" docx_read  --args "{\"input\":\"$O/report.docx\",\"output\":\"$O/report_read.json\"}"
"$PY" -B -X utf8 "$WB" docx_to_md --args "{\"input\":\"$O/report.docx\",\"output\":\"$O/report.md\"}"
"$PY" -B -X utf8 "$WB" md_to_docx --args "{\"output\":\"$O/notes.docx\",\"input\":\"$S/notes.md\"}"
"$PY" -B -X utf8 "$WB" docx_to_pdf --args "{\"input\":\"$O/report.docx\",\"output\":\"$O/report.pdf\"}"

# XLSX / PPTX（读 + 写）
"$PY" -B -X utf8 "$WB" xlsx_write --args "{\"output\":\"$O/data.xlsx\",\"workbook_path\":\"$S/data_spec.json\"}"
"$PY" -B -X utf8 "$WB" xlsx_read  --args "{\"input\":\"$O/data.xlsx\"}"
"$PY" -B -X utf8 "$WB" pptx_read  --args "{\"input\":\"$S/deck.pptx\"}"
"$PY" -B -X utf8 "$WB" pptx_write --args "{\"output\":\"$O/deck_written.pptx\",\"presentation_path\":\"$S/deck_spec.json\"}"
```

（更简洁的写法：单引号直接包 JSON，如 `--args '{"input":"C:/path/in.pdf"}'`——Git Bash 可用；Windows PowerShell 5.1 请按上节用 `--args-file` 或 `\"` 转义。）

`docx_read` 的 `output` JSON 可直接作为下一次 `docx_write` 的 `document_path`（读→写→读 `blocks` 相等；内嵌图按 `embedded` + `_source.path` 从源 DOCX 读取并校验 sha256）。

## 参数要点

- **`pages`**：缺省 / `"all"` / `"*"` → 全部页；`"1-3,5"`、`"1-2;3"`（支持中文逗号/分号/顿号）；`[1,2,3]`；反向 `"3-1"` 自动交换；去重保序；1 基；越界或无法解析 → `invalid_input`。
- **`docx_write` 块**：`title`/`heading`（`text` 或 `runs`；heading `level` 0=Title、1..9=Heading N）、`paragraph`（可选 `style`/`align`）、`quote`、`list_item`（`ordered`、`level`）、`list`、`code`（每行一个 No Spacing 段落，Consolas 9pt）、`table`（`style` 默认 Table Grid、`header`、`rows`、`col_widths_cm`）、`image`（`path` 相对 `base_dir`，或 `embedded` + `source`/`_source.path`；`width_cm`/`height_cm`/`caption`）、`page_break`。`runs` 元素：`{"text","bold","italic","underline","font","size_pt","color","link"}`。
- **`md_to_docx` Markdown 子集**：围栏代码、`#`..`######`、`>` 引用、管道表、`-`/`*`/`+` 与 `1.` 列表（缩进 2 空格升一级）、独立图片 `![alt](path)`、`---` 水平线跳过、其余连续行合并为段落；行内 `**粗体**`、`*斜体*`、`` `代码` ``、`[文字](url)`。不是 CommonMark 全集。`input` 与 `markdown` 只能给一个（同给 → `bad_args`）。
- **`template`**（`docx_write`/`md_to_docx`）：模板原有正文/表格/图片/分页符原样保留在前，新增块追加其后；验证只比对新增部分（`verify.template_paragraphs`、`facts.template_base`）；模板只读，输出与模板相同 → `output_conflict`。
- **`xlsx_write` 单元格**：普通值（数字/字符串/布尔/ISO 日期字符串）；`=` 开头的字符串 → 公式；单元格对象 `{"v": 值, "f": "公式", "format": "0.0%", "bold", "italic", "color", "fill", "align", "wrap", "hyperlink"}`。`formats`/`widths` 的键：列字母（`"A"`）、表头名或 0 基列索引的数字字符串（`"0"`=列 A；负值/越界 → `invalid_input`）。`header_style`：缺省/`true`=默认（粗体+填充 `DDEBF7`+字色 `1F3864`），`false`=关闭，或对象 `{bold,italic,color,fill}`；其它类型 → `bad_args`。`freeze_header`/`freeze`/`autofilter`/`merges`/`start_row`。
- **`xlsx_read`**：公式格有缓存给缓存值，否则 `rows` 给公式串、`cached_available=false`（openpyxl 不计算公式）。`sheets` 可过滤、`max_rows` 截断（`truncated=true`）。

## 限制

- **`pdf_text` 不做 OCR**：扫描件/纯位图 PDF 的 `pdf_text` 返回 `chars=0`、`empty_pages` 列出、`pdf_meta` 标 `scanned_suspect=true`；扫描件/图片用 `pdf_ocr`（委托 pytools `pt.py ocr`，RapidOCR；`pt.py` 缺失 → `engine_unavailable`，可用环境变量 `PYTOOLS_CLI` 指定）。OCR 结果质量取决于 RapidOCR，非人工校对。
- **不加密/不解密**：加密 PDF（`needs_pass`）→ `invalid_input`；`pdf_merge` 仅尝试空密码。
- `pdf_merge` 原样拷贝页面，不重排/旋转/压缩；每源只加一个一级书签。`pdf_to_md` 是 pymupdf4llm 的启发式结果（看 `verify.char_coverage`）。
- `docx_read` 只读 python-docx 能表达的正文：不读页眉页脚/批注/修订/文本框/嵌套表。`docx_write` 不改页眉页脚、批注、修订、域、目录、分节。`docx_to_md` 只转正文块（分页符、页眉页脚、批注、修订、文本框、嵌套表不转），图片提取到媒体目录并在 md 中用相对路径引用。
- `docx_to_pdf` 依赖本机 WPS clitool（自动查找 `%LOCALAPPDATA%\Kingsoft\WPS Office\*\clitool\wpscli.exe`，可用环境变量 `WPS_CLI` 指定）；找不到只有该动作返回 `engine_unavailable`；版式由 WPS 决定。
- `xlsx_read` 不支持 `.xls`/`.xlsb`；`xlsx_write` 不写图表/图片/数据验证/条件格式/透视表。`pptx_read` 不解析 SmartArt/动画/切换；`pptx_write` 只写标题/要点/表格/图片/文本框/备注/核心属性（不写图表、SmartArt、组合形状、动画与切换）。
- 不联网、不调用模型、不读取 `线路/私库/`；只处理本地文件。输出请放在可写目录（如 `C:/Users/Administrator/AppData/Local/Temp/…` 或项目 `out/` 目录），不要覆盖输入原件（会被 `output_conflict` 拒绝）。

## 自描述与校验

```powershell
# 机器可读动作清单（17 个动作 + 每个动作的 input/output/verify 契约 + limits）
& 'C:\Program Files\Python311\python.exe' -B -X utf8 'C:\中枢核心\中央\能力库\workbenches\research\docs\wb.py' --list-actions
```

- 证据与复跑：`档案馆/evidence/research-wb/run_evidence.py`（35 步 302 断言）→ `test_edge.py`（107 个边界用例）→ `regression_r2.py`（5 项回归 40 断言）。注意 `run_evidence.py` 会重建 `out/` 与 `steps/`，重跑后要再跑一次 `test_edge.py`。
- 本技能副本位于：`~/.claude/skills/research-docs-workbench/SKILL.md`、`~/.agents/skills/research-docs-workbench/SKILL.md`、`~/.codex/skills/research-docs-workbench/SKILL.md`、`~/.gemini/config/skills/research-docs-workbench/SKILL.md`、`%APPDATA%/kimi-desktop/daimon-share/daimon/skills/research-docs-workbench/SKILL.md`；源文件在 `C:/中枢核心/中央/能力库/workbenches/research/docs/SKILL.md`。
