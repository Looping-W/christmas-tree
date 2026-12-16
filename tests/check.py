# -*- coding: utf-8 -*-
"""JS 语法检查：从主 HTML 抽出 ES Module 做 node --check。

只依赖 Node.js，clone 下来即可运行：

    python tests/check.py

检查失败时以非零码退出，方便以后接 CI。
"""
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "particle-christmas-tree.html")

fails = []


def say(step, ok, detail):
    mark = "OK  " if ok else "FAIL"
    print("[%s] %-6s %s" % (mark, step, detail))
    if not ok:
        fails.append(step)


def find_node():
    cand = [os.environ.get("NODE"), shutil.which("node")]
    cand += glob.glob(os.path.join(
        os.environ.get("LOCALAPPDATA", ""), "Doubao", "User Data",
        "sandbox_runtime", "bases", "*", "node", "node.exe"))
    cand += [r"C:\Program Files\nodejs\node.exe"]
    for c in cand:
        if c and os.path.isfile(c):
            return c
    return None


def check_syntax():
    """直接从主 HTML 抽出 <script type="module"> 做 node --check。

    不经过 build/ 下的测试副本：那是给浏览器离线测试注入钩子用的，
    而且依赖 mk_vendor 下载的本地 three，语法检查不需要这些。
    """
    node = find_node()
    if not node:
        return say("语法", False,
                   "找不到 node（安装 Node.js，或设 NODE 指向 node.exe）")

    text = io.open(MAIN, encoding="utf-8").read()
    m = re.search(r'<script type="module">(.*?)</script>', text, re.S)
    if not m:
        return say("语法", False, "主文件里找不到 <script type=\"module\">")

    fd, tmp = tempfile.mkstemp(suffix=".mjs")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(m.group(1))
        r = subprocess.run([node, "--check", tmp],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return say("语法", False,
                       "node --check 报错：\n" + (r.stdout + r.stderr).strip())
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass

    say("语法", True, "node --check 通过（主文件 %d 行）" % len(text.splitlines()))


def main():
    print("项目：%s\n" % ROOT)
    check_syntax()
    print()
    if fails:
        print("失败 %d 项：%s" % (len(fails), "、".join(fails)))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
