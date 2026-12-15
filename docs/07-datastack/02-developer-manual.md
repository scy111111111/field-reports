# DataStack 开发者手册（归档版）

> 原文：https://joyspace.jd.com/pages/7fTw6ud5GerDlYJJNMNC ｜归档：2026-12-11
> 面向：改 DataStack 本身、维护三个知识/记忆仓库的人。

## 1 三个仓库

| 仓库 | 地址 | 放什么 | 权限 |
|---|---|---|---|
| DataStack 源码 | http://xingyun.jd.com/codingRoot/JoydataAICoding/DataStack/tree/release | 插件与 skills 源码 | @王子健 |
| 中间仓库 | http://xingyun.jd.com/codingRoot/JoydataAICoding/review-code-cache/ | **送验产物**，按需求×轮次归档 | @王子健 |
| 公共知识库 | http://xingyun.jd.com/codingRoot/JoydataAICoding/datastack-knowledge-base/ | 各业务方向的知识资产 | @王子健 |
| 个人记忆仓库 | `datastack-memory/` | 每人 `<erp>/` 下的画像、编码档案、记忆、复盘、决策 | @王子健 |

## 2 中间仓库目录规范（送验产物）

```
<开发ERP>_<行云ID>/                  # 需求根目录
├── manifest.json                    # 需求级总清单：latest_round、rounds 历史、全量 files 索引
├── round1/                          # 每轮一个目录，结构相同
│   ├── manifest.json                # 本轮清单：文件列表与 sha256、submission、revision
│   ├── prd/<project>-prd-1.md       # 原始 PRD，可多份（-prd-2、-prd-3…）
│   ├── docs/
│   │   ├── <project>-desc.md        # 增强需求 / 数据 Spec 描述
│   │   ├── QA.md                    # 澄清问答记录
│   │   ├── change-manifest.md       # 变更说明（有则存）
│   │   ├── impact-report.md         # 影响面报告（有则存）
│   │   ├── reconcile-report.md      # 对账报告（有则存）
│   │   └── <project>-验收报告.html   # 验收报告（有则存）
│   ├── data_spec/model.json         # 目标库表、分区、输出字段、业务键
│   ├── metadata/metadata.json       # 表元信息 v2：负责人、刷新周期、分区字段
│   ├── sql/<project>.sql            # 单份脚本用此名
│   ├── sql/<project>--<key>.sql     # 多份脚本按结果 key 命名
│   ├── other/acceptance-material.json  # 验收辅助材料：业务参照/历史资产/黄金样本
│   ├── trace/{description,clarification,reports,other}/  # 过程附件四组
│   └── review/                      # ⚠️ 只由验收侧写入，与开发侧物理分离
│       ├── detail.json
│       ├── technical.md
│       └── business.md
├── round2/                          # 返工后第 2 轮，结构同上
└── round3/ ...
```

**关键设计**：`review/` 只有验收角色能写，开发侧不碰。这条把"自己给自己判卷"从机制上排除了。

## 3 公共知识库目录规范

目录名格式 `分组-业务方向`，例如 `市场-用户运营-白条`（分组=市场，业务方向=用户运营-白条）。

已建目录：

| 分组 | 业务方向 |
|---|---|
| 消金 | 白条 · 分分卡 · 白分期 · 先享后付 · 资管 |
| 企金 | 小微金融 · 京保贝 · 京小贷 |
| 市场 | 市场营销 · 营销与应用 · 用户增长 · 金融App · 金融App-拉新 · 用户运营-白条 · 用户运营-现金贷 · 用户运营-平台险 |
| 保险 | 家庭保障 · 本地生活 |

单个业务方向的内部结构（与用户手册的数据采集骨架一致）：

```
消金-白条/
├── 数据总览/    资产概况、统计报告、看板配置
├── 知识/        业务流程、术语、数据说明、历史需求
├── 标签指标/    标签定义与指标口径
├── 看板图表/    图表所属看板与数据集
├── 表字段/      表结构、字段说明、上下游血缘
├── 任务/        任务编号、类型、产出表
├── 脚本/        SQL、Python 等处理代码
└── 本体/        业务实体与关系配置（部分业务仅预留）
```

> 同一产品可能出现在多个目录：查白条的产品与交易流程看「消金-白条」，分析平台怎么运营白条用户看「市场-用户运营-白条」。
> 只有 `.gitkeep` 的目录表示**已预留、暂无资料**。

## 4 个人记忆仓库结构

```
datastack-memory/
├── README.md
└── users/<erp>/
    ├── profile/
    │   ├── 个人数开画像.md        【天工 CoT · 自动沉淀】
    │   └── <erp>-mode.md         【pstack · automate-me】
    ├── coding/
    │   ├── profile.md            【天工 CoT】
    │   ├── profile.json          【天工 CoT】
    │   └── table-assets.json     【天工 CoT】
    ├── memory/YYYY-MM-DD.md      【天工 CoT】
    ├── learnings/YYYY-MM-DD-<topic>.md  【pstack · reflect】
    └── decisions/<行云ID>.tsv    【pstack · show-me-your-work】
```

| 文件 | 内容 | 生成 |
|---|---|---|
| `profile/个人数开画像.md` | 个人画像，**会话启动时注入** | 天工 CoT 自动 |
| `coding/profile.json` | 常用业务字段、时间规则、常见 JOIN、代码片段（`all_business_fields`/`time_rules`/`common_joins`/`snippets`），**SQL 生成时唯一读取的文件** | 天工 CoT 自动 |
| `coding/table-assets.json` | 个人表资产索引，结构 `{erp, version:1, tables:{}}` | 天工 CoT 自动 |
| `memory/` | 零散记忆（如"这个库分区字段统一用 dt"），本地 `memory.json` 的长期归档 | 天工 CoT 自动 |
| `profile/<erp>-mode.md` | 工作模式：响应风格、委派习惯、验收姿态、代码与文风纪律 | pstack `automate-me` |
| `learnings/` | 复盘后确认可复用的经验；**一次性事件不放这里** | pstack `reflect` |
| `decisions/` | 每需求的关键决策与证据，按行云 ID | pstack `show-me-your-work` |

## 5 提交规范

- 在项目下**新建分支**开发
- 提 MR 到 `release` 分支
- 找 **@王子健 @王圣召 @王哲涵** review

目录位置：skills 在 `plugins/pstack/skills`，playbook 在 `plugins/pstack/skills/poteto-mode`。

## 6 agent.md 门禁要点（云端开发 Agent）

### 任务边界

- 一次只做一个 Issue，**不顺手重构**、不加没被要求的功能/注释/文档。
- 信息不足或有歧义 → 在 Issue 里提问并**停止**，不凭猜测实现。
- 只做本地、可回退的操作。删文件/删分支、force push、改共享设施、评论他人 PR **必须先问**。

### 目录与入口

- 入口优先级：`poteto-mode` 最高。数开走 `data-loop`，验收走 `data-review`，财富模式走 `playbooks/财富组/_index.md`，其余走 `ai-coding`。
- 天工 Skill 统一在 `plugins/pstack/skills`，入口协议是 `ai-coding/SKILL.md`。`.agents/skills`、`.claude/skills` 是指向它的**软链接**，不单独改。
- **不得修改**原生 pstack 提示词：`poteto-mode/SKILL.md`、`hooks/`、`agents/`、`poteto-help`、`references/`。DataStack 路由只写在 `AGENTS.md` 和自有 Skill 里。
- 一套共享 Skill 树服务 Claude Code / Codex / Grok / T3 Code，差异在映射边界适配，**不 fork Skill、不加兼容层**。
- 改上游派生内容前先读 `UPSTREAM.md`，本地改动登记到 `CHANGES.md`。

### 编码规范（摘要）

- 注释只留：许可证头、平台/协议强制的说明、格式化指令、公共 API 契约注释、指向 Issue/RFC 的外部约束。其余用命名、拆分、类型表达。
- "不能改"的约束用**类型、测试或 lint 固化**，然后删掉注释；不靠注释守规矩。
- 不加隐式运行时超时，不加弱模型回退。
- 不为不会发生的场景加错误处理，只在系统边界校验。
- 中文提交信息与含中文文件用 UTF-8；Windows 下把提交信息写入仓库外 UTF-8 文件，用 `git commit -F`。
- 新建路径不得用 Windows 保留设备名（`aux`/`con`/`prn`/`nul`/`com1-9`/`lpt1-9`）。

### 数据开发类专项规则

- **SQL、口径、库表名不得推断**；拿不到 `db.table` 就停下说明缺口。
- wealth 管线：用户确认、指标采纳、回流确认必须来自**真实用户答复，不得补记**。澄清问答上报 `data_stack_qa`，指标采纳上报 `cf_user_qa`。
- 交付后项目目录只留 `result/`，其余产物移入 `.tiangong/`（`organize_project.py`）。
- 涉及人员、ERP、账号的逻辑不得写死个人数据；密钥与凭证不入库、不进日志。

### 提交前检查（按顺序全过才开 PR）

```bash
bun test
bun run typecheck
bun run static     # 静态不变量与插件清单校验
# 改动涉及的 Python 脚本跑对应 tests/（Windows 缺 fcntl 的已知失败不算新增，需在 PR 说明里列出）
# 自查 diff：无临时脚本、无调试输出、无意外的二进制或缓存文件
```

### PR 规范

- 一个 PR 对应一个 Issue，标题写清结果，正文按 `.github/pull_request_template.md`。
- 正文必须写：改了什么、为什么、**怎么验证（贴实际命令和结果）**、未验证的部分、对 `CHANGES.md`/`UPSTREAM.md` 的影响。
- 设为 ready 前可以未做 live 测试，但**必须在正文声明**。
- 修复评审发现的 PR，Issue 里写 `Introduced by: <PR URL>`。

### 明确不做

- 不合并 PR、不打 tag、不发版、不 queue。
- 不发布 `live-gate`（安装精确候选并在真实界面验证是人工步骤）。
- 不绕过安全检查（如 `--no-verify`），不丢弃不认识的文件。

## 7 本体与语义开发

> 源码在 DataStack `ontology` 分支（`git@coding.jd.com:JoydataAICoding/DataStack.git`）。**该内容目前只在该分支，未合入 release/main。**

### 资产位置

| 资产 | 说明 |
|---|---|
| `skills/btqx-ontology-distill`（自主设计版，1.6.0） | 业务域通用维护源。按内部 08/09 分层标准蒸馏概念、词条、绑定，校验分层边界，自带导出器把 `concepts.yaml`、`bindings.yaml` 导出为 Apache Ossie 三份文档。**注意在仓库根目录 `skills/` 下，不在 `plugins/pstack/skills`** |
| `skills/btqx-ossie-distill`（Ossie 版） | 只做官方 schema 校验与厂商载荷校验（`scripts/vendor_validators.py`、`pyproject.toml` 登记入口点，厂商名 `CF_KNOWLEDGE`），**不负责建模** |
| `ontology-codes/` | 码值唯一登记处：点类型、关系码、属性类型、字段级码值。含 `registry/`、注册单模板与 `registrations/pending/`、`scripts/validate_registry.py`。各 skill 内的 `registry/` 只是快照，用 `sync_registry.py` 同步 |
| 示例包 | 在 `cf_knowledge` 仓库各业务域目录（如 `消企/ontology/cf-btqx`）。**DataStack 只带 skill 和登记处，不带示例包** |

### 命令（在 `ontology` 分支根目录执行）

```bash
# 分层边界校验
python3.10 skills/btqx-ontology-distill/scripts/validate.py --package <包目录>

# 导出 Ossie（写出前自检扩展规范）
python3.10 skills/btqx-ontology-distill/scripts/export_ossie.py --package <包目录>

# Ossie 格式校验
python3.10 skills/btqx-ossie-distill/scripts/validate.py --package <包目录>

# 改了登记处后
python3 ontology-codes/scripts/validate_registry.py
python3.10 skills/btqx-ontology-distill/scripts/sync_registry.py

# 改了导出器/门禁/扩展区后（必跑，均在 btqx-ontology-distill 下）
tests/test_temporal_edges.py
tests/test_period_comparison.py
tests/test_ossie_contract.py
```

### 五条必须遵守的规则

1. **只改内部 08/09 分层文件**；`ossie/` 只能由导出器生成，不得手改；内部文件变更后必须重跑导出。
2. **时序用独立时序边表达**：同一动线内只登记步骤类型的"下一步"并写明所属动线；包含边上不加顺序，序号属性和时间点**不代替**时序边；没有依据的边保持待确认，不进推理和导出。
3. **同比、环比**登记在 `derived` 类度量点的 `period_comparison` 块（比较基准、输出、比较期值来源、比较期为 0 的处理），**不新增专门指标类型**。
4. **先登记后用码值**：改登记处前先判断必要性（已有字段/码值能否表达、是否改变已有含义、是否有校验或导出规则会用到、能否由其他字段推出）；不必要就不动登记表，已有码值含义不改，判断结论写进提交说明。
5. 提交直接 push `ontology` 分支，说明格式 `[AI-JoyCode] … IDE: joycode`。

### 未决事项

厂商名 `CF_KNOWLEDGE` **尚未登记到 Apache Ossie 官方 `extensions/vendors.md`**，需向社区提 PR；登记前可用官方校验器带 `--vendor CF_KNOWLEDGE` 本地复核。
