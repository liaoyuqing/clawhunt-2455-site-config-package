# 示例二号会所（虚构示例包）

本目录是「新会所开通配置包」的虚构示例，用于验证规范与 Schema。**所有名称、编码、价格、色值均为虚构**，不指向任何真实主体。

- 8 类文件：site.yaml、spaces.yaml、roles.yaml、sop_templates.yaml、kb_scope.yaml、pricing.yaml、brand/（目录）、mini_program.yaml。
- 额外文件仅允许 README.md 与 package.yaml。
- 校验命令：python scripts/validate_package.py examples/site-002
- 跨文件引用所需的外部字典在 examples/_stubs/，属于桩数据，替换方式见仓库根 README.md《对接点》。
