# -*- coding: utf-8 -*-
"""学习科学模块：间隔复习计划 + 闭卷自测

依据：
  - Dunlosky et al. 2013 (PSPI)：十种学习法里只有「练习测试」与「分散练习」属高效用
  - Karpicke & Roediger 2008 (Science)：重复提取比重复阅读的长期保持更好
  - Rohrer：交错练习对迁移有效

产出：
  10_复习计划.md    30 天间隔复习表（按章节真题占比加权）
  11_闭卷自测.html  填空 + 问答，答案折叠；另附「交错卷」把不同章的题混排
"""
import csv
import glob
import json
import os
import random
import re

BASE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(BASE, "kb")
OUT = os.path.join(BASE, "输出")
os.makedirs(OUT, exist_ok=True)

INTERVALS = [1, 2, 3, 5, 7, 10, 14, 20, 30]   # 复习节点（天）
DAYS = 30


def load():
    chs = []
    for p in sorted(glob.glob(os.path.join(KB, "ch*.json"))):
        with open(p, encoding="utf-8") as f:
            chs.append(json.load(f))
    chs.sort(key=lambda c: c["chapter"])
    detail = {}
    dp = os.path.join(KB, "detail.json")
    if os.path.exists(dp):
        with open(dp, encoding="utf-8") as f:
            detail = json.load(f)
    return chs, detail


def chapter_share():
    """读真题分类，得各章占比；缺失则等权。"""
    p = os.path.join(OUT, "_真题分类.csv")
    share = {}
    if os.path.exists(p):
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        tot = len(rows) or 1
        for r in rows:
            k = r["章节"]
            if k.isdigit():
                share[k] = share.get(k, 0) + 1
        share = {k: v / tot for k, v in share.items()}
    return share


def points(chs):
    for c in chs:
        for s in c["sections"]:
            for p in s["points"]:
                yield c, s, p


# ---------------------------------------------------------------- 10 复习计划
def gen_plan(chs, share):
    total_w = sum(share.get(str(c["chapter"]), 1.0 / len(chs)) for c in chs) or 1
    weights = {c["chapter"]: share.get(str(c["chapter"]), 1.0 / len(chs)) / total_w for c in chs}

    L = ["# 30 天间隔复习计划", "",
         "> 依据：Dunlosky et al. (2013) 综述指出，十种常见学习法中只有「练习测试」与「分散练习」"
         "被评为高效用；Karpicke & Roediger (2008) 进一步证明「提取」本身比反复阅读更能形成长期记忆。",
         "> 本表按各章**真题占比**分配时间，并把复习节点做成 1/2/3/5/7/10/14/20/30 天的间隔。", "",
         "## 各章时间权重（按真题占比）", "",
         "| 章 | 真题占比 | 建议投入占比 |", "|---|---|---|"]
    for c in chs:
        w = weights[c["chapter"]]
        L.append("| 第%d章 %s | %.1f%% | %.0f%% |"
                 % (c["chapter"], c["title"], w * 100, w * 100))
    L += ["", "## 每日安排", "",
          "| 天 | 主任务（新学） | 到期复习 | 用时 |", "|---|---|---|---|"]

    # 新学顺序：按权重从高到低，每章两天
    order = sorted(chs, key=lambda c: -weights[c["chapter"]])
    seq = []
    for c in order:
        seq.append((c, "精读 + 符号表"))
        seq.append((c, "闭卷自测 + 错题"))
    for d in range(1, DAYS + 1):
        item = seq[(d - 1) % len(seq)]
        c, task = item
        # 到期复习：今天减去各间隔
        due = []
        for iv in INTERVALS:
            k = d - iv
            if k >= 1:
                due.append(seq[(k - 1) % len(seq)][0]["chapter"])
        due = sorted(set(due))
        due_txt = "、".join("第%d章" % x for x in due) or "—"
        mins = 60 if weights[c["chapter"]] >= 0.15 else 40
        L.append("| D%02d | 第%d章 %s（%s） | %s | %d 分钟 |"
                 % (d, c["chapter"], c["title"], task, due_txt, mins))

    L += ["", "## 三个循环节点", "",
          "- **D07 / D14 / D21**：各做一次「交错卷」（`11_闭卷自测.html` 的下半部分），"
          "把不同章的题混排，检验你能否在无提示下判断该用哪个公式。",
          "- **D30**：只看错题与易错点清单，不再通读。",
          "- 每天结束前 3 分钟：把当天答错的点补回 `kb/detail.json` 的 `pitfall` 字段——"
          "错题回填比再读一遍有效。", "",
          "## 为什么这样排", "",
          "1. **分散**：同一内容在 1/2/3/5/7/10/14/20/30 天重复出现，而不是集中在一天。",
          "2. **提取**：每次复习都先做闭卷自测（填空/问答），再看答案，而不是先看资料。",
          "3. **交错**：D07/D14/D21 用混排卷，训练「识别题型」的能力，避免只会做同章题。",
          "4. **权重**：真题占比高的章投入更多天数，低频章只保底两轮。"]
    p = os.path.join(OUT, "10_复习计划.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return p


# ---------------------------------------------------------------- 11 闭卷自测
CSS = """
body{margin:0;padding:26px 18px 60px;background:#0f1115;color:#e6e8ee;
 font-family:-apple-system,"Microsoft YaHei UI","Segoe UI",sans-serif;line-height:1.7}
.wrap{max-width:1000px;margin:0 auto}
h1{font-size:26px;color:#7cc4ff;margin:0 0 4px}
h2{font-size:20px;margin:34px 0 10px;padding-left:10px;border-left:4px solid #2f6feb}
h3{font-size:15px;color:#9fd0ff;margin:16px 0 6px}
.sub{color:#8b93a7;font-size:13px;margin-bottom:16px}
.bar{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}
button{background:#1d2330;color:#cfd6e4;border:1px solid #2b3444;border-radius:8px;
 padding:6px 14px;cursor:pointer;font-size:13px}
button:hover{border-color:#3b82f6;color:#fff}
.q{background:#171a21;border:1px solid #232833;border-radius:10px;padding:12px 16px;margin:8px 0;cursor:pointer}
.q .ans{display:none;color:#9ff0c6;margin-top:8px;font-size:14px;border-top:1px dashed #2a3342;padding-top:8px}
.q.open .ans{display:block}
.q .tag{white-space:nowrap;font-size:11px;padding:1px 7px;border-radius:8px;background:#1c2331;color:#8fb8ff;margin-left:8px}
.foot{color:#5d6577;font-size:12px;margin-top:40px;border-top:1px solid #1e232d;padding-top:12px}
"""

JS = """
function toggle(el){ el.classList.toggle('open'); }
function all(on){ document.querySelectorAll('.q').forEach(function(q){
  if(on) q.classList.add('open'); else q.classList.remove('open'); }); }
"""




def mathml(latex):
    """LaTeX → MathML（离线）；失败则原样返回。"""
    try:
        from latex2mathml.converter import convert
        return convert(latex)
    except Exception:
        return latex

TERM_RE = re.compile(r"^([\u4e00-\u9fffA-Za-zα-ωδΔη\s]{2,14}?)(是|指(?![标数导南出])|为(?![了何])|有三种|可分为|包括|由)")


def term_of(title):
    """从标题里取术语：去括号、去「定义/公式/的表达」等尾巴。"""
    t = re.sub(r"（[^）]*）", "", title).strip()
    t = re.sub(r"(的定义|定义|的含义|公式|两种表达|三种.*|及其.*|与.*特性)$", "", t).strip()
    t = re.sub(r"[的之]$", "", t).strip()
    return t


def pick_blank(title, d):
    """只在「句首主语 + 是/指/为/有三种/：」的场景挖空，保证补全后是一句通顺的话。"""
    txt = d.get("def") or ""
    if not txt:
        return None
    m = TERM_RE.match(txt)
    if m:
        term = m.group(1).strip()
        if 1 < len(term) <= 14:
            return txt.replace(term, "______", 1), term
    return None


def ask_definition(title, d, i):
    """问答：按标题类型与序号轮换问法，避免 400 多题一个句式。"""
    name = term_of(title) or title
    txt = (d.get("def") or "")
    if re.search(r"(公式|计算式|表达式)", title):
        return "写出「%s」的表达式，并说明各符号的含义与单位。" % name
    if re.search(r"(三种|两类|三方面|指标|构成|分类)", title):
        return "「%s」包括哪几项？各衡量什么？" % name
    if re.search(r"(方法|步骤|如何|怎么|求|计算|分析|比较|选择|匹配|提高|改善)", title):
        return "「%s」的思路是什么？大致分几步？" % name
    variants = (
        "什么是「%s」？请用一句话说清它的边界。" % name,
        "「%s」指的是什么？关键限定条件有哪些？" % name,
        "请说明「%s」的含义与适用条件。" % name,
        "「%s」怎么理解？用自己的话讲一遍。" % name,
    )
    return variants[i % len(variants)]


def ask_symbol(sy):
    unit = sy[2] if len(sy) > 2 else ""
    return "符号「%s」代表哪个量？单位/取值范围是什么？" % sy[0]


CSS_EXTRA = """
.num{display:inline-block;min-width:26px;color:#7cc4ff;font-weight:700;font-size:12.5px}
.q .ans .lbl{color:#7f8899;font-size:11.5px;margin-right:6px}
.q .blank{color:#9fd0ff;letter-spacing:1px}
.freq{display:inline-block;margin-left:8px;padding:1px 7px;border-radius:6px;font-size:11.5px;font-weight:600;white-space:nowrap}
.freq.f1{background:#7f1d1d;color:#fecaca}
.freq.f2{background:#7c2d12;color:#fed7aa}
.freq.f3{background:#1e3a5f;color:#bfdbfe}
.freq.f4{background:#1f2937;color:#d1d5db}
.legend{color:#8b93a7;font-size:12.5px;margin:8px 0 4px;line-height:2}
"""




def exam_counts():
    """从 _知识点真题对应.csv 统计每个知识点匹配到的真题条数。"""
    import csv
    fp = os.path.join(OUT, "_知识点真题对应.csv")
    if not os.path.exists(fp):
        return {}
    seen = {}
    for r in csv.DictReader(open(fp, encoding="utf-8-sig")):
        k = r.get("知识点ID") or ""
        num = (r.get("真题编号") or "").strip()
        if k:
            seen.setdefault(k, set()).add(num or id(r))
    return {k: len(v) for k, v in seen.items()}


def gen_quiz(chs, detail):
    ecnt = exam_counts()
    items = []      # (chapter, kind, question, answer, freq, n_exam)
    for c, s, p in points(chs):
        d = detail.get(p["id"], {})
        b = pick_blank(p["title"], d)
        _f = p.get("freq", "")
        _n = ecnt.get(p["id"], 0)
        if b:
            items.append((c["chapter"], "填空",
                          "补全下面这句话（横线处填一个术语）：<br/>"
                          '<span class="blank">%s</span>' % b[0],
                          "空处应填「%s」。<br/>完整表述：%s" % (b[1], d.get("def", "")), _f, _n))
        if d.get("def") or d.get("formula"):
            q = ask_definition(p["title"], d, len(items))
            syms = "；".join("%s：%s（%s）" % (s[0], s[1], s[2]) if len(s) > 2 else
                             "%s：%s" % (s[0], s[1]) for s in (d.get("symbols") or []))
            if d.get("formula"):
                blocks = []
                if d.get("def"):
                    blocks.append(d["def"])
                blocks.append("公式：%s" % mathml(d["formula"]))
                if syms:
                    blocks.append("符号：%s" % syms)
                ans = "<br/>".join(blocks)
            else:
                ans = d.get("def", "")
            items.append((c["chapter"], "问答", q, ans, _f, _n))
        for sy in (d.get("symbols") or [])[:2]:
            unit = sy[2] if len(sy) > 2 else ""
            items.append((c["chapter"], "符号", ask_symbol(sy),
                          "%s%s" % (sy[1], ("，单位/取值：%s" % unit) if unit else ""), _f, _n))

    h = ["<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
         "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
         "<title>闭卷自测</title><style>%s%s</style></head><body><div class=\"wrap\">" % (CSS, CSS_EXTRA),
         "<h1>闭卷自测</h1>",
         "<div class=\"sub\">先在心里作答，再点开看答案；共 %d 题。"
         "依据：Karpicke &amp; Roediger (2008) —— 提取练习比重复阅读更能形成长期记忆。</div>" % len(items),
         '<div class="legend">考频标注：'
         '<span class="freq f1">必考</span> 每年必出 ｜ '
         '<span class="freq f2">高频</span> 近年常考 ｜ '
         '<span class="freq f3">中频</span> 偶有出现；'
         '后面的「N 题」= 该知识点在 274 道真题中出现的题数（同一题只计一次）</div>',
         "<div class=\"bar\"><button onclick=\"all(true)\">全部显示</button>"
         "<button onclick=\"all(false)\">全部隐藏</button></div>"]

    NO = [0]

    FREQ_CLS = {"必考": "f1", "高频": "f2", "中频": "f3", "低频": "f4"}

    def card(kind, q, a, freq="", n_exam=0, tag=""):
        NO[0] += 1
        tail = ('<span class="tag">%s</span>' % tag) if tag else ""
        ftag = ""
        if freq:
            cls = FREQ_CLS.get(freq, "f3")
            extra = ("·%d 题" % n_exam) if n_exam else ""
            ftag = '<span class="freq %s" title="该知识点匹配到的真题条数">%s%s</span>' % (cls, freq, extra)
        h.append('<div class="q" onclick="toggle(this)">'
                 '<div><span class="num">%02d</span>%s%s%s</div>'
                 '<div class="ans"><span class="lbl">参考答案</span>%s</div></div>'
                 % (NO[0], q, ftag, tail, a))

    for c in chs:
        its = [x for x in items if x[0] == c["chapter"]]
        if not its:
            continue
        h.append("<h2>第%d章 %s（%d 题）</h2>" % (c["chapter"], c["title"], len(its)))
        for _ch, kind, q, a, freq, ne in its:
            card(kind, q, a, freq, ne, kind)

    random.seed(20261123)
    mix = list(items)
    random.shuffle(mix)
    h.append("<h2>交错卷（跨章混排，共 %d 题）</h2>" % len(mix))
    h.append('<div class="sub">训练「先判断用哪个公式/概念」：不提示章节，自己先归类。</div>')
    for ch, kind, q, a, freq, ne in mix:
        card(kind, q, a, freq, ne, "第%d章·%s" % (ch, kind))

    h.append('<div class="foot">生成于 DSH ｜ 题目与答案均取自 kb/ 的定义与符号表，未改写</div>'
             '</div><script>%s</script></body></html>' % JS)
    p = os.path.join(OUT, "11_闭卷自测.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return p, len(items)


def main():
    chs, detail = load()
    share = chapter_share()
    p1 = gen_plan(chs, share)
    p2, n = gen_quiz(chs, detail)
    print("生成 %-28s %6.1f KB" % (os.path.basename(p1), os.path.getsize(p1) / 1024))
    print("生成 %-28s %6.1f KB（%d 题，含交错卷）"
          % (os.path.basename(p2), os.path.getsize(p2) / 1024, n))


if __name__ == "__main__":
    main()
