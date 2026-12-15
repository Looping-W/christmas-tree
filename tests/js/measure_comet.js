(async () => {
  var OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  var off = null;
  window.AudioContext = function () {
    off = new OAC(2, 44100 * 8, 44100);
    return off;
  };
  window.webkitAudioContext = window.AudioContext;

  // 数振荡器：comet() 一次建 16 个 tone，被闸门挡掉就不会有新建
  var oscN = 0;
  var realOsc = OAC.prototype.createOscillator;
  OAC.prototype.createOscillator = function () { oscN++; return realOsc.apply(this, arguments); };

  __dbg.sfx.unlock();
  if (!off) return JSON.stringify({ error: 'no offline ctx' });

  var RATE = 44100;
  var GAP_S = parseFloat(new URLSearchParams(location.search).get('g') || '1.2');
  var afterFirst = 0, secondAt = 0;

  __dbg.sfx.comet(1.45);
  afterFirst = oscN;
  var pending = off.suspend(GAP_S).then(function () {
    secondAt = off.currentTime;
    __dbg.sfx.comet(1.45);
    return off.resume();
  });
  var buf = await off.startRendering();
  await pending;

  var d = buf.getChannelData(0);
  var peak = 0, peakIdx = 0;
  for (var i = 0; i < d.length; i++) {
    var a = Math.abs(d[i]);
    if (a > peak) { peak = a; peakIdx = i; }
  }
  // 从峰值往后找最后一次超过 -40dB（0.01×峰值）的位置
  var lastLoud = peakIdx;
  for (var j = peakIdx; j < d.length; j++) {
    if (Math.abs(d[j]) > peak * 0.01) lastLoud = j;
  }
  return JSON.stringify({
    gap: GAP_S,
    secondAt: +secondAt.toFixed(3),
    oscAfterFirst: afterFirst,
    oscTotal: oscN,
    firstDup: oscN > afterFirst,          // true = 第二道真的响了
    peak: +peak.toFixed(4),
    decaySec: +((lastLoud - peakIdx) / RATE).toFixed(3)
  });
})()
