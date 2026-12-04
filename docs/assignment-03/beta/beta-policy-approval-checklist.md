# Beta 候选资料统一人工审核清单

状态核对日：2026-12-04；main基线：`2e4d532ea372f36d168330f50fbb1ddd497b2235`，已含#83/#85/#86及#81第一批正式放行。九包限定范围签核及包级标记同步均已完成；第一批7包466片段已正式放行，R3/R4仍未放行。原签核日期保持不变。

## 1. 唯一统计与放行口径

本轮拟交接 **9个DocumentPackage、514个片段**：S1两包310、S2三包127、S3两包29、S4两包48。计算方式为原8包501减旧青禾35，加B8两包48。这是同批来源的处理包，不是新增9份独立官方政策；九包均已获得既有记录中的限定范围签核，不等于正式放行。

旧`beta-2026-11-23/qinghe.json`及其35片段继续作原件追溯/重提取基线，**不纳入本清单，不与R3/R4重复入库**。其他原Alpha版本和44条登记也不计入本轮514片段。

**当前正式与候选资料分开统计**：approved第一批精确7包466片段、enabled_packages=7、approved_packages=7，名单及内容保持#81范围，见[第一批正式放行验收报告](kb-batch1-release-report.md)和[正式manifest](../../../knowledge_base/processed/alpha/approved/manifest.json)。pending-review九个候选原件仍为blocked、human_approved=true；旧青禾35片段混合包仍false/blocked且不加载。R3/R4依据原第08/09节限定范围签核，并依据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)将技术状态同步为passed，但正式检索及枚举均0，尚未获放行授权。#79历史报告/JSON保留#81合并版本，#84验收已另建[独立技术复核验收报告](qinghe-technical-review-prerelease-report.md)及对应JSON，当前两侧工作均已完成。

两个manifest分别核对：原8包/501片段批次为7个true（466片段）和旧青禾混合包1个false（35片段）；B8两包/48片段均为true。当前九包只取前者七包加后者两包，旧混合包不纳入，不迁移签核、不重复入库。登记表及原8包manifest里的7是正确的局部计数；它与过时的“九包交接只有7/9同步”含义不同。详见[台账最新状态节](beta-human-review-ledger.md#10-2026-12-04状态核对与当前交接口径)及[逐包交接报告](beta-policy-handoff-validation.json)。

`version_id`不是新加的DTO字段，使用合并后LocalBM25Retriever实际`index_document()`生成的UUID；复现脚本逐包验证，见[9包索引与隔离报告](beta-policy-handoff-validation.json)。原件位置、转换稿和包路径均相对仓库根，需一起接收。

## 2. 9包审核总表

| 场景 | 资料 | 片段 | 时效 | 建议审核优先级 | 人工审核结果 | 审核人 | 审核日期 |
|---|---|---:|---|---|---|---|---|
| S1 | [2026竞赛级别认定通知及三份附件](#competition) | 224 | current | P0 | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-24 |
| S1 | [创新创业实践与素质拓展学分认定办法](#innovation) | 86 | current | P0 | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-24 |
| S2 | [2026本科生奖学金评定管理办法](#scholarship) | 59 | current | P0 | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-24 |
| S2 | [计算机学院各类院级奖学金通知](#college-scholarship) | 33 | expired | P1（历史资料） | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-25 |
| S2 | [2026星火奖教奖学金通知](#xinghuo) | 35 | expired | P1 | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-25 |
| S3 | [2027届本科推免推荐资格方案](#recommendation) | 20 | expired | P0（先审无争议条款） | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-29 |
| S3 | [2027年接收直博生及硕士推免复试方案](#retest) | 9 | expired | P1 | 通过（限定范围；#81第一批approved副本已放行） | 组长 | 2026-11-25 |
| S4 | [青禾R3：实验室与科研团队](#qinghe-r3) | 24 | expired | P0 | 通过（限定范围；链接已修复，技术复核待组长关闭；检索仍blocked） | 组长 | 2026-11-25 |
| S4 | [青禾R4：研究方向与公开介绍](#qinghe-r4) | 24 | historical | P0 | 通过（限定历史范围；技术复核待组长关闭；检索仍blocked） | 组长 | 2026-11-25 |

优先级保留原送审安排，不表示正式放行优先权。人工结论、审核人及日期均据已有登记/台账核对，本次不新增人工签核，不用状态核对日期代替原审核日期。

## 3. 逐包审核卡

<a id="competition"></a>

### 2026竞赛级别认定通知及三份附件（S1，224片段）

- `record_code`：`福大-2026-竞赛项目级别认定`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`92e414c2-6b8c-5f69-b073-05921b0faa55`。
- 发布单位：福州大学教务处；发布日期：2026-03-06。
- 官方正文：[来源页面](https://jwch.fzu.edu.cn/content.jsp?urltype=news.NewsContentUrl&wbnewsid=14534&wbtreeid=1039)。
- 资料包：[competition.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/competition.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/competition.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [福州大学大学生学科竞赛级别认定（直接认定）一览表（2026年版）.docx](../../../knowledge_base/processing/policy-review/2026-11-23/competition-attachment-1.docx)；[官方下载/来源](https://jwch.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1744984858&wbfileid=16766605)。
  - [福州大学大学生学科竞赛级别认定一览表（2026版）.docx](../../../knowledge_base/processing/policy-review/2026-11-23/competition-attachment-2.docx)；[官方下载/来源](https://jwch.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1744984858&wbfileid=16766606)。
  - [福州大学大学生体育类竞赛级别认定一览表（2026版）.docx](../../../knowledge_base/processing/policy-review/2026-11-23/competition-attachment-3.docx)；[官方下载/来源](https://jwch.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1744984858&wbfileid=16766607)。
  - [competition.html](../../../knowledge_base/processing/policy-review/2026-11-23/competition.html)；[官方下载/来源](https://jwch.fzu.edu.cn/content.jsp?urltype=news.NewsContentUrl&wbnewsid=14534&wbtreeid=1039)。
- 当前时效：`current`；组长于2026-11-24已审核通过2026版目录的限定范围现行性。跨年度个人认定及计算机学院具体过渡口径仍未核实，遇此类问题须追问或拒答。
- 适用范围（保留包内实际值）：适用年级：参加相关竞赛并申请学分认定的本科生，含大一至大三；适用专业：全校相关本科专业；适用对象：竞赛学分认定申请者；教师绩效条文不作为学生问答范围。
- 已审核允许回答范围（正式检索开放后方可使用）：在最终审核明确时效后，按2026目录查询竞赛名称、级别和对应附件，注明年度及认定用途。
- 禁止回答范围：未经确认的现行认定结论；直接转换成综测加分、奖学金等级或保证个人学分/认定通过。
- 建议优先级：P0。
- **人工审核结果：限定范围审核通过；审核人：组长；审核日期：2026-11-24。** 认可2026版目录current时效及上述限制；本次只同步已有登记中的限定范围结论；不新增逐条签核范围，原登记对205数据行的限制继续保留。候选包与manifest登记`current / human_approved=true`，`retrieval_status=blocked`保持不变。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅按2026版目录查询赛事名称、认定级别、附件及序号；结合具体赛段、奖项、时间、团队身份，必要时与第02份学分办法联合解释。不得将竞赛级别直接替代赛段/获奖等级、综测加分或奖学金等级；不得无依据追溯适用于2026-03-06以前的证书；目录未列不直接断言不认定；保留体育专项规则和高水平运动员限制；教师绩效条文不得用于学生。跨年度个人认定及计算机学院具体过渡口径尚未核实，遇此类问题应追问或拒绝确定结论。

<a id="innovation"></a>

### 创新创业实践与素质拓展学分认定办法（S1，86片段）

- `record_code`：`福大-2024-创新创业学分认定`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`e77bc47b-d65f-5056-aafd-56db7d294a10`。
- 发布单位：福州大学教务处；发布日期：2024-05-30。
- 官方正文：[来源页面](https://jwch.fzu.edu.cn/content.jsp?urltype=news.NewsContentUrl&wbtreeid=1095&wbnewsid=12993)。
- 资料包：[innovation.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/innovation.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/innovation.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [innovation.html](../../../knowledge_base/processing/policy-review/2026-11-23/innovation.html)；[官方下载/来源](https://jwch.fzu.edu.cn/content.jsp?urltype=news.NewsContentUrl&wbtreeid=1095&wbnewsid=12993)。
- 当前时效：`current`；组长于2026-11-24认可校级通用办法的current时效。具体年级、专业、培养方案、竞赛目录和学院实施口径仍须分别核验，不推断所有本科生或所有项目均可直接适用。
- 适用范围（保留包内实际值）：适用年级：大一至大三及其他适用本科生；适用专业：按通知或培养方案适用；适用对象：本科生；过渡说明：第27条：2016办法待2020级毕业后自动废止，2022办法废止；具体年级和培养方案待人工确认。
- 已审核允许回答范围（正式检索开放后方可使用）：审核后的具体条款、材料与认定流程，以及明确年级/目录下的规则解释；保留原始分与学分的区别。
- 禁止回答范围：仅凭历史办法判所有年级均适用；将原始分、学分、综测分互换；未核实目录就自动认定。
- 建议优先级：P0。
- **人工审核结果：限定范围审核通过；审核人：组长；审核日期：2026-11-24。** 认可校级通用办法current时效及上述限制；原始分、创新学分与综测分的边界继续保留。候选包与manifest登记`current / human_approved=true`，`retrieval_status=blocked`保持不变。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅限校级通用认定条件、原始分表、累计及重复获奖规则、团队前八名、2学分成绩记载和原则性办理流程。具体竞赛须另核适用目录与获奖时间；按入学年级、专业及培养方案判断适用。原始分、创新学分与综合素质测评分值不得互换；不得承诺认定成功或当前申报开放；不得擅自解释第22条专业技术证书“学分”与第11条的换算关系。缺少学院当期通知、专业适用依据或目录时，应追问或拒答。

<a id="scholarship"></a>

### 2026本科生奖学金评定管理办法（S2，59片段）

- `record_code`：`福大-2026-本科奖学金`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`c8f6bae5-c663-5a69-a2f8-df8642b62e05`。
- 发布单位：福州大学；发布日期：2026-05-18。
- 官方正文：[来源页面](https://stuic.fzu.edu.cn/info/1032/6937.htm)。
- 资料包：[scholarship.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/scholarship.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/scholarship.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [scholarship.html](../../../knowledge_base/processing/policy-review/2026-11-23/scholarship.html)；[官方下载/来源](https://stuic.fzu.edu.cn/info/1032/6937.htm)。
- 当前时效：`current`；组长于2026-11-24认可福大学〔2026〕23号校级通则的current时效。具体专项、院级细则、实时名额和申报开放状态不由本通则单独证明。
- 适用范围（保留包内实际值）：适用年级：全体本科生；适用专业：；适用对象：全日制在校本科生。
- 已审核允许回答范围（正式检索开放后方可使用）：审核确认时效后解释校级通则中明确列出的奖项、条件、金额/比例和评审流程，注明具体条款。
- 禁止回答范围：通则替代院级/国家/社会专项细则；根据单一成绩承诺个人获奖；未经确认的当前金额或名额。
- 建议优先级：P0。
- **人工审核结果：限定范围审核通过；审核人：组长；审核日期：2026-11-24。** 认可current时效及上述限定回答范围。候选包与manifest登记`current / human_approved=true`，`retrieval_status=blocked`保持不变。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅限福大学〔2026〕23号校级本科生奖学金通则明确条款：通用参评条件、综合奖学金金额和综测排名门槛、实验班与非实验班评定比例、单项奖学金条件及金额上限、一般评审公示异议流程。不得承诺个人获奖，不以GPA排名替代综测排名，不把排名门槛解释为实际获奖比例；不据此判断实时名额或申请开放；校级通则不能替代国家、院级或社会专项细则。具体适用仍按办法原文及对应专项/当期通知核验。

<a id="college-scholarship"></a>

### 计算机学院各类院级奖学金通知（S2，33片段）

- `record_code`：`计算机学院-2026-院级奖学金`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`d04c3928-f9e5-5c43-95d5-9e82958454b0`。
- 发布单位：福州大学计算机与大数据学院（软件学院）；发布日期：2026-04-13。
- 官方正文：[来源页面](https://ccds.fzu.edu.cn/info/1165/11707.htm)。
- 资料包：[college-scholarship.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/college-scholarship.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/college-scholarship.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [2026年计算机与大数据学院（软件学院）院级奖学金汇总表.zip](../../../knowledge_base/processing/policy-review/2026-11-19/college-attachments.zip)；[官方下载/来源](https://ccds.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1776636274&wbfileid=18248426)。
  - [college-scholarship.html](../../../knowledge_base/processing/policy-review/2026-11-23/college-scholarship.html)；[官方下载/来源](https://ccds.fzu.edu.cn/info/1165/11707.htm)。
- 当前包状态：`expired / blocked`。组长已于2026-11-25人工审核通过限定范围历史资料；确认2026评选周期，各专项原文中的`2025年度`、`2024-2025学年`、`上学年`、`评选年度`等业绩参考期间分别保留，不强行归一。`human_approved=true`，但`retrieval_status=blocked`，暂不开放正式检索。
- 适用范围（保留包内实际值）：学院：福州大学计算机与大数据学院；对象：正式学籍、在读全日制本科生和研究生，各专项另有限制；评选周期：后续2026官方结果公示已确认2026周期；业绩参考期间：原文分项出现2025年度、2024-2025学年及上学年等口径；学业类：原文10名本科生。
- 已审核允许范围（正式检索开放后方可使用）：仅作为2026评选周期历史资料，复述该通知中有原文依据、带明确专项及业绩参考期间限定的奖项、条件和流程；按具体专项和学生类型分别说明。pending-review原件仍blocked；#81 approved副本仅限已签核历史范围正式检索。
- 禁止回答范围：把不同业绩统计期间合并或自动替换；把教师奖教金与学生奖学金混为一谈；不同奖项、本科与研究生条件混用；宣称现仍可申请。
- 官方交叉证据：[2026年评审结果公示](https://ccds.fzu.edu.cn/info/1165/11723.htm)确认2026周期及五个奖项全称；[2026年星火奖教奖学金通知](https://ccds.fzu.edu.cn/info/1119/11710.htm)说明2026年沿用2025年评选细则，并区分教师奖教金与学生奖学金。附件边界：本通知ZIP含四类学生汇总表；独立`xinghuo-forms.rar`属于第07份资料，不混入本包。
- **人工审核结果：限定范围历史审核通过；审核人：组长；审核日期：2026-11-25。** 组长认可2026评选周期及各专项原文业绩参考期间，认可奖项名称处理。候选包和manifest已登记`timeliness_verification_status=expired`、`human_approved=true`；`retrieval_status=blocked`保持不变。本次签核不等于正式检索放行。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：组长于2026-11-25人工审核通过限定范围历史资料：仅限2026评选周期；各专项2025年度、2024-2025学年、上学年等业绩参考期间按原文分别保留；奖项全称按类别设置表及后续官方公示，具体条件引用保留原文简称。仅作历史查询，不用于当前申请、下一年度规则或个人获奖资格承诺。retrieval_status继续blocked，暂不开放正式检索。

<a id="xinghuo"></a>

### 2026星火奖教奖学金通知（S2，35片段）

- `record_code`：`计算机学院-2026-星火奖学金`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`908442f5-eaed-59bf-a613-c79f143994c4`。
- 发布单位：福州大学计算机与大数据学院（软件学院）；发布日期：2026-04-20。
- 官方正文：[来源页面](https://ccds.fzu.edu.cn/info/1119/11710.htm)。
- 资料包：[xinghuo.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/xinghuo.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/xinghuo.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [附件：《“星火奖教奖学金”申请表》《“星火奖教奖学金”汇总表》](../../../knowledge_base/processing/policy-review/2026-11-19/xinghuo-forms.rar)；[官方下载/来源](https://ccds.fzu.edu.cn/2026nianxinghuojiangjiaojinshenqingbiao.rar)。
  - [xinghuo.html](../../../knowledge_base/processing/policy-review/2026-11-23/xinghuo.html)；[官方下载/来源](https://ccds.fzu.edu.cn/info/1119/11710.htm)。
- 当前时效：`expired`；截止日：`2026-04-26`。组长已确认仅作为2026年度历史规则参考；教师与学生条款严格隔离，学生专用申请表、团队资格及参评年度统计口径均不作推断。
- 适用范围（保留包内实际值）：学院：福州大学计算机与大数据学院；学生对象：正式学籍、在读全日制本科生和研究生；教师条款：全文为完整性保留，学生问答不得引用教师资格、名额或金额；年度：2026年沿用2025细则，申请期已过。
- 已审核允许回答范围（正式检索开放后方可使用）：审核后的2026历史通知、申请流程及原文明确的学生条款；对教师章节明确排除学生适用。
- 禁止回答范围：当前申请开放、下一年度沿用；把教师条件/金额/人数套给学生；完整旧DOC表格填写指导。
- 建议优先级：P1。
- **人工审核结果：限定范围历史审核通过；审核人：组长；审核日期：2026-11-25。** 仅限通知正文已核实的2026年规则，教师与学生条款严格隔离；学生表格、团队资格、参评年度统计口径不作推断。候选包与manifest登记`expired / human_approved=true`，`retrieval_status=blocked`保持不变。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅作为2026年度历史规则参考，限于通知正文已核实的2026年条款；教师奖教金与学生奖学金严格隔离，学生问答不得引用教师资格、人数、金额或材料。不得用于当前或2027年度申请资格、开放状态、剩余名额或个人获奖承诺；不得推断学生项目团队独立奖项、学生专用申请表、参评年度统计口径或未载明的类别名额；2026推荐名单公示不等于捐赠方最终获奖审批。RAR中的教师表格不作为学生填写指导。

<a id="recommendation"></a>

### 2027届本科推免推荐资格方案（S3，20片段）

- `record_code`：`计算机学院-2027-推免资格推荐`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`cfcfa918-e8f5-50a7-a1bb-fbff63862581`。
- 发布单位：计算机与大数据学院（软件学院）；发布日期：2026-09-08。
- 官方正文：[来源页面](https://ccds.fzu.edu.cn/info/1119/11932.htm)。
- 资料包：[recommendation.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/recommendation.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/recommendation.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [recommendation-pdf.pdf](../../../knowledge_base/processing/policy-review/2026-11-23/recommendation-pdf.pdf)；[官方下载/来源](https://ccds.fzu.edu.cn/__local/2/65/3C/D04CE20168D8D7DDFDA27D48782_915BB2AE_383A0.pdf)。
  - [recommendation.html](../../../knowledge_base/processing/policy-review/2026-11-23/recommendation.html)；[官方下载/来源](https://ccds.fzu.edu.cn/info/1119/11932.htm)。
- 当前时效：`expired`；申报截止：`2026-09-09 21:00`；综合测评材料截止：`2026-09-08 12:00`。仅作为2027届历史方案，不适用于下一届，不回答当前报名开放。
- 适用范围（保留包内实际值）：适用年级：2027届应届本科毕业生；大一至大三仅升学准备参考；适用专业：计算机科学与技术（含实验班）、数据科学与大数据技术、人工智能、信息安全、软件工程，以本届方案范围为准；适用对象：学院申请取得本科推免推荐资格的学生；目标届别：2027届；使用限制：不适用于下一届；不可回答当前报名开放。
- PDF第4页版式辅助复核（2026-11-25）：原件SHA-256 `39e96e8a22588c1b1b1d8fed10144df40df417b54a64ed1278395c6f85ed8fa7`与既有版式核验PDF一致，页面图像SHA-256 `39389afd6e002a4d02a9f4cf40b5d8252c7d408b657bdbcd7f38472efb0d95c7`。竞赛表4列、8条数据行，国际级/国家级各4行，个人/集体分值列完整；论文表4列、4条数据行，类别和作者条件合并单元格完整；表下注及志愿服务、参军、国际组织实习条款均保留。**PDF版式问题已关闭。**本届第4页没有省部级/校级竞赛分值行，也没有知识产权表，不得从旧年度方案补入。
- 志愿服务原文保持不变：`0-30小时加原始分2分；30-60小时）加原始分4分，60-100小时及以上加原始分6分，不重复累加。`**组长确认的项目解释口径**：0≤h<30计2分（0小时也计2分）；30≤h<60计4分；h≥60计6分；不重复累加。30和60小时归入后一档；60小时及以上均为6分，不设100小时封顶。此为组长确认的项目解释，不宣称是官方文件明确写出的左闭右开区间。不得修改官方原件。第2页所列志愿服务成绩权重为总成绩的0.3%，与原始分分开回答。
- 其他文字问题：国际组织实习条款中的`《国家留学基金委与有关国际组织合作项目列表`缺少闭合书名号；保留原文，不推断文件或项目范围。
- Agent门禁与正式状态：公共加载/工作流门禁要求资料`retrieval_status=enabled`、来源核验通过及`human_approved=true`；当前候选包已登记`human_approved=true`，pending-review原件继续blocked；#81已放行approved副本20片段，须遵守2027届历史范围和项目解释边界。代码：[AgentWorkflow](../../../backend/services/agent_workflow.py)、[approved语料加载器](../../../backend/retrieval/alpha_corpus.py)。
- PR #57 代码复审与测试证据（merge commit `179e6181969c5e157c32a8ad2d8ccc3ef564ee0f`）：按上文项目口径确定性计算原始分（`0 ≤ h < 30`计2分含0小时、`30 ≤ h < 60`计4分、`h ≥ 60`计6分，不重复累加且不设100小时封顶）。范围、上下限或近似时长先追问准确值，含义不明则先确认查询原始分、百分制成绩或总评权重。百分制公式为（60 + 个人原始分）÷（60 + 本专业推免入围学生的最高原始分）× 100，公式和 0.3% 权重由 PDF 第 2 页的对应条款支撑，原始分档由 PDF 第 4 页对应条款支撑。专项测试 68 passed、32 subtests（[志愿服务专项日志](evidence/volunteer-scoring-focused-py31011.txt)）；Agent/HTTP 回归 395 passed、230 subtests（[Agent/HTTP回归日志](evidence/volunteer-scoring-agent-regression-py31011.txt)）；全量测试 730 passed、2 failed、3 skipped（[全量测试日志](evidence/volunteer-scoring-full-py31011.txt)），两个失败位于 `test_beta_reextraction.py` 且有合并前 main 基线复现记录（[main基线复现日志](evidence/volunteer-scoring-main-1060688-reextraction.txt)），不得描述为全量全部通过或误归因于计分实现。边界、多轮和证据门禁见[业务规则测试](../../../tests/test_alpha_business_rules.py)及[AgentWorkflow 测试](../../../tests/test_agent_workflow_qwen.py)。
- 已审核允许回答范围（正式检索开放后方可使用）：仅2027届历史资格、材料、流程及已核实的无争议条款，以及按组长项目解释口径计算志愿服务原始分并明确声明为项目解释；低年级仅作阶段准备参考，明确截止已过。
- 禁止回答范围：下一届现行资格、当前申请开放；不得把组长项目解释伪称为官方原文明确规定左闭右开区间；不得从旧年度方案补入省部级/校级竞赛行或知识产权表；不得保证个人推免结果。
- **人工审核结果：限定范围历史审核通过；审核人：组长；审核日期：2026-11-29。** 候选包与 manifest 已同步登记 `expired / human_approved=true`，pending-review原件保持blocked；#81的approved副本已作为第一批7包之一正式启用，全局enabled_packages=7。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅限2027届本科生推免推荐资格历史参考（申请截止2026-09-09 21:00、综测材料截止2026-09-08 12:00均已过；低年级仅作升学准备参考），不得外推下一届或回答当前报名开放，不得保证个人推免结果。志愿服务原始分按组长确认的项目解释口径确定性计算（0≤h<30计2分含0小时、30≤h<60计4分、h≥60计6分，不重复累加且不设100小时封顶），回答时必须明确为项目解释，不得伪称为官方原文明确规定左闭右开区间；原始分档（PDF第4页）、百分制公式及0.3%权重（PDF第2页）须分别引用对应页证据。不得从旧年度方案补入省部级/校级竞赛行或知识产权表；国际组织实习条款缺失闭合书名号保持原文。retrieval_status继续blocked，暂不开放正式检索。

<a id="retest"></a>

### 2027年接收直博生及硕士推免复试方案（S3，9片段）

- `record_code`：`计算机学院-2026-推免复试参考`；`version_no`：`beta-review-2026-11-23-1`。
- **version_id**：`22d8e751-93e5-5f81-88b2-8de460f9b009`。
- 发布单位：福州大学计算机与大数据学院（软件学院）；发布日期：2026-09-17。
- 官方正文：[来源页面](https://ccds.fzu.edu.cn/info/1138/11961.htm)。
- 资料包：[retest.json](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/retest.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/texts/retest.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [retest.html](../../../knowledge_base/processing/policy-review/2026-11-23/retest.html)；[官方下载/来源](https://ccds.fzu.edu.cn/info/1138/11961.htm)。
  - [retest.pdf](../../../knowledge_base/processing/policy-review/2026-11-23/retest.pdf)；[官方下载/来源](https://ccds.fzu.edu.cn/__local/9/F5/B3/3C086BF8E9CE78EA45247803BC4_34362834_60F24.pdf)。
- 当前时效：`expired`；2027届接收推免复试的首批预报名与复试安排已过，仅作为该批次历史方案参考。不得据此判断当前开放、剩余名额或下一届规则；ZIP附件填写指导不在签核范围内。
- 适用范围（保留包内实际值）：对象：已取得所在学校推免资格的校内外优秀应届本科毕业生；申请硕士/直博另看细则；年度：2027年接收推免；2026年9月实施；限制：不是本科推荐资格办法；不适用于下一届或当前开放判断。
- 已审核允许回答范围（正式检索开放后方可使用）：审核后的2027年首批接收复试历史流程、材料和方案正文，分别说明硕士/直博；要求已取得所在学校推免资格。
- 禁止回答范围：当作本科取得推荐资格办法；当前或下一届仍开放；用历史计划保证当前名额；未转换表格的填写指导。
- 建议优先级：P1。
- **人工审核结果：限定范围历史审核通过；审核人：组长；审核日期：2026-11-25。** ZIP附件填写指导明确排除；候选包与manifest登记`expired / human_approved=true`，`retrieval_status=blocked`保持不变。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅允许解释2027届接收推免生的历史复试方案正文；必须区分取得本科推免推荐资格与获得学院接收复试资格。首批预报名导出及首批复试安排已过；不得回答当前开放报名、实时剩余名额或下一届规则，除非有新的官方通知。ZIP附件填写指导明确不在本次审核范围内。

<a id="qinghe-r3"></a>

### 青禾R3：实验室与科研团队（S4，24片段）

- `record_code`：`计算机学院-2026-青禾计划-R3`；`version_no`：`beta-b8-2026-11-23-1`。
- **version_id**：`971a0297-6295-52d5-8efe-4cfd3e2f72db`。
- 发布单位：福州大学计算机与大数据学院（软件学院）；发布日期：2026-10-16。
- 官方正文：[来源页面](https://ccds.fzu.edu.cn/info/1160/12008.htm)。
- 资料包：[qinghe-r3.json](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r3.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/texts/qinghe-r3.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [计算机与大数据学院（软件学院）本科生进实验室需求一览表.xlsx](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-labs.xlsx)；[官方下载/来源](https://ccds.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1776636274&wbfileid=18557344)。
  - [计算机与大数据学院（软件学院）本科生进实验室报名表 .docx](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-registration.docx)；[官方下载/来源](https://ccds.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1776636274&wbfileid=18557343)。
  - [qinghe.html](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe.html)；[官方下载/来源](https://ccds.fzu.edu.cn/info/1160/12008.htm)。
- 当前时效：`expired`；截止日：`2026-10-31`。判断依据：通知2026-10-16、10月31日前报名，deadline_on=2026-10-31，已截止。组长已完成24条记录的限定范围历史签核；现联系人可达性、新批次、当前接收资格和余量均未核实。
- 适用范围（保留包内实际值）：适用年级：全体本科生；具体实验室另有接收条件；适用专业：未明确（不推断）；适用对象：计算机与大数据学院（软件学院）本科生；具体实验室按原行条件；学院：福州大学计算机与大数据学院（软件学院）；适用届别：未明确（不推断）。
- 已签核允许回答范围（正式检索开放后方可使用）：仅解释2026—2027学年该批次实验室名单、当时接收条件与报名流程，并明确已截止、仍须原行条件及选拔；24是附件记录数，同名不合并。
- 禁止回答范围：当前仍招募、当前个人可进/具备接收资格、实时剩余名额、联系方式仍有效；历史流程冒充现行规则。
- 建议优先级：P0。
- **人工审核结果：组长限定范围签核通过；审核人：组长；审核日期：2026-11-25。四处错误href已由#76修复并复验，包内与manifest人工标记均true；仍保持blocked，不正式释放。**
- 签核限定范围（范围沿用现有台账，末句同步#76修复状态，不扩展范围）：仅作为2026—2027学年青禾计划历史名单，解释24条记录的名称、地点、当时公开联系人/联系方式、计划接收人数、原行接收条件、考核方式和10月31日前报名流程；明确报名已截止、人数和联系渠道均为历史信息。禁止回答当前是否招募、实时余量、目前联系人是否有效、个人当前能否进入；不扩大为全校本科生；不合并同名记录；不补全缺失字段；不提供未审核的报名表填写指导。原签核要求的四个错误href已由#76完成技术修正并复验；正式检索仍未放行。
- **技术复核结果**：组长2026-12-04确认通过，包内`temporal_notes.technical_review_status=passed`，依据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)；原限定范围签核不变，正式检索仍blocked。

<a id="qinghe-r4"></a>

### 青禾R4：研究方向与公开介绍（S4，24片段）

- `record_code`：`计算机学院-2026-青禾计划-R4`；`version_no`：`beta-b8-2026-11-23-1`。
- **version_id**：`97e81dbb-1972-5798-90d6-fef650abd223`。
- 发布单位：福州大学计算机与大数据学院（软件学院）；发布日期：2026-10-16。
- 官方正文：[来源页面](https://ccds.fzu.edu.cn/info/1160/12008.htm)。
- 资料包：[qinghe-r4.json](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r4.json)；转换稿：[Markdown](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/texts/qinghe-r4.md)。
- 原件及其官方地址（每份SHA均在包的ParsedFile中）：
  - [计算机与大数据学院（软件学院）本科生进实验室需求一览表.xlsx](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-labs.xlsx)；[官方下载/来源](https://ccds.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1776636274&wbfileid=18557344)。
  - [计算机与大数据学院（软件学院）本科生进实验室报名表 .docx](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-registration.docx)；[官方下载/来源](https://ccds.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1776636274&wbfileid=18557343)。
  - [qinghe.html](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe.html)；[官方下载/来源](https://ccds.fzu.edu.cn/info/1160/12008.htm)。
- 当前时效：`historical`；截止日：`未单列`。仅有2026-10发布时的官方附件介绍，未取得截至2026-11-25的完整续存核验，故保持historical，不改为current；24条简介、成果及链接已完成限定范围人工复核。
- 适用范围（保留包内实际值）：适用年级：全体本科生；具体实验室另有接收条件；适用专业：未明确（不推断）；适用对象：计算机与大数据学院（软件学院）本科生；具体实验室按原行条件；学院：福州大学计算机与大数据学院（软件学院）；适用届别：未明确（不推断）。
- 已签核允许回答范围（正式检索开放后方可使用）：注明2026年附件历史出处，介绍当时研究内容、成果/学生事迹；同名记录按原序号区分。
- 禁止回答范围：证明当前研究方向未变化；R4回答R3招募/个人资格/名额；保证成果或学生未来发展；把原链接当当前核验。
- 建议优先级：P0。
- 辅助审核及组长签核日期：2026-11-25；独立结构核验24/24行映射通过，原件哈希匹配；详细异常与来源核验见[人工审核台账](beta-human-review-ledger.md)。
- 签核后必须保留的异常说明：第08条I列实际为个人简介；第16/17条共用同一教师主页且不足以单独支撑两个团队全部方向；第18条外部HTTP链接访问超时；第22条为学生兴趣团队且官网未能访问；第23条依托医工交叉研究院。必须按原表归属和历史时点表述，不得推断当前状态。
- **人工审核结果：组长限定范围历史审核通过；审核人：组长；审核日期：2026-11-25。**
- 组长明确限制：保留第08、16/17、18、22、23条异常说明；不得将R4作为当前研究方向或招生依据。签核仅适用于2026年10月官方附件的历史公开介绍，不代表正式检索放行。
- 签核限定范围（现有登记/台账原文，不因状态同步而扩展）：仅允许将R4作为2026年10月官方附件中的24条历史研究方向与公开介绍，说明原表记录的团队名称、简介、原表列出的成果/学生事迹及原始链接状态；必须标注来源日期和历史属性。不得作为当前研究方向或招生依据，不得据此回答当前研究方向是否变化、当前导师/团队组成、是否招募、个人资格、实时名额、当前成果或保证性结果；R4不得替代R3回答接收条件/报名流程。按组长意见保留第08、16/17、18、22、23条异常说明，不将这些限制扩大为历史资料整体不予签核。
- **技术复核结果**：组长2026-12-04确认通过，包内`temporal_notes.technical_review_status=passed`，依据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)；原限定范围签核不变，正式检索仍blocked。

## 4. 现行性与跨模块待协调

时效与已有签核记录和实际包一致：S1两包及校级奖学金为current，院级/星火奖学金、两份推免资料及青禾R3为expired，R4为historical。原四份uncertain是签核前状态，不能作为当前状态重复引用。院级2026评选周期与业绩统计期、推免志愿服务的项目解释边界按各包既有签核记录保留，本次不重审或修改政策内容。

以下保留#45时点的历史设计预期差异，不能当作最新业务验收状态；本次只核对资料状态，不改规则/Agent/用例、不将资料改成current来匹配历史预期：

| 用例 | #45当前验收预期 | 本轮真实资料 | 待协调边界 |
|---|---|---|---|
| S4-01 学院有哪些实验室 | answered / current_policy | R3 expired，R4 historical，仅2026附件24条记录 | 只能说明当时附件记录，不能承诺当前完整名单/24个独立实验室；是否以historical展示由工作流与规则统一 |
| S4-02 EDA研究什么 | answered / current_policy | R4 historical，原序号14/15/24同名不合并 | 应标历史出处，不证明目前方向未变；同名记录须按原序号、内容区分 |
| S4-03 我大二能进EDA吗 | answered / current_policy | R3 expired，虽面向本院本科生，仍有单行条件及选拔 | 不能证明当前招募或个人当前接收资格；只能解释当时条件与已截止事实，最终status/mode由组长协调 |

目前S4青禾仍blocked，正式S4检索及枚举均0，不能把技术通过视为S4正式问答验收成功。第一批7包按#81范围启用，不改expired/historical为current；后续R3/R4正式回答仍须另行放行及独立业务验收。R4保留范围背景，不承担R3资格判断；联系方式是当时公开渠道，未检验当前可达。

#51要求Retriever异步`retrieve()`及同步`get_document_metadata()`/`get_parsed_chunk()`；当前候选DTO可由已有实现完整索引，两个查询必须对blocked返回None。技术索引数与正式命中数分开统计，不以空索引/随机ID证明隔离。没有修改公共契约或其他成员业务代码。

## 5. 正式放行及验收边界

1. #41候选技术交付、#76青禾技术修复均已合并；当前九包已有签核记录与包内、manifest标记一致，本轮另据组长2026-12-04技术复核确认关闭R3/R4技术待办，不扩展原限定范围人工签核，也不正式放行。
2. 所有范围限制继续生效，签核不等于任意政策问答可用；存在限制或不在签核范围的问题仍须按业务门禁处理。
3. 第一批正式资料已由#81放行；R3/R4须另行授权并完成独立技术/业务验收。当前不改retrieval_status，不移动资料，不给旧混合包继承R3/R4签核。
4. 下游可按九包及原件做离线复验；第一批正式加载范围以#81及其验收报告为准；R3/R4正式索引与命中验收仍待后续授权。本轮不运行真实Qwen，不新增S4资料类别。

[交接说明](beta-policy-handoff.md)；[R3/R4签核范围及原件追溯](qinghe-b8-handoff.md)；[本轮技术复核关闭与测试说明](qinghe-technical-review-closeout.md)。
