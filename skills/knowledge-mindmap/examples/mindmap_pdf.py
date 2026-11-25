# -*- coding: utf-8 -*-
"""HTML → 打印版 → PDF → 多副本同步（一条命令）

用法：
  python mindmap_pdf.py --html 输出/08_知识体系导图.html \
      --pdf "<交付目录>/08_知识体系导图.pdf" \
      --copy-to "<副本目录1>" --copy-to "<副本目录2>"

默认（不带参数）：
  --html  examples/输出/08_知识体系导图.html
  --pdf   examples/输出/08_知识体系导图.pdf

依赖：Microsoft Edge（或 Chromium），可用 --edge 指定可执行文件。
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.abspath(__file__))

PRINT_CSS = """
<style id="printskin">
@page { size: A4; margin: 13mm 11mm 15mm 11mm; }
body, body * { background:#fff !important; color:#1a1a1a !important; box-shadow:none !important; }
h1,h2,h3 { color:#0b3d91 !important; }
.kdef { background:#f6f8fc !important; border-left:3px solid #0b3d91 !important; }
.fx   { background:#f4f7ff !important; border:1px solid #cfd8e4 !important; }
.sym  { color:#334155 !important; }
.calc { background:#fffdf5 !important; border-left:3px solid #b45309 !important; }
.exa  { color:#166534 !important; } .exp { color:#92400e !important; } .exd { color:#1d4ed8 !important; }
details { open: true; }
.fig  { border:1px solid #cfd8e4 !important; }
</style>
</head>"""


def find_edge(explicit=None):
    if explicit and os.path.exists(explicit):
        return explicit
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/usr/bin/chromium", "/usr/bin/google-chrome",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(p):
            return p
    return None


def open_all_details(html):
    """把 <details ...> 全部展开，保证打印时内容不折叠。"""
    return html.replace("<details>", "<details open>").replace(
        '<details class="', '<details open class="')


def build_print_html(src_html, out_print):
    html = open(src_html, encoding="utf-8").read()
    html = open_all_details(html)
    html = html.replace("</head>", PRINT_CSS, 1)
    os.makedirs(os.path.dirname(out_print) or ".", exist_ok=True)
    open(out_print, "w", encoding="utf-8").write(html)
    print("打印版：%s（%.1f KB）" % (out_print, os.path.getsize(out_print) / 1024))
    return out_print


def to_pdf(print_html, pdf_path, edge):
    os.makedirs(os.path.dirname(pdf_path) or ".", exist_ok=True)
    url = "file:///" + os.path.abspath(print_html).replace("\\", "/")
    cmd = [edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--print-to-pdf=%s" % os.path.abspath(pdf_path), url]
    subprocess.run(cmd, check=False, timeout=180)
    for _ in range(20):
        if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            break
        time.sleep(0.5)
    if not os.path.exists(pdf_path):
        raise SystemExit("PDF 生成失败：%s" % pdf_path)
    print("PDF：%s（%.1f KB）" % (pdf_path, os.path.getsize(pdf_path) / 1024))


def copy_retry(src, dst, tries=3, delay=3.0):
    """复制并逐字节校验；目标被占用时重试；源=目标直接跳过。"""
    import hashlib
    if os.path.abspath(src) == os.path.abspath(dst):
        return True
    sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    last = None
    for i in range(1, tries + 1):
        try:
            shutil.copy2(src, dst)
            if sha(src) != sha(dst):
                raise IOError("复制后哈希不一致: %s" % dst)
            return True
        except (PermissionError, OSError) as e:
            last = e
            print("  复制被占用（第 %d/%d 次）：%s" % (i, tries, os.path.basename(dst)))
            if i < tries:
                time.sleep(delay)
    print("  ✘ 复制失败：%s（%s）" % (dst, last))
    return False


def main():
    ap = argparse.ArgumentParser(description="HTML → 打印版 → PDF → 多副本")
    ap.add_argument("--html", default=os.path.join(BASE, "输出", "08_知识体系导图.html"))
    ap.add_argument("--pdf", default=os.path.join(BASE, "输出", "08_知识体系导图.pdf"))
    ap.add_argument("--print-out", default=None, help="打印版 HTML 路径（默认输出目录/_打印版.html）")
    ap.add_argument("--copy-to", action="append", default=[], help="复制到该目录（可多次）")
    ap.add_argument("--edge", default=None)
    a = ap.parse_args()

    if not os.path.exists(a.html):
        raise SystemExit("找不到 HTML：%s" % a.html)
    edge = find_edge(a.edge)
    print_p = a.print_out or os.path.join(os.path.dirname(a.pdf) or ".", "_打印版.html")

    build_print_html(a.html, print_p)
    if edge:
        to_pdf(print_p, a.pdf, edge)
    else:
        print("未找到浏览器，跳过 PDF（可用 --edge 指定）")

    bad = 0
    targets = list(a.copy_to)
    for t in targets:
        for src, name in ((a.html, os.path.basename(a.html)), (a.pdf, os.path.basename(a.pdf))):
            if not os.path.exists(src):
                continue
            if not copy_retry(src, os.path.join(t, name)):
                bad += 1
    if targets:
        print("副本同步：%d 个目标，失败 %d" % (len(targets), bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
