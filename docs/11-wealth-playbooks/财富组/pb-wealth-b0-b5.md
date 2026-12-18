# PB-WEALTH-B0-B5 · 现有 wealth 模式工作流

> 场景类型：需求（主流程，覆盖从 0 到 1 开发）　|　稳定 ID：`PB-WEALTH-B0-B5`　|　成熟度：draft（导航草案）
> 说明：本条剧本是现有 wealth 模式工作流（入口触发 → 场景分流 → B0→B5 全链路 → 门禁 → 边界）的**导航摘要**，是其余场景剧本的"底本"。其中「从0到1开发」场景（`pb-req-new.md`）就是本剧本 B0→B5 主流程本身。
> **事实源**：流程规则只以 `plugins/pstack/skills/poteto-mode/references/pipeline.md` 及其引用的 `invariants.md`、`stages/`、`gates.md`、`wealth.md` 为准；本剧本不复制规则正文，两者不一致时以事实源为准，并回头修本剧本。
> Golden Run 参照：`本体语义优化/案例-积存金累计交易需求/`（11 字段完整链路）。

## 0. 触发意图（trigger_intents）

- 仅本轮显式指定 `wealth` 且选择开发角色、`wealth_trigger.py` 判为 `high` 时进入。

## 1. 场景判定（入口边界与输入限定）

- **不判复杂度、不弹「是否启用」确认框**：点名即进入完整流水线。
- **场景分流（先于 B0，事实源 `wealth.md`）**：只读用户措辞、不探测表是否存在。明确要改已有表（加字段、改口径、加维度、改粒度）→ **转 `PB-REQ-CHANGE`**（变更交付红线见 `wealth.md`）；新建或未明确改已有表 → 继续下方 B0→B5。
- **输入限定（仅三类，其余说明后结束本轮）**：
  - JoySpace 文档链接 `joyspace.jd.com/pages/<key>`（可多个）
  - JoySpace 表格链接 `joyspace.jd.com/sheets/<key>`（可多个）
  - 自然语言需求描述（可单独，也可作为链接输入的增强限定语）
  - ❌ 需求 Code、本地文件 → 说明"本模式仅支持以上输入"并结束本轮，不代为转换、不另起「生成 SQL」路由。
- 文档/表格内容为**主要需求来源**，自然语言仅作增强层上下文。

## 2. 前置参数（required / optional + 缺参策略）

| 参数 | 必填 | 说明 | 缺参处理 |
|---|---|---|---|
| PRD 来源 | 是 | JoySpace 链接 / 自然语言 | ask_user（一次） |
| 项目名 | 否 | 默认取文档标题→自然语言提炼→默认名 | default |
| script-id | 否 | 留空占位，仅影响 SQL 注释头 | default 空 |
| 行云需求 ID `xingyun_id` | 是 | 通过场景分流后第一个动作（新建与变更分支都要）；最终项目名追加 `_<xingyun_id>` | 与全部必填缺项一次收齐，b0门禁未过不推进；不自动重弹（`b0-params.md`） |
| 输出路径 | 否 | 默认 `<CF_WORK_ROOT>/<项目名>/`（`CF_WORK_ROOT` 以 `pipeline.md` 为准） | default；已有产物时按 `b0-params.md` 续跑 / 重跑规则：续跑只复用同一运行的有效确认，从头重跑用独立运行目录、保留原目录与证据 |

缺参策略：仅必填缺项合并成一次原生自由文本输入或聊天，选填独立说明；参数给全**不弹窗**直接进 B1；答不全不追问（`invariants.md`「一次询问硬门控」）。

## 知识引用与采用边界

遵守[统一知识引用契约](../templates/知识引用契约.md)，不复制运行时语义逻辑。本条为导航，不新增业务入口。引用契约适用于NEW和CHANGE两分支；新run初始化知识锁，B1/B2同包、B2收口记录，门禁继续核对已有确认与回流。

## 3. 步骤（steps，B0→B5 完整）

阶段顺序以 `pipeline.md`「阶段顺序」为准，各步细则读对应 `stages/` 文件；下表只做导航。

### B0 · 场景分流 + 参数收集（`wealth.md`、`stages/b0-params.md`）
| 动作 | 调用 | 产出 |
|---|---|---|
| 判 high 后先做场景分流（只读措辞）；明确改已有表 → 转 `PB-REQ-CHANGE` | `wealth_trigger.py`、`wealth.md` | 分流结论 |
| B0.0 必填一次整批收集（含`xingyun_id`） | `b0_params.py`、`gate_check --stage b0` | ready参数草稿 |
| B0通过后建项目目录（已有产物的重跑用独立运行目录） | `run_record.py init --b0-state` | 项目目录、参数清单 |

### B1 · 需求拆解
| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| B1a | 输入分流：文档/表格链接拉本地，自然语言直进 | `/joyspace-to-md` 或 `/sheets-to-description-md` | `-prd-N.md` / `-sheet-N.md` |
| B1b | desc 收口：合成唯一 `-desc.md`（零至七章） | `/prd-to-description-md`（有 3.1/3.2 结构时）、`/desc-enhance`、`term-kb` `match.py` | `-desc.md` |
| B1c | 第一轮澄清（字段/单位/分母/关系，一次弹窗 + ≤2 追问） | AskUserQuestion | `QA.md` 第一轮 |
| B1d | 输出表 + 字段命名标准化 | `/field-naming-standardize-with-search` `standardize_fields.py` | `naming-decisions.json` |

### B2 · 口径召回（`plugins/pstack/skills/poteto-mode/references/stages/b2-recall.md`）
| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| B2.0 | 探针（可选，`unavailable` 不阻断） | `wealth_probe.py` | 探针结果 |
| B2.1 | 本体前置＋原四路主链＋概念绑定 L5（默认；各路缺口单列，不关闭原四路；细则见 `stages/b2-recall.md`） | `/sql-multi-recall` `multirecall.py` | `recall/*.json` |
| B2-L1 | 指标元数据召回 | `/metric-recall` `measure_recall.py` | 指标候选 |
| B2-L2 | 看板血缘召回 | `/lineage-spec-recall` `lineage_spec_recall.py` | 血缘候选 |
| B2-L3 | 口径知识库检索 | `/caliber-kb` `asset_search.py` | 口径候选 + SQL |
| B2-L4 | 表 DDL 召回 | `/schema-recall` `asset_recall_request.py` | `schema/<表>.md` |
| B2-L5 | 概念绑定第五路（无获批指标/绑定时记覆盖缺口） | `/sql-multi-recall` + `term-kb` | 概念绑定候选 / 缺口 |
| B2.2 | 第二轮澄清（残余口径 + 底表冲突 + 命名确认，一次弹窗） | AskUserQuestion | `QA.md` 第二轮 |
| B2 门 | gate b2 | `gate_check.py --stage b2` | PASS/FAIL |

### B3 · 生成 SQL
| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| S1 | 解析 desc 全部 `db.table` | `/build-sql` | 源表清单 |
| S2 | 读本地 schema（缺失才 schema-recall） | `/build-sql`、`/schema-recall` | schema 就绪 |
| S3 | 会话内规划 CTE/逻辑段（**不落 plan md**） | `/build-sql` | 规划 |
| S4 | 逐段生成 → 用户确认 → 落段文件（一次只展示一段） | `/build-sql` | `segments/seg_*.sql` |
| S5 | 按序合并 | `/build-sql` | `result/<项目名>.sql` |
| S6 | 出厂自检（S6.1 表存在 / S6.2 字段存在） | `/build-sql`、`check_sql_tables_exist.py` | 校验 JSON |
| B3.5 | sqlglot + 时间占位符 + 表字段校验 | `verify_sql_sqlglot.py`、`check_date_placeholder.py`、`check_sql_tables_exist.py` | PASS/FAIL |
| B3 门 | gate b3 | `gate_check.py --stage b3` | PASS/FAIL |

### B3.6 / B3.7 · 指标确认与回流确认（`stages/b3-build.md`，硬门控，真实等待）
| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| B3.6 | 先原样告知步骤 notice，逐个指标单独弹窗问采纳/不采纳并**等待用户真实作答**；有不采纳按意见重生成进入下一轮，直到全部 `adopted=是` | `metric_confirm.py`（`prepare` 带 `--xingyun-id` → `submit` → `track` → `status`） | `metric-confirm/round-<N>.json`、`state.json` |
| B3.7 | B3.6 全部采纳后做本体 / 指标回流确认，告知 notice，弹窗**等待用户真实作答**后提交 | `backflow.py`（`prepare` → `submit` → `status`） | 待回流 → 待审核（`$CF_BACKFLOW_ROOT`） |

用户未作答时保持等待，不得代答、从 QA 补记采纳或用旧轮次结果顶替；`status` 未 `ok` 不得进入 B4。

### B4 · 结构化注释
| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| B4.1 | 三层结构化注释（行内 @INTENT/@RULE/@METRIC + 常量 @CONST + 脚本头 8 标签） | `/sql-comment` | 带注释最终 SQL |
| B4.2 | 零改动校验 | `verify_no_code_change.py` | strict/loose PASS |
| B4 门 | gate b4 | `gate_check.py --stage b4` | PASS/FAIL |

### B5 · 交付汇报
| 步骤 | 动作 | 调用 skill / 脚本 | 产出 |
|---|---|---|---|
| B5.1 | 交付门禁（含 b3 + b4 全部检查、指标确认全部采纳、回流确认完成） | `gate_check.py --stage deliver` | PASS/FAIL |
| B5.2 | 收尾 + 汇报 | `run_record.py finalize` | 交付报告 |

## 4. 决策点与我的建议（decision_points）

| 触发条件 | 我的建议（怎么想/怎么做） | 来源 |
|---|---|---|
| B1b 字段角色分不清维度/指标 | 可加总=指标、不可加总=维度；占比/人均归**派生指标**并标 BR-RELATION，宁进第六章开放问题别硬塞 | 案例 |
| B1c 用户说"某字段另有定义" | 立即追问一句"具体是什么"，一次问清，别留空话进 desc | 案例 QA 追问1 |
| B2 四路召回某一路先出结论 | **逐路即时汇报**，哪一路一出结论就转述，别攒到最后 | 用户偏好 |
| B2 融合置信度低但单路 rerank 高 | 不自动回填，进第二轮澄清，保留 kid/来源，确认状态写「人工确认」 | #19 + 案例 kid62 |
| S4 用户要一次看全部 SQL | 拒绝：分段确认不可跳过，一次只展示一段、确认后先落段文件，全确认完才合并 | #3 |
| B2→B3 / B3→B4 / B4→B5 前 gate 失败 | 修到 PASS 再继续，禁止静默绕过/伪造；认为 gate 有误则**显式向用户提出**，不删校验 | #18 |
| 生成/改动 SQL 后 | 必须走 `/sql-comment` 标准模式（禁手写伪造注释、禁「待补充」占位冒充），未完成不得报"完成" | 注释硬门 |
| 交付后 | 直接结束本轮，不自动 commit/push | #12 |

> 待补充：<用户口述的主流程独有启发式>

## 5. 交付契约（output_contract）

- `-desc.md`（零至七章，每个取数口径字段带「口径来源 + 确认状态」两行，可溯源）
- `QA.md`（两轮 + 追问有界）
- `naming-decisions.json`（表名 + 字段英文名）
- `recall/*.json`（四路证据可溯源）
- `schema/<表>.md`（本地 schema 库，缺失补录）
- `segments/seg_*.sql` + `result/<项目名>.sql`（过 sqlglot + 时间占位符 + 表字段校验）
- 带三层结构化注释的最终 SQL（`@SCRIPT/@CONST/@INTENT/@RULE/@METRIC` 齐）
- `metric-confirm/` 指标确认轮次（全部 `adopted=是`）与 `backflow-confirm/` 回流确认记录（已提交或无候选）

## 6. 门禁与红线

- **门禁**：`gate_check.py --stage b2 / b3 / b4 / deliver` 全 PASS 才能进下一阶段；B3.6 / B3.7 的 `status` 未 ok 不得进入 B4（检查项以 `gates.md` 为准）。变更项目（存在 `change-manifest.md`）的 b3 / b4 / deliver 自动走变更模式，`--stage change` 仍只做补充门，不替代任何一道门。
- **复用边界**：只调 `/build-sql`、`/sql-comment`、`/desc-enhance`、`/sql-multi-recall` 等 skill，**不重写**其逻辑（#1/#15/#16/#18）。
- **红线（部分摘要；编号与全文以 `invariants.md` 为准，此处不复制）**：
  1. 不复制子 Skill 逻辑（#1）　2. 参数只问一次（#2）　3. 分段确认不可跳过（#3）　4. QA 两阶段有界（#4）
  5. 产物集中到项目目录（#5）　6. 不使用 complete-prd（#6）　7. build-sql 三输入、冲突以 QA 为准（#7）
  14. 口径不编造（#14）　17. sqlglot 校验不可跳过（#17）　18. 交付门禁不可跳过（#18）
  19. 技术口径必须可溯源（#19）　20. 口径写类 skill 仅限 wealth 内调用（#20）
  （完整硬约束见 `plugins/pstack/skills/poteto-mode/references/invariants.md`）

## 附 · 本管线之外（不经过 B0→B5 的独立只读能力）

以下能力**不是**本剧本的功能路由：用户直接点名时按各自 SKILL.md 执行，不建项目目录、不跑门禁、不进入 B0→B5，只读、不顺手回灌口径库/术语库（#20）：

| 能力 | 说明 |
|---|---|
| `/caliber-kb` query | 找业务/技术口径、口径详情、版本 Diff |
| `/sql-multi-recall` | 多路口径召回（四路交叉验证） |
| `/knowledge-recall` | 零售数据知识库（明确点名时） |
| `/sql-verify` | 验数方案 |
| `/table-type-autocheck` | 表型体检 |
| `/datawarehouse-modeling` | 数仓建模 |
| `/sql-to-mapping-grow` | 建设态 MAPPING / 元数据增强 |
| `/sql-eval-case-gen` | SQL 评测用例生成 |
| `/doris-sql-exec` / `/spark-sql-exec` | 执行 SQL |
