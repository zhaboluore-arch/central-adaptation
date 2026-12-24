---
name: asset-ledger
description: 中央资产台账 资产库/台账.py（数据 资产库/index.jsonl）：stats 计数、list 按状态/类型/标签列、find 多词 AND 检索、show 看完整记录、verify 重算哈希校验（--id 单条快，全量 97 条约 6 分钟）、add 登记（同 sha256 幂等）、set-status 状态迁移、seed-thirdparty 第三方种子。机器可读：list/find/stats/verify/set-status/seed-thirdparty 支持 --json，show 默认输出完整记录 JSON；注意 add 的 --json 是“附加字段对象”不是布尔开关，要 JSON 输出用 --json-out。当用户要“查资产/找资产 id/看台账统计/校验资产哈希”时使用。
---

# 资产台账 · asset-ledger

- 入口：`C:/中枢核心/中央/资产库/台账.py`（仅标准库，Python 3.11；不依赖当前目录）
- 数据：`资产库/index.jsonl`（JSONL 一行一条，当前 97 条：80 `third-party-repo` + 17 条流程产物，全部 `draft`）
- 用法：`python -X utf8 资产库/台账.py [--root DIR] [--index FILE] <子命令> ...`
- 只读子命令：`list / find / show / stats / verify`（任何人可跑）；写子命令：`add / set-status / seed-thirdparty`——`资产库/index.jsonl` 是共享文件，只由总设计师（主会话）或指定合入者写（runner 跑管线时由 runner 按约定登记）
- 不索引 `线路/`（含 `私库`）与凭据类文件（`add` 返回 `FORBIDDEN_PATH`）；不读私库内容

## 子命令（机器可读）

| 子命令 | 说明 | JSON |
|---|---|---|
| `stats [--json]` | 按状态/类型计数 | `--json`：`{total, by_status{…}, by_kind{…}}`；不加为文本 |
| `list [--status S] [--kind K] [--tag T] [--limit N] [--json]` | 列资产 | `--json`：记录数组 |
| `find <词...> [--limit N] [--json]` | 检索（多词 AND；搜 id/title/kind/tags/notes/path/source.url/source.license/provenance） | `--json`：记录数组 |
| `show <asset_id>` | 看一条完整记录 | **总是输出**完整记录 JSON（无 --json 开关） |
| `verify [--id ID] [--kind K] [--json]` | 重算哈希（文件 = sha256，目录 = tree-v1） | `--json`：`{checked_at, index, total, ok_count, ok[], mismatch[], missing[], invalid[], forbidden[]}`；全部通过退出码 0，否则 1。**全量 97 条约 6 分钟**，查单条用 `--id`（秒级） |
| `add --path P [--kind K] [--title T] [--id ID] [--status draft] [--tags a,b] [--notes …] [--json-out]` | 登记文件/目录（同 sha256 幂等 → 返回既有记录 `action:"exists"`） | 用 `--json-out` 输出 JSON；**`add --json '{…}'` 是“附加字段/深合并对象”参数，不是布尔开关** |
| `set-status <asset_id> <新状态> [--note …] [--by …] [--force] [--json]` | 状态迁移（默认遵守迁移表，`--force` 越过并记 `forced:true`） | `--json` |
| `seed-thirdparty [--status draft] [--json]` | 把 `资产库/third-party/` 的 80 个归档仓库登记为 `third-party-repo`（幂等） | `--json` |

记录字段：`id, path, sha256, hash_algo, size_bytes, kind, title, source{type,url,commit,license}, status, tags, notes, provenance, used_by, added_at, updated_at, status_history`。`path` 为相对 `中央` 根的 POSIX 路径。

## id 与状态

- id 规则：第三方种子 `tp.<域>.<owner__repo>`；管线产物 `run.<run_id>.<step_id>[.<i>]`；自动 `<slug(kind)>.<slug(title)>.<sha8>`。
- 当前 kind：`third-party-repo`(80) `audio-wav`(3) `audio`(3) `image`(2) `png`(2) `video-mp4`(2) `blend`(1) `contact_sheet`(1) `docx`(1) `image-png`(1) `reaper-project`(1)。
- 状态：`draft | confirmed | reusable | deprecated | rejected`；迁移 `draft→confirmed|rejected|deprecated`、`confirmed→reusable|deprecated|draft`、`reusable→deprecated|confirmed`、`deprecated→draft|confirmed`、`rejected→draft`。
- 新登记的流程产物都是 `draft`（证据等级 `worked`，不是 `reused`）。

## 常用示例（均已实跑）

```
python -X utf8 资产库/台账.py stats --json
python -X utf8 资产库/台账.py list --kind docx --json
python -X utf8 资产库/台账.py find waveform --json
python -X utf8 资产库/台账.py show run.20261219-142430-c430.doc
python -X utf8 资产库/台账.py verify --id run.20261219-142430-c430.doc --json
python -X utf8 资产库/台账.py verify --json            # 全量，约 6 分钟
```

## 相关

- 统一入口快捷方式：`python -X utf8 中央.py 资产 [关键词] --json`、`中央.py 看 <asset_id> --json`（见 `central-cli`）。
- 台账的增查改函数也可 `import`（`load_index / save_index / get_asset / add_asset / set_status / mark_used / find_assets / verify_index / hash_path / tree_sha256 / forbidden_reason / …`）；runner 即这样用。
- 规则细节（禁止位置清单、哈希规则、id 规则）见 `流程/README.md` §7。
