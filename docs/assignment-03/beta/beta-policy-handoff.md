# Beta 候选资料技术交接

**2026-12-04 第一批正式放行状态同步：经组长授权，第一批 7 个资料包（466 片段：`competition`、`innovation`、`scholarship`、`college-scholarship`、`xinghuo`、`recommendation`、`retest`）已正式放行至 `knowledge_base/processed/alpha/approved/`（`enabled_packages=7`、`approved_packages=7`，正式检索范围仅限第一批 7 包，S4 正式检索命中为 0）。`pending-review/` 原件保持原样且全部 `blocked`；青禾 R3/R4（48 片段）本轮不放行、继续 `blocked`；旧青禾 35 片段混合包继续 `blocked` 且 `human_approved=false`，未进入 `approved/`。**

同步基线：`main@ea30d7c`（含 #75、#76、#77、#78、#79、#80）。最新入口：[正式放行 manifest](../../../knowledge_base/processed/alpha/approved/manifest.json)、[第一批正式放行验收报告](kb-batch1-release-report.md)、[审核清单](beta-policy-approval-checklist.md)、[台账第11节正式放行记录](beta-human-review-ledger.md#11-2026-12-04第一批正式放行记录7包466片段)；放行前历史快照见 [#79 放行前技术验收报告](kb-prerelease-acceptance-report.md)。

## 1. 审核入口及唯一统计

先看[统一人工审核清单](beta-policy-approval-checklist.md)：本轮拟交接**9包、514片段**，S1=310、S2=127、S3=29、S4=48。每包列出version_id、原件/官方地址、转换稿、时效依据、适用范围、剩余限制、已签核/禁止回答范围，以及依据原记录核对的真实人工结果、审核人和日期。

组成为原批次7个非青禾包加B8 R3/R4两包。旧8包/501片段批次保留作原件核验基线，旧青禾35片段混合包**不在本轮放行清单内**，不可与新两包重复正式加载。原44条登记、原Alpha版本不重新编号或追加计算。

**#41已作为候选资料技术交付PR合并，不代表正式检索放行或A4验收通过。九个交接包均已完成限定范围人工签核：原七包依据已有人工审核登记，青禾R3/R4依据签核台账第08、09节，包内human_approved均为严格布尔true。但全部仍为blocked，enabled_packages=0、approved_packages=0、正式命中0。** 正式放行仍须另行提交PR，由组长审核和合并。

## 2. 交付文件位置

| 内容 | 现有目录/文件 | 接收范围 |
|---|---|---|
| S1/S2/S3共7包、466片段 | `knowledge_base/processed/alpha/pending-review/beta-2026-11-23/` | competition、innovation、scholarship、college-scholarship、xinghuo、recommendation、retest及其texts；不含旧qinghe.json |
| S4 R3/R4两包、48片段 | `knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/` | 两包JSON、manifest及texts；[B8说明](qinghe-b8-handoff.md) |
| 原始HTML/DOCX/PDF/XLSX、来源记录、来源单元/映射 | `knowledge_base/processing/policy-review/2026-11-23/` | 全部引用原件；B8逐行/单元格映射qinghe-b8-source-map.json |
| 仍被引用的ZIP/RAR及隐私证据 | `knowledge_base/processing/policy-review/2026-11-19/` | 原同哈希附件及补查记录；不是重新下载或正式政策转换 |
| 处理/构建/检查/测试源码 | `knowledge_base/processing/` | 代码留项目原目录，不放docs |
| 本轮清单、交接及测试记录 | `docs/assignment-03/beta/` | Beta文档留本目录 |
| 正式库 | `knowledge_base/processed/alpha/approved/` | 第一批已正式放行 7 包 / 466 片段（`enabled`），入口为 `approved/manifest.json`；不含 R3/R4 与旧青禾 |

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

本轮统一执行信息：main基线`8a52a1b52468b805dd634e71e6037c5569492f6c`，实际测试提交`a4d0a83338b121cc589e76204bd876ca841e485d`；Python 3.10.11，UTC执行窗口2026-12-04 04:58:05—04:58:13（北京时间12:58:05—12:58:13）。三项检查均成功，B8专项17/17，失败0、跳过0。状态结果JSON、交接报告及B8校验报告共享该执行信息；历史`beta-policy-review-*`和`qinghe-b8-test-results.json/qinghe-b8-tests.txt`保留原轮次基线，不冒充本轮重跑记录。

本轮执行B8只读校验、B8专项及九包交接复验，结果见[状态检查日志](beta-policy-status-checks.txt)、[执行结果](beta-policy-status-check-results.json)和[逐包交接报告](beta-policy-handoff-validation.json)。报告对照实际version_id、签核依据、审核人/日期、scope_limitations、包级标记、manifest条目及计数；旧青禾混合包继续排除。

限定范围签核及包标记同步9/9已经完成；**正式放行仍为0/9**。R3/R4技术复核状态保持pending_group_lead_recheck_after_email_link_repair，仍待组长确认关闭（见[#79验收报告](kb-prerelease-acceptance-report.md)），本轮不修改该标记。所有回答限制、R3 expired/2026-10-31截止、R4 historical及特殊条目说明保持不变。第01—09节签核快照原文及第08/09节固定哈希保留；本次新统计单独登记在台账第10节，不改既有签核决定或签核日期。

本次不运行后端全量pytest、真实Qwen或正式A4正向验收，不新增S4类别，不启用任何真实资料。历史测试报告仍可追溯，但不计作本轮通过数。

## 6. 可转发交接

> 九份候选资料的状态已逐包核对：9包514片段均已有限定范围人工签核，包内及对应manifest标记全部true。原八包manifest保留7条true+旧青禾35片段1条false，B8 manifest两条true；九包交接排除旧混合包，统计为7+2=9。审核台账、清单及交接报告已统一；旧快照明确标注历史时点。R3仍expired、2026-10-31截止，R4仍historical，既有回答限制未改。全部仍blocked，enabled=0、approved=0、正式命中0，请组长复核。
