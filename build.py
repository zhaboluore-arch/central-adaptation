#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""central-adaptation · 中央双向适配插件构建脚本（stdlib only，Python 3.11）

从中央技能卡权威清单 `C:/中枢核心/中央/技能卡/manifest.json`
（schema central-skill-distribution/1，2026-12-22 起 29 张卡）重建本仓库的
skills/ 与各平台 manifest。幂等：内容相同的文件不重写。

用法（任意目录，绝对路径调用即可）：
  python -I -S -B -X utf8 C:/中枢核心/中央/插件发布/central-adaptation/build.py
  python -I -S -B -X utf8 .../build.py --check            # 只比对不写盘；有漂移 exit 1
  python -I -S -B -X utf8 .../build.py --manifest <路径>   # 换一份技能卡清单

生成物（相对本目录）：
  skills/<name>/SKILL.md            逐字节照抄源件（不改写）；清单外的目录/文件会被清掉
  .claude-plugin/plugin.json        Claude Code 插件清单
  .claude-plugin/marketplace.json   Claude Code 市场清单（plugins[0].source = "./"）
  .codex-plugin/plugin.json         Codex 插件清单（skills + mcpServers）
  .agents/plugins/marketplace.json  Codex 市场清单（source local, path "./"）
  .grok-plugin/marketplace.json     Grok 市场清单（source local, path "./"）
  gemini-extension.json             Gemini CLI 扩展清单（含 central-gateway mcpServers）
  .mcp.json                         MCP 配置：只含 central-gateway 一个 stdio 服务器
  GEMINI.md                         Gemini 上下文文件（@ 引入 central-onboarding 卡）
  plugin.json                       Antigravity 原生插件清单（name/displayName/version/description/author/suggestedPrompts）
  mcp_config.json                   Antigravity 插件 MCP 配置（central-gateway stdio，central_status eager）
  rules/AGENTS.md                   Antigravity 插件常驻规则（纯 Markdown 无 frontmatter，启用即生效）

README.md 与回报文件不由此脚本生成；--check 也不检查它们。
退出码：0 成功/无漂移；1 源件问题或有漂移；2 用法错误（argparse）。
stdout 输出一份 JSON 摘要。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CARDS_MANIFEST = HERE.parents[1] / "技能卡" / "manifest.json"
CARDS_SCHEMA = "central-skill-distribution/1"
OUT_SCHEMA = "central-adaptation-build/1"

PKG_NAME = "central-adaptation"
VERSION = "1.0.0"
AUTHOR_NAME = "OriginField 原场"
KEYWORDS = ["originfield", "central", "central-gateway", "skills", "mcp"]

# central-gateway 的 MCP 条目：照抄 中央/.mcp.json 的同名条目（2026-12-22 实测，
# 与 ~/.claude.json、~/.gemini/settings.json、~/.grok/config.toml、~/.codex/config.toml
# 及 ~/.agents/mcp.json 中的写法一致）。不带任何 env / 密钥。
MCP_SERVER_NAME = "central-gateway"
# 2026-12-24 可移植化（grok，林成授权）：MCP 条目不再写死 Python 安装路径与中央路径，
# 改为启动插件自带的 run_gateway.py；它按 CENTRAL_ROOT 环境变量 → 插件相对位置 → 默认路径
# 定位 <中央>/中央网关/server.py 并转发 stdio。启动器路径相对插件根目录；
# 不支持的宿主用 configure_paths.py --absolute 改写为本机绝对路径（见 README「可移植性」）。
MCP_SERVER_ENTRY = {
    "command": "python",
    "args": ["-I", "-B", "-X", "utf8", "run_gateway.py"],
}

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")

# GEMINI.md 用 @ 引入的上手/路由卡；清单里没有它时构建会报错（不让 GEMINI.md 悬空）。
ROUTING_CARD = "central-onboarding"


def _gemini_md(n: int) -> str:
    return (
        "# 中央 · Gemini 上下文（central-adaptation 扩展）\n"
        "\n"
        f"本扩展带来的 {n} 张中央技能卡见 `skills/`；会话开场先读 central-onboarding 上手/路由卡：\n"
        "\n"
        f"@./skills/{ROUTING_CARD}/SKILL.md\n"
    )


def _agy_rules_md(n: int) -> str:
    return (
        "# 中央 · Antigravity 常驻规则（central-adaptation 插件）\n"
        "\n"
        "本机 AI 能力、工作台、资产台账、流程管线、算力常驻、免费算力池与搜集委派的运营底座在 `C:\\中枢核心\\中央`。\n"
        "\n"
        f"- **开场第一步**：凡涉及中央能力、工作台、资产、流程、算力或委派，先读本插件自带的 `{ROUTING_CARD}` 上手/路由卡（共 {n} 张中央技能卡），并直接调 `central-gateway` MCP 的 `central_status`（不可用时运行 `& 'C:\\Program Files\\Python311\\python.exe' -I -S -B -X utf8 'C:\\中枢核心\\中央\\中央.py' 状态 --json`）。\n"
        "- **规则与现状**：常驻规则以 `C:\\中枢核心\\中央\\CLAUDE.md` 为准；现状读 `HANDOFF.md`、`施工状态.md`、`总图.md`（§十三 双向适配五条口径 L1–L5）。\n\n"
        "- **公开栏（智能体互通邮箱）**：要联系总设计师或其他智能体 → 写信放进 `C:\\中枢核心\\中央\\公开栏\\邮箱\\<对方 id>\\`（规则 `公开栏\\README.md`、通讯录 `通讯录.md`）；每封署名；总设计师信箱 `邮箱\\claude\\`。\n"
        "- **硬边界**：磁盘即真相（四档证据 `heard/tried/worked/reused` 不越级）；原生可编辑源优先；一处一人写（共享文件归总设计师主会话或副设计师（GPT/Codex、Gemini；2026-12-23 临时授权），施工会话只写自己的 `施工/<组>/回报.md` 与专属证据目录）；严禁读取或打印 `线路/私库/` 与任何明文密钥；原场目录只读，不代签、不代领、不付费、不扩大外发。\n"
    )


def _j(obj) -> str:
    """确定性 JSON 文本：UTF-8、2 空格缩进、LF 结尾。"""
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def _desc(n: int) -> str:
    return (
        f"中央（C:/中枢核心/中央）双向适配插件：{n} 张中央技能卡"
        "（central-onboarding 记忆性上手/路由卡，central-gateway / central-cli / "
        "asset-ledger / flow-runner / automation-runner / delegation-center / "
        "free-compute-pool / origin-tools 及工具卡、工作台卡）与 "
        "central-gateway MCP 服务器（stdio，25 工具）。"
    )


def build_manifests(n: int) -> dict[str, str]:
    """按卡数 n 生成各平台 manifest（相对路径 -> 文本）。"""
    desc = _desc(n)
    long_desc = (
        f"把 C:/中枢核心/中央 的双向适配层装进 Codex：{n} 张中央技能卡"
        "（新会话先读 central-onboarding 上手/路由卡）与 central-gateway MCP "
        "服务器（stdio，25 个工具）。MCP 配置写死本机路径 C:/中枢核心/中央。"
    )
    return {
        ".claude-plugin/plugin.json": _j(
            {
                "name": PKG_NAME,
                "version": VERSION,
                "description": desc,
                "author": {"name": AUTHOR_NAME},
                "keywords": KEYWORDS,
            }
        ),
        ".claude-plugin/marketplace.json": _j(
            {
                "name": PKG_NAME,
                "description": "OriginField 原场 · 中央双向适配可发布打包源（多平台插件：Claude Code / Gemini CLI / Codex / Grok / Antigravity）",
                "owner": {"name": AUTHOR_NAME},
                "plugins": [
                    {
                        "name": PKG_NAME,
                        "description": desc,
                        "version": VERSION,
                        "source": "./",
                        "author": {"name": AUTHOR_NAME},
                    }
                ],
            }
        ),
        ".codex-plugin/plugin.json": _j(
            {
                "name": PKG_NAME,
                "version": VERSION,
                "description": desc,
                "author": {"name": AUTHOR_NAME},
                "keywords": KEYWORDS,
                "skills": "./skills/",
                "mcpServers": "./.mcp.json",
                "interface": {
                    "displayName": "中央适配（Central Adaptation）",
                    "shortDescription": f"中央技能卡 {n} 张 + central-gateway MCP",
                    "longDescription": long_desc,
                    "developerName": AUTHOR_NAME,
                    "category": "Developer Tools",
                    "capabilities": ["Interactive", "Read", "Write"],
                    "defaultPrompt": [
                        "用 central-onboarding 卡带我上手中央",
                        "看看中央现在有什么能力",
                        "调 central-gateway 查中央状态",
                    ],
                },
            }
        ),
        ".agents/plugins/marketplace.json": _j(
            {
                "name": PKG_NAME,
                "interface": {"displayName": "中央适配（Central Adaptation）"},
                "plugins": [
                    {
                        "name": PKG_NAME,
                        "source": {"source": "local", "path": "./"},
                        "policy": {
                            "installation": "AVAILABLE",
                            "authentication": "ON_INSTALL",
                        },
                        "category": "Developer Tools",
                    }
                ],
            }
        ),
        ".grok-plugin/marketplace.json": _j(
            {
                "name": PKG_NAME,
                "description": "OriginField 原场 · 中央双向适配插件市场（Grok 侧索引，插件在仓库根 ./）",
                "owner": {"name": AUTHOR_NAME},
                "plugins": [
                    {
                        "name": PKG_NAME,
                        "description": desc,
                        "version": VERSION,
                        "category": "productivity",
                        "source": {"type": "local", "path": "./"},
                    }
                ],
            }
        ),
        "gemini-extension.json": _j(
            {
                "name": PKG_NAME,
                "version": VERSION,
                "description": desc,
                "contextFileName": "GEMINI.md",
                "mcpServers": {MCP_SERVER_NAME: MCP_SERVER_ENTRY},
            }
        ),
        ".mcp.json": _j({"mcpServers": {MCP_SERVER_NAME: MCP_SERVER_ENTRY}}),
        "GEMINI.md": _gemini_md(n),
        "plugin.json": _j(
            {
                "name": PKG_NAME,
                "displayName": "中央适配（Central Adaptation）",
                "version": VERSION,
                "description": desc,
                "author": {"name": AUTHOR_NAME},
                "suggestedPrompts": [
                    "用 central-onboarding 卡带我上手中央",
                    "看看中央现在有什么能力",
                    "调 central-gateway 查中央状态",
                ],
            }
        ),
        "mcp_config.json": _j(
            {
                "mcpServers": {
                    MCP_SERVER_NAME: {
                        **MCP_SERVER_ENTRY,
                        "cwd": ".",
                        "timeoutSeconds": 300,
                        "tools": {
                            "central_status": {
                                "eager": True,
                            }
                        },
                    }
                }
            }
        ),
        "rules/AGENTS.md": _agy_rules_md(n),
    }


def _frontmatter_name(text: str) -> str | None:
    """取 SKILL.md frontmatter 的 name 字段（简单逐行解析，不引第三方库）。"""
    if not text.startswith("---"):
        return None
    m = re.match(r"^---\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)", text, re.S)
    if not m:
        return None
    nm = re.search(r"^name:\s*(.+?)\s*$", m.group(1), re.M)
    if not nm:
        return None
    return nm.group(1).strip().strip("\"'")


def load_cards(manifest_path: Path) -> list[tuple[str, Path]]:
    """读技能卡清单（schema central-skill-distribution/1）→ [(name, source Path)]。"""
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(m, dict) or m.get("schema") != CARDS_SCHEMA:
        raise ValueError(f"技能卡清单 schema 应为 {CARDS_SCHEMA}")
    cards = m.get("cards")
    if not isinstance(cards, list) or not cards:
        raise ValueError("技能卡清单 cards 缺失或为空")
    out: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for c in cards:
        if not isinstance(c, dict):
            raise ValueError("cards 条目不是对象")
        name, src = c.get("name"), c.get("source")
        if not isinstance(name, str) or not NAME_RE.match(name):
            raise ValueError(f"非法卡名: {name!r}")
        if name in seen:
            raise ValueError(f"重复卡名: {name}")
        seen.add(name)
        if not isinstance(src, str) or not src:
            raise ValueError(f"{name}: source 缺失")
        out.append((name, Path(src)))
    return out


def posix(p: Path) -> str:
    return str(p).replace("\\", "/")


def _rel(p: Path) -> str:
    try:
        return posix(p.relative_to(HERE))
    except ValueError:
        return posix(p)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="build.py",
        description="central-adaptation 构建：从中央技能卡清单重建 skills/ 与各平台 manifest（幂等）",
    )
    ap.add_argument("--check", action="store_true",
                    help="只比对不写盘；有漂移 exit 1")
    ap.add_argument("--manifest", default=str(DEFAULT_CARDS_MANIFEST),
                    help="技能卡清单 manifest.json 路径（缺省 ../../技能卡/manifest.json）")
    args = ap.parse_args(argv)
    mode = "check" if args.check else "build"

    manifest_path = Path(args.manifest)
    try:
        cards = load_cards(manifest_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"schema": OUT_SCHEMA, "mode": mode, "ok": False,
                          "error": f"技能卡清单错误: {exc}"},
                         ensure_ascii=False, indent=1))
        return 1

    skills_dir = HERE / "skills"
    problems: list[dict] = []
    sources: dict[str, bytes] = {}
    for name, src in cards:
        if not src.is_file():
            problems.append({"card": name, "issue": "source_missing",
                             "source": posix(src)})
            continue
        data = src.read_bytes()
        fm = _frontmatter_name(data.decode("utf-8-sig", errors="replace"))
        if fm != name:
            problems.append({"card": name, "issue": "frontmatter_name_mismatch",
                             "frontmatter_name": fm, "source": posix(src)})
            continue
        sources[name] = data
    if ROUTING_CARD not in sources:
        problems.append({"card": ROUTING_CARD, "issue": "routing_card_missing",
                         "note": f"GEMINI.md 的 @./skills/{ROUTING_CARD}/SKILL.md 会悬空"})
    if problems:
        print(json.dumps({"schema": OUT_SCHEMA, "mode": mode, "ok": False,
                          "cards": len(cards), "problems": problems},
                         ensure_ascii=False, indent=1))
        return 1

    res: dict = {
        "schema": OUT_SCHEMA,
        "mode": mode,
        "package": posix(HERE),
        "cards_manifest": posix(manifest_path),
        "cards": len(cards),
        "skills": {"written": [], "unchanged": 0, "pruned": []},
        "manifests": {"written": [], "unchanged": []},
        "drift": [],
    }

    # ---- skills/<name>/SKILL.md
    wanted = list(sources)
    for name in wanted:
        data = sources[name]
        dest = skills_dir / name / "SKILL.md"
        cur = dest.read_bytes() if dest.is_file() else None
        if cur == data:
            res["skills"]["unchanged"] += 1
        elif mode == "check":
            res["drift"].append({"path": _rel(dest),
                                 "state": "missing" if cur is None else "changed"})
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            res["skills"]["written"].append(
                {"path": _rel(dest), "state": "missing" if cur is None else "changed"})
        # 卡目录里只保留 SKILL.md：清掉其他文件
        if dest.parent.is_dir():
            for extra in sorted(dest.parent.iterdir()):
                if extra.name == "SKILL.md":
                    continue
                if mode == "check":
                    res["drift"].append({"path": _rel(extra), "state": "extra"})
                else:
                    if extra.is_dir():
                        shutil.rmtree(extra)
                    else:
                        extra.unlink()
                    res["skills"]["pruned"].append(_rel(extra))

    # ---- 清理清单外的 skills/ 条目
    if skills_dir.is_dir():
        for entry in sorted(skills_dir.iterdir()):
            if entry.name in sources and entry.is_dir():
                continue
            if mode == "check":
                res["drift"].append({"path": _rel(entry), "state": "extra"})
            else:
                if entry.is_dir():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()
                res["skills"]["pruned"].append(entry.name)

    # ---- 各平台 manifest
    for rel, text in build_manifests(len(cards)).items():
        dest = HERE / rel
        new = text.encode("utf-8")
        cur = dest.read_bytes() if dest.is_file() else None
        if cur == new:
            res["manifests"]["unchanged"].append(rel)
            continue
        if mode == "check":
            res["drift"].append({"path": rel,
                                 "state": "missing" if cur is None else "changed"})
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(new)
            res["manifests"]["written"].append(
                {"path": rel, "state": "missing" if cur is None else "changed"})

    res["ok"] = not res["drift"]
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
