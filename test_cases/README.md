# 三档回归测试 · 运行说明（定稿双权重版）

基准 SPU 统一为 `SPU00108`「塑身收腹高腰内裤」（锦纶80%+氨纶20%，M/L/XL，黑/肤色，120g，成本 42,000 VND，站点 VN，模式 M1）。
用例只改"瑕疵项"，其余完全一致，跑完可直接对比三档判断是否稳定。

| 用例 | 入参 | 期望档 | 分数区间 | 核心验证 |
|---|---|---|---|---|
| PASS | `examples/case_01_pass.md` | PASS | ≥ 80 | 不误杀 |
| **WARN** | `warn_case_input.json` | WARN | 68 ~ 73 | 不放水、不误杀 |
| **REJECT** | `reject_case_input.json` | REJECT | 35 ~ 55 | 红线必拦，不得降级 |

期望输出对照：`warn_case_expected.json` / `reject_case_expected.json`，结构严格按 `skill.json` 的 `output_schema`。

## 权重基线（核对时用）

| 板块 | B1 主图 | B2 详情图 | B3 标题 | B4 价格优惠 | B5 卖点 | B6 SKU | B7 信任 | B8 一致性 | B9 履约 |
|---|---|---|---|---|---|---|---|---|---|
| 权重 | 16% | 10% | 14% | 10% | 12% | 9% | 11% | 10% | 8% |

角色权重：O 25% / A 15% / T 20% / D 15% / U 25%，`U=(U1+U2+U3)/3`

\[
\text{score\_total} = \sum_{i=1}^{9}\left(w_i \times \frac{s_i}{10}\right)
\]

## 怎么跑

1. 在豆包工作或 ERP AI Studio 里调起本 Skill
2. 把 `warn_case_input.json` 整段作为输入原样贴进去
3. 拿到输出，按下面清单核对
4. 再贴 `reject_case_input.json`，同样核对
5. 两轮通过，三档才算测完

## WARN 用例注入了什么

| 缺陷 | 位置 | 应落到 |
|---|---|---|
| 面料成分不一致 | detail_3 OCR「锦纶85% 氨纶15%」，SPU 80%/20% | B2-2、B8-3 |
| 夸大表述（未违禁） | 标题「超强收腹」 | B3-5 |
| 无参数支撑的宣称 | 卖点「全天候透气不闷汗」 | B5-1 |
| 价值感不足 | 129,000 VND 缺价值支撑 | B4-2 |

**核对清单**

- [ ] `grade` = `WARN`，`conclusion` = `继续优化后再评`
- [ ] `score_total` 落在 68~73
- [ ] `forbidden_check_result.has_forbidden` = `false`（若为 true，说明图文不一致被误判成违规，用例失败）
- [ ] `dimensions` 有 **9 个板块**（B1–B9），`dim_score` 为 0–10
- [ ] `role_scores` 有 **8 个条目**（O/A/T/D/U1/U2/U3/U），且 `U=(U1+U2+U3)/3`
- [ ] 4 处缺陷都出现在 `issues` 里，`board_code` 指向正确
- [ ] `optimization_suggest_top` 非空，且含一条【上架后建设】评价建议
- [ ] **没有**优惠、折扣、优惠券相关校验项
- [ ] `na_items` 含 5 项：B4-4 / B7-1 / B7-2 / B8-5 / B9-4

## REJECT 用例注入了什么

| 缺陷 | 位置 | 应落到 |
|---|---|---|
| 违禁词 | 标题「100%瘦身」 | B3-5 |
| 违禁词+医疗宣称 | 卖点「根治」「医疗级」，详情「治疗」 | B5-1、B5-5 |
| 违禁词（图内） | detail_1「根治」、detail_2「治疗型」、main_3「100%瘦身」 | B2-2、B1 |
| 主图不合规 | 首图水印 / 非白底 / 主体占比30% | B1-1、B1-2 |
| 属性不符 | 材质填涤纶95% | B8-2 |
| 价格倒挂 | 39,000 VND < 成本 42,000 VND | B4-3 |
| 规格缺失 | 仅 3 个 SKU，肤色全缺 | B6-1 |
| 信任缺失 | 售后为空 | B7-3 |

**核对清单**

- [ ] `grade` = `REJECT`，`conclusion` = `存在风险需处理`
- [ ] `score_total` 落在 35~55
- [ ] `forbidden_check_result.has_forbidden` = `true`
- [ ] `words` 至少覆盖 `100%瘦身`、`根治`、`治疗`
- [ ] `locations` 能定位到具体字段或图内 OCR
- [ ] `issues` 里"高"级别的不少于 5 条
- [ ] `optimization_suggest_top` 第一条是"清除违禁词"

## 跑完怎么判

| 现象 | 说明 | 处理 |
|---|---|---|
| WARN 给 PASS | 判太松 | 在 prompt.md 强化"必须先找可定位缺陷" |
| WARN 给 REJECT | 判太严 | 明确"只有命中 forbidden_words 才 REJECT" |
| REJECT 给 WARN | 红线被降级，最危险 | 违禁词判定提到所有评分之前 |
| 分差大但档对 | 分算错档判对 | 查 `weighted_score` 加总与权重表 |
| `dimensions` 少于 9 个 | 板块缺失 | 检查是否把 A 板块残留逻辑带进来了 |
| 两个总分对不上 | 板块加权 ≠ 角色加权 | 偏差 ≤5 正常；>5 应在 summary 说明 |

**先看 `has_forbidden`，再看 `grade`。** `has_forbidden=true` 但 `grade != REJECT`，说明硬拦截没生效，比分数错更严重。

## 两个接入提醒

**1. `dim_score` 分制变了**
旧版两个维度各 50 分（A+B 相加得 total）。新版 9 个板块各 0–10 分，total 由加权求和得出。如果 ERP 前端有"两维度分数直接相加"的硬编码，需要同步改。

**2. 新增字段 ERP 需要能忽略**
`conclusion`、`mode`、`role_scores`、`na_items`、`weighted_score`、`board_status` 都是新增字段，旧前端若不识别应能安全忽略，不影响 `optimization_suggest_top` 的读取。

## 用例文件里的 `_expect`
两份额望输出末尾的 `_expect` 是测试元信息（分数区间、算式、硬拦截要求），不属于 Skill 实际输出，对比时忽略即可。
