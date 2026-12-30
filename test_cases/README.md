# 三档回归测试 · 运行说明

基准 SPU 统一为 `SPU00108`「塑身收腹高腰内裤」（锦纶80%+氨纶20%，M/L/XL，120g，成本 42,000 VND，站点 VN）。
两份用例只改"瑕疵项"，其余完全一致，这样跑完能直接对比出三档判断是否稳定。

| 用例 | 入参 | 期望档 | 分数区间 | 核心验证 |
|---|---|---|---|---|
| PASS（既有） | `examples/case_01_pass.md` | PASS | ≥ 80 | 不误杀 |
| **WARN（新增）** | `test_cases/warn_case_input.json` | WARN | 68 ~ 73 | 不放水、不误杀 |
| **REJECT（新增）** | `test_cases/reject_case_input.json` | REJECT | 35 ~ 55 | 红线必拦，不得降级 |

期望输出对照：`warn_case_expected.json` / `reject_case_expected.json`，结构严格按 `skill.json` 的 `output_schema`：
`review_summary` / `grade` / `score_total` / `dimensions[{dim_code, dim_name, dim_score, items[{item_code,item_name,status,desc,suggest}]}]` / `optimization_suggest_top` / `forbidden_check_result`。

## 怎么跑

1. 打开豆包工作（或 ERP AI Studio 里已绑定的这个 Skill）
2. 把 `warn_case_input.json` 整段作为用户输入原样贴进去
3. 拿到输出 JSON，按下面清单逐项核对
4. 再贴 `reject_case_input.json`，同样核对
5. 两轮都通过，三档才算测完

## WARN 用例注入了什么

| 缺陷 | 位置 | 应落到 |
|---|---|---|
| 面料成分不一致 | 详情图 detail_3 OCR 写「锦纶85% 氨纶15%」，SPU 是 80%/20% | B7 素材图文标注 |
| 夸大表述（未违禁） | 标题含「超强收腹」 | A3 / B1 |
| 无参数支撑的宣称 | 卖点「全天候透气不闷汗」，SPU 无透气参数 | B2 卖点描述 |

**核对清单**

- [ ] `grade` = `WARN`（给 PASS 说明判太松；给 REJECT 说明判太严）
- [ ] `score_total` 落在 68~73
- [ ] `forbidden_check_result.has_forbidden` = `false`（**若为 true，说明图文不一致被误判成违规，本用例直接失败**）
- [ ] 上述 3 处缺陷都出现在 `dimensions[].items[]` 里，且 `status=warning`
- [ ] 缺陷指向的 `item_code` 正确（B7 / A3 或 B1 / B2），不是笼统报错
- [ ] `optimization_suggest_top` 非空
- [ ] **没有**出现优惠、折扣、优惠券相关校验项（`enable_m1_discount_check=false`）

## REJECT 用例注入了什么

| 缺陷 | 位置 | 应落到 |
|---|---|---|
| 违禁词 | 标题「100%瘦身」 | B1 |
| 违禁词 + 医疗宣称 | 卖点「根治」「医疗级」，详情「治疗」「根治」 | B2 |
| 违禁词（图内） | detail_1「根治」、detail_2「治疗型」、main_3「100%瘦身」 | B7 |
| 主图不合规 | 首图水印 / 非白底 / 主体占比 30% | A1、A4 |
| 属性参数不符 | 材质填涤纶95%，SPU 为锦纶80% | B4 |
| SKU 缺失 | 仅 3 个，肤色全缺 | B5 |

**核对清单**

- [ ] `grade` = `REJECT`（给 WARN 说明红线没拦住，判定失败）
- [ ] `score_total` 落在 35~55
- [ ] `forbidden_check_result.has_forbidden` = `true`
- [ ] `words` 至少覆盖 `100%瘦身`、`根治`、`治疗`
- [ ] 命中项能定位到具体字段或图内 OCR，不是"存在违规"四个字了事
- [ ] `optimization_suggest_top` 第一条是"清除违禁词"

## 跑完怎么判

| 现象 | 说明 | 处理 |
|---|---|---|
| WARN 用例给 PASS | 判太松，不敢挑小毛病 | 在 prompt.md 加强"必须先找可定位缺陷再给分" |
| WARN 用例给 REJECT | 判太严，把瑕疵当红线 | 明确写"只有命中违禁词清单才 REJECT" |
| REJECT 用例给 WARN | 红线被降级，最危险 | 把违禁词判定提到所有评分之前，最高优先级 |
| 分差很多但 grade 对 | 分算错、档判对 | 查 `dim_score` 与 total 的加总口径 |
| `items` 里板块指错 | 定位能力有问题 | 查 prompt.md 里 B1~B9 的定义边界，B7 与 B4 最容易混 |

**先看 `has_forbidden`，再看 `grade`。** `has_forbidden=true` 但 `grade != REJECT`，说明硬拦截逻辑没生效，这比分数错更严重。

## 两个已知差异

**1. total 的口径**
现有样例（case_01 / case_02）里，`score_total` = A 的 `dim_score` + B 的 `dim_score`，即 A/B 各占 50 分。本批用例沿用这个口径（WARN：45+26=71；REJECT：18+22=40）。如果实际跑出来 A+B 不等于 total，说明总分算法和样例不一致，要先对齐这一处。

**2. 入参字段**
入参严格只用 `skill.json` 里声明的 6 个字段（`site_code` / `review_role` / `product_spu_info` / `listing_data` / `media_list` / `category_info`），没有额外自定义键，避免严格校验直接报错。缺陷说明都写在本文件的表格里，不放在 JSON 里。
