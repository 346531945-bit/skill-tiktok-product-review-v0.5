【样例2：WARN 警告】
入参摘要：
site_code: PH
review_role: 素材评审
标题基本一致，附图OCR标注尺寸和SPU标准尺寸存在轻微偏差，无违禁词

输出JSON：
{
  "review_summary": "整体信息匹配，但附图中标注尺寸和SPU基准存在不一致，建议修改素材后复核",
  "grade": "WARN",
  "score_total": 72,
  "dimensions": [
    {
      "dim_code": "A",
      "dim_name": "素材合规与内容规范",
      "dim_score": 32,
      "items": [
        {"item_code":"A1","item_name":"主图规范","status":"ok","desc":"主图格式合规","suggest":"无"}
      ]
    },
    {
      "dim_code": "B",
      "dim_name": "商品信息一致性",
      "dim_score": 40,
      "items": [
        {"item_code":"B7","item_name":"素材图文标注","status":"warning","desc":"图片文字标注尺寸和SPU参数不一致","suggest":"修改图片上标注的尺寸，对齐SPU标准参数"}
      ]
    }
  ],
  "optimization_suggest_top": ["素材制作完成前对照SPU参数二次校验图文文字"],
  "forbidden_check_result": {"has_forbidden": false, "words": []}
}
