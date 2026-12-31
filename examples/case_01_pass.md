> **历史样例声明（v0.3 口径）**：本文件早于 v0.4 的 9×7 多角色板块矩阵与 v0.5.2 硬错误定级，`role_scores` 使用旧全局权重、缺少 `schema_version` / `grading_basis` / `hard_error_summary` / `priority_basis` / `dispute_status` / `confirmation_package` / `role_board_reviews` / `user_coverage`，**仅作历史回归与结构演进参考，禁止作为当前输出格式模仿**，也无法通过 `scripts/validate_report.py`。当前格式契约以 `skill.json` 的 `output_schema` 为准，现行样例见 `case_04_m2_yeoreo.md`。

【样例1：PASS 通过】
模式：M1 上架前预评审
入参摘要：
site_code: VN
review_mode: M1
review_role: 运营初审
SPU00108 塑身收腹高腰内裤（锦纶80%+氨纶20%，M/L/XL，黑/肤色，120g，成本42,000 VND）
标题、属性、SKU、图文标注全部与SPU一致；素材白底无水印；类目正确；无违禁词；
拟售价129,000 VND；评价与优惠项按M1口径判N/A

输出JSON：
{
  "review_summary": "信息与素材全部对齐SPU，主图与标题扎实，仅需微调后即可上架；评价与优惠按M1口径不计分",
  "grade": "PASS",
  "conclusion": "可进入上架准备",
  "score_total": 86,
  "mode": "M1",
  "role_scores": [
    {"role_code":"O","role_name":"专业跨境运营","weight":25,"score":88,"focus_comment":"价格带与竞品匹配，标题核心词覆盖到位，具备起量条件"},
    {"role_code":"A","role_name":"AI内容与逻辑审查","weight":15,"score":86,"focus_comment":"图文参数与SPU逐项对齐，无逻辑冲突"},
    {"role_code":"T","role_name":"TikTok官方视角","weight":20,"score":85,"focus_comment":"无违禁词、无诱导话术、素材无水印，类目正确"},
    {"role_code":"D","role_name":"达人视角","weight":15,"score":87,"focus_comment":"穿脱对比直观，有明确展示动作，好拍好讲"},
    {"role_code":"U1","role_name":"用户组-冲动型","weight":null,"score":90,"focus_comment":"首图吸睛，价格锚点清晰，容易冲动下单"},
    {"role_code":"U2","role_name":"用户组-理性比价型","weight":null,"score":84,"focus_comment":"尺码表与材质标注齐全，可自行比对"},
    {"role_code":"U3","role_name":"用户组-售后敏感型","weight":null,"score":83,"focus_comment":"详情页写清7天退换，信任成本低"},
    {"role_code":"U","role_name":"用户组","weight":25,"score":85.7,"focus_comment":"U=(90+84+83)/3=85.67"}
  ],
  "dimensions": [
    {"dim_code":"B1","dim_name":"主图","weight":16,"dim_score":9.0,"weighted_score":14.4,"board_status":"scored","items":[
      {"item_code":"B1-1","item_name":"首图规范","status":"ok","desc":"白底、无水印、主体占比约65%","suggest":"无"},
      {"item_code":"B1-6","item_name":"视觉吸引力","status":"ok","desc":"穿着对比一目了然，同类中辨识度好","suggest":"无"}]},
    {"dim_code":"B2","dim_name":"详情图","weight":10,"dim_score":8.5,"weighted_score":8.5,"board_status":"scored","items":[
      {"item_code":"B2-1","item_name":"信息完整性","status":"ok","desc":"材质、尺码、场景、售后均覆盖","suggest":"无"},
      {"item_code":"B2-2","item_name":"图文一致性","status":"ok","desc":"图内OCR标注与SPU完全一致","suggest":"无"}]},
    {"dim_code":"B3","dim_name":"标题","weight":14,"dim_score":9.0,"weighted_score":12.6,"board_status":"scored","items":[
      {"item_code":"B3-1","item_name":"核心词覆盖","status":"ok","desc":"「塑身内裤」「高腰收腹」均在标题前段","suggest":"无"},
      {"item_code":"B3-5","item_name":"夸大与违禁","status":"ok","desc":"无绝对化用语与功效承诺","suggest":"无"}]},
    {"dim_code":"B4","dim_name":"价格与优惠","weight":10,"dim_score":8.0,"weighted_score":8.0,"board_status":"partial","items":[
      {"item_code":"B4-1","item_name":"价格表达清晰度","status":"ok","desc":"129,000 VND 呈现清晰","suggest":"无"},
      {"item_code":"B4-2","item_name":"价格与价值匹配","status":"ok","desc":"与材质克重、竞品价格带相符","suggest":"无"},
      {"item_code":"B4-3","item_name":"价格逻辑","status":"ok","desc":"高于成本，无倒挂","suggest":"无"},
      {"item_code":"B4-4","item_name":"优惠信息","status":"na","desc":"M1阶段无法落地优惠，不评","suggest":"无"}]},
    {"dim_code":"B5","dim_name":"卖点/详情文案","weight":12,"dim_score":8.5,"weighted_score":10.2,"board_status":"scored","items":[
      {"item_code":"B5-1","item_name":"卖点与参数支撑","status":"ok","desc":"每条卖点均有材质或版型依据","suggest":"无"}]},
    {"dim_code":"B6","dim_name":"SKU/规格","weight":9,"dim_score":9.0,"weighted_score":8.1,"board_status":"scored","items":[
      {"item_code":"B6-1","item_name":"规格完整性","status":"ok","desc":"M/L/XL × 黑/肤色 共6个SKU，齐全","suggest":"无"}]},
    {"dim_code":"B7","dim_name":"信任信息","weight":11,"dim_score":8.0,"weighted_score":8.8,"board_status":"partial","items":[
      {"item_code":"B7-1","item_name":"评价与评分","status":"na","desc":"M1阶段无评价，不评","suggest":"上架后优先积累首批真实评价"},
      {"item_code":"B7-3","item_name":"售后政策展示","status":"ok","desc":"7天无理由退换写在详情末屏，易找","suggest":"无"}]},
    {"dim_code":"B8","dim_name":"商品信息一致性","weight":10,"dim_score":9.0,"weighted_score":9.0,"board_status":"scored","items":[
      {"item_code":"B8-2","item_name":"属性↔SPU","status":"ok","desc":"材质、尺码、颜色、克重四项一致","suggest":"无"},
      {"item_code":"B8-5","item_name":"达人/视频匹配","status":"na","desc":"暂无达人内容，不评","suggest":"无"}]},
    {"dim_code":"B9","dim_name":"履约与售后","weight":8,"dim_score":8.5,"weighted_score":6.8,"board_status":"partial","items":[
      {"item_code":"B9-1","item_name":"发货时效说明","status":"ok","desc":"标注48小时内发货","suggest":"无"},
      {"item_code":"B9-4","item_name":"运费","status":"na","desc":"M1真实运费未定，不评","suggest":"无"}]}
  ],
  "issues": [],
  "optimization_suggest_top": [
    "标题「高腰收腹塑身内裤 女士无痕紧身提臀」可在末尾补一个尺寸词，覆盖更长的搜索短语",
    "【上架后建设】上架后优先积累首批真实评价与买家秀，当前B7-1/B7-2为N/A未计分"
  ],
  "forbidden_check_result": {"has_forbidden": false, "words": []},
  "na_items": ["B4-4 优惠信息", "B7-1 评价与评分", "B7-2 买家秀", "B8-5 达人/视频匹配", "B9-4 运费"]
}

分数核对：
板块加权 14.4+8.5+12.6+8.0+10.2+8.1+8.8+9.0+6.8 = 86.4 ≈ 86
角色加权 0.25×88+0.15×86+0.20×85+0.15×87+0.25×85.67 = 86.4
两者一致，无偏差说明
