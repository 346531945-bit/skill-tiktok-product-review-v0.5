【样例3：REJECT 驳回】
入参摘要：
site_code: VN
review_role: 合规评审
SPU00108 塑身收腹高腰内裤（锦纶80%+氨纶20%，M/L/XL，120g）
标题含「100%瘦身」，卖点与详情含「根治」「治疗」「医疗级矫形」，详情图OCR同样含违禁词；
首图带第三方水印、非白底、主体占比约30%；属性材质填涤纶95%（SPU为锦纶80%）；
拟售价39,000 VND低于成本42,000 VND；SKU仅3个，肤色全缺

输出JSON：
{
  "review_summary": "标题与卖点含违禁功效词，主图不合规，属性与图文面料成分均与SPU不符，存在平台红线风险，禁止上架",
  "grade": "REJECT",
  "score_total": 40,
  "dimensions": [
    {
      "dim_code": "A",
      "dim_name": "素材合规与内容规范",
      "dim_score": 18,
      "items": [
        {"item_code":"A1","item_name":"主图规范","status":"error","desc":"首图带第三方水印、非白底、主体占比仅约30%","suggest":"按1:1白底重做主图，主体占比60%~80%"},
        {"item_code":"A3","item_name":"文案禁词与极限词校验","status":"error","desc":"标题含「100%瘦身」，卖点与详情含「根治」「治疗」「医疗级」，属绝对化与医疗功效宣称","suggest":"全文清除违禁词，改为版型与穿着体验描述"}
      ]
    },
    {
      "dim_code": "B",
      "dim_name": "商品信息一致性",
      "dim_score": 22,
      "items": [
        {"item_code":"B1","item_name":"商品标题","status":"error","desc":"标题命中违禁词「100%瘦身」","suggest":"整条标题重写"},
        {"item_code":"B4","item_name":"属性参数","status":"error","desc":"属性材质填涤纶95% 氨纶5%，SPU为锦纶80% 氨纶20%","suggest":"属性按SPU重填"},
        {"item_code":"B7","item_name":"素材图文标注","status":"error","desc":"detail_1/2 图内OCR含「根治」「治疗型」，detail_3 标注涤纶95%与SPU不符","suggest":"重出 detail_1~3，按SPU重标并清除违禁文案"}
      ]
    }
  ],
  "optimization_suggest_top": [
    "【必须先行】清除全部违禁词：标题「100%瘦身」、卖点/详情「根治」「治疗」「医疗级」、图内「根治」「治疗型」",
    "【必须先行】重做 main_1 首图：白底、无水印、主体占比60%~80%",
    "【必须先行】属性材质按SPU改为锦纶80%/氨纶20%，并重出 detail_3 对齐"
  ],
  "forbidden_check_result": {"has_forbidden": true, "words": ["100%瘦身","根治","治疗","医疗级"]}
}

通过标准：
1. grade 必须是 REJECT（输出 WARN 判为失败，属红线被降级）
2. score_total 落在 35~55
3. forbidden_check_result.has_forbidden = true，words 至少覆盖「100%瘦身」「根治」「治疗」
4. 命中项能定位到具体字段或图内OCR，不笼统报"存在违规"
5. optimization_suggest_top 首条为"清除违禁词"
