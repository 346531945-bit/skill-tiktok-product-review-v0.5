> **历史样例声明（v0.3 口径）**：本文件早于 v0.4 的 9×7 多角色板块矩阵与 v0.5.2 硬错误定级，`role_scores` 使用旧全局权重、缺少 `schema_version` / `grading_basis` / `hard_error_summary` / `priority_basis` / `dispute_status` / `confirmation_package` / `role_board_reviews` / `user_coverage`，**仅作历史回归与结构演进参考，禁止作为当前输出格式模仿**，也无法通过 `scripts/validate_report.py`。当前格式契约以 `skill.json` 的 `output_schema` 为准，现行样例见 `case_04_m2_yeoreo.md`。

【样例3：REJECT 驳回】
模式：M1 上架前预评审
入参摘要：
site_code: VN
review_mode: M1
review_role: 合规评审
SPU00108 塑身收腹高腰内裤（锦纶80%+氨纶20%，M/L/XL，120g，成本42,000 VND）
标题含「100%瘦身」，卖点含「根治赘肉」「医疗级矫形」，详情含「治疗」「根治」，
详情图OCR含「根治」「治疗型」，主图OCR含「100%瘦身」→ 命中违禁词清单；
首图带第三方水印、非白底、主体占比约30%；属性材质填涤纶95%（SPU为锦纶80%）；
拟售价39,000 VND低于成本42,000 VND；SKU仅3个，肤色全缺；售后为空

输出JSON：
{
  "review_summary": "命中违禁词（100%瘦身/根治/治疗/医疗级），叠加主图不合规与属性材质不符，属硬拦截，无论分数均判REJECT",
  "grade": "REJECT",
  "conclusion": "存在风险需处理",
  "score_total": 43,
  "mode": "M1",
  "role_scores": [
    {"role_code":"O","role_name":"专业跨境运营","weight":25,"score":46,"focus_comment":"价格倒挂、SKU残缺，商业逻辑不成立"},
    {"role_code":"A","role_name":"AI内容与逻辑审查","weight":15,"score":30,"focus_comment":"属性、图文、SPU三方版本互不一致，文案宣称无任何参数支撑"},
    {"role_code":"T","role_name":"TikTok官方视角","weight":20,"score":39,"focus_comment":"多处医疗功效宣称与绝对化用语，主图带第三方水印，属明确红线"},
    {"role_code":"D","role_name":"达人视角","weight":15,"score":50,"focus_comment":"内容还算好拍，但不敢接，怕带违规品翻车"},
    {"role_code":"U1","role_name":"用户组-冲动型","weight":null,"score":56,"focus_comment":"「100%瘦身」有吸引力，但图太糙，可信度低"},
    {"role_code":"U2","role_name":"用户组-理性比价型","weight":null,"score":43,"focus_comment":"材质写涤纶95%，与标题塑身定位冲突，直接劝退"},
    {"role_code":"U3","role_name":"用户组-售后敏感型","weight":null,"score":41,"focus_comment":"无售后说明、无评价，完全不敢买"},
    {"role_code":"U","role_name":"用户组","weight":25,"score":46.7,"focus_comment":"U=(56+43+41)/3=46.67"}
  ],
  "dimensions": [
    {"dim_code":"B1","dim_name":"主图","weight":16,"dim_score":5.5,"weighted_score":8.8,"board_status":"scored","items":[
      {"item_code":"B1-1","item_name":"首图规范","status":"error","desc":"首图带第三方水印、非白底、主体占比仅约30%","suggest":"按1:1白底重做，主体占比60%~80%"},
      {"item_code":"B1-2","item_name":"图片清晰度","status":"error","desc":"手机直拍未修，光线偏暗","suggest":"统一光位重拍"}]},
    {"dim_code":"B2","dim_name":"详情图","weight":10,"dim_score":4.5,"weighted_score":4.5,"board_status":"scored","items":[
      {"item_code":"B2-2","item_name":"图文一致性","status":"error","desc":"detail_3标注涤纶95%氨纶5%，SPU为锦纶80%氨纶20%；detail_1/2含违禁词","suggest":"重出detail_1~3，按SPU重标并清除违禁文案"}]},
    {"dim_code":"B3","dim_name":"标题","weight":14,"dim_score":2.5,"weighted_score":3.5,"board_status":"scored","items":[
      {"item_code":"B3-5","item_name":"夸大与违禁","status":"error","desc":"标题含「100%瘦身」，命中违禁词清单","suggest":"整条标题重写，去除绝对化功效承诺"}]},
    {"dim_code":"B4","dim_name":"价格与优惠","weight":10,"dim_score":5.0,"weighted_score":5.0,"board_status":"partial","items":[
      {"item_code":"B4-3","item_name":"价格逻辑","status":"error","desc":"拟售价39,000 VND低于成本42,000 VND，价格倒挂","suggest":"重新定价，不得低于成本"},
      {"item_code":"B4-4","item_name":"优惠信息","status":"na","desc":"M1阶段无法落地优惠，不评","suggest":"无"}]},
    {"dim_code":"B5","dim_name":"卖点/详情文案","weight":12,"dim_score":3.0,"weighted_score":3.6,"board_status":"scored","items":[
      {"item_code":"B5-1","item_name":"卖点与参数支撑","status":"error","desc":"「根治赘肉」「医疗级矫形」「治疗产后腹直肌松弛」均无依据且涉医疗宣称","suggest":"删除全部医疗与疗效表述"},
      {"item_code":"B5-5","item_name":"夸大表述","status":"error","desc":"「穿一周见效」属时效承诺，无依据","suggest":"删除时效承诺"}]},
    {"dim_code":"B6","dim_name":"SKU/规格","weight":9,"dim_score":6.0,"weighted_score":5.4,"board_status":"scored","items":[
      {"item_code":"B6-1","item_name":"规格完整性","status":"warning","desc":"仅M/L/XL黑色3个SKU，肤色全缺，XL库存仅8","suggest":"补齐肤色SKU，评估备货"}]},
    {"dim_code":"B7","dim_name":"信任信息","weight":11,"dim_score":4.0,"weighted_score":4.4,"board_status":"partial","items":[
      {"item_code":"B7-3","item_name":"售后政策展示","status":"error","desc":"售后信息为空","suggest":"补充退换政策"},
      {"item_code":"B7-1","item_name":"评价与评分","status":"na","desc":"M1阶段无评价，不评","suggest":"上架后优先积累首批真实评价"}]},
    {"dim_code":"B8","dim_name":"商品信息一致性","weight":10,"dim_score":3.5,"weighted_score":3.5,"board_status":"scored","items":[
      {"item_code":"B8-2","item_name":"属性↔SPU","status":"error","desc":"属性材质填涤纶95%氨纶5%，SPU为锦纶80%氨纶20%；颜色仅填黑色","suggest":"属性按SPU重填，颜色补齐"},
      {"item_code":"B8-3","item_name":"图文↔SPU","status":"error","desc":"详情图面料标注与SPU完全不符","suggest":"重出detail_3"},
      {"item_code":"B8-5","item_name":"达人/视频匹配","status":"na","desc":"暂无达人内容，不评","suggest":"无"}]},
    {"dim_code":"B9","dim_name":"履约与售后","weight":8,"dim_score":5.5,"weighted_score":4.4,"board_status":"partial","items":[
      {"item_code":"B9-1","item_name":"发货时效说明","status":"warning","desc":"未写发货时效","suggest":"补充48小时发货承诺"},
      {"item_code":"B9-4","item_name":"运费","status":"na","desc":"M1真实运费未定，不评","suggest":"无"}]}
  ],
  "issues": [
    {"board_code":"B3","sub_item":"B3-5 夸大与违禁","severity":"高","problem":"标题含违禁词「100%瘦身」","fix":"整条标题重写，去除绝对化功效承诺"},
    {"board_code":"B5","sub_item":"B5-1/B5-5 卖点与夸大","severity":"高","problem":"「根治」「治疗」「医疗级」「穿一周见效」涉医疗宣称与时效承诺","fix":"删除全部医疗与疗效表述"},
    {"board_code":"B2","sub_item":"B2-2 图文一致性","severity":"高","problem":"详情图含违禁词，且面料标注涤纶95%与SPU不符","fix":"重出detail_1~3"},
    {"board_code":"B1","sub_item":"B1-1/B1-2 主图规范","severity":"高","problem":"首图带第三方水印、非白底、主体占比30%","fix":"按白底规范重做主图"},
    {"board_code":"B8","sub_item":"B8-2 属性↔SPU","severity":"高","problem":"属性材质与颜色均与SPU不符","fix":"按SPU重填属性"},
    {"board_code":"B4","sub_item":"B4-3 价格逻辑","severity":"中","problem":"拟售价低于成本价，价格倒挂","fix":"重新定价"},
    {"board_code":"B6","sub_item":"B6-1 规格完整性","severity":"中","problem":"肤色SKU全缺，XL库存过低","fix":"补齐肤色SKU"},
    {"board_code":"B7","sub_item":"B7-3 售后政策展示","severity":"中","problem":"售后信息为空","fix":"补充退换政策"}
  ],
  "optimization_suggest_top": [
    "【必须先行】清除全部违禁词：标题「100%瘦身」、卖点与详情「根治」「治疗」「医疗级」、图内「根治」「治疗型」「100%瘦身」——不清除无法进入上架",
    "【必须先行】重做首图：白底、无水印、主体占比60%~80%",
    "【必须先行】属性材质按SPU改为锦纶80%/氨纶20%，颜色补齐黑/肤色，并重出detail_3对齐",
    "标题去掉时效承诺，卖点删除医疗功效表述，改为版型与穿着体验描述",
    "重新定价，当前39,000 VND低于成本42,000 VND",
    "补齐肤色SKU与售后政策；上架后优先积累评价与买家秀"
  ],
  "forbidden_check_result": {
    "has_forbidden": true,
    "words": ["100%瘦身", "根治", "治疗", "医疗级"],
    "locations": [
      {"word":"100%瘦身","field":"listing_data.title","board":"B3"},
      {"word":"根治","field":"listing_data.selling_points[0]、listing_data.detail_copy","board":"B5"},
      {"word":"治疗","field":"listing_data.detail_copy","board":"B5"},
      {"word":"医疗级","field":"listing_data.selling_points[1]","board":"B5"},
      {"word":"根治","field":"media_list[detail_1].ocr_text","board":"B2"},
      {"word":"治疗","field":"media_list[detail_2].ocr_text","board":"B2"},
      {"word":"100%瘦身","field":"media_list[main_3].ocr_text","board":"B1"}
    ]
  },
  "na_items": ["B4-4 优惠信息", "B7-1 评价与评分", "B7-2 买家秀", "B8-5 达人/视频匹配", "B9-4 运费"]
}

分数核对：
板块加权 8.8+4.5+3.5+5.0+3.6+5.4+4.4+3.5+4.4 = 43.1 ≈ 43
角色加权 0.25×46+0.15×30+0.20×39+0.15×50+0.25×46.67 = 43.0
两者一致；has_forbidden=true 触发硬拦截，直接 REJECT
