(async () => {
  var plays = 0;
  var realPlay = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { plays++; return Promise.resolve(); };

  __dbg.toTree();
  var m = __dbg.music;
  if (!m.audio) m.unlock();
  m.phase('TREE');
  var a = m.audio;
  if (!a) return JSON.stringify({ error: 'no audio el' });

  var seq = [];
  function snap(tag) {
    seq.push({
      stage: tag,
      src: (a.getAttribute('src') || '').split('/').pop(),
      paused: a.paused,
      ended: a.ended,
      playCalls: plays
    });
  }
  await new Promise(function (r) { setTimeout(r, 300); });
  snap('init');

  for (var i = 0; i < 5; i++) {
    a.dispatchEvent(new Event('ended'));
    await new Promise(function (r) { setTimeout(r, 250); });
    snap('ended#' + (i + 1));
  }
  return JSON.stringify(seq);
})()
