# 补充资料：可落地的标准、工具与做法

> 定位：给《学习手册》《实践手册》打补丁——只补**能直接落地**的东西（标准、开源实现、可跑脚本、可核对的判据），不收厂商宣传与概念讨论。
> 整理日期：2026-12-08｜筛选口径见下

## 筛选标准（三条硬门槛）

一条资料要进这份清单，必须同时满足：

1. **有公开可验证的出处**（官方文档 / 标准仓库 / 可执行代码），不是二手转述；
2. **能挂到我们五层架构的某一层或某个阶段**（Playbook / 本体 / 语义层 / 物理层 / 工作流 / 门禁）；
3. **能给出「最小落地动作」+「怎么验证它真的生效」**——只有概念没有动作的，一律不收。

## 本轮覆盖范围与诚实说明

| 来源 | 状态 |
|---|---|
| 外部：Apache Ossie、ODCS、OpenLineage、sqlglot、Cube、BIRD/DII、Great Expectations | ✅ 已抓取官方页面核对（2026-12-08） |
| 外部：`opensemanticinterchange.org`、`docs.getdbt.com` | ❌ 抓取超时，未采信；相关结论改用 GitHub 仓库与官方文档索引佐证 |
| 内部：已有 6 份素材（3 篇 JoySpace + 3 场会议纪要） | ✅ 已在前四类文档中归档，本类不重复 |
| 内部：数据知识库（资产级检索） | 未做资产级检索——本轮目标是方法论补丁，引入具体表/指标会稀释通用性 |

## 目录

| 文件 | 内容 | 适合谁 |
|---|---|---|
| [`standards-and-toolkit.md`](standards-and-toolkit.md) | 7 项标准/开源实现的**事实卡片**：是什么、对应哪一环、最小落地动作、验证方式、出处 | 做技术选型与方案评审的人 |
| [`recipes.md`](recipes.md) | 6 个**配方**：结构不变项校验、字段级血缘、contract→ODCS 映射、语义模型导出、评测集构造、门禁流水线 | 要动手落地的人 |
| [`tools/sql_guard.py`](tools/sql_guard.py) | 可直接跑的改表校验器（已在 sqlglot 30.38.0 实测通过） | 数据开发 / CI |
| [`tools/samples/`](tools/samples/) | 基线、合规改表、违规改表三个样例 SQL | 同上 |

## 一句话结论

外部生态已经把我们要做的事**标准化了一半**：

- **语义模型交换**有 Apache Ossie（厂商中立规范）；
- **数据契约**有 ODCS（YAML，含 data quality / authoritative definitions 段）；
- **血缘**有 OpenLineage（job / dataset / run + facet，已接 Airflow / Spark / Hive / dbt）；
- **SQL 级校验与字段血缘**有 sqlglot（30+ 方言，含 `diff` / `lineage` 子模块）——我们的 `sql_guard.py` 就是它的薄封装；
- **评测**有 BIRD/DII，而且 BIRD 2.0 正在评的正是「业务上下文理解 + 语义建模」，和我们的路子同向。

**所以不必自造全部轮子**：本体与口径自己拥有（这是语义主权），交换格式、契约格式、血缘协议、校验内核尽量对齐开放标准。

## 与我们架构的对应关系

```mermaid
flowchart LR
    P["Playbook 剧本"] --> O["本体"]
    O --> S["指标语义层"]
    S --> D["物理数据层"]
    D --> W["B0–B5 工作流"]
    O -.->|"导出 / 交换：Apache Ossie"| X1["跨平台语义交换"]
    S -.->|"契约化：ODCS"| X2["contract.json"]
    D -.->|"运行血缘：OpenLineage"| X3["影响面 / 下游"]
    W -.->|"静态校验：sqlglot"| X4["sql_guard.py"]
    W -.->|"质量断言：GX Core"| X5["门禁断言"]
    W -.->|"评测：BIRD 思路"| X6["评测集 / 回归"]
```

## 阅读顺序建议

1. 先看 [`standards-and-toolkit.md`](standards-and-toolkit.md) 的表格，判断哪些环节**不必自研**；
2. 再照 [`recipes.md`](recipes.md) 的 R1 / R2 跑一遍（10 分钟内能出结果，直接看到校验和血缘）；
3. 有余力再做 R3（契约映射）与 R5（评测集），这两项是准确率长期可维护的关键。
