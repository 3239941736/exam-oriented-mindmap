# -*- coding: utf-8 -*-
"""知识点基础题库生成：从 kb 数据出「名词解释 / 公式默写 / 易错辨析 / 要点简答」四类题。

用法：
  python questions.py --kb kb --out 输出 --title "知识体系"
  python questions.py --kb kb --out 输出 --copy-to <交付目录> --copy-to <副本目录>

约定：
- kb 目录含 ch*.json（章节+知识点）与 detail.json（def/pitfall/formula/symbols）
- 每个知识点出 2 题；答案**逐段取自知识点库原文**，不改写、不扩写
- 公式在答案里渲染为 MathML，同时保留 data-tex 供关卡溯源

依赖：latex2mathml（可选；缺失时退回纯文本）
"""
import argparse
import csv
import glob
import html
import io
import json
import os
import re
import shutil
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))


def mathml(latex):
    try:
        from latex2mathml.converter import convert
        return convert(latex)
    except Exception:
        return "<code>%s</code>" % latex


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def term(title):
    t = norm(title)
    t = re.sub(r"[（(][^）)]*[）)]$", "", t)
    t = re.sub(r"(的定义|定义|的含义|含义)$", "", t)
    return t.strip()


def sym_line(symbols):
    out = []
    for s in symbols or []:
        if len(s) >= 3:
            out.append("%s：%s（%s）" % (s[0], s[1], s[2]))
        elif len(s) == 2:
            out.append("%s：%s" % (s[0], s[1]))
    return "；".join(out)


ACTION = ("求", "计算", "分析", "比较", "影响", "关系", "措施", "方法", "步骤", "如何",
          "判断", "评价", "选择", "匹配", "确定", "提高", "改善")
LISTY = ("参数", "构成", "分类", "类型", "要点", "内容")


def _as_chapters(obj):
    """兼容单章 dict 与章节 list 两种 kb 写法。"""
    if isinstance(obj, dict):
        return [obj]
    return list(obj)


def exam_counts(csv_path):
    """可选：从「知识点-真题对应表」统计每个知识点的真题数（按真题编号去重）。"""
    if not csv_path or not os.path.exists(csv_path):
        return {}
    seen = {}
    for r in csv.DictReader(open(csv_path, encoding="utf-8-sig")):
        k = (r.get("知识点ID") or "").strip()
        num = (r.get("真题编号") or "").strip()
        if k:
            seen.setdefault(k, set()).add(num or str(len(seen.get(k, ()))))
    return {k: len(v) for k, v in seen.items()}


def build(kb_dir, csv_path=None):
    chs = []
    for p in sorted(glob.glob(os.path.join(kb_dir, "ch*.json"))):
        chs += _as_chapters(json.load(io.open(p, encoding="utf-8")))
    det_path = os.path.join(kb_dir, "detail.json")
    det = json.load(io.open(det_path, encoding="utf-8")) if os.path.exists(det_path) else {}
    ecnt = exam_counts(csv_path)
    qs = []
    def add(rec, p):
        rec["freq"] = p.get("freq", "")
        rec["n_exam"] = ecnt.get(p["id"], 0)
        qs.append(rec)

    for c in chs:
        for sec in c.get("sections", []):
            for p in sec.get("points", []):
                d = det.get(p["id"], {})
                title = norm(p.get("title"))
                name = term(title)
                body = norm(p.get("body"))
                defe = norm(d.get("def")) or body
                is_action = (any(k in title for k in ACTION) or any(k in title for k in LISTY)
                             or bool(re.search(r"[两三四五](种|类|个|项|方面|指标|阶段|条|步)", title)))
                if defe:
                    if is_action:
                        add({"chapter": c["chapter"], "id": p["id"], "type": "要点简答",
                                   "q": "简述「%s」的基本思路与要点。" % name,
                                   "a": defe, "tip": "先说清解决什么问题，再列关键步骤。"}, p)
                    else:
                        add({"chapter": c["chapter"], "id": p["id"], "type": "名词解释",
                                   "q": "请解释「%s」的含义。" % name,
                                   "a": defe, "tip": "先给定义，再补一句边界或作用。"}, p)
                fml = d.get("formula")
                if fml:
                    add({"chapter": c["chapter"], "id": p["id"], "type": "公式默写",
                               "q": "写出「%s」的计算式，并说明式中各符号的含义与单位。" % name,
                               "a": '公式：<span class="fm" data-tex="%s">%s</span>\n符号：%s'
                                    % (html.escape(norm(fml), quote=True), mathml(norm(fml)),
                                       sym_line(d.get("symbols")) or "（见资料符号表）"),
                               "tip": "公式写对但符号单位漏写，通常扣一半分。"}, p)
                    continue
                pit = norm(d.get("pitfall"))
                if pit:
                    add({"chapter": c["chapter"], "id": p["id"], "type": "易错辨析",
                               "q": "针对「%s」，常见的错误理解是什么？正确的认识应当如何表述？" % name,
                               "a": "常见错误：%s\n正确表述：%s" % (pit, defe),
                               "tip": "先指出错在哪，再用定义把正确说法说完整。"}, p)
                    continue
                if not defe:
                    continue
                add({"chapter": c["chapter"], "id": p["id"], "type": "要点简答",
                     "q": "简述「%s」的基本内容（作用、构成或性质）。" % name,
                     "a": body or defe, "tip": "按「是什么—起什么作用—有哪些性质」三层作答。"}, p)
    return qs


CSS = """
body{margin:0;padding:24px 16px 64px;background:#0f1115;color:#e6e8ee;
 font-family:-apple-system,"Microsoft YaHei UI","Segoe UI",sans-serif;line-height:1.75}
.wrap{max-width:1000px;margin:0 auto}
h1{font-size:25px;color:#7cc4ff;margin:0 0 4px}
.sub{color:#8b93a7;font-size:13px;margin-bottom:16px}
h2{font-size:18px;margin:26px 0 10px;padding-left:9px;border-left:4px solid #2f6feb}
.q{background:#151922;border:1px solid #232833;border-radius:9px;padding:11px 15px;margin:10px 0}
.qh{display:flex;gap:9px;align-items:baseline;margin-bottom:4px}
.no{color:#7cc4ff;font-weight:700;font-size:13px}
.tp{font-size:11px;padding:1px 7px;border-radius:5px;background:#1d2735;color:#9fd0ff}
.qt{color:#d7dce6;font-size:14.5px}
.bar{display:inline-block;margin-top:6px;padding:3px 10px;border:1px dashed #33415a;
 border-radius:7px;color:#8b93a7;font-size:12px;cursor:pointer;user-select:none}
.bar:hover{border-color:#3b82f6;color:#cfd6e4}
.ans{display:none;margin-top:6px;padding:8px 12px;background:#121b16;border-left:3px solid #2f7d5a;
 border-radius:0 8px 8px 0;font-size:13.5px;color:#cfe8d8;white-space:pre-wrap}
.ans.open{display:block}
.tip{color:#7f8899;font-size:12px;margin-top:4px}
.foot{color:#5d6577;font-size:12px;margin-top:30px;border-top:1px solid #1e232d;padding-top:10px}
.freq{display:inline-block;margin-left:8px;padding:1px 7px;border-radius:6px;font-size:11.5px;font-weight:600;white-space:nowrap}
.freq.f1{background:#7f1d1d;color:#fecaca}
.freq.f2{background:#7c2d12;color:#ffedd5}
.freq.f3{background:#1e3a5f;color:#bfdbfe}
.freq.f4{background:#1f2937;color:#d1d5db}
.legend{color:#8b93a7;font-size:12.5px;margin:6px 0 10px;line-height:1.9}
"""

JS = """
function t(el){var b=el.nextElementSibling;b.classList.toggle('open');
 el.textContent=b.classList.contains('open')?'收起答案':'查看参考答案';}
function all(on){document.querySelectorAll('.ans').forEach(function(a){
 if(on)a.classList.add('open');else a.classList.remove('open');});
 document.querySelectorAll('.bar').forEach(function(b){
 b.textContent=on?'收起答案':'查看参考答案';});}
"""

PRINT_CSS = """
<style id="printskin">
@page { size: A4; margin: 13mm 11mm 14mm 11mm; }
body, body *{background:#fff !important;color:#1a1a1a !important}
h1,h2{color:#0b3d91 !important}
h2{border-left:4px solid #0b3d91 !important}
.q{border:1px solid #cfd8e4 !important;page-break-inside:avoid}
.tp{background:#eef3fb !important;color:#1d4ed8 !important}
.ans{display:block !important;background:#f6faf7 !important;border-left:3px solid #2f7d5a !important}
.bar{display:none !important}
</style>
</head>"""


def render(qs, title):
    by_ch = {}
    for q in qs:
        by_ch.setdefault(q["chapter"], []).append(q)
    h = ['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>%s · 知识点基础题</title><style>%s</style></head><body><div class="wrap">' % (title, CSS),
         "<h1>%s · 知识点基础题（定义 / 作用 / 性质）</h1>" % title,
         '<div class="sub">依据知识库生成，共 %d 题。题型：名词解释、公式默写、易错辨析、要点简答。'
         '点击「查看参考答案」自测。</div>' % len(qs),
         ('<div class="legend">考频：<span class="freq f1">必考</span> '
          '<span class="freq f2">高频</span> <span class="freq f3">中频</span> ｜ '
          '「N 题」= 该知识点真题数（按真题编号去重）</div>'
          if any(q.get("freq") for q in qs) else ""),
         '<div class="bar" onclick="all(true)">展开全部答案</div> '
         '<div class="bar" onclick="all(false)">收起全部答案</div>']
    no = 0
    for ch in sorted(by_ch):
        h.append("<h2>第 %s 章 · %d 题</h2>" % (ch, len(by_ch[ch])))
        for q in by_ch[ch]:
            no += 1
            freq = q.get("freq") or ""
            ne = q.get("n_exam") or 0
            ftag = ""
            if freq:
                cls = {"必考": "f1", "高频": "f2", "中频": "f3", "低频": "f4"}.get(freq, "f3")
                ftag = '<span class="freq %s">%s%s</span>' % (
                    cls, freq, ("·%d 题" % ne) if ne else "")
            h.append('<div class="q"><div class="qh"><span class="no">%03d</span>'
                     '<span class="tp">%s</span><span class="tp">%s</span>%s</div>'
                     '<div class="qt">%s</div>'
                     '<div class="bar" onclick="t(this)">查看参考答案</div>'
                     '<div class="ans">%s</div><div class="tip">%s</div></div>'
                     % (no, q["type"], q["id"], ftag, q["q"], q["a"], q["tip"]))
    h.append('<div class="foot">共 %d 题 ｜ 答案直接取自知识点定义，未改写</div>' % len(qs))
    h.append("</div><script>%s</script></body></html>" % JS)
    return "".join(h)


def copy_retry(src, dst, tries=3, delay=2.0):
    import hashlib
    if os.path.abspath(src) == os.path.abspath(dst):
        return True
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    for i in range(1, tries + 1):
        try:
            shutil.copy2(src, dst)
            if sha(src) != sha(dst):
                raise IOError("哈希不一致: %s" % dst)
            return True
        except (PermissionError, OSError):
            if i < tries:
                time.sleep(delay)
    return False


def main():
    ap = argparse.ArgumentParser(description="生成知识点基础题库（HTML + 打印版）")
    ap.add_argument("--kb", default=os.path.join(BASE, "kb"))
    ap.add_argument("--out", default=os.path.join(BASE, "输出"))
    ap.add_argument("--title", default="知识体系")
    ap.add_argument("--name", default="09_知识点基础题")
    ap.add_argument("--counts", default=None,
                    help="可选：知识点-真题对应 CSV（用于标注每知识点真题数）")
    ap.add_argument("--copy-to", action="append", default=[])
    a = ap.parse_args()

    qs = build(a.kb, a.counts)
    if not qs:
        raise SystemExit("没有生成题目，请检查 --kb 目录")
    os.makedirs(a.out, exist_ok=True)
    html_txt = render(qs, a.title)
    p = os.path.join(a.out, a.name + ".html")
    io.open(p, "w", encoding="utf-8").write(html_txt)
    pr = os.path.join(a.out, a.name + "_打印版.html")
    io.open(pr, "w", encoding="utf-8").write(html_txt.replace("</head>", PRINT_CSS, 1))
    import collections
    c = collections.Counter(q["type"] for q in qs)
    print("题目 %d 道 ｜ %s" % (len(qs), dict(c)))
    print("HTML %.1f KB ｜ 打印版 %.1f KB" % (os.path.getsize(p) / 1024, os.path.getsize(pr) / 1024))
    bad = 0
    for t in a.copy_to:
        for src in (p, pr):
            if not copy_retry(src, os.path.join(t, os.path.basename(src))):
                bad += 1
    if a.copy_to:
        print("副本同步：%d 个目标，失败 %d" % (len(a.copy_to), bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
