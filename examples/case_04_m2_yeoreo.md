# Case 04 · M2 已上架信息诊断样例（美区 YEOREO 露肩上衣）

> 数据抓取于 2026-12-30，来源：TikTok Shop 美区商品页（商品 ID `1732068087703311321`，店铺 YEOREO Shop）。
> 本文件是 **V0.5.2 定级复核、按 V0.5.3 口径引用的教学样例（只读建议版）**：问题、证据、建议单来自真实页面核验；**本 Skill 只给分析、分数和建议，不修改该商品，也不执行灰度/回滚，不分析 CTR/CVR/退货率等经营指标。**（V0.5.3 仅收紧店铺动态服务指标边界，本样例的评分、定级与字段口径不变；其 B9 判读以静态售后政策为限。）
> 评分说明：V0.4 实跑（2026-12-30，`reviews/yeoreo_v04_review_20261230.json`）按 9×7 矩阵得 **57.75 / REJECT**（当时 P0×4、P1×6、P2×1，B8 触发 block_pass，O/A 分差触发 disputed）。**V0.5/V0.5.1/V0.5.2 评分权重与公式未变，分数仍为 57.75（允许 ±0.01 精度差）**。
> **V0.5.2 定级复核（沿用同一批已抓证据，未重抓页面）**：按"硬错误规则 + 证据"重新定级为 **P0×5、P1×6、P2×0，blocking_p0_count=5，grade 仍为 REJECT**（分数带也是 REJECT，`grade_score_band_mismatch=false`）。变化：**ACT-008 图案/SKU 矛盾 P1→P0（`P0-FACT-CONFLICT`）**；**ACT-010 尺码句截断 P2→P1（`P1-NONCRITICAL-INCONSISTENCY`）**。详见第 7 节。
> 归属说明：链接归属（self/competitor/unknown）**仅作溯源记录，不影响分析深度、评分与建议单**。本样例对该页面的产品信息做完整诊断，下表"当前值 → 建议值"是可直接采用的改法示范；是否采用、由谁在后台修改由人工决定。商标/版权等问题由 T 角色按统一合规规则检查，不设"竞品专属流程"。

## 1. 页面关键事实（证据，均为页面可见的产品信息与用户反馈）

- 售价 $28.99 包邮；页面展示评分 4.8（约 6.6K 评分 / 6588 条全球评价）、已售 95.5K；店铺 4.7 分、61.9K+ 粉丝。评分/销量仅作页面信任信息记录，不做销量或转化分析。
- 评价区可见少量 1–2 星，反馈集中在"粉色透需 nipple covers/胸贴""疑似二手（无吊牌、洗涤味、脏、毛发）"；这些评价文本作为**产品信息与预期管理证据**，不计算差评率、不做退货率归因。
- 27 个颜色 × XS–XL；其中 5 个颜色带 `(With Pads)` 胸垫后缀：Black、Deep Raspberry、Infant Pink、Vintage Deep Brown、Soft Ivory。
- 类目：运动与户外 > 运动户外服装 > 运动上衣（Sports Tops）；产地 Mainland China；30 天免费退货（部分例外）。
- 素材：5 张主图 + 1 条竖版 UGC 视频封面；**无独立长详情图**；尺码表弹层未取得数值（`missing_data`）。
- 本地证据图：`review_assets/main_01.png`（信息图首图）、`main_02.png`（Double Lined 细节）、`main_03.png`（背面棚拍）、`main_05.png`（73% Nylon/27% Spandex 成分图）、`main_09.png`（街拍）、`vertical_1080x1920.jpg`（UGC 封面）。

## 2. 板块定性（证据判断，非分数）

| 板块 | 定性 | 主要依据 |
|---|---|---|
| B1 主图 | 偏弱 | 纯色款首图为浅灰底 + logo + 色卡的信息图，主体不突出；缺真实上身/尺码/胸垫版本信息（U1/U3 未覆盖） |
| B2 详情图 | 弱 | 无独立长详情图，材质/尺码/场景/售后承接不足（U2 缺参数与尺码） |
| B3 标题 | 中 | 核心词 Off Shoulder/Long Sleeve/Y2K 在前；但 H1 用 Ease、浏览器 title 与 AI 简介用 Sophie，命名不统一；Shirts/Tops 重复 |
| B4 价格优惠 | 中 | $28.99 包邮，价格带与运动上衣匹配；M2 未见明显虚标原价（优惠数据缺失，`missing_data`） |
| B5 卖点文案 | 弱 | `No see through`、`can be worn without a bra`、`moisture wicking` 属无依据/需检测的性能与绝对化宣称；AI FAQ 出现旧成分 75/25 |
| B6 SKU | 弱 | 5 个 With Pads 版本与无垫版混链，详情未说明差异；27 色图案（纯色/波点/豹纹）与 Pattern 属性冲突 |
| B7 信任 | 中 | 评分/销量/店铺信号强；差评文本含"透需胸贴""疑似二手"等产品信息与质检顾虑，QA/买家秀未结构化利用（仅作信息充分性证据） |
| B8 一致性 | 严重 | 领型、衣长、版型、图案、装饰、面料类型、成分、系列名等多处自相矛盾（见 ACT-001~008） |
| B9 履约售后 | 中 | 30 天免费退货、包邮；页面无具体发货时效与运费模板细节（`missing_data`） |

## 3. action_items（同源合并后精选；字段以 v0.5.3 schema 为准）

> 每条建议含 `priority_basis{rule_id,rule_name,hard_error,evidence_verified,matched_evidence_refs}` 与 `dispute_status`。下表"建议通道"按问题性质给出（人工后台修改 / 需制作素材 / 需线下核验），仅为建议岗位与处理方式，不代表本 Skill 执行；`status` 初始为 `pending_confirmation`，人工决策后仅记录 accepted/modified/rejected/deferred。`internal_avoidance` 是 v0.5.0 的历史通道值，v0.5.1 起不再按链接归属强制使用。

| ID | 优先级 / 规则号 / 信息修改风险 / 建议通道 | 定位 | 当前值 → 建议值（可直接采用） | 服务用户 | 验收标准 |
|---|---|---|---|---|---|
| ACT-001 | **P0** / `P0-FACT-CONFLICT` / low / tiktok_backend_manual；`disputed_retained` | B8-2 后台属性 Neck style | `One Shoulder Neck` → `Off-Shoulder / Boat Neck`；同步 AI 简介 one-shoulder 表述 | U2,U3 | 属性/标题/详情/主图/AI 摘要五处领型一致，无 One Shoulder 残留 |
| ACT-002 | **P0** / `P0-FACT-CONFLICT` / medium / tiktok_backend_manual；`disputed_retained` | B8-2+B5-1 成分与 AI FAQ | `Fabric type=Elastane`、Material 重复两行、AI FAQ 旧值 75% Nylon/25% Spandex → 统一为 `73% Nylon / 27% Spandex`，删除重复行与旧成分 FAQ | U2 | 后台属性、详情成分图、AI 简介/FAQ 成分完全一致；与洗水标/检测报告核对（无凭证转 offline_verify） |
| ACT-003 | **P0** / `P0-CLAIM-UNSUPPORTED` / medium / tiktok_backend_manual | B5-5 商品描述宣称 | `No see through` / `can be worn without a bra` → `Double-lined for added coverage; sheerness may vary by color. For a bra-free fit, choose the With Pads version; light colors may require nipple covers.`；`moisture wicking` 无检测前改为可支撑表述 | U2,U3 | 无绝对化/无依据承诺；透度/胸垫限制条件与差评文本、SKU 版本一致；合规确认（若站点认定违规，T 可升级 `P0-RED-LINE`/hard_reject） |
| ACT-004 | **P0** / `P0-FACT-CONFLICT` / low / tiktok_backend_manual；`disputed_retained` | B8-2 衣长/版型属性 | `Item length=Crop` 与卖点 `Full length look/style` 冲突 → 按实物统一为 `Crop`，删除/改写 Full length；`Fit=Regular` 与 Slim Fit 图文冲突 → 改为 `Slim Fit`（以实物版型为准，需运营/线下确认） | U2,U3 | 属性、标题、详情、尺码表、图片文案的衣长与版型一致 |
| ACT-005 | P1 / `P1-INFO-GAP` / medium / tiktok_backend_manual | B6-2 SKU 版本说明 | 5 个 `(With Pads)` 颜色与无垫版混链但详情无说明 → 增加版本对照表：是否含胸垫、是否需内衣、透度/厚度、适配场景；SKU 命名与图一一对应 | U2,U3 | 每个带垫 SKU 在详情有对应说明；买家无需咨询即可区分 |
| ACT-006 | P1 / `P1-ASSET-QUALITY` / high / asset_production + tiktok_backend_manual | B1-1/B1-6 首图 | 纯色款浅灰底 logo 信息图 → 干净单主体上身图（logo 缩小、文字后置、真实颜色）；图内不得含违规文字/水印 | U1,U3 | 首图主体突出、颜色真实；平台图片审核通过；建议人工单变量替换并留存原图 |
| ACT-007 | P1 / `P1-NONCRITICAL-INCONSISTENCY` / high / tiktok_backend_manual | B3-1/B3-4 标题 | 统一系列名（Ease vs Sophie 二选一），去掉 Shirts/Tops 重复词；给 2 个 A/B 版本建议（示例 B：`Off Shoulder Long Sleeve Tops for Women Y2K Slim Fit Crop Tops`） | U1,U2 | 标题无重复/无系列名冲突；建议人工一次只改标题一个变量并留存原标题，是否改回由人工决定（不做曝光/CTR/CVR 观察） |
| ACT-008 | **P0（V0.5.2 由 P1 升级）** / `P0-FACT-CONFLICT` / medium / tiktok_backend_manual；`disputed_retained` | B8-2 Pattern/Embellishment | `Pattern=Solid` 与波点/豹纹 SKU 冲突 → 按 SKU 图案分别维护或改为 `Multi-pattern`；`Embellishment=Butterfly` 图中未见 → 核实后删除或修正（该子项需细节图/实物核验，转 offline_verify） | U2 | 属性与各 SKU 图、颜色名一致；无错填装饰属性；图案矛盾已核实，装饰项待核验 |
| ACT-009 | P1 / `P1-INFO-GAP` / low / offline_verify | B8-2 重量/货号/尺码 | 尺码表数值未取得；外部渠道包装重量约 0.15kg 不能作为 TikTok 申报重量 → 运营协调仓库称重、补尺码表与货号 | U2,U3 | 尺码表完整（胸围/衣长/袖长，分 XS–XL）；申报重量以实测为准。**若人工核验确认完全无尺码表或尺码数据错误致错码，按 `P0-TRADE-INFO` 升级 P0** |
| ACT-010 | **P1（V0.5.2 由 P2 升级）** / `P1-NONCRITICAL-INCONSISTENCY` / low / tiktok_backend_manual | B5-4 文案截断 | 尺码句 `Please Refer To The Size Chart To Choos` 截断 → 补全为 `...To Choose Your Size` | U2 | 详情无截断、语句完整、尺码引导可用 |
| ACT-011 | P1 / `P1-COMMON-FEEDBACK` / medium / tiktok_backend_manual | B7-1 评价反馈 | 差评"透/需胸贴/疑似二手"未在详情回应 → 用真实评价与 QA 做预期管理（透度、胸垫、质检/包装说明）；禁止刷评、不删除真实差评 | U3 | 详情/QA 正面回应高频顾虑；不删除真实差评 |

> 多角色同源合并示例：ACT-001 同时被 O（标题/属性一致性）、A（事实矛盾）、T（属性误导风险）、U2（参数核对）发现，只建一条，`source_roles=[O,A,T,U2]`。

## 4. confirmation_package 分组（M2 人工决策建议，V0.5.2 计数）

- **must_fix（P0/P1 硬错误，建议优先）**：全部 11 条——ACT-001、ACT-002、ACT-003、ACT-004、ACT-005、ACT-006、ACT-007、ACT-008、ACT-009、ACT-010、ACT-011。
- **optimize（P2 建议优化）**：本批为 **0 条**（ACT-010 截断句在 V0.5.2 归 P1；品牌故事、详情页美化等纯优化项若后续提出可作为 P2，M2 默认 defer）。
- **fix_now（低/中风险事实纠错）**：ACT-001、ACT-002、ACT-003、ACT-004、ACT-008、ACT-010。
- **test_first（高影响信息修改，逐条人工确认、单变量）**：ACT-006（首图）、ACT-007（标题）。
- **need_asset_or_offline（需素材/凭证/跨部门）**：ACT-005（版本对照文案+图）、ACT-009（称重/尺码表）、ACT-011（QA 与质检口径）；ACT-008 的 Butterfly 装饰核验并入 offline_verify。
- **defer（M2 不影响信息准确性的完善项）**：品牌故事、详情页美化等纯优化项。

人工可对每条 `accept / modify / reject / defer`；`modify` 以人工改后值为准。决策经只读入参 `manual_decisions` 回传，仅用于复审与统计，**不触发任何修改或执行**；reject/降级 P0 必须填 reason。

## 5. 人工决策与落地边界（V0.5.2，无执行契约）

- 本 Skill **不输出 `execution_contract`/`operations`/字段映射/回调/回滚指令**，也没有执行状态机；`status` 只表示人工决策（pending_confirmation/accepted/modified/rejected/deferred）。
- 人工采纳后，由**人工在 TikTok 卖家后台操作**；`field_location.tiktok_field` 仅作人工定位参考。
- ACT-007 标题为高影响修改，建议一次只改标题、留存原标题，平台审核驳回时由人工决定是否改回——这是人工操作建议，不是 Skill 下发的灰度/回滚动作，也不设定观察指标。
- 不可在后台直接修改的（如类目、图片审核、优惠券）转 `tiktok_backend_manual` 或对应 `recommended_channel`。

## 6. M2 信息修改纪律（建议，供人工参考）

1. 先改 P0 事实错误（属性/成分/宣称/图案），这些通常是低风险的信息纠错，且直接降低买错与违规风险。
2. 标题、首图、类目、价格、SKU 结构等高影响信息修改，建议**逐条人工确认、单变量修改、留存改前值**；是否继续、是否改回由人工决定。
3. 修改后如需要复核，重新提供线上页面数据，由本 Skill 做**只读信息核对**（resolved/still_open/regressed/waived）；**不跟踪 CTR/CVR/退货率，不输出 keep/rollback 效果结论**。
4. 不刷评、不伪造买家秀；评价与 QA 只做真实反馈的预期管理，不删除真实差评。
5. 任何链接都应遵守统一的商标与版权合规：不复制他人图片/文案，侵权风险由 T 角色在合规检查中统一提示；这与链接归属无关。

## 7. V0.5.2 定级复核与争议处理（基于同一批证据，未重抓页面）

**分数与档位**：9×7 矩阵未变，`score_total=57.75`；分数带为 REJECT，硬错误规则 grade 也为 REJECT，`grade_score_band_mismatch=false`。

**定级变化（2 条）**：

| Action | 旧级 | 新级 | 规则 | 理由 |
|---|---|---|---|---|
| ACT-008 图案/装饰属性 | P1 | **P0** | `P0-FACT-CONFLICT` | `Pattern=Solid` 与波点/豹纹 SKU 是已核实的关键规格（图案）矛盾，直接影响选款与收货预期；装饰 `Butterfly` 子项证据较弱，转 offline_verify，不影响整条就高定级 |
| ACT-010 尺码引导句截断 | P2 | **P1** | `P1-NONCRITICAL-INCONSISTENCY` | 句子截断导致尺码引导不完整，属信息呈现缺陷而非纯润色；按规则"句子截断"归 P1 |

**争议不撤 P0（B8）**：B8 板块 owner=A（2 分）与权重 18% 的会签角色 O=5 分差 3，`arbitration_status=pending_human`。按 V0.5.2，分差只影响分数采用与最终档位仲裁；B8 下 4 条已核实 P0——**ACT-001、ACT-002、ACT-004、ACT-008**——在仲裁期间全部保留：`dispute_status=disputed_retained`、`disputed_boards.retained_p0_action_ids=[ACT-001,ACT-002,ACT-004,ACT-008]`、`p0_auto_revoked_by_score_gap=false`，`blocking_p0_count=5` 与 REJECT 结论不变。仅当人工仲裁认定某条证据不成立（`arbitration_result=rejected/modified`）或人工 reject/降级（须填 reason），对应 P0 才改变；被拒 P0 仍保留在审计中，只是不计入 blocking 计数。

**证据边界（不臆断升级）**：ACT-009 尺码表是否"完全缺失/数据错误"需后台或实物核验，若属实可升 `P0-TRADE-INFO`；ACT-003 的 `moisture wicking` 等功效宣称需检测依据，若站点规则认定违规可由 T 升 `P0-RED-LINE`；ACT-002 成分需与洗水标/检测报告核对。以上在证据核实前不做更重定性。
