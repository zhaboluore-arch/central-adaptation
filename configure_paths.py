#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""central-adaptation · MCP 路径配置器（configure_paths.py）

build.py 生成的 .mcp.json / gemini-extension.json / mcp_config.json 默认写相对路径
"run_gateway.py"（相对插件根目录，跨机器可移植）。若某个宿主不以插件根为工作目录启动 MCP，
可用本工具把启动器改写为本机绝对路径；--portable 改回相对路径。

  python -I -S -B -X utf8 configure_paths.py --check       # 只看当前写法
  python -I -S -B -X utf8 configure_paths.py --absolute    # 改写为本插件目录的绝对路径
  python -I -S -B -X utf8 configure_paths.py --portable    # 改回相对路径 run_gateway.py
  可选 --python <python 可执行文件>（默认保持现有 command）

注意：--absolute 之后的文件与 build.py 生成物不同，build.py --check 会报漂移；
发布到 git 前请先 --portable。只改本目录 3 个 MCP 配置，不写任何用户配置。纯标准库。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = [".mcp.json", "gemini-extension.json", "mcp_config.json"]


def launcher_of(entry: dict) -> str:
    args = entry.get("args") or []
    return args[-1] if args else ""


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="central-adaptation MCP 路径配置")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--absolute", action="store_true")
    g.add_argument("--portable", action="store_true")
    ap.add_argument("--python", default=None)
    a = ap.parse_args()
    want = str(HERE / "run_gateway.py").replace("\\", "/") if a.absolute else "run_gateway.py"
    res = {"mode": "check" if a.check else ("absolute" if a.absolute else "portable"), "files": []}
    for rel in FILES:
        p = HERE / rel
        data = json.loads(p.read_text(encoding="utf-8"))
        entry = data["mcpServers"]["central-gateway"]
        before = {"command": entry.get("command"), "launcher": launcher_of(entry), "cwd": entry.get("cwd")}
        if not a.check:
            entry["args"][-1] = want
            if a.python:
                entry["command"] = a.python
            if "cwd" in entry:
                entry["cwd"] = str(HERE).replace("\\", "/") if a.absolute else "."
            p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        after = {"command": entry.get("command"), "launcher": launcher_of(entry), "cwd": entry.get("cwd")}
        res["files"].append({"path": rel, "before": before, "after": after})
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
