# -*- coding: utf-8 -*-
"""从测试副本（没有则用主文件）里抽出 module 脚本，供 node --check 用。

用法：python tests/extract.py
输出：build/check-now.mjs
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILT = os.path.join(ROOT, "build", "tree-final.html")
MAIN = os.path.join(ROOT, "particle-christmas-tree.html")
OUT = os.path.join(ROOT, "build", "check-now.mjs")

src = BUILT if os.path.isfile(BUILT) else MAIN
s = io.open(src, encoding="utf-8").read()
m = re.search(r'<script type="module">(.*?)</script>', s, re.S)
if not m:
    print('找不到 <script type="module">，检查 %s' % src)
    sys.exit(1)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
io.open(OUT, "w", encoding="utf-8", newline="\n").write(m.group(1))
print("extracted %d chars from %s" % (len(m.group(1)), os.path.basename(src)))
