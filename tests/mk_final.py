# -*- coding: utf-8 -*-
"""生成可离线测试的副本：CDN 换本地 vendor + 注入调试钩子。

用法：在项目任意位置跑  python tests/mk_final.py
输出：build/tree-final.html（已被 .gitignore 忽略）
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "particle-christmas-tree.html")
OUT = os.path.join(ROOT, "build", "tree-final.html")

os.makedirs(os.path.dirname(OUT), exist_ok=True)

s = io.open(SRC, encoding="utf-8").read()
s = s.replace("file: 'music/", "file: '../music/")

s = s.replace('"three": "https://fastly.jsdelivr.net/npm/three@0.160.0/build/three.module.js"',
              '"three": "./vendor/three.module.js"')
s = s.replace('"three/addons/": "https://fastly.jsdelivr.net/npm/three@0.160.0/examples/jsm/"',
              '"three/addons/": "./vendor/addons/"')
s = s.replace("const elapsed = clock.getDelta();",
              "const elapsed = clock.getDelta() * (window.__dtMul || 1);")

assert "./vendor/three.module.js" in s
assert "./vendor/addons/" in s
assert "__dtMul" in s

# vendor 不在就别生成一个打不开的副本（以前会静默产出一个 404 白屏页面）
_vendor = os.path.join(os.path.dirname(OUT), "vendor")
_need = ["three.module.js"]
for _rel in ["postprocessing/EffectComposer.js", "postprocessing/RenderPass.js",
             "postprocessing/UnrealBloomPass.js", "postprocessing/OutputPass.js",
             "postprocessing/Pass.js", "postprocessing/ShaderPass.js",
             "postprocessing/MaskPass.js", "shaders/CopyShader.js",
             "shaders/LuminosityHighPassShader.js", "shaders/OutputShader.js"]:
    _need.append(os.path.join("addons", _rel))
_miss = [n for n in _need if not os.path.isfile(os.path.join(_vendor, n))]
if _miss:
    raise SystemExit("缺 vendor 文件（先跑 mk_vendor.py）：\n  " + "\n  ".join(_miss))

DEBUG = u'''
  /* ---- DEBUG ONLY（仅测试副本） ---- */
  (function () {
    // 测试用：给接到 destination 的节点并联一个 analyser，用来量"有没有真的出声"
    var RealConnect = AudioNode.prototype.connect;
    window.__taps = [];
    AudioNode.prototype.connect = function (dest) {
      var r = RealConnect.apply(this, arguments);
      try {
        if (dest instanceof AudioDestinationNode) {
          var an = this.context.createAnalyser();
          an.fftSize = 2048;
          RealConnect.call(this, an);
          window.__taps.push(an);
        }
      } catch (e) {}
      return r;
    };

    var q = new URLSearchParams(location.search);
    window.__dbg = {
      sfx: SFX,
      music: MUSIC,
      toTree: function () {
        enterGather();
        var g = 0;
        while (phase === PHASE.GATHER && g < 4000) { updateGather(0.05); g++; }
        return phase;
      },
      reset: function () { startReset(); return phase; },
      phase: function () { return phase; },
      snow: function () { return snowForce; },
      aurora: function () {
        return [auroraK, auroraFar.mesh.visible, auroraNear.mesh.visible,
                ground.material.uniforms.uTintAmt.value];
      },
      auroraSet: function (k) { auroraK = k; auroraOn = k > 0; return auroraK; },   // 截图用：直接定格在某个淡入进度
      programs: function () {
        return renderer.info.programs.map(function (p) {
          return [p.name, p.diagnostics ? String(p.diagnostics.programLog || '').slice(0, 400) : 'ok'];
        });
      },
      prog: function (k) { setProg(k); },
      live: function (n) { return gestureLive(n); },
      classify: function (lm) { return classifyHand(lm); },
      rocketStep: function (d) { rocket.update(d); },
      rocketActive: function () { return rocket.active; },
      burstStep: function (d) { burst.update(d); },
      front: function (x, y) { var v = pointerToWorldFront(x, y); return [v.x, v.y, v.z]; },
      back: function (x, y) { var v = pointerToWorld(x, y); return [v.x, v.y, v.z]; },
      cam: function () { return [camera.position.x, camera.position.y, camera.position.z, camera.aspect, window.innerWidth, window.innerHeight]; },
      proj: function (x, y, z) { var v = new THREE.Vector3(x, y, z).project(camera); return [(v.x * 0.5 + 0.5) * window.innerWidth, (-v.y * 0.5 + 0.5) * window.innerHeight]; },
      fov: function () { return camera.fov; },
      run: function (fn, sec, until) {
        var g = 0;
        while (g < sec / 0.05 && (!until || !until())) { fn(0.05); g++; }
        posAttr.needsUpdate = true;
        return phase;
      }
    };

    var mode = q.get('mode') || '';
    if (!mode) return;
    window.__dbg.toTree();

    if (mode === 'tree')   { document.title = 'ok:' + phase; }
    if (mode === 'comet')  {
      actionComet();
      var t = parseFloat(q.get('t') || '0.7');
      window.__dbg.run(function (d) { comet.update(d); }, t);
      window.__dtMul = 0.0001;                       // 定格在这一刻，方便截图
      document.title = 'ok:' + phase;
    }
    if (mode === 'rocket') {
      var rx = parseFloat(q.get('x') || '1.6');
      var ry = parseFloat(q.get('y') || '2.2');
      launchFirework(new THREE.Vector3(rx, ry, 3.2));
      var rt = parseFloat(q.get('t') || '0.45');
      window.__dbg.run(function (d) { rocket.update(d); }, rt);
      window.__dtMul = 0.0001;
      document.title = 'ok:' + phase;
    }
    if (mode === 'rocketbare') {
      hero.visible = false;                          // 只留火箭，看它到底画在哪
      var TX = 1.674, TY = 2.395, TZ = 3.011;
      var mk = new THREE.Sprite(new THREE.SpriteMaterial({
        map: TEX.halo, color: 0xff2d95, transparent: true,
        blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0.95
      }));                                            // 洋红标记 = 目标点真实位置
      mk.position.set(TX, TY, TZ);
      mk.scale.setScalar(1.1);
      scene.add(mk);
      launchFirework(new THREE.Vector3(TX, TY, TZ));
      var bt = parseFloat(q.get('t') || '0.5');
      window.__dbg.run(function (d) { rocket.update(d); }, bt);
      window.__dtMul = 0.0001;
      document.title = 'ok:' + phase;
    }
    if (mode === 'click') {
      var cx = parseFloat(q.get('cx') || '900');
      var cy = parseFloat(q.get('cy') || '300');
      for (const type of ['pointerdown', 'pointerup']) {
        renderer.domElement.dispatchEvent(new PointerEvent(type, {
          clientX: cx, clientY: cy, isPrimary: true, button: 0, bubbles: true, cancelable: true
        }));
      }
      var ct = parseFloat(q.get('t') || '0.45');
      window.__dbg.run(function (d) { rocket.update(d); }, ct);
      window.__dtMul = 0.0001;
      document.title = 'ok:' + phase;
    }
    if (mode === 'burst')  {
      actionBurstToSea();
      var b = parseFloat(q.get('t') || '0.9');
      window.__dbg.run(updateBurst, b);
      window.__dtMul = 0.0001;
      document.title = 'ok:' + phase;
    }
    if (mode === 'regroup') {
      actionBurstToSea();
      window.__dbg.run(updateBurst, 1.2);
      actionRegroup();
      var r = parseFloat(q.get('t') || '0.7');
      window.__dbg.run(updateRegroup, r);
      window.__dtMul = 0.0001;
      document.title = 'ok:' + phase;
    }
    if (mode === 'regtree') {
      actionBurstToSea();
      window.__dbg.run(updateBurst, 1.2);
      actionRegroup();
      window.__dbg.run(updateRegroup, 5);
      document.title = 'ok:' + phase;
    }
    if (mode === 'reset') {
      startReset();
      window.__dbg.run(updateReset, 5);
      document.title = 'ok:' + phase;
    }
    if (mode === 'legend') {
      GEST.on = true;
      setHint(phase);
      document.title = 'ok:' + phase;
    }
    if (mode === 'resetburst') {
      actionBurstToSea();
      window.__dbg.run(updateBurst, 1.2);
      startReset();
      var rb = parseFloat(q.get('t') || '0.5');
      window.__dbg.run(updateReset, rb);
      window.__dtMul = 0.0001;
      document.title = 'ok:' + phase;
    }
  })();

'''

marker = "  animate();\n"
assert marker in s
s = s.replace(marker, DEBUG + marker, 1)

# ?nogl=1 的注入必须发生在 WebGLRenderer 构造之前，DEBUG 块（在 animate 之前）已经太晚了
NOGL = u'''  /* ---- DEBUG ONLY（仅测试副本）：?nogl=1 伪装成不支持 WebGL 的设备 ---- */
  if (new URLSearchParams(location.search).get('nogl')) {
    var __realGetContext = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type) {
      if (/^(webgl2?|experimental-webgl)$/.test(type)) return null;
      return __realGetContext.apply(this, arguments);
    };
  }

'''
nogl_marker = "  let renderer;\n  try {\n"
assert nogl_marker in s
s = s.replace(nogl_marker, NOGL + nogl_marker, 1)

io.open(OUT, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", OUT)

