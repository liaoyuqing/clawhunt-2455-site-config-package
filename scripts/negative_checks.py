#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""负例对照校验（ClawHunt 2455）。

对 examples/site-002 做 5 处故意易感改动，证明校验器与测试确实能变红：
  1. 金额写成浮点 -> expected integer
  2. 金额写成带引号字符串 -> expected integer
  3. 金额写成负数 -> minimum: 0
  4. 预约规则编码改成不存在 -> not found
  5. 配置包里多出一个第 9 类文件 -> unexpected file

用法：python scripts/negative_checks.py
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_package as v  # noqa: E402

SITE = Path(__file__).resolve().parent.parent / "examples" / "site-002"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _dump(path: Path, data: dict) -> None:
    path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")


def _case(name: str, mutate, expect: str) -> int:
    with tempfile.TemporaryDirectory(prefix="neg-") as td:
        pkg = Path(td) / "pkg"
        shutil.copytree(SITE, pkg)
        mutate(pkg)
        print("==== " + name + " ====")
        code = v.main([str(pkg)])
        print("expect: " + expect + " | exit=" + str(code))
        return code


def _float(pkg: Path) -> None:
    data = _load(pkg / "pricing.yaml")
    data["items"][0]["unit_price_cents"] = 128.00
    _dump(pkg / "pricing.yaml", data)


def _quoted(pkg: Path) -> None:
    data = _load(pkg / "pricing.yaml")
    data["items"][0]["unit_price_cents"] = "128.00"
    _dump(pkg / "pricing.yaml", data)


def _negative(pkg: Path) -> None:
    data = _load(pkg / "pricing.yaml")
    data["items"][1]["deposit_cents"] = -1
    _dump(pkg / "pricing.yaml", data)


def _bad_ref(pkg: Path) -> None:
    path = pkg / "spaces.yaml"
    text = path.read_text(encoding="utf-8")
    text = text.replace("booking_rule_code: RB-001", "booking_rule_code: RB-999", 1)
    path.write_text(text, encoding="utf-8")


def _extra_file(pkg: Path) -> None:
    # 故意放入一个不属于 8 类的多余文件，名字刻意避开 package.yaml，
    # 以免与「package_version 不是第 9 个元信息文件」的说明产生歧义。
    (pkg / "extra-notes.yaml").write_text("note: not part of the eight file types\n", encoding="utf-8")


def main() -> int:
    cases = [
        ("负例1 金额为浮点 128.00", _float, "pricing.yaml:8 unit_price_cents expected integer"),
        ("负例2 金额为字符串 128.00", _quoted, "pricing.yaml:8 unit_price_cents expected integer"),
        ("负例3 金额为负数 -1", _negative, "pricing.yaml:16 deposit_cents minimum: 0"),
        ("负例4 预约规则编码不存在", _bad_ref, "ref spaces.yaml:12 booking_rule_code=RB-999 not found"),
        ("负例5 多出第 9 类文件", _extra_file, "unexpected file: extra-notes.yaml"),
    ]
    not_intercepted = 0
    for name, mutate, expect in cases:
        code = _case(name, mutate, expect)
        if code == 0:
            not_intercepted += 1
            print("!! 反例未被拦截：" + name)
    print("NEGATIVE_CHECKS " + ("PASS" if not_intercepted == 0 else "FAIL") + " cases=" + str(len(cases)) + " not_intercepted=" + str(not_intercepted))
    return 0 if not_intercepted == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())