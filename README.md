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

一个基于真实期刊语料的法学论文**选题生成 + 选题评析**技能（Kimi / Claude Code 等 Agent 的 SKILL 包）。
不做法律咨询、文书起草、案例分析代理，不产出论文正文——只解决写作之前的第一步：**选什么题、这个题值不值得写**。

## 数据规模

内置 **13 种中文法学权威期刊、2016—2026 年、12503 条论文条目**，每条均由模型抽取为结构化**选题卡**（v3 结构）。

| 期刊 | 条目数 | 期刊 | 条目数 |
|---|---:|---|---:|
| 法学 | 1709 | 法学评论 | 1082 |
| 法律科学 | 1067 | 政法论坛 | 988 |
| 中国法学 | 961 | 法商研究 | 961 |
| 当代法学 | 893 | 现代法学 | 882 |
| 中外法学 | 875 | 法学家 | 841 |
| 法学研究 | 755 | 法制与社会发展 | 750 |
| 清华法学 | 739 | **合计** | **12503** |

数据为上述期刊公开题录信息（标题、作者、摘要、关键词等）的结构化标注成果。
**随库发布的是选题卡与统计基线；原始题录条目（含完整摘要）不随库分发。**
按"刊名 / topic_cards.jsonl（选题卡）+ baseline.json（统计基线）+ profile.md（偏好画像）"组织。

## 核心设计理念

- **选题 ≠ 题目**：题目是选题的表达，不是选题本身。标题 + 摘要 + 关键词三者绑定输入，禁止只看标题判断选题。
- **三层选题卡**：文本层（文中直接可读，不许编）→ 范畴层（部门法 / 问题来源 / 研究进路 / 论证动作等多标签抽象）→ 审计层（分字段置信度、证据缺失标记、模型版本号，可复核可重抽）。
- **双基线**：词面基线（标题句式、热词、拥挤度）+ 范畴基线（部门法分布、进路分布），逐刊独立计算——不同期刊的选题偏好差异直接体现在画像里。
- **反幻觉**：一切具体条文、案号、文献引用标注"需核查"；判断分三级：[语料]（可复算）/ [规范]（需核查现行有效性）/ [建议]（经验规则）。

## 两大功能

1. **生成选题**：七个取景框（规范漏洞 / 学说争议 / 改革动向 / 新现象 / 裁判分歧 / 比较法 / 实证）→ 5–8 个候选，每个标注取景框角度、落点条文或制度、一句话问题、拥挤度。
2. **评析选题**：固定 8 项输出——可行性评分、真正问题、四过诊断（过大 / 过泛 / 过旧 / 过虚）、5 个改良版本、论证路径、必检清单、5 个质疑点、材料清单。缺项即不合格。

## 快速开始

```bash
# 以 skill 方式安装到你的 Agent，或直接用脚本操作数据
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

## 目录结构

```
SKILL.md                 技能入口（流程与规则）
prompts/                 选题生成 / 评析 / 概念聚类提示词
references/              评析规则、诊断规则、选题来源、局限性说明
scripts/                 入库、抽卡、统计、自检四个脚本
data/journals/<刊名>/    13 刊选题卡、基线、画像（不含原始题录条目）
```

## 局限与声明

- 选题卡由模型从标题 + 摘要抽取，未经全文核对；范畴层为推断标签，置信度见卡内审计字段。抽样校准方法见 `references/limitations.md`。
- 论文题录与摘要的权利归原期刊及作者；"作者"字段为论文公开署名信息。
  本数据集仅供学习与研究使用，请勿用于商业用途。**数据不适用 MIT 许可**，详见 `data/NOTICE.md`。
- 代码以 MIT 许可发布。
