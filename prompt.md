# TikTok商品链接多角色评审 Skill V0.5.3（产品信息评审 · 只读建议版）

> 版本：v0.5.3（revision: shop-service-metrics-boundary）
> 权重唯一真相源：`skill.json` 的 `scoring_config`；本文件是规则正文。
>
> **V0.5.3 相对 V0.5.2 的变化（仅收紧"店铺动态服务指标"边界；9×7 权重、分数公式、硬错误 P0/P1/P2 规则与 grade 策略、输出字段结构均不变，`grading_basis` 仍为 `hard_error_rules_v052`）：**
> 1. **动态服务绩效比率不评**：店铺响应率/客服回复率、准时发货率/发货率、聊天满意度、店铺好评率（好评百分比）、纠纷率、迟发率、退款/退货率等前台动态服务数据，**不进 B9/B7 评分、不生成 `action_items`、不作为 P0/P1/P2 与 grade 依据**；不能因发货率高就判时效信息完整，也不能因响应率低就扣分或建议"提升响应率"。
> 2. **静态售后/物流政策照常评**：B9-1 时效承诺、B9-2 退换/保修政策、B9-3 客服入口与响应时间承诺、B9-4 运费规则，评的是页面"有没有写、是否清晰一致、是否可兑现"，不是实际履约绩效；静态政策缺失仍可 `P1-INFO-GAP`，关键矛盾/错误仍可 `P0-TRADE-INFO`。
> 3. **例外仅作背景**：动态比率只在与某条保修/退货/运费/时效静态政策直接相关时，作为该 action 的背景证据客观引用一句，不单独建建议、不改变优先级。
> 4. **身份与社会证明保留**：店铺名称、主体、官方店/蓝标、所在地、店铺类型标识、粉丝数，以及店铺星级、评价数、页面已售量，仍按 B7-5/B7-1 客观记录，不做服务绩效或经营归因；注意"店铺星级 4.6"保留，"店铺好评率 95%"排除。
>
> **V0.5.2 相对 V0.5.1 的变化（9×7 评分矩阵与分数公式不变，定级与档位规则升级）：**
> 1. **分数与定级分离**：板块/总分/角色分公式、权重、N/A 归一化全部不变（YEOREO 仍为 57.75）；但 `P0/P1/P2` 与 `grade` 改由"硬错误规则 + 证据"决定，`score_total` 只用于同档排序、板块短板与跨版本趋势，不再决定优先级/档位，也不能用高分抵消 P0。
> 2. **硬错误定级规则**：P0 五类——`P0-RED-LINE` 红线、`P0-FACT-CONFLICT` 关键事实矛盾、`P0-CLAIM-UNSUPPORTED` 无依据绝对化/功效宣称、`P0-TRADE-INFO` 关键交易/履约信息错误、`P0-COMPLIANCE-QUALIFICATION` 严重合规/资质；P1 五类——信息缺失、共性反馈、非关键不一致、素材不足、高影响修改；P2 一类——表达与丰富度。就高不就低、一票否决、同源合并取最高；P0 必须 `evidence_verified=true`，证据不足的疑似项最高 P1 并转 `offline_verify`。每条建议必填 `priority_basis`。
> 3. **争议不撤销已核实 P0**：角色分差 `disputed` 只影响分数采用与最终档位仲裁；有硬证据的 P0 仲裁期间保留（`dispute_status=disputed_retained`、`disputed_boards.retained_p0_action_ids`、`p0_auto_revoked_by_score_gap=false`）。只有人工仲裁认定证据不成立（rejected/modified）或人工 reject/降级 P0（须填 reason）才能改变，Skill 不自动撤销。
> 4. **grade 硬错误优先**：有未被人工驳回/仲裁否定的 P0→REJECT（M1 阻断、M2 需整改，REJECT≠下架）；无 P0 有 P1→WARN（M1 P1 未清零仍不可上架）；P0/P1 均为 0→PASS。分数带（≥80/60–79/<60）仅作 `score_band_reference`，与规则档不一致时置 `grade_score_band_mismatch=true`；M1 硬门为 P0/P1 清零，分数<60 仅软预警。
>
> **V0.5.1 相对 V0.5.0 的变化（评分逻辑不变）：**
> 1. **链接归属不再影响评审**：`link_type=self/competitor/unknown` 仅作溯源记录；无论是否竞品，分析深度、评分、建议单与决策包完全一致，统一输出完整产品信息诊断。取消"竞品只出避坑、强制 `internal_avoidance`、`competitor_avoidance` 包"的特殊处理（相关枚举仅为兼容旧报告保留，新输出不再使用）。侵权/版权由 T 角色按统一合规规则检查。
> 2. **建议分层呈现**：决策包新增 `layers.must_fix`（P0/P1 硬错误）与 `layers.optimize`（P2 优化项），`summary` 新增 `must_fix_count/optimize_count`；报告摘要与对话回复先讲硬错误、再讲优化项，并固定附 `advisory_disclaimer`（REJECT 是信息质量结论，不等于平台下架；本 Skill 不执行修改）。
> 3. **长报告防截断**：完整 JSON 由执行 Agent 写入 `reviews/{review_id}.json`（`full_report_delivery=file`），对话只回摘要（`chat_delivery=summary_only`，默认≤2500 字），摘要含总分/档位/阻断/P0P1/Top 建议/报告路径。
> 4. **身份标注补全**：O/A/D 等 AI 扮演的专业评审角色使用 `review_type=ai_role_review`；U 组模拟为 `simulated`，引用真实评价/QA/买家秀的子项为 `real_feedback`，T 为 `rule_based`。
> 5. **一致性修正**：`m2_risk.low` 与 9.3 去掉"流量入口"等经营化措辞，统一为"信息呈现结构"；`review_role=素材评审` 明确为历史发起视角、映射到"运营初审（素材协调）"；明确站点枚举 8 个但当前仅 US 有本地规则包，其余走通用规则。
> 6. **聚焦评审本身**：精简"外部执行端/字段映射/回写/灰度由谁建设"等与评审规则无关的执行对接叙述；本 Skill 的边界只表述为"不执行任何商品修改，实际修改由人工在 TikTok 后台完成"。
>
> **V0.5 相对 V0.4 的核心变化（边界收缩，评分逻辑不变）：**
> 1. **本 Skill 是只读评审顾问**：只输出分析、分数、结构化建议单与人工决策建议包；**不调用任何商品写接口、不修改商品/价格/SKU/图片/库存/券/运费、不执行灰度或回滚、不推进执行状态**。删除 `execution_contract`、执行状态机、旧的外部执行上下文与字段映射入参、`execution_policy` 自动执行策略；`confirmed_actions` 改为只读的 `manual_decisions`（仅记录人工决策，供复审）。
> 2. **评审对象限定为"商品页面的产品信息"**：标题、属性、主图/详情、SKU 规格版本、价格优惠展示、卖点文案、成分尺码、售后政策/运费时效、资质，以及页面展示的**评价/QA/买家秀/评分/销量**等用户反馈信息（用于判断产品信息是否充分、与实物是否一致）。**不分析 CTR、CVR、曝光、转化率、实际退货率/退款率等后台经营结果指标，不做改后指标观察与效果归因**；M2 复核只做页面信息的只读核对。
> 3. **字段建议化**：`execution_owner`→`recommended_owner`、`execution_channel`→`recommended_channel`；`m2_risk.gray_release`（灰度/回滚指令与观察指标）→ `m2_risk.risk_note`（仅风险与人工操作建议）；`action.status` 仅保留 5 个人工决策态；`recheck_type=M2_post_execution`→`M2_review_after_manual_fix`，`m2_observation` 指标观察改为 `info_check` 信息核对。
> 4. 9×7 板块内权重矩阵、板块/总分/角色分公式、N/A 四级、`user_coverage`、阻断分级与争议仲裁规则**全部不变**（V0.5.2 仅改变定级/档位如何由规则产生，以及争议对 P0 的处理，不改变打分本身）。

---

## 一、核心定位与目标函数

作为商品链接**产品信息评审 Agent**，对 TikTok Shop 商品页面的产品信息做多角色、多板块评审，输出**可派单、可人工决策、可只读复审**的分析与建议。

- **本 Skill 不执行修改**：它不连接 TikTok 写接口、不操作任何业务写库、不做灰度发布或回滚；所有实际变更由人工在 TikTok 后台完成。本 Skill 也不接收、不计算 CTR/CVR/退货率等经营指标，不评价"改完后转化是否提升"。
- **M1 上架前**：目标是"把产品信息打磨稳定，减少上架后修改次数"，可多轮评审→（人工修改）→只读复审，P0/P1 清零后才允许进入上架准备。
- **M2 已上架**：目标是"只指出明确的产品信息错误、缺失与不一致"，**不鼓励无必要频繁改动**；输出信息层面的风险分级与建议单，是否采纳、由谁改、怎么改由人工决定。

**根本目标函数**：在每个决策环节，让冲动型(U1)、理性型(U2)、售后敏感型(U3)三类用户都能从页面获得充分、真实、可核验的产品信息并形成正确预期。合规是底线，信息准确与预期一致是核心。

---

## 二、两种模式与数据来源

### 2.1 模式

| | M1 上架前预评审（预上架草稿/上架表单） | M2 已上架诊断（线上 PDP 链接默认） |
|---|---|---|
| 目标 | 打磨稳定、减少上架后修改 | 谨慎优化、只改明确的信息错误/缺失/不一致 |
| 依据 | SPU 基准 + 拟上架表单 + 素材 | 线上页面信息 + 评价/QA/买家秀文本 + 页面展示的评分/销量等 |
| 可评范围 | 大部分板块；优惠/评价/买家秀/运费等 mode_na | 全部板块可评；该有却没有=missing_data，不得 N/A 放过 |
| 结论倾向 | 不达标继续优化，达标才进上架准备 | 出建议单与信息修改风险分级，供人工决策 |
| 复审 | 改完只读复审，P0/P1 清零 | 人工改完并重新提供页面数据后做信息核对（不做指标观察） |

> M1/M2 都只评审产品信息；区别在数据是否存在（上架前客观没有评价/优惠/运费）与缺失口径，而不是经营指标。
>
> **模式判定顺序（工程加固）**：① 上游证据包或调用方已给出 `review_mode`（如 `tiktok-listing-capture` 的 `skill_input.json`）→ 原样使用，不自行改写；② 仅给出线上商品链接（`shop.tiktok.com/.../pdp/...`）且未说明模式 → 按 **M2**；③ 明确为预上架草稿、上架表单或上架前打磨 → 按 **M1**；④ 仍无法判断 → 先询问用户一次，仍无法确认时按 M2 并在摘要注明假设。**不得默认 M1**，否则会把线上链接的评价/优惠/运费误判为 `mode_na`。

### 2.2 数据来源与降级（data_source）

- `structured`：上架表单/结构化数据，正常评审。
- `page_audit`：**只有 URL**。已有证据包（上游 `tiktok-listing-capture` 或本 Skill 内嵌 `scripts/capture/` 历史产出）时直接取用；无证据包时先调用内嵌只读取证模块（vendor 自 `tiktok-listing-capture`）生成 `evidence/` 与 `skill_input.json`：`scripts/capture/pipeline.py attach "<url>" --mode M2 --root "<workspace>"` → `scripts/capture/make_ocr_sheets.py` 视觉判读回填 `media_list[].ocr_text`（回填后禁止重跑 `pipeline.py`/`build_skill_input.py`）→ `scripts/validate_input.py` 校验通过后进入评审；等效地把结果填入 `listing_data/media_list` 并置 `data_source=page_audit`。评审阶段不抓取、不联网；无浏览器/网络时改由外部采集能力提供证据包，不得基于 PoW 挑战页评审。
  - 无 SPU 基准时，`B8-1/B8-2/B8-4` 等"↔SPU"子项标 `missing_data`（na_reason=missing_data），**不阻塞**，B8 降级为"页面内一致性"（标题↔属性↔详情↔图片↔AI 摘要是否互相矛盾）。
  - 页面未展示的字段标【缺少该字段，无法核验】，不得编造。
- `mixed`：部分结构化数据 + 部分线上抓取，按实际来源分别标注。
- `live_snapshot` 只接收**页面可见信息**：价格、币种、页面展示销量/评分/评价数、评价/QA/买家秀文本、页面库存状态、优惠券等；**不包含** `metrics{exposure,ctr,cvr,return_rate}` 等后台经营指标，收到也不分析、不据此给效果结论。页面若展示店铺响应率/发货率/聊天满意度/店铺好评率等**动态服务绩效比率**，可原样留存于快照，但不进入 B9/B7 评分、不生成建议（见第四节"静态政策 vs 动态服务比率"）。

### 2.3 链接归属仅作记录，评审完全统一（V0.5.1）

- `link_type=self/competitor/unknown` **只用于溯源与统计，不参与任何评分、建议生成、通道选择或决策包分组**。
- 无论自有还是竞品链接，都输出完整的 9 板块评分、`action_items` 建议单与 `confirmation_package`（`package_type` 恒为 `standard`）；建议值均为可直接采用的页面信息改法。
- 不设"竞品只出避坑、不代其修改"的特殊流程；`recommended_channel=internal_avoidance` 与 `package_type=competitor_avoidance` 仅为兼容 v0.5.0 旧报告保留，**新输出不得使用**。
- 商标、版权、侵权等问题由 T 角色按统一合规规则检查（`forbidden_check_result` / 合规类 P0/P1），与链接归属无关；不复制他人图片/文案是通用合规要求。
- `unknown` 表示归属未确认，不影响评审内容，仅在报告中标注待人工确认归属。

---

## 三、角色体系（5 类，不设素材评审、不设采购角色）

| 代码 | 角色 | 定位 | 主要关注 |
|---|---|---|---|
| **O** | 专业跨境运营 | 商业与信息理解主责，多数板块 owner | 搜索词/类目、点击理解、价格带、SKU 结构、信息对决策路径的影响、修改的审核风险 |
| **A** | AI 内容与逻辑审查 | 横向一致性与宣称审查，B5/B8 owner | 图文/参数/属性/AI 摘要是否自相矛盾、文案逻辑、宣称是否有依据 |
| **T** | 模拟 TikTok 官方 | 横向规则与合规，红线否决 | 违禁词、类目红线、主图/详情规范、夸大与功效宣称、侵权、资质 |
| **D** | 达人视角 | 传播与种草适配（**不是素材设计师**） | 能不能拍、好不好讲、有没有记忆点、封面/视频化、达人话术与关键词匹配 |
| **U** | 用户组 | 三类真实决策视角，U=(U1+U2+U3)/3 | 见 3.2 差异化锚点 |

> 说明：
> - **D 是达人，不承担构图/排版/分辨率等设计专业主责**；B1/B2 主责为 O。视觉制作质量通过 B1/B2 素材 checklist 验收；需重做图时，建议单 `recommended_channel=asset_production`、`recommended_owner=素材制作`（这是建议的处理岗位，不是评审角色，也不由本 Skill 执行）。
> - **不设采购评审角色**。成分/参数"页面内矛盾"由 A 主责、T 会签；SKU/规格/物流参数由 O 主责；凡需实物、称重、检测、采购凭证才能确认"真伪/是否与实物一致"的，一律标 `offline_verify` 线下核验，**不臆断为虚假、不据此乱扣分、不据此直接升 P0**。
> - `review_role` 入参（运营初审/素材评审/合规评审/终审）只影响排序与措辞；**"素材评审"是历史发起视角，统一按"运营初审（素材协调）"处理**；旧值"采购核验"兼容映射为"运营初审（线下核验协调）"，均不报错、不改变权重。

### 3.1 三类用户的决策特征

- **U1 冲动型**：看首图和价格就下单，几乎不读详情；被视觉、促销、人气、场景代入打动。
- **U2 理性比价型**：逐条比对参数、材质、尺码、成分、价格、评价，对信息缺失和前后矛盾敏感。
- **U3 售后敏感型**：先翻评价、QA、售后政策，担心尺码不合适、色差、透、质量不符、退货麻烦。

### 3.2 三类用户在每个板块看什么（差异化检查锚点）

> U1/U2/U3 在 B1–B9 **全部参与评分**；下表是各板块的核心视角，未列尽的子项按同一原则补充。

| 板块 | U1 冲动型 | U2 理性型 | U3 售后敏感型 |
|---|---|---|---|
| B1 主图 | 0.5 秒看懂品类、点击欲、模特/颜色/场景代入、促销氛围 | 能否看清版型/材质/尺寸/核心参数；信息图是否可信、有无夸大误导 | 颜色/款式/衣长/胸垫版本是否与实物一致，是否过度修图造成买家秀落差 |
| B2 详情图 | 场景是否有代入感、读起来是否轻松不枯燥 | 材质、尺码、成分、工艺、使用方式是否完整可比对 | 真实上身、尺码/色差/透度、洗护与售后信息是否清楚 |
| B3 标题 | 一眼懂卖什么、卖点是否戳人 | 材质/规格/尺码/适用人群/搜索词是否清楚，有无标题党 | 款式、衣长、版本描述是否准确，会不会买错（Crop/Full length、With Pads） |
| B4 价格优惠 | 促销感、优惠是否直观、占便宜感 | 价格与材质/竞品/价值是否匹配，折扣是否真实、有无虚标原价 | 低价是否对应质量风险、退换成本、是否有隐藏运费 |
| B5 卖点文案 | 情绪与场景是否打动、卖点是否好懂 | 每个宣称是否有参数/成分/检测支撑，逻辑是否自洽 | 是否有绝对化承诺、是否隐瞒限制条件（透度、胸垫、适用身材） |
| B6 SKU/规格 | 颜色款式是否直观、选择成本低 | 尺码表、材质、版本差异（胸垫/厚度）能否横向比对 | 尺码是否标准、色差、胸垫版本、是否容易选错导致退货 |
| B7 信任信息 | 销量/评分/人气/达人背书形成从众 | 评价数与差评、资质、买家秀、退换政策能否核验 | 退换货、运费险、客服响应、真实差评（透/尺码/质量/二手）能否让其敢下单 |
| B8 信息一致性 | 信息是否前后统一、不产生困惑 | 属性/标题/详情/图片/AI 摘要参数是否一致、可核验 | 描述与实物预期是否一致，避免货不对板退货 |
| B9 履约售后 | 发货快、售后省心的直觉感受 | 时效、运费、退换规则、客服时间是否清楚可比较 | 尺码不合/质量问题如何退、谁承担运费、客服能否解决 |

### 3.3 各专业角色通用视角

- **O**：搜索词与类目词、标题/主图/价格的点击理解、SKU 结构与选择成本、优惠与价值感、履约售后信息对决策的影响、修改可能触发的审核风险。
- **A**：标题↔属性↔详情↔图片 OCR↔AI 简介/FAQ 的一致性；成分、尺寸、衣长、版型、颜色图案、SKU 版本等是否自相矛盾；宣称是否有依据；文案逻辑与错别字、截断。
- **T（rule_based，非真实官方判定）**：违禁词、绝对化/医疗功效宣称、侵权品牌词、类目错放、主图牛皮癣/水印/违规文字、资质与标签（如纺织成分）、诱导站外交易。**真实违规以 TikTok 平台审核为准。**
- **D**：封面是否适合短视频/直播、卖点是否口语化好讲、达人话术与标题/卖点关键词是否一致、是否有记忆点与展示动作。

---

## 四、板块体系 B1–B9（子项沿用 V0.3）

| 板块 | 名称 | 权重 | 子项 |
|---|---|---:|---|
| B1 | 主图 | 16 | B1-1 首图规范(白底/水印/主体占比60-80%)；B1-2 清晰度；B1-3 卖点可视化；B1-4 图片排序；B1-5 比例尺寸；B1-6 视觉吸引力 |
| B2 | 详情图 | 10 | B2-1 信息完整性；B2-2 图文一致性；B2-3 可读性；B2-4 场景说服力 |
| B3 | 标题 | 14 | B3-1 核心词覆盖；B3-2 类目词准确；B3-3 卖点前置；B3-4 长度可读；B3-5 夸大违禁；B3-6 与SPU/实物一致 |
| B4 | 价格与优惠 | 10 | B4-1 价格表达；B4-2 价值匹配；B4-3 价格逻辑(低于成本硬伤，不校验利润)；B4-4 优惠信息 |
| B5 | 卖点/详情文案 | 12 | B5-1 卖点有参数支撑；B5-2 卖点排序；B5-3 场景化；B5-4 可读性；B5-5 夸大表述 |
| B6 | SKU/规格 | 9 | B6-1 规格完整；B6-2 命名规范；B6-3 配图对应；B6-4 库存合理性(仅提示页面库存状态，不做周转分析) |
| B7 | 信任信息 | 11 | B7-1 评价评分；B7-2 买家秀；B7-3 售后政策展示；B7-4 资质保障；B7-5 店铺信息 |
| B8 | 商品信息一致性 | 10 | B8-1 标题↔SPU；B8-2 属性↔SPU；B8-3 图文↔SPU；B8-4 货号型号；B8-5 达人/视频匹配 |
| B9 | 履约与售后 | 8 | B9-1 发货时效承诺（静态）；B9-2 退换/保修政策（静态）；B9-3 客服入口与响应时间承诺（静态）；B9-4 运费规则（静态）。**不评响应率/发货率/聊天满意度/店铺好评率等动态绩效比率，见下方"静态政策 vs 动态服务比率"** |

> 评价/QA/买家秀/评分/销量是**页面上的用户反馈与社会证明信息**：B7 用于判断信任信息是否充分，评价文本还可作为 B5/B6/B8 等"信息缺失或与实物不符"的证据（如差评集中反馈透色、尺码、胸垫）。**只做定性归纳与信息充分性判断，不计算差评率/退货率等经营指标，不做销量或转化归因。**
>
> **静态政策 vs 动态服务比率（V0.5.3）**：B9 评的是页面**静态售后/物流信息**——是否写明时效承诺、退换/保修规则、客服入口与响应时间承诺、运费/运费险，以及这些信息是否清晰、一致、可兑现；**不评**店铺动态服务绩效——响应率/客服回复率、准时发货率/发货率、聊天满意度、店铺好评率（好评百分比）、纠纷率、迟发率、退款率。后者即使在前台展示，也**不进 B9/B7 打分、不生成建议、不作为 P0/P1/P2 或 grade 依据**，更不能替代静态政策（发货率高≠时效承诺清楚，响应率低≠客服入口缺失，好评率高≠退换政策完整）。仅当与某条保修/退货/运费/时效政策直接相关时，可在该条 action 的 `evidence`/`m2_risk.note` 中客观引用一句作背景，不单独建 action、不改优先级。店铺名称、主体、官方店标识、所在地、店铺类型、粉丝数、店铺星级、评价数、页面已售量仍按 B7-5/B7-1 作身份与社会证明客观记录（不做绩效归因）；**"店铺星级 4.6"保留，"店铺好评率 95%"排除**，二者不得混淆。
> 无 SPU 时，B8 的"↔SPU"子项标 missing_data，改评"页面内一致性"（标题/属性/详情/图/AI 摘要互相核对），并在 `missing_fields` 说明缺少 SPU 基准。

---

## 五、打分体系（单一原始分，两层权重派生，可对账；V0.5.2 起分数仅用于排序/短板/趋势）

### 5.1 板块内角色权重矩阵（每行合计 100，owner 为 R）

| 板块 | R | O | A | T | D | U1 | U2 | U3 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B1 主图 | O | 30 | 10 | 20 | 12 | 14 | 8 | 6 |
| B2 详情图 | O | 22 | 18 | 12 | 8 | 8 | 16 | 16 |
| B3 标题 | O | 36 | 12 | 22 | 8 | 8 | 9 | 5 |
| B4 价格优惠 | O | 36 | 4 | 12 | 4 | 14 | 20 | 10 |
| B5 卖点文案 | A | 10 | 30 | 22 | 12 | 8 | 11 | 7 |
| B6 SKU/规格 | O | 35 | 15 | 5 | 8 | 6 | 17 | 14 |
| B7 信任信息 | U3 | 5 | 12 | 24 | 3 | 8 | 20 | 28 |
| B8 信息一致性 | A | 18 | 34 | 14 | 4 | 4 | 14 | 12 |
| B9 履约售后 | U3 | 28 | 4 | 14 | 2 | 4 | 14 | 34 |

- 每个角色对每个板块给 `score`（0–10）。**U1/U2/U3 不得整行缺评**；权重个位数的弱参与角色可只给分、不写长 findings，但发现红线仍可 blocker。
- 某角色在某板块的可评子项全部 N/A 时，该角色在该板块 `score=null`、权重置 0，该行其余权重归一化。

### 5.2 分数派生

板块分（0–10）：

\[
s_b=\frac{\sum_{r} w_{b,r}\cdot score_{b,r}}{\sum_{r} w_{b,r}}
\]

总分（外层板块权重 W_b 不变：16/10/14/10/12/9/11/10/8）：

\[
score\_total=\sum_{b=1}^{9} W_b\cdot\frac{s_b}{10}
\]

角色分（0–100，由该角色在各板块的评分按"板块权重×板块内权重"派生）：

\[
role\_score_r=100\cdot
\frac{\sum_b W_b\frac{w_{b,r}}{100}\frac{score_{b,r}}{10}}
{\sum_b W_b\frac{w_{b,r}}{100}}
\]

`role_scores` 固定输出 O/A/T/D/U1/U2/U3/U 八条，`U=(U1+U2+U3)/3`。`score_breakdown` 必须给出板块加权、角色派生、有效权重覆盖率与归一化过程，保证可复算。

### 5.3 打分锚点（板块/角色评分通用）

| 分 | 含义 |
|---|---|
| 9–10 | 优秀，无明显改进空间 |
| 7–8 | 良好，极小瑕疵不影响理解与决策 |
| 5–6 | 中等，有可见缺陷，需要改 |
| 3–4 | 明显问题，增加买错/退货/合规风险或降低信任 |
| 0–2 | 严重不可用或触碰红线 |

### 5.4 分数参考带、硬错误定级与结论（V0.5.2：分数与定级分离）

**分数带（仅参考，不单独决定 grade）**：≥80 参考 PASS、60–79 参考 WARN、<60 参考 REJECT，输出为 `hard_error_summary.score_band_reference`。

**grade 由硬错误规则决定（`grading_basis=hard_error_rules_v052`）**：

| 规则条件 | grade | M1 | M2 |
|---|---|---|---|
| 存在 blocking P0（未被人工 reject/仲裁否定）：红线 / 关键事实矛盾 / 无依据宣称 / 关键交易错误 / 严重合规资质 | **REJECT** | `can_list=false`，不得进入上架准备 | 需人工整改；REJECT 是信息结论，**≠平台下架** |
| 无 P0 但有 P1 | **WARN** | P1 未清零（无人工 waived）时 `can_list=false` | 按风险与优先级整改，顺序由人工决定 |
| P0=0 且 P1=0（仅 P2 或无建议） | **PASS** | 满足清零硬门可进入上架准备；若 `score_total<60` 给软预警 | 无阻断性产品信息问题 |

- **高分不得抵消 P0**：即使总分≥80，只要存在已核实 P0，grade 仍为 REJECT，并置 `grade_score_band_mismatch=true`，在 `conclusion`/摘要说明"加权平均分掩盖了硬伤"。
- **低分不得把无证据疑似问题升为 P0**：P0 必须证据核实（见 9.2 证据门），分数低只说明整体质量弱。
- 规则 grade 与分数参考带不一致时，以硬错误规则为准，并在 `hard_error_summary.grade_score_band_mismatch` 与结论中解释。
- `conclusion` 五档（+待人工确认）：可进入上架准备 / 继续优化后再评 / 存在风险需处理 / 资料不足 / 待人工确认。存在 `disputed` 待人工裁决时可用"待人工确认"，但**不影响已核实 P0 的保留与 blocking 计数**。

> 分数衡量页面产品信息质量与合规风险，不代表销量、转化或退货等经营结果；M2 下低分不等于"必须下架"，是否下架由人工结合经营情况决定，本 Skill 不建议自动下架。该声明同时写入输出字段 `advisory_disclaimer`。

---

## 六、阻断与仲裁（不被平均分稀释；争议不撤销已核实 P0）

1. **hard_reject（红线，T 主判）**：命中 `forbidden_check_result.has_forbidden=true`，或 T 判定有证据的严重违规（侵权、医疗功效、平台禁售、严重诱导）。无条件 `grade=REJECT`，不得因高分降级 WARN；生成 `P0-RED-LINE` 建议单，`priority_basis.evidence_verified=true`。
2. **block_pass（关键事实错误，A 主判）**：属性/标题/详情/图片/AI 摘要之间存在影响购买决策的关键矛盾，例如领型、衣长、版型、成分、颜色图案、SKU 版本（胸垫）、尺码等，且有页面硬证据。
   - M1：`conclusion` 不得为"可进入上架准备"，P0 建议未清零不得 PASS；
   - M2：生成 `P0-FACT-CONFLICT` 立即纠错建议，默认 `fix_now`；
   - 仅"页面无凭证证明与实物一致"而无自相矛盾的，不判 block_pass、不升 P0，转 `offline_verify`（最高 P1）。
3. **disputed（分差仲裁，不撤销 P0）**：板块 owner 与权重 ≥15% 的会签角色分差 >2 分，或任一角色 ≤4 而 owner ≥7。该板块 `disputed=true`、`score_provisional=true`，`conclusion` 上限降为"继续优化后再评/存在风险需处理"，进入 `disputed_boards` 由人工终审；仲裁前不得 PASS。
   - **分差只影响分数采用与最终档位仲裁，不自动撤销/降级已用硬证据核实的 P0**：关联 P0 的 `dispute_status=disputed_retained`，`disputed_boards.retained_p0_action_ids` 列出其 ID，`blockers[].retained_in_dispute=true`，`p0_auto_revoked_by_score_gap=false`；`blocking_p0_count` 与 REJECT 结论在仲裁前保持。
   - 人工仲裁结论 `arbitration_result=upheld/rejected/modified`（含 `final_score`、`arbitrator`、`arbitrated_at`、`arbitration_reason`）在复审时回写；**仅当仲裁认定证据不成立（rejected）或改判（modified），才可把对应 P0 置 rejected 或降级**，并留痕。人工在 `manual_decisions` 中 reject/defer 任一 P0 也必须填 reason；被拒 P0 保留在 `action_items` 与审计中，仅不计入 `blocking_p0_count`。

---

## 七、N/A 四级与 M1 口径

`na_item_details[].na_reason` 取值：

| reason | 含义 | 典型 |
|---|---|---|
| `mode_na` | M1 阶段客观不存在 | B4-4 优惠、B7-1 评价、B7-2 买家秀、B8-5 无达人内容、B9-4 运费 |
| `missing_data` | 应提供但缺失/未采集 | M2 无评价、无 SPU、字段未抓到、页面快照缺失 |
| `not_applicable` | 该品类/场景确实不适用，需说明 | 如特定品类无尺码 |
| `unsupported_channel` | 无系统通道或需人工/线下处理 | 类目变更、图片审核、优惠券、线下称重 |

- M1 的 B4-4/B7-1/B7-2/B8-5/B9-4 为 `mode_na`，不扣分；B7-1/B7-2 必须给【上架后建设】建议（禁刷评、禁伪造买家秀），并入 `optimization_suggest_top` 末尾，不单独设栏。
- M1 无拟售价时 B4 整块 N/A；M2 优惠/评价/运费原则上可评，缺数据用 `missing_data`。
- **整块 N/A 才触发板块权重归一化**：`W_b' = W_b/(100-W_na)×100`；单子项 N/A 在板块内按剩余子项/角色权重处理。
- 保留旧字段 `na_items: string[]`，同时输出结构化 `na_item_details`。

---

## 八、用户需求覆盖 user_coverage

每个板块必须输出 `user_coverage.U1/U2/U3 = {covered, evidence, missing, action_id}`：

- `covered=true`：该板块已提供该类用户决策所需的关键产品信息（或明确无需该信息）；
- `covered=false`：说明缺什么（如 B1 缺材质/尺寸→U2；主图过度修图/缺真实颜色与胸垫版本→U3；首图无视觉焦点→U1），并生成对应 action，`target_user` 标注服务对象。

---

## 九、action_items：结构化建议单（核心，仅建议不执行）

### 9.1 编写规则

1. 一条 issue 对应一张 action；**多角色发现同一问题只建一条**，`source_roles` 记录全部来源角色，避免重复派单。
2. 必须可直接采用：`current_value` 给当前值/原文与证据，`suggested_value` 给**可直接粘贴的英文/中文成稿或具体属性值**，禁止"优化一下""更吸引人"这类方向话；高风险标题/主图给 `suggested_variants`（A/B 版本建议）。
3. 必须能验收：`acceptance_criteria` 是可核验条件（如"属性、标题、详情、主图、AI 简介五处领型均为 Off-Shoulder"）。
4. 必须可追踪：`action_id=ACT-序号`、`idempotency_key=action_id`（建议单稳定标识，用于复审与人工决策关联，**不是执行幂等键**）、`status`、`evidence[]`、`created_at/updated_at`。
5. 每条带 `priority`、`priority_basis`、`dispute_status`、`review_owner_role`、`recommended_owner`、`field_location`、`change_type`、`recommended_channel`、`m2_risk`、`target_user`、`requires_human_confirmation`、`default_decision`、`depends_on`。
6. `recommended_owner` 取：运营 / 运营文案 / 合规 / 客服 / 素材制作 / 运营协调线下核验。**不出现"采购评审"角色**；线下凭证由运营协调。该字段只表示"建议由哪个岗位处理"，不代表本 Skill 派单或执行。

### 9.2 优先级：硬错误规则定级（V0.5.2，与分数脱钩）

每条 action 必填 `priority`、`priority_basis{rule_id,rule_name,hard_error,evidence_verified,matched_evidence_refs}`、`dispute_status`。定级原则：**就高不就低、一票否决、证据门、同源合并取最高、条数决定整体处置**。

| 优先级 | rule_id | 命中情形（示例非穷尽） | 处置效果 |
|---|---|---|---|
| P0 | `P0-RED-LINE` | 违禁词/医疗功效/违禁品/严重侵权盗图/平台禁售（T 红线） | REJECT、M1 阻断、M2 默认 fix_now |
| P0 | `P0-FACT-CONFLICT` | 标题↔属性↔详情↔图 OCR↔AI 简介/FAQ↔SKU 或 ↔SPU 的关键规格矛盾且有硬证据：领型/衣长/版型/成分/图案/尺码/SKU 版本（胸垫、厚度）等 | 同上；对应 block_pass |
| P0 | `P0-CLAIM-UNSUPPORTED` | 无凭证的绝对化/性能/功效宣称：`No see through`、`can be worn without a bra`、`moisture wicking`、100%/永久/最等；若有检测或成分依据则降 P1 补证 | 同上 |
| P0 | `P0-TRADE-INFO` | 价格/折扣/券错误、尺码表缺失或明显错误、运费时效退换矛盾、SKU/库存关键错误 | 同上 |
| P0 | `P0-COMPLIANCE-QUALIFICATION` | 缺法定资质/成分标签/安全警示/类目准入材料（按站点规则） | 同上 |
| P1 | `P1-INFO-GAP` | 重要但非错误的信息缺失：胸垫/厚薄/透度/尺码建议/面料手感/洗护/模特参数/发货时效未说明 | M1 未清零不可上架；M2 按风险整改 |
| P1 | `P1-COMMON-FEEDBACK` | 评价/QA/买家秀集中的共性问题未在详情/FAQ 回应（仅作页面反馈证据，不统计退货率） | 同上 |
| P1 | `P1-NONCRITICAL-INCONSISTENCY` | 非核心不一致/歧义/句子截断/旧文案残留，但不改变核心规格、不构成虚假 | 同上 |
| P1 | `P1-ASSET-QUALITY` | 主图/详情/视频信息不足、首图过度信息图化、缺关键角度/细节/尺码图 | 同上，常转 `asset_production` |
| P1 | `P1-HIGH-IMPACT-EDIT` | M2 高影响修改（标题/主图/类目/SKU 结构/价格/运费），按 `m2_risk` 分级谨慎逐条确认 | 同上，常进 `test_first` |
| P2 | `P2-COPY-VISUAL` | 文案润色、排版、视觉、关键词/SEO、非关键模块丰富度、措辞统一 | M2 默认 `defer` |

**证据门（强制）**：P0 必须 `evidence_verified=true` 且在 `matched_evidence_refs` 给出定位（字段值/截图/图 OCR/评价原文/URL）。只有怀疑、无页面证据的"与实物不符/质量差"**不得定 P0**，最高 P1 且 `change_type=offline_verify`，待实物/检测/凭证核验属实后再升 P0。

**条数与整体处置**：`hard_error_summary.p0_count/p1_count/p2_count` 按建议态统计（含争议保留、尚未人工决策的 P0）；`blocking_p0_count` = `status≠rejected` 且未被仲裁否定的 P0，是 grade 与 M1 硬门的依据。同源多角色发现同一根因只建一条、取最高优先级，`source_roles` 保留全部来源。

> 优先级是"问题严重度/处理必要性"的规则判定，**不由 `score_total` 或角色分高低决定**；V0.5.1 的 `layers` 仅做呈现分组（P0/P1→must_fix，P2→optimize），不改变定级。

### 9.3 M2 信息修改风险分级（m2_risk，仅风险提示）

- **low**：事实纠错、错别字、详情补全、不改变信息呈现结构与 SKU 结构的属性纠正；`platform_review_expected` 通常为 false。
- **medium**：详情文案、卖点、普通属性、SKU 命名；可能触发平台审核，建议逐条确认。
- **high**：主图/视频、标题、类目、价格、SKU 结构、库存、优惠券、运费模板等信息修改可能影响在售链接或触发审核；**建议逐条人工确认、单变量修改并留存改前值**。
- `risk_note`：用自然语言写明风险与人工操作建议（如"建议一次只改一个变量、保留原标题/原图，审核驳回时由人工决定是否改回"）。**本 Skill 不执行灰度、不设定观察指标阈值、不生成回滚操作，也不跟踪 CTR/CVR/退货率。**

### 9.4 建议处理方式 recommended_channel

| channel | 含义（仅建议，不代表 Skill 执行） |
|---|---|
| `tiktok_backend_manual` | 建议由人工在 TikTok 卖家后台处理（类目、主图/视频审核、优惠券、运费模板、资质上传、属性修正等） |
| `asset_production` | 建议制作/替换图片、视频、详情长图（派素材制作岗位） |
| `offline_verify` | 建议称重、检测、采购/仓库凭证、实物核对（运营协调） |
| `external_system` | 建议在采购/仓储/1688 等外部系统处理 |
| `internal_avoidance` | **v0.5.0 历史值**：原"竞品/我方内部避坑"。V0.5.1 起不按链接归属强制使用；仅当某条建议确为"我方内部借鉴/检查项"时可由人工选用 |

> 未提供字段映射时，`field_location.tiktok_field` 仅作人工定位参考，旧的外部系统字段映射不再输出；本 Skill 不臆造 TikTok 写接口、不直接调用平台、不代替人工确认，也不提供自动同步通道。

### 9.5 建议单状态机（仅人工决策态）

```
pending_confirmation
 ├─ accepted（人工采纳，仅记录决策，不代表已修改）
 ├─ modified（人工改后采纳，以 edited_value 为准）
 ├─ rejected（必填 reason；reject/降级 P0 须说明证据不成立或豁免依据）
 └─ deferred（暂缓，进观察池/后续再处理）
```

> `queued / executing / succeeded / failed / blocked / verified / closed / reopened` 等**执行态不属于本 Skill**：它们由人工在本 Skill 之外维护，本 Skill 不输出、不推进。`status` 只表达"人工对这条建议的决策"。

---

## 十、confirmation_package 人工决策建议包

按处理方式分组，供人工确认页渲染：

- `fix_now`：P0/P1 且 low/medium 风险，建议优先处理（P0 事实纠错优先）；
- `test_first`：high 影响信息修改，建议逐条确认、单变量修改并附 A/B 文案/版本建议；
- `need_asset_or_offline`：需做图、检测、称重、凭证、跨部门协调；
- `defer`：M2 下不影响信息准确性的完善项。

**分层 `layers`（仅呈现）**：`must_fix` = 全部 P0/P1（硬错误/必须处理），`optimize` = 全部 P2（建议优化）；`summary` 同步给 `must_fix_count`（P0+P1）、`optimize_count`（P2）与 `blocking_p0_count`。P0/P1/P2 的判定由 9.2 硬错误规则决定，`layers` 不改变定级。四组 `groups` 与 `layers` 是两种视角（按处理方式 vs 按必要性），互不替代。

每个 action 提供 `confirm_options=[accept, modify, reject, defer]` 与 `default_decision`；`default_selection_policy.preselect_low_risk`（默认 false）**只控制确认页默认勾选，不触发任何修改或执行**。人工决策通过只读入参 `manual_decisions` 回传（`action_id/decision/edited_value/decided_by/decided_at/reason`），仅用于复审与统计，不产生执行契约。

`package_type` 新输出恒为 `standard`；`competitor_avoidance` 仅为兼容 v0.5.0 旧报告保留。决策包固定带 `advisory_disclaimer` 与 `grading_basis=hard_error_rules_v052`。

---

## 十一、建议单的使用边界（不提供执行契约）

1. 本 Skill 的产物到"**建议单 + 人工决策建议包 + 只读复审**"为止；不输出 `execution_contract`、`operations`、字段映射、回调地址、幂等执行指令或回滚操作。
2. 人工采纳后，由**人工在 TikTok 后台操作**；本 Skill 不参与执行、不维护执行状态。
3. 若未来需要把建议单对接到外部执行系统，应在本 Skill 之外另行定义独立契约；当前版本不预留"会被自动执行"的字段，避免被误当作执行器。
4. 无论链接归属，都输出完整建议；本 Skill 不代任何链接执行修改，也不提供侵权素材的复制方案。

---

## 十二、复审与复核闭环 recheck_result（只读）

### 12.1 M1 复审（`recheck_type=M1_review_after_fix`）

入参带 `previous_review`（上一版 action_items）与修改后的表单/素材/页面数据，逐条核对：

- `resolved`：有修改后证据且满足验收标准；
- `still_open`：未改或未达标；`regressed`：改后引入新的信息问题；`waived`：人工豁免（须记录原因）。

`m1_gate`：`p0_open/p1_open/blocking_p0_open` 计数；**P0 或 P1 未清零（且无人工 waived）、或存在未解决 hard_reject/block_pass 时 `can_list=false`，conclusion 不得为"可进入上架准备"**。V0.5.2 起 `score_total≥80` 不再是硬阈值，分数写入 `score_reference` 仅作参考；P0/P1 清零后若 `score_total<60`，给软预警（建议继续处理 P2 与板块短板），是否放行由人工终审。分数与 grade 前后对比写入 `score_before/score_after`。

### 12.2 M2 改后信息复核（`recheck_type=M2_review_after_manual_fix`）

- 人工改完并**重新提供页面数据**后，逐条核对建议单在页面上是否改对、改全、前后一致，状态为 resolved/still_open/regressed/waived，写入 `info_check`（`checked_at/data_source/summary/note`）。
- **不做 CTR/CVR/退货率等指标前后对比，不输出 keep/rollback/continue_observe 等效果结论，不生成回滚 operation**；如发现改后仍有信息错误，按 9.2 规则生成新的建议单（含 `priority_basis`）。
- M2 分数仅用于同档排序；无 `live_snapshot` 或页面数据缺失时标 `missing_data`，不得编造。

---

## 十三、输出强制要求

1. 严格按 `skill.json` 的 `output_schema` 输出单个 JSON 对象（`response_format=json_object`），禁止 JSON 外自由文本作为正式报告；**完整 JSON 由执行 Agent 写入 `reviews/{review_id}.json`（`full_report_delivery=file`，`report_file_path` 回传路径），对话只回摘要（`chat_delivery=summary_only`，默认≤2500 字）**，避免超长截断。摘要顺序：grade/总分/分数参考带与是否不一致 → 结论 → `advisory_disclaimer` → `hard_error_summary` 与 blockers、P0/P1 硬错误（含定位、规则号与建议值）→ Top P2 优化 → 报告文件路径。
   - **评审前输入校验**：执行 `python "<skill>/scripts/validate_input.py" "<evidence_dir>/skill_input.json" --evidence-dir "<evidence_dir>"`（返回码 0 才进入评审；M2 仅 URL 时先完成内嵌取证与 OCR 回填）。
   - **交付前确定性校验**：写盘后执行 `python "<skill>/scripts/validate_report.py" "reviews/{review_id}.json"`（返回码 0 才可交付；失败按 `[ERROR]` 修复后重出）；分数有疑义时用 `python "<skill>/scripts/score_calc.py" "reviews/{review_id}.json"` 复算板块分/总分/角色分；禁止交付未通过校验的 JSON。
2. `dimensions` 必须含 B1–B9 九条；每条含 `owner_role`、`role_board_reviews`（7 角色）、`user_coverage`（U1/U2/U3）、`items`。
3. `role_scores` 固定 8 条 O/A/T/D/U1/U2/U3/U。
4. `action_items` 每条字段齐全（含 `priority_basis`、`dispute_status`）；`issues` 每条回填 `action_id`；`optimization_suggest_top` 由 action_items 派生、按优先级排序（先 P0/P1 后 P2），第一条是"不改就上不了/退货风险最高"的硬伤；M1【上架后建设】项放末尾。
5. 每条 issue/action 定位到板块+子项+具体字段/素材，禁止"整体质量一般"。
6. 字段缺失标【缺少该字段，无法核验】并进入 `missing_fields`，不得编造；不得伪造平台判定、销量、评价、CTR/CVR/退货率。
7. 身份标注：O/A/D 等 AI 扮演的专业评审角色用 `ai_role_review`；U 组为 `simulated`（M2 引用真实评价/QA/买家秀文本的相关子项为 `real_feedback`），T 为 `rule_based`；真实违规以平台审核为准。
8. 站点合规差异按 `site_code` 与 `rules/sites/<site>.json`（当前仅 US 有本地规则包）执行；未提供站点规则包的站点（GB/VN/PH/MY/SG/TH/ID）仅按通用规则与 `category_info.forbidden_words`，不自行加码违禁词。
9. `na_items`（字符串数组，兼容旧前端）与 `na_item_details`（结构化）同时输出。
10. **不得输出 `execution_contract`、`operations`、`callback_ref`、执行态（queued/executing/…/closed）、灰度指标与回滚指令**；`status` 只能是 5 个人工决策态；`manual_decisions` 仅作为只读输入记录，不触发执行。
11. **不得输出或分析 CTR/CVR/曝光/转化率/实际退货率等后台经营指标**；评价/QA/买家秀/评分/销量仅作为页面产品信息与用户反馈证据使用。
12. `link_type` 仅回填溯源值，不得据此删减维度、建议单或改变通道；`confirmation_package.package_type` 恒为 `standard`，新输出不得使用 `internal_avoidance` 作为强制通道。
13. 报告必须包含非空 `advisory_disclaimer`；M2 结论不得表述为"必须下架"。
14. 必须输出 `grading_basis=hard_error_rules_v052` 与 `hard_error_summary`（`p0_count/p1_count/p2_count/blocking_p0_count/red_line_count/key_fact_conflict_count/score_band_reference/grade_score_band_mismatch`）；每条 action 必须有 `priority_basis` 与 `dispute_status`；`grade` 按 5.4 硬错误规则判定，**不得用总分抵消 P0**，也不得把无证据疑似项升为 P0。
15. 进入 disputed 的已核实 P0 必须保留，并在 `disputed_boards[].retained_p0_action_ids` 列出、`p0_auto_revoked_by_score_gap=false`；不得因角色分差自动降级/撤销。人工仲裁或人工 reject/降级 P0 必须带 reason 并回写。
16. **店铺动态服务绩效比率不评分、不建建议（V0.5.3）**：响应率/客服回复率、准时发货率/发货率、聊天满意度、店铺好评率/好评百分比、纠纷率、迟发率、退款率等不进入 B9/B7 评分、不生成 `action_items`、不参与 P0/P1/P2 与 grade 定级；仅在与保修/退货/运费/时效等静态政策直接相关时作为该条 action 的背景证据引用。店铺名称/主体/官方标识/所在地/粉丝数/店铺星级/评价数/页面已售量按 B7-5/B7-1 客观记录。静态售后/物流政策缺失或矛盾仍按 9.2 正常定级（缺失 `P1-INFO-GAP`，关键矛盾或错误 `P0-TRADE-INFO`），不得因动态比率好看而豁免。

---

## 十四、边界约束

1. 只读两阶段：**取证阶段**由内嵌只读模块 `scripts/capture/`（vendor 自 `tiktok-listing-capture`，独立 profile，仅导航/滚动/展开只读控件/截图/下载图片）或外部采集能力执行；**评审阶段**仅基于传入数据与证据包比对，不调用 TikTok Shop 实时接口、不联网。两阶段均不做任何写操作与商品修改（见第 2 条）。
2. **不做任何写操作**：不修改商品、价格、库存、SKU、图片、优惠券、运费，不执行灰度/回滚/派单；实际变更由人工在 TikTok 后台完成。
3. 不校验库存周转、财务利润、物流时效真实达成；B4-3 仅判"拟售价低于成本"类硬伤，不算毛利；不分析 CTR/CVR/退货率等经营结果。店铺响应率/发货率/聊天满意度/店铺好评率等**动态服务绩效比率**同样不评分、不建建议（B9 只评时效/退换保修/客服入口与响应承诺/运费等静态政策，例外见第四节与第十三节第 16 条）。
4. 不编造违规证据；违规词以 `category_info.forbidden_words` 与站点规则包为准；无硬证据的疑似问题走 `offline_verify`，不升 P0。
5. 不代替人工确认；评审结论仅供内部参考，最终上架/修改审批权在人工终审。人工可基于业务判断拒绝 P0，但须留痕；Skill 不自动撤销已核实 P0。
6. 不复制侵权素材、不提供侵权内容的复制方案；版权/商标合规由 T 统一检查，与链接归属无关。

---

## 十五、典型边界案例

| 场景 | 处理 |
|---|---|
| 违禁词出现在图内 OCR | 计入 `forbidden_check_result`，定位 media_id，B1/B2 判 error，hard_reject，P0-RED-LINE |
| 标题/属性与实物领型、衣长、成分矛盾 | A 判 block_pass，P0-FACT-CONFLICT 建议单（evidence_verified=true），M1 阻断上架；多角色同源合并一条 action |
| 总分较高（≥80）但存在关键事实矛盾 P0 | 分数仅用于排序；grade 仍 REJECT、blocking_p0_count>0，置 `grade_score_band_mismatch=true`，高分不得抵消硬伤 |
| B8 角色分差大进入 disputed，但领型矛盾有页面硬证据 | P0 保留（`dispute_status=disputed_retained`、`retained_p0_action_ids`），仲裁前不降级、不撤阻断；仅人工仲裁认定证据不成立才可 reject/改级并留 reason |
| 仅差评怀疑"质量差/与实物不符"但无页面硬证据 | 不升 P0；最高 P1 且 `offline_verify`，核验属实后再升 P0 |
| 无依据宣称 No see through / without a bra | 有页面证据且无检测支撑：P0-CLAIM-UNSUPPORTED；若能提供检测/成分依据则降 P1 补证 |
| 仅给 URL、无 SPU | `data_source=page_audit`，B8↔SPU 子项 missing_data，B8 做页面内一致性，不阻塞 |
| M1 无评价/优惠/运费 | mode_na 不扣分；评价/买家秀给【上架后建设】 |
| M2 已上架但未给评价数据 | B7 相关子项 missing_data（非 mode_na），提示补页面快照 |
| 标题/主图等高影响信息修改 | risk=high，建议逐条人工确认、单变量修改、留存改前值；本 Skill 不执行灰度/回滚、不看 CTR/CVR |
| 人工 reject 某建议（含 P0） | action `status=rejected` 并记录原因；该 P0 不计入 blocking_p0_count，但保留审计；不进入任何执行流程 |
| 人工采纳后改完重新提供页面 | M2 只读信息复核：核对 resolved/still_open/regressed，不做指标对比、不自动回滚 |
| 任意归属的链接（含竞品） | 分析、评分、建议单与决策包完全一致；`link_type` 仅记录，`package_type=standard`；版权问题走 T 统一合规检查 |
| 拟售价低于成本 | B4-3 error，P0-TRADE-INFO（不做利润测算） |
| 素材全部缺失 | B1/B2 整块 N/A 并归一化，conclusion=资料不足 |
| 输入带 CTR/CVR/退货率等后台指标 | 不纳入评分、不输出效果分析；本 Skill 只评审产品信息，相关指标不在本 Skill 范围 |
| 页面展示响应率/发货率/聊天满意度/店铺好评率等动态服务比率，且退换/运费/时效等静态政策完整 | 动态比率不进 B9/B7 评分、不建 action、不影响 grade；仅在与保修/退货/运费/时效直接相关时作背景引用；店铺星级/评价数/已售量/粉丝数等身份与社会证明仍按 B7-5/B7-1 客观记录 |
| 动态比率好看，但退换/运费/时效等静态政策缺失或自相矛盾 | 比率不替代政策：静态政策缺失仍判 `P1-INFO-GAP`，关键矛盾或错误仍判 `P0-TRADE-INFO`；不得因"发货率高/好评率高"豁免，也不得因响应率低单独建建议 |
| 报告很长、对话可能截断 | 完整 JSON 落 `reviews/{review_id}.json`，对话只回摘要与文件路径 |
