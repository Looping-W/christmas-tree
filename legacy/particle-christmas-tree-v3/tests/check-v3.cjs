// node tests/check-v3.cjs — 独立检查 V3，不依赖摄像头和网络
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const html = fs.readFileSync(path.join(__dirname, '../wish-upon-a-star.html'), 'utf8');
const source = html.split('<script type="module">')[1].split('</script>')[0];
const syntax = spawnSync(process.execPath, ['--input-type=module', '--check'], {input:source, encoding:'utf8'});
assert.equal(syntax.status, 0, syntax.stderr);
const logic = source.slice(source.indexOf('const dist2='), source.indexOf('const hands=new HandInput'));

function fixture(hz) {
  const calls = [];
  const ctx = {
    W:1000, H:700, min:Math.min, max:Math.max, abs:Math.abs, hypot:Math.hypot,
    clamp:(x,l=0,h=1)=>Math.min(h,Math.max(l,x)),
    phase:'EXPLORE', goal:0, q:0, zoom:1, held:0, angle:0, wind:0, grabbing:false,
    handCursor:{style:{}}, hover:'tree', aimAt(){}, unlocked:()=>true, settle(){},
    spread(value){ctx.goal=value}, zoomTo(value){ctx.zoom=value},
    focus(){ctx.grabbing=true}, releaseBall(){calls.push('ball')},
    use(key){calls.push(key)}, wish(){calls.push('wish')}, toggleSnow(){calls.push('snow')},
    starLight(){calls.push('light')}
  };
  const {hands,classify} = vm.runInNewContext(logic+'\n;({hands:new HandInput(),classify})',ctx);
  let now=10;
  function feed(samples,duration=0){
    for(let n=0;n<=Math.floor(duration*hz/1000);n++){
      hands.update(samples,now);
      now+=1000/hz;
    }
  }
  return {calls,ctx,feed,classify,reset:()=>hands.clear()};
}
const hand=(pose,x=.4,side='Right')=>({
  pose,side,x:x*1000,y:350,width:.1,pinch:pose==='pinch',
  center:{x,y:.5},tip:{x,y:.36},thumb:{x,y:.44}
});
for (const hz of [9,14,18]) {
  const {feed,ctx,calls,classify}=fixture(hz);
  const left=hand('palm',.4,'Left'),right=hand('palm',.6);
  feed([left],600);
  assert.deepEqual(calls,[]);
  feed([left],1300);
  assert.deepEqual(calls,['snow']);
  feed([left,right],310);
  feed([left,hand('palm',.72)],260);
  assert.ok(Math.abs(ctx.goal-.4)<.001);
  ctx.q=ctx.goal; // 模拟渲染层已跟随到 40%
  feed([],500);
  feed([left,hand('palm',.9)],330);
  assert.ok(Math.abs(ctx.goal-.4)<.001,'重新接管时不跳变');
  feed([left,hand('palm',.78)],300);
  assert.ok(Math.abs(ctx.goal)<.001);
  assert.deepEqual(calls,['snow'],'双掌开合不能误触比心或单掌动作');
  for (const side of ['Left','Right']) {
    const p=fixture(hz),point=hand('point',.4,side);
    p.feed([point],950);
    assert.ok(p.ctx.held>0);
    p.feed([],400);
    assert.equal(p.ctx.held,0);
    p.feed([point],1400);
    assert.deepEqual(p.calls,[]);
    p.feed([point],200);
    p.feed([point],1800);
    assert.deepEqual(p.calls,['wish']);
    const down={...point,tip:{x:.4,y:.65}};
    p.feed([down],1800);
    assert.deepEqual(p.calls,['wish']);
  }
  const start=fixture(hz),point=hand('point');
  start.ctx.phase='STANDBY';
  start.ctx.change=phase=>{start.ctx.phase=phase;start.reset()};
  start.feed([point],600);
  assert.equal(start.ctx.phase,'BIRTH');
  start.reset();start.ctx.phase='EXPLORE';
  start.feed([point],2000);
  assert.deepEqual(start.calls,[],'点亮时持续举手不能直接许愿');
  start.feed([],400);start.feed([point],1800);
  assert.deepEqual(start.calls,['wish']);

  const a=fixture(hz);
  a.ctx.hover='star';
  a.feed([hand('pinch')],1750);
  a.feed([hand('palm')]);
  assert.deepEqual(a.calls,['wish'],'长捏星星不可触发短捏');
  const b=fixture(hz);
  b.ctx.phase='DUST';b.ctx.q=1;
  b.feed([hand('pinch')],360);assert.ok(b.ctx.grabbing);
  b.feed([],450);b.feed([right]);
  assert.deepEqual(b.calls,[],'丢手不能抛出光球');
  const c=fixture(hz);
  c.feed([hand('thumb')],190);
  c.feed([left,right],1200);
  assert.deepEqual(c.calls,[],'第二只手打断单手动作');
  const pts=Array.from({length:21},()=>({x:.5,y:.5}));
  pts[5].x=.4;pts[17].x=.6;pts[8].x=.55;
  const pinch=classify(pts,'Right',1);
  assert.ok(pinch.pinch);
  pts[8].x=.58;
  assert.ok(classify(pts,'Right',1,pinch).pinch);
  pts[8].x=.6;
  assert.ok(!classify(pts,'Right',1,pinch).pinch);
  const d=fixture(hz);
  d.feed([left,right],330);
  d.feed([left,hand('palm',.72)],130);
  d.ctx.q=.32; // 丢手发生在尚未追上目标的那一帧
  d.feed([],440);
  assert.equal(d.ctx.goal,.32);
  const dual=fixture(hz);
  dual.feed([hand('pinch',.25,'Left'),hand('pinch',.65)],240);
  dual.feed([hand('pinch',.25,'Left'),hand('pinch',.75)],250);
  assert.ok(dual.ctx.zoom>1);
  assert.equal(dual.ctx.goal,0);
  console.log(hz+' Hz OK');
}
