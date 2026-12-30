# TikTok商品链接多角色评审 Skill V0.3（定稿·双权重版）

面向 TikTok Shop 东南亚站点商品链接的多角色结构化评审。

**同一套规则，两处可用**：
- **Qemay ERP / AI Studio**：读 `skill.json`（Schema + 权重 + 运行参数）与 `prompt.md`（规则正文）
- **豆包工作 / Claude 等 Agent Skills 平台**：读 `SKILL.md` 入口，按需加载 `prompt.md`

规则只有 `prompt.md` 一份，`SKILL.md` 是入口速查、不含独立规则，避免两处改动不一致。

## V0.3 定稿要点

- **双权重体系**：角色权重（5组7视角）+ 板块权重（B1–B9），两套权重独立，不合并
- **9 个板块**：主图 16% / 详情图 10% / 标题 14% / 价格与优惠 10% / 卖点文案 12% / SKU 9% / 信任信息 11% / 商品信息一致性 10% / 履约售后 8%
- **主图 + 标题 = 30%**：标题决定能否被搜到，主图决定用户点不点
- **M1 / M2 双模式**：M1 上架前预评审求"打磨稳定"，M2 已上架诊断求"谨慎优化"
- **M1 关闭优惠项**：不打分、不校验、不输出建议
- **违禁词硬拦截**：命中即 REJECT，不受分数影响

## 目录结构

```
skill-tiktok-product-review-v0.3/
├── SKILL.md         入口：frontmatter（name/description/version）+ 权重速查 + 执行步骤
├── skill.json       Skill 元信息、入参出参 Schema、权重配置、运行配置（ERP 读取）
├── prompt.md        完整评审规则：角色、板块、打分、M1 N/A 口径、四档结论（唯一真相源）
├── README.md        本文件
├── examples/        三档评审样例
│   ├── case_01_pass.md
│   ├── case_02_warn.md
│   └── case_03_reject.md
└── test_cases/      回归测试用例
    ├── README.md
    ├── warn_case_input.json / warn_case_expected.json
    └── reject_case_input.json / reject_case_expected.json
```

## 双平台加载方式

| 平台 | 读取文件 | 说明 |
|---|---|---|
| Qemay ERP / AI Studio | `skill.json` → `prompt.md` | `skill.json` 做入参校验与结构化输出约束，`prompt.md` 注入为系统提示词 |
| 豆包工作 / Claude Skills | `SKILL.md` → 按需 `prompt.md` | frontmatter 的 `description` 决定何时自动触发 |

**加载器回退建议**（自研 ERP 可直接照此实现）：

```
if 存在 skill.json   → 走 schema 校验流程（强约束）
else if 存在 SKILL.md → 解析 frontmatter，正文作为提示词
```

这样从外部拿到的标准 Agent Skill 包可直接导入，无需手工转换。

## 入参

| 参数 | 必填 | 说明 |
|---|---|---|
| site_code | 是 | VN / PH / MY / SG / TH / ID |
| review_mode | 是 | M1 上架前预评审 / M2 已上架诊断 |
| product_spu_info | 是 | ERP 产品库 SPU 基准信息 |
| listing_data | 是 | 上架表单：标题、卖点、属性、价格、SKU、售后 |
| media_list | 是 | 主图、详情图、短视频 + OCR 文字 |
| category_info | 是 | 类目路径、允许属性、违禁词清单 |
| review_role | 否 | 发起角色：运营初审/素材评审/合规评审/采购核验/终审 |

## 出参

`review_summary` / `grade`（PASS/WARN/REJECT）/ `conclusion`（四档）/ `score_total` / `mode` /
`role_scores`（O/A/T/D/U1/U2/U3/U）/ `dimensions`（B1–B9 明细）/ `issues` /
`optimization_suggest_top` / `forbidden_check_result` / `na_items`

## 打分公式

板块加权：

\[
\text{score\_total} = \sum_{i=1}^{9} \left( w_i \times \frac{s_i}{10} \right)
\]

角色加权（交叉校验用）：

\[
\text{role\_total} = 0.25S_O + 0.15S_A + 0.20S_T + 0.15S_D + 0.25S_U,\quad U=\frac{U1+U2+U3}{3}
\]

偏差 > 5 分需在 `review_summary` 说明原因。

## 档位与结论

| 分数 | grade | 说明 |
|---|---|---|
| ≥ 80 | PASS | 可以上架 |
| 60–79 | WARN | 修改后重审 |
| < 60 | REJECT | 禁止上架 |

命中 `forbidden_words` 时无条件 REJECT。

## 与旧版（单权重 A/B 两板块）的差异

| | 旧版 | 定稿版 |
|---|---|---|
| 板块 | A(4项) + B(9项)，各占 50 分 | B1–B9 九板块，权重 16/10/14/10/12/9/11/10/8 |
| 角色权重 | 无 | O25/A15/T20/D15/U25，U=(U1+U2+U3)/3 |
| 总分算法 | A + B 相加 | 板块加权求和 |
| 模式 | 只有 M1 | M1 / M2 双模式 |
| 结论 | 只有 grade | grade + conclusion 四档 |
| N/A 处理 | 未定义 | 子项 N/A 与整块 N/A 分开处理，整块触发权重归一化 |

## 限制

- M1 不校验优惠、折扣、优惠券（`enable_m1_discount_check=false`）
- 不校验库存周转、财务利润、物流时效真实达成
- 不调用平台接口，仅基于传入数据比对
