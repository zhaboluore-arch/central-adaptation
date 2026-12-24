#!/usr/bin/env python3
"""中央 · 可移植精简内核盘点与路径解耦体检器（portable_core.py）

界定 {中央} 最精华、可跨机迁移或独立打包的核心子集（不含私库、不含大体积缓存与本机特定软件路径），
自动扫描核心文件里的硬编码绝对路径（如 C:/中枢核心/中央、C:/Users/Administrator），
输出 插件发布/central-adaptation/portable_core.json 供后续迁移与开源裁剪参考。
纯 Python 标准库。
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

def _central_root() -> Path:
    """中央根目录：环境变量 CENTRAL_ROOT 优先；否则按本文件位置（<中央>/插件发布/central-adaptation/）向上两级。"""
    env = os.environ.get("CENTRAL_ROOT", "").strip().strip('"')
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2]


ROOT = _central_root()
OUT_JSON = Path(__file__).resolve().parent / "portable_core.json"
CST = timezone(timedelta(hours=8))

CORE_MODULES: list[dict[str, str]] = [
    {"id": "central-core", "path": "core/central_core.py", "role": "零依赖公共基础库"},
    {"id": "central-cli", "path": "中央.py", "role": "统一查询与索引入口"},
    {"id": "central-gateway", "path": "中央网关/server.py", "role": "stdlib stdio MCP 网关"},
    {"id": "central-onboarding", "path": "技能卡/central-onboarding/SKILL.md", "role": "跨宿主 L2 记忆上手卡"},
    {"id": "craft-gate", "path": "能力库/工具/craft_gate.py", "role": "12 条跨模态品味硬门"},
    {"id": "taste-compiler", "path": "能力库/工具/taste_compiler.py", "role": "个人审美参数回流编译器"},
    {"id": "coop-diff", "path": "能力库/工具/coop_diff.py", "role": "人机原生工程热协同差分"},
    {"id": "gemini-bridge", "path": "Gemini_Bridge/bridge.py", "role": "端云四抽屉 MCP 桥接守护"},
    {"id": "mobile-ops", "path": "Gemini_Bridge/mobile_ops.py", "role": "移动端晨报与灵感直入"},
    {"id": "memory-digest", "path": "千问/memory_digest.py", "role": "跨宿主开工决策记忆胶囊"},
    {"id": "code-mentor", "path": "千问/code_mentor.py", "role": "AST 活体代码导师"},
    {"id": "arena-bridge", "path": "安装/arena_bridge.py", "role": "擂台到沙箱安装闭环桥"},
]

HARDCODED_PATTERNS = [
    re.compile(r"[A-Za-z]:[/\\]中枢核心[/\\]中央"),
    re.compile(r"[A-Za-z]:[/\\]Users[/\\][A-Za-z0-9_\-\.]+"),
    re.compile(r"[A-Za-z]:[/\\]video-studio"),
]


def audit_core() -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    total_bytes = 0
    clean_count = 0
    for mod in CORE_MODULES:
        fp = ROOT / mod["path"]
        exists = fp.exists()
        size = fp.stat().st_size if exists else 0
        total_bytes += size
        hits: list[str] = []
        if exists:
            text = fp.read_text(encoding="utf-8", errors="replace")
            for pat in HARDCODED_PATTERNS:
                found = pat.findall(text)
                if found:
                    hits.extend(sorted(set(found))[:3])
        portable_ready = exists and len(hits) == 0
        if portable_ready:
            clean_count += 1
        entries.append({
            "id": mod["id"],
            "path": mod["path"],
            "role": mod["role"],
            "exists": exists,
            "bytes": size,
            "hardcoded_path_hits": sorted(set(hits)),
            "portable_ready": portable_ready,
        })

    manifest = {
        "schema": "central-portable-core/1",
        "generated_at": datetime.now(CST).isoformat(timespec="seconds"),
        "summary": {
            "modules_total": len(entries),
            "modules_present": sum(1 for e in entries if e["exists"]),
            "portable_ready_zero_hardcode": clean_count,
            "total_kb": round(total_bytes / 1024.0, 1),
        },
        "modules": entries,
    }
    OUT_JSON.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    res = audit_core()
    print(json.dumps({"ok": True, "out": str(OUT_JSON), "summary": res["summary"], "modules": res["modules"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
