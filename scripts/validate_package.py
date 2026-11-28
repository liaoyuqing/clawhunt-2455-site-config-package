#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新会所开通配置包校验器（ClawHunt 2455）。

两种模式：
  python scripts/validate_package.py --schemas-only
      只校验 8 份 Schema 自身：draft 版本、required 完整性、字段数与字段说明表一致。
  python scripts/validate_package.py examples/site-002
      校验配置包目录：目录完整性（恰好 8 类文件）、逐一 Schema 校验、
      跨文件引用解析（对照 spec/reference-data/ 下的平台主数据参考数据）、金额约束。

仅依赖标准库 + jsonschema 4.x + PyYAML；不访问网络、不连接数据库、不需要密钥。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable

import yaml
from jsonschema import Draft202012Validator

REPO = Path(__file__).resolve().parent.parent
SCHEMA_DIR = REPO / "spec" / "schemas"
FIELD_REF = REPO / "spec" / "field-reference.md"
REF_DIR = REPO / "spec" / "reference-data"

# 8 类文件：键 -> (Schema 文件名, 包内相对路径, 展示名)
PACKAGE_FILES = [
    ("site", "site.schema.json", "site.yaml"),
    ("spaces", "spaces.schema.json", "spaces.yaml"),
    ("roles", "roles.schema.json", "roles.yaml"),
    ("sop_templates", "sop_templates.schema.json", "sop_templates.yaml"),
    ("kb_scope", "kb_scope.schema.json", "kb_scope.yaml"),
    ("pricing", "pricing.schema.json", "pricing.yaml"),
    ("brand", "brand.schema.json", "brand/brand.yaml"),
    ("mini_program", "mini_program.schema.json", "mini_program.yaml"),
]
# 配置包内只允许这 8 类文件；brand/ 目录下允许品牌资产（如 logo）。不允许任何多余文件。
PACKAGE_EXTRAS: set[str] = set()
MONEY_FIELDS = ("unit_price_cents", "deposit_cents", "service_fee_cents")


def load_schema(name: str) -> dict:
    with open(SCHEMA_DIR / name, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_yaml(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_ref(name: str) -> Any:
    """读取平台主数据的只读参考数据（供引用校验，不属于配置包内容）。"""
    return load_yaml(REF_DIR / name)


def count_schema_fields(schema: dict) -> int:
    """递归统计 properties 中的字段数（含父字段，不含 $defs 公共片段）。"""
    total = 0

    def walk(node: Any) -> None:
        nonlocal total
        if not isinstance(node, dict):
            return
        props = node.get("properties")
        if isinstance(props, dict):
            for key, sub in props.items():
                total += 1
                walk(sub)
        if "items" in node:
            walk(node["items"])

    walk(schema)
    return total


def count_documented_fields(path: Path) -> int:
    """统计 field-reference.md 中表格数据行数（去掉表头与分隔行）。"""
    rows = 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        first = cells[0]
        if first in {"文件", "序号"} or set(first) <= set("-: "):
            continue
        if first.startswith("文件") or first == "序号":
            continue
        rows += 1
    return rows


def schemas_only() -> int:
    errors: list[str] = []
    required_ok = True
    total_fields = 0
    for key, schema_name, _ in PACKAGE_FILES:
        schema = load_schema(schema_name)
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append(f"{key}: unexpected draft")
        if not schema.get("required"):
            errors.append(f"{key}: required missing")
            required_ok = False
        total_fields += count_schema_fields(schema)
    documented = count_documented_fields(FIELD_REF)
    missing = max(0, total_fields - documented)
    print(f"schemas={len(PACKAGE_FILES)} draft=2020-12 required_ok={required_ok}")
    print(f"fields={total_fields} documented={documented} missing={missing}")
    if errors:
        for err in errors:
            print(err)
        print("RESULT FAIL")
        return 1
    if missing != 0:
        print("RESULT FAIL")
        return 1
    print("RESULT PASS")
    return 0


def find_line(text: str, needle: str) -> int:
    for idx, line in enumerate(text.splitlines(), start=1):
        if needle in line:
            return idx
    return 0


def check_money_fields(data: Any, rel: str, raw: str, errors: list[str]) -> None:
    """金额字段必须是非负整数，单位为分；输出自定义错误行。"""
    seen: dict[str, list[Any]] = {}
    items = (data or {}).get("items") or []
    import re
    occ_lines: dict[str, list[int]] = {}
    for i, raw_line in enumerate(raw.splitlines(), start=1):
        st = raw_line.strip()
        for field in MONEY_FIELDS:
            if re.match(re.escape(field) + r"\s*:", st):
                occ_lines.setdefault(field, []).append(i)
    for item in items:
        if not isinstance(item, dict):
            continue
        for field in MONEY_FIELDS:
            if field in item:
                seen.setdefault(field, []).append(item[field])
    bad: list[str] = []
    for field in MONEY_FIELDS:
        if field not in seen:
            continue
        lines = occ_lines.get(field, [])
        for k, value in enumerate(seen[field]):
            line = lines[k] if k < len(lines) else find_line(raw, field)
            if isinstance(value, bool) or not isinstance(value, int):
                bad.append(f"{rel}:{line} {field} expected integer")
            elif value < 0:
                bad.append(f"{rel}:{line} {field} minimum: 0")
    for msg in bad:
        errors.append(msg)
    all_ok = not bad
    print(f"pricing.money_fields={len(seen)} all_integer_min0={all_ok} unit=cents")


def drop_money_schema_errors(errors: Iterable[Any]) -> list:
    kept = []
    for err in errors:
        last = None
        for part in err.absolute_path:
            last = part
        if isinstance(last, str) and last in MONEY_FIELDS:
            continue
        kept.append(err)
    return kept


def validate_package(pkg_dir: Path) -> int:
    errors: list[str] = []
    ok_files = 0
    refs_ok = 0
    ref_total = 3

    # 目录完整性
    required_rel = [rel for _, _, rel in PACKAGE_FILES]
    missing = [rel for rel in required_rel if not (pkg_dir / rel).is_file()]
    if missing:
        for rel in missing:
            errors.append(f"missing file: {rel}")
    extras = sorted(
        p.relative_to(pkg_dir).as_posix()
        for p in pkg_dir.rglob("*")
        if p.is_file() and p.relative_to(pkg_dir).as_posix() not in set(required_rel) | PACKAGE_EXTRAS and not p.relative_to(pkg_dir).as_posix().startswith("brand/")
    )
    for rel in extras:
        errors.append(f"unexpected file: {rel}")

    # 逐文件 Schema 校验
    for key, schema_name, rel in PACKAGE_FILES:
        data_path = pkg_dir / rel
        if not data_path.is_file():
            continue
        raw = data_path.read_text(encoding="utf-8")
        data = load_yaml(data_path)
        schema = load_schema(schema_name)
        file_errors: list[str] = []
        schema_errors = drop_money_schema_errors(Draft202012Validator(schema).iter_errors(data))
        for err in schema_errors:
            loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
            file_errors.append(f"{rel}:{loc} {err.message}")
        if key == "pricing":
            check_money_fields(data, rel, raw, file_errors)
        errors.extend(file_errors)
        if not file_errors:
            print(f"[ok] {rel}")
            ok_files += 1

    # 跨文件引用
    try:
        spaces = load_yaml(pkg_dir / "spaces.yaml") or {}
        rule_codes = {r["code"] for r in (load_ref("booking-rules.yaml").get("rules") or [])}
        raw_spaces = (pkg_dir / "spaces.yaml").read_text(encoding="utf-8")
        bad_codes: list[str] = []
        for floor in spaces.get("floors") or []:
            for area in floor.get("areas") or []:
                for obj in [area, *(area.get("rooms") or [])]:
                    code = obj.get("booking_rule_code")
                    if code not in rule_codes:
                        bad_codes.append(code)
        if bad_codes:
            for code in bad_codes:
                line = find_line(raw_spaces, f"booking_rule_code: {code}")
                errors.append(f"ref spaces.yaml:{line} booking_rule_code={code} not found")
        else:
            print("[ok] ref spaces.booking_rule_code")
            refs_ok += 1
    except Exception as exc:  # noqa: BLE001
        errors.append(f"ref spaces.booking_rule_code error: {exc}")

    try:
        roles = load_yaml(pkg_dir / "roles.yaml") or {}
        template_keys = set((load_ref("permissions.yaml").get("permission_templates") or {}).keys())
        raw_roles = (pkg_dir / "roles.yaml").read_text(encoding="utf-8")
        bad = [r.get("permission_template") for r in roles.get("roles") or []
               if r.get("permission_template") not in template_keys]
        if bad:
            for code in bad:
                line = find_line(raw_roles, f"permission_template: {code}")
                errors.append(f"ref roles.yaml:{line} permission_template={code} not found")
        else:
            print("[ok] ref roles.permission_template")
            refs_ok += 1
    except Exception as exc:  # noqa: BLE001
        errors.append(f"ref roles.permission_template error: {exc}")

    try:
        sops = load_yaml(pkg_dir / "sop_templates.yaml") or {}
        stub_pairs = {
            (t["template_code"], t["version"])
            for t in (load_ref("sop-templates.yaml").get("templates") or [])
        }
        raw_sops = (pkg_dir / "sop_templates.yaml").read_text(encoding="utf-8")
        bad = [(t.get("template_code"), t.get("version")) for t in sops.get("templates") or []
               if (t.get("template_code"), t.get("version")) not in stub_pairs]
        if bad:
            for code, ver in bad:
                line = find_line(raw_sops, f"template_code: {code}")
                errors.append(f"ref sop_templates.yaml:{line} template_code={code} version={ver} not found")
        else:
            print("[ok] ref sop_templates.template_code")
            refs_ok += 1
    except Exception as exc:  # noqa: BLE001
        errors.append(f"ref sop_templates.template_code error: {exc}")

    result_errors = len(errors)
    print(f"RESULT {'PASS' if not errors else 'FAIL'} files={ok_files} refs={refs_ok} errors={result_errors}")
    for err in errors:
        print(err)
    return 0 if not errors else 1


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="新会所开通配置包校验器")
    parser.add_argument("package", nargs="?", default=str(REPO / "examples" / "site-002"))
    parser.add_argument("--schemas-only", action="store_true")
    args = parser.parse_args(argv)
    if args.schemas_only:
        return schemas_only()
    return validate_package(Path(args.package))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))