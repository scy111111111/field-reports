# 本体包模板使用说明

> 配套文档：[`../05-package-layout.md`](../05-package-layout.md)（每个文件干什么）、[`../04-extraction-rules.md`](../04-extraction-rules.md)（抽什么、怎么抽）
> 校验器：`validate.py`（只依赖 PyYAML）

## 用法（3 步）

```bash
# 1 复制成你自己的包目录
cp -r package-template ~/DataDuo-20261211/xx业务/本体/ontology/<场景名>/

# 2 填 5 个必填文件（其余按需）
#    concepts.yaml / term_facts.yaml / semantic_framework.yaml / bindings.yaml / README.md

# 3 校验，不过不许提交
python3 validate.py --package ~/DataDuo-20261211/xx业务/本体/ontology/<场景名>/
```

退出码 0 = 通过，1 = 有 ERROR。加 `--json` 输出机器可读结果，方便接 CI。

## 最小可用包（第一周只交这 5 个）

| 文件 | 必须 | 说明 |
|---|---|---|
| `README.md` | ✅ | 定位、使用规则、未验数边界 |
| `concepts.yaml` | ✅ | 概念类型骨架 |
| `term_facts.yaml` | ✅ | 具体词条 + 证据 |
| `semantic_framework.yaml` | ✅ | 怎么算 |
| `bindings.yaml` | ✅ | 落到哪张表哪个字段 |
| `table_semantics.yaml` | 后补 | 表卡，字段多了再补 |
| `user_objective_world.yaml` | 后补 | 有页面/动线问题才需要 |
| `business_operating_world.yaml` | 后补 | 有状态/判定/度量问题才需要 |

不要一次写全 11 个文件。**先让 5 个文件跑通校验**，比交一堆空文件有用。

## 两个脚本的分工

| 脚本 | 管什么 | 什么时候跑 |
|---|---|---|
| `validate.py` | **单个包的结构**：必填文件、字段、ID 格式、码值、分层红线、证据、孤儿概念 | 每次改完包，提交前 |
| `cross_check.py` | **包与包之间的一致性**：别名冲突、同名不同义、重复词条、ID 撞车 | 每周/收编前，八个人并行时必跑 |

```bash
# 扫一个根目录下所有包（子目录含 concepts.yaml 即视为包）
python3 cross_check.py --root ~/DataDuo-20261211/xx业务/本体/ontology/

# 只比指定几个包
python3 cross_check.py --packages pkg-a pkg-b
```

退出码：0 = 无 ERROR，1 = 有**别名冲突**（必须人工裁决）。

### 它拦的五类问题

| 代码 | 问题 | 级别 | 建议动作 |
|---|---|---|---|
| **C1** | 同一个叫法指向两个不同规范名 | **ERROR** | 选一个作规范名，其余写成别名；真是两个概念就改叫法 |
| **C2** | 同名但描述不同 | WARN | 确认是同一概念（统一描述）还是两个概念（拆名/加 scope） |
| **C3** | 词条在多个包重复 | WARN | 选一个包作权威（域内认证），其余包引用 |
| **C4** | 不同包用了同一 id | WARN | 收编时会互相覆盖，id 里带上场景前缀 |
| **C5** | 概念没任何词条引用 | WARN | 补词条，或标成 planned |

### 实测（`samples/multi/`）

两个包故意撞车，跑出来是这样：

```
概念 3 ｜ 词条 2 ｜ ERROR 1 ｜ WARN 4
[ERROR] C1-alias_conflict: 同一个叫法指向 2 个不同规范名：
        pkg-a-gold/term-exposure-uv=黄金频道页曝光用户数；
        pkg-b-baitiao/term-exposure-uv=白条中心场曝光用户数
[WARN]  C2-same_name_diff_meaning: 同名但描述不同：
        pkg-a-gold/concept-exposure；pkg-b-baitiao/concept-exposure
[WARN]  C3-duplicate_term: 词条在 2 个包重复
[WARN]  C4-id_collision: 不同包用了同一 id：pkg-a-gold/曝光；pkg-b-baitiao/曝光
[WARN]  C5-orphan_concept: pkg-a-gold 的概念没有任何词条引用：concept-click
结果：FAIL（有别名冲突，必须人工裁决）
```

两个包单独跑 `validate.py` 都是 **PASS**——**这就是为什么要两个脚本**：结构没问题，冲突在包与包之间。

## 校验器查什么

| 类别 | 检查项 | 级别 |
|---|---|---|
| 文件 | 5 个必填文件是否存在 | ERROR |
| 格式 | YAML 可解析 | ERROR |
| 字段 | `id` / `name` / `publish_status` / `evidence_status` / `confirm_status` 必填 | ERROR |
| ID | 匹配 `^[a-z][a-z0-9_-]*$`、≤100 字符、包内不重复 | ERROR / WARN（前缀） |
| 名称 | 1–50 字符、不能用逗号列多个名字 | ERROR |
| 描述 | ≤500 字符 | ERROR |
| 码值 | 三个状态字段只能取码值表内的值 | ERROR |
| **分层红线** | 概念层/词条层/两个世界文件里**不许出现 SQL 关键字或物理字段键** | ERROR |
| 引用 | 词条 `concept_refs` 必须指向存在的概念 | ERROR |
| 证据 | 词条、绑定必须有 `evidence` | ERROR |
| 待办 | 未发布/待确认必须写 `pending_item` | ERROR |
| 负责人 | `published` 必须有 `owner_business`（写 ERP） | ERROR |
| 孤儿 | 概念没有任何词条引用 | WARN |
| 表卡 | 没写 `row_grain` | WARN |

## 三个样例

| 目录 | 预期结果 | 用来验证什么 |
|---|---|---|
| `samples/good/` | PASS | 一份填对的包长什么样 |
| `samples/bad/` | FAIL（6 个 ERROR） | 校验器真的会拦人，不是摆设 |
| `samples/multi/` | `validate.py` 两包都 PASS；`cross_check.py` FAIL（C1 别名冲突） | 结构没问题但包间冲突，这就是要两个脚本的原因 |
| 模板本身（空包） | PASS（0 资产） | 空包不误报 |

```bash
python3 validate.py --package samples/good
python3 validate.py --package samples/bad
python3 cross_check.py --root samples/multi
```

## 注意

- 校验器只管**结构**。业务对不对、口径准不准，它管不了——那要靠澄清卡和验证 case。
- `table` 字段建议写全 `库.表`，写不全只 WARN 不拦（有些场景确实只到表面）。
- 想加自己的规则，直接改 `check_asset()` 或 `main()` 里对应段落，不用改架构。
