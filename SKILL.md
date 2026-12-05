---
name: law-topic-selection
description: 中文法学论文选题技能（生成选题 + 评析选题）。基于 13 种权威法学期刊 12503 条真实语料（2016–2026，含法学研究、中国法学、中外法学、法学、法学家、政法论坛、法律科学、法学评论、现代法学、法商研究、当代法学、法制与社会发展、清华法学）计算标题句式、学科分布、热词拥挤度与作者构成基线；从七个取景框（规范漏洞/学说争议/改革动向/新现象/裁判分歧/比较法/实证）生成候选选题，并按固定 8 项输出评析用户选题（可行性评分、真正问题、四过诊断、5 个改良版本、论证路径、必检清单、5 个质疑点、材料清单）。适用于"帮我想法学论文选题""这个题目能不能写""法学论文选题评析/评估""论文题目太大怎么办""法学开题""论文选题太泛"等场景。不做法律咨询、文书起草、案例分析代理、司考辅导、法律翻译。
---

# 法学论文选题

## 反幻觉与反范围（先于一切流程）

1. **不编造**条文内容、案号、页码、文献出处；一切具体引用标 **"需核查"**。
2. 核实工具固定为：国家法律法规数据库 flk.npc.gov.cn、裁判文书网、最高法官网、知网/万方。
3. **不做**法律咨询、文书起草（诉状/合同/律师函）、案例分析代理、司考辅导、法律翻译。
   用户提出这些需求时明确拒绝并引导回合规场景。
4. 规则分三级：[语料]（可复算）/ [规范]（需核查现行有效性）/ [建议]（经验规则）。
   没出处的判断只能写成"建议"。

## 两大功能

- **生成选题**：有方向没题目时用。七取景框 → 5–8 个候选，每个标注
  【取景框角度 + 落点条文/制度 + 一句话问题 + 拥挤度】。细则见
  `references/topic-sources.md`，模板见 `prompts/topic-generation.md`。
- **评析选题**：有题目想判断值不值得写时用。固定 **8 项输出**（评分/真正问题/
  四过诊断/5 改良版/论证路径/必检清单/5 质疑点/材料清单），缺项即不合格。
  细则见 `references/evaluation-rubric.md`，模板见 `prompts/topic-evaluation.md`。

选题是写作之前的第一步：**本 skill 不产出正文**。用户选定题目后转入写作 skill
（如 law-paper-writing）。

## 核心概念：选题 ≠ 题目

**选题卡（TopicCard）是选题的唯一权威表示，题目+摘要只是它的观测值。**
卡片字段：部门法 / 问题来源（多标签）/ 研究对象（具体条文·制度·理论命题）/
研究进路 / 核心问题（一句话）/ 置信度。

- 期刊偏好 = 选题卡字段上的分布（范畴匹配），不是标题词面匹配。
  拥挤度统计前先做概念归并（异词同问题），按问题簇算，模板见
  `prompts/concept-clustering.md`。
- 生成：先造卡，再把卡渲染成题目；候选必须过张力检验（两种相互竞争的解释）
  和可反驳闸门（命题能被材料反驳），详见 `prompts/topic-generation.md`。
- 评析：用户的题目+摘要先抽成卡再评析；
  只有题目没有摘要时明确说明判断依据变弱。
- 评分分离：**选题分**（卡的范畴与匹配）与**题目分**（标题是否准确表达卡）独立。

## 工作流

**生成流程**
1. 问清方向（部门法/主题）与目标类型（C 刊/学位论文/课程论文）。
2. 读 `data/journals/*/baseline.json`：topic_card_stats 做范畴匹配，keyword_trends 做拥挤度。
3. 按七取景框生成候选卡（裁判分歧优先，比较法只作配料），再渲染成题目。
4. 每个候选过落地句式："某条款在某类案件中怎么适用" 或 "某制度应当怎样设计"。
5. 逐个跑 `topic_check.py`，FAIL 的修改或替换后交付。

**评析流程**
1. 先问目标刊：有目标刊就声明当前基线是否匹配该刊偏好，不匹配时拥挤度结论降权。
2. 跑 `topic_check.py` 拿机械判定（双轨道：教义学看条文落点，理论看命题清晰度）。
3. 按 8 项输出评析；评分先扣分再加分，扣分必须有理由，禁止只给鼓励。
4. 拥挤度：题目主词命中基线"升温"关键词 → −1 分并写明依据；
   未命中不加分，提示单刊样本局限。
5. 改良版本参照 `references/diagnosis-rules.md` 的标题形态（陈述式 53.6% 为常态，
   问句式仅 1.0%，慎用）。

## 脚本

```bash
python3 scripts/topic_check.py "题目" --baseline data/journals   # 自检 pass/fail + 拥挤度
python3 scripts/build_baseline.py 条目.xls --journal 刊名         # 新刊入库第 1 步：清洗+词面基线
python3 scripts/build_topic_cards.py data/journals/刊名/entries.jsonl  # 第 2 步：DeepSeek 抽卡
python3 scripts/cards_baseline.py data/journals/刊名             # 第 3 步：范畴分布统计
```

- `topic_check.py`：无落点/AI 腔 → FAIL；空泛信号词、拥挤度 → WARN。
  支持 `-f 题目列表.txt` 批量；`--baseline` 可给目录（自动汇总多刊）或单个 json。
- `build_baseline.py`：支持期刊目录 xls/xlsx 导出、csv、jsonl；按标题去重；
  产出 entries.jsonl + baseline.json + profile.md 到 `data/journals/<刊名>/`。
- `build_topic_cards.py`：**标题+摘要绑定输入 DeepSeek，禁止拆分**；无摘要条目
  用标题+关键词且强制低置信度。支持 `--resume` 断点续跑、`--limit` 试跑、
  `--workers` 并发。失败自动二分重试，产出 topic_cards.jsonl。
- `cards_baseline.py`：选题卡 → 范畴分布（写回 baseline.json 与 profile.md）。

## 数据

`data/journals/<刊名>/`：13 刊共 12503 条（2016–2026），每刊 entries.jsonl 原始条目、
topic_cards.jsonl 选题卡（DeepSeek 抽取）、baseline.json 统计基线（词面 + 范畴两层）、
profile.md 可读画像。**新增期刊：build_baseline.py → build_topic_cards.py →
cards_baseline.py 三步入库，代码零改动。**

## DeepSeek 调用约定

封装脚本：`deepseek.py（任意 OpenAI 兼容客户端封装，仓库不附带，需自行准备）`
Key 自动读取 `~/.config/deepseek/api_key`，**任何文件不得硬编码 Key**。
默认模型 `deepseek-flash`（V4.1-Flash，1M 上下文）。

```bash
python3 <deepseek.py 路径> "任务"                 # 直接提问
python3 <deepseek.py 路径> -f 材料.txt -o 输出.md  # 文件进文件出
```

- **分工**：批量活派给 DeepSeek（条目摘要归类、热词抽取、批量生成候选）；
  本 agent 拆任务、写指令、**验收**。DeepSeek 输出必须过反幻觉核查，
  法条案号一律标"需核查"，未经核实不得交付。
- **计费敏感**：批量任务合并成一次调用；长任务注意 max_tokens。

## 参考文件

- `references/topic-sources.md`：七取景框、裁判分歧方法论、落地句式、生成纪律
- `references/diagnosis-rules.md`：四过判定、信号词表、标题形态参照 [语料]
- `references/evaluation-rubric.md`：评分口径、8 项逐项要求、拥挤度扣分操作
- `references/limitations.md`：证据分级、六条局限、扩容方式
- `references/deep-reading-cards.md`：精读卡（全文阶段）：证据卡/概念对照表/
  问题备忘录——有全文才制作，与条目卡并存
- `prompts/topic-generation.md`、`prompts/topic-evaluation.md`：六段式可复制模板
- `prompts/concept-clustering.md`：概念归并模板（异词同问题，拥挤度统计前置）
