#!/usr/bin/env python3
"""topic_check.py —— 法学论文选题机械自检（pass/fail + 警告）

用法:
  python3 topic_check.py "生成式AI服务提供者的个人信息处理者地位认定"
  python3 topic_check.py -f titles.txt        # 每行一个题目，逐个检查
  python3 topic_check.py "题目" --baseline ../data/journals/法制与社会发展/baseline.json

判定:
  FAIL = 硬性失败（空泛无落点 / AI 腔 / 超长超短）
  WARN = 需要人工判断（信号词、拥挤度等）
"""
import argparse, json, os, re, sys

VAGUE_SUFFIX = ["问题研究", "若干问题", "探析", "浅析", "初探", "浅议", "思考", "述评",
                "之我见", "浅谈", "刍议"]
AI_TONE = ["赋能", "抓手", "深度融合", "路径依赖", "闭环", "生态化", "体系化推进",
           "多元共治格局", "协同发力", "提质增效"]
LANDING_PAT = re.compile(r"《[^》]+》第\s*[0-9一二三四五六七八九十百千]+\s*条")
INSTITUTION_WORDS = ["制度", "规则", "条款", "条文", "适用", "构成要件", "解释", "认定",
                     "归责", "责任", "权利", "义务", "效力", "管辖", "程序", "证明",
                     "量刑", "赔偿", "许可", "登记", "备案", "监管"]
# 理论轨道：法理学/法律方法论题目的落点是"理论命题"而非条文
THEORY_WORDS = ["论证", "理论", "思想", "范式", "法理", "价值", "理念", "方法论",
                "解释学", "哲学", "伦理", "逻辑", "话语", "知识", "传统", "文化",
                "事实", "推理", "修辞"]

def track_of(t: str, has_article: bool, inst_hits: list) -> str:
    """教义学轨道：有条文或制度术语；理论轨道：有理论术语；否则未定。"""
    if has_article or inst_hits:
        return "教义学"
    if [w for w in THEORY_WORDS if w in t]:
        return "理论"
    return "未定"

def check(title: str, baseline: dict | None = None):
    fails, warns = [], []
    t = title.strip()
    if not t:
        return ["题目为空"], []
    L = len(t)
    if L < 8:
        fails.append(f"过短（{L} 字 < 8）：不像论文题目")
    if L > 40:
        warns.append(f"偏长（{L} 字 > 40）：考虑主副标题拆分")

    for w in AI_TONE:
        if w in t:
            fails.append(f"AI 腔/公文腔词：「{w}」")

    for w in VAGUE_SUFFIX:
        if t.endswith(w) or (w in t and len(t) <= 20 and not LANDING_PAT.search(t)):
            warns.append(f"空泛信号词「{w}」：过泛风险，需落到具体条文或制度")

    has_article = bool(LANDING_PAT.search(t))
    inst_hits = [w for w in INSTITUTION_WORDS if w in t]
    track = track_of(t, has_article, inst_hits)
    if track == "未定":
        fails.append("无落点：既无具体条文/制度术语，也无理论命题指向"
                     "——「XX 带来挑战」式选题打回")
    elif track == "理论":
        warns.append("理论轨道题目：落点应为明确理论命题（“对 X 命题的证成/反驳”），"
                     "评析时检查命题是否清晰、有无新材料或新分歧支撑，"
                     "不适用条文落点规则")

    if baseline:
        hot = {x["关键词"]: x for x in baseline.get("keyword_trends", [])}
        for kw, info in hot.items():
            if len(kw) >= 2 and kw in t and info["拥挤信号"] == "升温":
                warns.append(f"拥挤度：主词「{kw}」在《{baseline['journal']}》近三年升温"
                             f"（{info['近三年篇次']} 篇次，占比变化 {info['占比变化']}pp）"
                             "——评析时应扣分并说明")
    return fails, warns

def main():
    p = argparse.ArgumentParser(description="选题机械自检")
    p.add_argument("title", nargs="?", help="题目")
    p.add_argument("-f", "--file", help="题目列表文件，每行一个")
    p.add_argument("--baseline", help="baseline.json 路径，启用拥挤度检查")
    args = p.parse_args()

    titles = []
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            titles = [l.strip() for l in f if l.strip()]
    elif args.title:
        titles = [args.title]
    else:
        p.error("需要题目或 -f 文件")

    baselines = []
    if args.baseline:
        import glob as _glob
        paths = ([args.baseline] if os.path.isfile(args.baseline)
                 else sorted(_glob.glob(os.path.join(args.baseline, "*", "baseline.json"))))
        for bp in paths:
            with open(bp, encoding="utf-8") as f:
                baselines.append(json.load(f))

    exit_code = 0
    for t in titles:
        fails, warns = [], []
        for b in baselines or [None]:
            f_, w_ = check(t, b)
            fails, warns = fails + f_, warns + w_
        status = "FAIL" if fails else ("WARN" if warns else "PASS")
        if fails:
            exit_code = 1
        print(f"[{status}] {t}")
        for x in fails:
            print(f"  ✗ {x}")
        for x in warns:
            print(f"  ! {x}")
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
