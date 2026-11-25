# -*- coding: utf-8 -*-
"""输出目录 → 多个交付/副本目录的哈希同步

用法：
  python sync_outputs.py --src 输出 --dest "<交付目录>" --dest "<副本目录>"
  python sync_outputs.py --src 输出 --dest "<交付目录>" --skip 08_打印版.html

规则：
- 逐文件复制后比对 sha256，差异非 0 即退出码 1（不静默）
- 目标被占用时重试 3 次；源与目标同路径直接跳过
- --skip 可多次指定要排除的文件名
"""
import argparse
import hashlib
import os
import shutil
import sys
import time


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def copy_retry(src, dst, tries=3, delay=2.0):
    if os.path.abspath(src) == os.path.abspath(dst):
        return True
    for i in range(1, tries + 1):
        try:
            shutil.copy2(src, dst)
            if sha(src) != sha(dst):
                raise IOError("哈希不一致: %s" % dst)
            return True
        except (PermissionError, OSError) as e:
            print("  占用重试 %d/%d: %s" % (i, tries, os.path.basename(dst)))
            if i < tries:
                time.sleep(delay)
            else:
                print("  ✘ 复制失败: %s（%s）" % (dst, e))
    return False


def main():
    ap = argparse.ArgumentParser(description="输出目录多副本哈希同步")
    ap.add_argument("--src", required=True)
    ap.add_argument("--dest", action="append", required=True)
    ap.add_argument("--skip", action="append", default=[])
    a = ap.parse_args()

    if not os.path.isdir(a.src):
        raise SystemExit("源目录不存在：%s" % a.src)
    files = [f for f in sorted(os.listdir(a.src))
             if os.path.isfile(os.path.join(a.src, f)) and f not in a.skip]
    if not files:
        print("源目录没有可同步文件")
        return 0
    bad = 0
    for f in files:
        s = os.path.join(a.src, f)
        for d in a.dest:
            os.makedirs(d, exist_ok=True)
            if not copy_retry(s, os.path.join(d, f)):
                bad += 1
    print("同步 %d 个文件 → %d 个目标 ｜ 失败 %d" % (len(files), len(a.dest), bad))
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
