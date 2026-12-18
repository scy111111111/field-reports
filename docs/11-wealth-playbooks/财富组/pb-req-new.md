# PB-REQ-NEW · 从 0 到 1 开发（新建表）

> 场景类型：需求　|　稳定 ID：`PB-REQ-NEW`　|　角色：**entry**　|　version：0.1.0　|　owner：待指定　|　成熟度：draft
> 调用：`PB-REQ-FEASIBILITY` → `PB-DEV-SQL` → `PB-QA-VERIFY` → `PB-QA-TYPE`　|　被调用：—
> 复用：现有 B0→B5 全管线（本剧本 = 管线的剧本化表达，照搬不重写）　|　Golden Run：`本体语义优化/案例-积存金累计交易需求/`

## 0. 触发意图（trigger_intents）

- 新建一张表、从零开发、全新取数、新建宽表/汇总表/明细表
- 给出一串字段清单或 PRD，要产出**一张此前不存在的表**（含 SQL + 注释）
- 负面（不属本条，转对应剧本）：
  - 表已经存在，只是加字段/改口径/改粒度 → `PB-REQ-CHANGE`（已有表变更）
  - 只要报告或分析 SQL、不落表 → `PB-ANA-*`
  - 需求还没定做不做 → 先走 `PB-REQ-FEASIBILITY`

## 1. 场景判定（与兄弟场景的关键判别）

- **用户措辞指向"新建"还是"改已有表"？** 新建 → 本剧本；改已有表 → 转 `PB-REQ-CHANGE`（wealth 场景分流，见 `wealth.md`）。
- **要不要产出可落库的表？** 要 → 需求场景；只要结论/分析 SQL → `PB-ANA-*`。
- **需求是否已明确到"要哪张表、哪些字段"？** 只到"想看看能不能做" → 先 `PB-REQ-FEASIBILITY`。
- 判不准：在 B0 参数询问时一并确认输出表形态，不硬猜。

## 2. 前置参数（required / optional + 缺参策略）

| 参数 | 必填 | 说明 | 缺参处理 | 幂等/可重跑 |
|---|---|---|---|---|
| 需求原话 / PRD 来源 | 是 | 自然语言、JoySpace 文档、表格链接、本地文件 | ask_user（一次） | — |
| 项目名 | 否 | 未给可派生 | default | — |
| script-id | 否 | 可空 | default 空 | — |
| 输出路径 | 否 | 默认 `<CF_WORK_ROOT>/<项目名>/` | default | 目录不存在或为空时直接使用；已有产物（desc / QA / recall / 段文件 / 最终 SQL / 确认记录）时按 `stages/b0-params.md`：续跑只复用同一运行的有效确认，从头重跑分配独立运行目录、保留原目录与证据，旧 SQL / 指标采纳不自动继承；用户明确要求清空原目录的除外 |
| 是否替代既有表/逻辑 | 否 | 有替代关系才需要做影响面 | default 否；是 → 加跑 `PB-REQ-IMPACT` | — |

缺参：仍缺项合并成**一次**询问；答不全不追问，说明缺口并结束本轮（建议库 G-4 / `invariants.md` #2）。

## 知识引用与采用边界

遵守[统一知识引用契约](../templates/知识引用契约.md)，不复制运行时语义逻辑。B1生成器与B2五路召回传同一个知识锁的正式包路径；B1、B2收口后分别collect，B2待问项未解决不得采用。概念命中不等于指标可计算。

## 3. 步骤（steps）

| 步骤 | 动作 | 调用 skill / 脚本 | 产出 | 备注 |
|---|---|---|---|---|
| B0 入口 | 判定 high → 场景分流（只读措辞；明确改已有表 → 转 `PB-REQ-CHANGE`，不进入本剧本） | `wealth_trigger.py`、`wealth.md` | 分流结论 | 事实源 `wealth.md` |
| B0 | 必填一次整批收集 → b0门禁 → 建项目目录 | `run_record.py init --b0-state` | 项目目录、参数清单 | 已有产物的从头重跑用独立运行目录，不覆盖、不混用原目录 |
| B0' | 需求尚不清楚时，先判能否复用现成资产 | **`PB-REQ-FEASIBILITY`** | 可行性结论 | 可选，需求明确可跳过 |
| B1a | 输入分流：文档/表格拉本地，自然语言直接进 | `/joyspace-to-md` 或 `/sheets-to-description-md` | `-prd-N.md` / `-sheet-N.md` | — |
| B1b | desc 收口：合成唯一 `-desc.md` + 黑话匹配 + **正式本体槽位分解**（语义框架行、槽位来源、缺失槽位） | `/prd-to-description-md`、`/desc-enhance`、`term-kb` | `-desc.md`（含「语义框架」「槽位来源」「缺失槽位」三行） | 事实源 `plugins/pstack/skills/poteto-mode/references/stages/b1-desc.md` |
| B1c | 第一轮澄清（字段/单位/分母/关系，一次弹窗+≤2 追问） | AskUserQuestion | `QA.md` 第一轮 | 建议库 G-6 |
| B1d | 输出表 + 字段命名标准化 | `/field-naming-standardize-with-search` | `naming-decisions.json` | 建议库 G-13 |
| B2 | 本体前置＋原四路主链＋概念绑定 L5（默认）+ **维度感知召回**（维度约束、缺维待确认）+ 第二轮澄清 | `/sql-multi-recall`、`/caliber-kb`、`/metric-recall`、`/schema-recall`、`term-kb` | `recall/*.json`（含 `dimensions`/`dim_pending`）、`QA.md` 第二轮 | 事实源 `plugins/pstack/skills/poteto-mode/references/stages/b2-recall.md` 与 `references/auxiliary/sql-multi-recall.md`；建议库 G-1、G-7 |
| B2 门 | gate b2 | `gate_check.py --stage b2` | PASS/FAIL | 失败禁止静默绕过 |
| B3 | 分段规划与生成 SQL（全部段整体展示一次、真实确认后由受控脚本落盘合并）+ B3.5 sqlglot | **`PB-DEV-SQL`** | `segments/seg_*.sql`、`result/*.sql` | 不复制其正文 |
| B3 门 | gate b3 | `gate_check.py --stage b3` | PASS/FAIL | — |
| B3.6 | 指标确认：逐个指标弹窗，**真实等待**用户采纳，全部 `adopted=是` 才继续 | `metric_confirm.py` | `metric-confirm/` | 事实源 `stages/b3-build.md`；不得代答或从 QA 补记 |
| B3.7 | 本体 / 指标回流确认，**真实等待**用户作答后提交 | `backflow.py` | 待回流 → 待审核 | 同上；`status` 未 ok 不进 B4 |
| B4 | 三层结构化注释 | `/sql-comment`（经 `PB-DEV-SQL`） | 带注释最终 SQL | — |
| B4 门 | gate b4 | `gate_check.py --stage b4` | PASS/FAIL | — |
| B5a | 验数方案与结论 | **`PB-QA-VERIFY`** | 验数报告 | 新增，交付前必做 |
| B5b | 交付前表型体检 | **`PB-QA-TYPE`** | 体检报告 | 新增，交付前必做 |
| B5c | 交付汇报 + 离线验收报告 + 收尾 | `gate_check.py --stage deliver`、`sql-delivery-report/scripts/build_report.py`、`run_record.py finalize` | 交付报告、`<项目名>-验收报告.html` | 建议库 G-10 |

## 4. 决策点与我的建议（decision_points）

| 触发条件 | 我的建议（怎么想/怎么做） | 来源 |
|---|---|---|
| 字段角色分不清维度/指标 | 先按"可加总=指标、不可加总=维度"粗分；占比/人均归为**派生指标**并标 BR-RELATION，宁可进开放问题也别硬塞 | 案例（占比→分母、人均→派生） |
| 本体槽位缺失（product/process/measure 或 product/entity） | 标 `缺失槽位` 进第一轮澄清，**不猜也不改原名**；本体未命中≠业务必答，只问会改变本次结果的那一项 | `stages/b1-desc.md` 槽位契约 |
| 维度缺失或域冲突 | 缺维候选不删，只标 `dim_pending`；只有多域可选且 PRD/QA 未定、必需维零来源、映射一对多这三类才进第二轮 | `auxiliary/sql-multi-recall.md` 维度感知召回 |
| 用户说"某字段另有定义" | 立即追问"具体是什么"，一次问清，别让空话进 desc | 案例 QA 追问 1 |
| 四路召回某一路先出结论 | 逐路即时汇报，别攒到最后 | 建议库 G-1 |
| 融合置信度低（<0.55）但单路 rerank 高 | 不自动回填，进第二轮澄清，保留 kid，确认状态写「人工确认」 | 建议库 G-7 / G-8 |
| 用户要一次性看全部 SQL | 拒绝，分段确认不可跳过 | 建议库 G-5 |
| gate 失败 | 修到 PASS 再继续；认为 gate 有误则显式提出，不删校验 | 建议库 G-7 |
| 新表与既有表存在替代关系 | 先跑一次 `PB-REQ-IMPACT` 看下游，再决定是否同名替换或新建 | 建议库 G-15 |
| 交付后 | 直接结束本轮，不自动 commit/push | 建议库 G-10 |

## 5. 交付契约（output_contract）

- `-desc.md`（零至七章，每个取数口径字段带「口径来源 + 确认状态」两行）
- `QA.md`（两轮 + 追问有界）
- `naming-decisions.json`（表名 + 字段英文名）
- `recall/*.json`（四路证据可溯源，带 kid / 版本）
- `segments/seg_*.sql` + `result/<项目名>.sql`（过 sqlglot + 时间占位符 + 表字段校验）
- 带三层结构化注释的最终 SQL（`@SCRIPT/@CONST/@INTENT/@RULE/@METRIC` 齐）
- 验数报告 + 表型体检报告
- `<项目名>-验收报告.html`（离线单文件：上线内容 / 字段依据链 / 性能）

**验收标准**：上述产出齐备；SQL 在目标引擎可执行且返回非空；每个口径字段都能追到来源。

## 6. 门禁与红线

- 门禁：`gate_check.py --stage b2/b3/b4/deliver` 全 PASS 才进下一阶段。
- 复用边界：只调 `/build-sql`、`/sql-comment`、`/desc-enhance`、`/sql-multi-recall` 等；**不重写**其逻辑（建议库 G-19）。
- 红线：不编造口径（G-7）、技术口径必须可溯源（G-8）、只读不顺手回灌（G-9）。
- **回滚路径**：本剧本产出为新文件，失败时删除本轮生成的项目目录即可，不影响存量表。

## 7. 评测用例（evals）

| 类型 | 输入 | 期望 |
|---|---|---|
| 典型 | 11 字段积存金累计交易需求（Golden Run） | 命中本条；产出 11 字段表 + 验数 + 体检；gate 全 PASS |
| 边界 | 需求只写到"想统计黄金频道的曝光转化" | 先走 FEASIBILITY 给出复用/新建结论，再回本条；不直接生成全表 |
| 反例 | "给交易表加个成交金额字段" | **不得**命中本条；wealth 场景分流转 `PB-REQ-CHANGE/add_field` |

## 8. 生命周期

| 项 | 值 |
|---|---|
| owner | 待指定 |
| version | 0.1.0 |
| 成熟度 | draft（文档已写，未跑真实验证） |
| 最近验证 | — |
| 升级条件 | 跑通 2 个真实需求且无重大返工 → validated；接入分类器 + 有评测集 → production |
