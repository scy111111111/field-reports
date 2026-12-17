# 二、业界对标：8 家能学什么、不能学什么

> 来源：《本体与语义层建设研讨》第三节｜表里是原文的"启示"，后面两列是我加的判断。

| 玩家 | 原文启示 | 可学 | 不可照搬 |
|---|---|---|---|
| **Palantir** | 重本体**反面教材**（6~18 个月驻场），但学它的**权限内建** | 分层结构、权限刻进语义层、语义层作为"承重墙" | 驻场式全面建模；先建全再上线 |
| **腾讯 DataBuddy** | 轻语义层 + AI 起草人审 + SemQL，83.5%→95.9% | 问题分层法（"DAU 怎么算" vs "客户是谁"）、AI 起草 + 人审、SemQL 让模型只点菜不进厨房 | — 这套最接近我们要走的路 |
| **dbt / MetricFlow** | "定义一次、到处渲染"的轻量路径 | 指标定义的代码化与渲染机制 | 需要成熟的工程文化才能跑起来 |
| **Apache Ossie** | 70+ 成员开放标准，schema 应向其对齐 | 用官方 JSON Schema 跑一遍我们的 yaml，拿到机器报告 | 别自造私有 DSL 后再想对齐 |
| **蚂蚁** | 候选挖掘 + 证据追溯 + 专家审核 + 分层评测 | 证据追溯、**三层评测 + 失败归因**（区分知识缺口/接口异常/规划问题） | 工程投入量大，需评估 |
| **微软 / Databricks / Snowflake** | 语义层成平台标配 | 说明这是行业共识，不是我们拍脑袋 | 各家语义视图能力不同，不能想当然互通 |
| **信通院** | 60 余项能力要求，可当自建 checklist | 直接拿来当自检清单 | 是要求集合，不是实施路线 |
| **NVIDIA Auto Ontology** | 自动草稿 + 专家认证 + MCP 只读访问 | 自动发现对象与关系出草稿；**Agent 只给 MCP 只读接口，刻意不给浏览原始 schema 的工具** | "提速 90%"指构建效率，**公开取数准确率数据没有** |

## 一、NVIDIA Auto Ontology 的两条细节（已核实仓库存在）

- 项目定位：Python 框架，在数据之上构建**语义化、图结构的推理层**，目标是确定性查询生成、更好的上下文检索、更可解释的 AI
- 许可：Apache-2.0
- 官方口径：**自动生成的只是业务定义的草稿，必须业务专家测试、修订、认证后才可信**

> 第二条尤其值得抄：**刻意不给 Agent 浏览原始 schema 的工具**，只给 MCP 只读接口。这就是 `01-core-model.md` 里"单一接口"原则的具体做法——**不给后门，模型就只能走正门**。

## 二、Spider 2.0 的准确信息（已核实）

| 项 | 事实 |
|---|---|
| 定位 | 评估语言模型在**真实企业级 text-to-SQL 工作流**上的能力 |
| 规模 | **632** 道来自真实数据应用的题目 |
| 库特征 | 常含 **1000+ 列**，部署在本地或 BigQuery / Snowflake |
| 难度 | 需要与复杂 SQL 工作流环境交互、处理超长上下文、复杂推理，生成多条**超过 100 行**的 SQL |
| 学术地位 | ICLR 2025 Oral |

> 用它的正确方式：**说明"企业级复杂 schema 下裸跑不行"，而不是引用某个具体分数**（除非你核到最新榜单）。

## 三、选型路径：一句话结论

> **语义层先行、本体渐进，小切口试点，认证分级上线。**

展开成三条可执行判断：

1. **指标口径对不上 → 先建语义层**（OceanBase 的经验是 2~6 个月见效）
2. **强合规 / 跨域推理 → 先建本体**
3. **多数企业的务实路线 → 语义层先行，本体渐进**

## 四、两家对"本体 vs 语义层"的定性（值得记住的两句话）

**OceanBase《本体和语义层，到底差在哪？》**

> 语义层管"怎么算"（指标口径统一），本体管"是什么意思"（概念与关系）。
> **只建语义层的 AI「算得准但很浅」，只建本体的 AI「懂概念但数对不上」。**

**腾讯 DataBuddy《本体立骨架，语义供给刻度》**

> "DAU 怎么算"是**语义模型**的事——有人懂，只是没统一。
> "客户指的是谁"是**本体模型**的事——从来没人正式回答过。
> 只统一口径不建本体，会养出"**算得越来越准、却始终不知道自己在算谁**"的助手。

第二句是我们这套材料的立论基础，建议在汇报第一页就用。

## 五、外部参考链接（原文提供，未逐条核实）

| 材料 | 链接 |
|---|---|
| Spider 2.0 | https://spider2-sql.github.io/ ✅已核实 |
| NVIDIA Auto Ontology | https://github.com/NVIDIA/auto-ontology ✅已核实仓库存在 |
| DataBuddy《本体立骨架，语义供给刻度》 | https://cloud.tencent.com/developer/article/2760450 |
| DataBuddy 产品文档 | https://cloud.tencent.com/document/product/1835/135576 |
| DataBuddy Unity Semantics 架构 | https://cloud.tencent.com/document/product/1835/135578 |
| DataBuddy Agent Runtime 实践 | https://cloud.tencent.com/developer/article/2735067 |
| Palantir 本体论解读 | https://www.uml.org.cn/ai/202511071.asp?artid=27119 ✅已核实（见 `04-references/industry-ontology-practice.md`） |
| Palantir 七层架构 | https://cloud.tencent.com/developer/article/2738118 ✅已核实 |
| Apache Ossie | https://ossie.apache.org/ ｜ https://github.com/apache/ossie |
| 蚂蚁 AICon 2026 议题 | https://aicon.infoq.cn/2026/beijing/presentation/7422 |
| OpenSPG / KAG | https://github.com/OpenSPG/openspg ｜ https://github.com/OpenSPG/KAG |
| 信通院研究报告报道 | https://www.secrss.com/articles/92201 |
| dbt Semantic Layer | https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl |
| SuperSonic（SemQL 开源实现） | https://github.com/tencentmusic/supersonic |
| WeData 统一语义层 | https://cloud.tencent.com/developer/article/2676945 |
| OceanBase《本体和语义层，到底差在哪？》 | https://open.oceanbase.com/blog/28960502544 |
| EDM Council FIBO（金融本体） | https://spec.edmcouncil.org/fibo/ |
