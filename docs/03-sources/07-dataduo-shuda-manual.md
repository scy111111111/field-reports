# DataDuo-数搭使用手册

> **类型**：JoySpace 文档（产品使用手册）
> **原始链接**：https://joyspace.jd.com/pages/KwCcR5nHxkOOlKAiOy7M
> **归档时间**：2026-12-08
> **为什么归档**：这是「本体怎么建」的**工具侧答案**——数搭（DataDuo）已内置 `skills/governance/data-ontology` 数据本体治理技能，且 `xx业务/知识/{业务知识,数据知识,数据需求}` 目录正好就是本体两路输入的结构化位置。与《场景本体·一周冲刺模板》直接对口。
> **说明**：原文图片为 JoySpace 外链，需登录可见；折叠块（目录说明）已展开保留。

## 归档导读：与我们材料的三处强对应

| 数搭里的东西 | 对应我们哪一块 | 意味着什么 |
|---|---|---|
| `skills/governance/data-ontology`（数据本体治理） | 《本体建设手册》阶段 3–5 | 本体不用手搓，有无现成技能可跑 |
| `skills/governance/data-asset-inventory`（资产盘点） | 阶段 1 盘资产 | 资产清单可以由技能产出，不用手工列表 |
| `xx业务/知识/{业务知识,数据知识,数据需求}` | 本体两路输入〔原文：业务知识 + 需求与交付〕 | 目录结构已经把输入位置定好了 |
| 模型覆盖度矩阵表头：**产品线 & 业务过程 & 实体** & 数仓分层 & 表名 | 本体五要素里的三个（产品 / 过程 / 实体） | 覆盖度盘点的表头就是五要素的半个模板 |
| DongDP MCP | 元数据获取、开发、归因 | 元数据不用手工导，MCP 直取 |

---

> 面向垂直业务场景的轻量级 AI 数据开发搭档，整合数据开发、资产管理与知识沉淀，逐步成长为贯通知识理解、开发提效与交接传承的成长型 AI 智能工具箱。产品还在孵化阶段，欢迎共建共享，
> 让好的智能化开发能力沉淀下来、惠及更多人。
>
> 1、注意token成本消耗，大家先用国产大模型开发，不行再用海外大模型。
>
> 2、每个人要负责沉淀、治理和维护好对应领域的业务知识和数据知识。

0、解决什么问题

低门槛、提供生产材料和好模式，加速验证AI数据开发的最佳实践路径。

| 维度 | 简单来说 | 相比通用平台，优势在哪 | 不足和挑战 | 和通用平台怎么配合 |
| --- | --- | --- | --- | --- |
| 可理解 | 教会AI学习业务的数据与知识边界和内容。 | **上下文理解边界**，与其面对10万+脚本/表，难以理解和治理，不如先聚焦数据同学日常业务相关的几百个。 | 跨业务的知识和数据互通，还要拉通共识。 | 本地把业务数据和知识整理好，存放git仓库，反哺通用平台的数据知识库。 |
| 可操作 | 有问题立即就能改，知道改哪儿，怎么改。 | **即时反馈解决**，开发、查资产、维护知识集中在一起，少依赖别人和其它系统，处理问题更顺手。 | 改了影响什么、改错怎么恢复，这些机制还需要完善。 | 本地负责日常开发和反馈，沉淀成熟模块化的数据生产运行交给通用平台。 |
| 可迭代 | 一边做开发，一边把经验留下来。 | **迭代更快**，把常用 SQL、业务口径和踩坑经验积累下来，下次能直接复用。 | 自动化经验沉淀和维护，把旧知识、错误经验识别和治理起来。 | 本地和通用平台的双向互补，正循环迭代。 |
| 整体定位 | 一个更懂自己业务的轻量级开发搭档。 | 适合具体业务和小团队，上手轻便，也方便积累经验、交接工作、对外分享。 | 不是“大而全”的平台，规模化还是需要成熟的平台和管理机制。 | 不是替代关系，而是搭配使用：本地更懂业务，通用平台更擅长规模化执行。 |

1、前置准备

1.1、工具包

Git地址（用最新版本）：
[http://xingyun.jd.com/codingRoot/JoydataAICoding/DataDuo/](http://xingyun.jd.com/codingRoot/JoydataAICoding/DataDuo/)

下载工具包后，根据实际需要，将工具包根目录 `DataDuo-xxx` 和其中的一级目录 `xx业务` 分别重命名为对应的业务或产品名称。若现有名称已符合项目要求，则无需修改。

![image](https://apijoyspace.jd.com/v1/files/Tg5ioF9ogjXlU0hQO8bQ/link)

展示样例（保险）：[https://h8z1j87oludp.joyapp.jd.com](https://h8z1j87oludp.joyapp.jd.com)

![image](https://apijoyspace.jd.com/v1/files/WEOSorpo0xmoCk2RvpU7/link)

1.2、配置DongDP MCP

日常数据开发、元数据获取等需要调用大数据平台，提前配置DongDP MCP工具。这是个好东西，一定要好好利用起来，获取元数据清单、做数据开发、问题归因都能帮上忙。

📘 接入指南：[DongDP MCP申请指南](https://joyspace.jd.com/pages/pGviW1xPaETk3y0HL24P) （配置看这个文档）
💡 最佳实践：[DongDP MCP最佳实践](https://joyspace.jd.com/pages/GbxK9D6midWU0Hh5QbVq)
🧰 工具列表：[http://dongdp-mcp.jd.com/](http://dongdp-mcp.jd.com/)

1.3、Git代码仓

**统一存放位置**：业务 Git 仓库统一存放在行云 Coding 的
[http://xingyun.jd.com/codingRoot/teams/JoydataAICoding/。](http://xingyun.jd.com/codingRoot/teams/JoydataAICoding/)

**仓库划分**：对于数据依赖较少、业务边界清晰的垂直业务或产品，建议各自建立独立的 Git 仓库。例如，用户运营下的现金贷、白条、平台险，建议分别建立 3 个仓库。对于已在同一仓库存放的多个业务脚本，
可按需拆分迁移，也可暂时维持现状，不要求一次性调整。

**存量代码库升级**：尚未从 DP 平台标准代码库升级到行云 Coding 代码库的，参考 [doc] 数据资产部-标准代码库升级Coding代码库操作手册办理。

**脚本目录**：可平铺存放，不强制分层分类。可参考 [doc] 市场模型覆盖度盘点，按一级、二级、三级业务分类组织。

**长期目标**：每个垂直业务的数据开发按一个独立项目管理，将可纳入版本管理的数据资产、业务知识统一维护在同一个 Git 仓库中。

![image](https://apijoyspace.jd.com/v1/files/pKKhVUnsuZX1zRSXsPkX/link)

1.4、数据资产

1. **数据脚本范围**：采集前，将目标业务线的脚本集中存放在一个独立的本地目录。可直接调用 DongDP MCP 获取脚本，也可通过 `data-task` 技能按目标表获取对应脚本，
   或获取个人名下的脚本。按个人获取时，需筛除其他业务线的脚本。例如，采集保险业务时，本地目录只保留保险相关脚本。
2. **数据应用范围**：看板图表、BI 数据集、指标和标签均通过执行 SQL 获取元数据。采集前，分别调整对应技能目录下 SQL 的过滤条件，确保只获取本次采集范围内的资产。例如，采集 BI
   数据集时，修改 `skills/metadata/data-dataset/scripts/sql` 下的 SQL。
![image](https://apijoyspace.jd.com/v1/files/uBylLZi8oM8jDvWrtOJJ/link)

1.5、模型覆盖度

[doc] 市场模型覆盖度盘点保留各自业务线的3个sheet页：模型覆盖度矩阵（对外）、模型覆盖度矩阵（对内），产品线&业务过程&实体&数仓分层&表名。

![image](https://apijoyspace.jd.com/v1/files/7KyPCLP1SkGpTSAdxfUb/link)

2、使用方法

Git地址：
[http://xingyun.jd.com/codingRoot/JoydataAICoding/DataDuo/](http://xingyun.jd.com/codingRoot/JoydataAICoding/DataDuo/)
里的README.md文件介绍。

2.1、项目介绍

harness项目目录介绍，进行数据准备时，重点查看下方以黑色粗体标注的目录。

<details><summary>目录说明</summary>

DataDuo-/  # 干净项目包根目录
├── .gitignore
├── README.md
├── REGISTRY.json
├── _harness/  # 项目运行内核，提供调度、卡口、注册表、检查与测试能力
│   ├── docs/  # 项目契约与使用文档
│   ├── eval/  # 工程评估与验证材料
│   ├── hooks/  # 工程钩子与生命周期处理
│   ├── migrations/  # 工程结构迁移脚本
│   ├── registry/  # 技能注册表构建与检查
│   ├── schemas/  # 配置与报告结构约束
│   ├── shlib/  # Shell 公共函数库
│   └── tests/  # 工程与技能回归测试
├── bin/  # 项目自带命令行入口与辅助程序
├── cache.json.example
├── outputs/  # 技能产出物根目录；只保留空目录，运行技能时自动生成子目录
├── profile.json
├── requirements.txt
├── schema/  # schema 业务目录骨架；仅保留结构，供接收方按原结构放置业务资产
├── skills/  # 项目技能与公共能力库；每个技能只展示到技能根目录
│   ├── analytics/  # 资产分析、覆盖度与总览类技能
│   │   ├── data-coverage/  # 数据模型覆盖度
│   │   └── data-overview/  # 数据资产总览
│   ├── development/  # 需求、探查、命名与数据开发类技能
│   │   ├── data-development-evaluation/  # 数据开发技能迭代
│   │   ├── data-development/  # 数据开发（需求→SQL）
│   │   ├── data-exploration/  # 数据探查
│   │   ├── data-naming-standardization/  # 字段命名标准化
│   │   ├── data-requirement-completion/  # 数据需求补全
│   │   ├── data-requirement-review/  # 数据需求审查
│   │   ├── data-script-py2sql/  # PySpark数据脚本转SQL
│   │   ├── data-table-permission/  # 表权限申请
│   │   └── data-validation/  # SQL 数据验证
│   ├── governance/  # 资产盘点与元数据治理类技能
│   │   ├── data-asset-inventory/  # 数据资产盘点与证据整理
│   │   ├── data-ontology/  # 数据本体治理
│   │   └── data-table-enhance/  # 表字段元数据增强
│   ├── metadata/  # 元数据采集、血缘与资产刷新类技能
│   │   ├── data-analytics-refresh/  # 数据分析类资产更新编排
│   │   ├── data-asset-refresh/  # 数据资产更新编排
│   │   ├── data-column-lineage/  # 字段血缘更新
│   │   ├── data-dashboard/  # 看板图表资产更新
│   │   ├── data-dataset/  # BI数据集资产更新
│   │   ├── data-label/  # 标签资产更新
│   │   ├── data-metadata-initiation/  # 数据采集初始化
│   │   ├── data-metric/  # 指标资产更新
│   │   ├── data-table-ddl/  # 数据表DDL更新
│   │   ├── data-table-lineage/  # 表血缘更新
│   │   └── data-task/  # 任务元数据更新
│   └── public/  # 项目交付与跨技能公共能力
│       ├── data-asset-kit/  # 公共能力层（daf_kit）
│       └── data-duo-packaging/  # DataDuo项目打包
├── workspace/  # 运行态工作目录；保留全部一级子目录骨架，不包含任何运行文件
│   ├── .tmp/  # 运行期临时工作目录骨架；仅保留空目录
│   ├── backups/  # 运行期备份目录骨架；仅保留空目录
│   ├── cache/  # 运行期缓存目录骨架；仅保留空目录
│   ├── inputs/  # 技能输入文件的接收目录骨架；仅保留空目录
│   ├── logs/  # 运行日志目录骨架；仅保留空目录
│   ├── reports/  # 运行报告目录骨架；仅保留空目录
│   ├── runs/  # 运行状态与续跑记录目录骨架；仅保留空目录
│   └── tmp/  # 运行期临时文件目录骨架；仅保留空目录
└── xx业务/  # xx业务 业务目录骨架；仅保留结构，供接收方按原结构放置业务资产
├── 任务/  # 生产任务元数据目录骨架
├── 数据总览/  # 数据资产总览目录骨架
├── 标签指标/  # 标签与指标资产目录骨架
│   ├── 指标/  # 指标资产目录骨架
│   └── 标签/  # 标签资产目录骨架
├── 看板图表/  # 看板、图表与数据集资产目录骨架
│   ├── 图表/  # 图表资产目录骨架
│   └── 数据集/  # 数据集资产目录骨架
├── 知识/  # 业务与数据知识目录骨架
│   ├── 业务知识/  # 业务知识文档目录骨架
│   ├── 数据知识/  # 数据知识文档目录骨架
│   └── 数据需求/  # 数据需求材料目录骨架
├── 脚本/  # 数据开发脚本目录骨架
└── 表字段/  # 表结构及相关元数据目录骨架
├── 字段血缘/  # 字段级血缘文档目录骨架
├── 表DDL/  # 数据表 DDL 文档目录骨架
├── 表数据探查/  # 表数据探查报告目录骨架
└── 表血缘/  # 表级血缘文档目录骨架

</details>

2.2、技能介绍

初始化时，建议按 **1 → 2 → 3** 的依赖顺序手动执行技能，可按需指定输出目录。每个技能先获取 1 个数据资产文件，确认文件格式正确、内容符合预期后，再批量获取该技能的剩余资产。
当前技能完成后，再执行下一个。初始化完成后，可通过编排技能定时更新数据资产。

| 技能分类 | 技能 | 中文名 | 使用顺序 | 技能依赖 | 输出目录 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| 元数据 | data-metadata-initiation | 数据采集初始化 | 0 |  | xx业务/ | 新手引导完成数据采集 |
|  | data-dashboard | 看板图表资产更新 | 2 | BI数据集资产更新 | xx业务/看板图表/图表 |  |
|  | data-dataset | BI数据集资产更新 | 1 | 各自独立，可以分别跑，并行执行 | xx业务/看板图表/数据集 |  |
|  | data-label | 标签资产更新 | 1 |  | xx业务/标签指标/标签 |  |
|  | data-metric | 指标资产更新 | 1 |  | xx业务/标签指标/指标 |  |
|  | data-table-ddl | 数据表DDL更新 | 1 |  | xx业务/表字段/表DDL | 把对应的表DDL拉取到本地。 |
|  | data-task | 任务/脚本映射元数据更新 | 2 | 数据表DDL更新 | xx业务/任务 | 可以用来获取表对应的脚本，hudi表和任务在大数据平台没有映射关系，需要手工拉 |
|  | data-column-lineage | 字段血缘更新 | 2 | 数据表DDL更新 | xx业务/表字段/字段血缘 | 运行比较久 |
|  | data-table-lineage | 表血缘更新 | 2 | 数据表DDL更新 | xx业务/表字段/表血缘 | 运行比较久 |
|  | data-analytics-refresh | 数据分析类资产更新编排 | 3 | 看板图表资产更新<br>BI数据集资产更新<br>指标资产更新<br>标签资产更新 |  | 可以设置定时更新 |
|  | data-asset-refresh | 数据资产更新编排 | 3 | 数据表DDL更新<br>表血缘更新<br>字段血缘更新 |  | 可以设置定时更新 |
| 数据分析 | data-overview | 数据资产总览 | 3 | 看板图表资产更新<br>BI数据集资产更新<br>指标资产更新<br>标签资产更新<br>数据表DDL更新<br>表血缘更新<br>字段血缘更新 | xx业务/数据总览 |  |
|  | data-coverage | 数据模型覆盖度 | 1 |  |  |  |

2.3、搭配平台

在所用的 AI 平台上创建项目时，以整个 Harness 工程文件夹作为项目根目录，不必为单个技能单独建项目。根据平台支持的方式打开或导入该文件夹即可。项目中的技能、功能、知识和产出物均可按需新增、
删除或修改，以适配实际业务需求和个人开发习惯。

| Joycode | Joycode IDE | 小叮当 |
| --- | --- | --- |
| 可以开对个对话栏并行，速度快，但是只能看一个文档，而且展示区太小。<br>下载：[https://joycode.jd.com/products/joycode/](https://joycode.jd.com/products/joycode/)<br>![image](https://apijoyspace.jd.com/v1/files/8a6DSjT2DDNrADlwOpN4/link) | 只能单个对话栏串行，速度慢（而且执行中会多次提示需手工操作的bug）。可以看多个文档展示区大。<br>下载：[https://joycode.jd.com/products/joycode-ide/](https://joycode.jd.com/products/joycode-ide/)<br>![image](https://apijoyspace.jd.com/v1/files/Er1361wZV1xo1CcLr8L4/link) | 可以开对个对话栏并行，速度快，但是只能看一个文档，而且展示区太小。<br>下载：[https://jingle-ai.jd.com/](https://jingle-ai.jd.com/)<br>![image](https://apijoyspace.jd.com/v1/files/iu3BrvHsxQFj1JlgluOi/link) |

2.4、知识

业务/数据对应的知识文档，整理和萃取后，放在知识目录下。

![image](https://apijoyspace.jd.com/v1/files/IIHEohHvumihRKqGyW7w/link)

2.5、对外分享

将数据总览的 H5 页面及其依赖文件复制到一个新文件夹，在 JoyCode IDE 中将该文件夹作为项目打开，再通过「快速部署」将整个项目部署到京东云。部署完成后，即可分享生成的访问链接。

示例：[https://h8z1j87oludp.joyapp.jd.com](https://h8z1j87oludp.joyapp.jd.com/)

![image](https://apijoyspace.jd.com/v1/files/2cHu3KJt6hcpsHzv4GoS/link)

如果不用了可以暂停。

![image](https://apijoyspace.jd.com/v1/files/m468GTfnjDdHrwpGFTMP/link)

3、数据采集

有两种方式完成数据和知识的准备：

A、新手：下载工具包后，根据实际需要，将工具包根目录 `DataDuo-xxx` 和其中的一级目录 `xx业务` 分别重命名为对应的业务或产品名称。然后运行
`data-metadata-initiation` 技能，按提示逐步串行完成数据采集初始化。

B、老鸟：按照第 1 章和第 2 章的说明执行技能。有依赖关系的技能按顺序执行，待前置技能完成后再执行后续技能；互不依赖的技能可并行执行。

4、反馈改进

有好的想法、问题等，让AI自己解决或者问林赛峰，把经验能力逐步沉淀起来。

[doc] DataDue反馈
