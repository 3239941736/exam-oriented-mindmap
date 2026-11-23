# -*- coding: utf-8 -*-
"""把 kb/ch*.json 渲染成五件套：
   1. 知识点总纲.md
   2. 考频知识点.html
   3. 思维导图.html
   4. 背诵手册.html
   5. 填空记忆卡.html
用法：python render.py
"""
import glob
import json
import os

try:
    import latex2mathml.converter as _l2m
except Exception:
    _l2m = None

BASE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(BASE, "kb")
OUT = os.path.join(BASE, "输出")
os.makedirs(OUT, exist_ok=True)

FREQ_ORDER = {"必考": 0, "高频": 1, "中频": 2, "低频": 3}
FREQ_COLOR = {"必考": "#e5484d", "高频": "#f5a524", "中频": "#3b82f6", "低频": "#6b7280"}


def mathml(tex):
    if not _l2m:
        return tex
    try:
        return _l2m.convert(tex)
    except Exception:
        return tex


def load():
    chs = []
    for p in sorted(glob.glob(os.path.join(KB, "ch*.json"))):
        with open(p, encoding="utf-8") as f:
            chs.append(json.load(f))
    chs.sort(key=lambda c: c["chapter"])
    return chs


def load_detail():
    p = os.path.join(KB, "detail.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


DETAIL = load_detail()


def load_intuition():
    p = os.path.join(KB, "intuition.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


INTUI = load_intuition()


def intu(pid):
    return INTUI.get(pid, {})


def det(pid):
    return DETAIL.get(pid, {})


def symbol_table(symbols):
    if not symbols:
        return ""
    rows = ["| 符号 | 含义 | 单位/取值 |", "|---|---|---|"]
    for s in symbols:
        rows.append("| `%s` | %s | %s |" % (s[0], s[1], s[2]))
    return "\n".join(rows)


def param_table(params):
    if not params:
        return ""
    rows = ["| 参数 | 性质 | 说明 |", "|---|---|---|"]
    for p in params:
        rows.append("| `%s` | %s | %s |" % (p[0], p[1], p[2]))
    return "\n".join(rows)


def all_points(chs):
    for c in chs:
        for s in c["sections"]:
            for p in s["points"]:
                yield c, s, p


CSS = """
* { box-sizing: border-box; }
body { margin:0; padding:28px 20px 60px; background:#0f1115; color:#e6e8ee;
       font-family: -apple-system, "Microsoft YaHei UI", "Segoe UI", sans-serif; line-height:1.75; }
.wrap { max-width: 980px; margin: 0 auto; }
h1 { font-size:26px; margin:0 0 6px; color:#7cc4ff; }
h2 { font-size:20px; margin:34px 0 12px; padding-left:10px; border-left:4px solid #2f6feb; }
.sub { color:#8b93a7; font-size:13px; margin-bottom:22px; }
.card { background:#171a21; border:1px solid #232833; border-radius:10px; padding:14px 16px; margin:10px 0; }
.card:hover { border-color:#2f6feb55; }
.tag { display:inline-block; font-size:12px; padding:1px 8px; border-radius:10px;
       margin-left:8px; color:#fff; vertical-align:2px; }
.f { background:#0b0d12; border-radius:6px; padding:8px 12px; margin:8px 0;
     color:#9ff0c6; overflow-x:auto; font-size:15px; }
.f math { font-size:18px; }
table.sym { width:100%; border-collapse:collapse; margin:8px 0 10px; font-size:13px; }
table.sym th { text-align:left; color:#8fb8ff; font-weight:600; padding:5px 8px;
  border-bottom:1px solid #2a3342; }
table.sym td { padding:4px 8px; border-bottom:1px solid #1c222d; color:#c3c9d6; }
table.sym code { color:#9ff0c6; }
.pt-title { font-weight:600; color:#fff; }
.body { color:#c3c9d6; font-size:14.5px; margin-top:6px; }
.bar { display:flex; gap:10px; flex-wrap:wrap; margin:16px 0 6px; }
button { background:#1d2330; color:#cfd6e4; border:1px solid #2b3444; border-radius:8px;
         padding:6px 14px; cursor:pointer; font-size:13px; }
button:hover { border-color:#3b82f6; color:#fff; }
button.on { background:#2f6feb; border-color:#2f6feb; color:#fff; }
input[type=text] { background:#12151c; border:1px solid #2b3444; color:#e6e8ee;
                   border-radius:8px; padding:7px 12px; width:260px; font-size:13px; }
.q { background:#171a21; border:1px solid #232833; border-radius:10px; padding:12px 16px;
     margin:8px 0; cursor:pointer; }
.q .ans { color:#8ff0c0; display:none; margin-top:6px; font-size:14px; }
.q.open .ans { display:block; }
details { margin:6px 0 6px 10px; }
summary { cursor:pointer; color:#cfe3ff; }
summary:hover { color:#fff; }
.leaf { color:#9aa4b8; margin-left:22px; font-size:14px; }
.footer { color:#5d6577; font-size:12px; margin-top:40px; border-top:1px solid #1e232d; padding-top:12px; }
"""

JS = """
function toggle(el){ el.classList.toggle('open'); }
function showAll(on){
  document.querySelectorAll('.q').forEach(function(q){
    if(on){ q.classList.add('open'); } else { q.classList.remove('open'); }
  });
}
function filterFreq(f, btn){
  document.querySelectorAll('.pt').forEach(function(p){
    p.style.display = (f==='all' || p.dataset.freq===f) ? '' : 'none';
  });
  document.querySelectorAll('.fbtn').forEach(function(b){ b.classList.remove('on'); });
  if(btn){ btn.classList.add('on'); }
}
function searchPts(v){
  v = v.trim().toLowerCase();
  document.querySelectorAll('.pt').forEach(function(p){
    p.style.display = (!v || p.innerText.toLowerCase().indexOf(v) >= 0) ? '' : 'none';
  });
}
"""


def head(title, sub):
    return (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        "<title>%s</title><style>%s</style></head><body><div class=\"wrap\">"
        "<h1>%s</h1><div class=\"sub\">%s</div>" % (title, CSS, title, sub)
    )


def foot(extra=""):
    return ("<div class=\"footer\">%s 生成于 DSH · 资料来源：E:\\BaiduNetdiskDownload 课程笔记 + "
            "E:\\BaiDu\\00_整理 课件与真题</div></div><script>%s</script></body></html>"
            % (extra, JS))


def render_outline(chs):
    lines = ["# 汽车理论 · 知识点总纲", ""]
    total = sum(1 for _ in all_points(chs))
    lines.append("> 覆盖 %d 章 / %d 个知识点。标记：必考 / 高频 / 中频。" % (len(chs), total))
    lines.append("")
    for c in chs:
        lines.append("## 第%d章 %s" % (c["chapter"], c["title"]))
        lines.append("")
        lines.append("**考频定位**：%s" % c.get("exam_weight", ""))
        lines.append("")
        for s in c["sections"]:
            lines.append("### %s %s" % (s["id"], s["name"]))
            lines.append("")
            for p in s["points"]:
                d = det(p["id"])
                lines.append("#### %s %s `%s`" % (p["id"], p["title"], p["freq"]))
                lines.append("")
                if d.get("def"):
                    lines.append("**定义**：%s" % d["def"])
                    lines.append("")
                lines.append(p["body"])
                lines.append("")
                if p.get("formula"):
                    lines.append("**公式**")
                    lines.append("")
                    lines.append("```")
                    lines.append(p["formula"])
                    lines.append("```")
                    lines.append("")
                if d.get("symbols"):
                    lines.append("**符号释义**")
                    lines.append("")
                    lines.append(symbol_table(d["symbols"]))
                    lines.append("")
                if d.get("params"):
                    lines.append("**参数性质**")
                    lines.append("")
                    lines.append(param_table(d["params"]))
                    lines.append("")
                if d.get("pitfall"):
                    lines.append("**易错点**：%s" % d["pitfall"])
                    lines.append("")
                it = intu(p["id"])
                if it:
                    lines.append("**通俗理解**")
                    lines.append("")
                    if it.get("plain"):
                        lines.append("- 一句话：%s" % it["plain"])
                    if it.get("analogy"):
                        lines.append("- 生活类比：%s" % it["analogy"])
                    if it.get("case"):
                        lines.append("- 教材案例：%s" % it["case"])
                    lines.append("")
    path = os.path.join(OUT, "01_知识点总纲.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def render_freq(chs):
    h = [head("汽车理论 · 考频知识点",
              "按考频排序，可筛选 / 搜索。红=必考，橙=高频，蓝=中频。")]
    h.append('<div class="bar">')
    h.append('<button class="fbtn on" onclick="filterFreq(\'all\',this)">全部</button>')
    for f in ("必考", "高频", "中频"):
        h.append('<button class="fbtn" onclick="filterFreq(\'%s\',this)">%s</button>' % (f, f))
    h.append('<input type="text" placeholder="搜索关键词…" oninput="searchPts(this.value)">')
    h.append("</div>")

    items = sorted(all_points(chs), key=lambda x: (FREQ_ORDER.get(x[2]["freq"], 9), x[0]["chapter"]))
    for c, s, p in items:
        color = FREQ_COLOR.get(p["freq"], "#888")
        h.append('<div class="card pt" data-freq="%s">' % p["freq"])
        h.append('<span class="pt-title">%s %s</span>' % (p["id"], p["title"]))
        h.append('<span class="tag" style="background:%s">%s</span>' % (color, p["freq"]))
        h.append('<span class="sub" style="margin-left:10px">第%d章 %s · %s</span>'
                 % (c["chapter"], c["title"], s["name"]))
        if p.get("formula"):
            h.append('<div class="f">%s</div>' % mathml(p["formula"]))
        d = det(p["id"])
        if d.get("def"):
            h.append('<div class="body"><b style="color:#8fd0ff">定义：</b>%s</div>' % d["def"])
        h.append('<div class="body">%s</div>' % p["body"])
        if d.get("symbols"):
            h.append('<table class="sym"><tr><th>符号</th><th>含义</th><th>单位/取值</th></tr>')
            for sy in d["symbols"]:
                h.append("<tr><td><code>%s</code></td><td>%s</td><td>%s</td></tr>" % tuple(sy))
            h.append("</table>")
        if d.get("pitfall"):
            h.append('<div class="body" style="color:#f0b7a1">易错：%s</div>' % d["pitfall"])
        h.append("</div>")
    h.append(foot())
    path = os.path.join(OUT, "02_考频知识点.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return path


def render_mind(chs):
    h = [head("汽车理论 · 思维导图", "点开节点逐层展开，全部展开后可作为背诵提纲。")]
    h.append('<div class="bar"><button onclick="document.querySelectorAll(\'details\').forEach(function(d){d.open=true})">全部展开</button>'
             '<button onclick="document.querySelectorAll(\'details\').forEach(function(d){d.open=false})">全部收起</button></div>')

    def walk(node, depth=0):
        kids = node.get("children") or []
        if not kids:
            h.append('<div class="leaf">· %s</div>' % node["name"])
            return
        h.append("<details%s><summary>%s</summary>" % (" open" if depth < 1 else "", node["name"]))
        for k in kids:
            walk(k, depth + 1)
        h.append("</details>")

    for c in chs:
        h.append("<h2>第%d章 %s</h2>" % (c["chapter"], c["title"]))
        walk(c.get("mind", {"name": c["title"]}))
    h.append(foot())
    path = os.path.join(OUT, "03_思维导图.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return path


def render_recite(chs):
    h = [head("汽车理论 · 背诵手册", "条目化速记：左侧提示，右侧内容。带公式的按公式原样背。")]
    for c in chs:
        h.append("<h2>第%d章 %s</h2>" % (c["chapter"], c["title"]))
        for k, v in c.get("recite", []):
            h.append('<div class="card"><span class="pt-title">%s</span>'
                     '<div class="body">%s</div></div>' % (k, v))
        for s in c["sections"]:
            for p in s["points"]:
                if p.get("formula"):
                    h.append('<div class="card"><span class="pt-title">%s</span>'
                             '<div class="f">%s</div></div>' % (p["title"], mathml(p["formula"])))
    h.append(foot())
    path = os.path.join(OUT, "04_背诵手册.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return path


def render_fill(chs):
    h = [head("汽车理论 · 填空记忆卡", "点击卡片显示答案；先默写再看。")]
    h.append('<div class="bar"><button onclick="showAll(true)">全部显示</button>'
             '<button onclick="showAll(false)">全部隐藏</button></div>')
    n = 0
    for c in chs:
        h.append("<h2>第%d章 %s</h2>" % (c["chapter"], c["title"]))
        for q, a in c.get("fills", []):
            n += 1
            h.append('<div class="q" onclick="toggle(this)"><span class="pt-title">%02d.</span> %s'
                     '<div class="ans">答案：%s</div></div>' % (n, q, a))
    h.append(foot("共 %d 题。" % n))
    path = os.path.join(OUT, "05_填空记忆卡.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return path


def render_intuition(chs):
    """09 通俗精讲：一句话 → 生活类比 → 教材案例，按章连续阅读。"""
    h = [head("汽车理论 · 通俗精讲",
              "把术语讲成人话：每个知识点先一句白话，再一个生活类比，最后把教材案例翻成日常说法。")]
    n = 0
    for c in chs:
        h.append("<h2>第%d章 %s</h2>" % (c["chapter"], c["title"]))
        for s in c["sections"]:
            for p in s["points"]:
                it = intu(p["id"])
                if not it:
                    continue
                n += 1
                h.append('<div class="card"><span class="pt-title">%s</span>'
                         '<span class="sub" style="margin-left:8px">%s %s</span>'
                         % (p["title"], p["id"], s["name"]))
                if it.get("plain"):
                    h.append('<div class="body"><b style="color:#8fd0ff">一句话：</b>%s</div>'
                             % it["plain"])
                if it.get("analogy"):
                    h.append('<div class="body"><b style="color:#f5c26b">打个比方：</b>%s</div>'
                             % it["analogy"])
                if it.get("case"):
                    h.append('<div class="body"><b style="color:#9ff0c6">教材案例翻译：</b>%s</div>'
                             % it["case"])
                h.append("</div>")
    h.append(foot("共 %d 个知识点。" % n))
    path = os.path.join(OUT, "09_通俗精讲.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))
    return path


def main():
    chs = load()
    if not chs:
        print("kb/ 下没有章节数据")
        return
    for p in (render_outline(chs), render_freq(chs), render_mind(chs),
              render_recite(chs), render_fill(chs)):
        print("生成 %-40s %6.1f KB" % (os.path.basename(p), os.path.getsize(p) / 1024))
    print("共 %d 章 / %d 个知识点 / %d 道填空"
          % (len(chs), sum(1 for _ in all_points(chs)),
             sum(len(c.get("fills", [])) for c in chs)))


if __name__ == "__main__":
    main()
