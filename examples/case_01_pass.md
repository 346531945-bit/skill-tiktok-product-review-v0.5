【样例1：PASS 通过】
入参摘要：
site_code: VN
review_role: 运营初审
SPU、Listing标题SKU参数全部匹配，素材无极限词，类目选择正确

输出JSON：
{
  "review_summary": "商品信息与SPU基准一致，素材合规，类目匹配，评审通过",
  "grade": "PASS",
  "score_total": 88,
  "dimensions": [
    {
      "dim_code": "A",
      "dim_name": "素材合规与内容规范",
      "dim_score": 44,
      "items": [
        {"item_code":"A1","item_name":"主图规范","status":"ok","desc":"主图干净无水印，文字占比合规，排序正常","suggest":"无"}
      ]
    },
    {
      "dim_code": "B",
      "dim_name": "商品信息一致性",
      "dim_score": 44,
      "items": [
        {"item_code":"B1","item_name":"商品标题","status":"ok","desc":"标题和SPU标准名称一致，无夸大描述","suggest":"无"}
      ]
    }
  ],
  "optimization_suggest_top": ["持续维护SPU标准文案库，减少录入不一致问题"],
  "forbidden_check_result": {"has_forbidden": false, "words": []}
}
