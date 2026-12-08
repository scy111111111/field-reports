# 数据本体：一种更温和的锁定

> **类型**：外部研究（行业分析）｜**作者**：Larry Dignan（Constellation Insights 主编）
> **来源**：Constellation Research｜**发布日期**：2026-10-11
> **原文链接**：https://www.constellationr.com/insights/news/data-ontology-kinder-gentler-form-lock
> **归档时间**：2026-12-08｜**说明**：以下为要点提炼与结构化转述，非逐句翻译；引用观点时请标注原文。

## 为什么这篇与我们相关

我们的方案把**本体当作资产底座**（DataStack / OSI 建模），关注点在「准确率」。这篇文章补的是另一半：**本体同时是一种锁定机制**。如果只按准确率建设本体、不考虑所有权与可迁移性，等于把语义资产押在当前工具与当前人身上。

## 核心论点

### 1. 本体是什么

> 本体是数据取值的「词典条目」：每个值什么意思、从哪来、怎么用。它只对每个数据模型有效、且是企业独有的；**厂商无法创造或拥有它，只能提供管理它的工具**。

### 2. 为什么厂商突然都在讲本体

| 厂商 | 表述 |
|---|---|
| **Palantir** | 把本体当作成功的「秘方」：把原始企业数据转换为**语义对象、业务逻辑、受治理的动作**（CEO Alex Karp 多年主推） |
| **SAP** | CEO Christian Klein：SAP 的 ERP 数据、流程 know-how 与本体才是差异化；**「API 与 MCP 只是尾部管道」**；**「智能来自本体」** |
| **Oracle** | 财报会推 AI Data Platform，**自动化创建企业本体** |
| **UiPath** | 主张**中立的业务本体**：本体是关于集成，用来画一张「工作的地图」 |

SAP 的弦外之音被作者点明：**离开 SAP，你就失去你的智能**。Klein 的原话是「我们不想交出皇冠上的珠宝（语义），但要让我们的 agent 也理解非 SAP 数据；本体层、语义层你可以用 Palantir 建，但用 SAP 你开箱就有一大堆」。

### 3. 锁定机制：软的，但真实

> **本体是一种软性锁定——你可以有数据可移植性，但运营依赖留下了。** 厂商在赌 AI 抬高了语义层与本体的价值，而你**会懒得处理**。

作者补了一句很尖的：厂商在很多情况下**赌对了这种「深刻的懒惰」**。

### 4. 各家的杠杆不同，动作一样

Everpure（原 Pure Storage）数字体验业务负责人 Prakash Darji 的拆解：

| 厂商 | 对你的数据的杠杆 |
|---|---|
| Oracle | 数据库杠杆 |
| Databricks / Snowflake | 分析侧杠杆 |
| Salesforce / SAP | 应用杠杆 |

但共同动作都一样：**「把数据拿到我这儿来，我在我的生态里做本体、把一切连成图」**。

他的反向主张：**数据会留在多个地方，本体与知识图谱应该放在中间件、位于数据层之上。**

### 5. 最该记住的一句

> 企业要避免的是——**拥有数据，却租用「让数据对 AI 产生意义」的那套系统**。

## 五条原则（原文列举）

1. **Own your business definitions, identifiers, relationships and policy specifications** —— 拥有自己的业务定义、标识符、关系与策略规范
2. **Separate business meaning from vendor implementations** —— 把业务语义与厂商实现分离
3. **Keep critical logic reproducible and company controlled** —— 关键逻辑保持可复现、公司可控
4. **Track your vendor concentration and dependencies** for critical workflows, definitions and agents —— 跟踪关键工作流、定义与 Agent 上的厂商集中度与依赖
5. **Leverage open semantic standards** to preserve definitions and mappings —— 用开放语义标准保住定义与映射

## 映射到我们的五层架构

| 原文原则 | 在我们的体系里对应什么 |
|---|---|
| 拥有业务定义 / 标识符 / 关系 / 策略 | 本体五要素 + 指标口径原文，由业务方与数据专家**拥有**，不能只活在工具配置里 |
| 业务语义与厂商实现分离 | 本体 / 口径与「天工脚本、星图 DDL、平台字段名」解耦；换平台不重写语义 |
| 关键逻辑可复现、可控 | 这是「生产主航道只走 NL2DSL2SQL」的**第二个理由**（第一个是可审计） |
| 跟踪依赖集中度 | 落地手册 **3.15 依赖台账** + **7.6 自有化与依赖治理** |
| 开放语义标准 | 我们已用 OWL 本体，需持续保持**可导出**；落地手册 **3.16 本体可迁移性自查** |

## 对我们的启示：内部锁定比厂商锁定更该防

厂商锁定是「换供应商就丢智能」。在我们的环境（内部平台 + 个人化本体模板）里，锁定换了形式，但一样真实：

| 形态 | 表现 | 对策 |
|---|---|---|
| **平台锁定** | 本体只活在平台私有配置里，无导出、无版本 | OWL + 结构化表 + 文档三份并存 |
| **个人锁定** | 个人化本体模板「只服务该用户、不共享」，人一走模板即失 | 定期把稳定部分上升为团队公共资产（走回流审核） |
| **工具锁定** | 校验 / 召回 / 生成能力绑死在一个 Agent 或脚本上 | B0–B5 产物落文件、路径固定，换执行器不丢流程 |
| **口径黑箱** | 口径只存在于某人的「经验」或一段无注释的 SQL | 指标注册 + `@METRIC` 注释 + 确认状态留痕 |

**结论**：知识库让 AI 读过，本体让 AI 想明白；但只有**自己拥有**的本体，才能让下一支团队也聪明。

## 延伸线索（原文提及的行业动向）

- SAP / Workday / Oracle 在同一季度密集谈本体（作者称十月是「ERP 月」）；
- 作者另一篇：《Interoperable context sounds great, but vendors will balk》（2026-12-08，OpenAI / Notion / Microsoft / Nvidia 的 Interoperable Context 计划）；
- Constellation 首席 Esteban Kolsky 的评论：1990s–2000s 的知识管理讨论仍在延续，**数据与知识是同一枚硬币的两面**。
