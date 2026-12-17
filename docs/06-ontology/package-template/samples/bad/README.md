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
| 模板本身（空包） | PASS（0 资产） | 空包不误报 |

```bash
python3 validate.py --package samples/good
python3 validate.py --package samples/bad
```

## 注意

- 校验器只管**结构**。业务对不对、口径准不准，它管不了——那要靠澄清卡和验证 case。
- `table` 字段建议写全 `库.表`，写不全只 WARN 不拦（有些场景确实只到表面）。
- 想加自己的规则，直接改 `check_asset()` 或 `main()` 里对应段落，不用改架构。
