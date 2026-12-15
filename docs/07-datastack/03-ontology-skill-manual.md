# 本体 Skill 操作手册（归档版）

> 原文：https://joyspace.jd.com/pages/44yftgrPK8xuIqxxZNZa（编制 2026-12-15）
> 依据：DataStack 仓库 `ontology2` 分支（已合并到 `release`）两个本体 skill 的 SKILL.md 与 references
> 适用范围：任意业务域的本体包，不绑定具体业务和仓库

## 1 两个 skill 的分工

| Skill | 职责 | 维护的资产 | 遵循规范 |
|---|---|---|---|
| `ontology-extract`（本体抽取） | 从数据资产和口径知识库抽取概念、词条、绑定，落成本体包；此后负责读取、维护、校验、回测；导出 Ossie 文档；登记码值并同步码值表快照 | 各业务域本体包目录（含 `ossie/`）、`registry/` 码值快照 | 内部分层标准、码值表 |
| `ontology-ossie`（Ossie 校验） | 按 Apache Ossie 官方 schema 校验 `ossie/` 三份文档（官方 schema、引用一致、治理边界、扩展区、厂商载荷、重建比对）；升级官方 schema | 本体包下的 `ossie/`、官方 schema 快照 `schemas/` | Apache Ossie 0.3.0.dev0 |

**核心关系**：内部分层文件是**事实维护源**，`ossie/` 是**导出器生成的对外交换产物**，两者并列保留、互不取代。

## 2 前置条件

- 环境：**Python 3.10**，需要 **PyYAML**
- 执行位置：命令默认在**本体仓库根目录**执行，`<包目录>` 写相对根目录的路径，所有命令显式加 `--package <包目录>`
- DataStack 不在同级目录时，设 `DATASTACK_ROOT` 指向它
- skill 在 DataStack `skills/` 维护，使用时同步到本体仓库 `skills/`

## 3 本体包目录格式

平铺结构，只有 `evaluation/` 和 `ossie/` 两个子目录。

```
<域>/ontology/<包名>/
├── README.md                      # 包说明
├── user_objective_world.yaml      # 用户客观世界
├── business_operating_world.yaml  # 业务经营世界
├── concepts.yaml                  # 概念层
├── term_facts.yaml                # 词条事实层
├── semantic_framework.yaml        # 语义层
├── bindings.yaml                  # 绑定与证据层
├── table_semantics.yaml           # 绑定与证据层：表卡
├── nl2sql_reasoning.yaml          # 扩展：10 节点消费协议
├── caliber_kb_bindings.yaml       # 扩展：口径名→概念绑定
├── source_audit.yaml              # 扩展：来源读取状态
├── ossie_export_config.yaml       # 扩展：Ossie 导出配置
├── generate_graph.py              # 扩展：生成分层图谱
├── nl2sql_selftest.py             # 扩展：回测入口
├── evaluation/                    # 回归用例与结果
└── ossie/                         # Ossie 导出产物，不得手改
    ├── <包名>.ontology.yaml
    ├── <包名>.semantic_model.yaml
    ├── <包名>.mapping.yaml
    └── ossie_export_stats.yaml
```

### 各文件的允许/禁止（这是最该背下来的一张表）

| 文件 | 允许写 | 禁止写 |
|---|---|---|
| `user_objective_world.yaml` | 宿主、入口、页面、元素、页面事件、动线、页面冲突 | 物理表字段、SQL、JOIN |
| `business_operating_world.yaml` | 业务范围、主体、行为、业务事件、状态、判定、度量、资源、平台动作链 | 物理表字段、SQL、JOIN |
| `concepts.yaml` | 稳定概念类型、属性槽位、允许关系、边记录（顶层 `relations`，含时序边） | 具体词条定义、物理表、字段、SQL、DDL、码值、生效期 |
| `term_facts.yaml` | 产品、动作、事件、状态、客群、渠道、定价、指标、时间词条 | 物理表、字段、SQL、JOIN、DDL、码值、生效期 |
| `semantic_framework.yaml` | 数据/指标/对象/行动四类语义、概念绑定、过滤片段、聚合表达、时间限定、SQL 模板 | 未绑定的表字段、虚构路由、把 candidate 当 confirmed |
| `bindings.yaml` | 表、字段、平台、来源、码值、生效期、绑定状态 | 伪造的权威 DDL、行键或业务确认 |
| `table_semantics.yaml` | 表卡、行粒度、关键字段、时间字段、维度、度量、分段、JOIN | 无证据的表卡、猜测的字段 |
| `caliber_kb_bindings.yaml`（扩展） | 口径名→本体概念绑定 | 把黄金 SQL 存成本体事实 |
| `evaluation/`（扩展） | 口径名、黄金 SQL、生成结果、回归状态 | 反写为本体事实源 |

> 🔴 **分层红线**：概念层和两个世界文件**零 SQL、零 JOIN、零 DDL、零物理表字段、零码值**。物理表、字段、DDL、码值**只出现在绑定与证据层**。

### 每条资产必填字段

| 字段 | 要求 |
|---|---|
| `id` | 匹配 `^[a-z][a-z0-9_-]*$`，≤100 字符，带类型前缀（`concept-`/`term-`/`rel-`），包内唯一，**发布后不修改** |
| `name` | 1–50 字符，不写物理表名，不用逗号列多个名称 |
| `aliases` | 可选，一项一个别名，≤50 字符 |
| `description` | ≤500 字符 |
| `publish_status` | `draft`/`pending_confirm`/`published`/`offline`；**只有 published 可被消费、推理和导出** |
| `evidence_status` | `unread`/`read`/`conflict` |
| `confirm_status` | `pending_confirm`/`confirmed`/`rejected` |
| `pending_item` | 未发布或待确认时必填，写明还差什么 |
| `owner_business` | 业务负责人 ERP；发布前必填，未定填 `pending` |
| `owner_tech` | 技术负责人 ERP；绑定层资产发布前必填 |
| `node_type`/`relation_type`/`attribute_type` | 按资产类型必填，**只能取码值表已登记的码值** |

度量点必须写 `metric_type`、`aggregation`、`time_granularity` 三个码值；**SQL 聚合表达式只写在 `aggregation_expr`**。同比、环比登记为 `derived` 类型并写 `period_comparison` 登记块。

## 4 六类操作

| 你要做的事 | 操作 | 主要产物 |
|---|---|---|
| 从零建本体包 | 操作一 | 8 个核心 YAML + README |
| 维护已有包 | 操作二 | 改动的 YAML，重新校验和回测 |
| 用码值表里没有的码值 | 操作三 | 注册单 + 同步后的 `registry/` 快照 |
| 用本体生成 SQL 并比对黄金 SQL | 操作四 | `evaluation/` 结果、回测报告 |
| 导出 Apache Ossie | 操作五 | `ossie/` 三份文档 |
| Ossie 发布新 schema | 操作六 | 替换 `schemas/`，重导出 |

### 操作一：新建本体包

**输入证据 → 写入哪里**

| 输入 | 写入 | 只保留什么 |
|---|---|---|
| 数据资产总览（DataDuo） | `README.md`、`source_audit.yaml`、`table_semantics.yaml` | 统计口径和读取范围 |
| DDL | `bindings.yaml`、`table_semantics.yaml` | 权威 DDL、表名、行粒度、字段、码值 |
| 指标与标签 | `term_facts.yaml`、`semantic_framework.yaml` | 业务含义、边界、时间和证据；**物理 SQL 进绑定层和回测** |
| 页面与事件 | `user_objective_world.yaml` | 区分页面事件、业务动作和经营结果 |
| 生产脚本 | `bindings.yaml`、`source_audit.yaml` | 可追溯来源，**不自动当作业务确认** |
| 口径知识库检索结果 | `caliber_kb_bindings.yaml`、`evaluation/` | 黄金 SQL **只用于回归** |

**八步抽取**

1. **世界锚点** → 先读页面/宿主/入口/事件/动线形成用户客观世界，再读业务范围/主体/行为/状态/判定/度量形成业务经营世界（零 SQL、零 JOIN）
2. **概念层** → 登记概念类型、属性槽位、允许关系、概念类型间的边（含时序边），**不放进具体词条和物理实现**
3. **词条事实层** → 抽具体产品/动作/事件/状态/客群/渠道/定价/指标/时间词条，每条写 `concept_refs` 和 `evidence`
4. **语义层** → 为四类语义建可复用片段，概念绑定写主路由、备选路由、路由状态
5. **绑定层** → 从权威 DDL 登记表卡、行粒度、字段、码值、生效期；**candidate 与 confirmed 严格分开**
6. **消费协议** → 维护 10 节点 NL2SQL 网络，**不固化具体问题和 SQL 答案**
7. **回测资产** → 口径名与黄金 SQL 进 `evaluation/`
8. **图谱** → 从 YAML 生成点和边（点带属性，边带关系分类和具体关系名）

**收尾**：写 `README.md`（定位、分层交付、证据基线、关键结论、使用规则、验证）→ 跑第 7 节发布前检查 → 需要对外交换时导出 Ossie。

### 操作二：维护已有包

变更前五步检查：

1. 确认维护源是**本次要改的包目录**（带副本后缀的同名目录只能只读对比）
2. 说明本次变更属于概念/词条/语义/绑定/消费协议/图谱/回测资产
3. 查现有 5 个 YAML，**优先复用已有稳定 ID**
4. 找到原文证据。只有口径 SQL、没有业务原文时，**先登记 candidate，不改 confirmed**
5. 保留原结论与证据；修订时新增修订记录，**不删除历史边界**

按变更类型处理（改完必跑什么）：

| 变更类型 | 改哪个 | 关键规则 | 必跑 |
|---|---|---|---|
| 新增/修正概念 | `concepts.yaml`、`term_facts.yaml` | 概念层只写类型、槽位、允许关系；具体产品/事件/状态/客群/渠道/指标属于词条。**同名概念口径不同时新建词条或 scope，不覆盖旧含义** | `validate.py` |
| 新增语义与路由 | `semantic_framework.yaml` | 每个概念绑定声明 `primary_route`、`fallback_routes`/`routes_by_scope`、`route_status`、`required_dimensions`、`decision_fields`。跨表 JOIN 必须登记 JOIN 键并检查范围守恒；无法高置信路由登记 `gap` | `validate.py`、`nl2sql_selftest.py` |
| 维护物理绑定 | `bindings.yaml`、`table_semantics.yaml` | 表卡必须写行粒度、逻辑键、时间字段、分区、维度、度量、分段、JOIN 和证据；码值与生效期**只留在绑定层** | `validate.py`、`export_ossie.py` |
| 维护平台动作语义 | `semantic_framework.yaml`（`action_semantics`） | 先区分工作平台和物理数据资产；平台动作按"触发 → 查询/配置 → 生成/发布/回流"登记，必须有主体、触发条件、时序、结果 | `validate.py`、`generate_graph.py` |
| 维护 10 节点协议 | `nl2sql_reasoning.yaml` | 节点变更必须同步 `consumes`/`emits`/`procedure`/`edges`/`stages`/`output_contract`；**保持 10 个节点，不能改成线性流程**；不写具体问题和黄金 SQL | `validate.py`、`nl2sql_selftest.py` |
| 改点/边/层级/关系属性 | 相关 YAML | 时序边只连步骤类型，登记在 `concepts.yaml` 顶层 `relations`，写明所属动线，只登记"下一步"，声明有依据的基数 | `generate_graph.py`、`test_temporal_edges.py` |
| 改导出器/扩展区/`ossie_contract.py` | `scripts/` | 字段名以官方 schema 为准 | `test_ossie_contract.py`、`test_temporal_edges.py` |

**candidate → confirmed 的五条门槛**（同时满足，只改 SQL 文本不算升级）：

| 状态 | 含义 | SQL 能力 |
|---|---|---|
| `pending_confirm` | 证据存在，但行键、码值或业务规则未确认 | 可生成草稿，不得宣称 confirmed |
| `caliber_kb_sql_pending_ddl` | 只有口径 SQL，未见权威 DDL | 可回测草稿，不得作为正式绑定 |
| `confirmed` | 权威 DDL、行键、码值、业务确认齐备 | 可进正式路由 |

1. 权威 DDL 存在并已登记
2. 行粒度和逻辑键明确
3. 码值与生效期可追溯
4. 业务规则有明确来源或专家确认
5. 回测通过且没有扩大语义范围

### 操作三：新增码值

码值唯一登记处 = DataStack `ontology2` 分支（已合并到 release）的 `ontology-codes/`。skill 内 `registry/` 是快照，`registry/registry_source.yaml` 记录来源提交号。

**第 0 步 判断必要性**（四项，结论写进提交说明）：

① 已有字段和码值能否表达（逐项对照最接近的已有码值）
② 是否改变已有码值的含义或适用范围（**已有含义一律不改**）
③ 每个新码值对应哪条校验或导出规则
④ 能否由其他字段推出（能推的不单独登记）

新增字段必须先写进 09 规范原文。

```bash
# 第1步 建注册单：registrations/pending/<日期>-<字段>-<码值>.yaml
#   例：2026-12-14-relation_type-belongsTo.yaml
#   填：码值、中文名称、定义、新增理由、使用位置、依据资料

# 第2步 校验注册单
cd <DataStack>/ontology-codes && python3 scripts/validate_registry.py

# 第3步 提交到 ontology2 分支，等确认
# 第4步 确认后写入 registry/，删除注册单，提交说明写注册单编号
# 第5步 同步快照
cd <本体仓库> && python3.10 skills/ontology-extract/scripts/sync_registry.py
```

**四条规则**：

- **先登记后使用**。未注册码值会被 `validate.py` 的 `registry:enum_values` 拦截
- 码值一经登记，**码值本身不改**；名称和定义可修订；不用时 `status: deprecated`，**不删除**
- 待确认注册单里的码值只能用在草稿和待确认资产上，**用它的资产不能发布**（`registry:pending_codes` 会拦）
- 快照与登记表不一致时 `registry:snapshot_fresh` 不通过，重跑 `sync_registry.py`

### 操作四：NL2SQL 回测

```bash
python3.10 <包目录>/nl2sql_selftest.py
```

| 结果类别 | 含义 |
|---|---|
| `exact` | 归一化后 SQL 完全一致 |
| `semantic_match` | 表、条件、度量一致，只有非业务差异 |
| `pending_candidate` | 草稿一致，但绑定未确认 |
| `blocked_unsupported` | 跨表 JOIN、临时表、别名或多语句尚未支持 |
| `blocked_no_sql` | 口径库没有基准 SQL |

**失败处理五步**：① 判断缺口类型（概念/路由/时间/过滤/粒度/SQL 能力）② 判断是改本体能解决还是要专家或 DDL，并评估会不会影响已通过案例 ③ 有增益的实体可细化 `table_domains` 和 `routes`，eval 结果作为证据登记（仍走 candidate→confirmed）④ 修正后**重跑全量**，不能只跑失败项 ⑤ 更新 `caliber_kb_nl2sql_audit.md`，**报告数字必须来自结果 JSON**。

> ⚠️ 回测一致只说明生成 SQL 与口径快照**语义一致**，**不证明线上数据正确**。没有真实执行数仓查询时，不得宣称验数通过。

### 操作五：导出 Ossie 并校验

| 内部文件（维护源） | Ossie 文档 | 内容 |
|---|---|---|
| `concepts.yaml`（`concept_types`、`concepts`） | `ossie/<包名>.ontology.yaml` | 概念、继承、关系 |
| `bindings.yaml`（`semantic_models`） | `ossie/<包名>.semantic_model.yaml` | dataset、字段 |
| `bindings.yaml`（`logical_key`、`concept_refs`） | `ossie/<包名>.mapping.yaml` | 键字段到概念的映射 |

文件名前缀取包目录名、连字符换下划线。**词条事实是实例，不进本体文档。**

```bash
python3.10 skills/ontology-extract/scripts/export_ossie.py --package <包目录>
python3.10 skills/ontology-ossie/scripts/validate.py --package <包目录>
python3.10 skills/ontology-extract/scripts/validate.py --package <包目录>
python3.10 <包目录>/nl2sql_selftest.py
```

**导出规则要点**：

- 字段名以官方 schema 为准。概念用 `name`/`type`/`extends`/`identify_by`/`relationships`/`annotations`；`type` 只能是 `EntityType` 或 `ValueType`
- 关系必须有 `name`、`roles`、`verbalizes`
- 属性槽位导出为 ValueType 概念点 + `has_<slot>` 的 ManyToOne 关系，**不写成自由文本**
- 具体概念用 `extends` 继承概念类型，**不复制节点**
- **未验证的 JOIN、未通过口径验证的 metric、candidate 表不得导出**；无法解析的关系留 `unresolved_relations`，不猜目标
- 绑定状态、证据放 `nonportable_extensions`，厂商名固定，`data` 必须是 JSON 值
- 口径库的 Hive/Spark SQL **不写进 Ossie 文档**
- 同比环比导出为带表达式的 metric；比较期值已落成字段时写可移植表达式，否则只写方言表达式并在扩展区标 `portable: false`
- **Ossie 导出不得反向修改内部分层文件**

### 操作六：升级 Ossie schema

1. 从 Apache Ossie 官方仓库下载新 `ossie-schema.json`、`ontology.json`、`mapping.json`，**整组替换** `skills/ontology-ossie/scripts/schemas/`（官方 schema 不得手改）
2. 更新 `export_ossie.py` 的 `OSSIE_VERSION` 和字段适配
3. 全量重导出并校验；旧文档不兼容时并列说明变更，**不静默改语义**
4. 对照官方扩展规范确认 `ossie_contract.py` 仍一致；有新增/废弃规则时先改它再重导出
5. 用官方最新校验器加 `--vendor` 复核三份文档

## 5 AI 读取本体包的顺序

| 顺序 | 文件 | 何时读 | 读到什么 |
|---|---|---|---|
| 1 | `README.md` | 必读，最先 | 定位、使用规则、关键结论、未验数边界 |
| 2 | `nl2sql_reasoning.yaml` | 必读（用户可自定义） | 唯一消费协议：10 节点、边、每个节点的门禁、事实源边界 |
| 3 | `concepts.yaml` | 必读 | 概念类型骨架，判断问题涉及哪些概念类型 |
| 4 | `term_facts.yaml` | 必读 | 具体词条，每条带 `concept_refs` 和证据 |
| 5 | `semantic_framework.yaml` | 概念归一之后 | 四类语义 + 概念到语义的绑定 |
| 6 | 两个世界文件 | 按问题类型 | 漏斗/页面/事件类读 `user_objective_world`；经营/状态/度量类读 `business_operating_world` |
| 7 | `bindings.yaml`、`table_semantics.yaml` | 到取数落表才读 | 表、字段、码值、行粒度、已登记 JOIN |
| 8 | `caliber_kb_bindings.yaml` | 能对上口径名时 | 口径名→概念绑定 |

`ossie/`、`evaluation/`、图谱文件、回测脚本、导出配置**使用时不读**。

**使用硬规则**：只用 `publish_status=published` 的点和边；物理落表只能经绑定层；`pending_confirm` 的行键、码值、对象映射**不得自动 JOIN**；低置信核心概念必须停下来澄清，**不得用近似概念替代**。

## 6 发布前检查

```bash
python3.10 skills/ontology-extract/scripts/validate.py --package <包目录>
python3.10 skills/ontology-extract/tests/test_temporal_edges.py
python3.10 skills/ontology-extract/tests/test_ossie_contract.py
python3.10 <包目录>/nl2sql_selftest.py
```

后两个测试脚本在改导出器、扩展区、`ossie_contract.py` 或 gate 检查后**必须跑**。

**十二条检查清单**

1. 所有 YAML 可解析
2. 概念层与词条层**没有物理 SQL 痕迹**
3. 10 节点协议完整
4. 口径绑定数量与回测结果数量一致；范围变更时报告已同步说明
5. candidate 没有被升为 confirmed
6. 图谱 HTML/PNG 由最新 YAML 生成
7. 新增证据路径可从仓库根目录解析
8. 每个新增事实都有来源、状态和边界；无法确认的保留 pending
9. 改过概念或绑定时，Ossie 导出已重跑，Ossie 校验和内部校验已通过
10. 新增/修订的点、边已填 `node_type`/`relation_type`/`attribute_type`，码值都在表里；**没用待确认码值发布资产**
11. 码值表快照与 DataStack `ontology2` 分支一致
12. 新增事实写明来源、状态和未确认边界；**证据读取不等于业务签认**

**向用户汇报六件事**：① 改了哪些层哪些文件 ② 新增/修正多少概念、词条、绑定、路由、协议节点 ③ 回测总数与五类结果分布 ④ 仍需专家或 DDL 确认的清单 ⑤ 静态校验和回测命令结果 ⑥ 未验证的部分

## 7 常见错误对照（挑最常踩的）

| 错误 | 正确做法 |
|---|---|
| 把其他业务域的概念、口径、路径原样复制 | 复用分层原则和脚本；世界锚点、概念、词条、绑定、口径红线、回测按本域重建 |
| 名称相近的口径合并 | 口径不同就分开归一，以本域口径文档为准 |
| 把页面事件当业务结果 | 先过平台和页面归因节点，再区分事件、状态、结果 |
| 把 candidate 的 SQL 说成已确认 | 保持 pending，等权威 DDL、行键和业务确认 |
| 核心概念映射不上时用近似概念/相似字段替代 | **必须阻断并澄清** |
| 把回测一致说成数据正确 | 回测只说明 SQL 与口径快照语义一致 |
| 新增事实不带证据 | `evidence` 必须指向原文证据；无证据的判断只进 candidate 或 gap |
| 同名不同义时覆盖旧含义 | 新建词条或拆分别名，保留历史结论 |
| 为省事往登记处加字段/码值，或顺手改已有码值含义 | 先按四项判断必要性并留结论；已有含义不改 |
| 自造码值先用起来 | 先提交注册单，确认并同步快照后再用 |
| 时序写成包含边上的顺序，或一个顺序字符串 | 包含只说明有哪些步骤；先后登记为步骤类型间的时序边，只登记"下一步" |
| 把同比环比登记为 `ratio` | 登记为 `derived` 并写 `period_comparison` 块 |
| 把内部文档当 Apache Ossie 规范 | 内部分层标准；Ossie 字段名以 `scripts/schemas/` 为准 |
| 手改 `ossie/` 文档 | 只改内部分层文件后重跑导出；门禁会做重建比对 |
| 导出时猜测关系目标 | 解析不了就放 `unresolved_relations` |
| 认为 Ossie 版可取代内部本体包 | 两版并列：内部包管抽取与回测，Ossie 版管标准交换 |

## 附录：10 节点消费协议

`nl2sql_reasoning.yaml` 是唯一消费协议。节点之间**不是单链路**：概念节点可同时供指标和过滤使用；表路由供时间和行粒度使用；时间、指标、过滤、粒度共同约束结果形状，最后进入 SQL 组装。

| 编号 | 节点 | 输出 | 门禁 |
|---|---|---|---|
| 10 | `concept_normalization` | `normalized_concepts`、`unresolved_concepts` | 术语/别名/关键词归一；歧义词必须读消歧 |
| 15 | `semantic_gap_clarification` | `concept_confidence`、`clarification_questions` | 低置信核心概念**必须阻断**，不得近似映射 |
| 20 | `platform_page_attribution` | `app_context`、`page_or_scene`、`event_binding` | 工作平台不是表；页面事件不是业务结果 |
| 30 | `table_routing` | `primary_table`、`required_joins`、`routing_evidence` | 只能选已登记表；跨表只用已登记 JOIN |
| 40 | `time_binding` | `partition_condition`、`metric_window` | 显式日期区间；分区时间与业务时间分开 |
| 50 | `metric_composition` | `selected_measures`、分子、分母、`ratio_definition` | 只引用已登记度量；复合指标显式分子分母 |
| 60 | `filter_composition` | `selected_segments`、`unresolved_placeholders` | 只引用已登记过滤和码值；未确认码值不猜 |
| 70 | `row_grain_normalization` | `dedup_key`、`normalized_event_flags`、`aggregation_grain` | 多条件事件 UV **先同行合再去重** |
| 80 | `result_shape` | `group_by_dimensions`、`output_columns`、`result_shape` | 固定过滤不进 GROUP BY；标量不分组 |
| 90 | `sql_assembly` | `generated_sql`、`unresolved_placeholders` | 只读 SELECT；语法/引用/口径/形状四类校验 |

> 这张表其实就是「AI 怎么用本体」的完整答案：**每一节点都是门禁，任何一步置信不足就停下问人，而不是猜。**
