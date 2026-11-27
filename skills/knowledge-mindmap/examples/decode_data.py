# -*- coding: utf-8 -*-
"""为每道题生成「数据解读」：参数怎么从题干读出来 + 专业数据的通用解读法。

写回 kb：examples.json / extra.json / scenarios.json 的每题
  data:   [{sym, value, unit, quote, method}]   作答用到的实际参数
  decode: [{token, meaning, method}]            专业数据的解读（轮胎规格等）

运行：python decode_data.py
"""
import io
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(BASE, "kb")

# ---------------------------------------------------------------- 专业写法规则
# (正则, 名称, 含义模板, 通用解读法)
RULES = [
    (r"\d{3}/\d{2}\s*R\s*\d{2}", "轮胎规格",
     "如 225/45R18：225 = 断面宽度(mm)；45 = 扁平比(%)，即断面高/断面宽；R = 子午线结构；18 = 轮辋直径(英寸)",
     "通用读法：①断面高 = 断面宽 × 扁平比；②轮胎外径 = 轮辋直径×25.4 + 2×断面高；"
     "③滚动半径 r 约等于外径的一半（工程上再乘 0.96~0.98 的变形系数）。"
     "换轮胎后：驱动力 F_t ∝ 1/r（r 变大→起步变肉）、表显车速 ∝ 1/r（r 变大→表显偏慢）、"
     "同一挡位同一车速下发动机转速下降。"),
    (r"\d+(?:\.\d+)?\s*%", "百分比（坡度/负荷率/效率等）",
     "百分比在不同语境含义不同：坡度 i=tanθ×100%；负荷率 = 实际功率/标定功率；效率 = 输出/输入",
     "先判断语境：出现「坡」按坡度读（i=tanθ，角度 θ=arctan(i/100)）；"
     "出现「负荷率/效率」按比值读；不可直接当角度用。"),
    (r"i[_g0g]*\s*=", "传动比",
     "传动比 = 输入转速/输出转速 = 从动轮齿数/主动轮齿数；变速器 i_g、主减速器 i_0、总传动比 i_g·i_0",
     "用传动比求车速：u_a = 0.377·r·n/(i_g·i_0)（r 用 m、n 用 r/min、u 用 km/h）。"),
    (r"r\s*/\s*min|r/min", "转速",
     "发动机或车轮转速单位：转/分钟",
     "与车速换算时注意单位：n(r/min)、r(m)、u(km/h) 用 u = 0.377·r·n/i 直接算，不需要再除 60。"),
    (r"\bkW\b", "功率",
     "功率单位千瓦；与转矩关系 P(kW) = T(N·m)·n(r/min)/9550",
     "见到 kW 先分清是「发动机标定功率」还是「阻力功率」；阻力功率 P = F·u/(3600·η_T)。"),
    (r"N\s*·\s*m", "转矩",
     "转矩单位牛·米；与功率互算用 T = 9550·P/n",
     "转矩乘传动比与效率得驱动力矩：T_t = T_tq·i_g·i_0·η_T，再除半径得 F_t。"),
    (r"\bN/rad\b", "侧偏刚度",
     "单位牛/弧度：轮胎侧偏角每变化 1 rad 产生的侧偏力",
     "注意符号约定：本资料取正幅值（k>0），公式用 K = m/L²(b/k1 − a/k2)。"),
    (r"\bφ\s*=\s*0?\.\d+|附着系数", "附着系数 φ",
     "路面附着系数 = 附着力/法向力；干燥 0.7~0.8、湿滑 0.4~0.5、冰雪 0.1~0.2",
     "用于附着条件 F_x ≤ φ·F_z 与最大减速度 a = φ·g；判断抱死顺序时与同步附着系数 φ0 比较。"),
    (r"\bm/s²\b", "加速度",
     "减速度/加速度单位；制动时 a_max = φ·g",
     "制动距离公式里 a 用 m/s²，与车速 km/h 混用要先除 3.6。"),
    (r"\bkm/h\b", "车速",
     "常用单位；公式里多要求 m/s",
     "换算：m/s = km/h ÷ 3.6；看到 100 km/h 先换成 27.8 m/s 再代入。"),
    (r"\bkg\b", "质量",
     "整车质量 m 或簧上质量 m₂；注意两者不是一回事",
     "算动力性/制动用整车质量；算平顺性、侧倾用簧上质量。"),
    (r"\bmm\b", "长度（毫米）",
     "毫米；公式里通常要换成 m",
     "mm ÷ 1000 = m；轮胎断面高、离地间隙常用 mm 给。"),
    (r"C_?D|风阻系数", "空气阻力系数",
     "C_D 无量纲；轿车 0.28~0.35，SUV 更大",
     "空气阻力 F_w = C_D·A·u_a²/21.15（A 用 m²、u 用 km/h）。"),
]

# ---------------------------------------------------------------- 参数抽取
# 形如  m=1500 kg / L=2.7 m / k1=90000 N/rad / φ=0.9 / u0=100 km/h
PARAM = re.compile(
    r"(?P<sym>[A-Za-zα-ωΑ-Ω_][A-Za-z0-9_α-ωΑ-Ω′″]{0,5})\s*[=＝]\s*"
    r"(?P<val>-?\d+(?:\.\d+)?(?:×10[-⁻]?\d+)?)\s*"
    r"(?P<unit>km/h|m/s²|m/s2|N/rad|N·m|N|kW|kg|mm|m|%|s|rad|°)?")
# 形如  30% 坡度 / 100 km/h 车速 / 3000 r/min 这类「无符号」数据
BARE = re.compile(r"(?<![\w.=])(?P<val>\d+(?:\.\d+)?)\s*(?P<unit>km/h|r/min|kW|N·m|N/rad|m/s²|kg|mm|%|°)(?![\w])")




TIRE = re.compile(r"(\d{3})/(\d{2})\s*R\s*(\d{2})")


def tire_rows(text):
    """轮胎规格 → 逐参数数据行（含算出的断面高、外径、滚动半径）。"""
    rows, dec = [], []
    specs = []
    for m in TIRE.finditer(text):
        w, ratio, rim = int(m.group(1)), int(m.group(2)), int(m.group(3))
        side = w * ratio / 100.0
        outer = rim * 25.4 + 2 * side
        rr = outer / 2 / 1000 * 0.97
        specs.append((m.group(0), w, ratio, rim, side, outer, rr))
        rows += [
            {"sym": "断面宽", "value": str(w), "unit": "mm",
             "quote": take_quote(text, m.start()), "method": "规格第一位数字，单位 mm"},
            {"sym": "扁平比", "value": str(ratio), "unit": "%",
             "quote": take_quote(text, m.start()), "method": "第二位数字，断面高/断面宽"},
            {"sym": "轮辋直径", "value": str(rim), "unit": "in",
             "quote": take_quote(text, m.start()), "method": "R 之后的数字，英寸"},
            {"sym": "断面高", "value": "%.2f" % side, "unit": "mm",
             "quote": "由规格算得：%d×%d%%" % (w, ratio), "method": "断面宽 × 扁平比（算出来的，题面不给）"},
            {"sym": "外径", "value": "%.1f" % outer, "unit": "mm",
             "quote": "轮辋×25.4 + 2×断面高", "method": "%.0f×25.4+2×%.2f" % (rim, side)},
            {"sym": "滚动半径 r", "value": "%.3f" % rr, "unit": "m",
             "quote": "外径/2×0.97（变形折减）", "method": "驱动力 F_t∝1/r、表显车速∝1/r"},
        ]
    if len(specs) >= 2:
        (t1, w1, r1, rim1, s1, o1, rr1), (t2, w2, r2, rim2, s2, o2, rr2) = specs[0], specs[1]
        dw = (o2 - o1) / o1 * 100
        rows.append({"sym": "外径变化", "value": "%+.1f mm（%+.1f%%）" % (o2 - o1, dw), "unit": "",
                     "quote": "%s → %s" % (t1, t2),
                     "method": "外径变大 → 同样车速下发动机转速降低、表显车速偏慢 %.1f%%、驱动力按 1/r 下降" % dw})
        dec.append({"name": "轮胎升级的连带影响", "token": "%s → %s" % (t1, t2),
                    "meaning": "外径 %.1f → %.1f mm（%+.1f%%），滚动半径 %.3f → %.3f m" % (o1, o2, dw, rr1, rr2),
                    "method": "通用判断：外径变化百分比 = 车速表误差百分比（表显偏慢）；驱动力与爬坡能力按 1/r 变化；"
                              "同时检查轮拱间隙、簧下质量增加对平顺性的影响。",
                    "quote": "换胎后「起步变肉、表显偏慢、爬坡变差」三现象同源：滚动半径变大"})
    if specs:
        t1, w1, r1, rim1, s1, o1, rr1 = specs[0]
        dec.append({"name": "轮胎规格", "token": t1,
                    "meaning": "%d = 断面宽(mm)；%d = 扁平比(%%)=断面高/断面宽；R = 子午线；%d = 轮辋直径(英寸)。"
                               "据此算得断面高 %.1f mm、外径 %.1f mm、滚动半径 %.3f m" % (w1, r1, rim1, s1, o1, rr1),
                    "method": "通用读法：断面高=断面宽×扁平比；外径=轮辋×25.4+2×断面高；滚动半径≈外径/2（再乘 0.96~0.98 变形系数）。",
                    "quote": take_quote(text, TIRE.search(text).start())})
    return rows, dec

def unit_norm(u):
    if not u:
        return ""
    u = u.replace("m/s2", "m/s²")
    return u


def take_quote(text, pos, span=26):
    a = max(0, pos - span)
    b = min(len(text), pos + span)
    s = text[a:b].replace("\n", " ").strip()
    return ("…" + s + "…") if a > 0 else (s + "…")


def build_data(q_text, answer_text):
    """从题干抽参数，给出「从哪句读出」与「怎么用」。"""
    data, seen = [], set()
    for m in PARAM.finditer(q_text):
        sym, val, unit = m.group("sym"), m.group("val"), unit_norm(m.group("unit"))
        if len(sym) > 4 or sym.lower() in ("eq", "fig", "tab"):
            continue
        key = (sym, val)
        if key in seen:
            continue
        seen.add(key)
        note = "按题干直接取值"
        if unit == "km/h":
            note = "km/h，代入公式前需除以 3.6 换成 m/s"
        elif unit == "%":
            note = "百分比，按语境判断是坡度/负荷率/效率"
        elif unit == "mm":
            note = "毫米，代入公式前除以 1000 换成 m"
        elif unit in ("N/rad",):
            note = "侧偏刚度，取正幅值"
        elif unit == "kW":
            note = "功率，注意区分标定功率与阻力功率"
        elif unit == "kg":
            note = "质量，注意区分整车质量与簧上质量"
        data.append({"sym": sym, "value": val, "unit": unit,
                     "quote": take_quote(q_text, m.start()),
                     "method": note})
    # 无符号数据（如“坡度 30%”“车速 100 km/h”）
    for m in BARE.finditer(q_text):
        unit = unit_norm(m.group("unit"))
        val = m.group("val")
        key = ("(无符号)", val + unit)
        if key in seen:
            continue
        seen.add(key)
        data.append({"sym": "—", "value": val, "unit": unit,
                     "quote": take_quote(q_text, m.start()),
                     "method": "题干未给符号，按上下文对应到相应物理量"})
    trows, _ = tire_rows(q_text)
    for r in trows:
        if (r["sym"], r["value"]) not in seen:
            seen.add((r["sym"], r["value"]))
            data.append(r)
    # 同一物理量在答案里换算出的中间值，补一条提示
    if answer_text and re.search(r"3\.6", answer_text) and any(d["unit"] == "km/h" for d in data):
        data.append({"sym": "u(m/s)", "value": "见答案首行", "unit": "m/s",
                     "quote": "答案第一步做 km/h → m/s 换算",
                     "method": "÷3.6；这一步是常见丢分点"})
    return data


def build_decode(q_text, answer_text):
    """识别专业写法，给出含义与通用解读法。"""
    text = q_text + " " + (answer_text or "")
    out, seen = [], set()
    for pat, name, meaning, method in RULES:
        for m in re.finditer(pat, text):
            token = m.group(0).strip()
            key = name + token
            if key in seen:
                continue
            seen.add(key)
            out.append({"name": name, "token": token, "meaning": meaning, "method": method,
                        "quote": take_quote(text, m.start())})
            break                      # 每类只留第一处，避免同一单位刷屏
    _, tdec = tire_rows(text)
    if tdec:                      # 轮胎已由专用解码处理，去掉规则表里的通用条目
        out = [x for x in out if x.get("name") not in ("轮胎规格",)]
    return out + tdec


def process(items, kind_tag):
    n_data = n_dec = 0
    for q in items:
        data = build_data(q.get("q", ""), q.get("answer", ""))
        dec = build_decode(q.get("q", ""), q.get("answer", ""))
        q["data"] = data
        q["decode"] = dec
        n_data += len(data)
        n_dec += len(dec)
    return n_data, n_dec


def main():
    global KB
    import argparse
    ap = argparse.ArgumentParser(description="为每道题生成数据解读字段（写回 kb）")
    ap.add_argument("--kb", default=KB)
    a = ap.parse_args()
    KB = a.kb
    total_d = total_c = 0
    for fn in ("examples.json", "extra.json"):
        fp = os.path.join(KB, fn)
        if not os.path.exists(fp):
            print("跳过 %s（不存在）" % fn)
            continue
        obj = json.load(io.open(fp, encoding="utf-8"))
        for ch, blk in obj.items():
            for kind in ("analysis", "calc"):
                d, c = process(blk.get(kind, []), kind)
                total_d += d
                total_c += c
        io.open(os.path.join(KB, fn), "w", encoding="utf-8").write(
            json.dumps(obj, ensure_ascii=False, indent=1))
    sp = os.path.join(KB, "scenarios.json")
    if os.path.exists(sp):
        sc = json.load(io.open(sp, encoding="utf-8"))
        d, c = process(list(sc.values()), "scen")
        total_d += d
        total_c += c
        io.open(sp, "w", encoding="utf-8").write(
            json.dumps(sc, ensure_ascii=False, indent=1))
    else:
        print("跳过 scenarios.json（不存在）")
    print("参数条目 %d ｜ 专业解读条目 %d" % (total_d, total_c))


if __name__ == "__main__":
    main()
