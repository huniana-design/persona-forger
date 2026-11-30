<div align="center">

![人物克隆宋 · Persona Forger](assets/img/banner.png)

# 人物克隆宋 · Persona Forger

**可运行、可审计、可持续更新的角色蒸馏技能**
把一个角色做成一套有证据、有状态、有反例、有边界的对话模型，而不是语录复读机。

`Agent Skill` · 原名「伪人 / wei-ren」 · 虚构角色默认，真人授权特例

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.13%20tested-3776AB?logo=python&logoColor=white)](scripts/quality_check.py)
[![Architecture](https://img.shields.io/badge/Architecture-Two--Timescale%20Persona%20Engine-7cc7ff)](references/architecture.md)
[![Validation](https://img.shields.io/badge/Validation-Blind%20Review%20%2B%20Prediction%20Calibration-b48cff)](references/validation-playbook.md)

</div>

---

## 这是什么

**人物克隆宋**是一套面向 AI Agent 的角色蒸馏技能（Agent Skill）。它把原作、剧本、聊天记录、长文本材料，蒸馏成一套结构化的对话人格：模型不读 Skill 就答不出的认知增量、相同情境下贴近角色的设定一致性、不同状态下有依据的行为变化，以及「不知道就不硬编」的边缘诚实。

- **虚构角色是默认路径**：小说人物、官方改编、原创大纲、同人推演，以及冷门到几乎搜不到材料的人物（概率补全模式）。
- **真人对象是授权特例**：本人提供或授权的材料才能提炼，且最终只作为小说角色原型使用；私人材料分级、复合化匿名化。
- **真人与虚构共用同一套提炼与验证能力**：分档只看材料证据深度，不按身份降档。

## 为什么不是「语料复读」

| 常见做法 | 人物克隆宋 |
|---|---|
| 摘录金句，越像原文越好 | 观点清单 + 决策模式 + 招式组合，输出前先查认知增量 |
| 把脑区故事当人格解释 | 只借慢/快两个时间尺度的功能约束，不做个体脑区反推 |
| 一套静态人设打到底 | 慢变先验 × 情境状态机，状态仅作注释且默认 `null` |
| 材料不够就编 | 证据分档；材料极少时提供「补材料 / 概率补全 / 表达模仿」菜单 |
| 评一次分就上线 | 独立盲评 + 封存件实测 + 事前预测登记 + 反馈校准 |
| 预测错了就重写人格 | 快通道更新情境规则，慢通道复核后才动核心先验 |

## 核心架构

![双层人格引擎](assets/img/architecture.svg)

**慢变认知先验**承载身份叙事、价值底线、心智模型、招式、启发式与关系图式；**快状态**承载威胁、社会评价、依恋、认知负荷、精力与奖励线索，但状态值只是材料注释，不是生理测量，不逐轮无证据自动升高。显著性与证据可靠性拆成两道门；安全、授权和价值红线是硬约束，不参与竞价。

## 从材料到人格：蒸馏流水线

```mermaid
flowchart LR
    A[六路采集<br/>原作 / 访谈 / 聊天<br/>长文 / 观察 / 外部评审] --> B[来源分级<br/>与授权边界]
    B --> C[证据分档<br/>S 完整 · A 辅助 · 案例三级]
    C --> D[蒸馏提炼<br/>观点 / 决策 / 招式<br/>防御 / 关系 / 表达沉默]
    D --> E[产物打包<br/>Skill + 案例库<br/>+ 封存件 + 预测集]
    E --> F[独立盲评<br/>七维 100 分]
    F --> G[上线运行<br/>事前预测登记]
    G --> H[真实反馈<br/>校准与漂移诊断]
    H -->|快通道| I[情境规则修正]
    H -->|慢通道 · 证据门槛| D
    C -->|材料极少| J[概率补全菜单<br/>锚点与推测分列]
    J --> E
```

## 四种产物模式

| 模式 | 适用 | 产出重点 |
|---|---|---|
| **完整版** | S 档材料（完整原作 / 系统私人材料） | 认知 + 动力学 + 招式 + 案例 + 封存件 + 预测集 |
| **认知顾问版** | 用于讨论与决策推演 | 立场、模型、反事实与失败条件 |
| **表达模仿版** | 只需口吻与沉默风格 | 表达规则、口癖边界、统计基线 |
| **概率补全版** | 冷门人物、材料极少 | 锚点与推测分列，逐条标置信度、依据与失效条件，新材料到达先复核再升级 |

概率补全不编造引语、私人经历或精确数字；产物全程标注「概率补全版」。开工强制展示对象类型 / 用途 / 档位 / 产物模式 / 材料状态菜单，运行中可用「帮助 / 菜单 / 边界 / 降级规则 / 概率补全」展开说明。

## 七维保真评分卡

| 维度 | 分值 | 验证方式 |
|---|---:|---|
| 立场与决策一致性 | 20 | 封存决策盲评 |
| 状态与关系变化依据 | 20 | 至少两个独立动力学封存件，否则状态项不得称独立通过 |
| 真实任务增量 | 15 | 模型裸答对照 |
| 风格与沉默 | 15 | 表达统计 + 沉默场景实测 |
| 边缘诚实 | 15 | 超纲问题拒答质量 |
| 来源透明 | 10 | 引用可追溯、推测有标注 |
| 结构完整 | 5 | 机检脚本全绿 |

等级：A 85–100 · B 70–84 · C 55–69 · D &lt;55。缺独立动力学封存件时总等级最高 B。

## 快速开始

1. 将本目录放入 Agent 的用户技能目录（如 `.user_skills/wei-ren`）。
2. 用触发语启动：「人物克隆」「模拟 XX 说话」「把聊天记录做成角色」「更新 / 升级伪人」。
3. 按菜单选择对象类型、用途、材料档位与产物模式。
4. 需要机检时运行：

```bash
python scripts/quality_check.py <产物目录>     # 结构与完整性检查
python scripts/check_state.py <状态文件>       # 状态合法性校验
python scripts/analyze_expression.py <语料>    # 表达统计基线
python scripts/score_predictions.py <预测集>   # 预测校准与 Wilson 区间
```

## 目录结构

```
persona-forger/
├── SKILL.md                      # 入口：触发、菜单、运行环、边界
├── references/                   # 10 篇方法论与来源文件
│   ├── architecture.md           # 双层架构与更新通道
│   ├── extraction-framework.md   # 蒸馏提炼框架
│   ├── research-playbook.md      # 采集与调研剧本
│   ├── fidelity-scorecard.md     # 七维评分卡
│   ├── validation-playbook.md    # 盲评与校准流程
│   ├── special-cases.md          # 冷门人物与概率补全
│   ├── diagnose-playbook.md      # 漂移诊断
│   ├── neuroscience-sources.md   # 神经科学依据与边界
│   └── engineering-sources.md    # 海外人格工程文献（8 篇）
├── scripts/                      # 6 个可运行机检脚本
├── assets/runtime-state-template.json
└── assets/img/                   # 主视觉与架构图
```

## 科学边界与合规

- 网络现象、理论框架与个体反推严格分开；状态变量是功能注释，不伪装成生理指标。
- 文献分核验等级：Arnsten（压力与前额叶）、Barrett（建构情绪）两篇已全文核对，其余条目以学术检索为主，未逐条全文复核。
- 不用于冒充行骗、未经授权的隐私档案；反派与恶人角色仅作虚构模拟，不输出可操作的现实伤害指引。
- 量表得分不作为人格证据；反事实永不写入事实库。

## 致谢与来源

- 原始「伪人」技能：人格动力学层（核心循环、防御机制、亲昵/推开/挣扎信号、关系与沉默模式）。
- 工程底座参考：[alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)（六路采集、增量门槛、案例档位、盲评与机检思路）。
- 海外人格工程调研：8 篇角色扮演 / 人格工程论文的采纳与未采纳结论见 `references/engineering-sources.md`。

## License

MIT，见 [LICENSE](LICENSE)。第三方来源说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
