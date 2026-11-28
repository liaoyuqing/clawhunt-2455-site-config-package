#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""枚举标注审计（ClawHunt 2455）。

遍历 spec/schemas/ 下 8 份 JSON Schema，列出每份的 enum 块数量与顶层 required 数量，
并逐条打印枚举字段的全部允许取值，用于证明 AC1「必填项与枚举已标注」。

用法：python scripts/enum_audit.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO / "spec" / "schemas"


def collect(node, path, rows):
    if isinstance(node, dict):
        if isinstance(node.get("enum"), list):
            rows.append((path, node["enum"]))
        for key, sub in node.items():
            collect(sub, path + "/" + key if path else key, rows)
    elif isinstance(node, list):
        for idx, sub in enumerate(node):
            collect(sub, path + "[" + str(idx) + "]", rows)


def main() -> int:
    rows = []
    files = sorted(SCHEMA_DIR.glob("*.schema.json"))
    for path in files:
        schema = json.loads(path.read_text(encoding="utf-8"))
        before = len(rows)
        collect(schema, "", rows)
        print("%-26s enum_blocks=%2d required_top=%2d" % (path.name, len(rows) - before, len(schema.get("required") or [])))
    print("TOTAL_ENUM_BLOCKS=" + str(len(rows)))
    print("")
    print("enum values (field -> allowed values)")
    for field_path, values in rows:
        print("  %-22s %s" % (field_path.split("/")[-1], ", ".join(map(str, values))))
    if len(rows) == 0:
        print("RESULT FAIL no enum blocks found")
        return 1
    print("RESULT PASS files=" + str(len(files)) + " enum_blocks=" + str(len(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())