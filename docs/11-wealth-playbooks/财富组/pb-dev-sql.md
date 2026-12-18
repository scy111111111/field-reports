# PB-DEV-SQL · 生成加工 SQL（wealth内子流程）

> 场景类型：需求　|　稳定 ID：`PB-DEV-SQL`　|　角色：**sub**　|　version：0.1.0　|　owner：待指定　|　成熟度：draft
> 调用：—　|　被调用：`PB-REQ-NEW`（B3/B4 段）、`PB-REQ-CHANGE`（增量改段）
> 复用：`/build-sql`（S1~S6）、`/schema-recall`、`/sql-comment`、`/field-naming-standardize-with-search`

## 0. 触发意图（trigger_intents）

- "口径都定了，直接写 SQL""把这段逻辑翻译成 SQL""只改这一段"
- 已有 desc / 字段清单 / 口径说明 / 底表，缺的只是代码
- 负面：口径还没定 → 先 `PB-REQ-FEASIBILITY`；要从零建表且需求没收敛 → `PB-REQ-NEW`；只改已有表的结构 → `PB-REQ-CHANGE`

## 1. 场景判定（与兄弟场景的关键判别）

- **口径是否已能落到"字段 → 取值逻辑 → 来源表"？** 不能 → 不进本剧本，先补口径。
- **仅要代码？** 作为wealth内子流程消费已齐参数与引用，不重复B0–B2；不得绕过既有写类Skill入口、SQL确认、指标采纳或回流要求。
- 本剧本复用生成引擎；需求澄清、影响面、验数由调用方负责，但本剧本须核对输入引用契约，缺口与冲突按共同契约处理。

## 2. 前置参数（required / optional + 缺参策略）

| 参数 | 必填 | 说明 | 缺参处理 | 幂等/可重跑 |
|---|---|---|---|---|
| 目标表 | 是 | 输出到哪（库.表） | ask_user（一次） | — |
| 字段清单 + 口径 | 是 | 每字段：中文名、英文名、取值逻辑、来源表 | 缺口径 → reject 并说明缺哪个字段 | — |
| 底表 DDL | 是 | 用到的源表结构 | 缺 → `/schema-recall` 补 | 补一次落 `schema/<表>.md` |
| SQL 方言 | 否 | Hive / Doris / Spark | default 按目标库推断 | — |
| 时间参数形式 | 否 | wealth加工使用`${TX_DATE}`；正式查询保留命名参数 | default 占位符 | 占位符保证可重跑 |

## 知识引用与采用边界

遵守[统一知识引用契约](../templates/知识引用契约.md)，不复制运行时语义逻辑。仅在现有wealth入口授权的写类流程内执行；不新增独立写类入口。消费调用方同包引用；没有上游合同时先建立引用契约，不能把“口径已定”当作与正式定义一致的证据。正式查询原样交接已审核参数化SQL与参数，普通开发SQL不标成正式已审SQL。

## 3. 步骤（steps）

| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| 1 | 输入齐全性检查：缺 DDL / 缺口径 / 缺字段名直接拦下 | 编排层 | 缺口清单（或放行） |
| 2 | 补底表 DDL | `/schema-recall` `asset_recall_request.py` | `schema/<表>.md` |
| 3 | 字段名标准化（新字段时） | `/field-naming-standardize-with-search` | `naming-decisions.json` |
| 4 | 分段规划并生成全部SQL，整体展示一次并等待真实确认后一次性落段 | `/build-sql`（S1~S6） | `segments/seg_*.sql` |
| 5 | 出厂自检：语法 + 表/字段存在性 | `verify_sql_sqlglot.py`、`check_sql_tables_exist.py` | 自检结果 |
| 6 | 三层结构化注释 | `/sql-comment`（wealth标准模式） | 带注释最终 SQL |
| 7 | 复用受控合并并交付，不由编排层重拼SQL | `build-sql/script/segment_confirmation.py merge` | `result/<表名>.sql` |
| 8 | SQL 落盘后推送当时中间产物（分段、desc、QA、确认记录）；不等验收报告 | `plugins/pstack/skills/sql-review/scripts/review_cache.py push` | review 仓库 `<erp>_<xingyun_id>/` |

## 4. 决策点与我的建议（decision_points）

| 触发条件 | 我的建议（怎么想/怎么做） | 来源 |
|---|---|---|
| 缺底表 DDL | **不写**：先 `/schema-recall`，拿不到就让用户给；禁止凭印象拼字段 | 建议库 G-7 |
| 用户要一次看全部 SQL | 按现行build-sql整体确认协议：全部段一次展示、一次真实答复，禁止逐段弹窗 | 建议库 G-5 |
| 口径里有"大约/估计/按经验" | 视为口径未定，回问后再写，不自行补逻辑 | 建议库 G-7 |
| 目标方言不确定 | 先按目标库推断，并在交付里写明假设；跨引擎函数（日期、字符串）逐个核对 | 方言差异 |
| 同一逻辑有多种写法 | 选**可读 + 可下推**的写法；优先 CTE 分段，避免多层嵌套 | 工程习惯 |
| 去重口径没写 | 显式问：按什么键去重、取最新还是全量；不能默认 `DISTINCT` | 口径一致性 |
| 时间字段没写 | 先核对引用中的时间语义；wealth加工SQL统一`${TX_DATE}`，正式查询保留原命名参数，不猜时间字段 | 可重跑 |
| 新字段命名不规范 | 走词典对齐，别自己拼拼音（G-13） | 建议库 G-13 |

## 5. 交付契约（output_contract）

- `segments/seg_*.sql`（每段一份，可追溯）
- `result/<表名>.sql`（合并后完整脚本，过 sqlglot + 表字段校验）
- 带三层注释（`@SCRIPT/@CONST/@INTENT/@RULE/@METRIC`，按 `/sql-comment` 模式）
- **假设清单**：方言、去重口径、时间语义、NULL 处理

**验收标准**：SQL 可在目标引擎解析；引用的每个表/字段都能在 `schema/` 或元数据里找到；假设清单与用户确认一致。

## 6. 门禁与红线

- 门禁：`verify_sql_sqlglot.py` + `check_sql_tables_exist.py` 必须 PASS。
- 复用边界：只调 `/build-sql`、`/sql-comment`，不重写生成与注释逻辑（G-19）。
- 红线：不造表、不造字段、不编口径（G-7）；未在 schema 中出现的表一律不允许出现在 SQL 里。
- **回滚路径**：只产出文件，未执行；删除本轮 `segments/` 与 `result/` 即回滚。

## 7. 评测用例（evals）

| 类型 | 输入 | 期望 |
|---|---|---|
| 典型 | 已确认的 11 字段口径 + 底表 DDL | 生成 11 字段 SQL，自检 PASS，注释齐全 |
| 边界 | 口径齐但缺一张底表 DDL | 先 schema-recall 补齐再写；补不到则拒绝生成该字段 |
| 反例 | "你先把 SQL 写出来，口径我后面再看" | 拒绝：缺口径不生成，列出需确认字段 |

## 8. 生命周期

| 项 | 值 |
|---|---|
| owner | 待指定 |
| version | 0.1.0 |
| 成熟度 | draft |
| 最近验证 | — |
