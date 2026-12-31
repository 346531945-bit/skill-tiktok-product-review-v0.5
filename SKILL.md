---
name: tiktok-product-review
version: v0.5.3
description: "TikTok Shop商品链接产品信息多角色评审（只读建议版）。当用户提交商品链接、上架表单、主图详情图素材，或要求评审链接产品信息、判断能否上架、找问题、出修改建议单时使用。5类角色(O运营/A内容逻辑/T平台官方/D达人/U用户=U1冲动+U2理性+U3售后)按9板块B1-B9板块内权重分别打分，支持M1预上架复审清零建议与M2已上架信息诊断。V0.5.2起分数与定级分离：9×7评分矩阵不变、总分仅用于排序/短板/趋势，P0/P1/P2与grade按硬错误规则+证据判定(红线/关键事实矛盾/无依据宣称/关键交易错误/严重合规=P0，一票否决、就高、证据门)，已核实P0不因角色分差争议被撤销。只输出分析、分数、action_items建议单、confirmation_package人工决策包、recheck_result只读复审；不调用写接口、不修改商品、不执行灰度回滚，也不分析CTR/CVR/退货率等经营指标；V0.5.3起店铺响应率/发货率/聊天满意度/店铺好评率等动态服务绩效比率不进B9/B7评分、不建建议（时效/退换保修/客服入口/运费等静态政策照常评），店铺名称/主体/官方标识/粉丝/星级/评价数/已售量仍作身份与社会证明记录。链接归属不影响评审，所有链接统一完整诊断；完整报告落文件、对话只回摘要。M2 仅给商品链接时可使用内嵌只读取证模块（scripts/capture，vendor 自 tiktok-listing-capture）获取 SSR JSON、图片与 OCR 证据并生成 skill_input.json，再进入评审；取证为只读，评审阶段不联网、不写操作、不修改商品。"
metadata:
  tags: ["tiktok", "tiktok-shop", "product-review", "multi-role", "action-items", "advisory-only", "read-only", "product-info", "hard-error-grading"]
  requires: {}
---

# TikTok商品链接多角色评审 V0.5.3（产品信息 · 只读建议版）

对 TikTok Shop 商品页面的**产品信息**做多角色、多板块评审，产出**可派单、可人工决策、可只读复审**的结构化结果。

> 完整规则见同目录 `prompt.md`；入参出参 Schema、权重矩阵、规则号与状态枚举的唯一真相源是 `skill.json`。
> 本文件是入口与指针，只负责流程导航，不重复定义数值规则；当本文件、`README.md` 与 `prompt.md` / `skill.json` 表述冲突时，以 `skill.json`（机器契约）与 `prompt.md`（规则正文）为准。
>
> **能力边界（两阶段只读）**：本 Skill 是只读评审顾问，**只给分析、分数和建议，不修改商品**。**取证阶段**（仅 M2 仅给链接时）可使用内嵌只读模块 `scripts/capture/`（vendor 自 `tiktok-listing-capture`）在独立 Chrome/profile 中执行页面导航、滚动、展开只读控件、截图与图片下载；**评审阶段**只基于证据包与 `skill_input.json`，不联网、不调用任何写接口、不执行灰度/回滚、不推进执行状态；两阶段均不分析 CTR/CVR/曝光/转化率/实际退货率等后台经营指标。评价/QA/买家秀/评分/销量作为页面反馈信息保留，用于判断产品信息是否充分、与实物是否一致。
>
> **V0.5.3 服务指标边界**：店铺响应率/发货率/聊天满意度/店铺好评率/纠纷率等**动态服务绩效比率不进 B9/B7、不建 action、不定级**；B9 只评时效承诺、退换/保修政策、客服入口与响应时间承诺、运费等**静态政策**（缺失/矛盾照常 P1/P0），动态比率仅在与保修/退货/运费直接相关时作背景。店铺名称/主体/官方标识/粉丝数/店铺星级/评价数/已售量仍作身份与社会证明记录。
>
> **V0.5.2 定级口径**：评分矩阵与总分公式不变；**P0/P1/P2 与 grade 由硬错误规则+证据决定，总分仅用于排序/短板/趋势**；角色分差争议不撤销已核实 P0。

## 何时使用

- 给出商品链接 / 上架表单 / 主图详情素材，要求评审产品信息、判断能否上架、找问题、出修改建议单
- 上架前打磨（M1），或已上架信息诊断并准备让运营/人工修改（M2）
- 人工对建议单做出采纳/改后采纳/拒绝/暂缓决策后，做只读复审；或对修改后的页面重新评分核对

## 第一步：判模式与数据来源

**模式判定顺序（不得跳过）**：

1. 上游证据包或调用方已给出 `review_mode`（如 `tiktok-listing-capture` 输出的 `skill_input.json`）→ 原样使用，不自行改写。
2. 仅给出线上商品链接（`shop.tiktok.com/.../pdp/...`）且未说明模式 → 按 **M2**（线上链接默认）。
3. 明确为预上架草稿、上架表单或要求上架前打磨 → 按 **M1**。
4. 仍无法判断 → 只问用户一次 `review_mode`；仍无法确认时按 M2 并在摘要注明假设，不得默认 M1 把评价/优惠/运费判为 `mode_na`。

| 模式 | 场景 | 目标 |
|---|---|---|
| **M1** | 上架前预评审（预上架草稿/上架表单） | 打磨稳定、减少上架后修改；P0/P1 清零复审通过才上架（分数仅参考，<60 软预警） |
| **M2** | 已上架诊断（线上 PDP 链接默认） | 只指出明确的信息错误/缺失/不一致；信息层面风险分级，供人工决策，不做经营指标观察 |

- 只有 URL：`data_source=page_audit`，由内嵌取证模块 `scripts/capture/`（见下）或上游 `tiktok-listing-capture` 证据包填 `listing_data/media_list`；无 SPU 时 B8 降级为"页面内一致性"，不阻塞、不编造。
- `link_type=self/competitor/unknown` **仅作溯源记录，不影响评分、建议与决策包**：所有链接都输出完整诊断，`package_type` 恒为 `standard`；`internal_avoidance`/`competitor_avoidance` 仅为旧版兼容，新输出不用。
- 评价/QA/买家秀/评分/销量属于页面反馈信息，可作为证据；CTR/CVR/退货率等后台经营指标不在本 Skill 范围。

### M2 取证入口（内嵌只读模块，vendor 自 tiktok-listing-capture）

仅在 M2 且用户只给商品链接、没有现成证据包时启用；若已有 `evidence/.../skill_input.json`（上游产出或本模块历史产出），直接进入评审，不重复抓取。

1. **环境**：Python 3.10+、`playwright`、`Pillow`、本机 Chrome；缺失执行 `python -m pip install playwright pillow`。M1/结构化评审不依赖浏览器。
2. **会话**：Agent 启动独立 profile 的 Chrome（`--remote-debugging-port=9222 --user-data-dir="<workspace>/.workbuddy/collector-profile"`），请用户完成一次 PoW/登录并确认详情页正常；或 `python "<skill>/scripts/capture/collector.py" --root "<workspace>" init` 人工建会话。调试窗口不要留其他标签页（`attach` 作用于第一个页签）。
3. **一键取证**：`python "<skill>/scripts/capture/pipeline.py" attach "<url>" --mode M2 --root "<workspace>"`（或 `collect`）。产出 `<workspace>/evidence/TT_US_M2_<pid>_<timestamp>/`，含 `dom.html`、`scripts/embedded___MODERN_ROUTER_DATA__.json`、`images/`、`field_audit.html`、`summary.html`、`skill_input.json`（附 `_provenance`）。
4. **补齐图内文字（强制）**：`python "<skill>/scripts/capture/make_ocr_sheets.py" "<evidence_dir>"`（SKU 色图/买家秀加 `--category "SKU 颜色图,买家秀"`），逐张视觉判读后把原文回填 `skill_input.json` 的 `media_list[].ocr_text` 并记录 `ocr_source`；**回填后不要重跑 `pipeline.py`/`build_skill_input.py`**（会把 `ocr_text` 重置为 `null`）。
5. **输入校验（取证完整性）**：`python "<skill>/scripts/validate_input.py" "<evidence_dir>/skill_input.json" --evidence-dir "<evidence_dir>" --strict`（正式评审推荐 `--strict`，把 OCR 未回填/图片下载失败/截图不完整升级为错误）；返回码 0 后才进入第二步评审；`data_source=page_audit`、`review_mode` 沿用 `skill_input.json` 的 M2。完整性规则 R-CAP-01（图片 4 次重试/失败记录）、R-CAP-02（S01 + 内层滚动 I*.jpg + full_page.jpg）见 `references/m2_capture_workflow.md` 5.1。
6. **失败/降级**：PoW 挑战页（`manifest.challenge_page=true`）不得作为数据源；无 Chrome/网络不可用或页面未通过验证时停止取证，改为外部采集后传入证据包。
7. 详细步骤、重跑禁忌、输出清单与故障排查见 `references/m2_capture_workflow.md`；字段来源与缺失项口径见 `references/capture_data_contract.md`；工程加固与取证完整性规则速查、验收清单见 `references/review_rules_guide.md`。

## 第二步：5 类角色 × 9 板块打分

角色：**O 运营、A 内容逻辑、T 平台官方、D 达人、U 用户（U1 冲动 / U2 理性 / U3 售后）**。不设素材评审、不设采购角色；D 是达人不是设计师，B1/B2 主责为 O。

**权重矩阵以 `skill.json` 为唯一真相源**：外层板块权重见 `scoring_config.board_weights`（B1–B9 合计 100），板块内角色权重见 `scoring_config.board_role_weights`（每行 7 个角色合计 100、owner 为行内主责角色），板块分/总分/角色分公式见 `board_score_formula`、`total_formula`、`role_score_formula`。本文件不复制数值矩阵，避免与机器契约漂移。

U1/U2/U3 在全部 9 板块都评分，差异在权重与检查锚点（见 `prompt.md` 3.2）。`role_scores` 固定输出 8 条（O/A/T/D/U1/U2/U3/U，U=三用户均值）。

## 第三步：阻断、仲裁与"争议不撤 P0"

- **hard_reject**：T 命中违禁词/严重违规 → 无条件 REJECT，不可降级，生成 `P0-RED-LINE`。
- **block_pass**：A 认定关键事实矛盾（领型/衣长/成分/版型/尺码/SKU 版本等）且有页面硬证据 → M1 阻断上架，M2 出 `P0-FACT-CONFLICT`；无凭证的"与实物不符"转 `offline_verify`（最高 P1），不臆断升 P0。
- **disputed**：owner 与权重≥15% 会签角色分差>2，或出现 ≤4 对 ≥7 → 标争议、`score_provisional=true`，人工终审前不得 PASS。
  - **分差只影响分数采用与档位仲裁，不撤销已核实 P0**：关联 P0 标 `dispute_status=disputed_retained`，进 `disputed_boards.retained_p0_action_ids`，`p0_auto_revoked_by_score_gap=false`，blocking P0 计数与 REJECT 保持。
  - 仅人工仲裁认定证据不成立（`arbitration_result=rejected/modified`）或人工 reject/降级 P0（须填 reason）才能改变，并留痕。

## 第四步：硬错误定级 + 建议单与决策包

每条问题一张 `action_items`（多角色同源合并，记 `source_roles`）。**V0.5.2 优先级按硬错误规则判定，与总分脱钩**，每条必填：

- `priority`（P0/P1/P2）与 `priority_basis{rule_id,rule_name,hard_error,evidence_verified,matched_evidence_refs}`；
- `dispute_status`（none/disputed_retained/arbitrated_*）。

**P0（一票否决、就高、必须证据核实）**：`P0-RED-LINE` 红线 / `P0-FACT-CONFLICT` 关键事实矛盾 / `P0-CLAIM-UNSUPPORTED` 无依据绝对化或功效宣称 / `P0-TRADE-INFO` 关键交易履约信息错误 / `P0-COMPLIANCE-QUALIFICATION` 严重合规资质。
**P1**：`P1-INFO-GAP` 重要信息缺失 / `P1-COMMON-FEEDBACK` 共性评价反馈 / `P1-NONCRITICAL-INCONSISTENCY` 非关键不一致或截断 / `P1-ASSET-QUALITY` 素材不足 / `P1-HIGH-IMPACT-EDIT` 高影响修改。
**P2**：`P2-COPY-VISUAL` 表达与丰富度优化。

> 证据门：P0 必须 `evidence_verified=true`；只有怀疑无硬证据的"与实物不符"最高 P1 并 `offline_verify`。

建议单其余字段：`action_id`、`review_owner_role`、`recommended_owner`、`field_location`、`current_value`/`suggested_value`（可直接粘贴）、`change_type`、`recommended_channel`、`m2_risk`(low/medium/high + `risk_note`)、`target_user`、`acceptance_criteria`、`evidence`、`status`、`idempotency_key`。

`confirmation_package` 两种视角：
- 按必要性分层 `layers`：**must_fix = P0/P1**，**optimize = P2**；`summary` 给 `must_fix_count/optimize_count/blocking_p0_count`。
- 按处理方式分组：`fix_now` / `test_first` / `need_asset_or_offline` / `defer`；每项可 accept/modify/reject/defer。

## 第五步：人工决策与落地（Skill 不执行）

- 人工决策经只读入参 `manual_decisions` 回传（accept/modify/reject/defer + edited_value + reason），仅用于复审与统计，**不触发任何写操作**；reject/降级 P0 必须填理由。
- 采纳后由**人工在 TikTok 后台操作**；本 Skill 不提供执行契约/字段映射/回滚指令，不执行灰度。
- 高影响信息修改（主图/视频、标题、类目、价格、SKU 结构、库存、券、运费）建议逐条人工确认、单变量修改、留存改前值；是否回滚由人工决定。

## 第六步：只读复审

- M1：`recheck_result` 核对上版建议，**P0/P1 未清零（无人工豁免）或存在未解决红线/block 时不得 PASS/上架**；`score_total≥80` 不再是硬阈值，分数仅作 `score_reference`，P0/P1 清零后若 <60 给软预警。
- M2：人工改完并重新提供页面数据后做信息核对（resolved/still_open/regressed/waived，写入 `info_check`）；**不做 CTR/CVR/退货率指标对比，不输出 keep/rollback 效果建议**。

## 输出交付（防截断）

- 完整 JSON 由执行 Agent 写入 `reviews/{review_id}.json`（`runtime_config.full_report_delivery=file`），并在 `report_file_path` 回传路径。
- **评审前输入校验**：`python "<skill>/scripts/validate_input.py" "<evidence_dir>/skill_input.json" --evidence-dir "<evidence_dir>" --strict`（正式评审建议），返回码 0 才进入评审；M2 仅链接场景的取证步骤见上。
- **交付前必须通过确定性校验**：写入 `reviews/{review_id}.json` 后执行 `python "<skill>/scripts/validate_report.py" "reviews/{review_id}.json"`；校验失败按 `[ERROR]` 清单修正后重出，不得把未通过校验的 JSON 作为正式报告。分数有疑义时执行 `python "<skill>/scripts/score_calc.py" "reviews/{review_id}.json"` 复核板块分/总分/角色分（`--write` 写回复算分值）；维护技能时执行 `python "<skill>/scripts/lint_skill.py"` 自检规则与文档一致性。
- 对话只回摘要（`chat_delivery=summary_only`，≤2500 字）：grade/总分/分数参考带与是否不一致、结论、`advisory_disclaimer`、`hard_error_summary` 与阻断/P0/P1（定位+规则号+建议值）、Top P2、报告路径。

## 判定与 N/A

- **grade 硬错误优先（V0.5.2）**：存在 blocking P0→**REJECT**；无 P0 有 P1→**WARN**；P0/P1 均为 0→**PASS**。分数带 ≥80/60–79/<60 仅作 `score_band_reference`；与规则档不一致置 `grade_score_band_mismatch=true`，以规则为准。M2 的 REJECT 不等于必须下架（见 `advisory_disclaimer`）。
- N/A 四级：`mode_na`（M1 优惠/评价/买家秀/运费/无达人内容）、`missing_data`（该有却缺，M2 不得放过）、`not_applicable`、`unsupported_channel`；整块 N/A 才做板块权重归一化。M1 评价/买家秀给【上架后建设】建议。
- 每板块输出 `user_coverage`（U1/U2/U3 信息是否覆盖）。
- **店铺动态服务指标边界（V0.5.3）**：响应率/发货率/聊天满意度/店铺好评率/纠纷率等动态比率不进 B9/B7 评分、不建 action、不参与定级；B9 只评时效/退换保修/客服入口与响应承诺/运费等静态政策，缺失仍 P1、关键矛盾/错误仍 P0；动态比率仅在与保修/退货/运费/时效直接相关时作背景引用。店铺名称/主体/官方标识/粉丝/星级/评价数/已售量按 B7-5/B7-1 客观记录。

## 输出字段

`schema_version`(v0.5.3) · `review_id` · `review_summary` · `advisory_disclaimer` · `report_file_path` · `grading_basis` · `hard_error_summary` · `grade` · `conclusion` · `score_total` · `mode` · `link_type` · `data_quality` · `role_scores`(8) · `dimensions`(9，含 role_board_reviews/user_coverage) · `blockers` · `disputed_boards`(含 retained_p0_action_ids) · `issues`(带 action_id) · `action_items`(含 priority_basis/dispute_status) · `confirmation_package`(含 layers/blocking_p0_count) · `recheck_result` · `score_breakdown` · `optimization_suggest_top` · `forbidden_check_result` · `na_items` · `na_item_details` · `missing_fields`

> v0.5 起**不再输出** `execution_contract`；`action.status` 仅 5 个人工决策态。

## 边界

1. 只读两阶段：**取证阶段**由内嵌 `scripts/capture/`（vendor 自 `tiktok-listing-capture`）或外部采集能力执行，仅允许导航、滚动、展开只读控件、截图、下载图片，使用独立 profile，不读写用户日常浏览器数据；**评审阶段**只基于证据与 `skill_input.json`，不联网。两阶段均不调用商品写接口、不提交表单、不修改商品、不执行灰度/回滚/派单；不校验利润、库存周转、物流时效真实达成。
2. 不分析 CTR/CVR/曝光/转化率/实际退货率等后台经营指标，不做改后效果归因；评价/QA/买家秀/评分/销量仅作页面产品信息与用户反馈证据。店铺响应率/发货率/聊天满意度/店铺好评率等动态服务绩效比率同样不评分、不建建议（B9 静态售后政策除外）。
3. 违禁词以 `category_info.forbidden_words` 与站点规则包为准，不自行加码；T/U 为规则比对/模拟视角，不伪造官方判定或真实评价。
4. 不代替人工确认与执行；最终审批权在人工。人工可拒绝 P0 但须留痕，Skill 不自动撤销已核实 P0。
5. 链接归属不影响评审；版权/商标等合规问题由 T 统一检查，不设竞品专属流程，也不提供侵权素材复制方案。

## 文件索引

| 文件 | 用途 |
|---|---|
| `prompt.md` | 完整规则：角色锚点、9×7 矩阵、硬错误定级、阻断与争议保留、建议单、决策包、只读复审、N/A、输出交付 |
| `skill.json` | 入参出参 Schema、权重矩阵、`priority_rules`/`grade_policy`、决策状态枚举、风险与复审规则（机器读取） |
| `templates/` | action_item / confirmation_package JSON 模板（含 priority_basis、blocking_p0_count） |
| `rules/sites/us.json` | 美区通用规则（非法律意见，以平台最新规则为准）；GB/VN/PH/MY/SG/TH/ID 暂走通用规则 |
| `examples/case_04_m2_yeoreo.md` | M2 真实链接样例（美区 YEOREO，统一产品信息诊断口径） |
| `test_cases/` | v0.3 三档历史基线 + v05 契约用例（13 组，含硬错误定级/争议保留/高分不抵硬伤/店铺动态服务指标边界） |
| `scripts/validate_report.py` | 输出报告确定性校验：Schema（required/additionalProperties/枚举）+ 计数/grade/分层/评分一致性 |
| `scripts/validate_input.py` | 输入校验：`input_schema` + 证据包完整性 + `review_mode`/`site_code`/挑战页一致性 |
| `scripts/score_calc.py` | 按 9×7 权重复算板块分/总分/角色分并与报告比对（`--write` 写回分值） |
| `scripts/lint_skill.py` | 技能维护自检：权重自洽、Schema 收紧、单一真相源、模式默认、旧措辞扫描、vendor 哈希与漂移检查 |
| `scripts/run_regression.py` | 自包含自动化回归 runner：lint + 语法 + 输入校验正负例 + 报告校验/算分正负例（25 项，无网络/浏览器依赖） |
| `scripts/capture/` | 内嵌 M2 只读取证模块（7 个脚本 vendor 自 `tiktok-listing-capture` + `VENDOR.json` 哈希清单） |
| `references/m2_capture_workflow.md` | M2 取证完整流程：会话准备、pipeline、OCR 回填、取证完整性验收标准 R-CAP-01/02、重跑禁忌、故障排查 |
| `references/capture_data_contract.md` | M2 取证数据契约：字段来源、图片来源、缺失项口径（vendor 快照） |
| `references/review_rules_guide.md` | 评审执行说明：模式判定、内嵌取证、R-CAP-01/02 完整性、OCR 回填、输出校验、只读边界、验收清单、常见退回与修复 |
