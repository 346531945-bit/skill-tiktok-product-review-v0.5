# Changelog

## 评审执行说明文档 2026-12-31（review-rules-guide）

- 新增 `references/review_rules_guide.md`：把 2026-12-31 起生效的工程加固与取证完整性规则汇总为评审操作说明，包含 13 条规则总览（C1–C13）、模式判定、内嵌取证、R-CAP-01/R-CAP-02、OCR 回填、Schema 收紧与硬错误定级、只读边界与排除项、输入/输出校验、例外留痕、命令速查、分阶段验收清单、常见退回原因与修复。
- `SKILL.md` 的 M2 取证入口第 7 条与文件索引、`README.md` 内嵌取证模块与目录结构均增加对该文档的指针；规则真相源仍为 `prompt.md` 与 `skill.json`，本文只规定执行顺序、校验门槛与留痕要求。
- `scripts/lint_skill.py` 检查项 75 → 79：新增 guide 存在性、关键规则内容（R-CAP-01/02、--strict、validate_report、默认 M2、验收清单、排除项）、`SKILL.md`/`README.md` 引用检查。

## 取证完整性规则固化 2026-12-31（capture-integrity-rules）

### 1. 规则写入契约（上游 capture 与评审双端）
- 上游 `tiktok-listing-capture/SKILL.md` 新增「取证完整性规则（R-CAP-01 / R-CAP-02）」章节；`references/data_contract.md` 新增 3.1 下载与截图完整性；输出清单更新为 `shots/S*.jpg`（首屏）/ `shots/I*.jpg`（内层滚动逐屏）/ `shots/full_page.jpg`，全部记录于 `manifest.json.screenshots`。
- 评审 `references/m2_capture_workflow.md` 新增 5.1「取证完整性验收标准（R-CAP-01 / R-CAP-02）」，并在第 5 节输入校验补充 `--strict` 与例外留痕；`SKILL.md`（M2 取证入口/输出交付/文件索引）、`README.md`（内嵌取证模块/输出交付）、`test_cases/README.md` 同步。
- 规则内容：**R-CAP-01** 每张图片必须下载，瞬时错误自动重试 4 次（25s 超时 + 线性退避），仍失败必须记 `images/index.json.error`，验收目标 100%；**R-CAP-02** 每次采集至少首屏 `S01.jpg`，视口无位移自动输出内层滚动 `I*.jpg`，始终尝试 `full_page.jpg`，`manifest.screenshots` 全部列出，缺失/为空为 error，缺 full_page/仅单张视口为 warning；字段以 SSR JSON 为准。

### 2. 校验器增强（`scripts/validate_input.py`）
- 取证完整性检查：`manifest.screenshots` 为空或列出的截图文件不存在 → error；缺 `full_page.jpg`、仅单张视口截图且无 `I*.jpg` → warning；`images/index.json` 存在 `error` → warning 并列出失败文件。
- 新增 `--strict`：将全部 warning（OCR 未回填、图片下载失败、截图不完整）升级为 error；正式评审推荐使用 `--strict`，无法补齐时须记录例外后用非严格模式。
- 真实证据回归：两条新链接证据包（含 S01+I01–I0N+full_page、图片 100% 成功、OCR 已回填）`validate_input --strict` 通过，0 errors / 0 warnings。

### 3. 回归测试扩展（`scripts/run_regression.py`，19 → 25 项）
- 新增确定性用例：`download_images.fetch` 瞬时失败两次第 3 次成功、4 次全失败抛错不静默（mock `urlopen`，无网络）；`validate_input` 缺 `full_page.jpg` 时 R-CAP-02 告警且 `--strict` 拦截；`images/index.json` 含 `error` 时 R-CAP-01 告警且 `--strict` 拦截。合成正例证据目录补建 `shots/S01.jpg`、`full_page.jpg` 并在 manifest 登记。
- 夹具 `test_cases/fixtures/` 与 `test_cases/README.md` 同步；`lint_skill.py` 检查项 71 → 75（新增 capture SKILL 规则章节、评审 5.1 验收标准、validate_input R-CAP/--strict 实现、README 规则说明）。

### 4. 文档指针与计数同步
- `SKILL.md`/`README.md`/`test_cases/README.md` 中 runner 项数更新为 25；`validate_input.py` 命令统一推荐 `--strict`；上游 `VENDOR.json` 的 `upstream_skill_md_sha256` 随 capture SKILL 更新刷新。

## 自动化回归 runner 与真实链接端到端验收 2026-12-31（regression-runner-and-e2e）

### 1. 自动化回归 runner
- 新增 `scripts/run_regression.py`：自包含执行 25 项回归——`lint_skill.py`、全部 `scripts/**/*.py` 编译、`validate_input.py`（正例两档、PoW 挑战页拦截、mode 与 manifest 不一致拦截、仅 url 无 listing_data 拦截、OCR 全空告警放行、R-CAP-02 截图不足告警/--strict 拦截、R-CAP-01 图片 error 告警/--strict 拦截）、`download_images.fetch` 重试单测（瞬时失败重试成功、上限抛错）、`validate_report.py`（正例 + 8 个负例）、`score_calc.py`（正例 + 篡改负例）。支持 `--json` 与 `--report <path>`，无网络/浏览器依赖。
- 新增回归夹具 `test_cases/fixtures/valid_skill_input.json`、`valid_report.json`（通过最新 `validate_input`/`validate_report`/`score_calc`）。
- `scripts/lint_skill.py` 检查项 68 → 71（新增 runner 存在、夹具存在、`test_cases/README` 记录 runner）；`README.md`、`SKILL.md`、`test_cases/README.md` 同步 runner 用法与发布前要求。

### 2. 两条新链接真实取证与完整 M2 闭环验收（最终状态）
- 取证脚本增强（上游 `tiktok-listing-capture` 与 vendor 同步、刷新 `VENDOR.json` 哈希）：
  - `download_images.py`：单图下载对超时/SSL 握手等瞬时错误重试 4 次（25s 超时 + 线性退避，附带 Referer/Accept 头）。
  - `collector.py`：视口滚动无位移时自动检测内层滚动容器逐屏截图（`shots/I*.jpg`），并始终尝试输出 `full_page.jpg` 全页截图。
  - `make_ocr_sheets.py`：`--category "SKU 颜色图,买家秀"` 按类别输出 `main_/desc_/sku_/buyer_`，修复原先 SKU 与买家秀共用 `other_` 前缀互相覆盖的缺陷。
- 修复后在当前工作区重新采集两条链接，图片下载均 100% 成功：
  - 链接 1 `1732403045179035815`：证据包 `evidence/TT_US_M2_1732403045179035815_20261231_130035/`；49/49 张图片成功，60 SKU、16 项规格；截图 16 张（S01 + I01–I14 + full_page.jpg）；OCR 拼图 main_1/desc_2/sku_2/buyer_2；视觉判读回填 OCR 22/49 项（尺码表 + 11 张 desc + 10 张 SKU 图）。
  - 链接 2 `1732160119251832875`：证据包 `evidence/TT_US_M2_1732160119251832875_20261231_130259/`；32/32 张图片成功（原 3 张买家秀经重试成功），35 SKU、34 项规格；截图 10 张（S01 + I01–I08 + full_page.jpg）；OCR 拼图 main_1/desc_1/sku_1/buyer_2；视觉判读回填 OCR 1/32 项（desc_01 尺码表）。
- 两条 `validate_input.py --evidence-dir`：均 **PASS（0 errors / 0 warnings）**。
- 完整 M2 评审报告（9×7 评分 + 硬错误定级 + 建议单 + 决策包，均通过 `validate_report.py` 0 errors 与 `score_calc.py` 复算一致）：
  - 链接 1 `reviews/TT_US_M2_1732403045179035815_20261231.json`：**REJECT / 59.533**，分数带 REJECT（一致）；P0×2（尺码表 Regular/US 换算 vs 21 张图 Runs small；Pattern=Leopard vs 非豹纹 SKU）、P1×4、P2×2，共 8 条建议（含透度/内搭/肩带信息、全白底无模特上身、Slimming/Waist Trainer 依据、17 个零库存 SKU、价格带/免邮说明、FAQ 纹理表述不一致）。
  - 链接 2 `reviews/TT_US_M2_1732160119251832875_20261231.json`：**REJECT / 70.258**，分数带 WARN（不一致，grade_score_band_mismatch=true）；P0×1（Dress length=MIDI vs Hem length=Knee length/Above the knee）、P1×4、P2×2，共 7 条建议（空标题描述、评价反馈偏大需 downsize、Occasion 属性与文案不一致、Unlined/胸垫说明、标题场合词与格式、5 色缺 XXL）。
- 验收过程修复问题汇总：`make_ocr_sheets.py` 前缀覆盖、`download_images.py` 无重试、`collector.py` 仅视口截图无全页/内层滚动。

## 内嵌 M2 只读取证模块 2026-12-31（embedded-m2-capture）

> 与独立 `tiktok-listing-capture` 技能不合并；只把 M2 必需的取证脚本以 pinned vendor 方式嵌入评审技能，使 M2 在"只给链接"时自闭环。评分矩阵、硬错误规则、grade 策略与输出 Schema 均未改，包版本/`schema_version` 仍为 `v0.5.3`。

### 1. Vendor 取证脚本（`scripts/capture/`）
- 从本机 `~/.workbuddy/skills/tiktok-listing-capture/scripts/` 单向复制 7 个脚本：`collector.py`、`pipeline.py`、`download_images.py`、`build_skill_input.py`、`field_audit.py`、`make_ocr_sheets.py`、`make_summary.py`。
- 新增 `scripts/capture/VENDOR.json`：记录 `vendored_from=tiktok-listing-capture`、快照日期 2026-12-31、上游 SKILL.md 哈希、入口与每个脚本的 sha256、单向同步规则。
- 上游 `tiktok-listing-capture/scripts/` 为唯一源码；上游变更后需重新复制并更新 `VENDOR.json`。`scripts/lint_skill.py` 校验本地哈希与 `VENDOR.json` 一致，并在上游技能存在时比对上游脚本哈希，发现漂移报错。
- 内嵌模块仍只在 M2 仅给链接、无现成证据包时启用；已有 `evidence/.../skill_input.json` 时直接评审不重抓。OCR 拼图生成后必须由模型视觉判读回填 `media_list[].ocr_text`，回填后禁止重跑 `pipeline.py`/`build_skill_input.py`。

### 2. 输入校验器（`scripts/validate_input.py`）
- 新增确定性输入校验：`skill.json` 的 `input_schema` 类型/枚举 + 领域约束（至少提供 `url` 或 `listing_data`、`listing_data.title` 非空、M2 缺 `live_snapshot`/`media_list` 告警、page_audit 缺 `_provenance` 或 OCR 全空告警）。
- `--evidence-dir` 可选：校验证据包必需文件（`manifest.json`/`dom.html`/`scripts/embedded___MODERN_ROUTER_DATA__.json`）、`challenge_page=false`、`review_mode`/`site_code` 与 manifest 一致、`source_files` 存在性、`images/index.json` 存在性。
- 真实回归：昨天 4 条链接的 v3 `skill_input.json` 全部 PASS（0 errors）；负例（仅 url 无 `listing_data`、模式与 manifest 不一致）均按预期报错。

### 3. `input_schema` 契约修正（与 capture 输出对齐）
- `review_mode.default` 由历史 `M1` 修正为 `M2`（与 `runtime_config.default_mode=M2` 及模式判定顺序一致）。
- 兼容 capture 的 `missing_data` 哨兵字符串：`product_spu_info` 允许 `object|string`；`live_snapshot.price` 允许 `number|string`；`live_snapshot.review_count` 允许 `integer|string`；`live_snapshot.qa`/`coupons` 允许 `array|string`。
- 更新 `input_schema.description`、`url`/`data_source` 描述，反映内嵌取证入口；`skill.json` 新增 `runtime_config.embedded_capture`（enabled/vendor/module_dir/entry/只读边界/触发条件/校验器/参考文档），`description` 与 `tags` 补充内嵌取证说明。

### 4. 文档与边界（两阶段只读）
- 新增 `references/m2_capture_workflow.md`（环境前置、attach/collect 会话、pipeline、OCR 回填强制步骤与重跑禁忌、validate_input、`--evidence` 重跑、只读红线、故障排查）与 `references/capture_data_contract.md`（上游 data_contract 的 vendor 快照）。
- `SKILL.md`：frontmatter description、能力边界改为"取证阶段只读采集 / 评审阶段离线判断"两阶段声明；新增"M2 取证入口（内嵌只读模块）"7 步；输出交付新增 `validate_input.py`；边界第 1 条改写；文件索引补充 `scripts/capture/`、`validate_input.py` 与两份 references。
- `prompt.md`：2.2 `page_audit` 改写为内嵌取证流程；边界约束第 1 条改为只读两阶段；第十三节新增评审前 `validate_input.py` 校验。
- `README.md`：新增"内嵌 M2 只读取证模块"章节（定位、目录、单一源码与同步、入口、依赖降级、参考文档）、目录结构、入参说明、输出交付与限制同步更新。
- `scripts/lint_skill.py`：检查项由 46 增至 71（VENDOR 清单/哈希/上游漂移、validate_input 与 references 存在、SKILL/prompt/README 指针与旧边界声明清除、`embedded_capture` 配置、`review_mode.default=M2`、`engineering_revision` 顶层与 runtime 一致、`test_cases/README` 校验命令记录、回归 runner 与夹具存在）。

### 5. 验证
- `scripts/lint_skill.py`：79 项全过。
- 4 份昨天证据包 `validate_input.py --evidence-dir`：全部 PASS。
- vendor 模块语法编译（`py_compile`）与 `pipeline.py --help`/`collector.py --help` 通过；在临时复制的证据包上执行 `scripts/capture/pipeline.py --evidence <tmp> --mode M2 --skip-images` 全链路成功，随后 `validate_input.py` PASS（仅提示 OCR 回填为空的预期警告）。

## 工程加固 2026-12-31（deterministic-validation-schema-hardening，不改评分/定级/字段语义）

> 包版本与 `schema_version` 仍为 **v0.5.3**，`grading_basis` 仍为 `hard_error_rules_v052`；9×7 权重、P0/P1/P2 规则与 grade 策略、输出字段语义均未变更。本次只做确定性校验、Schema 收紧、规则漂移修复与模式判定统一。

### 1. 新增确定性校验与算分脚本（`scripts/`）
- `scripts/validate_report.py`：对 `reviews/{review_id}.json` 做「JSON Schema + 业务一致性」双重校验——顶层/关键对象 required、枚举、additionalProperties、禁止字段（`execution_contract` 等）与经营指标键；`hard_error_summary` 六项计数由 `action_items` 复算；`grade` 按硬错误规则复算（blocking P0→REJECT、无 P0 有 P1→WARN、否则 PASS）；`score_band_reference`/`grade_score_band_mismatch` 复算；`confirmation_package.layers`（must_fix=P0/P1、optimize=P2）、`groups` 引用与 `summary` 计数核对；`dimensions` 恰为 B1–B9、每块 7 角色、`owner_role`/权重与 `skill.json` 一致、板块分按 9×7 复算；`role_scores` 恰 8 条且 U=(U1+U2+U3)/3；`issues`/`user_coverage`/`retained_p0_action_ids` 引用完整性。返回码 0/1，支持 `--json`、`--skip-schema`。
- `scripts/score_calc.py`：权重只读 `skill.json`，复算板块分、整块 N/A 归一化后的 `effective_weight`/`weighted_score`、总分与角色分（含 U 均值），与报告逐项比对（容差 0.11）；`--write` 仅写回分值字段。
- `scripts/lint_skill.py`：维护期自检——板块权重合计 100、9 行角色权重各合计 100 且 owner 合法、11 条 priority 规则号唯一、`output_schema` 已收紧、`default_mode=M2`、SKILL.md/README 指针与不重复权重矩阵、rules 旧措辞扫描、全部 JSON 可解析。

### 2. `skill.json` 的 `output_schema` 收紧
- 顶层新增 `required`（27 个字段全部必填）与 `additionalProperties:false`。
- 关键对象补齐 required 并闭合：`hard_error_summary`、`data_quality`、`confirmation_package`（含 `layers`/`groups`/`summary`）、`forbidden_check_result`、`score_breakdown`、`recheck_result`（含 `m1_gate`/`info_check`）、`definitions.coverage`、`definitions.actionItem` 及其 `priority_basis`、`m2_risk`；`dimensions[]`、`role_board_reviews[]`、`user_coverage`、`role_scores[]`、`blockers[]`、`disputed_boards[]`、`issues[]`、`na_item_details[]`、`missing_fields[]` 逐项补齐 required 与 additionalProperties:false。

### 3. 规则单一真相源与漂移修复
- 修正 `rules/sites/us.json` `ip_and_competitor` 第 1 条：删除与 v0.5.1 统一口径冲突的「竞品链接仅做内部诊断与避坑」，改为「链接归属仅作溯源记录，不影响评审范围、评分、建议与决策包，所有链接统一完整诊断；版权/商标/合规由 T 角色统一检查」。
- 明确 `skill.json` 为数值型规则（权重、规则号、阈值、枚举）与 Schema 的唯一真相源；`SKILL.md` 删除重复的 9×7 权重矩阵改为指针；`prompt.md` 保持规则正文；`README.md` 改为指针说明并由 `lint_skill.py` 防回退。

### 4. 模式判定统一（避免线上链接被误判 M1）
- `runtime_config.default_mode` 由 `M1` 改为 **`M2`**，新增 `runtime_config.mode_resolution`：上游/调用方传入 `review_mode`（如 `tiktok-listing-capture` 的 `skill_input.json`）优先 > 仅线上 PDP 链接且未说明时 M2 > 预上架草稿/上架表单时 M1 > 无法判断先询问；`input_schema.review_mode` 描述同步。
- `SKILL.md` 第一步、`prompt.md` 2.1、`README.md` 入参表新增「模式判定顺序」，删除「M1（默认）」表述。

### 5. 输出强制要求
- `SKILL.md` 输出交付、`prompt.md` 第十三节第 1 条、`README.md` 输出交付均新增：报告落盘后必须运行 `validate_report.py` 通过（返回码 0）才可交付；分数疑义用 `score_calc.py` 复核；维护技能运行 `lint_skill.py`。

### 6. 资产对齐与元数据同步（2026-12-31 补充）
- **`templates/confirmation_package.template.json` 对齐 Schema**：仅保留 `output_schema.confirmation_package` 允许的字段（`generated_at` / `package_type` / `grading_basis` / `layers` / `groups` / `confirm_options` / `default_selection_policy` / `summary`）；把原 `advisory_only` / `mode` / `link_type` / `advisory_disclaimer` / `items_summary` / `manual_decisions_example` 迁移至 `_template_notes` 注释键并说明其归属（报告顶层字段/展示数据/只读入参示例，均不属 `confirmation_package`）；`default_selection_policy.rules_version` 由 `v0.5.2` 更新为 `v0.5.3`。下划线开头的注释键组装报告时必须删除。
- **`templates/action_item.template.json` 与 Schema 对齐**：`definitions.actionItem.confirmation` 类型由 `object` 放宽为 `["object","null"]`（未决策时为 `null`）；`field_location.slot` 类型由 `string` 放宽为 `["string","null"]`（无具体槽位时为 `null`）；模板保留 `_template` 注释键，lint 校验时忽略。
- **旧样例显式标记**：`examples/case_01_pass.md`、`case_02_warn.md`、`case_03_reject.md` 顶部新增 v0.3 历史样例声明（旧全局角色权重、缺 `schema_version`/`hard_error_summary`/`priority_basis`/`confirmation_package` 等字段，禁止当作现行输出格式模仿）；`test_cases/warn_case_expected.json`、`reject_case_expected.json` 顶层新增 `_legacy_note`；`examples/case_04_m2_yeoreo.md` 标注为“V0.5.2 定级复核、按 V0.5.3 口径引用”，字段说明改为 v0.5.3 schema。
- **元数据同步**：`skill.json` 的 `update_time` 更新为 `2026-12-31`，新增 `engineering_revision`（后随内嵌取证更新为 `deterministic-validation-schema-hardening+embedded-m2-capture-20261231`）；包版本/`schema_version` 仍为 `v0.5.3`，`grading_basis` 仍为 `hard_error_rules_v052`。
- **README 修正**：平台名称改为 WorkBuddy / Claude；examples 目录说明标明 case_01~03 为 v0.3 历史样例；`skill_backup` 备份说明补充“不随 Skill 安装包分发，当前安装环境可能不存在”。
- **`scripts/lint_skill.py` 扩展**：新增模板对齐 Schema 校验（忽略 `_` 注释键）、`confirmation_package` 模板 `rules_version` 版本检查、旧样例历史标记检查、`case_04` v0.5.3 标注检查、`skill.json` 元数据与 `confirmation` 可空检查、README 备份分发警示检查。

### 7. 真实报告回归修正（2026-12-31，四条链接重分析触发）
- 以最新校验器回归 2026-12-30 四条链接报告时发现两处 Schema 可空性缺口并修正：`dimensions[].role_board_reviews[].blocker` 的 enum 已含 `null` 但 `type` 仅 `string`，改为 `["string","null"]`；`role_scores[].effective_weight` 改为 `["number","null"]`（`U` 为汇总角色不单独占权重，输出 `null`）。
- 其余差异属旧报告不符合现行契约，已在重出报告中修正：移除 `test_evidence_context` 与 `confirmation_package.advisory_disclaimer` 非 Schema 字段；`role_board_reviews[].advisory` 不再对弱权重角色误标（该字段表示"不进加权"，标 true 会被校验器/算分器排除）；`conclusion`、`recommended_owner`、`change_type` 规范到 `skill.json` 枚举值。评分矩阵/权重/硬错误规则/`grade` 策略与 `schema_version` 均未变化。

## v0.5.3（2026-12-30，shop-service-metrics-boundary）

### 店铺动态服务指标边界（用户在 4 链接跨品类盲测后拍板：仅采纳候选第 5 项）
- **排除动态服务绩效比率**：店铺响应率/客服回复率、准时发货率/发货率、聊天满意度、店铺好评率（好评百分比）、纠纷率、迟发率、品退率、退款率/退货率等，**不进 B9/B7 评分、不生成 `action_items`、不作为 P0/P1/P2 与 grade 依据**；不能因发货率高判定时效信息完整，也不能因响应率低扣分或建议"提升响应率"。
- **静态售后/物流政策照常评**：B9-1 时效承诺、B9-2 退换/保修政策、B9-3 客服入口与响应时间承诺、B9-4 运费规则，评"是否写明、是否清晰一致、能否兑现"，不评实际履约绩效；静态政策缺失仍 `P1-INFO-GAP`，关键矛盾/错误仍 `P0-TRADE-INFO`。
- **例外仅作背景**：动态比率只在与某条保修/退货/运费/时效静态政策直接相关时，作为该 action 的 `evidence`/`m2_risk.note` 背景客观引用一句，不单独建建议、不改优先级；后台/API 非页面指标仍不接收。
- **身份与社会证明保留**：店铺名称、主体、官方店/蓝标、所在地、店铺类型、粉丝数，以及店铺星级、评价数、页面已售量，仍按 B7-5/B7-1 客观记录（不做服务绩效或经营归因）。明确区分"店铺星级 4.6"（保留）与"店铺好评率 95%"（排除）。
- 落点：`skill.json` 新增 `scoring_config.shop_service_metrics_boundary` 结构化配置、`runtime_config.exclude_shop_service_metrics=true` 与 `shop_service_metrics_boundary_version`，扩充 `scope_boundary`；`prompt.md` 增 V0.5.3 变更说明、第四节"静态政策 vs 动态服务比率"、B9 子项静态口径、输出强制第 16 条、边界第 3 条与 2 个典型案例；`SKILL.md`/`README.md`/`rules/sites/us.json` 同步。

### 测试
- 契约用例由 **12 组增至 13 组**：新增 `V05-13`（动态比率差但静态政策完整→不评分/不建 action/B9 仍 scored/无 B9-P0；变体：退换政策缺失仍 P1-INFO-GAP、政策自相矛盾仍 P0-TRADE-INFO→REJECT；星级/销量/店铺身份保留）；`V05-02`/`V05-09` 的 `schema_version` 断言与测试清单同步为 v0.5.3，`test_cases/README.md` 补 V05-13 行与核对项。

### 不变项与版本说明
- **9×7 权重矩阵、板块/总分/角色分公式、N/A 归一化、P0/P1/P2 硬错误规则、grade 策略、证据门、争议保留 P0、输出字段结构均不变**；`grading_basis` 与 `hard_error_summary.grading_rule_version` 仍为 `hard_error_rules_v052`（硬错误规则版本未变）。`schema_version` 随包升至 `v0.5.3` 仅作输出契约/包版本标识。
- 模板结构、历史 `examples/` 与 `reviews/` 报告不改动（模板内 `default_selection_policy.rules_version` 示例值仍为 v0.5.2，属历史示例，下次结构变更统一刷新）。
- 盲测其余 6 项候选（第三方品牌词按位置分级、待核 P1 的 WARN 子标签、电器类目 checklist、透明激励评价降权、低分无 P0 的 mismatch 文案/强制复审、WARN 档区分度）本次**不纳入**，留待后续拍板。
- 升级前 V0.5.2 整包备份：`skill_backup/tiktok-product-review-v0.5.2-before-v0.5.3`（18 文件，可整包回滚）。

## v0.5.2（2026-12-30，hard-error-priority-grading）

### 分数与定级分离（9×7 评分矩阵与总分公式不变）
- 板块内权重、外层板块权重、板块/总分/角色分公式、N/A 归一化全部不变；YEOREO 实跑仍为 **57.75/REJECT**。
- `P0/P1/P2` 与 `grade` 改由**硬错误规则 + 证据**决定；`score_total` 仅用于同档排序、板块短板定位与跨版本趋势，不再决定优先级/档位，也不能用高分抵消 P0。
- 新增 `scoring_config.priority_rules`：P0 五类（`P0-RED-LINE`/`P0-FACT-CONFLICT`/`P0-CLAIM-UNSUPPORTED`/`P0-TRADE-INFO`/`P0-COMPLIANCE-QUALIFICATION`）、P1 五类（`P1-INFO-GAP`/`P1-COMMON-FEEDBACK`/`P1-NONCRITICAL-INCONSISTENCY`/`P1-ASSET-QUALITY`/`P1-HIGH-IMPACT-EDIT`）、P2 一类（`P2-COPY-VISUAL`），含 rule_id、示例、处置效果、证据门与人工覆盖。
- 新增 `grade_policy`：blocking P0>0=REJECT；无 P0 有 P1=WARN；P0/P1=0=PASS。原分数阈值 ≥80/60–79/<60 保留为 `score_band_reference`，与规则档不一致时置 `grade_score_band_mismatch=true`。
- 证据门：P0 必须 `evidence_verified=true`；无硬证据的疑似"与实物不符"最高 P1 并 `offline_verify`，核验属实再升级。就高不就低、一票否决、同源合并取最高。
- M1 放行硬门改为 P0/P1 清零（无人工 waived）且无未解决红线/block；`score_total≥80` 不再是硬阈值，P0/P1 清零后若 <60 仅给软预警，人工终审。

### 争议不撤销已核实 P0
- `disputed` 角色分差只影响分数采用与档位仲裁；已用硬证据核实的 P0 仲裁期间保留：`action.dispute_status=disputed_retained`、`disputed_boards.retained_p0_action_ids`、`blockers.retained_in_dispute=true`、`p0_auto_revoked_by_score_gap=false`、`score_provisional=true`。
- 仅人工仲裁 `arbitration_result=rejected/modified` 或人工 `manual_decisions` reject/降级 P0（须填 reason）可改变；被拒 P0 保留在 action_items/审计中，但不计入 `blocking_p0_count`。

### 输出、模板与测试
- 新增顶层 `grading_basis=hard_error_rules_v052` 与 `hard_error_summary`（p0/p1/p2_count、blocking_p0_count、red_line_count、key_fact_conflict_count、score_band_reference、grade_score_band_mismatch、counting_note）。
- `action_items` 新增 `priority_basis{rule_id,rule_name,hard_error,evidence_verified,matched_evidence_refs}`（新输出必填）与 `dispute_status`；`confirmation_package.summary` 增 `blocking_p0_count`、顶层增 `grading_basis`；`m1_gate` 增 `blocking_p0_open/score_reference`；`disputed_boards` 增仲裁结论/仲裁人/时间/理由字段。
- `templates/action_item.template.json`、`templates/confirmation_package.template.json` 同步；`SKILL.md`/`README.md`/`prompt.md` 升到 v0.5.2。
- 契约用例由 9 组增至 **12 组**：新增 V05-10 高分不抵硬伤、V05-11 争议保留 P0 与人工否定路径、V05-12 规则定级/证据门/条数与分层计数；V05-01/02/03/09 断言同步到 v0.5.2 与新字段。
- 旧 v0.5.1 报告的分数与 grade 可直接对比；旧报告缺 `priority_basis/dispute_status/hard_error_summary`，按新规则复核时补算，不回填伪造。

### 备份
- 升级前 V0.5.1 整包备份：`skill_backup/tiktok-product-review-v0.5.1-before-v0.5.2`（18 文件，可整包回滚）。

## v0.5.1（2026-12-30，advisory-product-info-unified-delivery）

### 链接归属统一（用户明确：只评审产品信息，不区分竞品/自有）
- `link_type=self/competitor/unknown` 降级为**纯溯源记录**，不影响评分、建议单完整度、决策包分组与通道；所有链接统一输出完整产品信息诊断。
- 新输出 `confirmation_package.package_type` 恒为 `standard`；`competitor_avoidance` 与通道 `internal_avoidance` 仅为兼容 v0.5.0 旧报告保留，新输出不再使用（`runtime_config.treat_all_links_equally=true`、`competitor_special_handling=false`）。
- 版权/商标/侵权统一由 T 角色按合规规则检查，不再设"竞品专属避坑/版权流程"。

### 建议分层与免责声明
- `confirmation_package` 新增 `layers.must_fix`（P0/P1 硬错误）与 `layers.optimize`（P2 优化项），`summary` 新增 `must_fix_count/optimize_count`；仅呈现分层，**不改变 P0/P1/P2 判定与评分**。
- 输出新增固定字段 `advisory_disclaimer`：REJECT 是页面产品信息质量/合规结论，**不等于平台下架**，是否修改或下架由人工决定，本 Skill 不执行修改。

### 长报告防截断（输出交付）
- `runtime_config` 新增 `full_report_delivery=file`、`report_file_dir=reviews/`、`chat_delivery=summary_only`、`summary_max_chars=2500`、`summary_fields`；完整 JSON 落 `reviews/{review_id}.json`，新增输出 `report_file_path`，对话只回摘要。

### 身份标注与一致性修正
- `role_board_reviews.review_type` 新增 `ai_role_review`（O/A/D 等 AI 专业评审角色）；U 模拟=`simulated`、引用真实反馈子项=`real_feedback`、T=`rule_based`。
- 去除 `m2_risk.low` 与 prompt 9.3 中"流量入口"等经营化措辞，统一为"信息呈现结构"。
- `review_role=素材评审` 明确为历史发起视角，映射到"运营初审（素材协调）"，保留枚举兼容。
- 明确站点枚举 8 个（US/GB/VN/PH/MY/SG/TH/ID）但当前仅 `rules/sites/us.json` 落地，其余走通用规则 + 类目违禁词。

### 聚焦评审、精简执行对接叙述
- prompt/SKILL/README/样例/测试中反复出现的"外部执行端字段映射、任务状态机、幂等、灰度回滚、结果回写由谁建设"等与评审规则无关的未来设计叙述予以删除或压缩；统一表述为"实际修改由人工在 TikTok 后台完成"。作者与"可被业务系统/Agent 平台读取"的部署事实保留。

### 测试与文档
- 契约用例由 8 组增至 **9 组**：V05-06 改为"归属不影响评审完整性"，新增 V05-09（分层/免责/落盘/ai_role_review）；`schema_version` 断言更新为 v0.5.1。
- `templates/confirmation_package.template.json` 补 `package_type/layers/advisory_disclaimer/must_fix_count/optimize_count`；`examples/case_04_m2_yeoreo.md` 改为统一归属口径。
- **评分逻辑、9×7 矩阵、外层权重、N/A、阻断与复审规则均未变**；YEOREO 实跑仍为 57.75/REJECT、11 条建议（P0×4/P1×6/P2×1）。
- 升级前 V0.5.0 整包备份：`skill_backup/tiktok-product-review-v0.5.0-before-v0.5.1`（18 文件，可整包回滚）。

## v0.5.0（2026-12-30，advisory-only-product-info）

### 定位收窄（用户明确边界）
- **纯分析建议版**：本 Skill 只产出分析结果、分数与建议，**不调整/不执行商品修改**。删除 `execution_contract` 输出与 `definitions.executionContract`、`templates/execution_contract.template.json`。
- **评审对象限定为商品页面的产品信息**：标题/属性/主图详情/SKU/价格优惠展示/卖点文案/成分尺码/售后运费/资质，以及页面展示的评价、QA、买家秀、评分、销量（作为信息充分性与一致性证据保留）。
- **剔除经营结果指标**：不再接收或分析 CTR、CVR、曝光、转化率、实际退货率/退款率等后台经营指标；删除 `live_snapshot.metrics`、`data_quality.market_impact_unverified`、`m2_risk.suggested_observation`、`m2_observation.metrics_before/after` 及改后指标观察/keep/rollback 效果建议。定性"信息缺失可能导致买错"的风险提示保留，但不引用或预测具体经营指标。

### 执行结构移除（甲方案）
- `action.status` 由 13 个执行/决策态精简为 5 个人工决策态：`pending_confirmation / accepted / modified / rejected / deferred`，仅记录采纳决策，不代表已执行。
- 删除执行态 `queued/executing/succeeded/failed/blocked/verified/closed/reopened`、`action.execution`、`verification`、`callback_ref`、`execution_policy.auto_accept_low_risk`、`m2_risk.gray_release`（single_variable/ab_variants/rollback_value/rollback_plan/观察指标与天数）。
- 删除入参 `erp_context`（writable_fields/field_mapping/write_channel）、`execution_policy`、`confirmed_actions`；新增只读入参 `manual_decisions`（人工决策记录，仅用于复审与统计）。
- 字段建议化：`execution_owner`→`recommended_owner`、`execution_channel`→`recommended_channel`；移除通道 `erp_field_sync` 与 `field_location.erp_field`，新增 `internal_avoidance`（竞品/我方内部避坑）；`m2_risk.gray_release` 替换为 `m2_risk.risk_note`（人工单变量/留存改前值/审核驳回处理建议，非执行指令）。
- `confirmation_package.batch_policy` 改为 `default_selection_policy`，`preselect_low_risk` 仅控制确认页默认勾选，不触发执行；`confirmed_actions_example` 改为 `manual_decisions_example`。
- 复审：`recheck_type=M2_post_execution` 改为 `M2_review_after_manual_fix`；`m2_observation`（指标对比+keep/rollback/continue_observe）改为 `info_check`（resolved/still_open/regressed/waived 的页面信息只读核对）。

### 不变项
- 9×7 板块内权重矩阵、外层板块权重、板块分/总分/角色分公式、N/A 四级与归一化、`user_coverage`、hard_reject/block_pass/disputed 阻断仲裁、US/GB 等站点包、page_audit 无 SPU 降级、self/competitor/unknown 归属、M1 P0/P1 清零门。
- 旧 `issues/optimization_suggest_top/na_items/dimensions[].items/role_scores` 等兼容字段保留。

### 工程
- `runtime_config` 新增 `advisory_only/no_write_operation/no_business_metrics/human_decision_required`，`execution_performed_by=human_or_erp_executor_outside_this_skill`；`max_tokens` 维持 16000。
- 模板由 3 个减为 2 个（action_item、confirmation_package）；契约用例升级为 `test_cases/v05_contract_cases.json`（8 组，含"无执行契约/无经营指标"边界用例）；`examples/case_04_m2_yeoreo.md` 改为纯建议口径。
- 升级前 V0.4.0 整包备份：`skill_backup/tiktok-product-review-v0.4.0-before-v0.5.0`（19 文件，可整包回滚）。
- 备注：V0.4.0 实跑 YEOREO 报告（57.75/REJECT、11 条 action）为旧 schema 历史快照，含 gray_release/execution_scope 等字段，不代表 V0.5 输出结构。

## v0.4.0（2026-12-30，role-board-action-loop）

### 角色与打分
- 角色固定为 5 类：O 运营、A 内容逻辑、T 平台官方、D 达人、U 用户（U1 冲动/U2 理性/U3 售后）；**不设素材评审、不设采购角色**。D 回归"达人传播"本位，B1/B2 主责为 O，视觉质量走素材 checklist 与 `asset_production` 执行通道。
- 打分由"板块单一锚点分 + 独立角色总分（两套权重）"改为"**角色×板块评分 → 板块内 9×7 权重矩阵加权 → 板块分 → 总分**"，角色分由同一套原始分派生，可对账（`score_breakdown`）。
- U1/U2/U3 在全部 9 板块都评分（不再有 0 权重缺评），差异体现在板块内权重与差异化检查锚点；新增每板块 `user_coverage`。

### 闭环与执行
- 建议升级为结构化 `action_items`：优先级 P0–P2、评审 owner 与执行岗位、字段定位、当前值/建议值（可直接执行）、证据、验收标准、目标用户、来源角色、M2 风险、执行通道、幂等键、状态机。
- 新增 `confirmation_package`（fix_now/test_first/need_asset_or_offline/defer 四组 + accept/modify/reject/defer）。
- 新增 `execution_contract`：人工确认后由 ERP 端 AI 运营执行；字段映射与可写范围由 `erp_context` 传入，Skill 不臆造写接口、不直接调平台、不代替确认。
- 新增 `recheck_result`：M1 复审 P0/P1 清零门；M2 执行回读 + 7 天灰度观察（keep/rollback/continue_observe）。
- 新增阻断分级：`hard_reject`（T 红线一票否决）、`block_pass`（A 关键事实矛盾，M1 阻断/M2 P0）、`disputed`（分差>2 人工仲裁）。

### 数据与站点
- 新增 `url`/`data_source=page_audit`/`link_type(self/competitor/unknown)`/`erp_context`/`execution_policy`/`confirmed_actions`/`previous_review`/`live_snapshot` 入参。
- `site_code` 增加 US、GB；新增 `rules/sites/us.json` 通用合规要点（非法律意见）。
- N/A 细分为 `mode_na/missing_data/not_applicable/unsupported_channel`，保留 `na_items` 字符串数组兼容旧前端。
- 新增 `missing_fields`、`data_quality`、`blockers`、`disputed_boards`、`score_breakdown`、`na_item_details` 出参。

### 工程
- `runtime_config.max_tokens` 4000→16000，`response_format=json_object`。
- 新增 `templates/`（action/confirmation/execution 三个 JSON 模板）、`examples/case_04_m2_yeoreo.md`、`test_cases/v04_contract_cases.json`（7 组契约用例）。
- 旧 v0.3 三档用例与 `score_total` 基线保留为历史回归，V0.4 分数需按新矩阵实跑校准，不得为凑旧分改权重。

### 兼容性
- 保留 `issues`（回填 `action_id`）、`optimization_suggest_top`、`na_items`、`dimensions[].items`、`role_scores`（8 条）等旧字段；旧 ERP 前端可忽略新增字段。
- `review_role` 枚举移除"采购核验"，旧值兼容映射为"运营初审（线下核验协调）"。

## v0.3（final-dual-weight，2026-12-30）

- 5 组 7 视角 + B1–B9 九板块双权重；M1/M2 双模式；违禁词硬拦截；M1 优惠/评价/买家秀/运费 N/A；结论四档；三档回归用例。
