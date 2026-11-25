# -*- coding: utf-8 -*-
"""按 JSON 规格批量生成矢量曲线图（SVG），用于知识点讲义的「图解」。

用法：
  python figures_mpl.py --spec figures.demo.json --out 输出/图

规格（figures.demo.json）：
{
  "font": ["Microsoft YaHei", "SimHei"],
  "figures": [
    {"name": "示例1_指数增长",
     "type": "line",
     "title": "示例：指数增长",
     "xlabel": "x", "ylabel": "y",
     "x": [0, 1, 2, 3, 4],
     "series": [{"label": "y=2^x", "y": [1, 2, 4, 8, 16]}],
     "annotate": [{"x": 3, "y": 8, "text": "关键点"}]}
  ]
}

依赖：matplotlib（中文字体走系统字体，缺字体时退化为英文标签）
"""
import argparse
import io
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def setup_font(fonts):
    plt.rcParams["font.sans-serif"] = fonts or ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["svg.fonttype"] = "none"   # 文字保留为文本，便于搜索与缩放


def draw(fig, out_dir):
    x = fig.get("x") or []
    series = fig.get("series") or []
    if not series:
        return None
    plt.figure(figsize=tuple(fig.get("size", (7.2, 4.0))))
    ax = plt.gca()
    for s in series:
        ax.plot(x[:len(s["y"])], s["y"], lw=2, label=s.get("label", ""))
    for a in fig.get("annotate") or []:
        ax.plot(a.get("x"), a.get("y"), "o")
        ax.annotate(a.get("text", ""), (a.get("x"), a.get("y")),
                    xytext=(8, 10), textcoords="offset points", fontsize=9)
    ax.set_title(fig.get("title", ""), fontsize=12, color="#0b3d91")
    ax.set_xlabel(fig.get("xlabel", ""))
    ax.set_ylabel(fig.get("ylabel", ""))
    ax.grid(alpha=.3)
    if len(series) > 1 or any(s.get("label") for s in series):
        ax.legend(fontsize=9)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, fig["name"] + ".svg")
    plt.tight_layout()
    plt.savefig(path, format="svg", bbox_inches="tight", facecolor="white")
    plt.close()
    return path


def main():
    ap = argparse.ArgumentParser(description="按 JSON 规格生成 SVG 曲线图")
    ap.add_argument("--spec", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures.demo.json"))
    ap.add_argument("--out", default="输出/图")
    a = ap.parse_args()
    spec = json.load(io.open(a.spec, encoding="utf-8"))
    setup_font(spec.get("font"))
    n = 0
    for fig in spec.get("figures", []):
        p = draw(fig, a.out)
        if p:
            n += 1
            print("%-28s %6.1f KB" % (os.path.basename(p), os.path.getsize(p) / 1024))
    print("生成 %d 张 → %s" % (n, os.path.abspath(a.out)))


if __name__ == "__main__":
    main()
