# -*- coding: utf-8 -*-
"""汽车理论 · 知识体系（初学者版）

组织原则（对应全局原则第 17 条）：
  1. 先给「共享参数」——同一个符号在不同章节反复出现，是知识网络的连接点
  2. 再给「章节骨架」——章 → 板块 → 关键概念
  3. 最后给「三步复画法」——学完能自己画出导图
"""
import glob
import json
import os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "输出")
KB = os.path.join(BASE, "kb")

CSS = """
body{margin:0;padding:26px 18px 60px;background:#0f1115;color:#e6e8ee;
 font-family:-apple-system,"Microsoft YaHei UI","Segoe UI",sans-serif;line-height:1.75}
.wrap{max-width:1080px;margin:0 auto}
h1{font-size:26px;color:#7cc4ff;margin:0 0 4px}
h2{font-size:20px;margin:34px 0 10px;padding-left:10px;border-left:4px solid #2f6feb}
h3{font-size:16px;color:#fff;margin:0 0 8px}
.sub{color:#8b93a7;font-size:13px;margin-bottom:20px}
.step{background:#131722;border:1px solid #232a38;border-radius:12px;padding:14px 18px;margin:12px 0}
.step ol{margin:6px 0 0 18px;padding:0;color:#c3c9d6;font-size:14px}
.step li{margin:4px 0}
.pgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;margin:14px 0}
.pcard{background:#131722;border:1px solid #232a38;border-radius:12px;padding:13px 16px}
.pcard .sym{font-family:Consolas,monospace;color:#9ff0c6;font-size:15px;font-weight:700}
.pcard .mean{color:#8b93a7;font-size:12.5px;margin:2px 0 8px}
.pcard a{display:block;color:#c3c9d6;font-size:13px;text-decoration:none;padding:2px 0}
.pcard a:hover{color:#7cc4ff}
.ch{background:#12151c;border:1px solid #232833;border-radius:12px;padding:14px 16px;margin:14px 0}
details{margin:5px 0 5px 6px}
summary{cursor:pointer;color:#cfe3ff;font-size:14.5px}
summary:hover{color:#fff}
.leaf{color:#9aa4b8;margin-left:20px;font-size:13.5px}
.tag{display:inline-block;font-size:11px;padding:0 6px;border-radius:8px;background:#1c2331;
 color:#8fb8ff;margin-left:6px}
'.kp{background:#141821;border:1px solid #222a36;border-radius:9px;padding:10px 14px;margin:7px 0}
.kph{font-size:14px;color:#fff;margin-bottom:5px}
.kph .tag{background:#1c2331;color:#8fb8ff}
.kdef{color:#c3c9d6;font-size:13.5px;margin:3px 0 6px}
.kline{color:#a9b2c2;font-size:13px;margin:3px 0;padding-left:2px}
.kline em{color:#f5c26b;font-style:normal;font-size:11.5px;background:#1d2330;
 padding:0 6px;border-radius:7px;margin-right:7px}
.exq{background:#141821;border:1px solid #2a3342;border-left:3px solid #8b5cf6;
 border-radius:9px;padding:10px 14px;margin:8px 0}
.exh{color:#c9a7ff;font-size:12.5px;margin-bottom:4px}
.qtx{color:#e6e8ee;font-size:13.5px;margin-bottom:7px;white-space:pre-wrap}
.exa{color:#c3c9d6;font-size:13px;margin:4px 0;padding:7px 10px;background:#0f131a;border-radius:7px}
.exa b,.exp b{display:inline-block;font-size:11.5px;color:#9ff0c6;margin-right:7px}
.exp{color:#a9b2c2;font-size:12.8px;margin:4px 0;padding:7px 10px;background:#12160f;border-radius:7px}
'.exp b{color:#f5c26b}
.exq.sce{border-left-color:#f0a35e;background:#161310}
.exq.sce .exh{color:#f5c26b}
.exd{color:#c3c9d6;font-size:13px;margin:4px 0;padding:7px 10px;background:#101820;border-radius:7px}
.exd b{display:inline-block;font-size:11.5px;color:#7cc4ff;margin-right:7px}'
.foot{'color:#5d6577;font-size:12px;margin-top:40px;border-top:1px solid #1e232d;padding-top:12px}
"""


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
    intu = {}
    ip = os.path.join(KB, "intuition.json")
    if os.path.exists(ip):
        with open(ip, encoding="utf-8") as f:
            intu = json.load(f)
    ex = {}
    ep = os.path.join(KB, "examples.json")
    if os.path.exists(ep):
        with open(ep, encoding="utf-8") as f:
            ex = json.load(f)
    extra = {}
    xp = os.path.join(KB, "extra.json")
    if os.path.exists(xp):
        with open(xp, encoding="utf-8") as f:
            extra = json.load(f)
    scen = {}
    sp = os.path.join(KB, "scenarios.json")
    if os.path.exists(sp):
        with open(sp, encoding="utf-8") as f:
            scen = json.load(f)
    share = {}
    cp = os.path.join(OUT, "_真题分类.csv")
    if os.path.exists(cp):
        import csv
        rows = list(csv.DictReader(open(cp, encoding="utf-8-sig")))
        tot = len(rows) or 1
        cnt = {}
        for r in rows:
            cnt[r["章节"]] = cnt.get(r["章节"], 0) + 1
        share = {k: v * 100.0 / tot for k, v in cnt.items() if k.isdigit()}
    return chs, detail, intu, ex, extra, scen, share


def main():
    chs, detail, intu, ex, extra, scen, share = load()
    pts = []
    for c in chs:
        for s in c["sections"]:
            for p in s["points"]:
                pts.append((c, s, p))

    # 参数 → 使用它的知识点
    users = defaultdict(list)          # (sym, mean) -> [(c,p)]
    for c, s, p in pts:
        d = detail.get(p["id"], {})
        for sy in d.get("symbols", []):
            users[(sy[0], sy[1])].append((c, p))

    shared = {k: v for k, v in users.items() if len({x[0]["chapter"] for x in v}) >= 2}
    shared = dict(sorted(shared.items(), key=lambda kv: -len({x[0]["chapter"] for x in kv[1]})))

    h = ["<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
         "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
         "<title>汽车理论 · 知识体系（初学者版）</title><style>%s</style></head><body><div class=\"wrap\">" % CSS,
         "<h1>汽车理论 · 知识体系（初学者版）</h1>",
         "<div class=\"sub\">按「共享参数 → 章节骨架 → 复画三步」组织。"
         "同一个符号在不同章节反复出现，就是知识网络的连接点。</div>"]

    # 一、复画三步
    h.append("<h2>一、学完怎么自己画出导图（三步）</h2>")
    h.append('<div class="step"><ol>'
             "<li><b>先摆参数</b>：把下面「共享参数」卡片抄成分支，每个参数就是一个节点。</li>"
             "<li><b>再挂公式</b>：每个公式是一个连接线，把它的参数连起来（如 Ft 连接 Ttq、ig、i0、ηT、r）。</li>"
             "<li><b>最后补性质</b>：给每个参数标注它是常量还是随工况变化、受什么影响。</li>"
             "</ol></div>")

    # 二、共享参数
    h.append("<h2>二、共享参数（知识网络的连接点）</h2>")
    h.append("<div class=\"sub\">共 %d 个参数跨 2 个以上章节出现；卡片里列出用到它的知识点。</div>" % len(shared))
    h.append('<div class="pgrid">')
    for (sym, mean), lst in shared.items():
        chs_in = sorted({c["chapter"] for c, p in lst})
        h.append('<div class="pcard"><div class="sym">%s</div><div class="mean">%s　·　第 %s 章</div>'
                 % (sym.replace("<", "&lt;"), mean, "、".join(str(x) for x in chs_in)))
        for c, p in lst[:6]:
            h.append('<a href="#%s">%s %s</a>' % (p["id"], p["id"], p["title"]))
        if len(lst) > 6:
            h.append('<a href="#">… 另 %d 个知识点</a>' % (len(lst) - 6))
        h.append("</div>")
    h.append("</div>")

    # 三、章节骨架
    h.append("<h2>三、章节骨架</h2>")
    for c in chs:
        _sh = share.get(str(c["chapter"]))
        _lbl = ('<span class="tag">真题占比 %.1f%%</span>' % _sh) if _sh else ""
        h.append('<div class="ch"><h3>第%d章 %s%s</h3>' % (c["chapter"], c["title"], _lbl))
        for node in c.get("mind", {}).get("children", []):
            kids = node.get("children") or []
            if not kids:
                h.append('<div class="leaf">· %s</div>' % node["name"])
                continue
            h.append("<details><summary>%s</summary>" % node["name"])
            for k in kids:
                h.append('<div class="leaf">· %s</div>' % k["name"])
            h.append("</details>")
        h.append("<details><summary>本章知识点（定义 + 通俗理解）</summary>")
        for s in c["sections"]:
            for p in s["points"]:
                d = detail.get(p["id"], {})
                it = intu.get(p["id"], {})
                h.append('<div class="kp" id="%s"><div class="kph">%s <b>%s</b>'
                         '<span class="tag">%s</span></div>' % (p["id"], p["id"], p["title"], p["freq"]))
                if d.get("def"):
                    h.append('<div class="kdef">%s</div>' % d["def"])
                if it.get("plain"):
                    h.append('<div class="kline"><em>一句话</em>%s</div>' % it["plain"])
                if it.get("analogy"):
                    h.append('<div class="kline"><em>打个比方</em>%s</div>' % it["analogy"])
                if it.get("case"):
                    h.append('<div class="kline"><em>案例翻译</em>%s</div>' % it["case"])
                h.append("</div>")
        h.append("</details>")

        # 本章例题：基础 2+2，考频高的章再加题；另加 1 道应用场景
        e = ex.get(str(c["chapter"]), {})
        x = extra.get(str(c["chapter"]), {})
        an = list(e.get("analysis", [])) + list(x.get("analysis", []))
        ca = list(e.get("calc", [])) + list(x.get("calc", []))
        sc = scen.get(str(c["chapter"]))
        if an or ca or sc:
            h.append('<details class="ex"><summary>本章例题（%d 分析 + %d 计算 + %d 场景）</summary>'
                     % (len(an), len(ca), 1 if sc else 0))
            for tag, items in (("分析题", an), ("计算题", ca)):
                for i, q in enumerate(items, 1):
                    h.append('<div class="exq"><div class="exh">%s %d</div>'
                             '<div class="qtx">%s</div>' % (tag, i, q["q"]))
                    h.append('<div class="exa"><b>标准答案</b>%s</div>' % q["answer"])
                    h.append('<div class="exp"><b>通俗解析</b>%s</div></div>' % q["plain"])
            if sc:
                h.append('<div class="exq sce"><div class="exh">应用场景题</div>'
                         '<div class="qtx">%s</div>' % sc["q"])
                h.append('<div class="exa"><b>标准答案</b>%s</div>' % sc["answer"])
                h.append('<div class="exd"><b>专业解析</b>%s</div>' % sc["expert"])
                h.append('<div class="exp"><b>通俗化理解</b>%s</div></div>' % sc["plain"])
            h.append("</details>")
        h.append("</div>")

    h.append('<div class="foot">生成于 DSH · 共享参数由公式符号表自动聚合 · '
             '知识点定义见 01_知识点总纲.md</div></div></body></html>')
    path = os.path.join(OUT, "08_知识体系思维导图.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("".join(h))

    print("知识点 %d / 有符号表 %d" % (len(pts), sum(1 for c, s, p in pts if detail.get(p['id'], {}).get('symbols'))))
    print("共享参数（跨≥2 章）%d 个" % len(shared))
    for (sym, mean), lst in list(shared.items())[:8]:
        print("  %-6s %s · %d 处" % (sym, mean, len(lst)))
    print("输出：%s（%.1f KB）" % (path, os.path.getsize(path) / 1024))


if __name__ == "__main__":
    main()
