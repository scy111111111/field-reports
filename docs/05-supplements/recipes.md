# 配方：六个能直接跑的做法

> 每条都标注**验证状态**：✅ = 本仓库内已实测出结果；⚠️ = 结构已给全，需在你的环境跑通。
> 环境：Python 3.11 + sqlglot 30.38.0（`pip3 install --target ./.pylibs sqlglot`，`PYTHONPATH=./.pylibs`）

---

## R1 改表校验：结构不变项 + 最小 diff ✅

**解决什么**：`PB-REQ-CHANGE` 的硬约束——U 表结构不变、字段顺序不变、新增列只追加末尾、原过滤条件不被覆盖。人工 review 靠眼睛，这里变成退出码。

**怎么跑**：

```bash
pip3 install --target ./.pylibs sqlglot
PYTHONPATH=./.pylibs python3 docs/05-supplements/tools/sql_guard.py \
  --baseline docs/05-supplements/tools/samples/baseline.sql \
  --candidate docs/05-supplements/tools/samples/candidate_ok.sql
echo "exit=$?"
```

**实测输出（合规改表：末尾追加 `bank_code`）**：

```
[列] baseline=4 candidate=5
[追加列] ['bank_code']
[删除列] 无
[丢失过滤] 无
[变更项 0]
RESULT: PASS
exit=0
```

**实测输出（违规改表：把 `COUNT(DISTINCT)` 改成 `SUM` 且丢了 `b.is_test_account=0`）**：

```
[列] baseline=4 candidate=4
[追加列] 无
[删除列] 无
[丢失过滤] ['a.is_test_account = 0 AND b.is_test_account = 0']
[变更项 3]
  - 列口径被改写：expo_user_cnt（COUNT(DISTINCT a.user_pin) → SUM(a.expo_cnt)）
  - 过滤条件变化：a.is_test_account = 0
  - 过滤条件变化：a.is_test_account = 0 AND b.is_test_account = 0
[FAIL] 原有过滤条件被覆盖/丢失：['a.is_test_account = 0 AND b.is_test_account = 0']
RESULT: FAIL
exit=1
```

**判据**：`RESULT: PASS` 才算过；`变更项` 是给人看的清单，不是抽象距离——它能直接说出来"你改了哪个列的口径、丢了哪个过滤"。

**接进流程**：放在 B3「sqlglot 校验」之后、指标逐项确认之前。`exit=1` 直接回 B3 修段，不回滚已确认内容（生产 loop 续跑原则）。

---

## R2 字段级血缘：从 SQL 直接推 ✅

**解决什么**：影响面判断不能只看"用了哪张表"，要看"哪个字段来自哪里"。`sqlglot.lineage` 可以在**不连库**的情况下解析列级来源。

**脚本**：

```python
from sqlglot.lineage import lineage

schema = {
    "dwd_gold_channel_expo_1d": {"dt": "string", "user_pin": "string",
                                 "channel_code": "string", "is_test_account": "int"},
    "dwd_gold_pay_1d": {"dt": "string", "user_pin": "string", "pay_amt": "double"},
}

node = lineage("pay_amt", SQL, schema=schema, dialect="hive")   # schema 必传
def walk(n, d=0):
    print("  " * d + f"- {n.name}")
    for c in n.downstream:
        walk(c, d + 1)
walk(node)
```

**实测输出**（截取关键三层）：

```
- pay_amt
  - p.pay_amt
    - dwd_gold_pay_1d.pay_amt
```

**要点（踩过的坑）**：
- `lineage()` 的 `schema` 是**必传位置参数**，传 `{}` 也能跑，但解析到物理列时会停在中途（`source=?`）；
- 传了 schema 才能落到 `库.表.字段`，这才是「影响面」需要的最小证据；
- 方言必须显式传（`dialect="hive"`），否则按默认方言解析容易误判。

**接进流程**：B2 召回阶段产出「候选底表 → 字段」，B3 生成后反向确认「每个输出列来自哪个物理字段」，两向对上才算血缘闭环。

---

## R3 `contract.json` → ODCS 字段映射 ⚠️

**解决什么**：把自造契约换成有共同语言的结构，别人（含外部工具）能校验、能读懂。

| 我们的字段 | ODCS 落点 | 说明 |
|---|---|---|
| `requirement_id` / `requirement_name` | `fundamentals` | 契约身份 |
| `metrics[].definition` / `numerator` / `filters` | `schema` + `authoritative definitions` | 口径原文与权威出处 |
| `dimensions[].enum_source` | `schema`（枚举） | 枚举来源与取值 |
| `acceptance.anchors` / `tolerance` | `data quality` + `service-level agreement` | 对账锚点与容差 |
| `clarifications[]`（业务原话） | `context` | 决策上下文 |
| `confirm_status` / `confirmed_by` | `team` / `roles` | 责任与确认链 |
| `playbook` / `classification` | `custom` | 我们特有的剧本信息 |

**最小契约片段**（只保 6 个必填概念）：

```yaml
apiVersion: v3.2.0
kind: DataContract
id: REQ-2026-XXXX
status: draft
name: 黄金频道页曝光与成交监控

schema:
  - name: dm_gold_channel_page_1d
    properties:
      - name: expo_user_cnt
        logicalType: integer
        description: 黄金频道页曝光用户数（按 user_pin 去重）
        authoritativeDefinitions:
          - url: index_code:gold_channel_page_uv

quality:
  - type: library
    rule: expo_user_cnt >= 0

team:
  - username: owner_erp
    role: owner

customProperties:
  - property: playbook
    value: PB-REQ-NEW
```

**验证方式**：用 ODCS 的 schema 定义做一次校验（JSON Schema / YAML lint 均可）；然后**换一个人只看契约**，问他"分子分母、剔除规则、谁确认的"，答得出就算合格。

---

## R4 本体与指标 → Ossie 语义模型（只读导出）⚠️

**解决什么**：语义主权落地动作——本体自己拥有，但用开放规范表达，换平台读得懂。

**最小导出集**（先做这 5 类，不做双向同步）：

| 导出对象 | 必含字段 |
|---|---|
| 概念 | 稳定 ID（不含平台内部编码）、类型（产品/过程/实体）、中文名、别名 |
| 关系 | 主体、关系类型、客体、约束说明 |
| 规则 | 去重键、剔除条件、聚合方式、时间窗 |
| 指标 | `index_code`、口径原文、维度列表、底表绑定、版本、owner、确认状态 |
| 维度 | 名称、编码体系、枚举来源 |

**流程**：本体库 → 适配器 → Ossie 语义模型文件 → 第二消费端（Cube / dbt / 自研解析）读入 → 同一问题两端对比。

**验收判据**（三条都过才算通）：
1. 导出文件可被消费端加载，无字段丢失；
2. 同一指标两端查询结果一致（同口径同时间窗）；
3. 断开原平台后，消费端仍能回答"这个指标怎么算"。

> 第 3 条是关键：它证明语义定义**真的不在原平台里**。

---

## R5 评测集构造（对齐 BIRD 的语义建模方向）⚠️

**解决什么**：没有固定题集，每次迭代的"准确率"都是自说自话。BIRD 2.0 的方向是"业务上下文理解 + 语义建模"，我们的题面就该往这上面靠。

**三类题，各 5 道（共 15 道起步）**：

| 类型 | 题面特征 | 考什么 | 评分拆分 |
|---|---|---|---|
| **口径题** | 一句含歧义词的需求（如"看下交易 UV"） | 是否能补全语义、绑定唯一 `index_code`、**主动澄清**而不是猜 | 口径 40 / 选表 30 / SQL 可跑 20 / 注释 10 |
| **改表题** | "在 XX 表加一个银行维度" | 是否走基线 + 最小 diff、结构不变项、对账 | 最小 diff 50 / 不变项 30 / 对账 20 |
| **陷阱题** | 埋坑：测试账号、撤单、去重键、跨天迟到数据、同名不同义 | 是否踩坑（**这是最能区分能力的题型**） | 踩坑即 0；全避开得满分 |

**每题的记录字段**：

```yaml
- id: Q03
  type: 陷阱题
  requirement: "银行维度看黄金频道页曝光，去掉测试账号"
  expect:
    metric: 黄金频道页曝光用户数
    index_code: gold_channel_page_uv
    table: dm_gold_channel_page_1d
    traps: [测试账号, 按 user_pin 去重而非设备, 渠道枚举白名单]
  score:
    caliber: 40
    table: 30
    runnable: 20
    comment: 10
  observed: {caliber: 40, table: 30, runnable: 20, comment: 10, total: 100}
  clarify_rounds: 1
```

**回归纪律**：每次改动（语义层/本体/提示词/模型）都跑全量；记 **准确率 + 澄清轮数 + 修改轮数** 三个数，只看准确率会掩盖成本转移。

---

## R6 门禁流水线：四步串起来 ⚠️

**解决什么**：把散落的检查变成一条命令，能进 CI、也能人工一键跑。

```bash
#!/usr/bin/env bash
# gate.sh —— 改表需求提交前必跑；任一步返回非 0 即中断
set -euo pipefail
export PYTHONPATH=./.pylibs
BASE=$1; CAND=$2; CONTRACT=$3

echo "[1/4] SQL 可解析 + 结构不变项 + 最小 diff"
python3 docs/05-supplements/tools/sql_guard.py --baseline "$BASE" --candidate "$CAND"

echo "[2/4] 契约结构校验（ODCS 必填段）"
python3 - "$CONTRACT" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
need = ["id", "name", "schema", "team"]
missing = [k for k in need if k not in d]
assert not missing, f"契约缺少必填段: {missing}"
print("contract OK")
PY

echo "[3/4] 指标口径完整性（每个指标必须有 index_code 或显式缺口）"
python3 - "$CONTRACT" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
bad = [m.get("name") for m in d.get("metrics", []) if not m.get("index_code") and m.get("status") != "缺口"]
assert not bad, f"以下指标既无 index_code 也未标注缺口: {bad}"
print("metrics OK")
PY

echo "[4/4] 数据质量断言（接入 GX Core 后替换此段）"
echo "  TODO: 3 条起步断言 —— 非负 / 枚举白名单 / 行数波动阈值"

echo "GATE PASSED"
```

**为什么是这四步**：分别对应我们四类失败——① 工程失范 ② 契约缺件 ③ 语义歧义 ④ 验收缺失。少一步就有一类问题能溜过去。

**落地顺序建议**：先上第 1 步（成本最低、收益最直接），跑两周有感觉了再加 2、3，最后接 4。

---

## 附：本目录文件清单

| 文件 | 说明 | 状态 |
|---|---|---|
| `tools/sql_guard.py` | 改表校验器（sqlglot 薄封装） | ✅ 已实测 |
| `tools/samples/baseline.sql` | 基线脚本 | ✅ |
| `tools/samples/candidate_ok.sql` | 合规改表（末尾追加列） | ✅ 期望 PASS |
| `tools/samples/candidate_bad.sql` | 违规改表（改口径 + 丢过滤） | ✅ 期望 FAIL |
