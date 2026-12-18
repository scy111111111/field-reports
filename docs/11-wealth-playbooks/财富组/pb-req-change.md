# PB-REQ-CHANGE · 已有表变更

> 场景类型：需求　|　稳定 ID：`PB-REQ-CHANGE`　|　角色：**entry**　|　version：0.3.0　|　owner：待指定　|　成熟度：draft
> 流程：定位基线 → 需求拆解/澄清 → 口径召回（条件）→ 命名对齐 → 影响面分析 → 变更清单 → 文本级改写 → 保存+对账+体检　|　被调用：—
> 取代：原 `PB-REQ-ITER`（口径迭代）、`PB-REQ-ADD-FIELD`（新增字段）、`PB-REQ-UPDATE-FIELD`（部分字段口径更新）——三者主干相同，收敛为本剧本的三个 variant
> 复用：`/schema-recall`（既有 DDL）、`fetch-hive-construction-sql`（既有加工 SQL）、`/sql-multi-recall`（本体前置＋原四路＋L5）、`/field-naming-standardize-with-search`、`/diff-check`（AST 血缘 + rewrite 文本 patch）、`/table-type-autocheck`、`build-sql/guard/modules/data_compare.py`（新旧对账）
> **接入状态：已接入 wealth 场景分流。** 措辞明确指向改已有表时由 `wealth.md` 切入本剧本；`gate_check.py --stage change` 是补充门，b3 / b4 / deliver 对变更项目自动走变更模式。

## 0. 触发意图（trigger_intents）

- 表已经有了，要在它上面动：加字段、改字段口径、改粒度/维度/主键
- 常见说法："给 XX 表加个字段""这个指标口径从 A 改成 B""换成按天粒度""把渠道维度加进去""几个字段的取数逻辑要调"
- 负面（不属本条，转对应剧本）：
  - 用户要新建一张表 → `PB-REQ-NEW`
  - 只做分析不落表 → `PB-ANA-*`

## 1. 场景判定：先定 variant

**进入本剧本的前提**：用户措辞指向「改一张已有的表」（给这张表加字段/改口径/加维度）。判定靠**措辞**，不探测表是否存在——存在性由第 1 步的 `target_resolve.py` / `fetch-hive-construction-sql` / `/schema-recall` 自然校验（拿不到即报错）。目标可填 `db.table`、裸表名、任务名或任务ID；唯一候选自动采用并在对话中展示映射，歧义/找不到时一次确认。

进入后先定 variant：三个 variant 的主干相同（8 步统一流程），差异只在"改什么"和"哪些子检查生效"。

| variant | 判别（看表结构是否变、字段集合是否变） | 典型说法 | 风险 |
|---|---|---|---|
| `add_field` | 表结构变（字段 +1），既有字段一个不动 | 加个成交金额字段 | 低 |
| `redefine` | **表结构不变**，字段集合不变，一个或多个字段的**取值逻辑**变（含"部分字段口径更新"） | 口径从成交额改成净额、过滤条件去掉退款 | 中 |
| `change_grain` | **粒度 / 主键 / 分区 / 维度列**变 | 从按订单改成按用户、加渠道维度、换分区字段 | **高** |

**判定顺序**：先问"表和字段的名字、个数变不变"→ 再问"粒度变不变"。粒度变一律走 `change_grain`，不许混进 `redefine`。

> 判不准时：按 `change_grain` 处理（宁可多评估，不可漏），并在第 2 步向用户确认。

## 2. 前置参数（required / optional + 缺参策略）

| 参数 | 必填 | 说明 | 缺参处理 |
|---|---|---|---|
| 目标表/任务 | 是 | 要改哪张表：`db.table`、裸表名、任务名或任务ID，可多值 | 与其他必填一次收齐；步骤 1 解析，歧义时一次确认 |
| variant | 是 | `add_field` / `redefine` / `change_grain` | 按 §1 自动判；判不准 ask_user |
| 变更内容 | 是 | 加哪些字段 / 改哪些字段的什么逻辑 / 粒度怎么变 | ask_user（一次） |
| 历史数据是否回刷 | 否 | 默认：`add_field` 否、`redefine` 按口径是否影响历史、`change_grain` **是** | default（见左） |
| 行云需求 ID `xingyun_id` | 是 | 与 `PB-REQ-NEW` 同规则；最终项目名追加 `_<xingyun_id>`，供 B3.6 指标确认使用 | 与其他必填缺项一次收齐；b0门禁未过不推进 |
| 输出路径 | 否 | 草案产物目录；目录已有产物（desc / QA / recall / 变更清单 / 改后 SQL / 对账报告）时，从头重跑分配独立运行目录、保留原目录与证据，不覆盖、不混用；规则以 `plugins/pstack/skills/poteto-mode/references/stages/b0-params.md` 为准 | default |

缺参：合并成一次询问，答不全不追问（建议库 G-4 / `invariants.md` #2）。

## 知识引用与采用边界

遵守[统一知识引用契约](../templates/知识引用契约.md)，不复制运行时语义逻辑。步骤2继续复用B1本体补查。步骤3仅可省略已给定字段的L1–L4检索，仍须核对概念含义、产品/主体/时期、旧新正式指标版本及绑定差异，并记录b2契约。不能从旧SQL结构推导业务批准。

## 3. 步骤（8 步统一流程）

| 步骤 | 动作 | 调用 skill / 脚本 | 产出 | 适用 variant |
|---|---|---|---|---|
| 1 | 解析目标引用并定位目标表：先解析 `db.table/裸表名/任务名/任务ID`，再探查既有 DDL + 既有加工 SQL + 字段口径基线 | `plugins/pstack/skills/poteto-mode/scripts/target_resolve.py`（→ `.pipeline/targets.json`）、`/schema-recall`（DDL）、`fetch-hive-construction-sql`（加工 SQL） | `targets.json` + 既有基线（表结构 + 加工 SQL + 旧口径） | 全部 |
| 2 | 需求拆解、补全、澄清，明确变更内容（同 wealth 模式需求处理流程 B1）；**变更字段按正式本体做槽位分解**，标出缺失槽位 | `/prd-to-description-md`、`/desc-enhance`、`term-kb`、AskUserQuestion | `-desc.md`（含「语义框架」「槽位来源」「缺失槽位」）、`QA.md` | 全部 |
| 3 | 所有变更字段先做知识引用一致性核对；已给定字段省去L1–L4检索，未给定字段走本体前置＋原四路＋L5；**维度按变更前后口径核对**（旧/新维度的来源、是否同域、有无缺失或冲突） | `knowledge_contract.py collect --stage b2`；`/sql-multi-recall`（未给定字段，含维度约束） | 知识引用契约（全部变更字段）、`recall/*.json`（未给定字段，含 `dimensions`/`dim_pending`） | 全部 |
| 4 | 命名与类型对齐（仅新增字段；沿用旧表的字段不改名） | `/field-naming-standardize-with-search` | `naming-decisions.json`（仅新增字段） | `add_field`；其余沿用旧表名 |
| 5 | 影响面分析：diff-check AST 字段血缘回溯 → 变更点清单 + field-lineage 下游影响面 | `/diff-check`（`ast_analyzer.py`）、`field-lineage` | 变更点清单 + 影响面报告 | 全部 |
| 6 | 生成变更清单：改什么 / 不改什么，边界显式列出 | 编排层 | `change-manifest.md` | 全部 |
| 7 | 按变更点清单生成改后 SQL：**LLM 出新表达式 → rewrite.py 文本级 patch（改定义层 / 最终层加列），其余逐字不动** | `/diff-check` `rewrite.py`（`--sql-file --change-file --output`） | 改后的多语句 HQL | 全部 |
| 7.5 | **变更点逐项确认**：每个变更点（原表达式 → 新表达式 → 影响片段）单独弹窗，等待用户真实答复；答复原文 + 原脚本哈希 + 改后 SQL 哈希写入确认记录 | `build-sql/script/change_confirmation.py`（`init` → `propose` → `confirm` → `check`；多目标加 `--slug`） | 单目标 `changes/state.json`；多目标 `changes/<slug>/state.json` | 全部；未全部确认不得改写后 SQL、不得进门禁 |
| 7.6 | 改后 SQL 落盘后推送当时中间产物，不等验收报告 | `plugins/pstack/skills/sql-review/scripts/review_cache.py push --project "<项目目录>"` | review 仓库 `<erp>_<xingyun_id>/` | 全部 |
| 8 | 保存 + 变更门 + 注释 + 指标/回流确认 + 对账 + 体检 + 交付 | `gate_check.py --stage change/b3/b4/deliver`、`/sql-comment`、`metric_confirm.py --xingyun-id`、`backflow.py`、`data_compare.py`、`/table-type-autocheck`、`sql-delivery-report/scripts/build_report.py` | 对账报告、体检报告、交付报告、`<项目名>-验收报告.html` | 对账：都查；体检：`change_grain` 必做；变更项目 b3/b4/deliver 自动走变更模式 |

### 步骤 5 影响面分析（三项）

| 子项 | 动作 | 调用 | 适用 variant |
|---|---|---|---|
| 5a 字段血缘回溯 | AST 解析线上加工 HQL，定位改动字段的血缘链与涉及片段 | `/diff-check`：`scripts/ast_analyzer.py --sql-file <HQL> --output-table <db.table> --column <字段> --json` | 全部 |
| 5b 下游影响面 | 谁在用这张表：下游表、任务、BI 看板 | `field-lineage`：`orchestrate.py --phase fetch --table --fields --out-dir` | 全部 |
| 5c 派生字段依赖链 | 改了分子/分母，连带评估占比/人均/同比 | 编排层（引用 diff-check 血缘链） | `redefine` |

## 4. 决策点与我的建议（decision_points）

| 触发条件 | 我的建议（怎么想/怎么做） | 来源 |
|---|---|---|
| 用户说"就加个字段"，但没说清口径 | 加字段也要口径：先确认"取值逻辑 + 来源表 + 过滤条件"，否则不做 | 建议库 G-7 |
| 第 3 步判断口径是否已给定 | 逐字段检查 desc 里「取数口径」是否非空且来源明确；**全给定仅跳过L1–L4检索**；知识引用核对仍必做，冲突不得以已给定为由消除 | 本剧本 |
| 要加的字段在别的表已有同义字段 | **同源复用**，引用同一口径与来源，别在新表里重造一遍 | 建议库 G-13 |
| 改的字段是别的字段的分子/分母 | 必须连带评估派生字段（占比/人均/同比），不能只改一个 | 建议库 G-12 |
| 用户说"随手把另外几个字段也改了" | 拆开：本次只做已确认变更；额外变更列清单让用户确认后再开一轮 | 建议库 G-11 |
| 只改一个字段的过滤条件 | 只改该字段段，其他段不动；改完跑全量 sqlglot + 表字段校验确认没误伤 | 建议库 G-11 |
| 口径改了但字段名/类型没变 | 提醒用户：结构不变、只改取值逻辑，字段名和类型**不要动**，避免下游误判 | 口径迭代边界 |
| 要改粒度/主键/分区 | **禁止在原表上原地改**：优先"新建表 + 双写/切换"，至少要有历史回刷方案 | 变更风险 |
| 历史数据要不要回刷 | `change_grain` 必刷；`redefine` 看是否影响历史分区；`add_field` 一般不刷（新字段历史可为空，需说明） | 对账要求 |
| 旧口径记不清、多处不一致 | 先查既有加工 SQL + `/caliber-kb` 版本，别凭记忆改 | 建议库 G-7 / G-8 |

## 5. 交付契约（output_contract）

- **变更清单 `change-manifest.md`**：字段级 diff（新增/修改/不变），标注每个变更字段的口径来源与确认状态；必须写 `variant: add_field|redefine|change_grain`；`change_grain` 或需重排时写 `输出列序: ...` 供门禁校验
- **影响面报告 `impact-report.md`**：下游表/任务/看板清单（field-lineage 产出）
- **对账报告 `reconcile-report.md`**：新旧差异量级 + 差异归因（data_compare.py 产出）
- 改后的多语句 HQL（按原 temp 表链最小 diff；`ast_analyzer` 与 `compare_results` 暂不支持 CTE / with as，含 CTE 的脚本会被拒绝，须人工处理）
- **变更点确认记录 `changes/state.json`**：逐项答复原文 + 原脚本哈希 + 改后 SQL 哈希（`change_confirmation.py` 产出）
- 带三层结构化注释的改后 SQL（`/sql-comment` 标准模式）
- 指标确认（`metric-confirm/`，全部 `adopted=是`）与回流确认（`backflow-confirm/`，已提交或无候选）
- **表型体检报告**（`change_grain` 必做）
- `<项目名>-验收报告.html`（离线单文件：SQL 文本对账 + 字段依据链 + 结果对账结论 + 性能）
- **回滚预案**：按 variant 给出具体回退步骤

**验收标准**：变更/不变边界与用户确认一致；对账差异可解释；`--stage change` 门 PASS。

## 6. 门禁与红线

- 门禁：改完跑 `gate_check.py --stage change`（查变更清单 / 影响面报告 / 对账报告 / 逐语句 sqlglot / 目标解析 / 最终输出列序）；`change_grain` 额外要求对账 + 体检双 PASS。交付前跑 `gate_check.py --stage deliver`，变更项目自动改为校验：变更产物 + 逐语句 sqlglot + 变更点确认（哈希匹配）+ 结构化注释 + 指标确认 + 回流确认 + 最终输出列序，不再执行新建模式的 `segments/` 与单语句检查。
- **多目标**：逐目标加 `--slug`；`offline_regression.py --freeze/--verify-candidate --slug <ID>` 落 `.pipeline/offline-test-*--<ID>.json`，`change_confirmation.py --slug <ID>` 落 `changes/<ID>/state.json`，指标/回流用 `metric_confirm.py --sql <该目标 SQL>` / `backflow.py --sql <该目标 SQL>`；验收报告逐目标生成。
- 复用边界：复用 `/schema-recall`、`fetch-hive-construction-sql`、`/diff-check`、`field-lineage`、`/sql-multi-recall`、`/table-type-autocheck`、`data_compare.py`，不重写检索与血缘逻辑（建议库 G-19）。
- 红线：不编造旧口径（G-7）；来源可溯源（G-8）；不趁迭代顺手回灌口径库（G-9）；不得静默改变粒度。
- **回滚路径（按 variant）**：
  - `add_field`：删除新增字段段 + 重跑覆盖写，回退成本最低
  - `redefine`：改动前备份段文件，回退 = 还原段文件 + 重刷受影响分区
  - `change_grain`：保留旧表 / 旧分区不动，回退 = 下游切回旧表；**禁止 DROP 旧表后才验证**

## 7. 评测用例（evals）

| 类型 | 输入 | 期望 |
|---|---|---|
| 典型 | "交易表加一个成交金额字段" | 命中 `add_field`；走同源复用检查 + 命名对齐；不碰既有字段 |
| 边界 | "把成交额口径从含退款改成不含退款，其他字段也顺手改一下" | 命中 `redefine`；只改成交额段；额外字段列清单回问，不同批改 |
| 边界 | "成交额口径已经给定，直接改" | 第 3 步跳过四路召回，不浪费召回 |
| 反例 | "这张表改成按用户粒度" | **不得**命中 `add_field/redefine`，必须走 `change_grain` 并强制影响面 + 回刷 + 体检 |

## 8. 生命周期

| 项 | 值 |
|---|---|
| owner | 待指定 |
| version | 0.3.0 |
| 成熟度 | draft |
| 最近验证 | — |
| 升级条件 | 三个 variant 各跑通至少 1 个真实场景 → validated |
