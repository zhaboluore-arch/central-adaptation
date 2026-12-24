---
name: paint-svg-layers
description: 分层 SVG 绘画工作台（paint.svg-layers）——本机单文件 CLI（wb.py），以分层可编辑 SVG 为原生源：建画布、加图层、画 rect/circle/ellipse/line/polyline/polygon/path/text、局部 edit（只改一层并证明其他层不变；移锚点/拖手柄/增删节点）、加渐变与 clipPath、嵌入参考图、轮廓 trace、render PNG、分层 export、inspect 解析样式与字体度量。需要可编辑矢量绘画稿、改局部保整体、渲染或分层导出时使用。批量位图矢量化/抠图走 pytools pt.py。
---

# 分层 SVG 绘画工作台 · paint-svg-layers

- 入口：`C:/中枢核心/中央/能力库/workbenches/paint/svg-layers/wb.py`（单文件；不联网、不调用模型、不读 `线路/私库/`）
- 契约：同目录 `workbench.json`（10 个动作的 input/output/verify 说明）、`README.md`（分层 SVG 约定、参数、verify 字段、限制）
- 证据：`C:/中枢核心/中央/档案馆/evidence/paint-wb/`（证据等级 `worked`：演练 38/38 步、独立核对 23/23；契约测试现 72 项。2026-12-20 边界补做新增的能力与实测见 `C:/中枢核心/中央/施工/绘画工作台/回报.md` §五）
- 运行环境：`C:/Program Files/Python311/python.exe`（Python 3.11；lxml 6.2、numpy 2.4、Pillow 13、resvg-py 0.5 已装）
- 动作：`new_canvas` `add_layer` `draw` `inspect` `edit` `render` `import_ref` `trace` `export` `add_def`（另 `--list-actions`）

## 何时用

- 要交付**原生可编辑的分层矢量稿**（Inkscape / Illustrator / 浏览器可直接打开继续编辑）：每个图层是根级 `<g id=… inkscape:label=… data-wb-role=…>`，文档顺序自下而上。
- 需要「只改其中一层、其他层原样不动」并用逐层语义摘要证明（`edit` 的 `verify.other_layers_unchanged` / `changed_layers`）。
- 想把参考图（PNG/JPEG）作为**锁定参考层**内嵌进 SVG（`import_ref`），或从位图轮廓生成矢量路径（`trace`）。
- 把分层 SVG 渲染成 PNG（可指定尺寸/缩放/底色/只渲染某些层），或按层导出透明底 PNG + 单层 SVG + manifest（`export`）。
- 需要「写新文件、不覆盖原件、写后从磁盘重开读回校验并返回 sha256」的绘画流程。

## 何时不用 / 交给 pytools

本工作台**只做分层 SVG 的建/改/读回/渲染/导出**，不重复封装通用位图 AI 工具。批量位图矢量化、抠图由 pytools 组封装在 `C:/中枢核心/中央/能力库/tools/pytools/pt.py`（已就绪，实测有 `trace` / `cutout` 子命令）：

| 场景 | 走哪里 | 说明 |
|---|---|---|
| 整张位图 → 紧凑矢量 SVG（批量、彩色堆叠、AI/高精度描摹） | `pt.py trace`（vtracer，`--preset photo/logo/binary/pixel`） | 本工作台 `trace` 只做单色掩码轮廓环（alpha/luma/color），适合把参考图某个色块变成可编辑 path，不做多层彩色自动描摹 |
| 抠图 / 去背景 | `pt.py cutout`（rembg） | 抠完的透明 PNG 可再 `import_ref` 进参考层，或用本工作台 `trace` 的 `mode:"alpha"` 描轮廓 |
| 图像生成 / 自动上色 / AI 风格化 | 生成式工具（即梦等） | 本工作台不做 |

判断规则：要**可编辑分层 SVG、局部可改、逐层验证、渲染/分层导出** → 用本工作台；要把整张照片/插画批量自动矢量化或抠图 → 用 pytools `pt.py`。

## 调用方式（绝对路径）

**必须用非 `-I` 的 Python**：`resvg_py` 装在用户级 site-packages，`wb.py` 启动时 `_bootstrap_user_site()` 会把它加回 `sys.path`；加了 `-I`（隔离模式）会禁用 site，`render`/`export` 报 `missing_dependency`。推荐统一用 `-B -X utf8`。

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$WB = 'C:\中枢核心\中央\能力库\workbenches\paint\svg-layers\wb.py'

# 0) 自描述：机器可读 JSON 动作清单（workbench.json 全量：ok/action/id/name/domain/version/evidence/entry/invocation/protocol/count/actions/requires/notes）
& $PY -B -X utf8 $WB --list-actions
# --list-actions 只读、单独使用；与动作名、--args、--args-file 同用 → invalid_args（退出码 1）

# 1) 动作 + JSON 参数（三种传参等价）
& $PY -B -X utf8 $WB <action> --args '{"out":"C:/temp/demo.svg", ...}'
& $PY -B -X utf8 $WB <action> --args-file C:\path\args.json
Get-Content -Raw -Encoding UTF8 C:\path\args.json | & $PY -B -X utf8 $WB <action> --args -
```

- 路径参数：相对路径相对**当前工作目录**，或绝对路径（推荐绝对路径，正斜杠或反斜杠均可）；`out` / `out_dir` 的父目录会自动创建。
- PowerShell 里 `--args` 用单引号包住 JSON；中文或含引号时用 `--args-file` 最稳。
- 未知动作 → `error.code="unknown_action"`，`error.detail.available` 列出全部 10 个动作名。

## 返回协议

stdout **只输出一个 JSON**（`allow_nan=False`）；退出码 0=成功、1=失败：

```json
{
  "ok": true,
  "action": "draw",
  "artifacts": [{"path": "C:/…/02_draw.svg", "sha256": "…64位…", "kind": "svg", "role": "layered-svg", "bytes": 1234}],
  "facts":  {"layer": "character", "added": ["circle-1"], "object_count": 9},
  "verify": {"other_layers_unchanged": true, "changed_layers": ["character"], "input_unchanged": true, "output_reopened": true},
  "error":  null
}
```

- 失败时 `ok:false`、`error:{"code","message","detail"}`、`artifacts:[]`。
- `artifacts[].path` 是**绝对路径**；`sha256` 是写盘后从磁盘重新读回的哈希。
- 变更型动作（`add_layer`/`draw`/`edit`/`import_ref`/`trace`/`add_def`）统一用 `verify_mutation`：逐层/逐对象语义摘要（`sha256(exclusive-c14n, 去掉元素间纯缩进空白)`），字段含 `changed_layers`、`added_layers`、`removed_layers`、`other_layers_unchanged`、`only_target_layers_changed`、`object_changes`、`layer_digests_before|after`、`target_layers`、`input_unchanged`、`output_reopened`、`xml_wellformed`、`sha256_matches_file`。`add_def` 的目标层为空（`changed_layers:[]`，另加 `defs_added`、`defs_ids_unique`、`defs_after_reopen`）。
- **不覆盖原则**：输出与输入 `svg` 同一文件 → `same_path`；`out` 已存在且未传 `"overwrite": true` → `file_exists`；输入文件永不被改写（`verify.input_unchanged`）。

| error.code | 含义 |
|---|---|
| `unknown_action` | 动作名不在清单中（`detail.available` 给可用动作） |
| `invalid_args` / `invalid_json` | 参数缺失/类型错/越界/未知键；`--args` 不是 JSON 对象；`--list-actions` 与其它参数同用 |
| `file_not_found` / `file_exists` / `same_path` / `io_error` | 输入不存在；输出已存在；输出=输入；读写失败 |
| `invalid_svg` | 输入不是可解析的分层 SVG / XML 不合法 |
| `invalid_color` / `invalid_id` / `invalid_path` / `invalid_transform` / `invalid_image` | 颜色、id、路径串、transform、参考图（仅 PNG/JPEG，损坏同报）不合法 |
| `layer_not_found` / `layer_ambiguous` / `layer_locked` / `layer_exists` | 图层找不到 / 名称不唯一 / 已锁定 / id 已占用 |
| `object_not_found` / `object_exists` / `unsupported_type` / `no_ops` | 对象不存在 / 重复 id / 不支持的绘制类型 / `edit` 的 `ops` 为空 |
| `render_failed` / `missing_dependency` / `internal_error` | 光栅化失败 / 缺包（如误加 `-I`） / 未预期异常 |

## 动作一览

| 动作 | 用途 | 必填 | 主要可选参数 | 产物 |
|---|---|---|---|---|
| `new_canvas` | 新建分层 SVG 画布 | `out, width, height` | `background, title, layers[{id,name,role,locked,visible,opacity}], overwrite` | SVG（role `canvas`） |
| `add_layer` | 加图层（默认最顶） | `svg, out` | `above\|below\|index, id, name, role(paint/background/reference/trace), locked, visible, opacity, overwrite` | SVG |
| `draw` | 在指定图层末尾画对象 | `svg, out, layer` + `objects:[…]` 或单对象顶层简写 | 类型 `rect circle ellipse line polyline polygon path text`；公共样式 `id/fill/stroke/stroke-width/opacity/fill-opacity/stroke-opacity/stroke-linecap/stroke-linejoin/stroke-dasharray/stroke-miterlimit/transform/clip-path`（`clip-path:"url(#id)"` 或 `"none"`） | SVG |
| `inspect` | 只读解析：画布/图层/对象/bbox/颜色/摘要/defs/解析后样式 | `svg` | `measure_text`(默认 false；true 用本机字体实测文字宽度，`bbox_kind:"measured"`) | 无新文件（`artifacts[0]` 为源 SVG，role `source`） |
| `edit` | 局部编辑（全部成功才写盘） | `svg, out` + `ops:[{op,…}]` 或顶层单 op 简写 | 8 种 op：`set_attrs set_text transform path_nodes delete reorder duplicate set_layer`；`overwrite` | SVG |
| `render` | SVG → RGBA PNG（resvg） | `svg, out` | `scale(0,64]` 或 `width/height(1..32768)`（互斥）、`background`、`hide:[层]` / `layers:[层]`（互斥）、`overwrite` | PNG（role `render`） |
| `import_ref` | 嵌入 PNG/JPEG 为锁定参考层 | `svg, out, image` | `id, name, x, y, width, height, fit(contain\|stretch\|cover), above\|below, overwrite` | SVG |
| `trace` | 位图轮廓 → path（单色掩码） | `svg, out` + `image\|source_layer` + `layer\|new_layer` | `mode(auto\|alpha\|luma_dark\|luma_light\|color), color, tolerance(32), min_area(0), simplify(0), include_holes(true), fill, stroke, stroke-width, opacity, name, overwrite` | SVG |
| `export` | 分层导出：每层 PNG/单层 SVG + manifest | `svg, out_dir` | `prefix("layer"), format(both\|png\|svg), scale, include_hidden(false), overwrite` | 多文件 + `{prefix}__manifest.json` |
| `add_def` | 往 `<defs>` 加线性/径向渐变或 clipPath（只增不改） | `svg, out` + `defs:[{type,…}]` | `linearGradient{id?,stops,x1,y1,x2,y2,gradientUnits,spreadMethod}`、`radialGradient{id?,stops,cx,cy,r,fx,fy,…}`、`clipPath{id?,clipPathUnits,children:[rect/circle/ellipse/line/polyline/polygon/path]}`；`overwrite` | SVG |

各动作的完整参数、`facts`、`verify` 字段以 `wb.py --list-actions` / `workbench.json` 为准。

## 常用示例（可直接运行）

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$WB = 'C:\中枢核心\中央\能力库\workbenches\paint\svg-layers\wb.py'
$O  = 'C:/Users/Administrator/AppData/Local/Temp/paint-demo'

# 1) 建画布（640×480 米白底，自动加 background 层）
& $PY -B -X utf8 $WB new_canvas --args "{`"out`":`"$O/01.svg`",`"width`":640,`"height`":480,`"background`":`"#f4f1ea`",`"title`":`"demo`"}"

# 2) 加角色层，画圆 + 贝塞尔路径 + 文字
& $PY -B -X utf8 $WB add_layer --args "{`"svg`":`"$O/01.svg`",`"out`":`"$O/02.svg`",`"id`":`"character`",`"name`":`"角色`"}"
& $PY -B -X utf8 $WB draw --args "{`"svg`":`"$O/02.svg`",`"out`":`"$O/03.svg`",`"layer`":`"character`",`"objects`":[{`"type`":`"circle`",`"id`":`"head`",`"cx`":320,`"cy`":200,`"r`":60,`"fill`":`"#e76f51`"},{`"type`":`"text`",`"id`":`"title`",`"x`":320,`"y`":420,`"text`":`"分层 SVG`",`"font-size`":28,`"text-anchor`":`"middle`",`"fill`":`"#264653`"}]}"

# 3) 只改 head 的颜色（其他层/其他对象摘要不变），再渲染 PNG 与只渲染 character 层
& $PY -B -X utf8 $WB edit --args "{`"svg`":`"$O/03.svg`",`"out`":`"$O/04.svg`",`"op`":`"set_attrs`",`"object`":`"head`",`"attrs`":{`"fill`":`"#2a9d8f`"}}"
& $PY -B -X utf8 $WB render --args "{`"svg`":`"$O/04.svg`",`"out`":`"$O/04.png`",`"scale`":2}"
& $PY -B -X utf8 $WB render --args "{`"svg`":`"$O/04.svg`",`"out`":`"$O/04_character.png`",`"layers`":[`"character`"],`"background`":`"#ffffff`"}"

# 4) 读回事实（只读）与分层导出
& $PY -B -X utf8 $WB inspect --args "{`"svg`":`"$O/04.svg`"}"
& $PY -B -X utf8 $WB export --args "{`"svg`":`"$O/04.svg`",`"out_dir`":`"$O/layers`",`"prefix`":`"demo`",`"format`":`"both`"}"
```

```bash
# 5) 渐变 + clipPath + 手柄/插节点（Git Bash；沿用上面 PowerShell 示例在 $O 生成的 04.svg）
PY='C:/Program Files/Python311/python.exe'
WB='C:/中枢核心/中央/能力库/workbenches/paint/svg-layers/wb.py'
O='C:/Users/Administrator/AppData/Local/Temp/paint-demo'

# add_def：线性渐变 sky + 圆形裁剪 clipCircle
"$PY" -B -X utf8 "$WB" add_def --args '{"svg":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/04.svg","out":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/05.svg","defs":[{"type":"linearGradient","id":"sky","x1":"0%","y1":"0%","x2":"0%","y2":"100%","stops":[{"offset":0,"color":"#ffcf4a"},{"offset":"100%","color":"#c1121f"}]},{"type":"clipPath","id":"clipCircle","children":[{"type":"circle","cx":320,"cy":200,"r":80}]}]}'
# draw 引用 url(#sky) / url(#clipCircle)，并加一条三次曲线 curve
"$PY" -B -X utf8 "$WB" draw --args '{"svg":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/05.svg","out":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/06.svg","layer":"character","objects":[{"type":"rect","id":"skyRect","x":0,"y":0,"width":640,"height":480,"fill":"url(#sky)","clip-path":"url(#clipCircle)"},{"type":"path","id":"curve","d":"M 120 360 C 160 300 240 300 280 360","fill":"none","stroke":"#264653","stroke-width":3}]}'
# edit path_nodes：在节点 0 之后的曲线段 t=0.5 插入锚点（形状不变，新节点下标 1），再单独拖它的 in 手柄
"$PY" -B -X utf8 "$WB" edit --args '{"svg":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/06.svg","out":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/07.svg","op":"path_nodes","object":"curve","action":"insert_node","node":0,"t":0.5}'
"$PY" -B -X utf8 "$WB" edit --args '{"svg":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/07.svg","out":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/08.svg","op":"path_nodes","object":"curve","action":"move_handle","node":1,"handle":"in","to":[170,290]}'
# inspect 带字体度量（只读；title 的 bbox_kind 变为 measured）
"$PY" -B -X utf8 "$WB" inspect --args '{"svg":"C:/Users/Administrator/AppData/Local/Temp/paint-demo/08.svg","measure_text":true}'
```

小技巧：在 PowerShell 里拼复杂 JSON 容易出错，建议写一个 UTF-8 的 `args.json` 再用 `--args-file`；或在本 bash（Git Bash）里直接 `--args '{"svg":"C:/…/01.svg",…}'`。

## 参数要点

- **图层引用**：`layer` / `above` / `below` 传图层 `id`（精确）或唯一 `inkscape:label`（重名 → `layer_ambiguous`）。锁定层（`import_ref` 建出的参考层）上 `draw`/`edit`/`trace`/`delete`/`reorder`/`transform` → `layer_locked`；解锁唯一入口是 `edit` 的 `{"op":"set_layer","layer":"reference","locked":false}`。
- **`draw` 几何键**：rect `x,y,width,height,rx?,ry?`；circle `cx,cy,r`；ellipse `cx,cy,rx,ry`；line `x1,y1,x2,y2`；polyline `points≥2`；polygon `points≥3`；path `d`（M/L/H/V/C/S/Q/T/A/Z 及小写，落盘归一化为绝对 M/L/C/Q/Z，A→C）；text `x,y,text` + `font-size(16)/font-family(sans-serif)/font-weight/font-style/text-anchor/letter-spacing`。缺省 fill `#000000`（polyline 默认 `none`；line 无填充）；给 `stroke` 未给 `stroke-width` 默认 1。
- **`edit` 的 8 种 op**：`set_attrs{object,attrs}`（值 `null` 删除属性；path 可改 `d`；可写 `clip-path`）、`set_text{object,text,attrs?}`、`transform{target,ops|transform,mode(append|prepend|replace)}`（ops 项 translate/scale/rotate/skewX/skewY/matrix）、`path_nodes{object,action,…}`（见下）、`delete{object}|{layer,force?}`、`reorder{layer|object,to|above|below|index}`、`duplicate{object,new_id?,dx?,dy?|offset}`、`set_layer{layer,name?,opacity?,visible?,locked?,role?}`。任一步失败整个动作不落盘。
- **`path_nodes` 的 action**（节点下标从 0 起：M 起点与其后每个 L/C/Q 段终点各一个，Z 不算）：`move_node{node,to:[x,y],move_handles?=true}`；`move_handle{node,handle:"in"|"out",to:[x,y]}`（C 的 in=本段第二控制点、out=下一段第一控制点；Q 的 in/out 都是唯一控制点；无手柄 → `invalid_args`）；`insert_node{node,t?=0.5}`（在 `node` 之后的线段上 de Casteljau 分割，形状不变，新节点下标 `node+1`）；`delete_node{node}`（**破坏性**：删 END 锚点即删去结束于它的那段，下一条命令改从前一锚点起笔；M 起点仅当其后无绘制段时可删；删空 → `invalid_args`）；`translate{dx?,dy?}`；`set_d{d}`。
- **`inspect` 附加字段**：`facts.defs=[{id,type}]`、`defs_count`、`css_rule_count`；每个对象带 `style_resolved`（祖先继承 + `<style>` 的 `tag`/`.class`/`#id` 简单选择器 + 行内 `style`，呈现属性优先级最低）和 `clip_path`；`measure_text:true` 时 text 的 `bbox_kind:"measured"`，`geometry` 多 `measured_width/measured_ascent/measured_descent/measured_font`（字体取自 `C:/Windows/Fonts`，中文回退 msyh/simhei/simsun/ARIALUNI；找不到则仍 `estimated`）。
- **`add_def`**：`defs` 非空列表；渐变 `stops:[{offset(0..1 或 "50%"),color,opacity?}]`，坐标数字或百分数字符串；`clipPath.children` 用 `draw` 的几何键（自动 id `clip-<type>-N`）；缺省 id `grad-N`/`clip-N`，重复 → `object_exists`，未知 type → `unsupported_type`。加完用 `draw`/`set_attrs` 的 `fill:"url(#id)"`、`clip-path:"url(#id)"` 引用。
- **`render`**：`scale` 与 `width/height` 互斥；只给宽或高按比例；都给为精确尺寸（只改渲染副本，不改源 SVG）。`hide` 与 `layers` 互斥。`verify` 含 PIL+numpy 独立读回的 `pixel_stats{pixel_sha256,…}`。
- **`trace`**：`image|source_layer` 二选一，`layer|new_layer{id?,name?}` 二选一；`mode:"color"` 必须给 `color`（RGB 欧氏距离 ≤ `tolerance`）；输出是像素边界多边形闭环（坐标在位图像素空间，不自动映射参考层变换）。
- **`export`**：文件名 `{prefix}__layer{原下标:02d}_{清洗后的id}.png/.svg` + `{prefix}__manifest.json`；先全部在内存生成，任一目标已存在且未 `overwrite` → 落盘前 `file_exists`。

## 限制

- 文字：`inspect` 的 text bbox 默认是**估算**（按字号、`text-anchor`、`letter-spacing`，`bbox_kind:"estimated"`）；传 `measure_text:true` 才用 Pillow 读本机 `C:/Windows/Fonts` 字体实测（`bbox_kind:"measured"`，依赖本机已装字体，找不到则退回估算）。渲染用 resvg + 系统字体，换机器像素可能略有差异；不支持 `<textPath>`/`<tspan>` 级编辑。
- path：落盘归一化为绝对 `M/L/C/Q/Z`（A→C）；`path_nodes` 支持 `move_node`/`move_handle`/`insert_node`/`delete_node`/`translate`/`set_d`；`delete_node` 是破坏性删除（不还原控制点），不做曲线拟合/平滑。
- 样式：`add_def` 只支持 `linearGradient`/`radialGradient`/`clipPath`；**不支持** SVG 滤镜（`<filter>`/`filter`）、混合模式（`mix-blend-mode`）、mask、pattern、marker、`<use>`/symbol、动画——外部文件里原样保留，工作台不新建不解析。`background` 只接受实色。`inspect` 顶层 `fill/stroke` 仍读直接属性，CSS 解析结果在 `style_resolved`（仅简单选择器；不支持后代/属性/伪类选择器、`@media`、`!important`、CSS 变量）。
- 光栅化：resvg 抗锯齿，边缘是混合色；嵌图缩放默认 bilinear，边界糊 1–2 px。
- `trace` 是单色掩码轮廓环（无贝塞尔拟合、无亚像素、不做多层彩色自动描摹）；整图彩色矢量化和抠图走 pytools `pt.py trace` / `cutout`。
- 单一画布（无多页/动画）；无撤销栈（历史 = 你保留的新文件链）。
- 不做图像生成、自动上色、AI 风格化；不联网、不读密钥、不写全局配置。

## 自描述与校验

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$WB = 'C:\中枢核心\中央\能力库\workbenches\paint\svg-layers\wb.py'
& $PY -B -X utf8 $WB --list-actions
& $PY -B -X utf8 $WB inspect --args '{"svg":"C:/中枢核心/中央/档案馆/evidence/paint-wb/svg/14_draw_highlight.svg"}'
# 契约测试（约 2 分钟，72 项）：需要 cwd 在能力库/workbenches/paint/svg-layers
& $PY -B -X utf8 -m pytest 'C:\中枢核心\中央\能力库\workbenches\paint\svg-layers\tests\test_wb.py' -q
```

- 本技能副本位于：`~/.claude/skills/paint-svg-layers/SKILL.md`、`~/.agents/skills/paint-svg-layers/SKILL.md`、`~/.codex/skills/paint-svg-layers/SKILL.md`、`~/.gemini/config/skills/paint-svg-layers/SKILL.md`、`%APPDATA%/kimi-desktop/daimon-share/daimon/skills/paint-svg-layers/SKILL.md`；源文件在 `C:/中枢核心/中央/能力库/workbenches/paint/svg-layers/SKILL.md`。
