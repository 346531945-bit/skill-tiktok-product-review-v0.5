# TikTok商品链接多角色评审 Skill V0.3
Qemay ERP AI Studio 内置Skill，面向TikTok Shop东南亚站点商品上架自动化评审。

## ✅ V0.3 更新记录
- B板块名称调整为【商品信息一致性】
- M1阶段关闭优惠、折扣相关评审项，不参与计分、不输出校验
- 标准化Skill包结构，支持Qemay ERP AI Studio直接导入绑定模型
- 支持5种评审角色，差异化评审重点

## 📁 目录说明
- skill.json：Skill元信息、入参出参Schema、运行配置（ERP加载入口）
- prompt.md：评审规则、角色逻辑、打分规则
- examples/：测试样例，用于调试对齐输出格式

## 📥 入参说明
| 参数 | 说明 |
|---|---|
| site_code | 站点编码 VN / PH / MY / TH / SG / ID |
| product_spu_info | ERP产品库SPU基准信息 |
| listing_data | TikTok上架商品表单数据 |
| media_list | 图片、短视频素材+OCR识别文字 |
| category_info | 类目信息、类目禁词规范 |
| review_role | 评审角色：运营初审 / 素材评审 / 合规评审 / 采购核验 / 终审 |

## 📤 输出
标准JSON结构：评审总结、结果等级PASS/WARN/REJECT、总分、各维度明细、优先整改建议、违禁校验结果

## ⚠️ 限制说明
M1版本不校验优惠活动、优惠券相关内容；开关 enable_m1_discount_check 预留，后续版本开启。
