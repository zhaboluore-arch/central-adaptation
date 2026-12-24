---
name: autocad-cli
description: AutoCAD 2026 无界面核心控制台（accoreconsole.exe 25.1.60.0）的 PowerShell 适配器 autocad.ps1：info 用 AutoLISP 读回 DWG 事实（版本/单位/范围/图层/实体计数与类型），line 新建或编辑图纸画多段线并另存 DWG（AC1032）或 ASCII DXF（_saveas DXF 16，解析 $ACADVER/ENTITIES/EOF），run 执行自定义 .scr（可 /loadmodule 加载 .NET DLL），lisp 加载自定义 .lsp，version 看版本。适用于无桌面会话下程序化读写 DWG/DXF、跑 .scr/AutoLISP 批处理、抽取图纸摘要。不 attach 用户桌面、不操作已打开 acad.exe GUI、不实现 COM。脚本与图纸自动暂存到 ASCII 临时目录（-Out 可含中文），避免中文路径卡死。
---

# AutoCAD 核心控制台 · `autocad-cli`

- 入口：`C:/中枢核心/中央/能力库/tools/desktop/autocad.ps1`（Windows PowerShell 5.1；UTF-8 with BOM；stdout 单个 JSON）
- 可执行：`C:/Program Files/Autodesk/AutoCAD 2026/accoreconsole.exe`（FileVersion 25.1.60.0，控制台自报 W.60.0.0 / AcCoreConsole；环境变量 `ACCORECONSOLE` 可覆盖）
- 用法：`accoreconsole.exe [/i <input dwg>] /s <script> [/product <product>] [/l <language>] [/isolate ...] [/readonly] [/loadmodule <module>]`
- 证据：`C:/中枢核心/中央/施工/桌面适配/evidence/autocad/`
  - 第一波：`acad_{line,info,run,lisp}.result.json`（DWG 路线 1.2–1.6 s）
  - `dxf/`：`line_dxf`、`run_dxf`、`lisp_dxf`（DXF 输出）、`中文路径 测试/图纸 输出.{dxf,dwg}` + `line_cn_dxf/line_cn_dwg/info_cn.result.json`
  - `netmodule/`：`Dummy.dll` + `loadmodule_dummy.result.json`（`/loadmodule` 通路）、`loadmodule_missing.result.json`、`csc_net48.log`（编译 .NET 模块受阻记录）
- 性质：accoreconsole 是无界面核心引擎，**不需要也不连接用户桌面会话**（无前台窗口风险）；典型一次调用 1.5–2.5 s。

## 何时用

- 用脚本/批处理**读 DWG 事实**：版本（ACADVER）、单位、EXTMIN/EXTMAX、图层表、实体总数与类型分布（`info`）。
- **新建/改图纸并另存 DWG 或 DXF**：`line` 画多段线；`run` 跑自己的 .scr；`lisp` 跑 AutoLISP。输出格式由 `-OutFormat auto|dwg|dxf` 决定（默认 auto：`-Out` 以 `.dxf` 结尾 → DXF，否则 DWG）。
- 需要验证产物：DWG 看 `dwg_magic == "AC1032"`；DXF 看 `dxf_facts.ok`（ASCII、`$ACADVER=AC1032`、有 ENTITIES 段与 EOF）。
- 需要向 accoreconsole 进程加载 .NET 模块：`run -LoadModule <dll>`（只验证了通路，见坑 7）。

## 何时不用

- 操作已打开的 AutoCAD 桌面 GUI（`acad.exe`）、交互式对话框。
- COM/ActiveX 自动化：本机注册表有 `AutoCAD.Application`（LocalServer32 = `acad.exe /Automation`），但 COM 需要启动 GUI acad.exe 且本机 Python 无 win32com，**未实测、不封装**。
- 自己写 .NET 模块（`acmgd.dll`/`acdbmgd.dll`）：AutoCAD 2026 托管 DLL 是 net8.0，本机只有 .NET 运行时没有 SDK/Roslyn，编不了（见坑 7）。

## 调用（绝对路径）

```powershell
# Git Bash 里用 powershell.exe 调用（注意 -File 后是脚本路径）
PS="powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:/中枢核心/中央/能力库/tools/desktop/autocad.ps1"
$PS help
$PS version
$PS info  -Dwg "D:/work/a.dwg" [-EvidenceDir "D:/out/evidence"]
$PS line  -Out "D:/work/drawn.dwg" [-Points "0,0;100,50;100,100"] [-Dwg "D:/work/base.dwg"] [-OutFormat auto|dwg|dxf] [-EvidenceDir ...]
$PS line  -Out "D:/work/drawn.dxf"                       # 按扩展名自动选 DXF
$PS run   -Script "D:/work/my.scr" [-Dwg "D:/work/in.dwg"] [-Out "D:/work/out.dwg|out.dxf"] [-OutFormat auto|dwg|dxf] [-LoadModule "D:/work/mod.dll"] [-TimeoutSec 120]
$PS lisp  -Lisp   "D:/work/my.lsp" [-Dwg "D:/work/in.dwg"] [-Out "D:/work/out.dwg|out.dxf"] [-OutFormat auto|dwg|dxf] [-TimeoutSec 120]
```

PowerShell 原生：`& 'C:\中枢核心\中央\能力库\tools\desktop\autocad.ps1' info -Dwg 'D:\work\a.dwg'`。

### 动作

| 动作 | 必填 | 说明 / 返回 |
|---|---|---|
| `help` / `version` | — | 帮助文本 / `{ok, accoreconsole, exists, file_version, product_version, accepts}` |
| `info` | `-Dwg` | 暂存图纸 → accoreconsole + 内嵌 AutoLISP 探针 → `{ok, dwg, dwg_bytes, dwg_sha256, dwg_magic, facts:{dwgname, acadver, insunits, extmin, extmax, entcount, layers:[...], entities:{LINE:2,...}}, verify:{probe_done}, exit_code, elapsed_s, console_tail}` |
| `line` | `-Out` | 选项 `-Points "0,0;100,50;..."`（默认 `0,0`→`100,50`）、`-Dwg` 在已有图上画、`-OutFormat`。脚本：`_osmode 0` / `_cecolor 1` / `_line …` / `_saveas 2018 <out>`（DXF 时 `_saveas` `DXF` `16` `<out>`）/ `_quit`。返回 `out_format/out_bytes/out_sha256/dwg_magic`（DXF 时另带 `dxf_facts`） |
| `run` | `-Script` | 自定义 `.scr`；`{{IN}}`/`{{OUT}}`/`{{STAGE}}` 会替换成 ASCII 暂存路径（正斜杠）；`-Out` 时校验暂存产物（DWG 魔数 AC1032，或 DXF 解析）并拷回 `-Out`；`-LoadModule <dll>` 把 DLL 复制进暂存目录并以 `/loadmodule` 传入（仅本进程） |
| `lisp` | `-Lisp` | 自定义 `.lsp`：包装器先 `(setvar "SECURELOAD" 0)` 再 `(load "…")`（仅本进程），末尾 `_quit`；同样支持 `{{OUT}}` 等 token 与 `-OutFormat` |

公共：`-TimeoutSec`（默认 120；超时会 kill 进程并在结果里 `timed_out:true`）、`-EvidenceDir <dir>`（保存 `<name>.console.txt` / `.facts.txt` / `.result.json`）、`-Quiet`。失败时 `ok:false, error`，退出码 1。

`dxf_facts` 结构：`{ok, format:"ascii"|"binary", acadver:"AC1032", has_eof:true, sections:["HEADER",…,"ENTITIES",…], entities:{LINE:2, CIRCLE:1,…}, bytes}`；`ok = has_eof && acadver && sections 含 ENTITIES`。

## 实测（2026-12-20）

| 场景 | 证据 | 结果 |
|---|---|---|
| `line -Out x.dxf`（自动 DXF） | `dxf/line_dxf.result.json` | 1.71 s，120,745 B，ASCII DXF 2018（AC1032），entities `{LINE:2}`，verify ok |
| `run` .scr 另存 DXF（`_saveas` `DXF` `16` `{{OUT}}`） | `dxf/run_dxf.result.json` + `run_dxf.scr` | 1.70 s，120,869 B，`{CIRCLE:1, LINE:2}`，verify ok |
| `lisp` 内 `(command "_.saveas" "DXF" "16" "{{OUT}}")` | `dxf/lisp_dxf.result.json` | 1.69 s，120,579 B，`{LINE:1}`，verify ok |
| 中文路径输出 `中文路径 测试/图纸 输出.dxf` | `dxf/line_cn_dxf.result.json` | 1.54 s，120,592 B，`{LINE:1}`，verify ok |
| 中文路径输出 `中文路径 测试/图纸 输出.dwg` | `dxf/line_cn_dwg.result.json` | 1.58 s，31,695 B，AC1032，verify ok |
| `info` 读中文路径 DWG | `dxf/info_cn.result.json` | 1.54 s，acadver 25.1，EXT (0,0,0)→(50,25,0)，1 LINE |
| `run -LoadModule Dummy.dll` | `netmodule/loadmodule_dummy.result.json` | 1.54 s ok，`load_module` 记录路径，console 无错误行；`-LoadModule` 不存在 → `ok:false, "run: loadmodule dll not found: …"` |

第一波 DWG 路线（`line`/`run`/`lisp`/`info`）结论不变：1.2–1.6 s，AC1032，无 accoreconsole 残留。

## 坑与限制（实测）

1. **路径必须 ASCII（脚本内）**：把含中文的路径直接写进 `.scr` 会让 accoreconsole 卡在提示行。本脚本一律把输入图纸/脚本/输出暂存到 `%TEMP%\acad_cli_<rand>`（短路径 ASCII）再复制回来，所以 **`-Out`/`-Dwg` 本身可以是中文路径**（已实测）；但不要在自定义 .scr 里硬编码中文路径，用 `{{IN}}`/`{{OUT}}`/`{{STAGE}}` token。若 `%TEMP%` 非 ASCII 会直接报错。
2. **`_saveas` 要显式格式 token**：
   - DWG：`_saveas` → `2018` → `<路径>` → `_quit`
   - DXF：`_saveas` → `DXF` → `16`（小数位数；提示「输入精度的小数位数 (0 到 16) …」）→ `<路径>` → `_quit`
   提示顺序：`输入文件格式 [R14…/2018/标准(S)/dxf(DXF)/样板(T)] <2018>` → `当前 DXF 设置: 精度= 16 格式= ASCII 预览= 否 版本= 2018` → `输入精度的小数位数 … <16>` → `图形另存为 <…>`。少了 `16` 会把路径当精度报错「需要 0 和 16 之间的整数」。
3. **空行会重复上一命令**：命令结束后的空行在命令提示符下等于「重复上次命令」（例如 `_circle 50,50 20` 后空行会再次启动 CIRCLE）。只有像 `_line` 这种还在等输入的提示才用空行结束（`_line 0,0 100,50` + 空行）；脚本末尾多一个空行会在 `_saveas` 前重复 LINE 报「点无效」。建议在 `.scr` 里显式写 `_quit`。
4. **AutoLISP 加载受 SECURELOAD 限制**：直接 `(load "C:/…/x.lsp")` 报「文件加载已取消」。`lisp` 动作会自动先 `(setvar "SECURELOAD" 0)`——只影响本次进程，不改注册表/配置。
5. **控制台输出是 UTF-16LE**（重定向时）：脚本自动探测并解码；`console_tail` 给尾部若干行。控制台里中文提示按系统代码页显示，属正常。
6. **进程与残留**：每次调用后 accoreconsole 自动退出（`/s` 脚本末尾 `_quit`）。若超时被 kill，`tasklist | grep accoreconsole` 应无残留。
7. **`/loadmodule` 与 .NET**：`-LoadModule` 的复制+传参通路已用 Framework 4.x 编的 `Dummy.dll` 验证（accoreconsole 接受参数并正常退出）。但真正的 AutoCAD 托管模块没做成：AutoCAD 2026 的 `accoremgd.dll`/`acdbmgd.dll`/`acmgd.dll` 是 **net8.0**（`acdbmgd.runtimeconfig.json` tfm net8.0），本机只有 .NET 运行时 6.0.36/8.0.11/10.0.15，无 .NET SDK、无 Roslyn（`csc.dll`）、无 Visual Studio；Framework `csc.exe` v4 编译引用报 `CS0012`（需要 System.Runtime 8.0.0.0）与 `CS0616`（CommandMethodAttribute 不是特性类）。要真做需装 .NET 8 SDK 后用 `dotnet build`（未装、未验证）。
8. **DXF 输出范围**：只产出 ASCII DXF（2018/AC1032，`16` 位小数）；二进制 DXF 未测（`dxf_facts` 能识别 `AutoCAD Binary DXF` 头但不会解析实体）。旧版 R14/R12 DXF 需自行改 `_saveas` 的格式/版本 token。
9. **COM 未实测**：`HKCR\AutoCAD.Application\CLSID` = `{363E5B47-885D-44C3-89EB-A2AB2129B57E}`，LocalServer32 = `C:\Program Files\Autodesk\AutoCAD 2026\acad.exe /Automation`；COM 需要 GUI acad.exe（会碰用户桌面），按纪律没有调用。
10. 不做 GUI 自动化、不 attach 已登录桌面；`/isolate`、`/readonly` 未测试。

## 返回协议

stdout 单个 JSON（`ConvertTo-Json -Compress`），UTF-8 输出；退出码 0=ok，1=失败。`help` 输出纯文本。`line`/`run`/`lisp` 带 `-Out` 时结果含 `out_format`（dwg/dxf）、`out`、`out_bytes`、`dwg_magic` 或 `dxf_facts`、`verify.ok`、`verify.method`。
