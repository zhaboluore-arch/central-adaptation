---
name: video-studio-workbench
description: video-studio（D:/video-studio）视频工作台统一入口 vs.py：拉片/参考片研究（parse、film）、镜头与动效分析（motion）、色彩匹配（color）、音频转录/混音/响度（audio）、质检交付与门禁（qc）、地图渲染（map）、时间线（timeline）、素材档案库检索（asset/archive_index）。当任务涉及视频解析、参考片手法总账、复刻、成片质检、素材先查档案库、默认值三问、AI 协同审查、Antigravity 合作伙伴或长征/Rommy 地图/参考片研究等项目时使用。
---

# video-studio 工作台 · video-studio-workbench

- 仓库：`D:/video-studio`（统一入口 `scripts/vs.py`；解释器 `D:/video-studio/.venv/Scripts/python.exe`）
- 用法：在 `D:/video-studio` 下 `D:/video-studio/.venv/Scripts/python.exe scripts/vs.py <域> <命令> [参数]`；参数原样转发
- 顶层：`vs.py look <文件>`（看媒体）、`vs.py doctor`（自检）、`vs.py list --json`（机器可读命令表）
- 退出码：0 成功；非 0 失败（看 stderr）
- 中央侧另有自建视频工作台 `video.otio-ffmpeg`（OpenTimelineIO + ffmpeg）；本技能是 video-studio 仓库自己的域命令总入口

## 先守硬规则（AGENTS.md §0）

1. **素材先查档案库**：`python scripts/archive_index.py search <关键词> [--library 子库] [--type video|image|audio] [--external]`；合格命中必须复用；`assets/archive` 只增不改。
2. **默认值不是答案**：渲染前写 `projects/<p>/default_decisions.json`，跑 `vs.py qc default-audit projects/<p>`；未通过不渲染。
3. **重要任务**：用户说「重要」→ 最严质量（证据链 + 回归 + 交叉核验）；高级/重要工作交 Antigravity（`vs.py qc agy` / `agy-review`，桥 `scripts/antigravity_client.py`）。
4. **改动后门禁**：`vs.py qc lint`（structure_lint.py）与 `vs.py qc tests`（scripts/tests/run_tests.py）。
5. 临时产物进 `scratch/`；根目录是封闭集合；不提交 git、不推送（除非用户明确要求）。
6. 红线：`assets/` 层 cookies、`.env`、私钥不读不索引不转发；`assets/archive` 只读复用。

## 域与常用命令（`vs.py list --json` 为准）

| 域 | 数量 | 用途 / 代表命令 |
|---|---|---|
| `parse` | 9 | 视频/图片/AE 解析：`video shots siti keyframes image aep aep-dataset aep-collect aep-dedupe` |
| `motion` | 24 | 动效/镜头分析：`profile vector area elements layers track interp segment solve intent parallax` |
| `film` | 18 | 参考片手法：`parse semantic techniques ground zorder composite alpha replica-transitions replica-tno cut-audit ref-profile line-fit line-profile glow-texture tech-atlas` |
| `color` | 4 | `check match look finish` |
| `audio` | 15 | `transcribe tts clone separate clean beat analyze mix normalize qc music-cloud music-score sfx narration sfx-heads` |
| `gen` | 3 | `image digital-human upscale` |
| `qc` | 27 | `delivery quality report richness-audit richness-gate final layers preflight acceptance subtitle font-subset default-audit review-packet ai-review review-panel review-agent review-eval review-feedback ai-router ai-cache expert-consult lint tests visual-evidence autonomy agy agy-review` |
| `asset` | 3 | `search manifest wikimedia`（`search` 即档案库检索） |
| `timeline` | 2 | `otio entity-cues` |
| `map` | 3 | `extract vectorize render` |
| `web` | 1 | `render`（node：`tools/web-render/render.mjs`） |

## 常见配方

- 自检：`vs.py doctor`（ffmpeg / torch / transnetv2 / decord / cv2 / venv / vlmvenv / 命令映射）
- 看一个媒体：`vs.py look <文件>`（视频先抽帧）
- 参考片研究：`vs.py film parse|semantic|techniques` → 手法总账（见 `projects/video-research/`）
- 多模型评审：`vs.py qc review-packet --task "…" --paths …` → `vs.py qc review-panel --packet <packet>`
- 交付检查：`vs.py qc delivery <成片>`；画质报告：`vs.py qc quality --ref … --dist …`
- 长任务台账：`vs.py qc autonomy status|next`

## 关键位置

- 规则与入口：`AGENTS.md`、`CLAUDE.md`、`docs/INDEX.md`
- 工具地图：`docs/reference/TOOLS-MAP.md`、`docs/reference/registry/tools.md`
- 规格：`docs/specs/`（RICHNESS-SPEC、SOUND-SPEC、DEFAULT-POLICY、AUTONOMY-PROTOCOL、PARAM-PRIOR、REFERENCE-REPLICATION-SPEC…）
- 指南：`docs/guides/`（AI-REVIEW、ANTIGRAVITY-PARTNER、ROMMY-MAP-PLAYBOOK、COLD-OPEN…）
- 项目：`projects/<name>/`（PROJECT.md、STATUS.md、default_decisions.json）
- 素材档案库：`assets/archive/`（`INDEX.md`、`_catalog.jsonl`，约 49 GB）
- 声音中枢：`D:/DAW/rtools/`（music_render.py / rpp_score.py / rpp_master.py / reaper_render.py）
- 中央枢纽里的登记：能力 `tool.video-studio.vs` 等；项目现场 `C:/中枢核心/中央/档案馆/projects/<id>/`

## 限制

- 不读 `assets/` 下 cookies 与任何凭据文件；不外发未脱敏内容（Antigravity 与外部专家是云侧）
- 不代用户签收、付费、外发；不删除用户数据
- 各脚本的详细参数用 `vs.py <域> <命令> --help` 查，本技能不复述全部参数
