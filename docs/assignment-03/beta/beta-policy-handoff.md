# Beta 候选资料技术交接

**2026-12-04当前交接状态：第一批7包466片段已由#81正式放行至approved，enabled_packages=7、approved_packages=7。pending-review九个候选原件仍blocked；青禾R3/R4技术复核passed、human_approved=true，但尚未获正式放行授权，S4正式检索及枚举均0。旧青禾35片段混合包仍false/blocked，不能加载。**

同步基线：`main@2e4d532ea372f36d168330f50fbb1ddd497b2235`。当前入口：[第一批正式放行验收报告](kb-batch1-release-report.md)、[正式manifest](../../../knowledge_base/processed/alpha/approved/manifest.json)、[审核清单](beta-policy-approval-checklist.md)、[台账第11节正式放行记录](beta-human-review-ledger.md#11-2026-12-04第一批正式放行记录7包466片段)。#79历史报告和JSON已恢复#81合并版本；#84当前独立验收见[技术复核报告](qinghe-technical-review-prerelease-report.md)，两侧成果已整合完成。R3/R4技术通过依据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)，不扩大原限定范围。

## 1. 审核入口及唯一统计

先看[统一人工审核清单](beta-policy-approval-checklist.md)：本轮拟交接**9包、514片段**，S1=310、S2=127、S3=29、S4=48。每包列出version_id、原件/官方地址、转换稿、时效依据、适用范围、剩余限制、已签核/禁止回答范围，以及依据原记录核对的真实人工结果、审核人和日期。

组成为原批次7个非青禾包加B8 R3/R4两包。旧8包/501片段批次保留作原件核验基线，旧青禾35片段混合包**不在本轮放行清单内**，不可与新两包重复正式加载。原44条登记、原Alpha版本不重新编号或追加计算。

九个交接包均有限定范围签核，候选原件保持blocked；实际正式放行只包含#81授权的7个approved副本。R3/R4各24片段未放行，不能因技术passed绕过正式授权；#41候选技术交付与#84技术收尾均不构成新增S4放行。

## 2. 交付文件位置

| 内容 | 现有目录/文件 | 接收范围 |
|---|---|---|
| S1/S2/S3共7包、466片段 | `knowledge_base/processed/alpha/pending-review/beta-2026-11-23/` | competition、innovation、scholarship、college-scholarship、xinghuo、recommendation、retest及其texts；不含旧qinghe.json |
| S4 R3/R4两包、48片段 | `knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/` | 两包JSON、manifest及texts；[B8说明](qinghe-b8-handoff.md) |
| 原始HTML/DOCX/PDF/XLSX、来源记录、来源单元/映射 | `knowledge_base/processing/policy-review/2026-11-23/` | 全部引用原件；B8逐行/单元格映射qinghe-b8-source-map.json |
| 仍被引用的ZIP/RAR及隐私证据 | `knowledge_base/processing/policy-review/2026-11-19/` | 原同哈希附件及补查记录；不是重新下载或正式政策转换 |
| 处理/构建/检查/测试源码 | `knowledge_base/processing/` | 代码留项目原目录，不放docs |
| 本轮清单、交接及测试记录 | `docs/assignment-03/beta/` | Beta文档留本目录 |
| 正式库 | `knowledge_base/processed/alpha/approved/` | 本轮不写入；仍无正式包 |

不要只复制JSON：ParsedFile的storage_key均相对仓库根，原件和转换稿也必须保留。旧8包manifest仍用于501基线复验，**不能整份当作本轮9包名单**；9包唯一名单见审核清单及[机器可核对报告](beta-policy-handoff-validation.json)的index_results。

接口沿用DocumentPackage、DocumentMetadata、ParsedFile、ParsedChunk，不增加DTO或业务方向代码。S1—S4仅为场景，青禾只用COLLEGE_RESOURCES。字符区间针对LF/BOM归一化后的转换稿，不冒充原件页码；original_locator指向原件页/行/XPath，B8另有单元格和通知定位。

## 3. 与合并后main的兼容性及待协调

- #51：异步retrieve、同步get_document_metadata/get_parsed_chunk签名与既有实现一致。实际建立9个版本的514条离线技术索引，再用实际version_id/chunk_id检查blocked返回None；正式加载器必须跳过候选，不靠随机ID或空索引证明隔离。
- #45：青禾R3/R4的category_name分别精确匹配“实验室与科研团队”“研究方向与公开介绍”，同名记录不合并，中文五键沿用确认结果。不修改规则或测试fixture来配合资料。
- #45时点S4-01/02/03设计预期差异仅作历史背景见[审核清单第4节](beta-policy-approval-checklist.md#4-现行性与跨模块待协调)。本次不重做业务验收；不以资料签核或技术索引宣称正式问答已通过。
- 本轮仅对签核记录、包、manifest及文档做离线一致性复验，保留原有代码和资料。此前全量pytest记录与基线另见旧报告，不作本轮新测试计数。

实际时效：S1两包及校级奖学金为current；院级/星火奖学金、两份推免和R3为expired；R4为historical。四个uncertain属于签核前旧状态，本次不再作为当前状态引用。院级2026评选周期和各专项原文统计区间、推免志愿服务的组长项目解释等均按已登记的限定范围保留，不重审或改政策内容。

青禾R3的2026-10-31期限已过；R4只是2026附件历史介绍。过期招募不能证明当前招募、接收资格、实时余量或联系渠道仍有效；历史介绍不能证明当前方向未变。限定范围签核已完成，历史回答仍须正式放行及独立工作流/业务验收。**所有实际时效值保持不变，不为测试强改current。**

## 4. Python 3.10.11复现

在仓库根目录使用Python 3.10.11独立审核环境，不更改团队生产依赖。安装backend/requirements.txt、knowledge_base/processing/requirements-beta-review.txt、pytest、pytest-subtests。实际依赖版本见[环境记录](beta-policy-review-environment.json)。

```powershell
python --version  # 必须为3.10.11
python -m knowledge_base.processing.build_qinghe_b8
python -m knowledge_base.processing.build_qinghe_b8 --check
python -m unittest knowledge_base.processing.test_qinghe_b8 -v
python -m knowledge_base.processing.build_beta_policy_review --check
python -m knowledge_base.processing.reextract_beta_policy_review
python -m unittest knowledge_base.processing.test_beta_policy_review knowledge_base.processing.test_qinghe_conversion knowledge_base.processing.test_beta_reextraction knowledge_base.processing.test_policy_review knowledge_base.processing.test_policy_forms_privacy -v
python -m pytest tests -q -ra
python -m knowledge_base.processing.check_beta_policy_handoff
```

构建前先核对原件SHA和离线重提取；source-units失配时不写旧成果。完整清单、ParsedFile全部字段、官方通知附件绑定、来源单元及完整片段序列均需一致。青禾专用转换保护A1:I1合并区、24行、226个非空值、40个WPS链接和两张空表。构建/解析始终blocked，不承担签核或放行；异常测试变体不作为政策成果。

原8包501片段基线与B8两包均会校验；最后9包检查排除旧青禾，并独立核对各场景总数、实际索引数、9个元数据查询/514个片段查询、四方向正式命中及正式加载器结果。

## 5. 状态核对与未放行边界

本轮已同步main@2e4d532（含#83/#85/#86），使用Python 3.10.11验证暂存构建和已有资料处理门禁；实际测试提交、基线、时间及结果见[最新同步复验](qinghe-technical-review-final-sync.md)。此前main@809d5c8轮次日志保留历史失败及修复过程；当前王智洋的7包适配和独立#84验收已完成，不能将旧待办当作当前状态。#79历史报告及JSON保持#81版本。

本轮的写入顺序是：原件/独立技术记录预检 → 临时目录生成R3/R4 Markdown并解析为包 → 两包完整校验及所有成果JSON序列化 → 最后发布。R4生成、摘要、manifest或序列化失败时不覆盖任何已有成果。此保证针对生成阶段失败，发布阶段的操作系统磁盘写错误不宣称具有跨文件事务回滚。

当前限定范围签核9/9、514片段；正式放行7/9、466片段。R3 expired/2026-10-31，R4 historical，technical_review_status=passed，正式检索仍blocked。原第01—09节签核及固定哈希、第11节#81正式放行记录均保持原文。第一批正式加载不受本轮重建影响，S4正式检索及枚举均0。本次不运行真实Qwen或正式A4正向验收，不新增R3/R4放行。

## 6. 可转发交接

> 已同步main@2e4d532并保留#81的第一批正式放行：approved精确7包466片段、enabled=7。pending-review九个候选原件继续blocked；R3/R4技术passed，尚未获正式放行授权，S4正式检索及枚举均0，旧青禾35片段混合包继续隔离。构建器改为两包全部生成、校验和序列化后才发布，并补充生成失败不改已有文件的测试。原签核第01—09节、第08/09固定哈希及第11节正式放行记录保持不变。
