# -*- coding: utf-8 -*-
"""图片检查缓存工具（配合 DSH 全局原则第 22 条）

用法：
  python img_cache.py --need  <输出文件或目录> [--sample 3]
      列出本次必须逐张看的图（新增 / 哈希变了 / 结论存疑），再随机抽 N 张待复核
  python img_cache.py --record <图片路径> --verdict ok|doubt [--note "..."]
      记录一张图的检查结论（写回缓存）
  python img_cache.py --stat
      缓存概况
  python img_cache.py --gc [--days 90]
      清理过期条目

缓存：默认 ~/.cache/dsh-img-cache.json（可用 --cache 覆盖）
条目：path / sha256 / w / h / verdict / note / checked_at
"""
import argparse
import glob
import hashlib
import io
import json
import os
import random
import time
from datetime import datetime, timedelta

DEFAULT_CACHE = os.path.join(os.path.expanduser("~"), ".cache", "dsh-img-cache.json")
CACHE = os.environ.get("IMG_CACHE_FILE", DEFAULT_CACHE)
EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg")


def load():
    if os.path.exists(CACHE):
        try:
            return json.load(io.open(CACHE, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save(data):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    io.open(CACHE, "w", encoding="utf-8").write(
        json.dumps(data, ensure_ascii=False, indent=0))
    size = os.path.getsize(CACHE) / 1024
    print("缓存已写：%d 条 / %.1f KB" % (len(data), size))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dims(p):
    if p.lower().endswith(".svg"):
        return (0, 0)
    try:
        from PIL import Image
        with Image.open(p) as im:
            return im.size
    except Exception:
        return (0, 0)


def collect(target):
    if os.path.isdir(target):
        out = []
        for e in EXTS:
            out += glob.glob(os.path.join(target, "**", "*" + e), recursive=True)
        return sorted(out)
    return [target] if os.path.isfile(target) else []


def need(target, sample=3):
    data = load()
    must, rest = [], []
    for p in collect(target):
        entry = data.get(p)
        dig = sha(p)
        if entry is None:
            must.append((p, "新增"))
        elif entry.get("sha256") != dig:
            must.append((p, "内容已变"))
        elif entry.get("verdict") == "doubt":
            must.append((p, "上次存疑"))
        else:
            rest.append(p)
    pick = random.sample(rest, min(sample, len(rest))) if rest else []
    print("必须逐张看：%d 张" % len(must))
    for p, why in must:
        print("   [%s] %s" % (why, p))
    print("随机抽样：%d 张（未变更池 %d 张）" % (len(pick), len(rest)))
    for p in pick:
        print("   [抽样] %s" % p)
    return must, pick


def record(path, verdict, note=""):
    data = load()
    w, h = dims(path)
    data[path] = {"sha256": sha(path), "w": w, "h": h, "verdict": verdict,
                  "note": note, "checked_at": datetime.now().isoformat(timespec="seconds")}
    save(data)


def stat():
    data = load()
    ok = sum(1 for v in data.values() if v.get("verdict") == "ok")
    doubt = sum(1 for v in data.values() if v.get("verdict") == "doubt")
    print("缓存：%d 条（ok %d / doubt %d）｜ %.1f KB"
          % (len(data), ok, doubt, os.path.getsize(CACHE) / 1024 if os.path.exists(CACHE) else 0))


def gc(days=90):
    data = load()
    cut = datetime.now() - timedelta(days=days)
    drop = []
    for p, v in list(data.items()):
        try:
            t = datetime.fromisoformat(v.get("checked_at", "2000-01-01T00:00:00"))
        except Exception:
            t = datetime(2000, 1, 1)
        if t < cut or not os.path.exists(p):
            drop.append(p)
            data.pop(p)
    save(data)
    print("清理 %d 条（阈值 %d 天或文件已不存在）" % (len(drop), days))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--need", metavar="TARGET")
    ap.add_argument("--sample", type=int, default=3)
    ap.add_argument("--record", metavar="IMAGE")
    ap.add_argument("--verdict", default="ok", choices=("ok", "doubt"))
    ap.add_argument("--note", default="")
    ap.add_argument("--stat", action="store_true")
    ap.add_argument("--gc", action="store_true")
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--cache", default=None, help="缓存文件路径（默认 ~/.cache/dsh-img-cache.json）")
    a = ap.parse_args()
    global CACHE
    if a.cache:
        CACHE = a.cache
    if a.need:
        need(a.need, a.sample)
    elif a.record:
        record(a.record, a.verdict, a.note)
    elif a.stat:
        stat()
    elif a.gc:
        gc(a.days)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
