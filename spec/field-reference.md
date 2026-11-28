# 字段说明表（新会所开通配置包）

8 类文件的全部字段。必填为「是」表示该字段必须出现在所属对象中；枚举与范围直接取自各 JSON Schema；引用列记录该字段复用的公共片段（$defs）。

| 文件 | 字段 | 类型 | 必填 | 枚举或范围 | 引用 | 说明 |
| --- | --- | --- | --- | --- | --- | --- |
| site | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号，形如 v1.0.0 |
| site | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码，全包唯一 |
| site | site_name | string | 是 | 长度 1-64 | - | 会所名称（虚构） |
| site | org_id | string | 是 | pattern ^ORG-[A-Z0-9]{2,8}$ | - | 所属组织 ID，引用组织主数据 |
| site | timezone | string | 是 | Asia/Shanghai, Asia/Singapore, Asia/Hong_Kong, Asia/Tokyo, UTC | - | 会所时区（IANA 时区） |
| site | business_hours | object | 是 | - | - | 营业时间 |
| site | business_hours.open | string | 是 | pattern ^([01]\d|2[0-3]):[0-5]\d$ | - | 开门时间 HH:MM |
| site | business_hours.close | string | 是 | pattern ^([01]\d|2[0-3]):[0-5]\d$ | - | 闭店时间 HH:MM |
| site | enabled_modules | array | 是 | 元素枚举: member_crm, knowledge_base, sop_workbench, resource_matching, business_ops, mini_program, portal, dashboard, ai_assistant | - | 启用模块清单 |
| spaces | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| spaces | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码，须与 site.yaml 一致 |
| spaces | floors | array | 是 | 至少 1 项 | - | 楼层与空间结构 |
| spaces | floors[].floor_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 楼层编码 |
| spaces | floors[].floor_name | string | 是 | 长度 1-64 | - | 楼层名称 |
| spaces | floors[].areas | array | 是 | 至少 1 项 | - | 区域列表 |
| spaces | floors[].areas[].area_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 区域编码 |
| spaces | floors[].areas[].area_name | string | 是 | 长度 1-64 | - | 区域名称 |
| spaces | floors[].areas[].area_type | string | 是 | lobby, office, meeting, event, service | - | 区域类型 |
| spaces | floors[].areas[].capacity | integer | 是 | minimum=0 | - | 区域容量（人数） |
| spaces | floors[].areas[].booking_rule_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 预约规则编码，须存在于规则字典 |
| spaces | floors[].areas[].rooms | array | 是 | 0 项或以上 | - | 会议室列表 |
| spaces | floors[].areas[].rooms[].room_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 会议室编码 |
| spaces | floors[].areas[].rooms[].room_name | string | 是 | 长度 1-64 | - | 会议室名称 |
| spaces | floors[].areas[].rooms[].capacity | integer | 是 | minimum=0 | - | 会议室容量（人） |
| spaces | floors[].areas[].rooms[].booking_rule_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 会议室预约规则编码，须存在于规则字典 |
| spaces | floors[].areas[].workstations | array | 是 | 0 项或以上 | - | 工位列表 |
| spaces | floors[].areas[].workstations[].workstation_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 工位编码 |
| spaces | floors[].areas[].workstations[].workstation_name | string | 是 | 长度 1-64 | - | 工位名称 |
| spaces | floors[].areas[].workstations[].capacity | integer | 是 | minimum=1 | - | 工位容量（人） |
| roles | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| roles | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码 |
| roles | roles | array | 是 | 至少 1 项 | - | 岗位角色列表（不含人员信息） |
| roles | roles[].role_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 角色编码 |
| roles | roles[].role_name | string | 是 | 长度 1-64 | - | 岗位名称 |
| roles | roles[].permission_template | string | 是 | 键须在权限模板库中 | - | 权限模板键，须存在于权限模板库 |
| roles | roles[].headcount | integer | 是 | minimum=0 | - | 编制人数 |
| sop_templates | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| sop_templates | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码 |
| sop_templates | templates | array | 是 | 至少 1 项 | - | 启用的 SOP 模板与会所级 SLA 覆盖值 |
| sop_templates | templates[].template_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | SOP 模板编码，须存在于机构模板库 |
| sop_templates | templates[].version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | - | 模板版本号，须存在于机构模板库该编码下 |
| sop_templates | templates[].sla_overrides | object | 是 | - | - | 会所级 SLA 覆盖值（缺省沿用模板） |
| sop_templates | templates[].sla_overrides.response_minutes | integer | 否 | minimum=0 | - | 响应时限（分钟） |
| sop_templates | templates[].sla_overrides.resolution_hours | integer | 否 | minimum=0 | - | 解决时限（小时） |
| sop_templates | templates[].sla_overrides.escalation_hours | integer | 否 | minimum=0 | - | 升级时限（小时） |
| kb_scope | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| kb_scope | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码 |
| kb_scope | scopes | array | 是 | 至少 1 项 | - | 知识库共享范围 |
| kb_scope | scopes[].kb_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 知识库编码 |
| kb_scope | scopes[].kb_name | string | 是 | 长度 1-64 | - | 知识库名称 |
| kb_scope | scopes[].visibility | string | 是 | public, org, site, role | - | 共享范围 |
| kb_scope | scopes[].allowed_roles | array | 是 | 元素 pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 可见角色编码列表 |
| pricing | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| pricing | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码 |
| pricing | currency | string | 是 | CNY | - | 币种，金额单位为分 |
| pricing | items | array | 是 | 至少 1 项 | - | 场地与服务价目，金额字段单位为分 |
| pricing | items[].item_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 价目项编码 |
| pricing | items[].item_name | string | 是 | 长度 1-64 | - | 价目项名称 |
| pricing | items[].item_type | string | 是 | meeting_room, workstation, service, event_space | - | 价目项类型 |
| pricing | items[].unit_price_cents | integer | 是 | minimum=0（分） | money | 单价（分），非负整数 |
| pricing | items[].deposit_cents | integer | 是 | minimum=0（分） | money | 押金（分），非负整数 |
| pricing | items[].service_fee_cents | integer | 是 | minimum=0（分） | money | 服务费（分），非负整数 |
| pricing | items[].unit | string | 是 | hour, day, month, event | - | 计价单位 |
| brand | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| brand | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码 |
| brand | primary_color | string | 是 | #1F5AA6, #0E7C66, #B4632B, #2B2F36, #5A6472, #8A94A6 | - | 会所主色，须在品牌规范允许列表内 |
| brand | logo | object | 是 | - | - | 会所级 logo 文件 |
| brand | logo.file | string | 是 | contentMediaType image/svg+xml | - | logo 文件名，内容类型由 contentMediaType 声明 |
| brand | logo.media_type | string | 是 | image/svg+xml, image/png | - | logo 媒体类型 |
| mini_program | package_version | string | 是 | pattern ^v\d+\.\d+\.\d+$ | package_version | 配置包版本号 |
| mini_program | site_code | string | 是 | pattern ^SIT-[A-Z0-9]{3}$ | - | 会所编码 |
| mini_program | home_modules | array | 是 | 至少 1 项 | - | 小程序会所首页模块 |
| mini_program | home_modules[].module_code | string | 是 | pattern ^[A-Z][A-Z0-9_-]{1,31}$ | code | 模块编码 |
| mini_program | home_modules[].module_name | string | 是 | 长度 1-64 | - | 模块名称 |
| mini_program | home_modules[].enabled | boolean | 是 | - | - | 是否展示 |
| mini_program | home_modules[].sort | integer | 是 | minimum=0 | - | 排序值 |
| mini_program | activity_types | array | 是 | 元素枚举: lecture, salon, workshop, matchmaking, open_day | - | 可见活动类型 |

