# 粒子圣诞树

一个单文件 Three.js 粒子圣诞树：星海待机、星星坠落、螺旋卷星成树，并支持烟花、金色流光、星尘炸开、飘雪等手势交互，内置合成音效与背景音乐。

在线体验：<https://looping-w.github.io/christmas-tree/>

## 技术栈

- 原生 HTML / CSS / JavaScript（ES Module），无打包步骤
- [Three.js](https://threejs.org/) 粒子渲染与后期辉光（CDN + importmap）
- [MediaPipe](https://developers.google.com/mediapipe) 手势识别
- [Web Audio API](https://developer.mozilla.org/docs/Web/API/Web_Audio_API) 实时合成音效与播放音乐

## 快速开始

**直接打开**

双击 `particle-christmas-tree.html` 即可，首次加载需联网从 CDN 拉取依赖。

**手势交互**

手势识别需要摄像头权限，而浏览器只在安全上下文（https 或 localhost）开放摄像头。直接双击若无法开启摄像头，推荐使用上面的在线地址，或在项目根目录起一个本地静态服务：

```bash
python -m http.server 8000
# 访问 http://localhost:8000/particle-christmas-tree.html
```

**更换音乐**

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
