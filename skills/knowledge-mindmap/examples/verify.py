# -*- coding: utf-8 -*-
"""交付前自检：跑两遍生成，比对哈希必须一致；同时校验内容完整性。

判据（全过才退出 0）：
 1. 两次 render / zhenti 产出的 7 个文件 SHA-256 完全一致
 2. kb 覆盖 7 章，每章有 sections、points、fills、mind
 3. 总纲 MD 的章/节/知识点数量与 kb 一致（双向）
 4. 考频 HTML 的卡片数 == kb 知识点数；且无未转换的 LaTeX（\\frac 等）
 5. 思维导图 HTML 含每章标题
 6. 真题：7 章均有题；未分类 ≤ 1%
 7. 所有输出无 U+FFFD；HTML 以 </html> 结尾
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "输出")
PY = sys.executable

FILES = ["01_知识点总纲.md", "02_考频知识点.html", "03_思维导图.html",
         "04_背诵手册.html", "05_填空记忆卡.html", "06_真题分类练习.html",
         "07_知识点对应真题.html", "08_知识体系思维导图.html",
         "10_复习计划.md", "11_闭卷自测.html",
         "_真题分类.csv", "_知识点真题对应.csv"]

fails = []
checks = 0


def chk(name, cond, detail=""):
    global checks
    checks += 1
    if not cond:
        fails.append("%s %s" % (name, detail))
    print("  [%s] %s%s" % ("PASS" if cond else "FAIL", name, ("  -> " + str(detail)) if detail and not cond else ""))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run_once(snapshot_dir):
    os.makedirs(snapshot_dir, exist_ok=True)
    subprocess.run([PY, os.path.join(BASE, "render.py")], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run([PY, os.path.join(BASE, "zhenti.py")], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run([PY, os.path.join(BASE, "match.py")], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run([PY, os.path.join(BASE, "mindmap.py")], check=True,
                   stdout=subprocess.DEVNULL)
    subprocess.run([PY, os.path.join(BASE, "study.py")], check=True,
                   stdout=subprocess.DEVNULL)
    sig = {}
    for fn in FILES:
        p = os.path.join(OUT, fn)
        if not os.path.isfile(p):
            fails.append("缺少输出：" + fn)
            continue
        sig[fn] = sha(p)
        with open(p, "rb") as f, open(os.path.join(snapshot_dir, fn), "wb") as g:
            g.write(f.read())
    return sig


def main():
    print("=" * 66)
    print("第一次生成")
    print("=" * 66)
    s1 = run_once(os.path.join(BASE, "_自检快照", "run1"))

    print("\n" + "=" * 66)
    print("第二次生成（应与第一次逐字节一致）")
    print("=" * 66)
    s2 = run_once(os.path.join(BASE, "_自检快照", "run2"))

    print("\n" + "=" * 66)
    print("判据")
    print("=" * 66)

    chk("两次运行输出一致", s1 == s2,
        [(k, s1.get(k, "")[:8], s2.get(k, "")[:8]) for k in FILES if s1.get(k) != s2.get(k)])

    # kb 结构
    chs = []
    for p in sorted(glob.glob(os.path.join(BASE, "kb", "ch*.json"))):
        with open(p, encoding="utf-8") as f:
            chs.append(json.load(f))
    chk("章节数为 7", len(chs) == 7, len(chs))
    chk("章节号连续 1..7", [c["chapter"] for c in chs] == list(range(1, 8)),
        [c["chapter"] for c in chs])

    npts = nfills = 0
    for c in chs:
        npts += sum(len(s["points"]) for s in c["sections"])
        nfills += len(c.get("fills", []))
        chk("第%d章 有 sections" % c["chapter"], len(c["sections"]) > 0, len(c["sections"]))
        chk("第%d章 有 fills" % c["chapter"], len(c.get("fills", [])) > 0, len(c.get("fills", [])))
        chk("第%d章 有 mind" % c["chapter"],
            bool(c.get("mind", {}).get("children")), "mind 为空")
        for s in c["sections"]:
            chk("第%d章 %s 有知识点" % (c["chapter"], s["id"]), len(s["points"]) > 0, len(s["points"]))

    # 总纲 MD 双向核对
    md = open(os.path.join(OUT, "01_知识点总纲.md"), encoding="utf-8").read()
    md_ch = len(re.findall(r"^## 第\d章", md, re.M))
    md_pt = len(re.findall(r"^#### ", md, re.M))
    chk("总纲章数与 kb 一致", md_ch == len(chs), (md_ch, len(chs)))
    chk("总纲知识点数与 kb 一致", md_pt == npts, (md_pt, npts))

    # 考频 HTML
    freq = open(os.path.join(OUT, "02_考频知识点.html"), encoding="utf-8").read()
    cards = freq.count('class="card pt"')
    chk("考频卡片数 == 知识点数", cards == npts, (cards, npts))
    chk("考频无未转换 LaTeX", ("\\frac" not in freq and "\\sqrt" not in freq))
    chk("考频含 MathML", freq.count("<math") >= 5, freq.count("<math"))

    # 导图
    mind = open(os.path.join(OUT, "03_思维导图.html"), encoding="utf-8").read()
    for c in chs:
        chk("导图含第%d章" % c["chapter"], ("第%d章 %s" % (c["chapter"], c["title"])) in mind)

    # 填空
    fill = open(os.path.join(OUT, "05_填空记忆卡.html"), encoding="utf-8").read()
    chk("填空题数 == kb fills", fill.count('class="q"') == nfills, (fill.count('class="q"'), nfills))

    # 真题
    import csv as _csv
    rows = list(_csv.DictReader(open(os.path.join(OUT, "_真题分类.csv"), encoding="utf-8-sig")))
    chk("真题总数 > 200（清洗后）", len(rows) > 200, len(rows))
    bych = {}
    for r in rows:
        bych[r["章节"]] = bych.get(r["章节"], 0) + 1
    for i in range(1, 8):
        chk("真题含第%d章" % i, bych.get(str(i), 0) > 0, bych.get(str(i), 0))
    un = bych.get("未分类", 0) + bych.get("None", 0)
    chk("未分类 ≤ 1%", un / max(len(rows), 1) <= 0.01, "%d / %d" % (un, len(rows)))

    m7 = open(os.path.join(OUT, "07_知识点对应真题.html"), encoding="utf-8").read()
    chk("对应页含 7 章", m7.count("<h2>第") >= 7, m7.count("<h2>第"))
    chk("对应页有交叉标记", m7.count("b-cross") > 0, m7.count("b-cross"))
    chk("对应页含知识点块", m7.count('class="pt"') == npts, (m7.count('class="pt"'), npts))

    m8 = open(os.path.join(OUT, "08_知识体系思维导图.html"), encoding="utf-8").read()
    chk("体系图含 5 个枢纽", m8.count('class="hcard"') == 5 or m8.count('class="pcard"') >= 8,
        (m8.count('class="hcard"'), m8.count('class="pcard"')))
    chk("体系图含 7 章骨架", m8.count('class="ch"') >= 7, m8.count('class="ch"'))

    # ---- 全局原则第 17 条：初学者可搭建、可复画 ----
    detail = {}
    dp = os.path.join(BASE, "kb", "detail.json")
    if os.path.exists(dp):
        with open(dp, encoding="utf-8") as f:
            detail = json.load(f)
    nformula = 0
    bad_def, bad_sym = [], []
    for c in chs:
        for s in c["sections"]:
            for p in s["points"]:
                d = detail.get(p["id"], {})
                if len((d.get("def") or "")) < 10:
                    bad_def.append(p["id"])
                if p.get("formula"):
                    nformula += 1
                    if len(d.get("symbols") or []) < 2:
                        bad_sym.append(p["id"])
    chk("每个知识点都有定义(≥10字)", not bad_def, bad_def[:6])
    chk("每个公式都有符号表(≥2项)", not bad_sym, bad_sym[:6])
    chk("共享参数 ≥8 个", m8.count('class="pcard"') >= 8, m8.count('class="pcard"'))
    chk("总纲符号释义数 == 公式数", md.count("**符号释义**") == nformula,
        (md.count("**符号释义**"), nformula))
    chk("考频页符号表数 == 公式数", freq.count('class="sym"') == nformula,
        (freq.count('class="sym"'), nformula))

    # ---- 辅助理解层：通俗化 ----
    intu = {}
    ip = os.path.join(BASE, "kb", "intuition.json")
    if os.path.exists(ip):
        with open(ip, encoding="utf-8") as f:
            intu = json.load(f)
    bad_i = []
    for c in chs:
        for s in c["sections"]:
            for p in s["points"]:
                it = intu.get(p["id"], {})
                if (len(it.get("plain") or "") < 10
                        or len(it.get("analogy") or "") < 15
                        or len(it.get("case") or "") < 15):
                    bad_i.append(p["id"])
    chk("每个知识点都有通俗化三层", not bad_i, bad_i[:6])
    chk("体系图覆盖全部知识点", m8.count('class="kp"') == npts, (m8.count('class="kp"'), npts))
    _c1 = m8.count("<em>一句话</em>")
    _c2 = m8.count("<em>打个比方</em>")
    _c3 = m8.count("<em>案例翻译</em>")
    chk("体系图含通俗三层", _c1 == npts and _c2 == npts and _c3 == npts, (_c1, _c2, _c3))

    # ---- 例题层：基础 2+2，考频高的章 3+3，另加 1 场景 ----
    ex = {}
    exp_path = os.path.join(BASE, "kb", "examples.json")
    if os.path.exists(exp_path):
        with open(exp_path, encoding="utf-8") as f:
            ex = json.load(f)
    extra = {}
    xp = os.path.join(BASE, "kb", "extra.json")
    if os.path.exists(xp):
        with open(xp, encoding="utf-8") as f:
            extra = json.load(f)
    scen = {}
    sp = os.path.join(BASE, "kb", "scenarios.json")
    if os.path.exists(sp):
        with open(sp, encoding="utf-8") as f:
            scen = json.load(f)

    chk("例题覆盖 7 章", len(ex) == 7, len(ex))
    chk("场景题覆盖 7 章", len(scen) == 7, len(scen))
    n_an = sum(len(v.get("analysis", [])) for v in ex.values()) + \
           sum(len(v.get("analysis", [])) for v in extra.values())
    n_ca = sum(len(v.get("calc", [])) for v in ex.values()) + \
           sum(len(v.get("calc", [])) for v in extra.values())
    chk("分析题 18 道", n_an == 18, n_an)
    chk("计算题 18 道", n_ca == 18, n_ca)
    bad_ex = []
    for k in ex:
        a = len(ex[k].get("analysis", [])) + len(extra.get(k, {}).get("analysis", []))
        c = len(ex[k].get("calc", [])) + len(extra.get(k, {}).get("calc", []))
        if a < 2 or c < 2:
            bad_ex.append(k)
        if k in ("1", "4", "5", "6") and (a != 3 or c != 3):
            bad_ex.append(k + "高配")
    for k, v in list(ex.items()) + list(extra.items()):
        for q in v.get("analysis", []) + v.get("calc", []):
            if len(q.get("answer") or "") < 30 or len(q.get("plain") or "") < 20:
                bad_ex.append(k)
    chk("各章题量与考频匹配", not bad_ex, bad_ex)
    bad_sc = [k for k, v in scen.items()
              if len(v.get("answer") or "") < 60 or len(v.get("expert") or "") < 50
              or len(v.get("plain") or "") < 40]
    chk("场景题三件套齐全", not bad_sc, bad_sc)
    chk("页面例题数 == 43", m8.count('class="exq') == 43, m8.count('class="exq'))
    chk("每题都有标准答案",
        m8.count("标准答案") == 43 and m8.count("通俗解析") == 36,
        (m8.count("标准答案"), m8.count("通俗解析")))
    chk("场景题有专业解析与通俗化理解",
        m8.count("专业解析") == 7 and m8.count("通俗化理解") == 7,
        (m8.count("专业解析"), m8.count("通俗化理解")))

    # ---- 学习科学模块：间隔复习 + 检索练习 ----
    plan = open(os.path.join(OUT, "10_复习计划.md"), encoding="utf-8").read()
    rows_plan = plan.count("\n| D")
    chk("复习计划覆盖 30 天", rows_plan == 30, rows_plan)
    chk("复习计划标注理论依据", "Dunlosky" in plan and "Karpicke" in plan)
    chk("复习计划含交错卷节点", "交错卷" in plan and "D07" in plan)
    quiz = open(os.path.join(OUT, "11_闭卷自测.html"), encoding="utf-8").read()
    chk("自测含分章卷与交错卷", quiz.count("<h2>") >= 8, quiz.count("<h2>"))
    _nq = quiz.count('class="q"')
    chk("自测题量为双份（分章+交错）", _nq % 2 == 0 and _nq >= 2 * npts, _nq)
    chk("自测答案可折叠", quiz.count('class="ans"') == _nq, (quiz.count('class="ans"'), _nq))
    chk("总纲含通俗理解块", md.count("**通俗理解**") == npts, (md.count("**通俗理解**"), npts))

    zt = open(os.path.join(OUT, "06_真题分类练习.html"), encoding="utf-8").read()
    chk("真题页含 7 章分块", zt.count('class="chblock"') >= 7, zt.count('class="chblock"'))

    # 编码与结构
    for fn in FILES:
        p = os.path.join(OUT, fn)
        if not os.path.isfile(p):
            continue
        raw = open(p, "rb").read()
        txt = raw.decode("utf-8", errors="replace")
        chk("%s 无乱码" % fn, "\ufffd" not in txt)
        if fn.endswith(".html"):
            chk("%s 结尾完整" % fn, txt.rstrip().endswith("</html>"))

    print("\n" + "=" * 66)
    print("通过 %d 项 / 失败 %d 项" % (checks - len(fails), len(fails)))
    if fails:
        for f in fails:
            print("  FAIL:", f)
        return 1
    print("两次运行哈希一致，内容校验全部通过。")
    print("知识点 %d 个 / 填空 %d 道 / 真题 %d 道" % (npts, nfills, len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
