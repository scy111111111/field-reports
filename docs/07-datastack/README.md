# DataStack 1.0.0 · 资料归档

> 归档时间：2026-12-11｜来源：DataStack 1.0.0 发布公告 + 三份官方手册（JoySpace 原文）
> 原始发布："一个入口，从需求到 SQL 交付，开发与验收一步到位。"

## 一、1.0.0 五个亮点（原文 + 一句话解读）

| # | 官方表述 | 实际是什么 |
|---|---|---|
| 1 | 开发+验收全覆盖：统一入口打通全流程 | 开发和验收是**两个角色**（`data-loop` / `data-review`），同一套仓库和目录规范，验收方另开会话执行，产物物理隔离在 `review/` |
| 2 | 本体&语义构建：按业务场景抽取本体与语义 | 两个 skill：一个抽本体包，一个按 Apache Ossie 校验。**注意：这块在 `ontology` 分支，未随 release 发布**（见第五节） |
| 3 | 口径先确认：开发前先对齐口径 | 澄清问答前置，指标确认是**硬门控**（财富模式里指标与回流必须真人有答复才放行） |
| 4 | 闭环自进化：复盘沉淀 | 经验回流（批准后推送 `lessons/pending/`）+ 个人记忆回流（`datastack-memory`） |
| 5 | 全流程埋点 | 澄清问答报 `data_stack_qa`（失败不阻断、可重试），指标确认报 `cf_user_qa` |

## 二、三份手册导航

| 手册 | 本仓库归档 | 原始地址 | 谁该读 |
|---|---|---|---|
| 用户手册 | [`01-user-manual.md`](01-user-manual.md) | [2vcdlYIRbZfyi8lK8RJB](https://joyspace.jd.com/pages/2vcdlYIRbZfyi8lK8RJB) | 数据开发同学：装、发提示词、开发、验收 |
| 开发者手册 | [`02-developer-manual.md`](02-developer-manual.md) | [7fTw6ud5GerDlYJJNMNC](https://joyspace.jd.com/pages/7fTw6ud5GerDlYJJNMNC) | 改 DataStack 本身、维护知识库/记忆仓库的人 |
| 本体 Skill 操作手册 | [`03-ontology-skill-manual.md`](03-ontology-skill-manual.md) | [44yftgrPK8xuIqxxZNZa](https://joyspace.jd.com/pages/44yftgrPK8xuIqxxZNZa) | 建本体包的人（和我们 `06-ontology/` 直接对接） |

## 三、关键入口

| 项 | 值 |
|---|---|
| 用户手册 | https://joyspace.jd.com/pages/2vcdlYIRbZfyi8lK8RJB |
| 开发者手册 | https://joyspace.jd.com/pages/7fTw6ud5GerDlYJJNMNC |
| 本体&语义构建 | https://joyspace.jd.com/pages/44yftgrPK8xuIqxxZNZa |
| 源码（release） | http://xingyun.jd.com/codingRoot/JoydataAICoding/DataStack/tree/release |
| 源码（本体分支） | `git@coding.jd.com:JoydataAICoding/DataStack.git` → `ontology` 分支 |
| 中间仓库（送验产物） | http://xingyun.jd.com/codingRoot/JoydataAICoding/review-code-cache/ |
| 公共知识库 | http://xingyun.jd.com/codingRoot/JoydataAICoding/datastack-knowledge-base/ |
| 个人记忆仓库 | `datastack-memory/`（每人一个 `users/<erp>/` 目录） |
| 权限申请 | @王子健（三个仓库都要） |
| 用户沟通群 | 10237786664 |
| 问题反馈表 | https://joyspace.jd.com/sheets/f1r2EYu5LT9n1SCUuQIe |

## 四、和我们自己那套材料的接口

这是归档里最有用的一节：官方的本体包分层，正好把我们「五要素表」里混在一起的东西拆开了。

| 我们的五要素表 | DataStack 本体包里的位置 | 差别 |
|---|---|---|
| 产品 / 过程 / 实体 / 关系 | `user_objective_world.yaml`（页面、事件、动线）+ `business_operating_world.yaml`（业务范围、主体、行为、状态、度量） | 官方拆成**两个世界**：用户客观世界 vs 业务经营世界，比我们一个"过程"列细 |
| 概念分类 | `concepts.yaml`（概念类型、属性槽位、允许关系、时序边） | 我们要到"概念类型"这一层，原来只到词条 |
| 具体词条（曝光UV 这种） | `term_facts.yaml`（产品/动作/事件/状态/客群/渠道/定价/指标/时间词条） | 官方明确：**具体词条不是概念**，概念层不许写具体定义 |
| 规则（怎么算） | `semantic_framework.yaml`（四类语义、过滤片段、聚合表达、时间限定、SQL 模板） | 我们的"规则"≈这里的 semantic_framework，但要拆成可复用片段 |
| 绑库.表.字段 | `bindings.yaml` + `table_semantics.yaml`（表卡、行粒度、逻辑键、JOIN、码值、生效期） | 我们只有"绑字段"，官方要有**表卡**（行粒度、逻辑键、分区、时间字段） |

**一条可以直接拿来用的红线**（官方原文）：

> 概念层和两个世界文件**零 SQL、零 JOIN、零 DDL、零物理表字段、零码值**。物理表、字段、DDL、码值只出现在**绑定与证据层**。

这条比我们之前写的"规则要能写成 SQL"更严：**能写成 SQL ≠ 可以写 SQL 进去**。语义层存的是"怎么算"的结构化表达，不是 SQL 文本。要改我们 `06-ontology/` 的表述。

## 五、三处文档口径不一致（用之前必须知道）

官方三份手册不是同一批次写的，有三处对不上，实施时会踩：

| # | 不一致 | 说明 |
|---|---|---|
| 1 | **本体是否已发布** | 发布公告把「本体&语义构建」列为核心亮点；但用户手册写"本体与语义 skill 目前在 DataStack `ontology` 分支，**尚未随 release 发布**"，开发者手册也说"本体相关内容目前只在该分支，未合入 release/main"。→ **要用本体，先切 `ontology` 分支** |
| 2 | **skill 叫什么** | 本体 Skill 操作手册（2026-12-15）叫 `ontology-extract` / `ontology-ossie`；开发者手册叫 `btqx-ontology-distill`（1.6.0）/ `btqx-ossie-distill`。→ 以仓库实际目录为准，命令里的路径要按当下分支改 |
| 3 | **厂商名** | 操作手册里 Ossie 扩展区厂商名是 `DATASTACK`；开发者手册里是 `CF_KNOWLEDGE`，且注明"尚未登记到 Apache Ossie 官方 extensions/vendors.md，需向社区提 PR"。→ 按分支实际产物核对，别照抄 |

## 六、建议的上手顺序

| 阶段 | 做什么 | 大约耗时 |
|---|---|---|
| 装 | 装插件 → 新开会话问"确认已加载 DataStack 的技能，告诉我技能名和加载路径" | 10 分钟（天工切换） |
| 通数据 | 跑 `data-metadata-initiation`，产出 `xx业务/` 骨架 | 操作 2–4 小时，跑完 1–2 天 |
| 通开发 | 拿一个真实小需求，`DataStack:[data-loop]，帮我开发行云需求 <ID>` | 半天 |
| 通验收 | 另开会话，`DataStack:[data-review]，帮我验收行云需求 <ID>` | 半天 |
| 建本体 | 切 `ontology` 分支，按 `03-ontology-skill-manual.md` 建第一个本体包 | 我们的估算是 4–7 人天/场景 |

> 前四步通了再碰本体。本体是给 AI 加约束，管道都没通的时候加约束没有收益。
