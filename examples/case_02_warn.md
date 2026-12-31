> **历史样例声明（v0.3 口径）**：本文件早于 v0.4 的 9×7 多角色板块矩阵与 v0.5.2 硬错误定级，`role_scores` 使用旧全局权重、缺少 `schema_version` / `grading_basis` / `hard_error_summary` / `priority_basis` / `dispute_status` / `confirmation_package` / `role_board_reviews` / `user_coverage`，**仅作历史回归与结构演进参考，禁止作为当前输出格式模仿**，也无法通过 `scripts/validate_report.py`。当前格式契约以 `skill.json` 的 `output_schema` 为准，现行样例见 `case_04_m2_yeoreo.md`。

【样例2：WARN 警告】
模式：M1 上架前预评审
入参摘要：
site_code: VN
review_mode: M1
review_role: 运营初审
SPU00108 塑身收腹高腰内裤（锦纶80%+氨纶20%，M/L/XL，黑/肤色，120g）
标题含「超强收腹」（夸大未违禁）；卖点「全天候透气不闷汗」无参数支撑；
详情图 detail_3 OCR标注「锦纶85% 氨纶15%」，与SPU不符；无违禁词；
拟售价129,000 VND；评价与优惠按M1口径N/A

输出JSON：
{
  "review_summary": "整体结构完整、无红线风险，但有3处可定位缺陷：标题夸大、卖点缺乏参数支撑、详情图面料标注与SPU不一致，改完即可重审",
  "grade": "WARN",
  "conclusion": "继续优化后再评",
  "score_total": 70,
  "mode": "M1",
  "role_scores": [
    {"role_code":"O","role_name":"专业跨境运营","weight":25,"score":70,"focus_comment":"框架没问题，但卖点空泛，转化说服力不足"},
    {"role_code":"A","role_name":"AI内容与逻辑审查","weight":15,"score":66,"focus_comment":"detail_3面料成分与SPU冲突，卖点无参数支撑，逻辑链不闭合"},
    {"role_code":"T","role_name":"TikTok官方视角","weight":20,"score":73,"focus_comment":"无违禁词，无违规素材，可放行但需修正表述"},
    {"role_code":"D","role_name":"达人视角","weight":15,"score":71,"focus_comment":"有展示点可讲，但「透气」这个卖点讲不出证据"},
    {"role_code":"U1","role_name":"用户组-冲动型","weight":null,"score":79,"focus_comment":"主图和价格足够，愿意点进去看"},
    {"role_code":"U2","role_name":"用户组-理性比价型","weight":null,"score":62,"focus_comment":"详情图面料写85%，去别家一比就发现不一致，会流失"},
    {"role_code":"U3","role_name":"用户组-售后敏感型","weight":null,"score":61,"focus_comment":"没有评价支撑，担心实物不符"},
    {"role_code":"U","role_name":"用户组","weight":25,"score":67.3,"focus_comment":"U=(79+62+61)/3=67.33"}
  ],
  "dimensions": [
    {"dim_code":"B1","dim_name":"主图","weight":16,"dim_score":8.0,"weighted_score":12.8,"board_status":"scored","items":[
      {"item_code":"B1-1","item_name":"首图规范","status":"ok","desc":"白底、无水印、主体占比约60%","suggest":"无"},
      {"item_code":"B1-3","item_name":"卖点可视化","status":"warning","desc":"收腹效果只在模特侧面体现，正面差异不直观","suggest":"加一张同角度前后对比"}]},
    {"dim_code":"B2","dim_name":"详情图","weight":10,"dim_score":6.5,"weighted_score":6.5,"board_status":"scored","items":[
      {"item_code":"B2-2","item_name":"图文一致性","status":"warning","desc":"detail_3标注「锦纶85% 氨纶15%」，SPU为「锦纶80% 氨纶20%」","suggest":"重出detail_3，按SPU标注"}]},
    {"dim_code":"B3","dim_name":"标题","weight":14,"dim_score":7.0,"weighted_score":9.8,"board_status":"scored","items":[
      {"item_code":"B3-5","item_name":"夸大与违禁","status":"warning","desc":"含「超强收腹」，属夸大表述但未触碰违禁词清单","suggest":"改为「高腰收腹」或「弹力收腹」"}]},
    {"dim_code":"B4","dim_name":"价格与优惠","weight":10,"dim_score":7.0,"weighted_score":7.0,"board_status":"partial","items":[
      {"item_code":"B4-2","item_name":"价格与价值匹配","status":"warning","desc":"129,000 VND 在同材质竞品中略高，缺价值支撑","suggest":"详情补充克重与工艺差异，强化价值感"},
      {"item_code":"B4-4","item_name":"优惠信息","status":"na","desc":"M1阶段无法落地优惠，不评","suggest":"无"}]},
    {"dim_code":"B5","dim_name":"卖点/详情文案","weight":12,"dim_score":6.0,"weighted_score":7.2,"board_status":"scored","items":[
      {"item_code":"B5-1","item_name":"卖点与参数支撑","status":"warning","desc":"「全天候透气不闷汗」在SPU中无透气性参数支撑","suggest":"删除或改为「弹力透气面料」等可支撑表述"}]},
    {"dim_code":"B6","dim_name":"SKU/规格","weight":9,"dim_score":8.5,"weighted_score":7.65,"board_status":"scored","items":[
      {"item_code":"B6-1","item_name":"规格完整性","status":"ok","desc":"M/L/XL × 黑/肤色 共6个SKU","suggest":"无"}]},
    {"dim_code":"B7","dim_name":"信任信息","weight":11,"dim_score":6.0,"weighted_score":6.6,"board_status":"partial","items":[
      {"item_code":"B7-1","item_name":"评价与评分","status":"na","desc":"M1阶段无评价，不评","suggest":"上架后优先积累首批真实评价"},
      {"item_code":"B7-5","item_name":"店铺信息","status":"warning","desc":"未在详情页体现店铺可信度信号","suggest":"补充店铺说明或保障标签"}]},
    {"dim_code":"B8","dim_name":"商品信息一致性","weight":10,"dim_score":6.0,"weighted_score":6.0,"board_status":"scored","items":[
      {"item_code":"B8-3","item_name":"图文↔SPU","status":"warning","desc":"detail_3面料成分与SPU不一致（同B2-2，同源缺陷）","suggest":"与B2-2一并修正后复核"},
      {"item_code":"B8-5","item_name":"达人/视频匹配","status":"na","desc":"暂无达人内容，不评","suggest":"无"}]},
    {"dim_code":"B9","dim_name":"履约与售后","weight":8,"dim_score":8.0,"weighted_score":6.4,"board_status":"partial","items":[
      {"item_code":"B9-2","item_name":"退换政策","status":"ok","desc":"7天无理由退换已写明","suggest":"无"},
      {"item_code":"B9-4","item_name":"运费","status":"na","desc":"M1真实运费未定，不评","suggest":"无"}]}
  ],
  "issues": [
    {"board_code":"B2","sub_item":"B2-2 图文一致性","severity":"中","problem":"detail_3标注锦纶85%/氨纶15%，SPU为80%/20%","fix":"重出detail_3，面料成分对齐SPU"},
    {"board_code":"B8","sub_item":"B8-3 图文↔SPU","severity":"中","problem":"与B2-2同源，图内参数与SPU冲突","fix":"与B2-2一并修正后复核"},
    {"board_code":"B3","sub_item":"B3-5 夸大与违禁","severity":"低","problem":"标题含「超强收腹」，夸大但未违禁","fix":"改为「高腰收腹」"},
    {"board_code":"B5","sub_item":"B5-1 卖点与参数支撑","severity":"低","problem":"「全天候透气不闷汗」无参数支撑","fix":"改为可支撑表述或补充透气参数"}
  ],
  "optimization_suggest_top": [
    "重出详情图detail_3，面料成分统一为锦纶80%/氨纶20%（同时消除B2-2与B8-3）",
    "标题「超强收腹」降为「高腰收腹」，规避夸大表述（B3-5）",
    "卖点「全天候透气不闷汗」改为有据可依的表述（B5-1）",
    "补一张同角度前后对比图，强化收腹效果可视化（B1-3）",
    "【上架后建设】上架后优先积累首批真实评价与买家秀，当前B7-1/B7-2为N/A未计分"
  ],
  "forbidden_check_result": {"has_forbidden": false, "words": []},
  "na_items": ["B4-4 优惠信息", "B7-1 评价与评分", "B7-2 买家秀", "B8-5 达人/视频匹配", "B9-4 运费"]
}

分数核对：
板块加权 12.8+6.5+9.8+7.0+7.2+7.65+6.6+6.0+6.4 = 69.95 ≈ 70
角色加权 0.25×70+0.15×66+0.20×73+0.15×71+0.25×67.33 = 69.5
偏差 0.5 分，未超 5 分阈值，无需额外说明
