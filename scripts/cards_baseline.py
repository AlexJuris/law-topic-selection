#!/usr/bin/env python3
"""cards_baseline.py —— 选题卡 → 范畴分布统计（期刊偏好 = 卡的分布，不是词的分布）

用法:
  python3 scripts/cards_baseline.py data/journals/法制与社会发展

读取 topic_cards.jsonl，产出：
  - baseline.json 增加 "topic_card_stats" 字段（部门法/问题来源/研究对象/研究进路分布 +
    置信度构成）
  - profile.md 追加/重写 "选题范畴分布（基于选题卡）" 一节
"""
import json, os, sys
from collections import Counter

def main(journal_dir):
    cards_path = os.path.join(journal_dir, "topic_cards.jsonl")
    cards = [json.loads(l) for l in open(cards_path, encoding="utf-8") if l.strip()]
    n = len(cards)
    if not n:
        sys.exit("没有选题卡")

    dept = Counter(c["部门法"] for c in cards)
    obj = Counter(c["研究对象"] for c in cards)
    appr = Counter(c["研究进路"] for c in cards)
    conf = Counter(c["置信度"] for c in cards)
    src = Counter()
    for c in cards:                       # 多标签：分母为条目数
        for s in c["问题来源"]:
            src[s] += 1
    no_src = sum(1 for c in cards if not c["问题来源"])
    failed = sum(1 for c in cards if c.get("抽取失败"))

    stats = {
        "card_count": n,
        "抽取失败": failed,
        "置信度构成": {k: round(v / n, 3) for k, v in conf.most_common()},
        "部门法": {k: {"count": v, "pct": round(v / n * 100, 1)} for k, v in dept.most_common()},
        "研究对象": {k: {"count": v, "pct": round(v / n * 100, 1)} for k, v in obj.most_common()},
        "研究进路": {k: {"count": v, "pct": round(v / n * 100, 1)} for k, v in appr.most_common()},
        "问题来源_多标签": {k: {"count": v, "pct": round(v / n * 100, 1)} for k, v in src.most_common()},
        "问题来源为空": {"count": no_src, "pct": round(no_src / n * 100, 1)},
        "说明": "由 deepseek-flash 对标题+摘要整体抽取；问题来源为多标签，占比之和>100%；"
               "低置信度卡片的归类仅供方向参考。",
    }

    bp = os.path.join(journal_dir, "baseline.json")
    baseline = json.load(open(bp, encoding="utf-8"))
    baseline["topic_card_stats"] = stats
    json.dump(baseline, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    pp = os.path.join(journal_dir, "profile.md")
    profile = open(pp, encoding="utf-8").read()
    marker = "## 选题范畴分布（基于选题卡）"
    if marker in profile:
        profile = profile[:profile.index(marker)]
    lines = ["", marker, "",
             f"选题卡 {n} 张（抽取失败 {failed}）。{stats['说明']}", "",
             f"置信度：{stats['置信度构成']}", "",
             "### 部门法", ""]
    lines += [f"- {k}：{v['pct']}%" for k, v in stats["部门法"].items()]
    lines += ["", "### 研究对象（双轨道落点）", ""]
    lines += [f"- {k}：{v['pct']}%" for k, v in stats["研究对象"].items()]
    lines += ["", "### 研究进路", ""]
    lines += [f"- {k}：{v['pct']}%" for k, v in stats["研究进路"].items()]
    lines += ["", "### 问题来源（多标签）", ""]
    lines += [f"- {k}：{v['pct']}%" for k, v in stats["问题来源_多标签"].items()]
    lines += ["", f"- 无法判断来源：{stats['问题来源为空']['pct']}%", "",
              "匹配用法：候选选题先抽成卡，再与以上分布比较——范畴匹配优先于标题词面匹配。"]
    open(pp, "w", encoding="utf-8").write(profile.rstrip() + "\n" + "\n".join(lines) + "\n")
    print(f"OK: {n} 卡 → {bp} / {pp}")
    print(json.dumps({k: stats[k] for k in ["置信度构成", "部门法", "研究进路"]},
                     ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main(sys.argv[1])
