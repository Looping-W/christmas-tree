# -*- coding: utf-8 -*-
"""一把梭回归：语法 / 分区行号 / 设计红线 / vendor 完整性。

用法：
    python tests/check.py          # 只检查
    python tests/check.py --fix    # 顺带把 HANDOFF 里的分区行号改成实际值

任一项失败都会以非零码退出，方便以后接 CI。
"""
import glob
import io
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = os.path.join(ROOT, "particle-christmas-tree.html")
BUILT = os.path.join(ROOT, "build", "tree-final.html")
MJS = os.path.join(ROOT, "build", "check-now.mjs")
DOC = os.path.join(ROOT, "docs", "HANDOFF.md")

VENDOR_NEED = ["three.module.js"] + [
    os.path.join("addons", p) for p in [
        "postprocessing/EffectComposer.js",
        "postprocessing/RenderPass.js",
        "postprocessing/UnrealBloomPass.js",
        "postprocessing/OutputPass.js",
        "postprocessing/Pass.js",
        "postprocessing/ShaderPass.js",
        "postprocessing/MaskPass.js",
        "shaders/CopyShader.js",
        "shaders/LuminosityHighPassShader.js",
        "shaders/OutputShader.js",
    ]
]

fails = []


def say(step, ok, detail):
    mark = "OK  " if ok else "FAIL"
    print("[%s] %-8s %s" % (mark, step, detail))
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


def find_py():
    for c in [sys.executable, shutil.which("python"), shutil.which("python3")]:
        if c and os.path.isfile(c):
            return c
    return None


# ---------------------------------------------------------------- 1 语法
def check_syntax():
    py = find_py()
    node = find_node()
    if not py:
        return say("语法", False, "找不到 python")
    if not node:
        return say("语法", False, "找不到 node（设 NODE 环境变量或装 Node）")

    need_build = (not os.path.isfile(BUILT)
                  or os.path.getmtime(BUILT) < os.path.getmtime(MAIN))
    if need_build:
        r = subprocess.run([py, os.path.join(ROOT, "tests", "mk_final.py")],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return say("语法", False, "mk_final.py 失败：\n" + (r.stdout + r.stderr).strip())

    r = subprocess.run([py, os.path.join(ROOT, "tests", "extract.py")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return say("语法", False, "extract.py 失败：\n" + (r.stdout + r.stderr).strip())

    r = subprocess.run([node, "--check", MJS], capture_output=True, text=True)
    if r.returncode != 0:
        return say("语法", False, "node --check 报错：\n" + (r.stdout + r.stderr).strip())

    n = len(io.open(MAIN, encoding="utf-8").read().splitlines())
    say("语法", True, "node --check 通过（主文件 %d 行）" % n)


# ------------------------------------------------------- 2 分区行号对齐
SEC_RE = re.compile(r"^ {4,6}(\d\d(?:-\d+)?) (\S.*)$")
DOC_RE = re.compile(r"^\|\s*(\d+)\s*\|\s*(\d\d(?:-\d+)?)\s", re.M)


def scan_sections():
    """只扫 <script type="module"> 之后的分区标题，行号用主文件绝对行号。

    文件头那张目录表故意不扫：它是给人看的摘要，正文才是准（而且它曾经漂过）。
    """
    text = io.open(MAIN, encoding="utf-8").read()
    cut = text.find('<script type="module">')
    if cut < 0:
        return []
    start = text[:cut].count("\n") + 1
    out = []
    for i, line in enumerate(text[cut:].splitlines(), start):
        m = SEC_RE.match(line)
        if not m:
            continue
        tail = m.group(2).strip()
        if tail.endswith(";") or "=" in tail or tail.startswith("//"):
            continue
        out.append((m.group(1), i, tail))
    return out


def check_sections(fix):
    secs = scan_sections()
    if not secs:
        return say("分区行号", False, "主文件里没扫到分区标题")

    seen, dup = {}, []
    for sid, ln, _ in secs:
        if sid in seen:
            dup.append(sid)
        seen[sid] = ln
    if dup:
        print("        重复的分区号：" + "、".join(sorted(set(dup))))
        return say("分区行号", False, "%d 个分区号重复" % len(set(dup)))

    doc = io.open(DOC, encoding="utf-8").read()
    rows = DOC_RE.findall(doc)
    if not rows:
        return say("分区行号", False, "HANDOFF 里没找到分区表")

    doc_map = {sid: int(lineno) for lineno, sid in rows}
    bad = []
    undoc = [sid for sid in seen if sid not in doc_map]
    for sid, old in doc_map.items():
        if sid not in seen:
            bad.append((sid, old, None))
        elif old != seen[sid]:
            bad.append((sid, old, seen[sid]))

    if not bad and not undoc:
        return say("分区行号", True, "%d 项全部对齐" % len(seen))

    if fix and bad:
        new = doc
        for sid, old, act in bad:
            if act is not None:
                new = new.replace("| %d | %s " % (old, sid), "| %d | %s " % (act, sid))
        io.open(DOC, "w", encoding="utf-8", newline="\n").write(new)
        left = [b for b in bad if b[2] is None]
        if not left and not undoc:
            return say("分区行号", True, "已修正 %d 处并写回 HANDOFF" % len(bad))
        bad = left

    for sid, old, act in bad:
        if act is None:
            print("        %s：HANDOFF 有这个分区，正文里没有" % sid)
        else:
            print("        %s：HANDOFF 写 %d 行，实际 %d 行" % (sid, old, act))
    for sid in undoc:
        print("        %s：正文有这段（%d 行），HANDOFF 表里没有" % (sid, seen[sid]))
    say("分区行号", False, "%d 处不一致（加 --fix 自动改文档）" % (len(bad) + len(undoc)))


# ------------------------------------------------------------ 3 设计红线
def check_redlines():
    t = io.open(MAIN, encoding="utf-8").read()
    rules = [
        ("duck 必须为 0", len(re.findall(r"duck", t)), 0),
        ("BURST_K 必须为 0", len(re.findall(r"BURST_K", t)), 0),
        ("tone 里的滑音必须正好 3 处",
         len(re.findall(r"tone\(\{(?:(?!\}\);).)*?f1:", t, re.S)), 3),
        ("emoji 必须为 0",
         len(re.findall(r"[\u2600-\u27BF]", t))
         + len(re.findall(r"[\U0001F000-\U0001FAFF]", t)), 0),
    ]
    bad = [(name, got, want) for name, got, want in rules if got != want]
    if bad:
        for name, got, want in bad:
            print("        %s：实际 %d，应为 %d" % (name, got, want))
        return say("红线", False, "%d 条不符" % len(bad))
    say("红线", True, "duck 0 / BURST_K 0 / 滑音 3 / emoji 0")


# --------------------------------------------------------------- 4 vendor
def check_vendor():
    base = os.path.join(ROOT, "build", "vendor")
    miss = [p for p in VENDOR_NEED if not os.path.isfile(os.path.join(base, p))]
    if miss:
        print("        缺 " + "、".join(miss[:4]) + ("…" if len(miss) > 4 else ""))
        return say("vendor", False, "缺 %d 个文件（先跑 python tests/mk_vendor.py）" % len(miss))
    say("vendor", True, "%d 个文件齐全" % len(VENDOR_NEED))


def main():
    fix = "--fix" in sys.argv
    print("项目：%s\n" % ROOT)
    check_syntax()
    check_sections(fix)
    check_redlines()
    check_vendor()
    print()
    if fails:
        print("失败 %d 项：%s" % (len(fails), "、".join(fails)))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
