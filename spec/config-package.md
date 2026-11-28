# 新会所开通配置包 · 目录结构与字段规范

> ClawHunt 工单 2455（S6-PLAN-006）交付规范文档。
> 本规范定义会员空间平台「新会所开通」所交付配置包的目录结构、8 类文件、字段约束与校验方式。
> 全部名称、编码、金额均为虚构测试数据，不含任何真实个人信息或企业信息。

## 1. 适用范围与目标

新会所开通流程需要一份自包含的配置包，描述一个会所的基础信息、空间、角色、SOP 模板、知识库范围、价目、品牌与小程序入口。本规范给出该配置包的目录结构、每类文件的 JSON Schema 与字段说明，并提供校验器，保证配置包结构一致、必填项与枚举受约束、金额单位统一为分。

## 2. 目录结构

    配置包根目录/
    ├── site.yaml             # 1. 会所基础信息
    ├── spaces.yaml           # 2. 空间与场地
    ├── roles.yaml            # 3. 角色与权限模板
    ├── sop_templates.yaml    # 4. SOP 模板
    ├── kb_scope.yaml         # 5. 知识库范围
    ├── pricing.yaml          # 6. 价目
    ├── brand/
    │   ├── brand.yaml        # 7. 品牌与视觉
    │   └── logo.svg          # 品牌资产
    └── mini_program.yaml     # 8. 小程序入口

**配置包内恰好只有这 8 类文件，不允许任何多余文件**（`brand/` 目录下允许品牌资产如 `logo.svg`）。`package_version` 是这 8 类文件**各自顶层都必填**的字段，不是单独的第 9 个元信息文件——校验器对任何多余文件报 `unexpected file`。

配套目录（支撑校验，不属于配置包内容）：

- `spec/schemas/`：8 份 JSON Schema（draft 2020-12）。
- `spec/field-reference.md`：字段说明表（77 个字段）。
- `spec/config-package.md`：本规范文档。
- `spec/reference-data/`：平台既有主数据的只读参考数据（预约规则字典、权限模板库、机构 SOP 模板库索引），供引用校验对照，不属于配置包。
- `examples/site-002/`：虚构示例包（8 类文件齐全）。
- `scripts/validate_package.py`：校验器。

## 3. 八类文件与 Schema

| 序号 | 配置文件 | Schema | 说明 |
| --- | --- | --- | --- |
| 1 | site.yaml | site.schema.json | 会所基础信息 |
| 2 | spaces.yaml | spaces.schema.json | 空间与场地 |
| 3 | roles.yaml | roles.schema.json | 角色与权限模板 |
| 4 | sop_templates.yaml | sop_templates.schema.json | SOP 模板 |
| 5 | kb_scope.yaml | kb_scope.schema.json | 知识库范围 |
| 6 | pricing.yaml | pricing.schema.json | 价目（金额单位为分） |
| 7 | brand/brand.yaml | brand.schema.json | 品牌与视觉 |
| 8 | mini_program.yaml | mini_program.schema.json | 小程序入口 |

每类文件都同时具备 JSON Schema（在 `spec/schemas/`）与字段说明（在 `spec/field-reference.md`），必填项通过 `required` 标注，枚举通过 `enum` 标注。

## 4. 通用字段约定

- `package_version`：字符串，匹配 `v` 加三段数字，形如 `v1.0.0`。
- 编码类字段：字符串，大写字母开头，允许字母、数字、`-`、`_`，长度 1–32。
- 金额类字段：整数，`minimum: 0`，单位为分（见第 5 节）。
- `currency`：枚举，当前取值仅 `CNY`。
- 必填项：每份 Schema 的 `required` 数组已标注。
- 枚举项：类型为 string 且带 `enum` 的字段，全部取值已在 Schema 与字段说明中列出。

## 5. 金额约定（对应 AC.3）

- 所有金额字段一律以「分」存整数，不使用浮点数、不使用字符串。
- 金额字段在 Schema 中通过 `$defs/money` 引用；`money` 定义为 `type: integer`、`minimum: 0`。
- pricing.yaml 的金额字段为 `unit_price_cents`、`deposit_cents`、`service_fee_cents`，三者均引用 `$defs/money`。
- 校验器对每个价目项、每个金额字段逐个检查：出现非整数或负数即判失败，并给出文件名、行号与原因。
- 示例：`unit_price_cents: 12800` 表示 128.00 元。

## 6. 平台技术约定对照

本配置包是会员空间平台「新会所开通」的交付物，遵循平台统一技术约定：

- 后端：Python 3.11+ / FastAPI / SQLAlchemy 2 / Alembic / PostgreSQL / Redis。
- 前端：React + TypeScript + TDesign。
- 平台业务表统一含 `id`(UUID) / `org_id` / `site_id` / `created_at` / `created_by` / `updated_at` / `deleted_at`（软删除）。
- 配置与密钥只从环境变量读取；仓库内不出现任何密钥、账号或客户名称。
- 不引入向境外发送数据的第三方 SDK。
- 仅使用虚构测试数据，不使用任何真实个人信息或企业信息。

> 说明：配置包内的 YAML 字段遵循本规范定义的 Schema；平台业务表字段约定作用于平台数据库模型，两者相互独立、不冲突。

## 7. 跨文件引用（对接点）

配置包中的引用指向平台既有主数据，校验时对照 `spec/reference-data/` 下三份只读参考数据：

- `spaces.yaml` 的 `booking_rule_code` 必须在预约规则字典 `spec/reference-data/booking-rules.yaml` 的 `rules[].code` 集合中。
- `roles.yaml` 的 `permission_template` 必须是权限模板库 `spec/reference-data/permissions.yaml` 的 `permission_templates` 中的键。
- `sop_templates.yaml` 的 `template_code` + `version` 组合必须存在于机构 SOP 模板库索引 `spec/reference-data/sop-templates.yaml` 的 `templates` 中。

这三份参考数据是平台主数据的只读副本，仅用于本地校验，**不是**配置包的一部分，也不是额外依赖（不联网、不读数据库）。平台侧主数据变更时，替换参考数据文件即可，Schema 与校验器无需改动。
## 8. 导入顺序

配置包必须先整体校验通过、再按下列顺序导入。顺序由依赖关系决定，不可随意调换：

| 顺序 | 文件 | 前置条件 | 说明 |
| --- | --- | --- | --- |
| 0 | （校验） | — | `python scripts/validate_package.py <包目录>` 退出码 0，否则不进入导入 |
| 1 | `site.yaml` | 所属 `org_id` 在组织主数据中存在 | 建会所主记录，拿到 `site_id`；后续所有文件都以它归属 |
| 2 | `brand/brand.yaml` | 会所已存在 | 写入会所级品牌覆盖值；`primary_color` 须在品牌规范允许列表内 |
| 3 | `spaces.yaml` | 预约规则字典已就绪 | 楼层→区域→会议室/工位；`booking_rule_code` 必须先在规则字典中命中 |
| 4 | `roles.yaml` | 权限模板库已就绪；`site_id` 已生成 | 岗位角色与编制，不含人员信息；账号另行开通 |
| 5 | `sop_templates.yaml` | SOP 模板库索引已就绪 | 启用模板编码与版本，及会所级 SLA 覆盖值 |
| 6 | `kb_scope.yaml` | 角色已导入 | 知识库共享范围引用角色编码，故须在 `roles.yaml` 之后 |
| 7 | `pricing.yaml` | 空间已导入 | 价目项可按 `item_code` 与空间绑定；金额单位为分 |
| 8 | `mini_program.yaml` | 会所与空间已导入 | 小程序首页模块与可见活动类型，最后落库 |

同一 `site_code` 重复导入视为一次覆盖更新：以 `package_version` 较高者为准，版本相同时拒绝导入并报冲突。
