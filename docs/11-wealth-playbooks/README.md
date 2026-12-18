# 财富组 Playbook 剧本库 · 归档

> 来源：`~/gstack/DataStack-release/plugins/pstack/skills/poteto-mode/playbooks/财富组/`（branch `release`，commit `9e2e9ba`）
> 归档：2026-12-17｜文件：15 个 md，共 1419 行（原文逐字复制，未删改）
> **内容分级**：方法论（剧本结构、路由判别、门禁规则），不含密钥 / 真实库表 / 真实 ERP；已确认可按公开资料处理（2026-12-17）。

## 一、这是什么

这是 wealth 模式下**"一句话 → 命中哪条剧本 → 走哪条链路"** 的路由层，不是代码。

它的核心主张在 `_index.md` 里有一句很硬的话：

> **按「是否已有目标表 × 口径是否已定 × 改动范围」判定，不靠关键词匹配。**

这是和我们之前所有材料的最大区别：我们的路由靠"意图识别"，它靠**三个可判定的事实状态**。事实能问清，意图只能猜。

## 二、15 个剧本

| ID | 名称 | 角色 | 一句话触发 | 优先级 | 状态 |
|---|---|---|---|---|---|
| `PB-REVIEW` | 财富人工验收 | review | 明确要求验收已交付的财富需求 | P0 | 人工触发，独立于开发 |
| `PB-REQ-NEW` | 从 0 到 1 开发 | entry | 新建一张表，之前没有 | P0 | 已接入 wealth（B0→B5） |
| `PB-REQ-CHANGE` | 已有表变更 | entry | 表已经有了，要加/改/重构 | P0 | 已接入 wealth |
| `PB-REQ-FEASIBILITY` | 需求可行性评估 | sub | 这个需求能不能做、有没有现成的 | P0 | draft |
| `PB-REQ-IMPACT` | 变更影响面评估 | sub | 改这个字段会影响谁 | P0 | draft |
| `PB-DEV-SQL` | 只生成加工 SQL | sub | 口径已定，只要代码 | P0 | draft |
| `PB-QA-VERIFY` | 验数方案 | sub | 这数对不对、怎么验 | P0 | draft |
| `PB-QA-TYPE` | 表型自洽体检 | sub | 符合拉链/增量/快照的规矩吗 | P0 | draft |
| `PB-QA-BASELINE` | 新旧口径对账 | sub | 改完和老的差多少 | P1 | draft |
| `PB-QA-PROBE` | 数据探查 | sub（最底层） | 先看看这张表长什么样 | P1 | draft |
| `PB-ANA-FUNNEL` | 漏斗分析 | entry | 转化、层层流失 | P0 | draft |
| `PB-ANA-METRIC-LIST` | 指标罗列 | entry | 这个域有哪些指标 | P0 | draft |
| `PB-ANA-ATTRIB` | 归因分析 | entry | 为什么涨了/跌了 | P1 | draft |
| `PB-WEALTH-B0-B5` | wealth 主流程导航 | 底本 | 其余剧本的"底本" | — | draft |

**角色定义**：`entry` = 用户一句话直接进入；`sub` = 既被 entry 调用，也可单独触发（用户只要这一段）。

## 三、路由判别表（这张表是整套设计的核心）

| 用户说的话 | 已有目标表 | 口径已定 | 改动范围 | 命中剧本 |
|---|---|---|---|---|
| 新建一张表 / 从零开发 | ❌ | ❌ | 整表 | `PB-REQ-NEW` |
| 这个需求能不能做 | ❌ | ❌ | — | `PB-REQ-FEASIBILITY` |
| 加个字段 | ✅ | 新字段口径明确 | 局部（+1 字段） | `PB-REQ-CHANGE` / `add_field` |
| 这个指标口径改一下 | ✅ | 字段集合不变、逻辑变 | 局部（字段逻辑） | `PB-REQ-CHANGE` / `redefine` |
| 改粒度 / 加维度列 / 换主键分区 | ✅ | — | 结构 | `PB-REQ-CHANGE` / `change_grain`（**高风险**） |
| 改这个字段会影响谁 | ✅ | — | — | `PB-REQ-IMPACT` |
| 口径定了，写 SQL | ✅ | ✅ | — | `PB-DEV-SQL` |
| 验一下 / 怎么验 | ✅ | ✅ | — | `PB-QA-VERIFY` |
| 体检这张表 | ✅ | — | — | `PB-QA-TYPE` |
| 新旧对一下 | ✅ | — | — | `PB-QA-BASELINE` |
| 先看看这张表 | ✅ | — | — | `PB-QA-PROBE` |
| 漏斗 / 转化 | — | — | — | `PB-ANA-FUNNEL` |
| 有哪些指标 | — | — | — | `PB-ANA-METRIC-LIST` |
| 为什么涨 / 跌 | — | — | — | `PB-ANA-ATTRIB` |

**判不准时的两条规矩**：① 优先选"产出更小"的 sub 剧本（可随时升级到 entry）；② 仍判不准就做一次缺参询问，**不硬猜**。

## 四、调用图

```
PB-REQ-NEW ──┬─→ PB-REQ-FEASIBILITY ─→ PB-QA-PROBE
             ├─→ PB-DEV-SQL
             ├─→ PB-QA-VERIFY ─→ PB-QA-PROBE
             └─→ PB-QA-TYPE ─→ PB-QA-PROBE

PB-REQ-CHANGE ─┬─ add_field    ─→ PB-DEV-SQL ─→ PB-QA-VERIFY
  (3 variants) ├─ redefine     ─→ PB-DEV-SQL ─→ PB-QA-BASELINE ─→ PB-QA-VERIFY
               └─ change_grain ─→ PB-DEV-SQL ─→ PB-QA-BASELINE ─→ PB-QA-VERIFY
                       └─ 共同前置：PB-REQ-IMPACT；共同收尾：PB-QA-TYPE

PB-ANA-FUNNEL ─┬─→ PB-ANA-METRIC-LIST
               └─→ PB-QA-VERIFY
PB-ANA-ATTRIB ─┬─→ PB-ANA-METRIC-LIST
               └─→ PB-QA-PROBE
```

**依赖方向**：entry → sub；**sub 不得反向调用 entry，禁止成环**。

## 五、wealth 主流程 B0→B5（`pb-wealth-b0-b5.md`）

| 阶段 | 干什么 | 关键门禁 / 产物 |
|---|---|---|
| **B0** | 场景分流（只读措辞）+ 参数一次整批收集 | `wealth_trigger.py` 判 high；`xingyun_id` 必填；`gate_check --stage b0` |
| **B1** | 需求拆解：拉文档 → 合成 `-desc.md` → 第一轮澄清 → 字段命名标准化 | `-desc.md`（零至七章）、`QA.md` 第一轮、`naming-decisions.json` |
| **B2** | 口径召回：**本体前置 + 原四路主链 + 概念绑定 L5** | `recall/*.json`、第二轮 `QA.md`、`gate b2` |
| **B3** | 生成 SQL：解析 db.table → 读 schema → 分段生成（**一次只展示一段，不可跳过确认**）→ 合并 → 出厂自检 | `segments/seg_*.sql`、`result/<项目>.sql`、sqlglot 校验 |
| **B3.6/3.7** | **指标确认 + 回流确认（硬门控，真实等待）** | 未作答就等待，**不得代答、不得用旧轮次顶替**；`status` 未 ok 不进 B4 |
| **B4** | 三层结构化注释（`@SCRIPT/@CONST/@INTENT/@RULE/@METRIC`）+ 零改动校验 | `verify_no_code_change.py` |
| **B5** | 交付门禁 + 收尾汇报 | `gate_check --stage deliver`、`run_record.py finalize` |

### B2 的五路召回（值得单独记）

| 路 | 召什么 | 工具 |
|---|---|---|
| L1 | 指标元数据 | `measure_recall.py` |
| L2 | 看板血缘 | `lineage_spec_recall.py` |
| L3 | 口径知识库 | `asset_search.py` |
| L4 | 表 DDL | `asset_recall_request.py` |
| **L5** | **概念绑定**（无获批指标/绑定时记覆盖缺口） | `sql-multi-recall` + `term-kb` |

> L5 就是我们的本体接进来的口子：**本体没覆盖的部分按缺口暴露给用户，不由平台补义。**

## 六、几条可以直接用的硬规矩

从 15 个剧本里挑出的、我认为最该抄的：

1. **参数只问一次**（#2）——必填缺项合并成一次询问，答不全不追问。
2. **分段确认不可跳过**（#3）——用户要看全部 SQL 也拒绝，一次只展示一段。
3. **口径不编造**（#14）/ **技术口径必须可溯源**（#19）——每条口径字段带"来源 + 确认状态"两行。
4. **门禁失败必须修到 PASS**，认为门禁有误要**显式向用户提出，不删校验**（#18）。
5. **指标确认与回流确认要真实等待**——用户没答就等，不代答、不补记。
6. **交付后直接结束本轮，不自动 commit/push**（#12）。
7. **不复制子 Skill 逻辑**（#1）——只调用，不重写。

## 七、文件清单与相对链接说明

```
11-wealth-playbooks/
├── README.md                     ← 本文件
├── playbook-template.md          ← 剧本模板（源仓库在 templates/ 下，_index 引用为 ../，故根目录放一份修掉断链）
├── 知识引用契约.md                ← 统一知识引用契约（12 条业务剧本 + wealth 导航共同遵守）
├── templates/playbook-template.md
└── 财富组/
    ├── _index.md                 ← 剧本索引 + 路由判别表 + 调用图
    ├── pb-wealth-b0-b5.md        ← 主流程导航（其余剧本的底本）
    ├── pb-review.md
    ├── pb-req-new.md  / pb-req-change.md / pb-req-feasibility.md / pb-req-impact.md
    ├── pb-dev-sql.md
    ├── pb-qa-baseline.md / pb-qa-probe.md / pb-qa-type.md / pb-qa-verify.md
    └── pb-ana-attrib.md / pb-ana-funnel.md / pb-ana-metric-list.md
```

**已知断链（源仓库里就断，不是归档造成的）**：

- `_index.md` 引用的 `../决策点建议库.md`、`../数据开发Playbook体系方案.md` 在源目录**不存在**
- 剧本正文引用的 `plugins/pstack/skills/...` 下脚本（`gate_check.py`、`wealth_trigger.py`、`run_record.py` 等）属 DataStack 源码，未在本归档内

## 八、与其他文件夹的关系

| 层 | 文件夹 | 和本归档的关系 |
|---|---|---|
| 执行剧本 | **本目录** | 一句话 → 命中哪条剧本 → 走哪条链路 |
| 工具与手册 | [`07-datastack/`](../07-datastack/README.md) | 剧本里调用的 skill / 脚本出处，B0-B5 的用户侧说明 |
| 语义与指标 | [`08-logical-dw/`](../08-logical-dw/README.md) | B2 召回的口径与指标来源 |
| 本体 | [`06-ontology/`](../06-ontology/ontology-howto.md) | B2-L5 概念绑定的上游 |

**一句话**：本体管"是什么"，指标管"怎么算"，**这里管"走哪条路"**。

## 九、其他组（当前为空）

源目录同级还有 5 个组：`保险组`、`支付和市场组`、`数据基建组`、`标签组`、`消金组`。

**本次核查（2026-12-17）：5 个目录均只有 `.gitkeep`，无任何剧本文件。** 即财富组是唯一已落内容的组，其余为占位。

含义：

- 剧本体系目前是**单组试点**，还没进入多组复制阶段；
- 但复制成本已经很低——模板（`templates/playbook-template.md`）、路由判别表、调用图、知识引用契约都已就绪；
- 后续新建组只需要三步：复制模板 → 填 §0/§1 → **在 `_index.md` 第二节判别表里登记一行**（不登记不算完成）。
