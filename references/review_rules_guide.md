# 评审执行说明：工程加固与取证完整性规则（2026-12-31）

> 适用技能：`tiktok-product-review` v0.5.3（`engineering_revision: deterministic-validation-schema-hardening+embedded-m2-capture-20261231`）。
> 本文是**评审操作说明与验收清单**，把 2026-12-31 起生效的新增工程规则与取证规则汇总为一处，便于评审执行者逐项照做。
> 规则冲突时以 `skill.json`（机器契约：Schema、权重、规则号、枚举）与 `prompt.md`（规则正文）为准；本文不新增评分口径，只规定**执行顺序、校验门槛与留痕要求**。
> 相关细节：流程见 `references/m2_capture_workflow.md`，字段来源见 `references/capture_data_contract.md`。

## 1. 规则总览

| 编号 | 环节 | 规则 | 强制程度 | 拦截/校验点 |
|---|---|---|---|---|
| C1 | 评审前 | 模式判定按固定顺序：上游传入优先 → 线上链接默认 M2 → 预上架草稿/表单 M1 → 无法判断先询问一次 | 必须 | `skill.json` `runtime_config.default_mode=M2`、`input_schema.review_mode.default=M2` |
| C2 | 评审前 | 已有 `evidence/.../skill_input.json` 直接评审不重采；M2 仅给链接时用内嵌 `scripts/capture/` 只读取证 | 必须 | `runtime_config.embedded_capture.trigger=only_when_url_only_and_no_evidence_package` |
| C3 | 取证 | 两阶段只读边界：取证阶段仅导航/滚动/展开只读控件/截图/下载；评审阶段不联网、不写操作 | 红线 | `SKILL.md` 边界第 1 条、`prompt.md` 边界 |
| C4 | 取证 | **R-CAP-01** 每张图片必须下载，瞬时错误自动重试 4 次（单次 25s 超时、线性退避）；仍失败必须写入 `images/index.json.error` | 必须 | `download_images.py`、`validate_input.py`（warning / `--strict` error） |
| C5 | 取证 | **R-CAP-02** 每次采集至少 `shots/S01.jpg`；视口无位移时输出内层滚动 `shots/I*.jpg`；始终尝试 `shots/full_page.jpg`；全部列入 `manifest.json.screenshots` | 必须 | `collector.py`、`validate_input.py`（空/文件缺失 error；缺 full_page 等 warning） |
| C6 | 取证 | OCR 拼图后逐张视觉判读回填 `media_list[].ocr_text` 与 `ocr_source`；**回填后不得重跑 `pipeline.py` / `build_skill_input.py`** | 必须 | `validate_input.py`（OCR 全空 warning，`--strict` error） |
| C7 | 评审前 | 输入校验 `validate_input.py --evidence-dir --strict` 返回码 0 才可进入评审 | 必须 | 校验器返回码 |
| C8 | 评审中 | 权重、规则号、枚举、Schema 以 `skill.json` 为唯一真相源；`SKILL.md`/`README` 不复制数值矩阵 | 必须 | `lint_skill.py` 防回退 |
| C9 | 评审中 | P0/P1/P2 由硬错误规则 + 证据门决定，与总分脱钩；P0 必须 `evidence_verified=true`；争议不撤销已核实 P0 | 必须 | `validate_report.py` 复算与一致性检查 |
| C10 | 评审中 | 排除项：`execution_contract`、CTR/CVR/退货率等经营指标、店铺动态服务比率（响应率/发货率/聊天满意度/好评率等）不评分不建建议；链接归属不影响评审 | 红线 | `validate_report.py` 禁止字段/经营指标键检查 |
| C11 | 交付 | 报告落盘 `reviews/{review_id}.json`；`validate_report.py` 0 errors；`score_calc.py` 板块分/总分/角色分一致 | 必须 | 两个校验脚本返回码 |
| C12 | 交付 | 对话只回摘要（≤2500 字），含 `grade`、总分、分数带与是否不一致、结论、`advisory_disclaimer`、P0/P1（定位+规则号+建议值）、Top P2、报告路径 | 必须 | `runtime_config.chat_delivery=summary_only` |
| C13 | 维护 | 技能维护运行 `lint_skill.py`（79 项）；发布前运行 `run_regression.py`（25 项） | 维护 | 两脚本返回码 |

## 2. 评审前（输入侧）

### 2.1 模式判定（C1）

按顺序判定，不得跳过：

1. 上游证据包或调用方已给出 `review_mode`（如 `skill_input.json`）→ 原样使用，不自行改写。
2. 仅提供线上 PDP 链接（`shop.tiktok.com/.../pdp/...`）且未说明模式 → **M2**。
3. 明确为预上架草稿、上架表单、上架前打磨 → **M1**。
4. 仍无法判断 → 只询问用户一次；无法确认时按 M2 并在摘要注明假设。**不得默认 M1**（会把评价/优惠/运费误判为 `mode_na`）。

### 2.2 证据来源（C2）

- 已有 `evidence/.../skill_input.json`（上游 `tiktok-listing-capture` 或本内嵌模块历史产出）→ **直接评审，不重复抓取**。
- M2 且仅给链接 → 使用内嵌只读模块 `scripts/capture/`（vendor 自 `tiktok-listing-capture`），流程：
  1. `pipeline.py attach "<url>" --mode M2 --root "<workspace>"`（或 `collect`；独立 profile，需人工完成一次 PoW/登录）；
  2. `make_ocr_sheets.py "<evidence_dir>"`，SKU 颜色图/买家秀追加 `--category "SKU 颜色图,买家秀"`；
  3. 视觉判读并回填 `media_list[].ocr_text` / `ocr_source`；
  4. `validate_input.py "<evidence_dir>/skill_input.json" --evidence-dir "<evidence_dir>" --strict`；
  5. 返回码 0 后进入评审。
- 证据目录前缀固定 `TT_US_`，真实站点以 `manifest.json.site_code` 为准；`attach` 固定作用于 `contexts[0].pages[0]`，调试窗口不要保留其他标签页。

### 2.3 取证完整性（C4 / C5）

**R-CAP-01 图片下载**

- 每张商品图/买家秀都必须发起下载；超时、SSL 握手等瞬时错误自动重试 4 次（单次 25s 超时、线性退避、带 Referer/Accept 头）。
- 仍失败必须在 `images/index.json` 记录 `error`，不得静默跳过；验收目标为下载成功率 100%。
- 残留失败需重试一次；仍失败按“证据缺失”处理并在报告中说明，**不得假定图片内容**。

**R-CAP-02 截图证据**

- 每次采集至少输出首屏 `shots/S01.jpg`；当视口滚动无位移时，自动定位内层滚动容器输出 `shots/I01..I14.jpg`；始终尝试输出 `shots/full_page.jpg`。
- `manifest.json` 的 `screenshots` 必须列出全部截图文件名。`full_page.jpg` 抓取失败时要记录原因。
- 字段值一律以 SSR JSON 为准，截图仅作视觉佐证。

**校验判定（`validate_input.py --evidence-dir`）**

| 情形 | 默认模式 | `--strict` |
|---|---|---|
| `manifest.screenshots` 为空 | error | error |
| `screenshots` 列出的文件不存在 | error | error |
| 缺少 `full_page.jpg` | warning（R-CAP-02） | error |
| 仅有单张视口截图且无 `I*.jpg` | warning（R-CAP-02） | error |
| `images/index.json` 存在下载失败 `error` | warning（R-CAP-01） | error |
| OCR 全空、缺 `_provenance`、M2 缺 `live_snapshot`/`media_list` | warning | error |
| `challenge_page=true`、`review_mode`/`site_code` 与 manifest 不一致 | error | error |

### 2.4 OCR 回填（C6）

1. 生成拼图：先默认类别（主图/轮播图、详情长图），再 `--category "SKU 颜色图,买家秀"`（默认不包含后两类）。
2. 逐张视觉判读图内尺码表、材质/功效宣称、促销角标与使用说明，回填 `skill_input.json` 的 `media_list[i].ocr_text`，同项记录 `ocr_source`（如 `visual_read:ocr_sheets/main_1.jpg`）；确认为纯图片无文字保留 `null`。
3. **回填后禁止重跑 `pipeline.py` / `build_skill_input.py`**（会重建 `skill_input.json` 并把 `ocr_text` 重置为 `null`）；确需重跑时必须重新回填并重新执行输入校验。

## 3. 评审中（规则执行）

### 3.1 真相源与 Schema（C8）

- 外层权重、9×7 板块内权重、规则号、状态/枚举、Schema 一律读 `skill.json`；执行细则读 `prompt.md`。`SKILL.md`、`README.md` 只做导航与指针。
- 输出 Schema 已收紧：顶层 27 个字段全部 `required`、`additionalProperties:false`；关键对象（`hard_error_summary`、`data_quality`、`dimensions[]`、`role_scores[]`、`blockers[]`、`disputed_boards[]`、`action_items[]`、`confirmation_package`、`score_breakdown`、`recheck_result` 等）同样闭合。
- 允许为 `null` 的字段：`recheck_result`、`definitions.actionItem.confirmation`（未决策时）、`field_location.slot` / `tiktok_field`、`role_board_reviews[].blocker`、`role_scores[].effective_weight`（`U` 为汇总角色无独立权重）。

### 3.2 硬错误定级与证据门（C9）

- 每条建议必填 `priority_basis{rule_id,rule_name,hard_error,evidence_verified,matched_evidence_refs}` 与 `dispute_status`。
- **P0（一票否决、就高、必须证据核实）**：`P0-RED-LINE`、`P0-FACT-CONFLICT`、`P0-CLAIM-UNSUPPORTED`、`P0-TRADE-INFO`、`P0-COMPLIANCE-QUALIFICATION`。
- **P1**：`P1-INFO-GAP`、`P1-COMMON-FEEDBACK`、`P1-NONCRITICAL-INCONSISTENCY`、`P1-ASSET-QUALITY`、`P1-HIGH-IMPACT-EDIT`；**P2**：`P2-COPY-VISUAL`。
- 证据门：P0 必须 `evidence_verified=true`；只有怀疑、无硬证据的“与实物不符”最高 P1 并转 `offline_verify`，不得臆断升 P0。
- 争议：角色分差进入 `disputed` 时，已核实 P0 保留（`dispute_status=disputed_retained`、`retained_p0_action_ids`、`p0_auto_revoked_by_score_gap=false`）；仅人工仲裁或人工 reject/降级（须填 reason）才能改变。
- 定级：存在 blocking P0 → `REJECT`；无 P0 有 P1 → `WARN`；P0/P1 均为 0 → `PASS`。分数带（≥80 / 60–79 / <60）仅作 `score_band_reference`，不一致时置 `grade_score_band_mismatch=true`，以规则档为准。

### 3.3 排除项与只读边界（C3 / C10）

- 不调用商品写接口、不提交表单、不修改商品、不执行灰度/回滚/派单；评审阶段不联网。
- 不输出 `execution_contract`；`action.status` 仅 5 个人工决策态。
- 不分析 CTR/CVR/曝光/转化率/实际退货率等后台经营指标；店铺响应率、发货率、聊天满意度、店铺好评率、纠纷率等动态服务比率不进 B9/B7 评分、不建 action、不定级（B9 只评时效/退换保修/客服入口承诺/运费等静态政策）。
- `link_type=self/competitor/unknown` 仅作溯源记录，所有链接统一完整诊断、`package_type` 恒为 `standard`。

## 4. 评审后（输出与交付）

```bash
python "<skill>/scripts/validate_report.py" "reviews/<review_id>.json"
python "<skill>/scripts/score_calc.py" "reviews/<review_id>.json"
```

- **交付门槛（C11）**：`validate_report.py` 返回码 0（Schema + 计数/grade/分数带/分层/9×7/角色分等业务一致性全部通过）；`score_calc.py` 比对板块分、总分、角色分一致（有疑义时 `--write` 写回复算分值）。
- **校验器覆盖**：顶层 27 字段 required、`additionalProperties:false`、枚举校验；硬错误计数与 `grade` 复算；`confirmation_package` 的 `layers/groups/summary` 一致性；禁止字段（`execution_contract` 等）与经营指标键拦截。
- **报告落盘**：完整 JSON 写入 `reviews/{review_id}.json`，`report_file_path` 回传路径。
- **摘要形态（C12）**：对话只回 ≤2500 字摘要，顺序为：`grade`/总分/分数参考带与是否不一致 → 结论 → `advisory_disclaimer` → `hard_error_summary` 与阻断/P0/P1（定位、规则号、建议值）→ Top P2 → 报告文件路径。
- **复审**：M1 的 `recheck_result` 在 P0/P1 未清零（无人工豁免）或存在未解决红线时不得 PASS/上架；M2 只做信息核对（resolved/still_open/regressed/waived），不做经营指标对比，不输出 keep/rollback 建议。

## 5. 例外与留痕

- **`--strict` 无法通过**：仅当页面/环境确实受限（如页面结构导致全页截图不可得、CDN 持续失败）时，方可退回非严格模式进入评审；必须在报告或评审记录中写明：未通过项（warning 原文）、原因、对结论的影响，不得静默跳过。
- **`manifest.challenge_page=true`**：立即停止，不得基于挑战页继续组装 `skill_input.json`；重新完成人工验证后再采集。
- **图片下载残留失败**：按证据缺失处理，报告中说明缺失图片及影响；不得推定图片内容或据此下结论。
- **`full_page.jpg` 抓取失败**：记录失败原因；字段以 SSR JSON 为准，视觉证据可补充人工全页截图。
- **OCR 回填被重置**：重跑 `pipeline.py` / `build_skill_input.py` 后必须重新回填并复跑 `validate_input.py --strict`。

## 6. 命令速查

| 用途 | 命令 |
|---|---|
| M2 仅链接取证 | `python "<skill>/scripts/capture/pipeline.py" attach "<url>" --mode M2 --root "<workspace>"` |
| 生成 OCR 拼图 | `python "<skill>/scripts/capture/make_ocr_sheets.py" "<evidence_dir>"`；`--category "SKU 颜色图,买家秀"` |
| 输入与证据完整性校验 | `python "<skill>/scripts/validate_input.py" "<evidence_dir>/skill_input.json" --evidence-dir "<evidence_dir>" --strict` |
| 报告确定性校验 | `python "<skill>/scripts/validate_report.py" "reviews/<review_id>.json"` |
| 分数复算 | `python "<skill>/scripts/score_calc.py" "reviews/<review_id>.json"` |
| 技能维护自检 | `python "<skill>/scripts/lint_skill.py"`（80 项） |
| 发布前自动化回归 | `python "<skill>/scripts/run_regression.py"`（25 项） |
| 已有证据包重跑后处理 | `python "<skill>/scripts/capture/pipeline.py" --evidence "<evidence_dir>" --mode M2 --skip-images`（会重置 `ocr_text`） |

## 7. 评审验收清单（Checklist）

**评审前**

- [ ] C1 `review_mode` 已按顺序确定（上游传入优先；线上链接默认 M2；预上架才 M1）
- [ ] C2 已有证据包不重采；仅链接 M2 已用内嵌 `scripts/capture/` 完成取证
- [ ] C4 图片下载成功率 100%，或失败项已记入 `images/index.json` 并重试/说明
- [ ] C5 截图包含 `S01.jpg`、内层滚动 `I*.jpg`（如视口无位移）与 `full_page.jpg`，且均在 `manifest.screenshots` 中
- [ ] C6 OCR 拼图已生成并完成视觉判读回填（`ocr_text` + `ocr_source`，纯图保留 `null`）；回填后未重跑流水线
- [ ] C7 `validate_input.py --evidence-dir --strict` 返回码 0，或例外已留痕
- [ ] `challenge_page=false`；`review_mode`/`site_code` 与 manifest 一致

**评审中**

- [ ] C8 权重/规则号/枚举取自 `skill.json`，未使用文档中旧口径或历史样例格式
- [ ] C9 每条 P0 均有 `evidence_verified=true` 与 `matched_evidence_refs`；无依据“与实物不符”未升 P0
- [ ] C9 争议板块已保留已核实 P0（`disputed_retained`、`p0_auto_revoked_by_score_gap=false`）
- [ ] C10 无 `execution_contract`；无 CTR/CVR/退货率等经营指标；店铺动态服务比率未评分、未建 action；链接归属未影响诊断范围

**评审后**

- [ ] C11 报告落盘 `reviews/{review_id}.json`；`validate_report.py` 返回码 0；`score_calc.py` 一致
- [ ] C12 摘要含 `grade`、总分、分数带与是否不一致、结论、`advisory_disclaimer`、P0/P1（定位+规则号+建议值）、Top P2、报告路径，且 ≤2500 字
- [ ] 例外项（若有）已写明原因、影响与处理

## 8. 常见退回原因与修复

| 现象 | 原因 | 修复 |
|---|---|---|
| `validate_report` 报额外字段 | 输出了 Schema 外字段（如 `execution_contract`、`test_evidence_context`） | 删除额外字段后重出；字段清单以 `skill.json` 的 `output_schema` 为准 |
| 报缺少必填字段 | 顶层 27 字段或关键对象 required 未填 | 按 `skill.json` 补齐；`recheck_result` 可显式 `null` |
| `grade` 或计数不一致 | 按总分/主观判断给 grade；P0/P1/P2 计数与 `action_items` 不符 | 按硬错误规则复算 grade 与计数 |
| `role_scores` / 总分不一致 | 角色分未由各板块 `W_b×w` 派生；U 未取三用户均值 | 运行 `score_calc.py` 核对并写回 |
| `validate_input` 报 `manifest.screenshots` 为空/文件缺失 | 未记录截图或截图文件被删除 | 重采或补录截图与 manifest；确认 `full_page.jpg`、`I*.jpg` 存在 |
| `--strict` 报 OCR 未回填 | 只生成拼图未视觉回填 | 按 C6 回填 `ocr_text` 与 `ocr_source` 后复跑 |
| 模式被误判为 M1、评价/运费变 `mode_na` | 未按 C1 判定顺序 | 按 C1 修正 `review_mode` 后重评 |
| 报告出现经营指标 | 误将 CTR/CVR/退货率或店铺动态服务比率纳入评分/建议 | 移除相关评分、action 与结论文本；仅保留静态政策与页面反馈 |

## 9. 规则来源与维护

- 规则正文：`prompt.md`；机器契约：`skill.json`；取证流程：`references/m2_capture_workflow.md`；字段契约：`references/capture_data_contract.md`。
- 上游取证：`tiktok-listing-capture`（`scripts/capture/` 为单向 vendor，`scripts/capture/VENDOR.json` 记录 sha256 与同步日期，`lint_skill.py` 检查上游漂移）。
- 变更记录：`CHANGELOG.md`（`deterministic-validation-schema-hardening`、`embedded-m2-capture`、`regression-runner-and-e2e`、`capture-integrity-rules`）。
