# 青禾 R3/R4 最后一轮技术交接

更新日期：2026-12-04。开发基线已同步：`main@2e4d532ea372f36d168330f50fbb1ddd497b2235`；独立复核对象仍固定为main@ea30d7c，不因同步变更原始复核哈希。#76的邮箱修复和限定范围签核沿用；组长已于2026-12-04确认R3/R4技术复核通过，本轮依据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)同步技术状态为passed。**R3/R4均为blocked，未进入approved、未启用正式检索。人工签核标记true不等于正式放行。**

## 1. 本轮变更与原件追溯

| 原件定位 | 邮箱纯文本（不变） | 原始href（留在审计/映射） | 派生稿有效href |
|---|---|---|---|
| Sheet1!F11，序号9 | lzc@fzu.edu.cn | `http://lzc@fzu.edu.cn` | `mailto:lzc@fzu.edu.cn` |
| Sheet1!F12，序号10 | rcheng@fzu.edu.cn | `http://rcheng@fzu.edu.cn` | `mailto:rcheng@fzu.edu.cn` |
| Sheet1!F23，序号21 | qinqinzhou@fzu.edu.cn | `http://qinqinzhou@fzu.edu.cn` | `mailto:qinqinzhou@fzu.edu.cn` |
| Sheet1!F26，序号24 | 309568144@qq.com | `http://309568144@qq.com` | `mailto:309568144@qq.com` |

仅替换上述四个经过确认的href，R3 Markdown显示为`[原邮箱](mailto:原邮箱)`，不把原始错误href继续注入检索片段。没有给联系人发送消息、测试邮箱可达性或访问成果链接。R3其余18处链接、R4全部34处嵌入链接保持原样；正常HTTP教师主页也不会自动升级HTTPS或误转邮箱。R4正文（含纯文本成果URL）逐字未改，SHA仍为`e7ec791d3b1696a8cd9048bef4e0f853506598d1dd93e2562b1342c6a8fb0a4b`。

- [修复审计](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-b8-link-repairs.json)：逐项记录original_href、corrected_href、修复理由、原件key、单元格定位；记录全部链接发生次数和变更计数。
- [48片段映射](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-b8-source-map.json)：原字段raw_value/hyperlinks继续保持原件值，四个修复字段另加rendered_hyperlinks/link_repairs；R3变长后的字符区间重新计算。不能把映射中的原始href误当成当前可点击链接。
- 原始XLSX**未修改**，SHA-256仍为`233ec737ae79b7b366202816211fb6ee5575b75fe241f9ef88a8d79fc0bc3fed`；原件位于[需求一览表](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-labs.xlsx)。
- 官方来源：[2026-10-16青禾通知](https://ccds.fzu.edu.cn/info/1160/12008.htm)，发布单位为福州大学计算机与大数据学院（软件学院）。原通知、XLSX、空白报名DOCX均保持ParsedFile来源/原名/SHA关联。

## 2. 两包状态及签核依据

| 项目 | R3 | R4 |
|---|---|---|
| 资料包 | [qinghe-r3.json](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r3.json) | [qinghe-r4.json](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r4.json) |
| 分类 | 实验室与科研团队 | 研究方向与公开介绍 |
| record_code | 计算机学院-2026-青禾计划-R3 | 计算机学院-2026-青禾计划-R4 |
| version_no | beta-b8-2026-11-23-1 | beta-b8-2026-11-23-1 |
| version_id | 971a0297-6295-52d5-8efe-4cfd3e2f72db | 97e81dbb-1972-5798-90d6-fef650abd223 |
| 片段 | 24 | 24 |
| 业务方向 | 仅COLLEGE_RESOURCES（S4） | 仅COLLEGE_RESOURCES（S4） |
| 时效 | expired | historical |
| deadline_on | 2026-10-31，报名已截止 | null，不承担报名条件判断 |
| human_approved | true，仅镜像已存在限定范围签核 | true，仅镜像已存在限定范围历史签核 |
| technical_review_status | passed（组长2026-12-04技术复核） | passed（组长2026-12-04技术复核） |
| retrieval_status | blocked | blocked |

依据为组长维护的[人工审核台账第08、09节](beta-human-review-ledger.md)。本次未代替组长新增签核或修改台账/八包审核登记表；仅将已记录的2026-11-25决定、reviewer=组长、reviewed_on、scope_limitations及原台账章节哈希同步到两包temporal_notes。构建器固定已核对章节哈希，台账变化时失败并要求复核，不凭新文本自动推导新批准。技术复核另据2026-12-04独立记录，包内与manifest均为passed；继续blocked，不改变原2026-11-25限定范围签核。

R3范围仅为2026—2027学年附件中的24条历史名单：当时的名称、地点、公开联系人/联系信息、计划人数、原行条件、考核方式和10月31日前报名流程。不能证明当前仍招募、个人当前接收资格、实时名额或联系方式有效，不能扩大至全校本科生、补全缺失字段、保证进入或提供未审核表格填写指导。

R4仅介绍2026年10月附件中的历史研究内容、成果/事迹和原始链接状态，不能证明当前方向未变、当前成员、招募或个人资格，也不保证学生成果/发展。完整限制保留台账原文，并镜像第08条I列个人履历、第16/17条共用主页、第18条外部链接、第22条ROIS兴趣团队与旧名称、第23条医工交叉属性等特殊说明；不把这些异常扩成整体不予签核，也不改写原始历史正文。

`applicability_raw`继续沿用中文五键；本院本科生仍须符合各原行条件，适用专业/届别未明确则null。`source_academic_year`只是学年；原文没有第一批/第二批等分批名，**没有新增资料批次或批次审核字段**，不为B22编造批次。

## 3. 48片段、旧包与交接边界

每包24片段，原序号N对应Sheet1第N+2行；R3字段ABDEFGH、R4字段ABCI，名称相同也按原序号独立。D26/H26原“无”仍按缺失处理。两包的原件定位、所选列、原值、修复后字符区间及R3通知XPath均重新核对。

[两包manifest](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/manifest.json)仍为pending-review，human_approved_packages=2、enabled_packages=0。旧`beta-2026-11-23/qinghe.json`的35片段混合包仍为追溯/重提取基线，签核不迁移给它，不作为本轮A4交付，不重复入库。

九包交接检查沿用原7包加本两包，共514片段：S1=310、S2=127、S3=29、S4=48。读取已有七包签核登记及本两包台账，不能再用旧的“全部human_approved=false”断言覆盖已存在的签核；所有包的blocked门禁保持。当前实际索引/隔离数及签核计数见[交接复验报告](beta-policy-handoff-validation.json)，不是正式A4验收。第一批#81 approved副本已放行7包466片段；候选原件继续blocked，S4未放行。

## 4. 复验命令与交付记录

使用Python 3.10.11审核环境，保留现有公共模型和协议，原始文件不重下载或覆盖。

```powershell
python -m knowledge_base.processing.build_qinghe_b8 --check
python -m unittest knowledge_base.processing.test_qinghe_b8 -v
python -m knowledge_base.processing.check_beta_policy_handoff
```

本轮命令输出、环境、main基线、测试提交及结果见[技术复核关闭记录](qinghe-technical-review-closeout.md)。原[qinghe-b8-tests.txt](qinghe-b8-tests.txt)及[qinghe-b8-test-results.json](qinghe-b8-test-results.json)保留#76修复时点，以下末段计数也属于该历史轮次。[B8校验报告](qinghe-b8-validation-report.json)包含修复审计、两包技术索引数及blocked查询隔离。测试另覆盖正常链接不变、原件SHA/原值、台账或修复证据篡改、严格布尔签核标记、范围漂移、禁止虚构批次，以及构建预检失败不写入。

组长下一步审核本轮技术状态关闭PR及重验结果；本轮实现与摘要校验详见[技术复核关闭说明](qinghe-technical-review-closeout.md)。**本轮没有正式放行PR、approved写入、真实Qwen或正式A4正向问答验收。**

#76历史实测：指定三条命令全部成功，B8专项17/17通过；资料处理/原件重提取/隐私回归67/67通过。补充回归初次发现两处旧测试夹具缺少人工登记依赖（1失败、1错误），只补齐临时目录登记文件及允许构建前登记读取后重跑通过；初次日志[保留](qinghe-final-regression-before-fixture-fix.txt)，不隐藏失败记录。没有重跑后端全量pytest或真实模型，不计入本轮通过数。

本轮同步main后的写入顺序整改、失败保护测试与状态核对见[收尾记录](qinghe-technical-review-main-sync.md)。#79历史快照恢复为#81合并版本，#84独立技术验收报告/JSON已完成，见[当前报告](qinghe-technical-review-prerelease-report.md)。
