"""把 three@0.160.0 的商品和 addons 依赖树抓到 build/vendor/，供离线测试用。

从主文件的 importmap 出发，顺着 addons 内部的相对 import 递归下载，
只抓实际用到的文件（整棵 examples/jsm 有好几 MB，没必要）。
"""
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "vendor")

VERSION = "0.160.0"
BASES = [
    "https://fastly.jsdelivr.net/npm/three@" + VERSION + "/",
    "https://cdn.jsdelivr.net/npm/three@" + VERSION + "/",
]
ADDONS_PREFIX = "examples/jsm/"

# 主文件里 import 的入口
ENTRY_ADDONS = [
    "postprocessing/EffectComposer.js",
    "postprocessing/RenderPass.js",
    "postprocessing/UnrealBloomPass.js",
    "postprocessing/OutputPass.js",
]

FETCH_RE = re.compile(r"""(?:from|import)\s+['"]([^'"]+)['"]""")


def fetch(rel):
    last = None
    for base in BASES:
        url = base + rel
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except Exception as e:      # noqa: BLE001
            last = e
    raise SystemExit("抓取失败: %s (%s)" % (rel, last))


def save(rel, data):
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(data)
    return len(data)


def norm(base_rel, spec):
    """把 addons 内部的相对路径解析成 examples/jsm 下的规范路径"""
    if not spec.startswith("."):
        return None
    base_dir = os.path.dirname(base_rel)
    joined = os.path.normpath(os.path.join(base_dir, spec)).replace("\\", "/")
    return joined


def main():
    os.makedirs(OUT, exist_ok=True)

    # 1) three 主体
    data = fetch("build/three.module.js")
    n = save("three.module.js", data)
    print("three.module.js  %6.1f KB" % (n / 1024.0))

    # 2) addons 广度优先
    queue = list(ENTRY_ADDONS)
    seen = set()
    total = 0
    while queue:
        rel = queue.pop(0)
        if rel in seen:
            continue
        seen.add(rel)
        src_rel = ADDONS_PREFIX + rel
        data = fetch(src_rel)
        n = save("addons/" + rel, data)
        total += n
        print("%-52s %6.1f KB" % (rel, n / 1024.0))

        text = data.decode("utf-8", "replace")
        for spec in FETCH_RE.findall(text):
            nxt = norm(rel, spec)
            if nxt and nxt not in seen:
                queue.append(nxt)

    print("-" * 60)
    print("addons %d 个，共 %.1f KB" % (len(seen), total / 1024.0))

    # 3) 自检：每个本地文件的每个相对 import 都要有对应文件
    missing = []
    for rel in sorted(seen):
        p = os.path.join(OUT, "addons", rel)
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            txt = f.read()
        for spec in FETCH_RE.findall(txt):
            if spec == "three" or spec.startswith("three/"):
                continue
            nxt = norm(rel, spec)
            if nxt is None:
                missing.append((rel, spec))
                continue
            if not os.path.exists(os.path.join(OUT, "addons", nxt)):
                missing.append((rel, spec))
    if missing:
        print("!! 缺文件:")
        for rel, spec in missing:
            print("   %s -> %s" % (rel, spec))
        return 1
    if not os.path.exists(os.path.join(OUT, "three.module.js")):
        print("!! 缺 three.module.js")
        return 1
    print("自检通过：全部 import 都能在本地找到")
    return 0


if __name__ == "__main__":
    sys.exit(main())
