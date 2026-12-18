# 财富组剧本（原文目录）

原文逐字复制自 `DataStack-release/plugins/pstack/skills/poteto-mode/playbooks/财富组/`（commit `9e2e9ba`）。

**先看导读**：[`../README.md`](../README.md)（15 个剧本清单、路由判别表、B0→B5 主流程摘要）

**目录内文件**

| 文件 | 作用 |
|---|---|
| [`_index.md`](_index.md) | 剧本索引 + 路由判别表 + 调用图 + 新增剧本步骤 |
| [`pb-wealth-b0-b5.md`](pb-wealth-b0-b5.md) | wealth 主流程导航，其余剧本的"底本" |
| [`pb-review.md`](pb-review.md) | 人工验收（review 角色，独立于开发） |
| [`pb-req-new.md`](pb-req-new.md) | 从 0 到 1 开发 |
| [`pb-req-change.md`](pb-req-change.md) | 已有表变更（add_field / redefine / change_grain） |
| [`pb-req-feasibility.md`](pb-req-feasibility.md) | 需求可行性评估 |
| [`pb-req-impact.md`](pb-req-impact.md) | 变更影响面评估 |
| [`pb-dev-sql.md`](pb-dev-sql.md) | 只生成加工 SQL |
| [`pb-qa-verify.md`](pb-qa-verify.md) | 验数方案 |
| [`pb-qa-type.md`](pb-qa-type.md) | 表型自洽体检 |
| [`pb-qa-baseline.md`](pb-qa-baseline.md) | 新旧口径对账 |
| [`pb-qa-probe.md`](pb-qa-probe.md) | 数据探查（最底层 sub） |
| [`pb-ana-funnel.md`](pb-ana-funnel.md) | 漏斗分析 |
| [`pb-ana-metric-list.md`](pb-ana-metric-list.md) | 指标罗列 |
| [`pb-ana-attrib.md`](pb-ana-attrib.md) | 归因分析 |

> 原文中的相对链接（`../templates/...`、`../知识引用契约.md`、`plugins/pstack/skills/...`）已按源目录结构尽力保留；指向 DataStack 源码脚本的链接不在本归档内。
