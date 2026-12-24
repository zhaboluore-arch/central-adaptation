#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""central-adaptation · central-gateway 可移植启动器（run_gateway.py）

各平台 MCP 配置（.mcp.json / gemini-extension.json / mcp_config.json）启动本文件，
由本文件定位中央根目录并原样转发 stdio 给 <中央根>/中央网关/server.py。
这样插件配置里不再写死 C:/中枢核心/中央 或某个 Python 安装路径。

中央根目录解析顺序：
  1. 环境变量 CENTRAL_ROOT
  2. 本插件仍位于 <中央>/插件发布/central-adaptation/ 时：向上两级
  3. 默认 C:/中枢核心/中央（该目录存在时）
纯 Python 标准库；stdin/stdout/stderr 直接继承，不改协议。
"""
from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_ROOT = Path("C:/中枢核心/中央")


def resolve_central_root() -> Path | None:
    env = os.environ.get("CENTRAL_ROOT", "").strip().strip('"')
    if env:
        return Path(env)
    up = HERE.parents[1] if len(HERE.parents) >= 2 else None
    if up is not None and (up / "中央网关" / "server.py").is_file():
        return up
    if DEFAULT_ROOT.is_dir():
        return DEFAULT_ROOT
    return None


def main() -> int:
    root = resolve_central_root()
    server = root / "中央网关" / "server.py" if root else None
    if server is None or not server.is_file():
        sys.stderr.write(
            "central-adaptation: 找不到中央网关 server.py。"
            "请设置环境变量 CENTRAL_ROOT 指向中央根目录（例如 C:/中枢核心/中央）。\n"
        )
        return 2
    os.environ.setdefault("CENTRAL_ROOT", str(root))
    sys.argv = [str(server), *sys.argv[1:]]
    runpy.run_path(str(server), run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main())
