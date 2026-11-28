"""工单 2455 AC.1-AC.3 的 pytest 证据。

覆盖：
- AC.1：8 类文件均有 JSON Schema 与字段说明，必填项与枚举已标注。
- AC.2：虚构示例包能通过全部 Schema 校验。
- AC.3：pricing.yaml 中金额字段在 Schema 里约束为非负整数，单位为分。
"""
from __future__ import annotations

import io
import json
import shutil
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
SCHEMAS = REPO / "spec" / "schemas"
SITE = REPO / "examples" / "site-002"
FIELD_REF = REPO / "spec" / "field-reference.md"
SCRIPT = REPO / "scripts" / "validate_package.py"

sys.path.insert(0, str(REPO / "scripts"))
import validate_package as v  # noqa: E402
import verify_min as vm  # noqa: E402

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
MONEY_FIELDS = ("unit_price_cents", "deposit_cents", "service_fee_cents")


def test_ac1_all_eight_schemas_present_and_valid():
    assert len(PACKAGE_FILES) == 8
    for _key, name, _rel in PACKAGE_FILES:
        path = SCHEMAS / name
        assert path.is_file(), "missing schema " + name
        schema = v.load_schema(name)
        assert schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema"
        assert schema.get("required"), name + " must declare required"
    assert v.main(["--schemas-only"]) == 0


def test_ac1_field_reference_documents_every_field():
    total = 0
    for _key, name, _rel in PACKAGE_FILES:
        total += v.count_schema_fields(v.load_schema(name))
    documented = v.count_documented_fields(FIELD_REF)
    assert total == documented, "fields=" + str(total) + " documented=" + str(documented)
    assert documented > 0


def test_ac2_example_package_passes_all_schemas():
    assert v.main([str(SITE)]) == 0


def test_ac3_money_schema_is_nonnegative_integer():
    schema = v.load_schema("pricing.schema.json")
    money = schema["$defs"]["money"]
    assert money["type"] == "integer"
    assert money["minimum"] == 0
    item_props = schema["properties"]["items"]["items"]["properties"]
    for field in MONEY_FIELDS:
        assert item_props[field]["$ref"] == "#/$defs/money", field


def test_ac3_example_prices_are_nonnegative_integer_cents():
    data = v.load_yaml(SITE / "pricing.yaml")
    assert data["currency"] == "CNY"
    for item in data["items"]:
        for field in MONEY_FIELDS:
            value = item[field]
            assert isinstance(value, int) and not isinstance(value, bool)
            assert value >= 0, item["item_code"] + " " + field + "=" + str(value)


def _bad_copy(tmp_path, mutate):
    dst = tmp_path / "pkg"
    shutil.copytree(SITE, dst)
    mutate(dst)
    return dst


def test_ac3_float_price_is_rejected(tmp_path):
    def mutate(dst):
        path = dst / "pricing.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["items"][0]["unit_price_cents"] = 128.00
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    pkg = _bad_copy(tmp_path, mutate)
    assert v.main([str(pkg)]) != 0


def test_ac3_negative_price_is_rejected(tmp_path):
    def mutate(dst):
        path = dst / "pricing.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["items"][1]["deposit_cents"] = -1
        path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    pkg = _bad_copy(tmp_path, mutate)
    assert v.main([str(pkg)]) != 0


def test_ac2_package_contains_exactly_eight_file_types():
    """配置包内只允许 8 类文件（brand/ 下品牌资产例外），不允许第 9 类元信息文件。"""
    allowed = {rel for _k, _s, rel in PACKAGE_FILES}
    found = set()
    for path in SITE.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(SITE).as_posix()
        if rel.startswith("brand/"):
            found.add("brand/brand.yaml" if rel != "brand/brand.yaml" else rel)
            continue
        found.add(rel)
    assert found == allowed, "unexpected or missing: " + str(found ^ allowed)


def test_ac2_extra_file_is_rejected(tmp_path):
    """多出一个非 8 类文件时必须判失败。"""
    def mutate(dst):
        (dst / "extra-notes.yaml").write_text("note: not part of the eight file types\n", encoding="utf-8")
    pkg = _bad_copy(tmp_path, mutate)
    assert v.main([str(pkg)]) != 0


def test_ac3_bad_ref_is_rejected(tmp_path):
    def mutate(dst):
        path = dst / "spaces.yaml"
        text = path.read_text(encoding="utf-8").replace("RB-001", "RB-999")
        path.write_text(text, encoding="utf-8")
    pkg = _bad_copy(tmp_path, mutate)
    assert v.main([str(pkg)]) != 0
def test_ac1_schemas_have_no_fetchable_https_id():
    """$id 一律用 URN，避免校验器尝试解析/抓取外部 URI。"""
    for schema_path in sorted(SCHEMAS.glob("*.schema.json")):
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        assert schema["$id"].startswith("urn:"), schema_path.name
        assert not schema["$id"].startswith(("http://", "https://")), schema_path.name


def test_verify_min_reports_three_refs():
    """内联的小校验器必须与主校验器给出同一组结论（files=8 refs=3）。"""
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = vm.check(str(SITE), str(SCHEMAS))
    out = buf.getvalue()
    assert code == 0
    assert "files=8 refs=3 errors=0" in out