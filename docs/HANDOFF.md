# 粒子圣诞树 · 交接文件

> 新会话第一句请先读这份，再读主文件。写于 2026-12-15。

## 一句话现状

单文件 Three.js 粒子圣诞树，功能完整可运行：`node --check` 通过、控制台 0 报错、桌面与移动 `markupIntegrity` PASS。

**声音已验收（2026-12-15）**：用户在真实 Chrome 里听过了开场、炸开、淡入淡出三段，判定"都还不错"。无头环境永远听不到声（`audio.play()` 被 `NotAllowedError` 拦，见"已验证做不通的路"），这条只能人耳确认，现已关闭。

**工程侧已补齐（2026-12-15）**：`tests/` 收编了全部构建与回归脚本，`build/vendor` 已就位（可随时重建），一条 `python tests/check.py` 就能跑完语法 / 分区行号 / 设计红线 / vendor 四项检查。仓库已 `git init` 并首次提交。

## 文件

| 路径 | 说明 |
|---|---|
| `particle-christmas-tree.html` | 主产物，169KB，单文件，`<script type="module">` + ESM importmap |
| `music\01.mp3`–`04.mp3` | 用户自己下载的四首歌，按 01→02→03→04 循环（`ended` 自动回第一首） |
| `tests\check.py` | **改完代码先跑这个**：语法 / 分区行号 / 红线 / vendor |
| `tests\mk_vendor.py` | 抓 three@0.160.0 到 `build\vendor`（vendor 丢了才需要） |
| `tests\mk_final.py` | 生成离线测试副本 `build\tree-final.html`（注入 `__dbg` / `__dtMul`） |
| `tests\extract.py` | 抽 module 脚本到 `build\check-now.mjs` 给 `node --check` |
| `tests\js\*.js` | 一次性验证脚本（`measure_comet.js` 音效闸门、`test_loop.js` 播放列表） |
| `tests\gesture-test.html` | 环境体检页（摄像头 / MediaPipe 能不能跑） |
| `legacy\particle-christmas-tree-v1.html` | v1 基线，只作参照 |
| `docs\HANDOFF.md` | 本文件 |
| `README.md` | 给外面看的三分钟说明 |

`build\` 不进仓库（`.gitignore` 已排除），删了随时重建。

## 主文件 section 索引

| 行号 | section |
|---|---|
| 452 | 01 配置与画质档位（`CONFIG` / `QUALITY` / `PHASE`） |
| 520 | 01-9 音效（`SFX`，纯代码合成，零音频文件） |
| 925 | 01-10 音乐（`MUSIC`，用户音频文件，代码里一个音符都不写） |
| 1037 | 02 渲染器 / 场景 / 相机 |
| 1097 | 03 程序化贴图（全部 Canvas 生成） |
| 1180 | 04 着色器与材质 |
| 1367 | 06 粒子数据与树形目标 |
| 1585 | 07 主粒子对象 + 辅助系统 |
| 2530 | 08 状态机与交互 |
| 3001 | 09 每帧更新 |
| 3291 | 10 主循环 / 自适应 / 后期 |
| 3532 | 11 手势控制（MediaPipe HandLandmarker，numHands 2） |

## 六态状态机

`STANDBY` 星海待机 → `GATHER`（星星掉落弹地 + 螺旋领航卷星海成树）→ `TREE` ⇄ `BURST`（炸开悬浮，鼠标可推开）⇄ `REGROUP`（握拳螺旋收回）→ `RESET`（重播回星海）

每个 `enter*` 函数都会调 `setHint(p)`，所以 `MUSIC.phase(p)` 挂在 `setHint` 开头一处就覆盖了全部阶段切换。

## 六个手势

| 手势 | 约束 | 稳定帧数 | 作用 |
|---|---|---|---|
| 单指 | 任意手 | 5 | STANDBY → 汇聚 |
| 竖拇指 | 右手 | 4 | TREE → 彩色烟花 |
| 二指 | 右手 | 4 | TREE → 金色流光 |
| 五指张开 | 右手 | 6 | TREE → 炸开成星尘 |
| 握拳 | 任意手 | 4 | BURST → 收回成树 |
| 捏合 | 右手 | 4 | TREE/BURST → 飘雪开/关 |

优先级：右手捏合 > 右手二指 > 右手张开 > 右手竖拇指 > 单指 > 握拳。

## 右上角控制列（A + T1 方案）

竖排四行等宽（桌面 152px / 移动 136px），上两行常驻设置、下两行阶段动作：

```
🔊 音效  [●—]     常驻
♪  音乐  [—●]     常驻
❄  飘雪  [—●]     成树后才长出来
   重播          成树后才长出来
```

- 行容器是 `.trow`（**不是** `.row`——图例里的 `.row` 是另一套东西，撞过一次）
- 胶囊开关是 `.sw`（轨道 30×16 / 圆点 12 / 行程 14px），三个开关共用的唯一状态语言
- 标签和图标永远不变 → 行宽永远不变
- 收起时 `max-height: 0` + `margin-top: -8px`，上面的行永远不动
- 曲目名 `#track` 挂在控制列下沿（`position: absolute; top: 100%`）；手机上限制在列宽里折行，否则会压到树顶的星星

## 怎么验证（这块最难重建，务必照抄）

工作目录一律是**项目根** `D:\Code\Project\AI-3D\christmas-tree`，脚本都在 `tests\`。

0. **先跑一遍体检**：`python tests\check.py`（语法 / 分区行号 / 设计红线 / vendor 四项，全过才有必要往下走）
1. **补 vendor（只在 vendor 丢了时跑一次）**：`python tests\mk_vendor.py` → 递归抓 three@0.160.0 到 `build\vendor\`
2. **生成离线测试副本**：`python tests\mk_final.py` → `build\tree-final.html`
   （把 CDN 换成 `./vendor/...`、把 `const dt = Math.min(rawDt, 0.05);` 换成 `* (window.__dtMul || 1)`、在 `animate();` 前注入 DEBUG 块；缺 vendor 会直接报错退出）
3. **语法检查**：`python tests\extract.py` → `build\check-now.mjs`，然后 `node --check`
4. **起本地服务器**（测试副本靠相对路径取 vendor / 音乐，必须走 http）：
   `python -m http.server 8731 --bind 127.0.0.1`（工作目录 = 项目根，URL 用 `/build/tree-final.html`）
   主文件本身 `file://` 双击就能跑（实测 0 报错），只有测试副本需要服务器。
5. **截图 / 交互**：`shot.py`（html skill 的脚本，CLI 模式自动降级系统 Chrome CDP）
   - 调试模式：`?mode=tree|comet|rocket|rocketbare|click|burst|regroup|regtree|reset|resetburst|legend`
   - `window.__dbg`：`sfx / music / toTree / reset / phase / snow / prog / live / classify / rocketStep / rocketActive / burstStep / front / back / cam / proj / fov / run`
   - 清晰截图加 `--scale 2 --max-width 4000 --format png`（默认会缩到 1000 宽，文字糊）
6. **测音乐**要先把 `music\*.mp3` 拷到 `build\music\`（测试副本的相对路径 `music/01.mp3` 指向 build 下）。**测完删掉，37MB**。
7. **测音效**必须用 `OfflineAudioContext` 离线渲染整条时间线再量：
   把 `window.AudioContext` 覆盖成返回 offline context，先排 `off.suspend(t).then(...resume())` **再** `startRendering()`（顺序反了会直接死等）。
   **注意：一个页面 load 内 `SFX` 只能绑定一个 context，第二次 render 会静音，必须分多次 shot.py 调用。**
   现成例子：`tests\js\measure_comet.js`（数振荡器判断音效有没有被闸门挡掉，用 `&g=1.2` 传参）、`tests\js\test_loop.js`（合成 `ended` 验证播放列表）

工具路径：

- node / python：`C:\Users\吴紫丹\AppData\Local\Doubao\User Data\sandbox_runtime\bases\ca52cca8393ceb2a8741a52854fa7fa0\` 下的 `node\node.exe`（v22.23.2）/ `python\python.exe`
- `C:\Program Files\nodejs\node.exe` 不存在
- 本机无 Python playwright，`shot.py` 的 `open_page()` 直接抛错，只能走 CLI 模式
- `--eval` 有 10 秒超时

## 用户的硬性偏好（最容易丢，务必守住）

**协作方式**

- **改动前先给方案，确认了再动手**（多次明确要求"先不要改，给我建议"）
- 要完整可运行的单文件，不要片段
- 交付走本地 `.html` + `present_files`（name 用文件名），不发布在线链接
- 对观感高度敏感，会贴截图逐轮反馈（脏 / 闪 / 卡顿 / 衔接 / 太密 / 太歪 / AI 味 / 太吵）
- 对信息准确性要求高，偏好有效链接
- **不要记录姓名等个人信息**

**设计红线**

- 图标不手搓、不用 emoji —— 一律从 Phosphor 取（`doubao-ui-design/scripts/icons.py`）
- 只有可点的东西才是圆的
- 拒绝渐变 / 外发光 / 圆角卡片这类"AI 味"（手势框已改成直角 + 1px 中性冷灰描边 + 纯色底 + 功能性投影）
- 拒绝把所有开关做成不同语言 —— 三个开关必须统一

**声音红线**

- **拒绝所有滑音**（螺旋上升 / 金色流光 / 火箭上升哨音都换掉了）
- **拒绝打鼓感的爆炸声**（根因不是音高，是包络形状：低频 0.02s 冲到峰值又 0.24s 收住 = 底鼓；带通猛扫 = 通鼓；0.28s 后一下回声 = 第二下鼓）
- **任何音效都不许压低音乐音量**（`MUSIC.duck` 整个机制已删，全文件搜 `duck` 0 命中）
- **炸开（BURST）也不许压音乐** —— `BURST_K` 已随 2026-12-15 定案删除，阶段只决定响不响、淡多快，不再决定降多少
- 代码里一个音符都不写（音乐走用户下载的音频文件）

## 已明确拒绝的方案（别再提）

5 秒无点击自动炸开 / 整体淡入 / 所有阶段都开鼠标排斥 / 分层塔形+不对称树形 / 单灯带 / 开场方案 B、C / 九元素逐个炸开 / "手枪"手势 / 三指放烟花 / 火箭从树底中心斜飞 / 火箭随机染色 / 公有领域圣诞颂歌 / 把现代圣诞流行歌旋律写进代码 / 飘雪持续环境声 / 鼠标推开星尘配音 / 竖排以外的按钮布局 / 换图标式的开关语言 / 倒计时数字或加载圈做手势稳定提示（稳定期只有 4–6 帧 ≈ 0.22–0.33s，数字会闪成一团）

## 已验证做不通的路

- **file:// 下 ESM 模块图不加载** —— 必须本地 vendor + http.server
- **headless Chrome 偶发取不到 jsDelivr** —— 用本地 `vendor\` 兜底
- **缺 `postprocessing/Pass.js` 会 404**，整条模块链断裂
- **`window.__dtMul = 0` 不生效**（`0 || 1` 得 1），定格必须用 `0.0001`
- **headless 里 `dispatchEvent` 合成事件不授予 user activation** —— `AudioContext` 保持 suspended、`audio.play()` 报 `NotAllowedError`；`shot.py` 的 `Runtime.evaluate` 不带 `userGesture`，CDP 启动参数硬编码无法追加 `--autoplay-policy=no-user-gesture-required`
- **file:// 下 fetch / createMediaElementSource 都被 CORS 拦** —— 音乐只能用独立 `<audio>` + `audio.volume`，后者直接输出静音
- **iOS Safari 的 `audio.volume` 只读**（恒为 1）—— 阶段编排在 iPhone 上失效，绕不过去
- **Phosphor 没有 `music-notes-slash` / `snowflake-slash` / `music-note-slash`** —— 只有 `speaker-slash` / `speaker-x`。所以"统一换图标"这套开关语言做不了。`icons.py` 的 `find slash` 只返回 ear/eye/gps/bell 四个，要用精确名才搜得到
- **Phosphor 中文搜不到**手/手指/拳头/拖拽/最小化/雪/雪花，也没有 `hand-pinch` / `fireworks`

## 已定案（2026-12-15 用户逐条拍板，别重开）

1. **炸开不压音乐** —— `BURST_K` 已整个删掉（在主文件里搜 `BURST_K` 0 命中），BURST 的 `target = VOL`，跟 TREE 一样满音量。源码里留了 `// 炸开不压音乐` 注释防回退
2. **不去掉歌曲前奏** —— 不加 `intro` 字段，`load()` 一律从 0 秒播
3. **三条下行滑音保留** —— 开场星星下落 1200→300（`SFX.gather`，`FALL` 1.35s）、落地 92→46（0.32s）、重播 800→150 + 低通 6000→300（`SFX.reset`）。用户听过，接受
4. **碎星颗粒保持五声音阶** —— 原话"现在观感还不错"，不切纯噪声版
5. **真实浏览器出声已验证** —— 开场 / 炸开 / 淡入淡出三段都 OK
6. **流光间隔拉长到 2400**（2026-12-15 用户反馈"太紧凑，想 chill 一点"）—— 原来 1300ms 比音效本体（实测 1.55s 到 -40dB）还短，必然叠。现在手势层 `GAP.comet = 2400`、音效层 `ready('comet', 2.1)` 双闸门；实测 1.2s / 1.6s 触发被挡（振荡器数不增），2.4s 才放行。本体 1.55s + 视觉 1.87s，2400 之后还剩约 0.85s 干净空气
7. **播放列表循环不用改**（2026-12-15 用户以为四首放完会停，实际是看错了）—— 用合成 `ended` 事件实测：`ended → load(idx+1) → 取模回绕` 这条链是通的，序列 `01→02→03→04→01→02`，每次都有 `play()` 调用。所以**没动 MUSIC 的循环逻辑**。复核脚本留在 `tests\js\test_loop.js`，以后谁再怀疑就跑一遍

## 验收过的工程问题（都已修，别重复踩）

1. ~~**`vendor/` 整个不见了**~~ —— **已修（2026-12-15）**。新增 `tests\mk_vendor.py`，顺着 addons 的 import 递归抓 `three@0.160.0`：`build\vendor\three.module.js`（1243KB）+ `build\vendor\addons\` 下 10 个文件（总 1.27MB，含当年 404 的 `postprocessing/Pass.js`）。脚本自带自检：每个本地文件的相对 import 都必须能在本地找到。`mk_final.py` 也加了前置检查，缺 vendor 直接 `SystemExit`。实测 `?mode=tree` 截图 STATUS OK / consoleErrors 0 / markupIntegrity PASS
2. ~~**主文件头部的分区目录表是旧的**~~ —— **已修（2026-12-15）**。第 32–36 行的目录表换成了真实的 12 个分区（不再有"05 星海"，09/10 名称也对上了），第 11 行的流程描述从 v1 的"圣诞元素 → 炸开"改成现在的"星海待机 → 星星坠落 → 螺旋卷星"。现在这段由 `check.py` 的分区行号检查间接守住

## 关键常量速查

```js
// 时序
CONFIG.starFall 1.35 / spiralDur 3.6 / dockDur 0.75 / GATHER_T 5.70
CONFIG.resetDur 1.15 / burstOut 0.50 / regroupDur 1.45
CONFIG.cometDur 1.45 / cometTail 0.26 / STAR_IMPACT_T 0.55

// 树几何
treeHeight 9.0 / treeRadius 3.15 / baseY -4.4 / TREE_TOP_Y = 4.6
相机 fov 45 / lookTarget (0,0.35,0) / camBase (0,1.6,16)
layoutCamera halfH 6.0 / halfW 桌面 4.6 / 移动 3.45
pointerToWorldFront 平面过 (0,0.2,3.2)

// 粒子预算（桌面 / 移动）
hero 18500/9900  snow 1400/600  ring 1000/500  dust 400/200  burst 800/400  ground 1400/800
LIGHT_SHARE 0.081 / 0.091
bloom 桌面 0.62/0.48/0.60  移动 0.36/0.45/0.70

// 自适应
PERF_DPR [1.0, 0.85, 0.72, 0.60]   PERF_FPS [18, 14, 11, 9]

// 手势
GEST_TH { point: 5, pinch: 4, twoR: 4, palm: 6, thumb: 4, fist: 4 }
GAP { summon 1200, fire 1500, comet 2400, burst 1400, regroup 1200, snow 1100 }   // comet 2026-12-15 从 1300 拉长，见已定案 6
HAND_FLIP = false   // 左右手判反就改成 true

// 火箭
PER 桌面 120 / 移动 76    SLOT 3    EMIT 桌面 210 / 移动 150    AIM_T 0.35
from.y = CONFIG.baseY - 0.2    dur = 0.50 + (ty - from.y) * 0.05

// 流光
PER 桌面 110 / 移动 70    SLOT 2

// 音效总线
sfxBus(1.0) / ambBus(0.5) → master(0.9) → DynamicsCompressor(-14 / knee 20 / ratio 5 / attack 0.004 / release 0.20) → destination
revSend → ConvolverNode(makeImpulse(2.8, 2.6)) → ret(0.5) → master

// 音乐
VOL 0.45（炸开/收回也是 VOL，不压）
phase: STANDBY 0/τ0.40  GATHER VOL/τ1.90  TREE VOL/τ0.22  BURST VOL/τ0.25  REGROUP VOL/τ0.30  RESET 0/τ0.45
```

## 音效 API（`SFX`）

`unlock / on / setOn / suspend / resume / standby(want) / twinkle / gather / treeDone(fromGather) / rocket(dur) / boom / comet(dur) / ding(strong) / burstOut / snow(isOn) / regroup / reset / uiOn / tick(soft)`

工具函数：`makeNoise(2.0)` / `makeImpulse` / `envGain(t0, pts)`（点列表 `[[相对秒, 增益, 'lin'?], ...]`，默认指数插值）/ `route(node, o)` / `tone(o)` / `hiss(o)` / `ready(name, gap)`

## 音乐 API（`MUSIC`）

`unlock / on / audio / track / setOn / phase(p) / next / suspend / resume`

**没有 `duck`** —— 让位机制已整个删除，音量只跟阶段和音乐开关走。**也没有 `BURST_K`** —— 炸开不再压，BURST 的 `target` 就是 `VOL`。
