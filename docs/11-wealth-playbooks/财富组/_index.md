# new-playbooks · 数据开发剧本索引

> 仅当本轮 DataStack 显式设置 `wealth` 模式才可使用本目录。以下意图匹配只在该域内进行。
> 本目录是《数据开发 Playbook 体系方案》的验证批次，含开发、分析和人工验收剧本。
> 模板：[../playbook-template.md](../templates/playbook-template.md)（v2）　|　启发式：[../决策点建议库.md](../templates/决策点建议库.md)　|　方案：[../数据开发Playbook体系方案.md](../templates/数据开发Playbook体系方案.md)
> 与 `../playbooks/` 的关系：`playbooks/` 当前实际有 6 个文件（历史验收称谓不代替本轮核验），本目录跑通真实场景后再合并，不直接覆盖。

---

## 一、剧本索引

| ID | 名称 | 角色 | 触发意图（一句话） | 调用 | 优先级 | 状态 |
|---|---|---|---|---|---|---|
| [PB-REVIEW](pb-review.md) | 财富人工验收 | review | 明确要求验收已交付的财富需求 | sql-review | P0 | 人工触发，独立于开发 |
| `PB-REQ-NEW` | 从 0 到 1 开发 | entry | 新建一张表，之前没有 | FEASIBILITY → DEV-SQL → QA-VERIFY → QA-TYPE | P0 | 已接入 wealth（B0→B5） |
| `PB-REQ-CHANGE` | 已有表变更 | entry | 表已经有了，要加/改/重构 | IMPACT → DEV-SQL → QA-BASELINE / QA-VERIFY → QA-TYPE | P0 | 已接入 wealth（变更点确认 + 变更门） |
| `PB-REQ-FEASIBILITY` | 需求可行性评估 | sub | 这个需求能不能做、有没有现成的 | QA-PROBE | P0 | draft |
| `PB-REQ-IMPACT` | 变更影响面评估 | sub | 改这个字段会影响谁 | — | P0 | draft |
| `PB-DEV-SQL` | 只生成加工 SQL | sub | 口径已经定了，只要代码 | — | P0 | draft |
| `PB-QA-VERIFY` | 验数方案 | sub | 这数对不对、怎么验 | QA-PROBE | P0 | draft |
| `PB-QA-TYPE` | 表型自洽体检 | sub | 这张表符合拉链/增量/快照的规矩吗 | QA-PROBE | P0 | draft |
| `PB-QA-BASELINE` | 新旧口径对账 | sub | 改完和老的差多少 | — | P1 | draft |
| `PB-QA-PROBE` | 数据探查 | sub（最底层） | 先看看这张表长什么样 | — | P1 | draft |
| `PB-ANA-FUNNEL` | 漏斗分析 | entry | 转化、层层流失 | ANA-METRIC-LIST → QA-VERIFY | P0 | draft |
| `PB-ANA-METRIC-LIST` | 指标罗列 | entry | 这个域有哪些指标 | — | P0 | draft |
| `PB-ANA-ATTRIB` | 归因分析 | entry | 为什么涨了/跌了 | ANA-METRIC-LIST → QA-PROBE | P1 | draft |

**角色说明**：`entry` = 用户一句话直接进入；`sub` = 既被 entry 调用，也可单独触发（用户只要这一段）。

---

## 二、输入成熟度判别表（路由唯一性的依据）

按「是否已有目标表 × 口径是否已定 × 改动范围」判定，**不靠关键词匹配**。

| 用户说的话 | 已有目标表 | 口径已定 | 改动范围 | 命中剧本 |
|---|---|---|---|---|
| 新建一张表 / 从零开发 | ❌ | ❌ | 整表 | `PB-REQ-NEW` |
| 这个需求能不能做 / 有没有现成的 | ❌ | ❌ | — | `PB-REQ-FEASIBILITY` |
| 加个字段 | ✅ | 新字段口径明确 | 局部（字段集合 +1） | `PB-REQ-CHANGE` / `add_field` |
| 这个指标口径改一下 | ✅ | 字段集合不变、逻辑变 | 局部（字段逻辑） | `PB-REQ-CHANGE` / `redefine` |
| 改粒度 / 加维度列 / 换主键分区 | ✅ | — | 结构 | `PB-REQ-CHANGE` / `change_grain`（高风险） |
| 改这个字段会影响谁 | ✅ | — | — | `PB-REQ-IMPACT` |
| 口径定了，写 SQL | ✅ | ✅ | — | `PB-DEV-SQL` |
| 验一下 / 怎么验 | ✅ | ✅ | — | `PB-QA-VERIFY` |
| 体检这张表 | ✅ | — | — | `PB-QA-TYPE` |
| 新旧对一下 | ✅ | — | — | `PB-QA-BASELINE` |
| 先看看这张表 | ✅ | — | — | `PB-QA-PROBE` |
| 漏斗 / 转化 | — | — | — | `PB-ANA-FUNNEL` |
| 有哪些指标 | — | — | — | `PB-ANA-METRIC-LIST` |
| 为什么涨 / 跌 | — | — | — | `PB-ANA-ATTRIB` |

**判不准时的两条规矩**：① 优先选"产出更小"的 sub 剧本（可随时升级到 entry）；② 仍判不准走一次缺参询问，不硬猜。

---

## 三、调用图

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
PB-ANA-METRIC-LIST   叶子
PB-QA-PROBE          最底层
```

**依赖方向**：entry → sub，sub 不得反向调用 entry，禁止成环。

---

## 四、新增一条剧本的步骤

1. 复制 [../playbook-template.md](../templates/playbook-template.md) 到 `pb-<域>-<任务>.md`；
2. 头部填 `role / invoked_by / calls / version / owner / 成熟度`；
3. 先写 §0 触发意图与 §1 场景判定，**在本文件第二节判别表里登记一行**（否则不算完成）；
4. §3 里引用的 skill / 脚本必须在 `plugins/pstack/skills/`、`.claude/skills/`、`plugins/pstack/skills/poteto-mode/scripts/` 中真实存在；
5. §4 的通用决策点一律写「见建议库 G-x」，不重复正文。

## 五、统一知识引用

12条业务剧本及1条wealth导航均遵守[知识引用契约](../templates/知识引用契约.md)。路由已接入、draft、validated与production分别记录，不据页面展示或机器核对自动升级成熟度。

### 三项共用能力（各剧本只引用，不复刻规则正文）

| 能力 | 事实源 | 产物 | 用在哪 |
|---|---|---|---|
| **正式本体槽位分解** | `plugins/pstack/skills/poteto-mode/references/stages/b1-desc.md` | desc 的「语义框架」「槽位来源」「缺失槽位」 | B1b（B1c 第一轮澄清的必答来源之一） |
| **维度感知召回** | `plugins/pstack/skills/poteto-mode/references/auxiliary/sql-multi-recall.md` 与 `stages/b2-recall.md` | `recall/*.json` 的 `dimensions`/`dim_pending`/`dim_gaps` | B2（B2 第二轮澄清的确认单） |
| **知识引用契约** | `../知识引用契约.md` | `.pipeline/knowledge-lock.json`、`knowledge-contract.json` | 全流程各阶段 |

**边界**：槽位与维度只解释「字段是什么、维度从哪来」，不决定口径、不生成 SQL、不授予执行。
本体未覆盖的部分按缺口暴露给用户，不由平台补义。
