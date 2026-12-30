# Changelog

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
