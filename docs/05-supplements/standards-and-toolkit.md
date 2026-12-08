# 标准与开源工具：事实卡片

> 每条只回答四个问题：**是什么（已核实）／对应我们哪一环／最小落地动作／怎么验证**。
> 核对时间：2026-12-08。所有"是什么"均取自官方页面或官方仓库，未采信的来源已在文末列出。

## 总览：哪些不必自研

| # | 标准 / 工具 | 类型 | 替我们解决 | 自研必要性 |
|---|---|---|---|---|
| 1 | **Apache Ossie（OSI）** | 规范 | 语义模型的跨平台交换格式 | 不必自研，对齐即可 |
| 2 | **ODCS** | 规范 | 数据契约的 YAML 结构 | 不必自研，做映射 |
| 3 | **OpenLineage** | 规范 + 集成 | 运行期血缘（job/dataset/run） | 不必自研，接入 |
| 4 | **sqlglot** | 开源库 | SQL 解析、校验、diff、字段血缘 | 已用，保留 |
| 5 | **Cube（Cube Core）** | 开源语义层 | 语义层的服务化载体 | 可选，或作为对标 |
| 6 | **BIRD / DII** | 评测基准 | 评测集怎么设计才有说服力 | 借方法，不自建基准 |
| 7 | **Great Expectations** | 开源库 | 数据质量断言 | 可选，做门禁断言 |

---

## 1. Apache Ossie（Open Semantic Interchange）

**是什么（已核实）**：官方仓库定位为 *"industry wide specification effort to standardize how we exchange semantic metadata across analytics, AI and BI platforms, providing a vendor neutral, single source of truth for semantic data"*——即**厂商中立的语义元数据交换规范**，目标是让语义定义在分析、AI、BI 平台之间可交换、有单一事实源。

**为什么对我们重要**：我们的素材里出现「本体 **OSI** 建模方案」这一说法，与这个规范的缩写/目标高度一致；无论原始出处如何，**它对上了外部研究那篇讲的「语义主权」**——本体自己拥有，但用开放规范表达，才换得动平台。

**对应环节**：本体层 / 指标语义层（L2、L3）；落地手册 3.16 本体可迁移性自查。

**最小落地动作**：
1. 定义**最小导出集**：概念（产品/过程/实体）、关系、指标（名称/口径/粒度/维度/底表绑定）；
2. 用一个适配器把这些字段写成 Ossie 语义模型（先只做只读导出，不做双向同步）；
3. 找**第二个消费端**读它（Cube / dbt / 自研解析器任选其一），验证"换平台能读懂"。

**怎么验证**：导出文件能被消费端加载且指标口径字段无损；用同一个问题在两端查，结果一致。

**出处**：https://github.com/apache/ossie ｜相关：Cube 文档列出 Apache Ossie 集成项

---

## 2. ODCS（Open Data Contract Standard，Bitol）

**是什么（已核实）**：一个 YAML 数据契约标准，规范里分区段定义，已核实包含：**fundamentals、schema、context、references、data quality、support & communication channels、pricing、team、roles、service-level agreement、infrastructure & servers、custom & other properties、authoritative definitions、tags、variables**；每个区段都有示例与字段定义，v3.1.0 起每段独立成页，最新文档版本 3.2.0。

**为什么对我们重要**：我们的 `contract.json` 是自造的，字段命名、质量断言、权威定义都没有共同语言。ODCS 直接给了现成骨架——尤其 **data quality** 与 **authoritative definitions** 两段，正好对应我们的「验收断言」和「口径来源」。

**对应环节**：需求评审 S4/S5 产物（三件套）；落地手册 3.5 `contract.json` 模板。

**最小落地动作**：做一张**字段映射表**（见 recipes R3），先保证 6 个必填概念有落点：指标口径 → `schema` + `authoritative definitions`；维度枚举 → `schema`；验收断言 → `data quality`；口径确认人与责任 → `team` / `roles`；数据新鲜度/可用性 → `service-level agreement`。

**怎么验证**：契约文件能通过 ODCS 的 schema 校验；换个团队的人只看契约就能说出"这个指标的分子分母和剔除规则"。

**出处**：https://bitol-io.github.io/open-data-contract-standard/latest/

---

## 3. OpenLineage

**是什么（已核实）**：开源的血缘采集与分析框架，核心是一个可扩展规范。模型是 **dataset / job / run** 三类实体 + **facet**（用户自定义元数据，用于实体增强）；规范用 OpenAPI 定义；已核实集成包括 **Apache Airflow、Apache Flink、Apache Hive、Apache Spark、dbt、Feast、Great Expectations、SQL、Trino**；参考实现为 **Marquez**（LF AI & DATA 项目）。文档版本 1.55.0。

**为什么对我们重要**：我们的改表剧本要求「影响面 = AST 血缘 + 下游」，而 **AST 血缘只能看到 SQL 内部，看不到调度层与跨任务的下游**。OpenLineage 补的正是后者，且已支持 Hive/Spark，落地成本低于自研。

**对应环节**：物理数据层（L4）+ 工作流 B2/B3（影响面判断）。

**最小落地动作**：
1. 先在**一个**核心调度任务上接 OpenLineage（挑产出「重点资产 27 张表」之一的任务）；
2. 只采 run 级事件（起止 + 输入输出 dataset），不追求列级；
3. 用 Marquez 或自建存储查询"某表被哪些 job 消费"。

**怎么验证**：随便挑一张表，能列出它的下游 job 与产出表，且与人工梳理一致。

**出处**：https://openlineage.io/docs/ ｜规范：https://github.com/OpenLineage/OpenLineage/blob/main/spec/OpenLineage.md

---

## 4. sqlglot

**是什么（已核实）**：*"a no-dependency SQL parser, transpiler, optimizer, and engine"*，支持 **30+ 方言**（DuckDB、Presto/Trino、Spark/Databricks、Snowflake、BigQuery 等）；官方 API 文档列出子模块含 **`diff`、`lineage`、`optimizer`、`schema`、`parser`、`generator`**；可检测语法错误、方言不兼容，可程序化构建与修改 AST。本机实测版本 **30.38.0**。

**为什么对我们重要**：我们流程里的「sqlglot 校验」原来只是一句口号，现在可以变成**可执行的硬门禁**：语法通过 → 结构不变项 → 变更项计数 → 字段血缘。

**对应环节**：B3 生成、B4 注释前置校验；改表七步的「最小 diff」。

**最小落地动作**：直接跑本仓库的 `tools/sql_guard.py`（详见 recipes R1）。

**怎么验证**：用 `tools/samples/` 里的三份样例跑一遍，应得到 PASS / FAIL / PASS（自比对）三种预期结果。

**出处**：https://sqlglot.com/sqlglot.html ｜代码：https://github.com/tobymao/sqlglot

---

## 5. Cube（Cube Core）

**是什么（已核实）**：开源语义层为底座的分析平台。核心是把**指标定义、join、访问规则、缓存**集中到所有消费方共享的上游语义层；**code-first**（数据工程师在代码里维护语义模型）；集成项已核实包括 **dbt、Snowflake Semantic Views、Databricks Metric Views、Apache Ossie、MCP server**；AI agent 可通过 **MCP server / Chat API** 基于同一份受治理模型取数。

**为什么对我们重要**：它证明了「**同一份受治理语义模型同时服务人、BI 和 AI agent**」这条路是可行的产品形态——这正是我们 NL2DSL2SQL 主张的外部对照。若内部要快速验证语义层价值，Cube Core 是现成的对照实现。

**对应环节**：指标语义层（L3）；「AI 只在约束内选择」的工程化载体。

**最小落地动作（对标用）**：挑 2 个指标 + 3 个维度，用 Cube 的模型描述写一遍，对比我们语义层字段是否**信息缺失**（缺 owner？缺版本？缺去重键？）。缺什么，就是我们该补的。

**怎么验证**：同一指标在 Cube 侧查出的数与平台数一致（同口径、同时间窗）。

**出处**：https://docs.cube.dev/docs/introduction ｜代码：https://github.com/cube-js/cube

---

## 6. BIRD / DII（BIRD-bench）

**是什么（已核实）**：面向大规模真实数据库的 text-to-SQL 评测基准，**12,751 个 question-SQL 对、95 个数据库、总 33.4 GB、覆盖 37+ 专业领域**。2026-11-09 发布 **DII（Data Intelligence Index）v1.0 "Muscle"**：500 个高难度任务、7 个类别（数据库问答、分析与运维、DB 应用调试、用户交互、数据科学、查询优化、computer use），每个任务是沙箱环境；200 个公开在 Harbor Hub 与 Hugging Face，300 个留作隐藏测试集，运行与打分代码在 GitHub。

**最关键的一条**：官方明确说 **BIRD 2.0 正在开发，方向是「business-context understanding and semantic modeling」——评 agent 如何从文档、wiki、历史查询中抽取并对齐业务知识，落到数据库 schema 上，并构建与验证可复用的语义模型**。

**为什么对我们重要**：这就是外部对我们整套方法论的**独立印证**——评测的重心正从「能不能写对 SQL」转向「能不能建对语义模型」。我们自建评测集时，题面设计可以直接对齐这个方向。

**对应环节**：评测集与回归（落地手册 3.13）。

**最小落地动作**：按「口径题 / 改表题 / 陷阱题」三类各出 5 题（见 recipes R5），每题写清期望指标、期望底表、关键陷阱、评分拆分。

**怎么验证**：同一批评测在两次迭代间跑，准确率与澄清轮数的变化可解释（而不是随机波动）。

**出处**：https://bird-bench.github.io/ ｜DII 代码：https://github.com/bird-bench/Data-Intelligence-Index

---

## 7. Great Expectations（GX Core）

**是什么（已核实）**：开源数据验证库（文档版本 1.25.0），提供 GX Core 的组件与工作流，用 Python 库对数据做校验；与 OpenLineage 有官方集成页。

**为什么对我们重要**：我们的「验收」目前靠人抽样对比；质量断言（非空、唯一、取值范围、枚举合法、行数波动）如果能写成断言，就能进 CI，成为**可重复的门禁**，而不是一次性人工检查。

**对应环节**：B5 验收 / 门禁 G4；落地手册 3.12 验收报告。

**最小落地动作**：只抽 3 条断言起步——`expo_user_cnt >= 0`、`渠道枚举 ⊆ 白名单`、`按天行数波动 ≤ 阈值`。

**怎么验证**：故意造一条违规数据，断言必须报红；正常数据必须全绿。

**出处**：https://docs.greatexpectations.io/docs/core/introduction/

---

## 未采信的来源（诚实说明）

| 来源 | 情况 | 处理 |
|---|---|---|
| `https://opensemanticinterchange.org/` | 抓取超时 | 未采信其表述；改用 `apache/ossie` 官方仓库描述 |
| `https://docs.getdbt.com/docs/build/semantic-models` | 抓取超时 | 未引用 dbt 具体机制；Cube 文档中的 dbt 集成项仅作"存在集成"陈述 |

## 一句话总结

**自己拥有的部分**：本体、口径、剧本、门禁判据（语义主权）。
**对齐外部标准的部分**：语义模型交换（Ossie）、契约结构（ODCS）、运行血缘（OpenLineage）、SQL 校验内核（sqlglot）、质量断言（GX）。
**借外部方法的部分**：评测题设计（BIRD 的语义建模方向）。
