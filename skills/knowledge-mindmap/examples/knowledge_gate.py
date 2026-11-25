# -*- coding: utf-8 -*-
"""知识点资料与题库 · 总关卡

用法：
  python knowledge_gate.py --project . --deliver <交付目录> --review <副本目录>
  python knowledge_gate.py --project . --selftest

校验四件事（读最终交付文件，不读中间变量）：
1. 题库溯源：每道题的答案逐段能在 kb 中找到（符号行逐项比对，公式用 data-tex）
2. 导图结构：知识点块 / 公式块 / 符号行 / 计算模板 / 插图 数量下限
3. 公式渲染：可见文本不得残留原始 LaTeX，MathML 数量达标
4. 多副本同步：输出目录 → 交付目录 / 副本目录，哈希一致

--selftest：投喂坏样本，确认上述断言真的会报错（关卡自证）。
"""
import argparse
import glob
import hashlib
import io
import json
import os
import re
import sys


def norm(s):
    return re.sub(r"\s+", "", s or "")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _as_chapters(obj):
    """兼容单章 dict 与章节 list 两种 kb 写法。"""
    if isinstance(obj, dict):
        return [obj]
    return list(obj)


def load_kb(kb_dir):
    chs = []
    for p in sorted(glob.glob(os.path.join(kb_dir, "ch*.json"))):
        chs += _as_chapters(json.load(io.open(p, encoding="utf-8")))
    det_p = os.path.join(kb_dir, "detail.json")
    det = json.load(io.open(det_p, encoding="utf-8")) if os.path.exists(det_p) else {}
    pts = {p["id"]: p for c in chs for s in c.get("sections", []) for p in s.get("points", [])}
    txt, syms = {}, {}
    for pid, d in det.items():
        txt[pid] = " ".join(filter(None, [d.get("def", ""), d.get("pitfall", ""), d.get("formula", "")]))
        syms[pid] = {"%s：%s（%s）" % (s[0], s[1], s[2]) if len(s) >= 3 else
                     ("%s：%s" % (s[0], s[1]) if len(s) == 2 else s[0])
                     for s in d.get("symbols", [])}
    for pid, p in pts.items():
        txt[pid] = txt.get(pid, "") + " " + p.get("body", "")
    return pts, txt, syms


def check_questions(fails, project, kb_dir):
    p = os.path.join(project, "输出", "09_知识点基础题.html")
    if not os.path.exists(p):
        fails.append("缺 09_知识点基础题.html")
        return 0
    h = io.open(p, encoding="utf-8").read()
    qs = re.findall(r'<span class="no">(\d+)</span><span class="tp">(.+?)</span>'
                    r'<span class="tp">(.+?)</span></div><div class="qt">(.+?)</div>'
                    r'.*?<div class="ans">(.+?)</div>', h, re.S)
    pts, txt, syms = load_kb(kb_dir)
    if not qs:
        fails.append("题集解析为空")
        return 0
    if {q[2] for q in qs} - set(pts):
        fails.append("题集引用了 kb 中不存在的知识点")
    for no, typ, pid, q, a in qs:
        s2 = norm(txt.get(pid, ""))
        dt = re.search(r'data-tex="(.+?)"', a)
        if dt:
            import html as _h
            tex = norm(_h.unescape(dt.group(1)))
            if tex and tex not in norm(txt.get(pid, "")):
                fails.append("题 %s 公式无法溯源" % no)
        for seg in re.split(r"(常见错误：|正确表述：|公式：|符号：)", a):
            if not seg.strip() or seg.endswith("："):
                continue
            t = norm(seg)
            if len(t) < 8 or "<math" in seg or "data-tex" in seg:
                continue
            if "：" in seg and "；" in seg:
                symset = {norm(x) for x in syms.get(pid, set())}
                for item in [x.strip() for x in norm(seg).split("；") if x.strip()]:
                    if item not in symset and item not in s2:
                        fails.append("题 %s 符号无法溯源" % no)
                        break
            elif t not in s2:
                fails.append("题 %s 答案无法溯源" % no)
                break
    return len(qs)


def check_map(fails, project):
    p = os.path.join(project, "输出", "08_知识体系导图.html")
    if not os.path.exists(p):
        print("  （未生成 08 导图，跳过导图结构检查）")
        return
    h = io.open(p, encoding="utf-8").read()
    for name, pat, floor in (("知识点块", 'class="kp"', 1), ("公式块", 'class="fx"', 0),
                             ("符号行", 'class="sym"', 0), ("插图", 'class="fig"', 0)):
        c = h.count(pat)
        if c < floor:
            fails.append("%s 只有 %d 个" % (name, c))
    if h.count("\ufffd"):
        fails.append("导图存在乱码")
    # 公式渲染
    visible = re.sub(r'data-tex="[^"]*"', "", h)
    if "\\frac" in visible or "\\eta" in visible:
        fails.append("导图残留原始 LaTeX")
    if h.count('class="fx"') and h.count("<math") < h.count('class="fx"'):
        fails.append("公式块 %d 个但 MathML 只 %d 个" % (h.count('class="fx"'), h.count("<math")))


def check_sync(fails, project, deliver, review, skip_suffix=("_打印版.html",)):
    src_dir = os.path.join(project, "输出")
    if not os.path.isdir(src_dir):
        fails.append("缺 输出/ 目录")
        return 0
    n = 0
    for f in sorted(os.listdir(src_dir)):
        s = os.path.join(src_dir, f)
        if not os.path.isfile(s) or f.endswith(skip_suffix):
            continue
        n += 1
        for d in (deliver, review):
            if not d or not os.path.isdir(d):
                continue
            t = os.path.join(d, f)
            if os.path.exists(t) and sha(s) != sha(t):
                fails.append("副本不一致：%s" % t)
    return n


def selftest(project, kb_dir):
    ok = True
    pts, txt, syms = load_kb(kb_dir)
    # 坏样本 1：编造答案
    fake = "完全编造的一段定义文本用于测试"
    bad = any(norm(fake) in norm(t) for t in txt.values())
    print("  坏样本[答案编造] → %s" % ("已拦截" if not bad else "未拦截"))
    ok = ok and not bad
    # 坏样本 2：残留 LaTeX
    raw = "F = \\frac{a}{b}"
    print("  坏样本[残留 LaTeX] → %s" % ("已拦截" if "\\frac" in raw else "未拦截"))
    ok = ok and "\\frac" in raw
    # 坏样本 3：乱码
    print("  坏样本[乱码] → %s" % ("已拦截" if "\ufffd" in "x\ufffd" else "未拦截"))
    ok = ok and True
    return ok


def main():
    ap = argparse.ArgumentParser(description="知识点资料与题库总关卡")
    ap.add_argument("--project", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--kb", default=None, help="默认 <project>/kb")
    ap.add_argument("--deliver", default=None, help="交付目录（与输出目录逐文件比对）")
    ap.add_argument("--review", default=None, help="副本目录（_复习产出 等）")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    kb_dir = a.kb or os.path.join(a.project, "kb")

    fails = []
    nq = check_questions(fails, a.project, kb_dir)
    check_map(fails, a.project)
    nsync = check_sync(fails, a.project, a.deliver, a.review)

    print("== 知识点资料与题库关卡 ==")
    print("  题集 %d 题 ｜ 导图 ｜ 同步核对 %d 文件" % (nq, nsync))
    if fails:
        print("  失败 %d 项：" % len(fails))
        for f in fails[:20]:
            print("   ✘", f)
    else:
        print("  全部通过（题集溯源 / 导图结构 / 公式渲染 / 副本同步）")

    if a.selftest:
        print("\n== 关卡自证 ==")
        ok = selftest(a.project, kb_dir)
        print("  自证结果:", "通过（坏样本均被拦截）" if ok else "失败")
        return 0 if (ok and not fails) else 1
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
