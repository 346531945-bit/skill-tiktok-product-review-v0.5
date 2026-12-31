# 回归测试 · 运行说明（V0.5.3 店铺动态服务指标边界 + V0.5.2 硬错误定级 + 角色板块打分 + 人工决策建议 + 只读复审）

基准 SPU：`SPU00108`「塑身收腹高腰内裤」（锦纶80%+氨纶20%，M/L/XL，黑/肤色，120g，成本 42,000 VND，站点 VN，模式 M1）。

## 一、用例清单

| 文件 | 类型 | 用途 |
|---|---|---|
| `warn_case_input.json` / `warn_case_expected.json` | V0.3 三档回归（WARN） | 旧口径基线，**分数为 v0.3 算法结果，v0.4+ 需按板块内多角色加权重算**；结构字段仍应兼容；`expected` 顶层带 `_legacy_note` 标识，不可直接交给 `scripts/validate_report.py` 校验 |
| `reject_case_input.json` / `reject_case_expected.json` | V0.3 三档回归（REJECT） | 红线必拦，硬拦截逻辑在 v0.5+ 不变；`expected` 顶层带 `_legacy_note` 标识，不可直接交给 `scripts/validate_report.py` 校验 |
| `v05_contract_cases.json` | **V0.5 契约测试规格（13 组，含 V05-10/11/12/13）** | 不写死总分，断言打分/硬错误定级/建议/人工决策/只读复审/产品信息边界/归属统一/分层交付/争议保留 P0/店铺动态服务指标边界 |
| `../examples/case_04_m2_yeoreo.md` | M2 真实链接样例 | 美区 YEOREO 产品信息诊断 + 建议单 + 决策包（统一归属口径，无执行契约） |

> V0.4 起评分从"板块单一锚点分 + 独立角色总分"改为"**角色×板块评分 → 板块内加权 → 总分**"，因此旧 `expected` 的 `score_total`、`role_scores.score`、`_expect.calc_*` 仅作 v0.3 历史基线，不能直接作为 v0.5+ 断言。V0.5.2 评分公式未变，仅改变优先级/档位如何由硬错误规则产生。首次跑新矩阵时以模型实际输出校准并回填新基线（建议同时保留旧值到 `score_v03_legacy`），**不得为凑旧分数反向改权重或编造角色分**。

## 二、V0.5 契约用例（v05_contract_cases.json）

| ID | 场景 | 关键断言 |
|---|---|---|
| V05-01 | M1 复审清零门 | P0/P1 未清零 `m1_gate.can_list=false`、结论不得"可进入上架准备"；全部 resolved 且无红线才放行；waived 需有原因；复审只读。V0.5.2 分数≥80 不再是硬阈值 |
| V05-02 | 人工决策只读回传 | `manual_decisions` 仅更新 `action.status` 与 confirmation；**无 `execution_contract`/执行态**；`modified` 以 `edited_value` 为准；`idempotency_key` 不变；`schema_version=v0.5.3` |
| V05-03 | T 红线 hard_reject | 违禁词 `grade=REJECT`、`veto_effect=reject`、高分不降级；P0 带 `P0-RED-LINE` 规则号与 `evidence_verified=true`；`red_line_count≥1` |
| V05-04 | 分差 disputed 仲裁 | owner 与会签角色差>2（或 ≤4 对 ≥7）→ `disputed=true`、`score_provisional=true`、进 `disputed_boards`，仲裁前不得 PASS |
| V05-05 | N/A 四级与归一化 | M1 优惠/评价/买家秀/运费=`mode_na`；M2 缺评价=`missing_data`；整块 B4 N/A 权重归一化且总分 0–100 |
| V05-06 | 仅 URL / 无 SPU 降级 + 归属统一 | `page_audit_degraded=true`；B8↔SPU 子项 `missing_data`；**competitor 与 self 同样出完整建议单、`package_type=standard`，不强制 `internal_avoidance`** |
| V05-07 | action 结构与同源合并 | action_id 唯一且等于 idempotency_key；同源多角色只一条且 `source_roles` 含全部角色；high 风险有 `risk_note`、无 gray_release/execution；通道为 recommended_channel 枚举 |
| V05-08 | 产品信息边界（不做经营指标） | 即使输入带 `metrics.ctr/cvr/return_rate/exposure`，也不得输出经营指标分析、`m2_observation`、指标对比/keep-rollback；评价/QA/买家秀/评分/销量保留为页面证据 |
| V05-09 | 分层/免责/落盘/身份标注 | `layers.must_fix`=P0/P1、`optimize`=P2，计数正确；`advisory_disclaimer` 非空；`report_file_path` 非空；`review_type` 含 `ai_role_review`/`real_feedback` |
| V05-10 | **高分不抵硬伤（V0.5.2）** | `score_total=84.2`（分数带 PASS）但有已核实 P0 → `grade=REJECT`、`blocking_p0_count=1`、`grade_score_band_mismatch=true`、`grading_basis=hard_error_rules_v052` |
| V05-11 | **争议不撤 P0（V0.5.2）** | disputed 中 P0 保留：`retained_p0_action_ids` 含该 ID、`p0_auto_revoked_by_score_gap=false`、`dispute_status=disputed_retained`、blocking 计数与 REJECT 不变；人工 reject/仲裁 rejected 后 status=rejected、blocking=0，但原 P0 定级留审计，且必须有 reason |
| V05-12 | **规则定级与证据门（V0.5.2）** | 每条有 `priority_basis.rule_id`；P0 全部 `evidence_verified=true`；无证据疑似项最高 P1 + `offline_verify`；p0/p1/p2 与 layers 计数一致（2/3/1，must_fix=5、optimize=1） |
| V05-13 | **店铺动态服务指标边界（V0.5.3）** | 响应率/发货率/聊天满意度/店铺好评率/纠纷率等动态比率不进 B9/B7、不建 action、不定级（title 关键词 not_contains、B9 仍 scored、无 B9-P0）；两个变体：静态退换政策缺失仍 `P1-INFO-GAP`、政策自相矛盾仍 `P0-TRADE-INFO`→REJECT；店铺星级/评价数/已售量/店铺身份仍客观记录 |

## 三、输出核对清单（每次评审必查）

- [ ] `schema_version=v0.5.3`，`review_id` 存在；`grading_basis=hard_error_rules_v052`（硬错误规则版本未随包版本变化）
- [ ] `advisory_disclaimer` 非空，且未把 M2 REJECT 表述为"必须下架"
- [ ] `report_file_path` 已落盘；对话仅回摘要（总分/分数参考带/不一致标记/阻断/P0P1/Top/路径），未贴超长 JSON
- [ ] `hard_error_summary` 计数齐全：p0/p1/p2_count、blocking_p0_count、red_line/key_fact_conflict_count、score_band_reference、grade_score_band_mismatch
- [ ] `grade` 与硬错误规则一致：blocking P0>0=REJECT；无 P0 有 P1=WARN；P0/P1=0=PASS；分数带仅参考，不一致已标 mismatch
- [ ] 每条 `action_items` 有 `priority`、`priority_basis{rule_id,rule_name,hard_error,evidence_verified,matched_evidence_refs}`、`dispute_status`；P0 全部证据已核实，疑似无证据项为 P1+offline_verify
- [ ] `dimensions` 恰有 B1–B9 九条；每条含 `owner_role`、`role_board_reviews`（7 角色，U1/U2/U3 不缺）、`user_coverage`（U1/U2/U3）
- [ ] `role_scores` 恰 8 条 O/A/T/D/U1/U2/U3/U，`U=(U1+U2+U3)/3`
- [ ] 板块分、总分、角色分可由 `score_breakdown` 与 `skill.json` 矩阵复算；每行板块内权重合计 100
- [ ] `blockers` / `disputed_boards` 与正文一致；hard_reject 时 grade 必为 REJECT
- [ ] 争议板块的已核实 P0 已进 `retained_p0_action_ids`、`dispute_status=disputed_retained`、`p0_auto_revoked_by_score_gap=false`；无自动降级/撤销
- [ ] `action_items` 字段齐全、`status` 仅 5 个人工决策态；`issues[].action_id` 可关联；reject/降级 P0 有 reason
- [ ] `confirmation_package` 四组齐全且 `layers` 分层正确（must_fix=P0/P1、optimize=P2），`summary.blocking_p0_count` 与 `hard_error_summary` 一致；`package_type=standard`
- [ ] **输出不含 `execution_contract`、`operations`、`callback_ref`、执行态、`gray_release`、回滚指令、观察指标**
- [ ] 链接归属仅回填 `link_type`，未据此删减建议或切换通道；新输出不使用 `internal_avoidance`/`competitor_avoidance`
- [ ] `review_type` 标注正确：O/A/D=`ai_role_review`，U 模拟=`simulated`，引用真实反馈子项=`real_feedback`，T=`rule_based`
- [ ] M1 的 `na_item_details` 中优惠/评价/买家秀/运费为 mode_na，且评价/买家秀有【上架后建设】建议
- [ ] 缺失字段进 `missing_fields`，未编造平台数据、评价、CTR/CVR/退货率
- [ ] M1 有 `previous_review` 时输出 `recheck_result.m1_gate`（含 blocking_p0_open/score_reference）；M2 改后复核输出 `info_check`（无指标对比）
- [ ] 评价/QA/买家秀/评分/销量仅作页面反馈证据；无 CTR/CVR/曝光/转化率/退货率等经营指标分析或效果归因
- [ ] 店铺响应率/发货率/聊天满意度/店铺好评率/纠纷率等动态服务绩效比率未进 B9/B7 评分、未生成 action、未参与定级；B9 仅评时效承诺/退换保修/客服入口与响应承诺/运费等静态政策，缺失仍 P1、关键矛盾或错误仍 P0；动态比率仅在与保修/退货/运费直接相关时作背景；店铺名称/主体/官方标识/粉丝/星级/评价数/已售量仍按 B7-5/B7-1 客观记录

## 四、落地边界（Skill 不执行）

1. **本 Skill 不写商品**：没有可写字段映射、不调用 TikTok 写接口、不做任务队列/灰度/回滚；`recommended_owner/recommended_channel` 只是建议由谁、在哪处理。
2. **人工决策回传**：人工确认页把 `manual_decisions`（含 decision/edited_value/decided_by/reason）作为**只读输入**二次调用回传，仅用于复审与统计；Skill 不据此生成执行契约。
3. **实际修改由人工在 TikTok 后台完成**；本 Skill 不维护执行状态，也不提供自动同步/回写通道。
4. **经营数据不接入本 Skill**：CTR/CVR/退货率等不在评审范围；本 Skill 只消费页面可见的产品信息与用户反馈文本。
5. **旧前端兼容**：`issues`、`optimization_suggest_top`、`na_items`、`dimensions[].items`、`role_scores` 保留；旧前端忽略新增字段即可；旧的 `execution_contract` 字段在 v0.5 起不再返回，前端需移除对应渲染。

## 五、旧三档用例的历史断言（v0.3，仅作回归参考）

- WARN：注入成分不一致、标题夸大、无依据宣称、价值感不足；旧基线总分约 70（68–73），`has_forbidden=false`，5 项 M1 N/A。
- REJECT：注入违禁词（100%瘦身/根治/治疗/医疗级）、图内违禁、主图违规、属性不符、价格倒挂、规格缺失、信任缺失；旧基线 35–55，`has_forbidden=true` 且不得降级。
- 迁移到 V0.5+ 后：**红线与 M1 N/A 行为必须保持**；具体分数与角色分以新矩阵重算结果为准并回填。V0.5.2 后这些用例的 P0/P1 还需按 `priority_rules` 与证据门重新核对（红线/关键矛盾为 P0）。

## 六、工程加固后的确定性校验与内嵌取证（2026-12-31）

> `v05_contract_cases.json` 的 13 组用例仍覆盖 v0.5.3 的评分/硬错误定级/人工决策/只读复审/归属统一/服务指标边界；工程加固（Schema 收紧、默认模式、内嵌 M2 取证、输入校验）由下列确定性脚本与 lint 覆盖，不新增写死总分的契约断言。

| 命令 | 作用 |
|---|---|
| `python scripts/lint_skill.py` | 维护自检 79 项：权重自洽、Schema required/additionalProperties、单一真相源、模式默认 M2、模板对齐、旧样例历史标记、vendor 哈希/上游漂移、内嵌取证文档指针 |
| `python scripts/run_regression.py [--json] [--report <path>]` | 自动化回归 runner：lint、脚本编译、`validate_input` 正/负例与 OCR/R-CAP-01/02 取证完整性告警及 `--strict`、`download_images.fetch` 重试单测、`validate_report`/`score_calc` 正/负例，共 25 项；夹具位于 `test_cases/fixtures/` |
| `python scripts/validate_input.py <evidence_dir>/skill_input.json --evidence-dir <evidence_dir> [--strict]` | 评审前输入校验：`input_schema`、证据包必需文件、`challenge_page=false`、`review_mode`/`site_code` 与 manifest 一致；R-CAP-01/02 完整性检查（截图缺失/图片下载 error/缺 full_page → warning，`--strict` 升级 error）；返回码 0 才进入评审 |
| `python scripts/validate_report.py reviews/<review_id>.json` | 交付前输出校验：最新 Schema（27 字段顶层 required + additionalProperties:false、Key 对象闭合）、硬错误计数/grade/分数带/分层/9×7 评分复算；返回码 0 才可交付 |
| `python scripts/score_calc.py reviews/<review_id>.json` | 按 `skill.json` 9×7 权重复算板块分/总分/角色分（`--write` 可写回分值） |
| `python scripts/capture/pipeline.py --evidence <evidence_dir> --mode M2 --skip-images` | 内嵌取证模块对已有证据包重跑后处理（会重置 `ocr_text`，需重新回填 OCR） |

- 内嵌取证模块位于 `scripts/capture/`（7 个脚本 vendor 自 `tiktok-listing-capture`，`VENDOR.json` 记录 sha256）；上游更新后需同步并更新 `VENDOR.json`，否则 `lint_skill.py` 报漂移。
- 真实回归基线：2026-12-30 四条链接 v3 的 `skill_input.json` 均通过 `validate_input.py`；2026-12-31 四份重分析报告均通过 `validate_report.py` 与 `score_calc.py`。
