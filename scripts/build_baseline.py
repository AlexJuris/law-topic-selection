#!/usr/bin/env python3
"""build_baseline.py —— 期刊条目 → entries.jsonl + baseline.json + profile.md

用法:
  python3 build_baseline.py <条目文件...> --journal 法制与社会发展 [--out ../data/journals]
  python3 build_baseline.py 目录列表.xls --journal 法制与社会发展
  python3 build_baseline.py entries.jsonl --journal 法制与社会发展   # 已清洗数据重建基线

支持输入: .xls/.xlsx（题录表格，自动识别表头行）、.csv、.jsonl
识别字段: 标题 期刊名称 期刊年份 期号 作者 作者单位 摘要 学科分类 专题分类 关键词
产出四样统计: 标题句式基线 / 选题方向分布 / 热词时间趋势 / 作者构成
注意: 问题来源归类是关键词启发式，结果标注 heuristic，属于[建议]级证据。
"""
import argparse, glob, json, os, re, sys
from collections import Counter, defaultdict

# ---------- 标题句式 ----------
def title_pattern(t: str) -> str:
    if re.match(r"^(论|试论|刍议|略论|再论|也论)", t):
        return "论X式"
    if "：" in t or ":" in t:
        return "主副标题冒号式"
    if "——" in t:
        return "破折号副标题式"
    if "？" in t or "?" in t:
        return "问句式"
    if re.search(r"研究$|探析$|分析$|考察$|反思$|重构$|建构$|完善$", t):
        return "动宾结尾式"
    return "陈述式"

# ---------- 问题来源启发式归类 ----------
SOURCE_RULES = [
    ("裁判分歧", ["裁判", "判决", "案例", "类案", "同案", "判例", "司法实践", "指导性案例"]),
    ("学说争议", ["学说", "争议", "通说", "之争", "分歧", "论争", "检讨", "批判", "质疑"]),
    ("改革动向", ["修法", "立法", "改革", "试点", "草案", "法典", "修订", "制定"]),
    ("新现象", ["人工智能", "算法", "大数据", "数据", "数字", "平台", "区块链",
              "个人信息", "自动化", "生成式", "网络", "智能", "深度合成", "元宇宙"]),
    ("规范漏洞/冲突", ["漏洞", "冲突", "空白", "缺位", "困境", "不足", "完善", "缺陷", "失灵"]),
    ("比较法", ["域外", "比较", "德国", "美国", "日本", "欧盟", "英国", "法国", "移植", "借鉴"]),
    ("实证切口", ["实证", "样本", "统计", "调研", "田野", "问卷", "测量"]),
]

def classify_source(title: str, abstract: str, keywords: str) -> str:
    text = f"{title} {keywords} {abstract[:120]}"
    hits = [(name, sum(1 for w in words if w in text)) for name, words in SOURCE_RULES]
    hits = [(n, c) for n, c in hits if c > 0]
    if not hits:
        return "未识别"
    hits.sort(key=lambda x: -x[1])
    return hits[0][0]

# ---------- 读取 ----------
FIELDS = ["标题", "期刊名称", "期刊年份", "期号", "作者", "作者单位",
          "摘要", "学科分类", "专题分类", "关键词"]

def read_xls(path):
    import pandas as pd
    raw = pd.read_excel(path, header=None)
    header_row = None
    for i in range(min(6, len(raw))):
        if "标题" in [str(v) for v in raw.iloc[i].tolist()]:
            header_row = i
            break
    if header_row is None:
        raise ValueError(f"{path}: 找不到表头行")
    df = pd.read_excel(path, header=header_row)
    return df.to_dict("records")

def read_csv(path):
    import pandas as pd
    return pd.read_csv(path).to_dict("records")

def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def clean(rec):
    out = {}
    for k in FIELDS:
        v = rec.get(k, "")
        if v is None or (isinstance(v, float) and v != v):
            v = ""
        v = str(v).strip()
        if k == "期刊年份":
            m = re.search(r"\d{4}", v)
            v = m.group(0) if m else ""
        out[k] = v
    return out

def load_entries(paths):
    files = []
    for p in paths:
        files.extend(glob.glob(p) if any(c in p for c in "*?[") else [p])
    entries, seen = [], set()
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        recs = (read_jsonl(f) if ext == ".jsonl" else
                read_csv(f) if ext == ".csv" else read_xls(f))
        for r in recs:
            e = clean(r)
            if not e["标题"] or e["标题"] == "标题":
                continue
            if e["标题"] in seen:      # 按标题去重
                continue
            seen.add(e["标题"])
            entries.append(e)
    return entries

# ---------- 统计 ----------
def build(entries, journal):
    n = len(entries)
    years = Counter(e["期刊年份"] for e in entries if e["期刊年份"])
    all_years = sorted(years)
    recent = set(all_years[-3:]) if len(all_years) > 3 else set(all_years)

    title_pat = Counter(title_pattern(e["标题"]) for e in entries)
    title_lens = [len(e["标题"]) for e in entries]
    dept = Counter(e["学科分类"] or "未标注" for e in entries)
    source = Counter(classify_source(e["标题"], e["摘要"], e["关键词"]) for e in entries)

    kw_year = defaultdict(Counter)
    for e in entries:
        kws = re.split(r"[;；,，]", e["关键词"])
        for kw in kws:
            kw = kw.strip()
            if kw and len(kw) <= 15:
                kw_year[e["期刊年份"]][kw] += 1

    kw_recent, kw_early = Counter(), Counter()
    for y, c in kw_year.items():
        (kw_recent if y in recent else kw_early).update(c)
    trends = []
    for kw, rc in kw_recent.most_common(40):
        if rc < 3:
            continue
        ec = kw_early.get(kw, 0)
        r_total = sum(kw_recent.values()) or 1
        e_total = sum(kw_early.values()) or 1
        delta = rc / r_total - ec / e_total
        trends.append({"关键词": kw, "近三年篇次": rc, "此前篇次": ec,
                       "占比变化": round(delta * 100, 2),
                       "拥挤信号": "升温" if delta > 0.003 else "平稳"})

    solo = sum(1 for e in entries
               if e["作者"] and not re.search(r"[;；,，、]", e["作者"]))
    has_author = sum(1 for e in entries if e["作者"])

    baseline = {
        "journal": journal,
        "entry_count": n,
        "years": dict(sorted(years.items())),
        "abstract_coverage": round(sum(1 for e in entries if e["摘要"]) / n, 3),
        "title_patterns": {k: {"count": v, "pct": round(v / n * 100, 1)}
                           for k, v in title_pat.most_common()},
        "title_length": {"min": min(title_lens), "max": max(title_lens),
                         "mean": round(sum(title_lens) / n, 1)},
        "departments": dict(dept.most_common()),
        "problem_sources_heuristic": {k: {"count": v, "pct": round(v / n * 100, 1)}
                                      for k, v in source.most_common()},
        "keyword_trends": trends,
        "authors": {
            "有独作/合著信息的条目": has_author,
            "独作": solo,
            "独作率": round(solo / has_author, 3) if has_author else None,
            "说明": "原始条目字段不含职称/身份，无法计算学生一作占比，见 limitations.md",
        },
    }
    return baseline

def render_profile(b):
    lines = [f"# 《{b['journal']}》画像（脚本生成，可人工修订）", "",
             f"- 条目数：{b['entry_count']}（按标题去重）",
             f"- 年份覆盖：{', '.join(b['years'])}",
             f"- 摘要覆盖率：{b['abstract_coverage']*100:.0f}%", "",
             "## 标题句式 [语料]", ""]
    for k, v in b["title_patterns"].items():
        lines.append(f"- {k}：{v['pct']}%（{v['count']} 篇）")
    lines += ["", f"标题长度：均值 {b['title_length']['mean']} 字，"
              f"区间 {b['title_length']['min']}–{b['title_length']['max']} 字", "",
              "## 学科分布（原始条目标注）[语料]", ""]
    for k, v in list(b["departments"].items())[:15]:
        lines.append(f"- {k}：{v} 篇")
    lines += ["", "## 问题来源分布（关键词启发式，[建议] 级证据）", ""]
    for k, v in b["problem_sources_heuristic"].items():
        lines.append(f"- {k}：{v['pct']}%（{v['count']} 篇）")
    lines += ["", "## 热词趋势（近三年 vs 此前）[语料]", "",
              "| 关键词 | 近三年篇次 | 此前篇次 | 占比变化(pp) | 信号 |",
              "|---|---|---|---|---|"]
    for t in b["keyword_trends"][:20]:
        lines.append(f"| {t['关键词']} | {t['近三年篇次']} | {t['此前篇次']} "
                     f"| {t['占比变化']} | {t['拥挤信号']} |")
    lines += ["", "## 作者构成 [语料]", "",
              f"- 独作率：{b['authors']['独作率']}（{b['authors']['独作']}/"
              f"{b['authors']['有独作/合著信息的条目']}）",
              f"- {b['authors']['说明']}", "",
              "拥挤度用法：评析选题时，题目主词命中上表\"升温\"关键词的，",
              "在可行性评分中扣分并说明；未命中不等于不拥挤（单刊样本，见 limitations.md）。"]
    return "\n".join(lines) + "\n"

def main():
    p = argparse.ArgumentParser(description="期刊条目 → 基线统计与画像")
    p.add_argument("inputs", nargs="+", help="条目文件（xls/xlsx/csv/jsonl，可多个）")
    p.add_argument("--journal", required=True, help="期刊名（不带书名号）")
    p.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                 "..", "data", "journals"))
    args = p.parse_args()

    entries = load_entries(args.inputs)
    if not entries:
        sys.exit("没有读到任何条目")
    baseline = build(entries, args.journal)

    outdir = os.path.join(args.out, args.journal)
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entries.jsonl"), "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    with open(os.path.join(outdir, "baseline.json"), "w", encoding="utf-8") as f:
        json.dump(baseline, f, ensure_ascii=False, indent=2)
    with open(os.path.join(outdir, "profile.md"), "w", encoding="utf-8") as f:
        f.write(render_profile(baseline))
    print(f"OK: {len(entries)} 条 → {outdir}/ (entries.jsonl, baseline.json, profile.md)")

if __name__ == "__main__":
    main()
