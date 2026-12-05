# Beta 正式资料人工签核台账（第一批7包已放行）

**2026-12-04状态核对：本轮9个交接包、514片段均已完成限定范围人工签核，包级和manifest对应标记均为严格布尔true（9/9、514/514）。pending-review候选包仍全部blocked；#81已将第一批7包466片段正式放行至approved，enabled_packages=7、approved_packages=7；S4正式检索及枚举均0。#76已合并，青禾四处mailto修复及包级签核同步已完成；组长2026-12-04确认R3/R4技术复核通过，本轮据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)同步两包为`passed`，R3/R4尚未正式放行。**

第01—09节保留各次签核的原始快照，尤其第08、09节正文和章节哈希不改。其中“包级human_approved仍false”“7/9、466/514”“待技术修复”等是当时状态，**不能作为当前状态**；当前逐包结果与manifest口径以[第10节](#10-2026-12-04状态核对与当前交接口径)、[第11节正式放行记录](#11-2026-12-04第一批正式放行记录7包466片段)及[最新交接报告](beta-policy-handoff-validation.json)为准。本轮仅另记2026-12-04技术复核通过，原限定范围签核日期及范围不变，不新增R3/R4检索放行；第一批正式放行沿用#81授权。

审核记录独立于#41候选包技术交付。当前交接为原七包加青禾R3/R4两包；原8包/501片段批次及其签核登记仍保留旧青禾混合包作追溯基线，不能作为九包总数。签核不等于正式入库，第一批7包正式放行沿用#81；R3/R4正式放行仍需组长另行授权、独立技术验收与放行流程。

| 审核顺序 | 资料 | 片段 | 人工结论 | 建议时效 | 正式检索 |
| --- | --- | ---: | --- | --- | --- |
| 01 | 福大学〔2026〕23号本科生奖学金评定管理办法 | 59 | 组长签核通过 | current | enabled（#81第一批approved副本） |
| 02 | 校教〔2024〕7号创新创业实践与素质拓展学分认定管理实施办法 | 86 | 组长限定范围签核通过 | current | enabled（#81第一批approved副本） |
| 03 | 校教〔2026〕9号竞赛级别认定通知及三份附件 | 224 | 组长限定范围签核通过 | current | enabled（#81第一批approved副本） |
| 04 | 计算机学院2027届本科推免推荐资格方案 | 20 | 组长限定范围签核通过 | expired | enabled（#81第一批approved副本） |
| 05 | 计算机学院2027年推免接收复试方案及实施细则 | 9 | 组长限定范围签核通过 | expired | enabled（#81第一批approved副本） |
| 06 | 计算机学院各类院级奖学金评选通知 | 33 | 组长限定范围历史审核通过 | expired | enabled（#81第一批approved副本） |
| 07 | 2026年星火奖教奖学金评选通知 | 35 | 组长限定范围签核通过 | expired | enabled（#81第一批approved副本） |
| 08 | 青禾R3：实验室与科研团队 | 24 | 限定范围签核通过；邮箱链接已修复，2026-12-04组长技术复核passed | expired | blocked（未放行） |
| 09 | 青禾R4：研究方向与公开介绍 | 24 | 限定范围历史签核通过；2026-12-04组长技术复核passed | historical | blocked（未放行） |


## 01 本科生奖学金评定管理办法

- 审核人：项目组长（本人在对话中确认）；审核日期：2026-11-24。
- 原始签核：“我已人工复核福大学〔2026〕23号本科生奖学金评定管理办法，同意第01份资料审核通过，认可current时效及上述限定回答范围。先登记签核结论，暂不开放正式检索，继续审核第02份创新创业实践与素质拓展学分认定办法。”
- 基线：0251ec531c306eda21333eeb3d294425620d95a8；record_code：福大-2026-本科奖学金；version_no：beta-review-2026-11-23-1；version_id：c8f6bae5-c663-5a69-a2f8-df8642b62e05；候选包 blob：19b9198bbfcf6a996d1f3271cfd260c799e3a756。
- 来源：https://stuic.fzu.edu.cn/info/1032/6937.htm 。2026-05-18公布施行，第14条废止福大学〔2024〕37号。
- 现行性辅助核查所用公开证据链接： https://stuic.fzu.edu.cn/xsgl/gzzd.htm 、https://law.fzu.edu.cn/info/1064/13285.htm 、https://bio.fzu.edu.cn/info/1053/4993.htm 、https://miec.fzu.edu.cn/info/1034/3004.htm 。组长认可截至审核日的证据，不代表校方专门出具有效性证明。
- 辅助比对：59/59正文段落顺序一致、59/59 Markdown与JSON一致、59/59定位一致；HTML SHA-256 cdbb5410575e98f7bcd2a868dedaee1bf535ebb26c5de83c42e731771b90dc8c，Markdown SHA-256 6b47294ea131a6c7f60fa20d4683e4912c7bb5f92651ab64a90ed79ddde58fa0。
- 拟允许：校级通则中明确的通用参评条件、综合奖学金金额和综测排名门槛、实验班与非实验班评定比例、单项奖学金条件与金额上限、一般评审公示异议流程。
- 禁止：承诺个人获奖、以GPA排名替代综测排名、把排名门槛当实际获奖比例、无当期通知确认开放申请或实时名额、以通则代替国家或院级/社会专项具体细则。
- 放行前验收：必须核查多片段证据覆盖，特别是第5条排除条件、第7条排名与比例、向上取整和毕业年级规则，验证上述边界在检索和Agent中真实生效；不得以签核记录替代测试。候选包与manifest已同步登记`timeliness_verification_status=current`、`human_approved=true`；`retrieval_status=blocked`保持不变。放行前仍须完成多片段证据覆盖及Agent边界回归验收。


## 02 创新创业实践与素质拓展学分认定管理实施办法

- 审核人：项目组长（本人在对话中确认）；审核日期：2026-11-24。
- 原始签核：“我已人工复核校教〔2024〕7号创新创业实践与素质拓展学分认定管理实施办法，同意第02份资料限定范围审核通过，认可校级通用办法current时效及上述限制。登记签核结论，暂不开放正式检索，继续审核第03份2026竞赛级别认定目录及三份附件。”
- 基线：0251ec531c306eda21333eeb3d294425620d95a8；record_code：福大-2024-创新创业学分认定；version_no：beta-review-2026-11-23-1；version_id：e77bc47b-d65f-5056-aafd-56db7d294a10；候选包 blob：7696b86fcf8366a335cefdbcdfa2d772e8bade45。
- 来源：https://jwch.fzu.edu.cn/content.jsp?urltype=news.NewsContentUrl&wbtreeid=1095&wbnewsid=12993 。2024-05-30发布，2024-09-01施行；第27条载2016办法过渡安排和2022办法废止。本次原教务处页面访问受认证限制，辅助核查使用学院官方转载 https://xjzz.fzu.edu.cn/info/1083/3986.htm 以及执行通知 https://jwch.fzu.edu.cn/info/1039/13893.htm 、https://wx.fzu.edu.cn/info/1074/4179.htm 、https://civil.fzu.edu.cn/info/1352/15986.htm 、https://chem.fzu.edu.cn/info/1066/15820.htm 、https://art.fzu.edu.cn/info/1104/10750.htm 。组长认可校级通用办法现行性，不代表所有年级、专业或当期申报均适用。
- 辅助比对：75/75正文片段匹配；11/11表格、77行及单元格内容/rowspan/colspan匹配；86/86 Markdown与JSON、行号一致。此前未独立重算SHA-256，放行前补验。
- 拟允许：解释校级通用认定条件、原始分表、累计及重复获奖规则、团队前八名、2学分成绩记载、原则性办理流程。具体竞赛须另核适用目录和获奖时间。
- 禁止：原始分、学分、综测分直接互换；忽略年级、培养方案、时间及团队排名；承诺认定成功或当前申请开放；擅自解释第22条专业技术证书“学分”与第11条的换算关系。缺乏学院当期通知、专业适用依据或目录时追问/拒答。
- 放行前验收：补查文件SHA-256，验证竞赛目录跨年度、重复获奖、团队排名、原始分与最终成绩、一次记载限制及第22条单位歧义的实际回答边界。候选包与manifest已同步登记`timeliness_verification_status=current`、`human_approved=true`；`retrieval_status=blocked`保持不变。放行前仍须补验文件SHA-256并完成列明的回答边界回归。



## 03 2026竞赛级别认定通知及三份附件

- 审核人：项目组长（本人在对话中确认）；审核日期：2026-11-24。
- 原始签核：“我已人工复核校教〔2026〕9号竞赛级别认定通知及三份附件，同意第03份资料限定范围审核通过，认可2026版目录current时效及上述回答限制。登记签核结论，暂不开放正式检索，继续审核第04份2027届本科推免推荐资格方案。”
- 基线：0251ec531c306eda21333eeb3d294425620d95a8；record_code：福大-2026-竞赛项目级别认定；version_no：beta-review-2026-11-23-1；version_id：92e414c2-6b8c-5f69-b073-05921b0faa55；候选包 blob：830217e8fb85678aae724ef15e942c6a1f6f61af。
- 来源：https://jwch.fzu.edu.cn/content.jsp?urltype=news.NewsContentUrl&wbnewsid=14534&wbtreeid=1039 。2026-03-06发布，公布起作为学分认定、绩效核算等依据。公开执行依据：https://wx.fzu.edu.cn/info/1074/4179.htm 、https://art.fzu.edu.cn/info/1104/10750.htm 、https://math.fzu.edu.cn/info/1171/10393.htm 。不同学院历史证书过渡口径不完全一致，计算机学院具体口径尚未核实；本次官方原通知重访遇认证限制，原件核验基于仓库保存的官方快照。
- 独立技术核验：三份DOCX的205/205数据行、208/208含表头行、962/962单元格（统一空白与NFKC）一致；无gridSpan/vMerge、脚注/尾注引用或相关批注部件；10/10通知正文、3/3附件入口、224/224 Markdown/JSON及行号一致；5/5文件原始字节SHA-256匹配。哈希：competition.md=de6a9907444a99f3bf0aafe30a38286fb43e7223e67c6c0d4607d125bbf8fe0b；福州大学大学生学科竞赛级别认定（直接认定）一览表（2026年版）.docx=99e64a99830e59198843a26a9a2b2db19f326b777000ba1c43721fb57ec300ff；福州大学大学生学科竞赛级别认定一览表（2026版）.docx=596c62ee1f2694b08f421605275e0eb53161bdd5e247a40f149af2feef94704c；福州大学大学生体育类竞赛级别认定一览表（2026版）.docx=07a6abe9417a03e122118d28e1e302937a03ebe41c89261902ab932b21d7dd57；competition.html=3bb57a4513aa4851ce603efd34899b9e1cacd4bcfc09a239e0d9902a916d0042。
- 拟允许：带2026版限定查询原目录赛事名称、认定级别、附件及序号；按具体赛段、奖项、时间、团队身份等与第02份学分办法联合解释，必要时追问。
- 禁止：无依据将新版追溯至2026-03-06以前或当天证书；用赛事级别直接替代赛段/获奖等级；目录未列即断言不认定；将学分目录与奖学金A类、综测分混用；体育特殊规则或高水平运动员限制遗漏；教师绩效条文用于学生。跨年度个人认定缺学院口径时拒绝确定结论。
- 放行前验收：目录准确定位、时间与赛段边界、体育专项、两包联合多证据召回、未知赛事与不同评价体系隔离。候选包与manifest已同步登记`timeliness_verification_status=current`、`human_approved=true`；`retrieval_status=blocked`保持不变。跨年度个人认定及计算机学院具体过渡口径未核实，不在签核范围内。

## 04 2027届本科推免推荐资格方案（组长限定范围签核通过，未放行）

- 审核人：项目组长；最终签核日期：2026-11-29。最终人工决定：`approved_scoped`（限定范围人工审核通过，仅作2027届历史参考；正式检索继续`blocked`，全局`enabled_packages=0`，不移动到`approved/`）。
- 官方来源：https://ccds.fzu.edu.cn/info/1119/11932.htm；发布日期：2026-09-08。
- 候选包：knowledge_base/processed/alpha/pending-review/beta-2026-11-23/recommendation.json；record_code：计算机学院-2027-推免资格推荐；version_no：beta-review-2026-11-23-1；version_id：cfcfa918-e8f5-50a7-a1bb-fbff63862581；共20片段。
- 已完成核验：官方页面发布日期、原始HTML/PDF及4页PDF来源已核验，三文件SHA-256与元数据登记一致；20/20片段与来源单元、Markdown内容及页码定位一致。方案适用2027届本校本科生取得推荐资格，不是学院接收外校推免生复试方案。
- 已确认的时间与范围限制：2027届申请截止2026-09-09 21:00；综合测评材料统计截止2026-09-08 12:00；时效为`expired`，文件只能作2027届历史参考，不能外推下一届，也不能回答当前报名开放。
- PDF第4页版式复核（2026-11-25，已关闭）：原件SHA-256为39e96e8a22588c1b1b1d8fed10144df40df417b54a64ed1278395c6f85ed8fa7，与2026-11-19既有版式核验所用PDF相同；page4-layout.json登记的pdf_sha256一致，页面图像SHA-256为39389afd6e002a4d02a9f4cf40b5d8252c7d408b657bdbcd7f38472efb0d95c7。竞赛表4列、8条数据行（国际级4行、国家级4行），级别单元格各合并4行，个人/集体分值列完整；论文表4列、4条数据行，“论文”类别及作者条件合并单元格完整；表下注及志愿服务、参军、国际组织实习条款均完整。逐行提取与版面对应，无漏行、错列或错分值。
- 版本边界：2027版第4页仅列国际级、国家级竞赛分值共8行及论文分值4行；没有省部级/校级竞赛行，也没有知识产权表。不得从2025/2026版方案复制旧版表项补入本届规则。
- 志愿服务原文必须原样保留：“参加志愿服务：按志愿服务时长加原始分，0-30小时加原始分2分；30-60小时）加原始分4分，60-100小时及以上加原始分6分，不重复累加。”**组长已确认本项目采用以下解释口径**：设志愿服务时长为 h，`0 ≤ h < 30` 计2分（明确0小时也计2分）；`30 ≤ h < 60` 计4分；`h ≥ 60` 计6分；不重复累加，60小时及以上不设100小时封顶，30、60小时分别归入后一档。**必须明确这是组长确认的项目解释，不得表述成官方原文明确写出了左闭右开区间**，也不得回写或改动官方原件。原始分档（PDF第4页）、百分制公式及0.3%权重（PDF第2页）须分别引用对应页证据，不得混用。
- 其他文字问题：第4页“到国际组织实习”条款写作“参照《国家留学基金委与有关国际组织合作项目列表，加原始分3分”，原文缺少闭合书名号；保留原文，不擅自补出文件名称或项目范围。
- PR #57 复审与测试证据（merge commit `179e6181969c5e157c32a8ad2d8ccc3ef564ee0f`）：
  - 确定性志愿服务计分实现与 AgentWorkflow 集成已完成并通过复审；
  - 志愿服务专项测试：68 passed、32 subtests（[volunteer-scoring-focused-py31011.txt](evidence/volunteer-scoring-focused-py31011.txt)）；
  - Agent/HTTP 回归测试：395 passed、230 subtests（[volunteer-scoring-agent-regression-py31011.txt](evidence/volunteer-scoring-agent-regression-py31011.txt)）；
  - 全量测试结果：730 passed、2 failed、3 skipped（[volunteer-scoring-full-py31011.txt](evidence/volunteer-scoring-full-py31011.txt)）；两个失败均位于 `test_beta_reextraction.py`，并有合并前 main 基线复现记录（[volunteer-scoring-main-1060688-reextraction.txt](evidence/volunteer-scoring-main-1060688-reextraction.txt)）。不得将全量测试描述为全部通过，也不得将这两个基线失败误归因于志愿服务计分实现。
- Agent门禁与正式状态：公共门禁要求 `retrieval_status=enabled` 且 `metadata.temporal_notes.human_approved` 严格为 `true`。本轮已同步登记 `source_verification_status=verified`、`timeliness_verification_status=expired`、`temporal_notes.human_approved=true` 及 `manifest.human_approved=true`，但 **`retrieval_status` 保持 `blocked`**，20/20 片段仍全部未开放，全局 `enabled_packages=0`，未移动到 `approved/` 目录，不开放正式检索。
- 后续放行前技术验收要求：正式检索放行前仍须另行获得组长授权，并完成后续独立技术验收（含真实资料放行后检索召回、分页证据引用及全量回归核验）。
## 05 2027年推免接收复试方案及实施细则（限定范围签核通过，未放行）

- 审核人：项目组长（本人在对话中确认）；审核日期：2026-11-25。
- 原始签核：“我已人工复核福州大学计算机与大数据学院（软件学院）2027年推免接收复试方案，同意第05份资料限定范围审核通过，认可expired历史时效及上述限制。ZIP附件填写指导不纳入审核范围。登记签核结论，暂不开放正式检索，继续审核第06份资料。”
- 官方来源：https://ccds.fzu.edu.cn/info/1138/11961.htm；发布日期：2026-09-17。
- 候选包：knowledge_base/processed/alpha/pending-review/beta-2026-11-23/retest.json；基线：0251ec531c306eda21333eeb3d294425620d95a8；record_code：计算机学院-2026-推免复试参考；version_no：beta-review-2026-11-23-1；version_id：按原审核清单登记；候选包 blob：afd813bfc26f30b699fb709a745f6af91b50d457；共9片段。
- 签核范围：仅允许解释2027届接收推免生的历史复试方案正文；时效expired；不得回答当前开放报名、剩余名额或下一届规则；ZIP附件填写指导明确排除。
- 技术核验：retest.md/retest.html/retest.pdf三项SHA-256均与候选包登记一致；9/9 PDF页片段与Markdown内容完全匹配；原件定位PDF p.1—p.9。PDFium九页AI版式对照是既有辅助证据，不记作本次人工目视签核。
- 正式状态：人工签核台账记录限定范围通过；候选包与manifest已同步登记`timeliness_verification_status=expired`、`temporal_notes.human_approved=true`及`human_approved=true`；`retrieval_status=blocked`保持不变，未修改approved目录或生产代码。后续仍须另行授权并完成PR/技术验收方可放行。

## 06 计算机学院各类院级奖学金评选通知（组长已签核：限定范围历史资料；检索仍blocked）

- 人工审核决定：**组长于2026-11-25明确同意限定范围历史审核通过**。组长确认2026评选周期及各专项原文中的业绩参考期间，认可上述奖项名称处理；要求保留33个片段及技术核验结果，`timeliness_verification_status=expired`、`temporal_notes.human_approved=true`，但`retrieval_status=blocked`，暂不开放正式检索。
- 官方来源：https://ccds.fzu.edu.cn/info/1165/11707.htm；标题：关于做好福州大学计算机与大数据学院各类院级奖学金评选工作的通知；网页发布日期：2026-04-13。
- 候选包：knowledge_base/processed/alpha/pending-review/beta-2026-11-23/college-scholarship.json；基线：0251ec531c306eda21333eeb3d294425620d95a8；record_code：计算机学院-2026-院级奖学金；version_no：beta-review-2026-11-23-1；version_id：d04c3928-f9e5-5c43-95d5-9e82958454b0；候选包blob：028af0c81442d0ec975a6a9229b3f97256525b0f；共33片段。
- 独立技术核验：college-scholarship.html SHA-256 f481f8e757556a604a72da37de4e0e0de4f448e6dc528444a4a3a37508260e90；college-scholarship.md SHA-256 21e3f431f8b40f7ca8b8403e7e045fef435c5643238cc94b0f8185f211d54201；college-attachments.zip SHA-256 3023a76d80d3ff80ad5fa474727a4d754f1dc3b71774af15588f98505338902d。三项与包内登记一致；33/33 Markdown片段与JSON内容完全一致，33/33原件定位存在且唯一；HTML提取33个来源单元，1877个可见正文字符，未覆盖文本节点0。奖学金类别表共9行（含表头），原件rowspan=3、rowspan=2等合并单元格结构在转换稿中保留。
- 核心内容：四类院级奖学金。学科竞赛类20名（爱国者之星5000元×5、星火4000元×10、UPTOP3000元×5）；学术类10名（星火4000元×10）；学业类10名本科生（爱国者之星3000元×5、UPTOP3000元×5）；学生工作类20名（星火4000元×10、荣耀计算机2000元×10）。上述为原文计划名额和金额，不代表当前名额或个人获奖。
- 基本条件：正式学籍、在读全日制本科生和研究生；品德、纪律及学术诚信要求；原则上同一学生同一学年不能获得两个及以上单项4000元及以上的大额专项奖学金/助学金。专项条件不同：如UPTOP学科竞赛奖明确仅限全日制本科生；学业类限本科生；星火若干类别要求评选年度综测专业前40%（含）及相应竞赛/科研/学生工作表现，且三年内只能获评一次；学业类爱国者奖学金要求连续两学期专业排名前8%。
- 申报流程：学生只能选择申报任一类别，不可重复申报；只需符合该类别下属奖学金条件之一即可申报；年级初评、学院差额评选、公示后报捐赠方审批。通知未列明确申请截止时刻，不得补造。
- 年度口径补充核验（2026-11-25）：学院2026-04-30官方评审公示（https://ccds.fzu.edu.cn/info/1165/11723.htm）明确列出2026年“星火奖教金”“星火奖学金”“荣耀计算机奖学金”“UPTOP奖学金”“爱国者之星奖学金”，并说明依据2026年星火奖教奖学金通知及本院级奖学金通知评审，公示期2026-04-30至2026-05-07。另一个2026-04-20官方通知（https://ccds.fzu.edu.cn/info/1119/11710.htm）明确称2026年沿用2025年评选细则。综合这两份后续官方材料，可区分为：本通知所属评选/颁奖周期为2026年；正文“2025年度”、表格中的“2025年度两学期”及“2024-2025学年”等，是各专项要求提交的业绩/成绩参考期间。它们是不同时间维度，不应合并成一个年份，也不得把原文“2025年度”改写为“2026年度”。个别条件使用“评选年度”“参评年度”“上学年”，未给出统一换算定义，回答时应保留各条原词及表格字段，不自行替代。当前评审公示已结束，适合作为2026评选周期的历史资料；建议组长确认后将时效标为expired，而不是current。
- 奖项名称补充核验：2026-04-30官方评审公示采用“星火奖教金”“星火奖学金”“荣耀计算机奖学金”“UPTOP奖学金”“爱国者之星奖学金”五个完整名称；2026-04-20星火奖教奖学金通知将教师奖教金与学生奖学金分别列出。因此，原通知首段“星火奖教奖学金”可理解为项目/捐赠计划总称，具体学生奖项应称“星火奖学金”，教师奖项称“星火奖教金”，不能混为同一奖项。原通知类别设置表写“爱国者之星奖学金”，具体条件段落简称“爱国者奖学金”；后续公示使用全称“爱国者之星奖学金”，可将表格全称作为奖项标准显示名，但引用具体条件时保留原文简称，不改变原始文本。UPTOP与荣耀计算机名称获后续公示印证。
- 附件与隐私边界：本通知官方附件ZIP（https://ccds.fzu.edu.cn/system/_content/download.jsp?urltype=news.DownloadAttachUrl&owner=1776636274&wbfileid=18248426）SHA-256与候选包登记一致。ZIP内对应四类学生奖学金汇总表（学科竞赛类、学术类、学业类、学生工作类）；2026-11-19 form-attachment-audit 对其执行的是表头/合并单元格结构抽取，不是完整内容或公式审核。另一个独立附件包 `xinghuo-forms.rar` 属于第07份2026年星火奖教奖学金通知，内含教师汇总表和3份旧DOC申请表；不得把这3份教师DOC算作本第06份资料附件，也不得把教师评选条件混入学生奖学金。跨附件隐私审计共覆盖5个工作簿、6张工作表、3份旧DOC，未发现真实申请人/教师已填写记录，只有空白模板及占位示例；审计明确policy_approval=false、human_approved=false，且仅为隐私复核。附件表格尚未转换为正式政策正文，不可据此提供未经核验的详细填表指导。
- 时效与适用边界：组长已确认本资料仅限2026评选周期历史查询，时效登记为`expired`。各专项原文中的2025年度、2024-2025学年、上学年等业绩参考期间分别保留，不自行归一。不得用于当前申请、下一年度规则或个人获奖资格承诺。
- 人工审核结论（2026-11-25）：组长明确同意限定范围历史审核通过；认可2026评选周期及各专项原文中的业绩参考期间；认可类别设置表和后续官方公示中的奖项全称处理，并要求引用具体条件时保留原文简称。候选包元数据已同步登记`timeliness_verification_status=expired`、`human_approved=true`；`retrieval_status`保持`blocked`。本次签核不构成生产检索放行。
- 后续正式检索放行前验收：仍需区分本科/研究生与各专项对象；按类别保留表格rowspan语义；验证单一类别申报、类别内满足任一专项条件、大额奖学金互斥、星火三年一次及排名门槛的实际回答边界；将院级奖学金与校级通则、星火专项通知隔离。**当前人工审核已通过，但候选包和manifest均保持`retrieval_status=blocked`；未经组长另行明确授权，不得开放正式检索或移动到approved目录。**
 
## 07 2026年星火奖教奖学金评选通知（组长限定范围签核通过）

- 辅助审核日期：2026-11-25；组长人工签核日期：2026-11-25。组长明确同意“限定范围历史审核通过”：仅作为2026年度历史规则参考；不得用于当前或2027年度申请资格、开放状态、剩余名额或个人获奖承诺。
- 官方原文：https://ccds.fzu.edu.cn/info/1119/11710.htm；标题《关于做好2026年福州大学“星火奖教奖学金”评选工作的通知》；发布日期2026-04-20。
- 2025对照原文：https://ccds.fzu.edu.cn/info/1119/11125.htm；标题《关于做好2025年福州大学“星火奖教奖学金”评选工作的通知》；发布日期2025-05-12。
- 2026结果公示：https://ccds.fzu.edu.cn/info/1165/11723.htm；2026-04-30发布，公示期2026-04-30至2026-05-07，公示2026年星火奖教金、星火奖学金、荣耀计算机、UPTOP、爱国者之星五类推荐名单。只证明推荐名单公示已发生，不将其表述为捐赠方审批后的最终获奖结果。
- 候选包：knowledge_base/processed/alpha/pending-review/beta-2026-11-23/xinghuo.json；基线：0251ec531c306eda21333eeb3d294425620d95a8；record_code：计算机学院-2026-星火奖学金；version_no：beta-review-2026-11-23-1；候选包blob：71c1c3d0e881b7ea6aa491784c3ae65096764940；共35片段。manifest登记source_units=35、chunk_count=35、source_verification_status=verified、timeliness_verification_status=expired、retrieval_status=blocked、human_approved=true；manifest未提供version_id，不补造。
- 原件与转换稿核验：xinghuo.html SHA-256 f80fd20e4d0c07c8252e425075e642684131c80adbb1a600c64f371df5c773ac（保留UTF-8 BOM）；xinghuo.md SHA-256 89f52819eb6bf4c40cb6c04841c2a733fbc5d33c1702b94ed7b4e0bca378fcd5；xinghuo-forms.rar SHA-256 b99ec34294b07689725302a25aed8575057da551a040b6f7353484e7701d9ade（163092 bytes）。三项均与候选包登记一致；35/35 Markdown片段与JSON逐项完全一致，35个原件定位唯一且均存在；HTML抽取35个来源单元、1285个可见正文字符、未覆盖正文文本节点0。
- 通知总则：掌中云科技有限公司创始人洪森伟与周柳鸿夫妇定向捐赠100万元；款项实施5年、每年20万元，其中奖教金40%（8万元）、奖学金60%（12万元）。通知称“2026年沿用2025年评选细则”。
- 教师奖教金：对象为计算机与大数据学院在职教职员工；类别1优秀教师、类别2优秀竞赛指导教师（两类合计12人）、类别3优秀教育工作者（4人）；每年16人、每人5000元；连续三年只能获评一次。不得将教师师德、教学工作量或教师类别用于学生资格判断。
- 学生奖学金：对象为学院具有正式学籍的在读全日制本科生和研究生；基本条件含遵纪守法、在校期间未受过纪律处分、综测在本专业40%以内（含40%）、爱校荣校及集体责任意识。类别1为积极参与学院工作、表现突出的学生干部；类别2为参评年度学科竞赛、创新创业成绩突出；类别3为参评年度科研、论文成果突出。每年评选30人、每人4000元；连续三年只能获评一次。原文未给三个学生类别各自名额，不得自行按10/10/10拆分；亦未规定各类别细化评分、排序或并列规则。
- 资金核算：奖教金16×5000元=80000元；奖学金30×4000元=120000元；与年度8万元/12万元分配相符。此为内部一致性核验，不推导额外团队奖金。
- 项目团队边界：通知款项使用段提及学生项目团队，但正文未设置独立团队奖项类别、团队资格、名额、金额或申报流程。不得仅凭目的性表述回答“学生团队如何申请/能拿多少”。
- 报送流程与期限：各系、各单位于2026-04-26前将候选人纸质申请表、汇总表送学院党委办，电子版发送指定邮箱；通知安排2026年5月初成立评审委员会开展年度评选并举行颁奖仪式。截止日期是单位报送时点，不应改写成学生个人直接向邮箱申请。
- 2025/2026版本差异：2025通知写明每年3—5月开展“上一年度”的评选，并写“本评选办法自发布之日起试行两年”；2026通知改为2026年5月初开展“年度评选”，没有重述“上一年度”，也没有重述两年试行条款。教师及学生的对象、资格条件、类别、名额、奖励标准和“连续三年只能获评一次”与2025原文相同；报送截止由2025-05-16改为2026-04-26。2026通知的“沿用2025年评选细则”不能自动消除2026评选年度/参评年度统计口径的表述差异，也不能推定试行条款已被废止或完整续行。
- 附件范围与隐私：官方RAR下载地址https://ccds.fzu.edu.cn/2026nianxinghuojiangjiaojinshenqingbiao.rar；附件抓取HTTP 200，SHA-256与候选包登记一致。档案清单为1个教师汇总工作簿+3份教师类别一/二/三旧DOC；工作簿字段包括教师姓名、性别、出生年月、所属系、岗位类别、学历学位、职务职称、到校时间及教学/竞赛指导/工作业绩等；未发现独立学生申请表。2026-11-20隐私审计未发现真实申请人/教师已填写记录：工作簿只有占位示例，3份DOC填写区为空白；DOC含VBA/P-code，但未执行宏。审计policy_approval=false、human_approved=false，且明确仅为隐私审计，不代表政策批准或附件填写指导完成。
- 附件覆盖缺口：学生细则在通知正文内，但RAR本身未见学生专用申请表；第06份院级奖学金通知及其分类汇总表虽存在相近学生星火奖类别，且已由组长限定范围历史审核通过，但这不代表其附件就是第07份通知的学生专用申请表；不得未经官方确认就把第06份附件视为第07份学生申请表的正式替代。应向学院确认学生申请表/汇总表实际使用哪一份。
- 元数据一致性问题：metadata.deadline_on=2026-04-26，但import_snapshot.deadline_on为空；metadata.effective_on=null，但import_snapshot“生效日期”写2026-04-20，而通知没有明确单独写明生效日期，不应仅因发布日期就认定生效日；import_snapshot“适用年级=全体本科生”与正文学生对象“全日制本科生和研究生”不一致，需修正/确认。以上仅记为候选包元数据问题，不直接改包。
- 组长限定范围签核结论（2026-11-25）：同意按2026年度历史规则参考通过；范围仅限通知正文已核实的2026年规则，教师与学生条款严格隔离；参评年度统计口径、学生专用申请表和学生项目团队资格均不作推断；相关缺口必须在回答中明示。
- 时效与检索：截止2026-04-26，且2026-04-30至2026-05-07已有推荐名单公示，故timeliness_verification_status=expired；source_verification_status=verified；retrieval_status=blocked。候选包与manifest已同步登记`timeliness_verification_status=expired`、`temporal_notes.human_approved=true`及`human_approved=true`；`retrieval_status=blocked`保持不变，未修改approved目录。正式检索仍不开放。
- 后续非签核阻塞项：如需扩大到学生申请表填写指导或学生项目团队资格，须先向学院确认正式表格和具体规则；如需回答参评年度/统计周期，须取得学院明确解释。上述事项不影响本次限定范围历史签核，但在确认前不得越界回答。


## 08 青禾R3：实验室与科研团队（组长限定范围签核通过，技术修复前不释放）

- 辅助审核日期：2026-11-25；组长于2026-11-25确认限定范围历史签核通过。该签核不等于正式检索放行；四处错误href修复并复验前，资料包继续blocked。
- 官方最终通知：https://ccds.fzu.edu.cn/info/1160/12008.htm；标题《关于2026-2027学年“青禾计划”本科生进实验室报名的通知》；发布日期2026-10-16。正文规定面向“我院全体本科生”，按附件1选择实验室，将附件2电子版于10月31日前发送到对应实验室联系邮箱；各实验室初选后组织面试或笔试。截止日已过，当前招募、余量及联系方式可达性均未核实。
- 区分前期需求申报：2026-10-09通知（https://ccds.fzu.edu.cn/info/1160/11988.htm）是向计算机学院、数字中国研究院、医工交叉研究院各实验室征集需求，不是学生报名通知。学生适用范围以10-16最终通知“我院全体本科生”为准，不推断其他学院学生可申请。
- 候选包：knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r3.json；转换稿：knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/texts/qinghe-r3.md；record_code：计算机学院-2026-青禾计划-R3；version_no：beta-b8-2026-11-23-1；version_id（交接验证报告）：971a0297-6295-52d5-8efe-4cfd3e2f72db；包blob：08baafb5d69ba486c5f4a92d8211b48c85a6d416；24片段。
- 原件与SHA-256：qinghe-labs.xlsx 233ec737ae79b7b366202816211fb6ee5575b75fe241f9ef88a8d79fc0bc3fed（28028 bytes）；qinghe-registration.docx 1b13c52218225fd2398101b97da56a1214f03abcab42d92773d48fddb26aed85（13692 bytes）；qinghe.html 2e309abaf05184e86ffc39c6759a40d10480a66ee3241916972af8dfa46ca94c；qinghe-r3.md 728fab26be893c4845a5a0129a4402011def3d768c05b02a7183ab3cf0c07015（36269 bytes）。本轮对仓库保存的原件字节独立重算SHA-256，均与候选包files登记一致；这不等于本轮从学院站点重新下载附件。
- 表格结构/转换证据：作者提交的qinghe-conversion-audit.json记录Sheet1/Sheet2/Sheet3，Sheet2、Sheet3为空；仅Sheet1标题区A1:I1合并；无隐藏sheet、行或列；24条实验室记录；226个非空单元格、转换226、未覆盖0。该转换审计是作者提交证据，本轮未用Excel/LibreOffice独立重新渲染/解析XLSX二进制，不能将其表述为独立版式复验。
- 独立交叉检查：R3 JSON 24 chunks、R3 Markdown 24个小节、source-map 24条映射；原始行号1—24连续，Sheet1!A3:I3至A26:I26共24个唯一行定位；逐条将source-map所选字段与对应Markdown片段比对，24/24行无字段缺失/不匹配。R3选择ABDEFGH（序号、名称、地点、联系人、联系信息、计划接收人数/条件、考核方式）；R4选择ABCI（序号、名称、简介、成果/公开介绍），仅A/B作为共同标识，R3不包含R4简介/成果字段。未发现R3/R4字段串包。
- 分类与同名处理：R3/R4各24条，独立DocumentPackage；序号保留。同名“EDA创新实验室”第14、15条地点、联系人和计划人数不同，未合并；第8条“空间数据挖掘与信息共享教育部重点实验室”和第18条“……（高嘉良课题组）”也保留为不同记录。符合按原序号分流，不按名称强行合并。
- 缺失值处理：第24条D26、H26原表为“无”，source-map标记missing，R3文本显示“未提供（原表为‘无’或空白；不能推断）”；不推断地点或考核方式。第8条只列电话未列邮箱；第11条G13原值仅“5”、第23条G25原值仅“6”，不额外补单位或条件；第24条G26保留“2/对EDA感兴趣”原值。
- 联系链接问题（P1，正式释放前应修）：第9条F11原单元格超链接为http://lzc@fzu.edu.cn（文本邮箱lzc@fzu.edu.cn）；第10条F12为http://rcheng@fzu.edu.cn（文本邮箱rcheng@fzu.edu.cn）；第21条F23为http://qinqinzhou@fzu.edu.cn（文本邮箱qinqinzhou@fzu.edu.cn）；第24条F26为http://309568144@qq.com（文本邮箱309568144@qq.com）。这4个URI把邮箱误写成http URL，且“原单元格链接”文本进入R3 chunks；不得作为可点击网页链接输出。建议技术修订时保留邮箱纯文本、删除错误href，或在人工确认后明确改成mailto；不得静默把它们当网页链接。
- 适用/时效边界：metadata适用范围为计算机与大数据学院（软件学院）本科生，具体实验室按原行条件；专业、届别未明确，不推断不限。metadata.deadline_on=2026-10-31、timeliness_verification_status=expired、policy_status=当期报名已截止；import_snapshot中的“截止日前有效”是2026-10-21时点的旧快照，不能覆盖当前expired状态。接收人数是当时计划，不是当前余量；联系方式是公告附件发布时信息，未核实目前可达。
- 报名表附件：qinghe-registration.docx在包中保存且SHA匹配，但本轮未独立检查其表单字段/版式；不提供逐栏填写指导。可在历史流程中说明当时通知要求使用附件2，具体表格填写内容不作推断。
- 组长确认的签核范围：仅作为2026—2027学年青禾计划历史名单，解释24条记录的名称、地点、当时公开联系人/联系方式、计划接收人数、原行接收条件、考核方式和10月31日前报名流程；明确报名已截止、人数和联系渠道均为历史信息。禁止回答当前是否招募、实时余量、目前联系人是否有效、个人当前能否进入；不扩大为全校本科生；不合并同名记录；不补全缺失字段；不提供未审核的报名表填写指导。四个错误href须在正式释放前技术修正。
- 当前状态：source_verification_status=verified；timeliness_verification_status=expired；组长限定范围人工签核已通过；候选包JSON的metadata.temporal_notes.human_approved仍为false，retrieval_status仍为blocked（未修改候选包标记）。四处错误href修复、重新核验及后续统一放行前不得进入正式检索。交接验证报告显示R3 24/24 chunks hidden，#45 category map及#51 Retriever lookup signatures matched；旧35片段混合包仍为追溯基线，不得与R3/R4同时开放。未修改候选包、manifest、approved目录或生产状态。


## 09 青禾R4：研究方向与公开介绍（组长限定范围历史审核通过）

- 辅助审核及组长签核日期：2026-11-25；人工审核结果：组长限定范围历史审核通过。用户确认保留第08、16/17、18、22、23条异常说明；R4保持historical，不因签核而改成current。
- 官方来源：2026-10-16《关于2026-2027学年“青禾计划”本科生进实验室报名的通知》（https://ccds.fzu.edu.cn/info/1160/12008.htm）。学生报名通知面向“我院全体本科生”；附件1为实验室需求一览表，附件2为报名表。2026-10-09前期需求征集通知（https://ccds.fzu.edu.cn/info/1160/11988.htm）面向计算机学院、数字中国研究院、医工交叉研究院各实验室征集需求，不能把“需求申报单位”扩大解释为学生报名对象。截止日及报名资格属于R3，不由R4承担。
- 候选包：knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r4.json；转换稿：knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/texts/qinghe-r4.md；record_code：计算机学院-2026-青禾计划-R4；version_no：beta-b8-2026-11-23-1；version_id（交接验证报告）：97e81dbb-1972-5798-90d6-fef650abd223；包blob：8a58e9729b54e8c78e0882d629fb74a3192b61d6；24片段。
- 独立结构核验：R4 JSON 24 chunks、Markdown 24个小节、source-map 24条映射；原始行号1—24连续，Sheet1!A3:I3至A26:I26共24个唯一行定位。逐条将source-map字段与对应chunk核对，A/B/C/I四列共96个非空字段值均在对应chunk中，24/24行无字段映射缺失/不匹配；24/24 chunk均带有“2026年10月官方附件中的历史公开介绍”提示。R4只保留序号、名称、简介、科研成果/学生典型事迹字段；与R3的联系、条件字段分开。R4与R3按原序号配对，不合并同名条目。
- SHA-256：需求一览表xlsx 233ec737ae79b7b366202816211fb6ee5575b75fe241f9ef88a8d79fc0bc3fed（28028 bytes）；R4 Markdown e7ec791d3b1696a8cd9048bef4e0f853506598d1dd93e2562b1342c6a8fb0a4b（30677 bytes）；qinghe.html 2e309abaf05184e86ffc39c6759a40d10480a66ee3241916972af8dfa46ca94c（31682 bytes）；报名表docx 1b13c52218225fd2398101b97da56a1214f03abcab42d92773d48fddb26aed85（13692 bytes）。本轮独立重算仓库保存的xlsx、R4 Markdown和HTML哈希，均与包登记一致；docx哈希沿用包登记/前一轮R3核验结果，本轮没有重新下载或解析报名表。
- 工作簿转换审计：作者提交的qinghe-conversion-audit.json记录3张sheet（Sheet2/3为空）、仅Sheet1标题区A1:I1合并、无隐藏sheet/行/列、24条记录、226个非空单元格转换226、未覆盖0。该226单元格为整份工作簿审计数，不是R4单独96个字段数。本轮未能从学院网站重新下载二进制附件，也未用Excel/LibreOffice独立重新渲染工作簿；合并单元格/隐藏结构仍以作者审计为依据。
- 超链接核验：source-map记录34个嵌入式超链接、33个唯一URL；R4 Markdown另含普通文本URL（不是每个都带Excel hyperlink关系）。仅发现一条非HTTPS嵌入链接：第18条I20的http://adcfj.cn/sirc/door/team/TeacherList/Detail?personId=1273，本轮访问超时，未验证可达性；不得将其当作已核验链接。第1条学习强国视频链接访问返回cache miss；但福建省政府2025-05-25报道（https://www.fujian.gov.cn/xwdt/mszx/202505/t20250525_6917805.htm）及福建日报数字报（https://fjrb.fjdaily.com/pc/con/202505/25/content_452666.html）可访问，支持2025年超算团队获奖报道。政府报道说“自2018年以来第六次获得总决赛一等奖”，不应扩大改写为“连续六年每年均进入总决赛”。
- 外部链接抽查：福大官方个人页可访问的包括第2条张浩、第3条陈飞、第5条廖龙龙、第14条陈家瑞、第15条刘耿耿、第16/17条陈光永、第20条印佳丽、第21条周勤勤、第24条邓新国；赖志宸个人主页和程日个人主页亦可访问。链接可访问只证明页面存在，不等于逐项证明R4整段团队介绍。第6条IDEA教师页访问超时；第18条外部教师页访问超时；第22条ROIS官网访问超时；第8、23条没有单独链接。第22条可检索到的ROIS博客为2020年纳新介绍，只能作为团队历史来源，不能代替2026年现状核验。
- 需特别保留的语义边界（P1）：第8条I10“科研成果与学生典型事迹”字段实际是林梦婧个人简介/履历，并非实验室成果或学生典型事迹，且没有独立来源链接；若保留，应明确标成“原表I列个人简介”，不能重述为实验室成果。第16、17条均指向同一陈光永教师主页（https://ccds.fzu.edu.cn/info/1202/8884.htm），页面研究方向主要为机器学习、计算机视觉、系统辨识，不能单独证明“高效学习与智能计算”与“知识推理”两个组的全部具体方向；需要资料提供者确认链接是否有意共用，不能因此合并两个条目。
- 时效变化提示（P1）：第5条廖龙龙教师主页（https://ccds.fzu.edu.cn/info/1207/8330.htm）官方页面发布日期为2026-11-16，晚于本轮附件2026-10-16；当前页面列出可信边缘智能、VLA、多智能体知识图谱协同、联邦学习等方向，与R4当时的“多模态深度学习、多智能体系统开发”有交集但并不相同。R4必须保留为2026-10附件快照，不能拿较新主页覆盖原始历史字段，也不能把R4说成当前方向。
- 分类边界（P1）：第14、15条均名为“EDA创新实验室”，但原序号和对应教师主页不同，必须保留独立；第24条“EDA”亦独立。第8条空间数据挖掘与信息共享教育部重点实验室与第18条“……（高嘉良课题组）”按原序号独立，不因名称前缀相同而合并。第22条ROIS原文自称学生发起的兴趣团队，应称“团队”，不要擅自改称正式实验室。第23条医学影像人工智能实验室原文说明依托福州大学医工交叉研究院；该研究院为学校直属新型研究机构，不能把第23条说成计算机学院内部普通实验室，也不能省略其医工交叉属性。
- 其他回答边界：第9、18条等原文含“欢迎本科生加入”等招募措辞，只能作为2026年附件原文引用，不代表当前仍招募；第11、12、13、18、23条中的学生论文、竞赛、升学、项目和专利叙述是原表历史介绍，不保证个人结果或当前可获得机会；不得承诺本科生必然发表论文、获奖、推免或进入某组。第22条旧学院名称“数学与计算机科学学院”是2013年团队起源表述，不应改写成当前学院归属。
- 组长限定范围历史签核结论：仅允许将R4作为2026年10月官方附件中的24条历史研究方向与公开介绍，说明原表记录的团队名称、简介、原表列出的成果/学生事迹及原始链接状态；必须标注来源日期和历史属性。不得作为当前研究方向或招生依据，不得据此回答当前研究方向是否变化、当前导师/团队组成、是否招募、个人资格、实时名额、当前成果或保证性结果；R4不得替代R3回答接收条件/报名流程。按组长意见保留第08、16/17、18、22、23条异常说明，不将这些限制扩大为历史资料整体不予签核。
- 当前状态：source_verification_status=verified；timeliness_verification_status=historical；retrieval_status=blocked；metadata.temporal_notes.human_approved=false。组长已完成限定范围历史签核，但R4 24/24 chunks仍blocked；本次仅登记人工签核结论，未修改候选包、manifest、approved目录或生产检索状态。


进度：9/9个候选包均已获得组长限定范围人工签核结论；其中7/9个包（466/514片段）已同步包级人工签核标记。青禾R3/R4仍待技术修复或签核标记同步；0/9包正式放行，全部保持blocked。


## 10 2026-12-04状态核对与当前交接口径

核对基线：`main@2e4d532ea372f36d168330f50fbb1ddd497b2235`，包含#83/#85/#86及#81第一批正式放行。当前限定范围签核及包内标记同步为9/9、514/514；正式检索放行为7/9、466/514片段；下表只展示pending-review候选原件，因此检索列仍为blocked，approved副本状态见第11节。下表与审核清单、两个manifest及交接报告逐包对照，不将台账中的旧快照计数当作当前计数。

| 场景 | 候选包 | 片段 | 原签核日期/审核人 | 包human_approved | manifest human_approved | 时效 | 检索 |
|---|---|---:|---|---|---|---|---|
| S1 | [competition](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/competition.json) | 224 | 2026-11-24 / 组长 | true | true | current | blocked |
| S1 | [innovation](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/innovation.json) | 86 | 2026-11-24 / 组长 | true | true | current | blocked |
| S2 | [scholarship](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/scholarship.json) | 59 | 2026-11-24 / 组长 | true | true | current | blocked |
| S2 | [college-scholarship](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/college-scholarship.json) | 33 | 2026-11-25 / 组长 | true | true | expired | blocked |
| S2 | [xinghuo](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/xinghuo.json) | 35 | 2026-11-25 / 组长 | true | true | expired | blocked |
| S3 | [recommendation](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/recommendation.json) | 20 | 2026-11-29 / 组长 | true | true | expired | blocked |
| S3 | [retest](../../../knowledge_base/processed/alpha/pending-review/beta-2026-11-23/retest.json) | 9 | 2026-11-25 / 组长 | true | true | expired | blocked |
| S4 | [qinghe-r3](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r3.json) | 24 | 2026-11-25 / 组长 | true | true | expired | blocked |
| S4 | [qinghe-r4](../../../knowledge_base/processed/alpha/pending-review/qinghe-b8-2026-11-23/qinghe-r4.json) | 24 | 2026-11-25 / 组长 | true | true | historical | blocked |

- 原七包的签核依据为[已有登记](beta-human-approval-registry.json)中对应approved_scoped记录；R3/R4依据本台账第08/09节，保留原2026-11-25审核人、日期、范围及特殊限制。状态核对日不替代原签核日。
- 原批次manifest仍有8条、501片段，其中7条true/466片段，旧qinghe.json为false/35片段；B8 manifest有2条、48片段，2条均true。当前交接排除旧混合包，因此是7+2=9包、466+48=514片段。原八包登记中的human_approved_packages=7没有错误，不得为凑九包改成9或给旧包继承签核。
- 第08节邮箱href问题已由#76修复为mailto，原始href/单元格/原件SHA完整保留；第09节R4原始正文及链接不改。技术修复完成不增加签核范围，也不构成正式A4通过。
- R3仍expired，deadline_on=2026-10-31；R4仍historical。不得证明当前仍招募、当前接收资格、实时剩余名额、联系方式仍有效或当前研究方向未变化；R4不替代R3的接收条件及报名流程。同名记录、缺失值和第08、16/17、18、22、23条特殊说明继续保留。
- 技术复核结论：组长2026-12-04确认R3、R4技术复核通过，依据[2026-12-04独立技术复核记录](../../../knowledge_base/processing/policy-review/2026-11-23/qinghe-technical-review.json)同步包内和B8 manifest的技术状态为`passed`。原始复核包SHA绑定main@ea30d7c，摘要仅排除技术状态字段；原限定范围签核与正式放行分别管理。#79历史验收报告及JSON证据已恢复为#81合并后的版本；#84独立技术验收报告和JSON已完成并纳入本PR，见[当前独立报告](qinghe-technical-review-prerelease-report.md)，不覆盖原快照。原签核台账第01—09节不变。
- 当前pending-review九个候选原件仍blocked；approved第一批精确7包466片段、enabled=7，S1=310、S2=127、S3=29；S4正式检索及枚举为0。R3/R4与旧青禾混合包不得移入approved或启用，本轮不新增正式放行，不开展真实Qwen/A4业务验收。
- 本轮核对入口与证据：[审核清单](beta-policy-approval-checklist.md)、[交接验证报告](beta-policy-handoff-validation.json)、[本轮最终同步复验](qinghe-technical-review-final-sync.md)。


## 11 2026-12-04第一批正式放行记录（7包、466片段）

- 授权人：项目组长；放行日期：2026-12-04；基线：`main@ea30d7c`（含 #77、#79、#80）。本节仅追加正式放行记录，**不修改第01—09节原始人工签核内容及第08、09节固定哈希**。
- **第一批正式放行（`knowledge_base/processed/alpha/approved/`）**：**7个资料包、466个片段**（`enabled_packages=7`、`human_approved_packages=7`）：`competition`（224，`current`）、`innovation`（86，`current`）、`scholarship`（59，`current`）、`college-scholarship`（33，`expired`）、`xinghuo`（35，`expired`）、`recommendation`（20，`expired`）、`retest`（9，`expired`）。仅在 `approved/` 副本中将 `metadata.retrieval_status` 置为 `enabled`，其余字段与 `pending-review/` 原件逐字段一致；历史资料时效（`expired`）未修改。
- **严格隔离与未放行范围**：青禾 `qinghe-r3`（24片段，`expired`）与 `qinghe-r4`（24片段，`historical`）本轮不放行，继续保持 `blocked`；旧青禾35片段混合包 `pending-review/beta-2026-11-23/qinghe.json` 继续保持 `blocked` 且 `human_approved=false`，未进入 `approved/`；`pending-review/` 全部原件保持原样未改动。
- **正式检索范围**：仅限第一批 7 包（S1=310、S2=127、S3=29），S4（`COLLEGE_RESOURCES`）正式检索命中为 0。
- **历史审核说明口径**：`approved/*.json` 内 `inclusion_reason`、`verification_note` 仍保留原签核时“正式检索尚未放行”“`retrieval_status` 继续 `blocked`”等历史审核表述（未改写原签核文本以保持副本可追溯一致）；**当前正式放行与启用状态以 [approved/manifest.json](../../../knowledge_base/processed/alpha/approved/manifest.json) 及各 `approved/*.json` 包内 `metadata.retrieval_status=enabled` 为准**。
- 关联文档：放行前历史快照见 [#79 放行前技术验收报告](kb-prerelease-acceptance-report.md)；第一批正式放行实测与回滚方案见 [第一批正式放行验收报告](kb-batch1-release-report.md)。


## 12 2026-12-05第二批正式放行记录（9包、514片段）

授权人：项目组长。本次授权在当前会话明确给出，仅新增R3/R4各24片段的历史检索；正式库累计9包514片段。原第01—09节、固定哈希和2026-12-04技术复核记录保持不变，本节不形成新的技术复核通过结论。

R3保持expired、截止日期2026-10-31，仅解释2026—2027学年历史招募、报名流程、当时接收条件、计划人数及联系人；R4保持historical，仅解释2026年10月历史名录、研究方向及公开介绍。所有原签核特殊限制继续有效。禁止确认当前招募、实时名额、当前个人接收资格和现行研究方向。

正式副本与候选包仅metadata.retrieval_status不同；全部pending-review原件保持blocked，旧35片段混合包保持human_approved=false且不进入正式库。新版本原文证据修订未完成，R3截止日期查询保留D4拒答。

第一批与修复前第二批验收快照不覆盖。当前复验使用scripts.verify_beta_kb_batch2_release；最终复验另存kb-batch2-final-reverification-2026-12-05.json。PR B基于PR A合并后的main提交审查，不自动合并。
