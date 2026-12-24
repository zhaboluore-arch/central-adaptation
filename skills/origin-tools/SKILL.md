---
name: origin-tools
description: 原场 35 插件统一入口 origin-tools（ot.py，本机 stdlib 只读调用器）：回件注入扫描 injscan、外发前密钥扫描 leakscan、脱敏副本 redact、JSON/JSONL 校验 jsoncheck、CSV 体检 csvlint、token 估算 tokcount、差异摘要 diffsum、文件名路径体检 namecheck、MCP 资料校验 mcpcheck、Skill 卡校验 skillcard、任务包/交接卡/复核单/范围守卫等 35 个本地校验工具。需要校验、扫描、脱敏、体检文本/JSON/CSV/路径/交接资料时使用：python ot.py list --json 看全部，python ot.py <id> <args...> 调用。
---

# 原场工具 · origin-tools

- 入口：`C:/中枢核心/中央/能力库/tools/origin/ot.py`（Python 3.11 stdlib；不联网、不读 `线路/私库/`）
- 插件源：`C:/中枢核心/OriginTools/Plugins/<id>/<16hex>.py`（35 个，**只读**；ot.py 从不写入原场目录）
- 解释器：`C:/Program Files/Python311/python.exe`
- 证据：`C:/中枢核心/中央/施工/origin工具/evidence/`（9 个插件冒烟输出 + 样例）

## 何时用

- 外部 AI 回件、网页文本、粘贴内容入库前 → `injscan`（提示注入/隐形字符/外链指令；有命中退出 1）
- 要外发/分享文本前 → `leakscan`（密钥、令牌、高熵串，只报位置与掩码）；要脱敏 → `redact`（输出新副本，只报计数）
- JSON/JSONL 坏了要定位行列、重复键、NaN → `jsoncheck`；CSV/TSV 乱 → `csvlint`
- 交接给别的会话前：`tokcount`（token 估算）、`diffsum`（两份文件/目录差异）、`namecheck`（Windows 文件名问题）
- 校验 MCP 清单/配置 → `mcpcheck`；校验 SKILL.md → `skillcard`；读 argparse 生成工具卡 → `toolcard`
- 其余见下表（交接 / 系统 / 文本 类共 35 个）。

## 调用方式（PowerShell）

```powershell
$PY = 'C:\Program Files\Python311\python.exe'
$OT = 'C:\中枢核心\中央\能力库\tools\origin\ot.py'
& $PY -B -X utf8 $OT list                       # 文本列表
& $PY -B -X utf8 $OT list --json               # 35 条 JSON（id/dir/name/version/category/summary/usage/permissions/script）
& $PY -B -X utf8 $OT jsoncheck a.json --json   # 参数原样透传给插件
& $PY -B -X utf8 $OT injscan 文件.md --json
& $PY -B -X utf8 $OT redact 文件.txt --out 新目录 --json
& $PY -B -X utf8 $OT <id> --help               # 该插件自己的参数说明
```

- stdout/stderr 与退出码原样返回（如 injscan 有命中退出 1；未知 id 退出 2 并给出相近 id 建议）。
- 写操作插件（redact / batchcards / capindex / chunkmerge / evalset / fixturegen / handcard / pastecard / reviewform / scopeguard / taskpack / toolcard / evalgrade 等）只应输出到**新路径**，勿指向原件。
- bash 下把 $PY/$OT 换成对应路径并加引号即可；可选环境变量 ORIGIN_PLUGIN_ROOT / ORIGIN_PYTHON 覆盖默认路径。

## 35 个插件速查

| id | 名称 | 类别 | 说明 |
|---|---|---|---|
| `batchcards` | 批量题卡拆分 | 交接 | 把大任务清单按模板拆成编号题卡，清洗标题、校验预算并生成 manifest。 |
| `benchbook` | 本地模型实测整理 | 系统 | 整理已保存的 Ollama 非流式响应 JSON/JSONL，按模型汇总 tokens/s 中位数、p90 与冷启动比例。 |
| `capindex` | AI 能力目录 | 系统 | 用 ast 静态读取 pNN-id.py 的 PLUGIN 字段与 argparse 选项，生成能力目录 JSON 和 llms.txt。 |
| `chunkmerge` | 分块回件合并 | 交接 | 按 chunker 的 manifest.json 校验并合并各块回件，核对源块 sha256，可只取唯一代码块，附合并报告。 |
| `claimcheck` | 完成声称核查 | 交接 | 核查交班或报告中的完成声称：有无可查编号，签收发布类提示须本人。 |
| `csvlint` | CSV 体检 | 文本 | 体检 CSV/TSV：分隔符与 BOM、编码（疑似 GBK 提示）、表头空重列、列数不一致、引号未闭合、首尾空白，可推断列类型。 |
| `diffsum` | 差异摘要 | 交接 | 对比两份文件或目录，列出新增/删除/改动及每文件增删行数，按改动量展示带行号 hunk，并按 token 预算截断。 |
| `evalgrade` | 测评自动判分 | 交接 | 读 evalset 与多份回答，按 exact/contains/regex/json 自动判分，列出缺答重复答与正确率 CSV。 |
| `evalset` | 测评样本库 | 交接 | 管理模型测评样本 JSON 目录：校验字段与重复、导出清单、按标签可复现抽样。 |
| `fixturegen` | 反例样本集生成 | 系统 | 在指定新目录生成供复核人独立测试插件用的反例样本与特征清单，不含真实凭据。 |
| `goldencheck` | 回归样本对照 | 交接 | 只读对照期望与实际输出目录中的 .json/.txt/.md 文件，报告缺失、多出和内容差异。 |
| `halfscan` | 断电残件清点 | 系统 | 清点断电可能留下的半成品：零字节、临时后缀、残缺 JSON/ZIP、夜间修改、并存的 .new 副本。 |
| `handcard` | 交接卡生成 | 交接 | 把任务号、代次、持有人、状态与文件哈希写成新的交接卡 Markdown，并支持接收方核对清单。 |
| `injscan` | 回件注入扫描 | 文本 | 扫描外部 AI 回件，找出提示注入语句、零宽与双向控制符、注释和外链图片里夹带的指令。 |
| `jobjournal` | 步骤日志断点核对 | 交接 | 核对追加式步骤日志 JSONL：找断点、重复 done、时间倒序、未知 state、缺时区，给出每个 job 的进度提示。 |
| `jsoncheck` | JSON/JSONL 校验 | 文本 | 校验 JSON/JSONL：行列定位、重复键、NaN、BOM、嵌套深度，并按 JSON Schema 子集校验。 |
| `leakscan` | 外发前密钥扫描 | 交接 | 扫描待外发文件中的私钥、令牌、密码赋值和高熵串，只报路径行列和掩码。 |
| `licensescan` | 许可证识别 | 系统 | 识别顶层许可证、源文件 SPDX 标识和项目声明，报告缺失、冲突与强 copyleft。 |
| `mcpcheck` | MCP 资料静态校验 | 交接 | 静态校验 MCP 工具清单与服务器配置：名称、描述、inputSchema、命令路径、args，env 值掩码并警示明文密钥。 |
| `modelattr` | 模型实名与档位核对 | 交接 | 核对交回说明、result.json 或交接卡里的模型、渠道、思考档和费用档，对照派工计划报告降档、换模、转付费和记录冲突。只报不改。 |
| `namecheck` | 文件名与路径体检 | 系统 | 找出 Windows 上会出问题的文件名和路径：非法字符、保留名、过长、重名、隐形字符。 |
| `pastecard` | 粘贴卡与回执核对 | 交接 | 生成人工粘贴用粘贴卡，核对回件业务号、格式块唯一性及多余业务号。 |
| `pathallow` | 外发路径白名单判定 | 系统 | 按白名单规则判定外发路径：允许、禁区或未列入，并默认拦截敏感目录与凭据名文件。 |
| `pluginreview` | 插件复核单 | 交接 | 只读解析插件源码与任务单，用 AST 核对 PLUGIN 字面量、权限、导入调用、参数与行数，输出带行号的 Markdown 核对单。 |
| `quotabook` | 额度读数台账校验 | 系统 | 校验人工记录的额度读数 JSONL：缺单位或来源、剩余数回升、读数过期、重置未续读、共享池重复计量。 |
| `redact` | 脱敏副本 | 交接 | 把文本里的邮箱、手机号、身份证、IP、用户目录、URL凭据和密钥换成编号占位，生成脱敏副本并只报计数。 |
| `resultcheck` | 结果包核对 | 交接 | 核对结果包与任务包的业务号、任务号、基线 sha256、改动文件越界情况，并统计每个文件的增删行数。 |
| `reviewform` | 复核意见卡 | 交接 | 生成复核意见卡骨架并校验已填写的卡：复核人、逐条结论与依据、越权用语。 |
| `routecheck` | 网关路由表校验 | 系统 | 只读校验网关路由表 JSON：等级与费用不符、缺批准编号、窗口越界、目录越权、后端重复。 |
| `scopeguard` | 改动范围核对 | 交接 | 生成目录快照并核对改动是否落在允许的通配范围内，提示仅大小写不同的文件名。 |
| `skillcard` | Skill 卡校验与骨架 | 交接 | 校验 SKILL.md 前言、正文相对引用与脚本清单，或按模板新建技能骨架目录。 |
| `taskpack` | 任务包生成与校验 | 交接 | 生成带源件哈希的任务包，并校验字段、编号、截止时间与源件是否一致。 |
| `tokcount` | token 估算 | 交接 | 估算文件或目录的 token 数：CJK 按系数折算，其余约 4 字符 1 token，并对照上下文窗口给出占比。 |
| `toolcard` | 工具说明卡 | 交接 | 用 ast 读取 Python 命令行脚本，抽取 argparse 子命令与参数，生成 Markdown 工具说明卡或工具目录。 |
| `vendorcheck` | 外来代码入库体检 | 系统 | 静态体检外来源码目录：可执行与二进制文件、安装钩子、危险调用、混淆、子模块和符号链接。 |
