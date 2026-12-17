# 本体包结构：抽本体到底生成哪些 YAML

> 依据：DataStack 本体 Skill 操作手册（`ontology2` 分支）｜配套：`package-template/`（可直接复制使用）

## 一、整体结构

```
<域>/ontology/<包名>/
├── README.md                      ← 包说明（AI 第一个读它）
│
├── 【核心 7 个 YAML — 事实维护源，人改这里】
├── user_objective_world.yaml      用户客观世界
├── business_operating_world.yaml  业务经营世界
├── concepts.yaml                  概念层
├── term_facts.yaml                词条事实层
├── semantic_framework.yaml        语义层
├── bindings.yaml                  绑定与证据层
├── table_semantics.yaml           绑定与证据层：表卡
│
├── 【扩展 4 个 YAML — 按需才建】
├── nl2sql_reasoning.yaml          10 节点消费协议
├── caliber_kb_bindings.yaml       口径名→概念绑定
├── source_audit.yaml              来源读取状态
├── ossie_export_config.yaml       Ossie 导出配置
├── generate_graph.py              生成分层图谱
├── nl2sql_selftest.py             回测入口
├── evaluation/                    回归用例与结果
│
└── ossie/                         ⚠️ 机器生成，不许手改
    ├── <包名>.ontology.yaml
    ├── <包名>.semantic_model.yaml
    ├── <包名>.mapping.yaml
    └── ossie_export_stats.yaml
```

> ⚠️ 手册写"8 个核心 YAML"，实际列出的是 **7 个 YAML + 1 个 README.md**。以目录为准。

## 二、7 个核心文件各管什么

| 文件 | 一句话职责 | 允许写 | 禁止写 |
|---|---|---|---|
| `user_objective_world.yaml` | 用户**看到什么、点了什么、走什么路径** | 宿主、入口、页面、元素、页面事件、动线、页面冲突 | 物理表字段、SQL、JOIN |
| `business_operating_world.yaml` | 业务**怎么跑、什么状态、怎么判定、怎么度量** | 业务范围、主体、行为、业务事件、状态、判定、度量、资源、平台动作链 | 同上 |
| `concepts.yaml` | **概念类型骨架**（有哪些类事物、能有什么关系） | 稳定概念类型、属性槽位、允许关系、边记录（含时序边） | 具体词条定义、物理表、字段、SQL、DDL、码值、生效期 |
| `term_facts.yaml` | **具体词条**（曝光UV 这种实词） | 产品、动作、事件、状态、客群、渠道、定价、指标、时间词条，每条带 `concept_refs` + `evidence` | 物理表、字段、SQL、JOIN、DDL、码值 |
| `semantic_framework.yaml` | **怎么算**：四类语义 + 路由 | 数据/指标/对象/行动四类语义、概念绑定、过滤片段、聚合表达、时间限定、SQL 模板 | 未绑定的表字段、虚构路由、把 candidate 当 confirmed |
| `bindings.yaml` | **落到哪个表哪个字段** + 证据 | 表、字段、平台、来源、码值、生效期、绑定状态 | 伪造的权威 DDL、行键或业务确认 |
| `table_semantics.yaml` | **表卡**：一行是什么、怎么连 | 表卡、行粒度、关键字段、时间字段、维度、度量、分段、JOIN | 无证据的表卡、猜测的字段 |

### 🔴 最关键的一处分界

> 两个世界文件 + `concepts.yaml` + `term_facts.yaml` = **零 SQL、零 JOIN、零 DDL、零物理表字段、零码值**
> 物理的东西（表、字段、DDL、码值、生效期）**只许出现在 `bindings.yaml` 和 `table_semantics.yaml`**

所以"规则怎么算"写在 `semantic_framework.yaml`，但写的是**结构化表达**（去重键、聚合方式、过滤片段），**不是整条 SQL**。

## 三、4 个扩展 YAML（不是每次都要）

| 文件 | 什么时候需要 | 红线 |
|---|---|---|
| `nl2sql_reasoning.yaml` | 要让 AI 按 10 节点协议问数 | **不写具体问题和答案**，只写节点、边、门禁 |
| `caliber_kb_bindings.yaml` | 问题能对上口径知识库的口径名 | **不许把黄金 SQL 存进来当事实**，它只用于回归 |
| `source_audit.yaml` | 要记录"哪份材料读了、读到什么程度" | 记录状态，不改写结论 |
| `ossie_export_config.yaml` | 要导出 Ossie 时 | 概念名对应、关系推断规则、标识字段、物理表前缀 |

## 四、`ossie/` 那三份是什么

| 产物 | 由谁生成 | 内容 | 来源 |
|---|---|---|---|
| `<包名>.ontology.yaml` | `export_ossie.py` | 概念、继承、关系 | `concepts.yaml` |
| `<包名>.semantic_model.yaml` | 同上 | dataset、字段 | `bindings.yaml` 的 `semantic_models` |
| `<包名>.mapping.yaml` | 同上 | 键字段→概念映射 | `bindings.yaml` 的 `logical_key`、`concept_refs` |
| `ossie_export_stats.yaml` | 同上 | 概念数、dataset 数、映射数、未解析关系数 | —— |

**铁律**：这三份是**对外交换产物**，只能由导出器生成；手改会被重建比对抓出来。**内部 YAML 才是事实源，两者并列保留、互不取代。**

## 五、还有一份不在包里但决定能不能发布

码值登记处 `ontology-codes/registry/`（在 DataStack 仓库，不在本体包内）：

| 文件 | 管什么 |
|---|---|
| `node_types.yaml` | 点类型码值 |
| `relation_types.yaml` | 关系码（含起点、终点类型、传递性） |
| `attribute_types.yaml` | 属性类型码值 |
| `field_enums.yaml` | 各字段枚举：发布状态、证据状态、确认状态、绑定状态、度量点类型、聚合方式、时间粒度、同比环比 |

包里的 `registry/` 只是它的**快照**，用 `sync_registry.py` 同步。**未登记码值会被校验拦下**——这是防"自己造词"的机制。

## 六、抽取顺序与文件对应

| 步骤 | 产出 | 要点 |
|---|---|---|
| 1 世界锚点 | `user_objective_world.yaml`、`business_operating_world.yaml` | 零 SQL、零 JOIN |
| 2 概念层 | `concepts.yaml` | 不放进具体词条和物理实现 |
| 3 词条事实 | `term_facts.yaml` | 每条写 `concept_refs` + `evidence` |
| 4 语义层 | `semantic_framework.yaml` | 概念绑定写主路由/备选路由/路由状态 |
| 5 绑定层 | `bindings.yaml`、`table_semantics.yaml` | candidate 与 confirmed 严格分开 |
| 6 消费协议 | `nl2sql_reasoning.yaml` | 不固化具体问题 |
| 7 回测 | `evaluation/` | 生成结果只用于判断本体要不要改 |
| 8 图谱 | HTML/PNG | 由 YAML 生成 |

> **顺序很重要**：先世界、后概念、再词条。反过来（先抄表字段再编概念）就变成"表驱动本体"，又回到主观梳理了。

## 七、三个最容易错的地方

1. **概念层里混进具体词条**。"曝光UV"必须进 `term_facts.yaml`。混进去后概念层退化成词条列表，失去骨架作用。
2. **candidate 当 confirmed 用**。只有 confirmed 能进正式路由；candidate 只能出草稿。五条门槛：权威 DDL 已登记、行粒度和逻辑键明确、码值与生效期可追溯、业务规则有来源或专家确认、回测通过且未扩大语义范围。
3. **手改 `ossie/`**。下次导出被覆盖，或者直接被门禁抓出来。

## 八、最小可用包：其实只要 5 个

不必一次写全 11 个。第一周跑通，建议只交：

1. `README.md`（定位 + 使用规则 + 未验数边界）
2. `concepts.yaml`
3. `term_facts.yaml`
4. `semantic_framework.yaml`
5. `bindings.yaml`

`table_semantics.yaml` 后补（先有绑定，表卡慢慢补全）；`nl2sql_reasoning.yaml` 和 `ossie/` 等要接问数、要对外交换时再做。

## 九、直接用模板

```bash
cp -r docs/06-ontology/package-template ~/你的包目录/
python3 docs/06-ontology/package-template/validate.py --package ~/你的包目录/
```

模板里每个文件都带注释和一行示例填法；`samples/good`（PASS）和 `samples/bad`（FAIL，6 个 ERROR）用来确认校验器真的在拦人。
