# AI 原生数据开发 · 文档库

> 主题：把「AI 写 SQL」升级为「可交付、可审计、可沉淀」的数据开发流水线。
> 素材来源：6 份内部材料（3 篇 JoySpace 文档 + 3 场会议纪要）+ 1 篇外部研究 + DataStack 1.0.0 三份官方手册。
> 维护：sunchenyu8｜整理日期：2026-12-11｜版本：v1.2

## 在线版（推荐先看这个）

- 一页学习地图（可视化）：[`ai-data-dev-learning-map.html`](../ai-data-dev-learning-map.html)
- **阅读 Markdown**：GitHub 仓库内点 `.md` 会直接渲染；在 Pages 上请把地址里的 `.md` 去掉（Jekyll 已渲染为 HTML），例如
  `/docs/01-handbook/learning-manual`、`/docs/02-practice/practice-manual`。本页的渲染版就是 `/docs/`。

## 分类目录

| 类别 | 文件 | 内容 | 建议读者 |
|---|---|---|---|
| **① 学习手册** | [`01-handbook/learning-manual.md`](01-handbook/learning-manual.md) | 原理与机制：四个断点、五类失败、五层架构、两个 LOOP、剧本、本体、语义层、B0–B5、思维链、角色、实验证据、14 条反模式、两周路径（约 4.8 万字） | 所有人；第一次接触者从头读 |
| **② 实践手册** | [`02-practice/practice-manual.md`](02-practice/practice-manual.md) | 可直接抄用：30/60/90 天路线、S0–S5 与 B0–B5 清单、改表七步、14 个模板（PRD 六要素 / contract.json / assets.json / 本体五要素 / 澄清问题卡 / 剧本卡 / SQL 三层注释 / 开发推理过程 / 验收报告 / 评测集 / 回流申请单 / 依赖台账）、G0–G5 门禁、10 个过程指标（约 2.8 万字） | 要动手的人；按需查模板 |
| **③ 素材原文** | [`03-sources/01-wealth-ai-data-dev-sharing.md`](03-sources/01-wealth-ai-data-dev-sharing.md) | 《财富AI数开实践分享》全文导出（主来源：五层架构 / 两个 LOOP / B0–B5 / NL2DSL2SQL / 2×2 实验） | 想追溯出处的人 |
| | [`03-sources/02-datastack-modeling-workflow.md`](03-sources/02-datastack-modeling-workflow.md) | 《蓝军--DataStack 数据建模全流程》（本体 OSI / 三环节 / 资产四级 / 剧本库建设） | 同上 |
| | [`03-sources/03-data-bp-role.md`](03-sources/03-data-bp-role.md) | 《数据BP 角色方案》（三角色 / 必答三问 / 不做清单 / S0–S5 / G0–G5 / 能力模型 L1–L3 / 三件套标准） | 角色设计与汇报 |
| | [`03-sources/04-joyminutes-requirement-review-20261208.md`](03-sources/04-joyminutes-requirement-review-20261208.md) | 慧记·需求评审落地推进（需求三分类、验收 6 要素 2+4、个人化本体模板、打回机制） | 落地推进组 |
| | [`03-sources/05-joyminutes-wealth-sharing-20261208.md`](03-sources/05-joyminutes-wealth-sharing-20261208.md) | 慧记·财富AI数开实践分享（版本三台阶、三痛点、四层架构、Playbook 需求分布、改表三步） | 同上 |
| | [`03-sources/06-joyminutes-brd-prd-trd-20261204.md`](03-sources/06-joyminutes-brd-prd-trd-20261204.md) | 慧记·BRD→PRD→TRD 流程讨论（阶段边界、澄清两层次、澄清成本 20 问题/2–4h、质量门禁） | 流程设计者 |
| | [`03-sources/07-dataduo-shuda-manual.md`](03-sources/07-dataduo-shuda-manual.md) | **《DataDuo-数搭使用手册》**：工程目录、技能清单与执行顺序、DongDP MCP 前置、知识目录、对外分享部署 | 要上手数搭建本体的人 |
| **④ 外部参考** | [`04-references/data-ontology-lock-in.md`](04-references/data-ontology-lock-in.md) | 《数据本体：一种更温和的锁定》（Constellation Research）：本体锁定机制、五条自有化原则、内部锁定四形态 | 负责本体治理 / 汇报风险的人 |
| | [`04-references/industry-ontology-practice.md`](04-references/industry-ontology-practice.md) | **Palantir 本体论与七层架构**：语义层 + 动力层、七层与「承重墙」、六条可用结论、对我们材料的 4 条修订建议、待核实清单 | 做对标与方案评审 |
| **⑤ 补充资料** | [`05-supplements/README.md`](05-supplements/README.md) | 可落地的外部标准与开源实现：筛选标准、覆盖范围、与架构的对应关系 | 做技术选型与方案评审 |
| | [`05-supplements/standards-and-toolkit.md`](05-supplements/standards-and-toolkit.md) | 7 项事实卡片（Apache Ossie / ODCS / OpenLineage / sqlglot / Cube / BIRD / GX）：是什么、对应哪环、最小落地动作、怎么验证 | 同上 |
| | [`05-supplements/recipes.md`](05-supplements/recipes.md) | 6 个配方：改表校验、字段级血缘、契约映射、语义导出、评测集、门禁流水线（含**实测输出**） | 要动手落地的人 |
| | [`05-supplements/tools/sql_guard.py`](05-supplements/tools/sql_guard.py) | 可直接跑的改表校验器 + `samples/` 三份样例 SQL | 数据开发 / CI |
| **⑥ 本体建设** | [`06-ontology/ontology-howto.md`](06-ontology/ontology-howto.md) | **本体到底怎么建**：七个阶段、五要素填法（含歧义拆分）、三个关键决策、五条验收门禁、五个坑、起手式 | 要建本体的人 |
| | [`06-ontology/templates.md`](06-ontology/templates.md) | 9 个模板（场域声明 / 资产清单 / 候选术语表 / 五要素表 / 绑定表 / 映射三元组 / 澄清卡 / 门禁清单 / 30 天推进表）+ 3 个可直接用的提示词 | 同上 |
| | [`06-ontology/scenario-template.md`](06-ontology/scenario-template.md) | **一人一场景·一周冲刺模板**：case 反推选场景 + 工时按量计价 + D1–D5 排期 + 自检八条 + 与公共层对齐项 | 接任务开干的每个人 |
| | [`06-ontology/04-extraction-rules.md`](06-ontology/04-extraction-rules.md) | **抽取规范**：规则三层（结构/抽取/准入）、必收-可缓-拒收、4 条推断规则、重合率量化“多主观”、三层卡口 | 定规则的负责人 / 全员开工前 |
| | [`06-ontology/05-package-layout.md`](06-ontology/05-package-layout.md) | **本体包结构**：7 个核心 YAML + 4 个扩展 + ossie 产物 + 码值登记处，逐文件职责/禁写、抽取顺序、最小可用包 | 自己建包的人 |
| | [`06-ontology/package-template/`](06-ontology/package-template/) | **可直接复制的包模板** + [`validate.py`](06-ontology/package-template/validate.py) 单包结构校验 + [`cross_check.py`](06-ontology/package-template/cross_check.py) 跨包一致性检查 + good/bad/multi 三组样例 | 每人开工第一件事 |
| **⑦ DataStack 官方** | [`07-datastack/README.md`](07-datastack/README.md) | **DataStack 1.0.0 资料归档**：五个亮点、三份手册导航、关键仓库与权限、与我们五要素的映射、**三处官方文档口径不一致** | 用 DataStack 的人 |
| | [`07-datastack/01-user-manual.md`](07-datastack/01-user-manual.md) | 用户手册：版本特性、安装与天工切换、提示词骨架、数据采集目录、开发/验收指令、财富 loop 四步 | 数据开发同学 |
| | [`07-datastack/02-developer-manual.md`](07-datastack/02-developer-manual.md) | 开发者手册：三个仓库与目录规范、agent 门禁、提交前检查、本体与语义开发命令 | 改 DataStack 的人 |
| | [`07-datastack/03-ontology-skill-manual.md`](07-datastack/03-ontology-skill-manual.md) | **本体 Skill 操作手册**：包目录 8 个 YAML 职责表、分层红线、六类操作、10 节点消费协议、发布前 12 条检查 | 建本体包的人（与⑥配套） |
| **⑧ 逻辑数仓** | [`08-logical-dw/README.md`](08-logical-dw/README.md) | **逻辑数仓知识归档**：是什么、解决什么、五个概念辨析、四份子文档导航、与本体/DataStack 的分工 | 做指标体系与问数的人 |
| | [`08-logical-dw/01-background.md`](08-logical-dw/01-background.md) | 传统数仓三大问题完整论证；LDW / Data Fabric / Data Mesh 三家定义与对比 | 立项与汇报 |
| | [`08-logical-dw/02-concepts.md`](08-logical-dw/02-concepts.md) | 指标三层（原子/衍生/复合）、4W1H + 裁剪口径、修饰、逻辑表与加速、术语速查 | 所有人先读这节 |
| | [`08-logical-dw/03-metric-build-flow.md`](08-logical-dw/03-metric-build-flow.md) | 新建原子指标全流程（含审批人与 T+0/T+1 时效）、衍生与复合、7 个常见坑 | 要建指标的人 |
| | [`08-logical-dw/04-nl2dsl.md`](08-logical-dw/04-nl2dsl.md) | NL2MQL 主 / NL2SQL 辅、MQL 请求实样、语义层必要性、**已否决方案及原因** | 做问数的人 |
| | [`08-logical-dw/05-consumption.md`](08-logical-dw/05-consumption.md) | 四条消费路径（EasyBI 指标服务/分析型、黄金眼、JSF）、各自限制、能不能用速查表 | 接入与排查 |
| **⑨ 本体与语义层** | [`09-semantic-layer/README.md`](09-semantic-layer/README.md) | **建设研讨归档**：一个真相源/两种投影/认证分级、五个关键数字（含核实状态）、与已有三套材料的关系、三条底线 | 定方案与汇报 |
| | [`09-semantic-layer/01-core-model.md`](09-semantic-layer/01-core-model.md) | 为什么要做（四个理由）、六段架构、本体三层演进、DAU 全链路示例、三条关键规则、与 Palantir 的差异 | 同上 |
| | [`09-semantic-layer/02-industry-benchmark.md`](09-semantic-layer/02-industry-benchmark.md) | 8 家对标：能学什么/不能照搬什么；NVIDIA 与 Spider 2.0 已核实；选型路径 | 做选型与评审 |
| | [`09-semantic-layer/03-six-debates.md`](09-semantic-layer/03-six-debates.md) | 6 个必须定的事（范围/真相源/谁编谁审/消费方式/试点/度量）+ 每条的建议判断 + 优先级 | 开会前必读 |
| **⑩ WBO 实现参考** | [`10-wbo/README.md`](10-wbo/README.md) | **财富业务本体 WBO v1.7**：四层结构（概念/场景/关系/规则）、176 概念六类正交、场景层用组合收敛搜索空间、advisory 不阻断、与 7-YAML 包的缺口对照、3 个追问 | 做本体架构设计 |
| **⑪ 剧本库（原文）** | [`11-wealth-playbooks/README.md`](11-wealth-playbooks/README.md) | **财富组 15 个 Playbook 原文**：按「已有目标表 × 口径是否已定 × 改动范围」路由（不靠关键词）、B0→B5 主流程、B2 五路召回、7 条硬规矩 | 要懂剧本怎么写的 |

## 三条阅读路径

**A. 新人两周上手**：学习手册 Part 1 → Part 2 → Part 5（跟着案例走一遍）→ 实践手册 30/60/90 天路线

**B. 要动手建自己的场景**：学习手册 Part 2、3 → 实践手册 2.1 S0–S5、2.2 B0–B5、3.7 本体五要素表、3.3 澄清问题卡

**C. 向上汇报 / 统一标准**：学习手册 1.3 实验证据、Part 2 五层架构、Part 4 角色分工 → 外部参考（锁定与自有化）

## 一句话结论

> AI 缺的不是 SQL 能力，是一层把业务语言编译成数据语言的工程结构：
> **Playbook 先路由，本体补全语义，语义层绑定指标，物理层做校验，工作流执行交付**；
> 两个 LOOP 驱动（生产续跑 + 知识回流），**单需求隔离是正确性前提**。

## 关键数字（出处已在手册标注）

| 指标 | 数值 |
|---|---|
| 规模化验收准确率 | 10 个需求 4 小时并行，9 个通过（**90%**） |
| 团队周交付 | 5 人团队从 **8 → 18** |
| 准确率三级跳 | 11.09 **40–50%** → 11.20 **80%+** → 12.01 **90%+** |
| 冷启动 | 本体+数搭 **85%**；skill+数搭 **90%** |
| 实验对比 | 本体+工具 多窗口 **75%** vs 原始知识 33% vs 多 Agent 自编排 **0%** |

## 归档说明

- 3 篇 JoySpace 文档为原文导出（图片为外链，需登录可见；2 处图形未导出已标注）；
- 3 篇会议纪要按慧记「智能纪要」整理，**非逐字转写**，语音转写误差已在文中标注（如「分体模型」实为「本体模型」）；
- 外部参考为要点提炼与结构化转述，引用观点请标注原作者与发布日期。
