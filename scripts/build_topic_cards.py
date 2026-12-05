#!/usr/bin/env python3
"""build_topic_cards.py —— 条目（标题+摘要+关键词绑定）→ 选题卡 v3 topic_cards.jsonl

原则：标题、摘要、关键词必须作为一个整体输入，禁止拆分；摘要完整输入不截断。
     无摘要的条目用标题+关键词，并强制置信度=低。

用法:
  python3 build_topic_cards.py ../data/journals/法制与社会发展/entries.jsonl
  python3 build_topic_cards.py entries.jsonl --workers 4 --batch 20 --limit 50  # 小样本试跑

模型: deepseek-flash（V4.1-Flash）。Key 读取 ~/.config/deepseek/api_key 或环境变量，
     禁止硬编码。
"""
import argparse, json, os, re, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

API_URL = "https://api.deepseek.com/chat/completions"
KEY_FILE = os.path.expanduser("~/.config/deepseek/api_key")
CARD_VERSION = "v3"
MODEL_ID = "deepseek-flash"

DEPTS = ["刑法", "民商法", "公法", "理论法", "诉讼法", "交叉", "其他"]
SOURCES = ["规范漏洞/冲突", "学说争议", "改革动向", "新现象", "裁判分歧", "比较法", "实证切口"]
OBJECTS = ["具体条文", "制度", "理论命题", "司法实践", "历史文献"]
APPROACHES = ["教义学", "实证", "比较法", "理论思辨", "法律史", "混合"]
PATTERNS = ["陈述式", "论X式", "主副标题冒号式", "破折号副标题式", "问句式", "动宾结尾式"]
ACTIONS = ["提出新说", "修正通说", "反驳某说", "制度设计", "概念厘清", "史料考证",
           "数据发现", "译介评介"]
ROLES = ["研究对象概念", "分析工具概念", "疑似新造概念"]
FUNCS = ["界定事实", "分配权利义务", "分配证明责任", "限制裁判权", "组织裁判理由",
         "设置归责条件", "其他", "无"]

PROMPT_HEAD = """你是法学论文选题分析器。下面每个条目由【标题】【摘要】【关键词】组成，三者是一个整体，必须结合起来理解该论文的选题，禁止只看标题判断。期刊栏目、来源学科分类作为辅助坐标一并参考。

对每个条目输出一张"选题卡"（结构版本 v3），字段定义：

【基础字段】
- id: 条目编号（原样返回）
- 部门法: 刑法/民商法/公法/理论法/诉讼法/交叉/其他（诉讼法含刑诉、民诉；公法含宪法、行政法；理论法含法理、法律史、法律方法论）
- 部门法_次: 次要部门法数组，可为 []
- 问题来源: 从以下多选（1-3个）：规范漏洞/冲突、学说争议、改革动向、新现象、裁判分歧、比较法、实证切口。确实判断不了给 []，不要硬猜
- 研究对象: 具体条文/制度/理论命题/司法实践/历史文献
- 研究进路: 教义学/实证/比较法/理论思辨/法律史/混合
- 核心问题: 一句话，用"某条款/制度/命题 + 怎么适用/怎样设计/何以成立"的句式，不超过50字
- 置信度: 高/中/低（摘要信息充分=高；摘要简略但可判断=中；只能猜=低）

【文本层：原文里直接读得到的，不许编；没有就填"无"或 []】
- 标题句式: 陈述式/论X式/主副标题冒号式/破折号副标题式/问句式/动宾结尾式
- 自述研究对象: 摘要中"本文以X为对象"式自述摘录，没有填"无"
- 自述问题: 摘要中作者明示要回答的问题，没有填"无"
- 自述方法: 摘要中作者明示的方法，没有填"无"
- 涉及法律法规: [{"名称":..., "条款":"第N条 或 未指明条款"}]，摘要明确提到的才列
- 核心命题: 摘要给出的结论一句话，贴着摘要原意写，不得替作者拔高
- 概念总表: 标题/摘要/关键词中真实出现的专业名词性术语（法律名词、理论名词、相邻学科术语），
  不收日常通用词与公文词，不收动词用法，软上限40个，原文没有的不许联想补充

【范畴层：抽象推断，允许多标签】
- 论证动作: 多选：提出新说/修正通说/反驳某说/制度设计/概念厘清/史料考证/数据发现/译介评介
- 主题标签: 3-5个比关键词更上位的抽象范畴词（用于拥挤度统计）
- 核心概念: 从概念总表中选1-3个"离了它论文就写不下去"的概念，宁缺毋滥。
  入选必须同时满足：出现在标题或关键词中；在摘要中被定义、被反复使用或被当作分析框架。
  仅在摘要中顺带提及、服务于论证细节的概念不得入选。
  每个为对象：
  {"概念":..., "角色":"研究对象概念/分析工具概念/疑似新造概念",
   "论证功能":"界定事实/分配权利义务/分配证明责任/限制裁判权/组织裁判理由/设置归责条件/其他",
   "依据":"标题出现/关键词出现/摘要反复出现/摘要中被定义"}
  角色=疑似新造概念 只认"本文提出/笔者称之为"等自定义迹象；
  论证功能仅在摘要可判断时填写，判断不了填"无"，禁止猜测

【审计层】
- 低置信字段: 属于猜测的字段名数组，没有给 []
- 标注冲突: 模型判断与来源学科分类明显不一致时写一句话说明，一致填"无"

输出严格的 JSON 数组，每个元素是一张卡，不要输出任何其他文字。条目如下：

"""

def get_key():
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key and os.path.exists(KEY_FILE):
        key = open(KEY_FILE).read().strip()
    if not key:
        sys.exit("未找到 DeepSeek API Key")
    return key

def call_api(payload_text, key, max_tokens=32000, retries=3):
    body = {
        "model": "deepseek-flash",
        "messages": [
            {"role": "system", "content": "你只输出合法 JSON 数组，不输出解释。"},
            {"role": "user", "content": payload_text},
        ],
        "max_tokens": max_tokens,
        "stream": False,
    }
    req = urllib.request.Request(
        API_URL, data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST")
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.load(r)
            return data["choices"][0]["message"].get("content", "")
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))

def parse_cards(text):
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        raise ValueError("无 JSON 数组")
    return json.loads(m.group(0))

def norm_concepts(raw):
    out = []
    for c in raw if isinstance(raw, list) else []:
        if not isinstance(c, dict) or not c.get("概念"):
            continue
        out.append({
            "概念": str(c["概念"]),
            "角色": c.get("角色") if c.get("角色") in ROLES else "研究对象概念",
            "论证功能": c.get("论证功能") if c.get("论证功能") in FUNCS else "无",
            "依据": str(c.get("依据", "")),
        })
    return out[:5]

def norm_card(c, entry, forced_low=False):
    card = {
        "标题": entry["标题"],
        "结构版本": CARD_VERSION,
        "抽取模型": MODEL_ID,
        "部门法": c.get("部门法", "其他") if c.get("部门法") in DEPTS else "其他",
        "部门法_次": [d for d in c.get("部门法_次", []) if d in DEPTS],
        "问题来源": [s for s in c.get("问题来源", []) if s in SOURCES],
        "研究对象": c.get("研究对象", "制度") if c.get("研究对象") in OBJECTS else "制度",
        "研究进路": c.get("研究进路", "教义学") if c.get("研究进路") in APPROACHES else "教义学",
        "核心问题": str(c.get("核心问题", ""))[:80],
        "置信度": c.get("置信度", "低") if c.get("置信度") in ["高", "中", "低"] else "低",
        # 文本层
        "标题句式": c.get("标题句式") if c.get("标题句式") in PATTERNS else "陈述式",
        "自述研究对象": str(c.get("自述研究对象", "无")),
        "自述问题": str(c.get("自述问题", "无")),
        "自述方法": str(c.get("自述方法", "无")),
        "涉及法律法规": c.get("涉及法律法规", []) if isinstance(c.get("涉及法律法规"), list) else [],
        "核心命题": str(c.get("核心命题", "")),
        "概念总表": [str(x) for x in c.get("概念总表", [])][:40],
        # 范畴层
        "论证动作": [a for a in c.get("论证动作", []) if a in ACTIONS],
        "主题标签": [str(x) for x in c.get("主题标签", [])][:5],
        "核心概念": norm_concepts(c.get("核心概念"))[:3],
        # 审计层
        "低置信字段": [str(x) for x in c.get("低置信字段", [])],
        "标注冲突": str(c.get("标注冲突", "无")),
        "复核状态": "未复核",
    }
    if forced_low:
        card["置信度"] = "低"
        card["摘要缺失"] = True
    return card

def make_payload(batch):
    parts = [PROMPT_HEAD]
    for i, e in batch:
        meta = f"关键词：{e.get('关键词','')}\n期刊栏目：{e.get('期刊栏目','') or '无'}\n来源学科分类：{e.get('学科分类','') or '无'}"
        if e["摘要"]:
            parts.append(f"【{i}】标题：{e['标题']}\n摘要：{e['摘要']}\n{meta}\n")
        else:
            parts.append(f"【{i}】标题：{e['标题']}\n（本条无摘要，仅有标题与关键词，"
                         f"置信度必须为低）\n{meta}\n")
    return "\n".join(parts)

def process_batch(batch, key, entries):
    """batch: [(i, entry), ...]；失败时二分拆分重试。"""
    try:
        text = call_api(make_payload(batch), key)
        cards = parse_cards(text)
        by_id = {int(c.get("id", -1)): c for c in cards}
        result = {}
        for i, e in batch:
            c = by_id.get(i)
            if c is None:
                raise ValueError(f"缺卡片 id={i}")
            result[i] = norm_card(c, e, forced_low=not e["摘要"])
        # 整批 v3 字段全空 = 模型只交了 v1 字段，视为失败触发二分重试
        with_abs = [r for i, r in result.items() if entries[i]["摘要"]]
        if with_abs and all(not r["概念总表"] and not r["核心命题"] for r in with_abs):
            raise ValueError("整批 v3 字段为空（疑似模型降级输出）")
        return result
    except Exception as ex:
        if len(batch) == 1:
            i, e = batch[0]
            sys.stderr.write(f"[warn] id={i} 放弃: {ex}\n")
            return {i: {"标题": e["标题"], "结构版本": CARD_VERSION, "部门法": "其他",
                        "问题来源": [], "研究对象": "制度", "研究进路": "教义学",
                        "核心问题": "", "置信度": "低", "抽取失败": True}}
        mid = len(batch) // 2
        left = process_batch(batch[:mid], key, entries)
        right = process_batch(batch[mid:], key, entries)
        return {**left, **right}

def main():
    p = argparse.ArgumentParser(description="标题+摘要+关键词 → 选题卡 v3")
    p.add_argument("entries", help="entries.jsonl 路径")
    p.add_argument("--batch", type=int, default=20)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--limit", type=int, default=0, help="只处理前 N 条（试跑用）")
    p.add_argument("--resume", action="store_true", help="跳过已有卡片")
    args = p.parse_args()

    entries = [json.loads(l) for l in open(args.entries, encoding="utf-8") if l.strip()]
    if args.limit:
        entries = entries[:args.limit]
    out_path = os.path.join(os.path.dirname(os.path.abspath(args.entries)), "topic_cards.jsonl")

    done = {}
    if args.resume and os.path.exists(out_path):
        for l in open(out_path, encoding="utf-8"):
            c = json.loads(l)
            done[c["_id"]] = c

    todo = [(i, e) for i, e in enumerate(entries) if i not in done]
    print(f"总条目 {len(entries)}，已完成 {len(done)}，待处理 {len(todo)}", flush=True)
    if not todo:
        return

    batches = [todo[k:k + args.batch] for k in range(0, len(todo), args.batch)]
    key = get_key()
    results = dict(done)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(process_batch, b, key, entries): b for b in batches}
        for n, fut in enumerate(as_completed(futs), 1):
            results.update(fut.result())
            print(f"[{n}/{len(batches)}] 累计 {len(results)} 卡，"
                  f"耗时 {time.time()-t0:.0f}s", flush=True)
            with open(out_path, "w", encoding="utf-8") as f:
                for i in sorted(results):
                    card = dict(results[i]); card["_id"] = i
                    f.write(json.dumps(card, ensure_ascii=False) + "\n")
    print(f"完成 → {out_path}", flush=True)

if __name__ == "__main__":
    main()
