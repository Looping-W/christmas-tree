# 粒子圣诞树

一个单文件 Three.js 粒子圣诞树。轻点星海，星星坠落并卷起星光成树。成树后可以放烟花、拨动星尘、举起食指许愿，欣赏星光组成的节日祝福。

在线体验：<https://looping-w.github.io/christmas-tree/>

## 技术栈

- 原生 HTML / CSS / JavaScript（ES Module），无打包步骤
- [Three.js](https://threejs.org/) 粒子渲染与后期辉光（CDN + importmap）
- [MediaPipe](https://developers.google.com/mediapipe) 手势识别
- [Web Audio API](https://developer.mozilla.org/docs/Web/API/Web_Audio_API) 实时合成音效与播放音乐

## 快速开始

**直接打开**

双击 `particle-christmas-tree.html` 即可，首次加载需联网从 CDN 拉取依赖。

**鼠标与触屏**

轻点星海开始。成树后，点夜空轮流绽放球形、金色垂柳、双色双层和星环烟花。轻点树顶星星触发金色流光，长按星星约 1.5 秒许愿。祝福结束后会有三颗流星划过，也可点「跳过祝福」或按 Esc 提前返回。

长按树身约半秒可将树散成星尘，滑动拨开星尘，轻点重新成树。

成树后，手势未开启且小窗收起时，静置约 6.5 秒会隐藏控件。移动鼠标、触屏或按键即可唤回。

**手势交互**

手势识别需要摄像头权限，而浏览器只在安全上下文（https 或 localhost）开放摄像头。直接双击若无法开启摄像头，推荐使用上面的在线地址，或在项目根目录起一个本地静态服务：

```bash
python -m http.server 8000
# 访问 http://localhost:8000/particle-christmas-tree.html
```

左上角的小窗可以拖动。收起小窗会保留手势识别，点击「关闭摄像头」可停止采集。

所有手势左右手都可以做。伸出食指点亮星海，然后放下手。成树后，单独伸出食指朝上，保持约 1.5 秒即可许愿，无需对准树顶。中途放下手可以取消。

竖起拇指放烟花，保持手势会每隔约 1.5 秒再放一束，放下拇指就停止发射。食指和中指伸直并拢触发流光，拇指和食指捏合切换飘雪。张开手掌散开星尘，握拳收回。

**音乐播放器**

右上角音乐开关下方可以切到上一首或下一首，首尾循环。待机时可以预选曲目，星光汇聚时音乐淡入。关闭音乐后切歌会保持静音。

用同名文件替换 `music/01.mp3` ~ `music/04.mp3` 即可，播放列表会自动循环。

## 目录结构

```
particle-christmas-tree.html   主程序（HTML/CSS/JS 单文件）
index.html                     GitHub Pages 入口，跳转到主程序
assets/                        分享预览图等静态资源
music/                         背景音乐（01–04.mp3）
tests/                         语法检查与构建、测试辅助脚本
legacy/                        早期版本存档
LICENSE                        MIT
```

## 检查

修改代码后可运行基础检查（需要 [Node.js](https://nodejs.org/)，脚本本身只用 Python 标准库）：

```bash
python tests/check.py
```

它会从主文件中抽出 ES Module 做 `node --check`；失败时以非零码退出。
