---
name: central-cli
description: 中央（C:\中枢核心\中央）的统一命令行入口 中央.py：状态总览（状态）、全文检索（找）、口语说法→术语与相关能力（词）、看能力/术语/流程/资产/运行的详情（看）、列能力（能力）、列资产（资产）、归档候选仓库（归档）、项目现场（项目）、流程管线与运行记录（流程）、模型线路与档位（线路）、索引信息与重建（索引）。所有子命令都支持 --json（stdout 纯 JSON）。当用户问“中央里有什么”“哪里有某能力/某资产/某流程/某次运行”“怎么找……”时先用它。
---

# 中央统一入口 · central-cli

- 入口：`C:/中枢核心/中央/中央.py`（不依赖当前目录，从任意目录用绝对路径亦可）
- 用法：`python -X utf8 中央.py <子命令> [参数] [--json]`（在 `C:\中枢核心\中央` 下运行）
- `--json` 可放在任意位置，stdout 只输出 JSON；不加 `--json` 输出给人看的文本
- 退出码：`0` 成功 / `1` 没找到（如 `看 xxx` 查不到）/ `2` 用法错误
- 只读为主：除 `索引 --重建` 会重写 `索引/map.sqlite` 外不写盘；不读 `线路/私库/`（`线路` 只列线路名与档位）
- 本技能不修改 `中央.py`；要改它找中央网关组

## 子命令（全部支持 --json）

| 子命令 | 说明 | `--json` 输出形状 |
|---|---|---|
| `状态` | 总览：能力/工作台/资产/流程/词典/名词/索引/线路 | 对象：`time, capabilities{total,by_kind}, workbenches[], assets{}, pipelines[], runs(数), lexicon, nouns, index{}, lines{}, warnings[]` |
| `找 <词...> [--类 kind] [--限 N]` | 全文检索 `索引/map.sqlite`（长词 FTS5 trigram，短词 LIKE 回退） | 数组（无结果 `[]`，退出码 0） |
| `词 <说法...>` | 口语说法 → 术语 + 相关能力（`地图/lexicon.jsonl`） | 数组 |
| `看 <id\|名字\|说法>` | 看一个能力 / 词典 / 流程 / 资产 / 运行的详情（按 id、名字、别名、说法查） | 对象（能力例：`id, kind, name, domain, summary, evidence, status, call, path, manifest, actions, aliases, tags, evidence_path`）；找不到退出码 1、文本提示 |
| `能力 [--类 kind] [--域 d] [--证据 e]` | 列能力（`地图/capabilities*.jsonl`） | 数组（当前 387 条：workbench 5 / flow 1 / tool 26 / service 6 / ai-app-skill 1 / archive 80 / origin-draft 191 / app 55 / ai-app 22） |
| `资产 [关键词] [--类 kind] [--状态 s] [--限 N]` | 读 `资产库/index.jsonl`（**`--限` 只截断人读输出；`--json` 时忽略 `--限`，返回全部筛选结果**） | 数组（当前 97 条，字段同台账记录） |
| `归档 [关键词] [--域 d]` | `能力库/归档` 的候选仓库（含安装状态） | 数组（当前 80） |
| `项目` | `档案馆/projects` 下的项目现场 | 数组 |
| `流程 [list\|runs\|show <id>]` | 流程管线与运行记录（读 `流程/pipelines.json` 与 `流程/runs/*/run.json`） | `list` → `{pipelines[], runs[]}`；`runs` → 数组（**全部**运行，不支持 `--limit`）；`show <id>` → 管线定义对象（不加 `--json` 也是 JSON）；直接写管线 id 亦可 |
| `线路` | `线路/线路.json` 的线路与档位（不读私库） | 对象：`updated, lines{}, tiers{}` |
| `索引 [--重建]` | 索引元信息 / 重建（`--重建` 写盘） | 对象：`path, bytes, built_at, docs, schema, kinds` |
| `帮助` | 打印帮助 | — |

## 常用示例（均已实跑）

```
python -X utf8 中央.py 状态 --json
python -X utf8 中央.py 找 台账 --json --限 2
python -X utf8 中央.py 词 台账 --json
python -X utf8 中央.py 看 research.docs --json
python -X utf8 中央.py 看 run.20261219-142430-c430.doc --json
python -X utf8 中央.py 能力 --类 workbench --json
python -X utf8 中央.py 资产 --json
python -X utf8 中央.py 流程 list --json
python -X utf8 中央.py 流程 runs --json
python -X utf8 中央.py 流程 show demo.audio --json
python -X utf8 中央.py 索引 --json
```

## 选择提示

- 只是找东西 / 看总览 / 查某个 id：本技能足够。
- 要**跑**管线或看 run.json 细节 → `flow-runner`（`流程/runner.py`）。
- 要按 status/kind/tag 筛资产、校验哈希、登记 → `asset-ledger`（`资产库/台账.py`）。
- `找` 为空而索引可能过期时：先 `索引 --json` 看 `built_at`，确需才 `索引 --重建`（会写盘）。
