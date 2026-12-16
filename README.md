# 粒子圣诞树

单文件 Three.js 粒子圣诞树：星海待机 → 星星坠落弹跳 → 螺旋卷星成树 → 手势交互（烟花 / 金色流光 / 星尘炸开 / 飘雪）。

在线看：<https://looping-w.github.io/christmas-tree/>

## 打开

双击 `particle-christmas-tree.html` 即可（需联网加载 Three.js）。手机直接开也行，但手势要摄像头 + Chrome；想试手势最稳的是开上面那个在线地址（https 才给摄像头权限）。

## 目录

```
particle-christmas-tree.html   唯一交付物，改这个
index.html                     GitHub Pages 入口，只负责跳到主文件
assets/preview.jpg             链接分享时的预览图（og:image）
music/                         四首背景音乐，播完自动回到第一首
tests/                         构建与回归脚本（check.py / mk_vendor.py / mk_final.py …）
legacy/                        v1 基线，仅参照，不要改
build/                         脚本产物，不进仓库，删了可重建
```

`docs/HANDOFF.md` 是本地的开发交接文档，已加入 `.gitignore`，不进仓库。

## 改代码前后

```bash
python tests/check.py          # 语法 + 分区行号 + 设计红线 + vendor + 常量，五项全过再动手
python tests/check.py --fix    # 分区行号 / 常量漂了，自动改文档
```

设计红线（不要引入渐变、外发光、圆角卡片、emoji 图标、滑音音效）写在本地 `docs/HANDOFF.md`，改之前先读。
