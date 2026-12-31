# TikTok商品链接多角色评审 Skill V0.5.3（产品信息评审 · 只读建议版）

面向 TikTok Shop 美区/东南亚站点的多角色结构化**产品信息评审**：多角色按板块打分 → 硬错误规则定级 → 结构化建议单 → 人工决策建议包 → 只读复审。

**本 Skill 只给分析结果、分数和建议，不修改商品、不执行任何写操作、不做经营指标分析。** 实际修改由人工在 TikTok 后台完成。**M2 仅给商品链接时**，可使用内嵌只读取证模块（`scripts/capture/`，vendor 自 `tiktok-listing-capture`）在独立 Chrome/profile 中取证并生成 `skill_input.json`，取证完成后进入离线评审阶段；两阶段均不写商品。

**同一套规则，两处可用**：业务系统读 `skill.json` + `prompt.md`；WorkBuddy / Claude 等 Agent Skills 平台读 `SKILL.md` 入口并按需加载 `prompt.md`。规则正文只有 `prompt.md` 一份，数值型规则（权重矩阵、规则号清单、阈值、枚举）与 Input/Output Schema 的唯一真相源是 `skill.json`（`scoring_config` / `input_schema` / `output_schema` / `runtime_config`）；`SKILL.md` 与本 README 仅为入口与说明，冲突时以 `skill.json` 与 `prompt.md` 为准，不重复维护数值矩阵。

## 评审对象与边界

- **评审范围 = 商品页面的产品信息**：标题、属性、主图/详情、SKU 规格版本、价格优惠展示、卖点文案、成分尺码、售后政策/运费时效、资质。
- **页面反馈信息保留**：评价、QA、买家秀、评分、页面展示销量等，作为判断"产品信息是否充分、与实物是否一致"的证据（如差评集中反馈透色/尺码/胸垫）；只做定性归纳，不做转化归因。
- **不做经营结果分析**：不接收、不计算 CTR、CVR、曝光、转化率、实际退货率/退款率等后台经营指标，不做改后指标观察、效果对比或 keep/rollback 建议。
- **店铺动态服务指标不评（V0.5.3）**：响应率/发货率/聊天满意度/店铺好评率/纠纷率等动态服务绩效比率不进 B9/B7 评分、不生成建议、不定级；B9 只评时效/退换保修/客服入口与响应承诺/运费等静态政策，缺失或矛盾照常 P1/P0；仅在与保修/退货/运费直接相关时作背景。店铺名称/主体/官方标识/粉丝/星级/评价数/已售量仍作身份与社会证明记录。
- **链接归属不影响评审（V0.5.1）**：`self/competitor/unknown` 仅作溯源记录，所有链接统一输出完整诊断、建议单与 `standard` 决策包；不再有"竞品只出避坑"的特殊分支。版权/侵权由 T 角色统一合规检查。
- **不执行修改**：无写接口、无执行契约、无灰度/回滚、无执行状态机；`action.status` 仅记录人工决策（采纳/改后采纳/拒绝/暂缓），不代表商品已改。
- **只读两阶段（内嵌取证）**：仅 M2 且只给 URL、无现成证据包时启用 `scripts/capture/`；只允许导航、滚动、展开只读控件、截图、下载图片与读取响应，使用独立 profile；评审阶段只读证据与 `skill_input.json`，不联网、不写操作。

## 内嵌 M2 只读取证模块（vendor 自 tiktok-listing-capture）

- **定位**：`tiktok-listing-capture` 仍是独立的上游技能，可服务批量采集、运营优化、竞品素材等场景；本 Skill 仅把 M2 所需的 7 个取证脚本以 vendor 方式固定复制到 `scripts/capture/`，让评审技能在"只有链接"时自闭环。
- **目录**：`scripts/capture/` 含 `collector.py`、`pipeline.py`、`download_images.py`、`build_skill_input.py`、`field_audit.py`、`make_ocr_sheets.py`、`make_summary.py` 与 `VENDOR.json`（上游来源、快照日期、每个脚本 sha256）。
- **单一源码与同步**：`tiktok-listing-capture/scripts/` 是唯一源码，`scripts/capture/` 只做单向 vendor；上游更新后重新复制 7 个脚本并更新 `VENDOR.json`。`scripts/lint_skill.py` 会校验本地哈希与 `VENDOR.json` 一致，并在上游技能存在时比对上游脚本，发现漂移直接报错。
- **入口**：M2 仅给链接且无 `evidence/.../skill_input.json` 时，按 `SKILL.md` 的"M2 取证入口"执行 `scripts/capture/pipeline.py attach "<url>" --mode M2 --root "<workspace>"` → `make_ocr_sheets.py` 视觉判读回填 `media_list[].ocr_text` → `scripts/validate_input.py --evidence-dir --strict`。已有证据包时直接评审不重采。
- **取证完整性规则 R-CAP-01/02**：图片下载自动重试 4 次、失败必须在 `images/index.json` 记录 `error`；截图必须有首屏 `S01`、视口无位移时自动输出内层滚动 `I*.jpg`，并始终尝试 `full_page.jpg`；`manifest.screenshots` 记录全部截图。`validate_input.py` 对截图/下载失败给出告警，`--strict` 升级为错误；详细验收口径见 `references/m2_capture_workflow.md` 5.1。
- **依赖与降级**：内嵌取证需要 Python 3.10+、`playwright`、`Pillow`、本机 Chrome 与可用网络出口；M1/结构化评审不需要浏览器。缺环境或遇到 PoW 挑战页时停止，改由外部采集后传入证据包。
- **详细文档**：`references/m2_capture_workflow.md`（流程、OCR 回填、重跑禁忌、故障排查）、`references/capture_data_contract.md`（字段来源与缺失项口径，vendor 快照）与 `references/review_rules_guide.md`（评审执行说明：模式判定、取证完整性、OCR 回填、输出校验、只读边界、验收清单）。

## V0.5.3 要点：店铺动态服务指标边界（评分与定级规则不变）

- **不评动态服务绩效比率**：店铺响应率/客服回复率、准时发货率/发货率、聊天满意度、店铺好评率（好评百分比）、纠纷率、迟发率、退款/退货率等，不进 B9/B7 评分、不生成 `action_items`、不作为 P0/P1/P2 与 grade 依据；不能因发货率高就判时效信息完整，也不能因响应率低就建议"提升响应率"。
- **静态售后/物流政策照常评**：B9-1 时效承诺、B9-2 退换/保修政策、B9-3 客服入口与响应时间承诺、B9-4 运费规则，评"有没有写、是否清晰一致、能否兑现"；缺失可 `P1-INFO-GAP`，关键矛盾/错误可 `P0-TRADE-INFO`。
- **例外仅作背景**：动态比率只在与某条保修/退货/运费/时效政策直接相关时，作为该 action 的背景证据引用一句，不单独建建议、不改优先级。
- **身份与社会证明保留**：店铺名称、主体、官方蓝标、所在地、店铺类型、粉丝数，以及店铺星级、评价数、页面已售量，仍按 B7-5/B7-1 客观记录；"店铺星级 4.6"保留，"店铺好评率 95%"排除。
- **不变项**：9×7 权重与总分/角色分公式、P0/P1/P2 硬错误规则与 grade 策略（`grading_basis=hard_error_rules_v052`）、输出字段结构均不变；`schema_version` 随包升至 v0.5.3 仅作契约版本标识。契约用例由 12 组增至 **13 组**（新增 V05-13）。

## V0.5.2 要点：分数与定级分离 + 争议不撤 P0

- **评分矩阵不变，定级改规则**：9×7 板块内权重、外层板块权重、总分/角色分公式、N/A 归一化全部不变（YEOREO 仍为 **57.75**）。但 `P0/P1/P2` 与 `grade` 不再由分数高低决定，改由**硬错误规则 + 证据**判定；`score_total` 只用于同档排序、板块短板定位和跨版本趋势。
- **硬错误定级（就高、一票否决、证据门）**：
  - **P0**：`P0-RED-LINE` 红线违禁/严重违规、`P0-FACT-CONFLICT` 关键事实矛盾（领型/衣长/成分/版型/图案/SKU 版本等，有硬证据）、`P0-CLAIM-UNSUPPORTED` 无依据绝对化/功效宣称、`P0-TRADE-INFO` 关键交易履约信息错误、`P0-COMPLIANCE-QUALIFICATION` 严重合规资质缺失。
  - **P1**：`P1-INFO-GAP` 重要信息缺失、`P1-COMMON-FEEDBACK` 共性评价反馈、`P1-NONCRITICAL-INCONSISTENCY` 非关键不一致/截断、`P1-ASSET-QUALITY` 素材不足、`P1-HIGH-IMPACT-EDIT` 高影响修改。
  - **P2**：`P2-COPY-VISUAL` 表达/排版/SEO/丰富度优化。
  - P0 必须 `evidence_verified=true`；只有怀疑、无页面硬证据的"与实物不符"最高 P1 并转 `offline_verify`。每条建议新增 `priority_basis`（规则号/是否硬错误/证据是否核实/证据引用）。
- **grade 硬错误优先**：存在未被人工驳回/仲裁否定的 P0 → **REJECT**（M1 阻断、M2 需整改，**REJECT≠平台下架**）；无 P0 有 P1 → **WARN**（M1 P1 未清零仍不可上架）；P0/P1 均为 0 → **PASS**。分数带（≥80/60–79/<60）仅作 `score_band_reference`，与规则档不一致时置 `grade_score_band_mismatch=true`；高分不能抵消 P0。
- **争议不撤销已核实 P0**：角色分差 `disputed` 只影响分数采用与档位仲裁；有硬证据的 P0 在仲裁期间保留（`dispute_status=disputed_retained`、`disputed_boards.retained_p0_action_ids`、`p0_auto_revoked_by_score_gap=false`）。只有人工仲裁认定证据不成立（rejected/modified）或人工 reject/降级 P0（须填 reason）才能改变。
- **M1 放行硬门**：P0/P1 清零（无人工 waived）且无未解决红线/block；`score_total≥80` 不再是硬阈值，分数<60 仅作软预警，最终由人工终审。
- 输出新增 `grading_basis=hard_error_rules_v052` 与 `hard_error_summary`（p0/p1/p2_count、blocking_p0_count、red_line/key_fact_conflict 计数、score_band_reference、mismatch）。

## V0.5.1 要点

- **建议分层**：决策包 `layers.must_fix`（P0/P1 硬错误）与 `layers.optimize`（P2 优化项），`summary.must_fix_count/optimize_count`；摘要先讲硬错误。
- **固定免责声明**：输出 `advisory_disclaimer`——REJECT 是页面信息质量/合规结论，**不等于平台下架**，是否修改或下架由人工决定。
- **长报告防截断**：完整 JSON 落 `reviews/{review_id}.json`，对话只回摘要（默认≤2500 字）。
- **身份标注补全**：O/A/D 等 AI 专业角色为 `ai_role_review`；U 模拟为 `simulated`、引用真实反馈为 `real_feedback`；T 为 `rule_based`。
- **一致性修正**：去除"流量入口"等经营化措辞；`素材评审` 映射到运营初审（素材协调）；明确当前仅 US 有本地规则包。

## V0.5 要点

- **5 类角色**：O 运营、A 内容逻辑、T 平台官方、D 达人、U 用户（U1 冲动 / U2 理性 / U3 售后）。不设素材评审、不设采购角色；D 是达人不是设计师，B1/B2 主责为 O。
- **角色×板块打分**：7 个角色对 B1–B9 每个板块评分，板块分由 `board_role_weights`（每行合计 100）加权；外层板块权重以 `skill.json` 的 `scoring_config.board_weights` 为准（合计 100）。U1/U2/U3 全板块参与。
- **双模式**：M1 预上架（复审 P0/P1 清零才放行）；M2 已上架信息诊断（信息层面风险分级 + 建议单，是否修改由人工决定，不做指标观察）。
- **建议产物**：`action_items`、`confirmation_package`、`recheck_result`（M1 清零门 / M2 只读信息核对 `info_check`）。
- **阻断分级**：T 红线 `hard_reject` 一票否决；A 关键事实矛盾 `block_pass`；角色分差过大 `disputed` 人工仲裁（V0.5.2 起不撤 P0）。
- **用户覆盖**：每板块输出 `user_coverage`，每条建议单标 `target_user`；M2 用真实评价/QA 文本校准模拟用户视角。
- **数据降级**：仅 URL 时 `page_audit`，无 SPU 则 B8 降级为页面内一致性；`link_type` 仅记录。
- **站点**：枚举 US/GB/VN/PH/MY/SG/TH/ID；当前仅 `rules/sites/us.json` 为本地合规要点（非法律意见），其余站点走通用规则 + 类目违禁词。

## 目录结构

```
tiktok-product-review/
├── SKILL.md          入口：frontmatter + 流程 + 权重速查（Agent 平台加载）
├── skill.json        Schema、9×7 权重矩阵、priority_rules/grade_policy、阻断/风险/决策状态/复审/交付规则（机器读取）
├── prompt.md         规则正文：角色锚点、打分、硬错误定级、N/A、建议单、决策包、只读复审、输出交付
├── README.md
├── CHANGELOG.md
├── templates/        action_item / confirmation_package 模板（含 priority_basis、blocking_p0_count；执行契约模板已移除）
├── rules/sites/      us.json 站点规则包（其余站点暂走通用规则）
├── examples/         case_01~03（v0.3 历史样例，禁止模仿输出格式）+ case_04 M2 美区 YEOREO 真实样例（v0.5.3 口径）
├── test_cases/       v0.3 三档用例（历史基线）+ v05_contract_cases.json（13 组契约测试）+ fixtures/（回归夹具）
├── scripts/          确定性工程脚本：validate_input.py（输入校验）/ validate_report.py（报告校验）/ score_calc.py（分数复算）/ lint_skill.py（规则与 vendor 自检）/ run_regression.py（自动化回归 runner）
│   └── capture/      内嵌 M2 只读取证模块：7 个脚本（vendor 自 tiktok-listing-capture）+ VENDOR.json 哈希清单
└── references/       m2_capture_workflow.md（M2 取证流程）/ capture_data_contract.md（取证数据契约快照）/ review_rules_guide.md（评审执行说明与验收清单）
```

## 入参（关键字段）

| 参数 | 必填 | 说明 |
|---|---|---|
| `site_code` | 是 | US/GB/VN/PH/MY/SG/TH/ID（当前仅 US 有本地规则包） |
| `review_mode` | 是 | M1=上架前预评审（预上架草稿/上架表单）；M2=已上架信息诊断（线上 PDP 链接默认）。判定顺序：上游/调用方传入值（如 `tiktok-listing-capture` 的 `skill_input.json`）优先 > 仅线上链接且未说明时 M2 > 预上架场景 M1；无法判断先询问用户，不得默认 M1 |
| `url` 与 `listing_data` | 至少一个 | 仅 URL 且无证据包时，M2 由内嵌 `scripts/capture/` 取证（或外部 `tiktok-listing-capture` 证据包）填入结构化数据并生成 `skill_input.json` |
| `data_source` | 否 | structured / page_audit（内嵌或外部取证）/ mixed |
| `link_type` | 否 | self / competitor / unknown，**仅溯源记录，不影响评审**（默认 unknown） |
| `product_spu_info` / `media_list` / `category_info` | 否（视数据） | SPU 基准、素材、类目与违禁词；缺失走 missing_data 降级 |
| `manual_decisions` | 否 | **只读**人工决策记录（accept/modify/reject/defer + edited_value/reason），供复审与统计；reject/降级 P0 须填 reason，不触发执行 |
| `previous_review` | 否 | 上一版 action_items，用于 M1/M2 只读复审 |
| `live_snapshot` | 否 | M2 页面可见信息：价格/销量/评分/评价/QA/买家秀/库存/券；**不含 CTR/CVR/退货率等经营指标** |
| `review_role` | 否 | 运营初审/素材评审/合规评审/终审；"素材评审"映射为运营初审（素材协调），旧值"采购核验"兼容映射 |

> V0.4 的 `erp_context`、`execution_policy`、`confirmed_actions` 已移除：本 Skill 不做字段映射、不自动执行；人工决策统一用只读的 `manual_decisions`。

## 出参（关键字段）

`schema_version`(v0.5.3) · `review_id` · `review_summary` · `advisory_disclaimer` · `report_file_path` · `grading_basis` · `hard_error_summary` · `grade` · `conclusion` · `score_total` · `mode` · `link_type` · `data_quality` ·
`role_scores`(8 条) · `dimensions`(9 条，含 `role_board_reviews`/`user_coverage`) ·
`blockers`(含 retained_in_dispute) · `disputed_boards`(含 retained_p0_action_ids/arbitration_result) · `issues`(带 `action_id`) ·
`action_items`(含 `priority_basis`/`dispute_status`) · `confirmation_package`(含 `layers`/`blocking_p0_count`) · `recheck_result` ·
`score_breakdown` · `optimization_suggest_top` · `forbidden_check_result` ·
`na_items`(兼容) · `na_item_details` · `missing_fields`

> V0.5 起**不再输出** `execution_contract`。

## 打分公式与定级分离

板块内角色加权：

\[
s_b=\frac{\sum_r w_{b,r}\,score_{b,r}}{\sum_r w_{b,r}},\qquad
score\_total=\sum_b W_b\frac{s_b}{10}
\]

角色分由各板块评分按 `W_b × w_{b,r}` 加权派生；整块 N/A 时板块权重归一化。详见 `skill.json` 与 `prompt.md` 第五节。

**分数只用于排序/短板/趋势；P0/P1/P2 与 grade 由硬错误规则决定：**

| 规则 grade | 条件（blocking P0 = 未被人工驳回/仲裁否定的 P0） |
|---|---|
| REJECT | blocking_p0_count>0（红线/关键事实矛盾/无依据宣称/关键交易错误/严重合规） |
| WARN | 无 P0 但有 P1 |
| PASS | P0=0 且 P1=0（仅 P2 或无建议）；M1 分数<60 时给软预警 |

分数带 ≥80/60–79/<60 仅作 `score_band_reference`；规则档与分数带不一致时以规则为准并标记 `grade_score_band_mismatch`。

## 人工决策与落地（Skill 不执行）

```
评审打分 → 硬错误规则定级 → 生成 action_items + confirmation_package（must_fix / optimize 分层）
        → 人工在确认页决策(accept/modify/reject/defer)，经 manual_decisions 只读回传
        → 人工在 TikTok 后台修改
        → 修改后重新提供页面数据 → recheck_result 只读信息核对
M1：P0/P1 清零复审通过才上架（分数仅参考）；M2：仅核对页面信息是否改对，不做指标观察/效果回滚
```

Skill **不调用平台写接口、不代替人工确认、不执行灰度或回滚**；实际修改由人工在 TikTok 后台完成。

## 输出交付（防截断）

- 完整 JSON 写入 `reviews/{review_id}.json`（`runtime_config.full_report_delivery=file`），`report_file_path` 回传。
- 评审前必须执行 `python scripts/validate_input.py <evidence_dir>/skill_input.json --evidence-dir <evidence_dir> --strict`（正式评审建议；返回码 0 才进入评审）；写盘后必须执行 `python scripts/validate_report.py reviews/{review_id}.json`（返回码 0 才可交付）；分数疑义用 `python scripts/score_calc.py reviews/{review_id}.json` 复算（`--write` 写回分值）；维护技能时执行 `python scripts/lint_skill.py`（含 vendor 哈希/漂移检查）；发布前执行 `python scripts/run_regression.py`（25 项自包含回归，返回码 0 才可发布）。**未通过校验的报告不得作为正式输出**。
- 对话/前端摘要 `chat_delivery=summary_only`（默认 ≤2500 字）：总分/档位/分数参考带与不一致标记、结论、`advisory_disclaimer`、`hard_error_summary` 与阻断/P0/P1、Top P2、报告路径。

## 与 V0.5.1 的迁移（V0.5.2）

| 变化 | 处理 |
|---|---|
| `grade` 原由分数阈值（≥80/60–79）决定 | 改为硬错误规则优先；分数阈值保留为 `score_band_reference`，不一致置 `grade_score_band_mismatch` |
| `priority` 原按严重度简述判定 | 改为 `priority_rules` 规则号 + 证据门；每条新增 `priority_basis`、`dispute_status` |
| disputed 分差可能影响 P0 去留 | 已核实 P0 争议期间保留（`retained_p0_action_ids`/`disputed_retained`），仅人工仲裁或人工 reject/降级可改 |
| M1 放行要求 `score_total≥80` | 改为 P0/P1 清零硬门；分数<60 仅软预警，人工终审 |
| 新增输出 | `grading_basis`、`hard_error_summary`；`confirmation_package.summary.blocking_p0_count`；`m1_gate.blocking_p0_open/score_reference` |
| 评分矩阵/权重/公式/N/A/复审 | **不变**；YEOREO 分数仍 57.75，历史报告分数可直接对比 |

## 与 V0.4 的迁移映射

| V0.4 字段/概念 | V0.5/V0.5.1/V0.5.2 处理 |
|---|---|
| `execution_contract`、`definitions.executionContract`、`templates/execution_contract.template.json` | **删除**（纯建议版不产出执行契约） |
| 执行态 queued/executing/succeeded/failed/blocked/verified/closed/reopened | **删除**；`action.status` 仅保留 pending_confirmation/accepted/modified/rejected/deferred |
| `execution_owner` / `execution_channel` | 更名 `recommended_owner` / `recommended_channel`（仅建议岗位/方式） |
| `recommended_channel=erp_field_sync`、`field_location.erp_field` | 移除（不提供自动同步通道）；`internal_avoidance` 为 v0.5.0 历史值，v0.5.1 起不再按归属强制使用 |
| `m2_risk.gray_release`（single_variable/ab_variants/rollback_value/rollback_plan） | 替换为 `m2_risk.risk_note`（人工操作建议，无回滚指令/指标阈值） |
| `erp_context` / `execution_policy` / `confirmed_actions` | 删除；人工决策改为只读入参 `manual_decisions` |
| `recheck_type=M2_post_execution`、`m2_observation`（metrics_before/after、keep/rollback） | 改为 `M2_review_after_manual_fix` + `info_check`（仅信息核对，无指标对比） |
| `live_snapshot.metrics{exposure,ctr,cvr,return_rate}`、`data_quality.market_impact_unverified` | 删除（经营指标不在评审范围）；评价/QA/买家秀/评分/销量保留 |
| `callback_ref`、`execution.verification`、`auto_accept_low_risk` | 删除；`default_selection_policy.preselect_low_risk` 仅控制默认勾选 |
| `link_type=competitor` 特殊分支、`package_type=competitor_avoidance` | v0.5.1 起归属不影响评审，新输出恒 `standard`；旧枚举仅兼容 |
| `review_type` 仅 simulated/rule_based/real_feedback | v0.5.1 新增 `ai_role_review`（O/A/D 等 AI 专业角色） |

## 与 V0.3 的兼容

- 保留 `issues`、`optimization_suggest_top`、`na_items`、`dimensions[].items`、`role_scores` 等旧字段，旧前端可忽略新增字段。
- V0.3 三档用例的 `score_total` 是旧"两套权重"口径，**仅作历史基线**；需按新矩阵实跑校准并回填，不得为凑旧分改权重。
- 旧 `review_role=采购核验` 自动映射为"运营初审（线下核验协调）"；`素材评审` 映射为"运营初审（素材协调）"。
- 备份：V0.5.2 整包在原始项目目录 `skill_backup/tiktok-product-review-v0.5.2-before-v0.5.3`；V0.5.1 整包在 `skill_backup/tiktok-product-review-v0.5.1-before-v0.5.2`；更早 V0.5.0/V0.4.0/V0.3 备份同目录。**备份目录不随本 Skill 安装包分发，当前安装环境可能不存在，仅作来源说明。**

## 限制

- 只评审页面产品信息；不分析 CTR/CVR/退货率等经营结果，不做销量/转化/退货归因与改后效果预测；不校验库存周转、财务利润、物流时效真实达成，不做真实下单/资金/履约。店铺响应率/发货率/聊天满意度/店铺好评率等动态服务绩效比率不评分、不建建议（B9 静态售后/物流政策除外，仅可作背景）。
- 违禁词以 `category_info.forbidden_words` 与站点规则包为准，不自行加码；T/U 为规则比对与模拟视角，不伪造平台判定或真实评价。
- 链接归属不影响评审；版权/商标等合规问题由 T 统一检查，不提供侵权素材复制方案。
- 站点规则包当前仅 US 落地；GB 与东南亚 6 站暂按通用规则执行，后续按需补包。
- 硬错误定级依赖页面证据质量；仅 URL 抓取/无 SPU 时，涉及实物一致性的疑似项可能只能定 P1 + `offline_verify`，需人工或线下核验后再升级。
- 内嵌 M2 取证依赖本机 Chrome/playwright/Pillow 与可用网络出口；取证脚本是 `tiktok-listing-capture` 的 vendor 快照，上游页面适配更新后需按 `scripts/capture/VENDOR.json` 同步，否则 `lint_skill.py` 报漂移；OCR 文本必须由模型视觉判读回填，脚本只生成拼图不自动识别文字。
