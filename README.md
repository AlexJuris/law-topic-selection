# law-topic-selection · 中文法学论文选题技能

[![License: MIT](https://img.shields.io/badge/Code-MIT-green.svg)](LICENSE)
[![Journals](https://img.shields.io/badge/法学期刊-13%20种-blue.svg)](#数据规模)
[![Topic Cards](https://img.shields.io/badge/选题卡-12503%20张-orange.svg)](#数据规模)
[![Coverage](https://img.shields.io/badge/年份-2016--2026-lightgrey.svg)](#数据规模)

> **English**: A corpus-grounded skill for Chinese legal scholarship topic selection.
> It ships **12,503 structured "topic cards"** distilled from **13 leading Chinese law journals (2016–2026)**,
> with per-journal baselines and preference profiles. Two core functions:
> **topic generation** (seven analytical lenses → 5–8 candidates with novelty/crowding signals) and
> **topic evaluation** (an 8-part rubric: feasibility score, problem diagnosis, five improved variants,
> argument roadmap, verification checklist, five challenges, and a reading list).
> Topic ≠ title: every card binds title + abstract + keywords into three layers (textual / categorical / audit)
> with per-field confidence. Raw bibliographic entries are not redistributed; code is MIT-licensed, data is research-only.

**别人给你提示词，我们给你 12503 张真实选题卡。**

一个以真实期刊语料为底座的中文法学论文**选题生成 + 选题评析**技能（Kimi / Claude Code 等 Agent 的 SKILL 包）。
它只解决写作之前的第一步、也是最难的一步：**选什么题、这个题值不值得写、投哪本刊最对口**。

## 为什么它和别的写作 Prompt 不一样

市面上的法学写作工具，选题功能大多是一段"角色扮演"提示词：让 AI 扮演教授，凭训练印象给你建议。
本项目走的是另一条路——**把 13 种权威法学期刊十年的真实论文，逐篇拆解成结构化选题卡，让 AI 拿数据说话**：

| | 通用选题 Prompt | 本项目 |
|---|---|---|
| 依据 | 模型的训练印象 | **12503 张真实选题卡 + 逐刊统计基线** |
| 期刊偏好 | "某某刊比较重视理论"（泛泛而谈） | 精确到占比：哪本刊公法多、哪本刊偏爱法律史 |
| 拥挤度 | 无法判断 | 用同刊同主题标签的真实分布算拥挤度 |
| 可复核 | 无法复核 | 每条判断可回溯到语料，置信度逐字段标注 |
| 可扩展 | 不可扩展 | 新刊三脚本入库，数据流水线全部开源 |

## 数据规模（核心竞争力）

**13 种中文法学权威期刊、2016—2026 年、12503 条论文条目**，每条由模型抽取为 v3 结构化选题卡，
并逐刊计算词面基线（标题句式、热词、拥挤度）与范畴基线（部门法、研究进路分布）。

| 期刊 | 选题卡 | 期刊 | 选题卡 |
|---|---:|---|---:|
| 法学 | 1709 | 法学评论 | 1082 |
| 法律科学 | 1067 | 政法论坛 | 988 |
| 中国法学 | 961 | 法商研究 | 961 |
| 当代法学 | 893 | 现代法学 | 882 |
| 中外法学 | 875 | 法学家 | 841 |
| 法学研究 | 755 | 法制与社会发展 | 750 |
| 清华法学 | 739 | **合计** | **12503** |

**随库发布的是选题卡与统计基线；原始题录条目（含完整摘要）不随库分发。**
按"刊名 / topic_cards.jsonl（选题卡）+ baseline.json（统计基线）+ profile.md（偏好画像）"组织。

## 期刊偏好画像长什么样（真实基线节选）

不同 C 刊的选题口味差异，不是感觉，是可复算的数字：

| 维度 | 法学家 | 政法论坛 | 法学评论 |
|---|---|---|---|
| 民商法占比 | **36.1%** | 19.7% | 20.8% |
| 理论法占比 | 10.5% | **19.6%** | — |
| 公法占比 | 12.1% | 12.1% | **23.8%** |
| 主导研究进路 | 教义学 **40.9%** | 混合 37.1%＋理论思辨 24.2% | 混合 **43.9%** |
| 法律史占比 | 3.2% | **10.8%** | — |

同一个选题，投法学家和投法学评论，可行性评分可能完全不同——这正是本 skill 评析时逐刊调画像的意义。

## 核心能力

| 能力 | 说明 |
|---|---|
| **选题生成** | 七个取景框（规范漏洞 / 学说争议 / 改革动向 / 新现象 / 裁判分歧 / 比较法 / 实证）→ 5–8 个候选，每个标注取景框角度、落点条文或制度、一句话问题、拥挤度 |
| **选题评析** | 固定 8 项输出：可行性评分、真正问题、四过诊断（过大/过泛/过旧/过虚）、5 个改良版本、论证路径、必检清单、5 个质疑点、材料清单。**缺项即不合格** |
| **期刊匹配** | 逐刊偏好画像 + 目标刊基线对比，回答"这个题投哪本最对口" |
| **拥挤度分析** | 基于主题标签的真实分布判断赛道冷热，不再凭感觉说"写的人太多了" |
| **选题卡数据集** | 12503 张卡全部开放：部门法、问题来源、研究进路、论证动作、核心概念、核心命题、主题标签、分字段置信度，可直接用于自己的研究 |
| **可扩容流水线** | 新刊入库 → DeepSeek 抽卡 → 范畴统计，三个脚本零改代码；断点续跑、失败自动重试 |

## 选题卡：选题 ≠ 题目

题目是选题的表达，不是选题本身。每张卡把**标题 + 摘要 + 关键词绑定输入**，抽成三层：

- **文本层**（文中直接可读，不许编）：标题句式、自述研究对象 / 问题 / 方法、涉及法律法规、核心命题、概念总表；
- **范畴层**（抽象推断，多标签）：部门法（主+次）、问题来源（七取景框）、研究对象层级、研究进路、论证动作（提出新说 / 修正通说 / 反驳某说 / 制度设计……）、主题标签、核心概念（带角色与论证功能）；
- **审计层**（质量兜底）：整体与分字段置信度、证据缺失标记、来源标注冲突、抽取模型版本——可复核、可重抽、可对比。

## 适合谁？

| 如果你是 | 可以用它做什么 |
|---|---|
| 法学硕士 / 博士 | 选题、开题、判断目标刊、避开拥挤赛道 |
| 准备投 CSSCI 的作者 | 投稿前选题可行性评估、按目标刊口味改题 |
| 法学研究者 | 直接用 12503 张选题卡做选题生态、学科分布研究 |
| 用 Kimi / Claude Code 等 Agent 的用户 | 安装 Skill 后自然语言触发完整流程 |

## 它不做什么？

不做法律咨询、诉状合同等实务文书、案例分析代理、司考辅导、法律翻译，**也不产出论文正文**。
它把全部火力集中在"选题"这一件事上。

## 反幻觉规则（最高优先级）

- 不编造法条、案号、文献出处；一切具体引用标注 **"需核查"**；
- 判断分三级：**[语料]**（可复算）/ **[规范]**（需核查现行有效性）/ **[建议]**（经验规则），没出处的判断只能写成"建议"；
- 范畴层标签是推断，置信度逐字段标注，低置信内容不作硬统计依据。

## 3 分钟开始使用

### 路径 A：安装为 Skill（推荐）

```bash
# Kimi Work / DSH
git clone https://github.com/AlexJuris/law-topic-selection.git ~/.dsh/skills/law-topic-selection

# 其他 Agent：把本仓库放入其 skills 目录即可
```

安装后可以直接说：

```text
帮我评析选题：指导性案例参照适用中的案件事实相似性判断研究，目标刊《法学研究》。
我想写行政诉讼方向，给我生成几个不过时的选题，避开拥挤赛道。
这个题目投《法学家》和《法学评论》，哪个更对口？
```

### 路径 B：直接用脚本操作数据

```bash
# 1. 新刊入库（支持 xls/xlsx/csv/jsonl 题录文件，字段可映射）
python3 scripts/build_baseline.py 某刊目录.xlsx --journal 刊名

# 2. 抽选题卡（需自备 DeepSeek API Key，放 ~/.config/deepseek/api_key 或环境变量 DEEPSEEK_API_KEY）
#    注意：此步骤会将标题+摘要发送至第三方 API，请仅处理你有权使用的题录数据
python3 scripts/build_topic_cards.py data/journals/刊名/entries.jsonl --batch 10 --workers 4

# 3. 由卡生成范畴基线与偏好画像
python3 scripts/cards_baseline.py data/journals/刊名

# 4. 选题自检（双轨道：教义学看条文落点，理论看命题）
python3 scripts/topic_check.py "你的题目" --baseline data/journals
```

### 路径 C：只要数据

直接下载 `data/journals/` 下的选题卡 JSONL，每行一张卡，pandas / DuckDB 随取随用。

## 项目结构

```
SKILL.md                 技能入口（流程与规则）
prompts/                 选题生成 / 评析 / 概念聚类提示词
references/              评析规则、诊断规则、选题来源、局限性说明
scripts/                 入库、抽卡、统计、自检四个脚本
data/journals/<刊名>/    13 刊选题卡、基线、画像（不含原始题录条目）
data/NOTICE.md           数据权限声明
```

## 局限与声明

- 选题卡由模型从标题 + 摘要抽取，未经全文核对；范畴层为推断标签，置信度见卡内审计字段。抽样校准方法见 `references/limitations.md`。
- 语料覆盖 13 刊（2016–2026），未覆盖全部法学期刊；目标刊不在库内时，以相近定位期刊画像为参照并明确声明。
- 论文题录与摘要的权利归原期刊及作者；"作者"字段为论文公开署名信息。本数据集仅供学习与研究使用，请勿用于商业用途。**数据不适用 MIT 许可**，详见 `data/NOTICE.md`。
- 代码以 MIT 许可发布。
