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
.q .tag{font-size:11px;padding:1px 7px;border-radius:8px;background:#1c2331;color:#8fb8ff;margin-left:8px}
.foot{color:#5d6577;font-size:12px;margin-top:40px;border-top:1px solid #1e232d;padding-top:12px}
"""

JS = """
function toggle(el){ el.classList.toggle('open'); }
function all(on){ document.querySelectorAll('.q').forEach(function(q){
  if(on) q.classList.add('open'); else q.classList.remove('open'); }); }
"""


def blank_def(title, d):
    """把定义里的术语挖空，生成填空题。"""
    txt = d.get("def") or ""
    if not txt:
        return None
    t = title.split("（")[0]
    if t and t in txt:
        return txt.replace(t, "____", 1), t
    # 退化为挖掉第一个 ≥3 字的中文词
    m = re.search(r"[\u4e00-\u9fff]{3,}", txt)
    if m:
        return txt.replace(m.group(0), "____", 1), m.group(0)
    return None


def gen_quiz(chs, detail):
    items = []      # (chapter, kind, question, answer)
    for c, s, p in points(chs):
        d = detail.get(p["id"], {})
        b = blank_def(p["title"], d)
        if b:
            items.append((c["chapter"], "填空", b[0], b[1]))
        if d.get("def"):
            items.append((c["chapter"], "问答", "「%s」的定义是什么？" % p["title"], d["def"]))
        for sy in (d.get("symbols") or [])[:2]:
            items.append((c["chapter"], "符号", "%s 表示什么？单位/取值？" % sy[0],
                          "%s（%s）" % (sy[1], sy[2])))

    h = ["<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
         "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
         "<title>闭卷自测</title><style>%s</style></head><body><div class=\"wrap\">" % CSS,
         "<h1>闭卷自测</h1>",
         "<div class=\"sub\">先在心里作答，再点开看答案。共 %d 题。"
         "依据：Karpicke &amp; Roediger (2008) ——提取比重复阅读更能形成长期记忆。</div>" % len(items),
         "<div class=\"bar\"><button onclick=\"all(true)\">全部显示</button>"
         "<button onclick=\"all(false)\">全部隐藏</button></div>"]

    # 一、分章卷
    for c in chs:
        its = [x for x in items if x[0] == c["chapter"]]
        if not its:
            continue
        h.append("<h2>第%d章 %s（%d 题）</h2>" % (c["chapter"], c["title"], len(its)))
        for kind, q, a in [(x[1], x[2], x[3]) for x in its]:
            h.append('<div class="q" onclick="toggle(this)"><div>%s<span class="tag">%s</span></div>'
                     '<div class="ans">答案：%s</div></div>' % (q, kind, a))

    # 二、交错卷
    random.seed(20261123)   # 固定种子，保证两次生成一致
    mix = list(items)
    random.shuffle(mix)
    h.append("<h2>交错卷（跨章混排，共 %d 题）</h2>" % len(mix))
    h.append('<div class="sub">训练「识别题型」能力：不告诉你这是哪一章，先判断用哪个公式/概念。</div>')
    for ch, kind, q, a in mix:
        h.append('<div class="q" onclick="toggle(this)"><div>%s<span class="tag">第%d章·%s</span></div>'
                 '<div class="ans">答案：%s</div></div>' % (q, ch, kind, a))

    h.append('<div class="foot">生成于 DSH · 数据来自 kb/（定义与符号表）</div>'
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
