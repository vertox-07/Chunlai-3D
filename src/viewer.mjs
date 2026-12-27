// Adapted from https://github.com/Shanguier/zykj-3d/tree/main/viewer
// Copyright (c) 2026 ZYKJ-3D Contributors. MIT license in LICENSE-ZYKJ.txt.

import {encodeTour} from "./movie.mjs";
import {fogStrength,detail,atmosphere,createSurvey,positionSun,createFinish,createSnowfall,createPathLights} from './surfaces.mjs';
import yard from './yard.json' with {type:'json'};
import matchedRefs from './survey.json' with {type:'json'};
import original from './points.json' with {type:'json'};
import {places,lakeSpot,lakeNames,poses,seconds,tourNames,photoStops} from './route.mjs';
import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import {loadCampus} from './load.mjs';

const $ = id => document.getElementById(id);
const ui = $('stage');
const point = (x,y,z=0) => new T.Vector3(x,z,-y);
const people16=[],treeGroups=[], targets=[], trees=[], district=[], plaques=[], labels=[];
let labelOn=false,selected=0;
const model={poses};
const cam = new T.PerspectiveCamera(49, 1, 0.25, 11000);
const scene = new T.Scene();
scene.background = new T.Color(0xc9dfed);

const renderer = createRenderer();
function createRenderer(){
 try {
  return new T.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true, powerPreference: 'high-performance' });
 } catch(error) {
  $('loadState').textContent='需要 WebGL 2。请开启硬件加速后刷新，或使用桌面版 Chrome / Edge。'
  $('meter').hidden=true
  throw error
 }
}
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.04;
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.65));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
ui.appendChild(renderer.domElement);
const controls = new OrbitControls(cam, renderer.domElement);
controls.minDistance = 2;
controls.maxDistance = 1450;
controls.maxPolarAngle = Math.PI * .86;
controls.addEventListener('change', () => {
  if (explore && cam.position.y < 1.2) cam.position.y = 1.2;
});
controls.enableDamping = true;
controls.dampingFactor = 0.135;
controls.screenSpacePanning = false;

const sun = new T.DirectionalLight();
const fill = new T.HemisphereLight();
sun.castShadow = true;
const shadowSize = innerWidth>950 && renderer.capabilities.maxTextureSize>=4096 ? 4096 : 2048;
sun.shadow.mapSize.set(shadowSize, shadowSize);
Object.assign(sun.shadow.camera, { left: -1260, right: 1260, top: 1260, bottom: -1260, near: 1610, far: 3150 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.normalBias = 0.023;sun.shadow.radius=2.25;
sun.shadow.bias = -0.000007;
scene.add(sun, sun.target, fill);

const setLight = atmosphere(scene, sun, fill);
const survey = createSurvey(renderer, scene);
const flakes = createSnowfall(scene);
const pathLights = createPathLights(scene);
const finish = createFinish(renderer, scene, cam, flakes);

let steady=true, exporting=false, cancelExport=false, baking=false;
try{$('fog').value=localStorage.getItem('chunlai19-fog')??18}catch{}
function setFog(){
 fogStrength.value=Number($('fog').value)/100;
 $('fogValue').textContent=$('fog').value+'%';
}
setFog();
$('fog').oninput=()=>{setFog();needs=true;try{localStorage.setItem('chunlai19-fog',$('fog').value)}catch{}};
let savedLight; try{savedLight=sessionStorage.getItem('chunlai18-light')}catch{}
let mood = Object.prototype.hasOwnProperty.call(lakeNames, savedLight) ? savedLight : 'day';
const laneLights = [[-46.257,7.702,3.85,0xffcf90],[-48.91,11.022,3.41,0xbad8ff],[-48.91,3.04,3.41,0xffc473]].map(([x,y,z,c])=>{
  const light=new T.PointLight(c,12,9,2);
  light.position.set(x,z,-y);scene.add(light);
  return light;
});
const references=[...original,...Array(17).fill(null),...matchedRefs];
let beforeLane;
function updateLane(ref){
  if(ref?.id==='passage'){
    beforeLane??=mood;
    mood='night';
    lighting();
  }else if(beforeLane){
    mood=beforeLane;
    beforeLane=undefined;
    lighting();
  }
}
$('twilight').onclick=()=>$(mood==='night'?'day':'night').click();
function lighting() {
  $('twilight').textContent=mood==='night'?'切到白天':'切到夜景';
  for(const l of laneLights)l.visible=mood==='night';
  setLight(mood);
  document.body.dataset.light = mood;
  for (const b of $('lighting').children) b.setAttribute('aria-pressed', String(mood === b.id));
  $('side').style.setProperty('--lakeTone', getComputedStyle($(mood)).getPropertyValue('--tone'));
  const oldName = places[lakeSpot][0];
  const name = lakeNames[mood];
  places[lakeSpot][0] = $('lakeView').textContent = $('places').children[lakeSpot].textContent = name;
  if ($('spot').textContent === oldName) $('spot').textContent = name;
  renderer.shadowMap.needsUpdate = needs = true;
}
for (const b of $('lighting').children) {
  b.onclick = () => {
    beforeLane=undefined;
    if (mood !== b.id) {
      mood = b.id;
      try{sessionStorage.setItem('chunlai18-light', mood)}catch{}
      lighting();
    }
    if (compact.matches) panel(false);
  };
}
$('lakeView').onclick = () => { unfollow(); jump(lakeSpot); };

let clock = 0;
let then = performance.now();
let playing = false;
let explore = true;
let needs = true;
let trace;
let move = null;

function size() {
  if(exporting)return;
  if(steady)renderer.setPixelRatio(Math.min(devicePixelRatio,1.1,Math.sqrt(1440000/Math.max(1,innerHeight*innerWidth))));
  renderer.setSize(innerWidth, innerHeight);
  cam.aspect = innerWidth / innerHeight;
  cam.updateProjectionMatrix();
  needs = true;
}
addEventListener('resize', size);
size();

const canvas = renderer.domElement;
const V = T.Vector3;
const clamp = T.MathUtils.clamp;
const keys = new Set();
const velocity = new V();
const wheel = new V();
let fly = false;
let drag = null;

let timer;
let high = true;
let unfollow = () => {};

function toast(text) {
  clearTimeout(timer);
  $('notice').textContent = text;
  $('notice').hidden = false;
  timer = setTimeout(() => { $('notice').hidden = true; }, 2200);
}
function stop() { keys.clear(); velocity.setScalar(0); wheel.setScalar(0); drag = null; }
function pause() { playing = false; $('play').textContent = clock >= seconds ? '↻ 重播' : clock ? '▶ 继续' : '▶ 航拍'; }
function manual() {
  if (!explore || move || fly) {
    const dir = cam.getWorldDirection(new V());
    controls.target.copy(cam.position).addScaledVector(dir, clamp(cam.position.y / Math.max(0.15, -dir.y), 12, 2400));
  }
  pause();
  move = null;
  explore = true;
  controls.enabled = !fly;
  needs = true;
}
function mode(value) {
  manual();
  $('tip').hidden=false;
  stop();
  fly = value;
  controls.enabled = !fly;
  $('fly').classList.toggle('on', fly);
  $('orbit').classList.toggle('on', !fly);
  $('tip').textContent = fly
    ? '拖动转向　WASD 移动　Q / E 升降　Shift 加速'
    : '左键环绕　右键平移　滚轮缩放　双击聚焦';
  canvas.style.cursor = fly ? 'crosshair' : 'grab';
}
function settle() {
  const pos = cam.position.clone();
  const q = cam.quaternion.clone();
  const target = controls.target.clone();
  controls.enableDamping = false;
  controls.update();
  controls.enableDamping = true;
  cam.position.copy(pos);
  cam.quaternion.copy(q);
  controls.target.copy(target);
}
// Keep the camera above the roofs crossed between two selected places.
const roofs=Object.entries(BOUNDS_JSON).filter(([n])=>/^[A-DG]\d+ |^南门/.test(n)).map(([,box])=>box);
function clearance(from,end,d){
  let lift=Math.min(d*.12,84);
  for(let i=1;i<100;i++){
    const t=i/100;
    const p=from.clone().lerp(end,t*t*(3-2*t));
    for(const [l,b,,r,n,h] of roofs){
      if(p.x>=l && p.x<=r && -p.z>=b && -p.z<=n){
        lift=Math.max(lift,(h+2-T.MathUtils.lerp(from.y,end.y,t))/Math.sin(Math.PI*t));
      }
    }
  }
  return Math.min(lift,96);
}
function travel(end, aim, fov, animate) {
  mode(false);
  settle();
  const d = cam.position.distanceTo(end);
  if (animate && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const q = cam.clone();
    q.position.copy(end);
    q.lookAt(aim);
    controls.enabled = false;
    move = {
      from: cam.position.clone(),
      q0: cam.quaternion.clone(),
      q1: q.quaternion,
      aim, end, fov,
      start: performance.now(),
      old: cam.fov,
      ms: clamp(490 + d * 1.2, 420, 1650),
      lift: clearance(cam.position,end,d),
    };
  } else {
    cam.position.copy(end);
    controls.target.copy(aim);
    cam.fov = fov;
    cam.updateProjectionMatrix();
    controls.update();
  }
  needs = true;
}
function label(text, i = -1) {
  const ref=references[photoStops.indexOf(i)];
  const coords=ref?(ref.id==='P6'?'南门原址（':'景物坐标（')+ref.point.map(n=>n.toFixed(2)).join(', ')+'）米':'';
  $('scope').textContent=coords||'春来高中 · 清晰漫游版';
  $('reference').textContent=coords;
  $('spot').textContent = text;
  Array.from($('places').children).forEach((b, k) => b.classList.toggle('on', i === k));
  for(const b of [...$('review').children,...$('springViews').children]) b.classList.toggle('on',i===Number(b.dataset.place));
}
function jump(i,animate=true){
  selected=i;
  const [name,x,y,a,b,h,fov,z]=places[i];
  const aim=point(x,y,z), end=point(a,b,h);
  if([0,1,2,13,15,16,20].includes(i)){
    const minWidth=i===20?.71:i===1?.88:1.02;
    end.sub(aim).multiplyScalar(clamp(minWidth/cam.aspect,1,2.45)).add(aim);
  }
  const photo=photoStops.indexOf(i);
  const ref=references[photo];
  updateLane(ref);
  const width=((i>=lakeSpot-13&&i<lakeSpot)||Object.values(yard).includes(places[i]))?16/9:ref?.aspect ?? (photo>=8 && photo<=10 ? .75 : photo>=15 ? 16/9 : 4/3);
  const fit=(photo<0&&!Object.values(yard).includes(places[i])&&i<lakeSpot-13)||cam.aspect>=width?fov:Math.min(108,2*Math.atan(Math.tan(fov*Math.PI/360)*width/cam.aspect)*180/Math.PI);
  travel(end,aim,fit,animate);
  label(name,i);
  if(compact.matches)panel(false);
}
places.forEach(([name], i) => {
  const b = document.createElement('button');
  b.textContent = name;
  if(photoStops.includes(i))b.hidden=true;
  if(i>=lakeSpot-13&&i<lakeSpot){b.hidden=true;
    const featured=document.createElement('button');featured.textContent=name;featured.dataset.place=i;
    featured.onclick=()=>{unfollow();if(i===lakeSpot-13||i===lakeSpot-12)$('warm').click();jump(i);};$('springViews').appendChild(featured);
  }
  b.onclick = () => { unfollow(); jump(i); };
  $('places').appendChild(b);
});

const compact = matchMedia('(max-width:850px),(max-height:620px)');
function panel(on) {
  $('side').hidden = !on;
  $('menu').classList.toggle('on', on);
  document.body.classList.toggle('menuOpen', on);
}
compact.onchange = () => panel(!compact.matches);
panel(!compact.matches);
$('menu').onclick = () => panel($('side').hidden);
$('orbit').onclick = () => { unfollow(); mode(false); };
$('fly').onclick = () => { unfollow(); mode(true); };
$('home').onclick = () => { unfollow(); jump(0); };
$('film').onclick = () => {
  const show = document.body.classList.toggle('timeline');
  $('film').setAttribute('aria-pressed', show);
  $('film').classList.toggle('on', show);
};
$('guide').onclick = () => { unfollow();pause();$('help').showModal(); stop(); };
$('hide').onclick = $('restore').onclick = () => {
  $('restore').hidden = !document.body.classList.toggle('clean');
};
$('full').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch {
    toast('当前窗口不支持全屏');
  }
};
function profile(){
  detailOrigin.setScalar(Infinity);treeOrigin.setScalar(Infinity);
  $('steady').classList.toggle('on',steady);
  $('steady').setAttribute('aria-pressed',String(steady));
  renderer.setPixelRatio(high ? Math.min(devicePixelRatio, 1.65) : 0.75);
  sun.castShadow = high;
  renderer.shadowMap.needsUpdate = needs = true;
  $('quality').textContent = steady?'画质 · 录屏':high ? '画质 · 高' : '画质 · 流畅';
  size();
}
$('quality').onclick=()=>{steady=false;high=!high;profile()};
$('steady').onclick=()=>{steady=!steady;high=true;profile();toast(steady?'录屏优化已开启':'已恢复高画质')};
$('quality').textContent='画质 · 录屏';

function repath() {
  if (!model.poses) return;
  if (beforeLane) updateLane();
  const geo = new T.BufferGeometry().setFromPoints(
    model.poses.filter((_, i) => i % 4 === 0).map(a => new V(a[1], a[2] + 1.4, a[3])),
  );
  if (trace) {
    trace.geometry.dispose();
    trace.geometry = geo;
  } else {
    trace = new T.Line(geo, new T.LineBasicMaterial({ color: 0xff9c38, depthTest: false }));
    trace.renderOrder = 50;
    trace.visible = false;
    scene.add(trace);
  }
  needs = true;
}
$('route').onclick = () => {
  if (!trace) return;
  trace.visible = !trace.visible;
  $('route').classList.toggle('on', trace.visible);
  needs = true;
};

function seek(t) {
  if (!model.poses) return;
  if (explore) {
    unfollow();
    mode(false);
    settle();
    explore = false;
    controls.enabled = false;
    $('tip').textContent = '拖动画面接管镜头　空格暂停　← / → 逐秒查看';
  }
  clock = clamp(t, 0, seconds);
  $('tip').hidden=clock>=18;
  const u = clock * 30;
  const n = Math.floor(u);
  const a = model.poses[n];
  const b = model.poses[Math.min(n + 1, model.poses.length - 1)];
  cam.position.fromArray(a, 1).lerp(new V().fromArray(b, 1), u - n);
  cam.quaternion.fromArray(a, 4).slerp(new T.Quaternion().fromArray(b, 4), u - n);
  cam.fov = T.MathUtils.lerp(a[8], b[8], u - n)+clamp((1.07-cam.aspect)*28,0,18);
  cam.updateProjectionMatrix();
  $('at').textContent = [Math.floor(clock / 60), Math.floor(clock % 60)].map(v => String(v).padStart(2, '0')).join(':');
  $('line').value = clock;
  const name = tourNames.filter(x => x[0] <= clock).at(-1)[1];
  if ($('spot').textContent !== name) label(name);
  needs = true;
}
$('play').onclick = () => {
  if (playing) return pause();
  panel(false);
  if(trace?.visible)$('route').click();
  seek(clock >= seconds ? 0 : clock);
  then = performance.now();
  playing = true;
  $('play').textContent = 'Ⅱ 暂停';
};
$('line').oninput = e => { seek(+e.target.value); pause(); };
controls.addEventListener('change', () => { needs = true; });
function take() { unfollow(); if (!explore || move) mode(false); document.activeElement.blur(); }
ui.addEventListener('pointerdown', e => { take(); if (fly) { canvas.setPointerCapture(e.pointerId); drag = e; } }, true);
canvas.onpointermove = e => {
  if (drag?.pointerId !== e.pointerId) return;
  const r = new T.Euler().setFromQuaternion(cam.quaternion, 'YXZ');
  r.y -= (e.clientX - drag.clientX) * 0.004;
  r.x = clamp(r.x - (e.clientY - drag.clientY) * 0.004, -1.55, 1.55);
  cam.quaternion.setFromEuler(r);
  drag = e;
  needs = true;
};
canvas.onlostpointercapture = () => { drag = null; };
canvas.oncontextmenu = e => e.preventDefault();
ui.addEventListener('wheel', e => {
  take();
  if (fly) {
    e.preventDefault();
    wheel.addScaledVector(cam.getWorldDirection(new V()), -clamp(e.deltaY * (e.deltaMode ? 16 : 1), -200, 200) * Number($('speed').value) * 0.002);
  }
}, { capture: true, passive: false });
canvas.ondblclick = e => {
  const ray = new T.Raycaster();
  ray.setFromCamera({ x: e.clientX / innerWidth * 2 - 1, y: 1 - e.clientY / innerHeight * 2 }, cam);
  const hit = ray.intersectObjects(targets.filter(m=>m.visible), false)[0];
  if (!hit) return;
  const end = cam.position.clone().lerp(hit.point, 0.55);
  end.y = Math.max(2, end.y);
  travel(end, hit.point, 50, true);
  label('局部聚焦');
};
addEventListener('blur', stop);
document.addEventListener('visibilitychange', () => { stop(); then = performance.now(); });
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('keydown', e => {
  if (e.altKey || e.metaKey || e.ctrlKey || document.querySelector('dialog[open]')) return;
  if (e.target.tagName === 'SELECT' && ['ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) return;
  if (['KeyA', 'KeyD', 'KeyW', 'KeyS', 'KeyQ', 'KeyE', 'KeyF', 'KeyR'].includes(e.code)) unfollow();
  if (['KeyA', 'KeyD', 'KeyW', 'KeyS', 'KeyQ', 'KeyE'].includes(e.code)) {
    if (!fly) {
      const fast=[...keys].filter(code=>code.startsWith('Shift'));
      mode(true);fast.forEach(k=>keys.add(k));
    }
    keys.add(e.code);
    return;
  }
  if (e.key === 'Shift') { keys.add(e.code); return; }
  const action = {
    KeyF: () => mode(!fly),
    KeyR: () => jump(0),
    KeyH: () => $('hide').click(),
    Space: () => $('play').click(),
    ArrowLeft: () => { seek(clock - 1); pause(); },
    ArrowRight: () => { seek(clock + 1); pause(); },
  }[e.code];
  if (action) {
    e.preventDefault();
    if (!e.repeat || e.code.startsWith('Arrow')) action();
  }
});
for (const id of ['speed', 'rate']) $(id).onchange = e => e.target.blur();

function steer(dt) {
  const forward = cam.getWorldDirection(new V());
  forward.y = 0;
  forward.normalize();
  const axis = (a, b) => Number(keys.has('Key' + a)) - Number(keys.has('Key' + b));
  const dir = new V().crossVectors(forward, cam.up).multiplyScalar(axis('D', 'A')).addScaledVector(forward, axis('W', 'S'));
  dir.y = axis('E', 'Q');
  const speed = +$('speed').value * (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 3 : 1);
  velocity.lerp(dir.normalize().multiplyScalar(speed), 1 - Math.exp(-dt * 15));
  if (velocity.lengthSq() + wheel.lengthSq() < 0.0001) return;
  const k = 1 - Math.exp(-dt * 13);
  cam.position.addScaledVector(velocity, dt).addScaledVector(wheel, k);
  wheel.multiplyScalar(1 - k);
  cam.position.y = Math.max(1.2, cam.position.y);
  needs = true;
}

let fpsStart=0, fpsCount=0, fpsLast=0;
function frame(now) {
  if(fpsLast && now-fpsLast>480){
    fpsLast=0;fpsStart=0;fpsCount=0;$('fps').hidden=true
  }
  requestAnimationFrame(frame);
  if(exporting)return;
  const elapsed = Math.max(0, (now - then) / 1000);
  const dt = Math.min(0.1, elapsed);
  then = now;
  
  if (playing) {
    seek(clock + elapsed * parseFloat($('rate').value));
    if (clock >= seconds) pause();
  }
  if (move) {
    const m = move;
    const x = clamp((now - m.start) / m.ms, 0, 1);
    const t = x * x * (3 - 2 * x);
    cam.position.lerpVectors(m.from, m.end, t*t*(3-2*t));
    cam.position.y = T.MathUtils.lerp(m.from.y,m.end.y,t)+m.lift*Math.sin(Math.PI*t);
    cam.quaternion.slerpQuaternions(m.q0, m.q1, t);
    cam.fov = T.MathUtils.lerp(m.old, m.fov, t);
    cam.updateProjectionMatrix();
    needs = true;
    if (x === 1) {
      controls.target.copy(m.aim);
      move = null;
      controls.enabled = true;
    }
  }
  if (fly) steer(dt);
  else if (controls.enabled) controls.update();
  const drift = mood === 'snow' && flakes.tick(now, needs);
  if (!needs && !drift) return;
  if (!needs) { finish(high&&!steady, true); return; }
  needs = false;
  if(!fpsStart){fpsStart=now;fpsCount=0}
  else if(++fpsCount>=4 && now-fpsStart>=650){
    $('fps').textContent=Math.round(1000*fpsCount/(now-fpsStart))+' FPS'
    $('fps').hidden=false;fpsCount=0;fpsStart=now
  }
  fpsLast=now;
  const d = cam.getWorldDirection(new V());
  const angle = Math.atan2(d.x, -d.z) * 180 / Math.PI;
  $('compass').style.transform = `rotate(${-angle}deg)`;
  $('info').textContent = `${cam.position.y.toFixed(1)} m  ·  ${Math.round(angle + 360) % 360}°`;
  drawWorld();
}
const shadowPass=new T.WebGLRenderTarget(1,1);
function drawWorld(){
  if (high) {
    const local = !steady && cam.position.y < 55;
    const nearGround=local&&cam.position.y<14;const span=steady?235:nearGround?43:local?81:285;
    const f = cam.getWorldDirection(new V());
    f.y = 0;
    f.normalize();
    const c = local ? cam.position.clone().addScaledVector(f, nearGround?24:39) : new V(0,0,-81);
    c.y = 0;
    if (sun.shadow.camera.right !== span || c.distanceTo(sun.target.position) > (nearGround?11:22)) {
      positionSun(sun, c);
      Object.assign(sun.shadow.camera, { left: -span, right: span, top: span, bottom: -span });
      sun.shadow.camera.updateProjectionMatrix();
      renderer.shadowMap.needsUpdate = true;
    }
  }
  cam.updateMatrixWorld();
  if(!exporting)annotate();
  for (const m of plaques) m.visible=cam.position.distanceToSquared(m.userData.center)<(high?160:86)**2;
  const complete = high;
  // Populate a stationary shadow atlas from the entire campus, independently of the first viewpoint.
  if(steady&&renderer.shadowMap.needsUpdate){
    const target=renderer.getRenderTarget();
    baking=true;
    try{
      treeOrigin.setScalar(Infinity);detailOrigin.setScalar(Infinity);
      placeTrees();
      renderer.setRenderTarget(shadowPass);
      renderer.render(scene,cam);
    }finally{
      renderer.setRenderTarget(target);baking=false;
      treeOrigin.setScalar(Infinity);detailOrigin.setScalar(Infinity);
    }
  }
  placeTrees();
  cull16();
  survey.update(complete);
  pathLights.update(mood === 'night');
  finish(high&&(!steady||exporting));
}



const orderedPhotos=[photoStops[27],photoStops[24],photoStops[22],photoStops[23],photoStops[25],photoStops[26],...photoStops.slice(0,22)];
for (const i of orderedPhotos){
 const b=document.createElement('button');
 const index=photoStops.indexOf(i),ref=references[index];
 b.textContent=(index>=22?'图 '+(index-21)+' · ':ref?'原 '+(index+1)+' · ':'')+places[i][0];
 if(ref)b.title=ref.title+'（'+ref.point.map(n=>n.toFixed(2)).join(', ')+'）米';
 b.dataset.place=i;
 b.onclick=()=>{unfollow();jump(i)};
 $('review').append(b);
}
$('reset').onclick=()=>{unfollow();jump(selected)};
let demo=0;
unfollow=()=>{
 clearInterval(demo);demo=0;
 $('steps').classList.remove('on');
 $('steps').textContent='分区演示';
};
$('steps').onclick=()=>{
 if(demo)return unfollow();
 const queue=[lakeSpot-7,lakeSpot-11,lakeSpot-10,lakeSpot-9,lakeSpot-8,lakeSpot-6,lakeSpot-5,lakeSpot-4,lakeSpot-2,lakeSpot-1,...orderedPhotos,0];
 $('steps').classList.add('on');
 $('steps').textContent='停止演示';
 jump(queue.shift());
 demo=setInterval(()=>{
   if(document.hidden)return;
   jump(queue.shift());
   if(!queue.length)unfollow();
 },2700);
};
for(const [id,items] of [['trees',trees],['district',district],['people',people16]]){
 $(id).onclick=()=>{
   const on=$(id).classList.toggle('on');
   for(const o of items)o.visible=on;
   survey.invalidate();
   renderer.shadowMap.needsUpdate=needs=true;
 };
}
$('tags').onclick=()=>{
 labelOn=$('tags').classList.toggle('on');
 $('labels').hidden=!labelOn;
 needs=true;
 if(compact.matches)panel(false);
};
 // ---- Distance Measure & Contributor Coordinate Picker (mutually exclusive) ----
 const picks = [];
 const ruler = new T.Group();
 const pinGroup = new T.Group();
 scene.add(ruler, pinGroup);
 let measuring = false;
 let picking = false;
 let startXY = null;
 let lastCopiedCoord = '';

 const clearPick = () => {
   for (const o of [...ruler.children]) {
     ruler.remove(o);
     o.geometry.dispose();
     o.material.dispose();
   }
   picks.length = 0;
   $('measureResult').textContent = '依次点选两处表面 · Esc 退出';
 };
 const clearPin = () => {
   for (const o of [...pinGroup.children]) {
     pinGroup.remove(o);
     o.geometry.dispose();
     o.material.dispose();
   }
   $('coordText').textContent = '点击建筑或地面拾取坐标 · Esc 退出';
   $('copyCoord').hidden = true;
   lastCopiedCoord = '';
 };

 const setMeasuring = active => {
   measuring = active;
   if (active && picking) setPicking(false);
   clearPick();
   $('measureResult').hidden = !measuring;
   $('measure').classList.toggle('on', measuring);
   if (measuring) { unfollow(); mode(false); if (compact.matches) panel(false); }
   needs = true;
 };
 const setPicking = active => {
   picking = active;
   if (active && measuring) setMeasuring(false);
   clearPin();
   $('coordResult').hidden = !picking;
   $('pickCoord').classList.toggle('on', picking);
   if (picking) { unfollow(); mode(false); if (compact.matches) panel(false); }
   needs = true;
 };

 $('measure').onclick = () => setMeasuring(!measuring);
 $('pickCoord').onclick = () => setPicking(!picking);

 $('copyCoord').onclick = async () => {
   if (!lastCopiedCoord) return;
   try {
     await navigator.clipboard.writeText(lastCopiedCoord);
   } catch {
     const ta = document.createElement('textarea');
     ta.value = lastCopiedCoord;
     ta.style.position = 'fixed';
     ta.style.opacity = '0';
     document.body.appendChild(ta);
     ta.select();
     document.execCommand('copy');
     ta.remove();
   }
   toast('已复制建模坐标 ' + lastCopiedCoord);
 };
 canvas.addEventListener('pointerdown', e => { startXY = [e.clientX, e.clientY]; }, true);
 canvas.addEventListener('dblclick', e => { if (measuring || picking) e.stopImmediatePropagation(); }, true);
 addEventListener('keydown', e => {
   if (e.code === 'Escape' && !document.querySelector('dialog[open]')) {
     if (measuring) setMeasuring(false);
     if (picking) setPicking(false);
   }
 });

 canvas.addEventListener('click', e => {
   if ((!measuring && !picking) || !startXY || Math.hypot(e.clientX - startXY[0], e.clientY - startXY[1]) > 5) return;
   const ray = new T.Raycaster();
   ray.setFromCamera({ x: e.clientX / innerWidth * 2 - 1, y: 1 - e.clientY / innerHeight * 2 }, cam);
   const target = ray.intersectObjects(targets.filter(m=>m.visible), false)[0];
   if (!target) return;

   if (picking) {
     clearPin();
     const p = target.point;
     const dx=p.x, dy=-p.z, dz=p.y;
     const dot = new T.Mesh(
       new T.SphereGeometry(Math.max(0.12, target.distance * 0.0042), 14, 10),
       new T.MeshBasicMaterial({ color: 0x5ef2d6, depthTest: false }),
     );
     dot.renderOrder = 93;
     dot.position.copy(p);
     pinGroup.add(dot);
     const zoneName = target.object.name || '00 校园总平面';
     lastCopiedCoord = `(${dx.toFixed(2)}, ${dy.toFixed(2)}, ${dz.toFixed(2)})`;
     $('coordText').textContent = `${zoneName} · XYZ ${lastCopiedCoord} m`;
     $('copyCoord').hidden = false;
     needs = true;
     return;
   }

   if (picks.length === 2) clearPick();
   picks.push(target.point);
   const dot = new T.Mesh(
     new T.SphereGeometry(Math.max(0.086, target.distance * 0.0036), 12, 8),
     new T.MeshBasicMaterial({ color: 0xffbd52, depthTest: false }),
   );
   dot.renderOrder = 92;
   dot.position.copy(target.point);
   ruler.add(dot);
   if (picks.length === 1) {
     $('measureResult').textContent = '已选起点 · 点击终点';
   } else {
     const l = new T.Line(new T.BufferGeometry().setFromPoints(picks), new T.LineBasicMaterial({ color: 0xffbf62, depthTest: false }));
     l.renderOrder = 91;
     ruler.add(l);
     const d = picks[1].clone().sub(picks[0]);
     $('measureResult').textContent = `直线 ${d.length().toFixed(2)} m　水平 ${Math.hypot(d.x, d.z).toFixed(2)} m　高差 ${Math.abs(d.y).toFixed(2)} m`;
   }
   needs = true;
 });

   $('capture').onclick = () => {
     const image = document.createElement('canvas');
     const src = renderer.domElement;
     image.width = src.width;
     image.height = src.height;
     const ctx = image.getContext('2d');
     finish(high&&!steady);
     ctx.drawImage(src, 0, 0);
     const title = $('spot').textContent + (explore ? ' · 自由视角' : ' · ' + clock.toFixed(2) + ' 秒');
     const scale = Math.max(1, image.width / 1280);
     ctx.scale(scale, scale);
     ctx.font = '16px Microsoft YaHei, sans-serif';
     ctx.fillStyle = '#102936e0';
     ctx.fillRect(16, 16, ctx.measureText(title).width + 32, 40);
     ctx.fillStyle = '#fff';
     ctx.fillText(title, 32, 42);
     image.toBlob(blob => {
       if (!blob) return;
       const a = document.createElement('a');
       a.href = URL.createObjectURL(blob);
       a.download = 'Chunlai_' + title + '.png';
       a.click();
       setTimeout(() => URL.revokeObjectURL(a.href), 15000);
     }, 'image/png');
   };

const exportDialog=$('exportDialog')
function endTour(){
 if(exporting){cancelExport=true;return}
 exportDialog.close()
}
$('cancelTour').onclick=endTour
exportDialog.oncancel=e=>{e.preventDefault();endTour()}
exportDialog.onclose=()=>{
 const link=$('saveTour')
 if(link.hasAttribute('href'))URL.revokeObjectURL(link.href)
 link.removeAttribute('href');link.hidden=true
}
async function exportTour(){
 if(exporting)return
 unfollow();stop();pause()
 if(move)manual()
 const old={p:cam.position.clone(),q:cam.quaternion.clone(),fov:cam.fov,steady,high,
  trace:trace?.visible,ruler:ruler.visible,pin:pinGroup.visible}
 if(trace)trace.visible=false
 ruler.visible=false;pinGroup.visible=false
 const bar=$('exportBar'),status=$('exportText'),button=$('cancelTour'),link=$('saveTour')
 button.textContent='取消';status.textContent='正在准备画面…';link.hidden=true;bar.hidden=false;bar.value=0
 exportDialog.showModal()
 cancelExport=false;exporting=true;steady=true;high=true
 document.body.classList.add('exporting')
 try{
  const blob=await encodeTour(canvas,seconds,(width,height)=>{
   renderer.setPixelRatio(1);renderer.setSize(width,height,false)
   cam.aspect=width/height;sun.castShadow=true
   detailOrigin.setScalar(Infinity);treeOrigin.setScalar(Infinity)
   renderer.shadowMap.needsUpdate=true
  },t=>{
   const u=t*30,i=Math.floor(u),a=poses[i],b=poses[i+1]
   cam.position.fromArray(a,1).lerp(new V().fromArray(b,1),u-i)
   cam.quaternion.fromArray(a,4).slerp(new T.Quaternion().fromArray(b,4),u-i)
   cam.fov=T.MathUtils.lerp(a[8],b[8],u-i);cam.updateProjectionMatrix()
   if(mood==='snow')flakes.setTime(t)
   drawWorld()
  },(i,n,w,h,hz)=>{
   bar.value=i/n
   status.textContent=w+' × '+h+' · '+hz+' 帧/秒　'+Math.floor(i*100/n)+'%　请保留此页面'
  },()=>cancelExport)
  if(!blob){exportDialog.close();return null}
  link.href=URL.createObjectURL(blob);link.download='春来高中-19-'+$('lighting').querySelector('[aria-pressed="true"]').textContent+'-航拍.mp4'
  link.hidden=false;status.textContent='航拍已生成，点击下方链接保存。'
  return blob
 }catch(e){status.textContent='导出失败，'+e.message;console.error(e)}
 finally{
  exporting=false;document.body.classList.remove('exporting')
  bar.hidden=true;button.textContent='关闭'
  if(trace)trace.visible=old.trace
  ruler.visible=old.ruler;pinGroup.visible=old.pin
  cam.position.copy(old.p);cam.quaternion.copy(old.q);cam.fov=old.fov
  steady=old.steady;high=old.high;profile();then=performance.now()
 }
}
$('exportTour').onclick=exportTour

function surface(name){
 if(['brass15','ink15','copper15'].includes(name))return 18;
 if(['opal15','electric15'].includes(name))return 16;
 if(['basin15','aqua15','water14','foam14'].includes(name))return 22;
 if(['lanternSilk','lampion'].includes(name))return 23;
 if(/^(nickel14|glint14|spoke14|metal14|rim14)$/.test(name))return 18;
 if(name.startsWith('led13'))return 21;
 if(['rubber13','wet13'].includes(name))return 20;
 if(['jade13','slab13','gate13','chalk13'].includes(name))return 2;
 if(['teak13','lace13','wood13','wood14','teak','cedar'].includes(name))return 24;
 if(['red11','steel11','tin11'].includes(name))return 18;
 if(['paver','grass','turf','track','court','rose','sandcourt','trackGreen','trackLight'].includes(name))return 20;
 if(name==='district11_glass3')return 5;
 if(['chrome10','mesh10','lid10','edge10'].includes(name))return 18;
 if(['paving10','mortar10','oxide10','skirt10','lime10'].includes(name))return 19;
 if(name==='lamp07')return 16;
 if(name.startsWith('sunflower_'))return 9;
 if(name==='chalk'||name==='clay')return 8;
 if(name==='ceramic')return 7;
 if(name==='backboard')return 13;
 if(/^glass|^solar/.test(name))return 5;
 if(/^leaf/.test(name))return 0;
 if(/^(ochre|amber|orange|red|rust|pink|art_amber|plaster)$/.test(name))return 1;
 if(/^(ivory|cream|limestone|art_cream|art_limestone|granite|base|paleStone|warmStone|darkStone|granite06|gate06)$/.test(name))return 2;
 if(/^(tar|blue|slate)$/.test(name))return 3;
 if(/^(steel|frame|aluminium|graphite|roofing|iron)$/.test(name))return 6;
 if(/^(concrete|paver|tile|bandStone|stoneLight)$/.test(name))return 12;
 return {gold:15,asphalt:11,lake:10}[name]||0;
}
// Share one near and one distant crown per species. Only rebuild the batches on a move.
// The main draw uses the visible prefix. Shadow maps, survey and raycasts
// always get the entire distance-filtered set, irrespective of camera heading.
const instanced16=[], eye16=new T.Frustum(), matrix16=new T.Matrix4(), sphere16=new T.Sphere();
const swap16=new Float32Array(16);
function bind16(mesh){
 if(mesh.instanceMatrix.count<2)return;
 mesh.geometry.computeBoundingSphere();
 mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
 mesh.userData.mainCount=mesh.count;
 mesh.onBeforeRender=function(renderer,scene,camera){
   this.userData.fullCount=this.count;
   if(camera===cam)this.count=this.userData.mainCount;
 };
 mesh.onAfterRender=function(){this.count=this.userData.fullCount};
 instanced16.push(mesh)
}
function cull16(){
 eye16.setFromProjectionMatrix(matrix16.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
 for(const mesh of instanced16){
  const n=mesh.count;
  if(!n||!mesh.visible){mesh.userData.mainCount=0;continue}
  if(!eye16.intersectsObject(mesh)){mesh.userData.mainCount=0;continue}
  const a=mesh.instanceMatrix.array,base=mesh.geometry.boundingSphere;
  let used=0,dirty=false;
  // Colours and surface IDs are constant within each material batch.
  for(let i=0;i<n;i++){
   matrix16.fromArray(a,i*16);
   sphere16.copy(base).applyMatrix4(matrix16);
   if(!eye16.intersectsSphere(sphere16))continue;
   if(used!==i){
    swap16.set(a.subarray(16*used,16*used+16));
    a.copyWithin(16*used,16*i,16*i+16);
    a.set(swap16,i*16);
    dirty=true;
   }
   used++;
  }
  mesh.userData.mainCount=used;
  if(dirty)mesh.instanceMatrix.needsUpdate=true;
 }
}
// For very distant crowns, fit small faceted volumes to the original leaves.
// Retain the source trunk, colour per species and position of each instance.
function crownProxy16(src){
 const points=src.attributes.position;
 const centers=Array.from({length:8},(_,j)=>new T.Vector3().fromBufferAttribute(points,Math.floor((j+.4)*points.count/8)));
 const p=new T.Vector3(),bins=centers.map(()=>new T.Box3());
 for(let it=0;it<5;it++){
  bins.forEach(b=>b.makeEmpty())
  for(let i=0;i<points.count;i+=2){
   p.fromBufferAttribute(points,i);let best=Infinity,idx=0;
   for(let j=0;j<8;j++){const d=p.distanceToSquared(centers[j]);if(d<best){idx=j;best=d}}
   bins[idx].expandByPoint(p)
  }
  bins.forEach((b,i)=>{if(!b.isEmpty())b.getCenter(centers[i])})
 }
 const vertices=[],ix=[],ball=new T.IcosahedronGeometry(1,0);
 bins.forEach((b,i)=>{
   if(b.isEmpty())return;
   const r=b.getSize(new T.Vector3()).multiplyScalar(.555);
   for(let k=0;k<ball.attributes.position.count;k++){
    p.fromBufferAttribute(ball.attributes.position,k).multiply(r).add(centers[i]);
    ix.push(ix.length);vertices.push(p.x,p.y,p.z)
   }
 })
 const geo=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));geo.setIndex(ix);geo.computeVertexNormals();
 geo.setAttribute('surfaceId',src.attributes.surfaceId);ball.dispose();return geo
}
function splitFar16(scene){
 for(const group of [...treeGroups]){
  if(!group.overflow)continue;
  group.middle=true;
  const distant={...group,meshes:[],middle:false,distant:true};
  for(const src of group.meshes){
   const geo=src.material.name==='bark'?src.geometry:crownProxy16(src.geometry);
   const m=new T.InstancedMesh(geo,src.material,src.instanceMatrix.count);
   m.instanceColor=src.instanceColor;m.count=0;m.name=src.name+' · 极远景';
   m.receiveShadow=src.receiveShadow;m.castShadow=src.castShadow;m.layers.enable(4);
   scene.add(m);trees.push(m);distant.meshes.push(m);bind16(m)
  }
  treeGroups.push(distant)
 }
}

const smallGroups=new Map();
const detailOrigin=new T.Vector3(Infinity,Infinity,Infinity);
function updateDetailGroups(){
 if(detailOrigin.distanceTo(cam.position)<5.5)return;
 detailOrigin.copy(cam.position);
 const v=new T.Vector3();
 const rich=typeof high==='undefined'||high;
 for(const {meshes,transforms,cut,retain} of smallGroups.values()){
  let used=0;
  for(let i=0;i<transforms.length;i++){
   const m=transforms[i];v.setFromMatrixPosition(m)
   const distance=baking?45:v.distanceTo(cam.position)/(steady&&!exporting?.76:rich?1:.67);
   let every=1;
   if(distance>cut){
    if(!retain)continue;
    every=distance>cut*4?11:distance>cut*2?6:3;
   }else if(retain&&distance>.62*cut)every=2;
   if(i%every)continue;
   for(const mesh of meshes)mesh.setMatrixAt(used,m)
   used++;
  }
  for(const mesh of meshes){
   mesh.count=used;mesh.instanceMatrix.needsUpdate=true;
   if(used)mesh.computeBoundingSphere();
  }
 }
 if(!steady)renderer.shadowMap.needsUpdate=true;
}
const treeOrigin=new T.Vector3(Infinity,Infinity,Infinity);
function placeTrees(){
 updateDetailGroups();
 if(treeOrigin.distanceTo(cam.position)<12)return;
 treeOrigin.copy(cam.position);
 const temp=new T.Vector3();
 for(const group of treeGroups){
   const {meshes,transforms,overflow,closeOnly}=group;
   let n=0;
   const add=(m,fallback)=>{
    temp.setFromMatrixPosition(m);
    const d=baking?95:temp.distanceTo(cam.position);
    const threshold16=steady&&!exporting?125:(typeof high==='undefined'||high)?174:108;
    if(group.middle&&d>=threshold16||group.distant&&d<threshold16)return;
    if(d>Math.max(187,cam.position.y*2.6+160))return;
    const nearLimit=steady&&!exporting?30:(typeof high==='undefined'||high)?54:27; if((fallback&&d<nearLimit)||(closeOnly&&d>=nearLimit))return;
    for(const obj of meshes)obj.setMatrixAt(n,m);
    n++;
   };
   for(const m of transforms)add(m,false);
   if(overflow)for(const m of overflow)add(m,true);
   for(const obj of meshes){obj.count=n;obj.instanceMatrix.needsUpdate=true;obj.computeBoundingSphere()}
 }
 if(!steady)renderer.shadowMap.needsUpdate=true;
}
function annotate(){
 if(!labelOn)return
 let placed=[]
 for(const [p,el] of labels){
  const v=p.clone().project(cam),x=(v.x+1)*innerWidth/2,y=(1-v.y)*innerHeight/2
  const hide=v.z<0||v.z>1||x<44||x>innerWidth-44||y<92||y>innerHeight-115||placed.some(([X,Y])=>Math.abs(X-x)<97&&Math.abs(Y-y)<30)
  el.hidden=hide;if(hide)continue;placed.push([x,y]);el.style.left=x+'px';el.style.top=y+'px'
 }
}
async function boot(){
 const bin=await loadCampus($('loadState'),$('meter'))
 const n=new DataView(bin).getUint32(12,true)
 const gltf=JSON.parse(new TextDecoder().decode(new Uint8Array(bin,20,n)))
 function attr(i){
  const a=gltf.accessors[i],v=gltf.bufferViews[a.bufferView],size=a.type==='VEC3'?3:a.type==='VEC2'?2:1,Tp=({5126:Float32Array,5123:Uint16Array,5125:Uint32Array})[a.componentType]
  return new T.BufferAttribute(new Tp(bin,28+n+(v.byteOffset||0)+(a.byteOffset||0),a.count*size),size)
 }

 $('progress').style.width='55%';
 const maps=await Promise.all(gltf.images.map(async image=>{
  const isNormal=gltf.materials.some(m=>m.normalTexture && gltf.images[gltf.textures[m.normalTexture.index].source]===image);
  const isRough=gltf.materials.some(m=>{const tex=m.pbrMetallicRoughness.metallicRoughnessTexture;return tex&&gltf.images[gltf.textures[tex.index].source]===image});
  if(!isNormal&&!isRough&&!gltf.materials.some(m=>{const map=m.pbrMetallicRoughness.baseColorTexture;return map&&!map.texCoord&&gltf.images[gltf.textures[map.index].source]===image}))return null;
  const view=gltf.bufferViews[image.bufferView];
  const bytes=new Uint8Array(bin,28+n+(view.byteOffset||0),view.byteLength);
  const texture=new T.Texture(await createImageBitmap(new Blob([bytes],{type:image.mimeType})));
  texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.anisotropy=4;texture.flipY=false;texture.colorSpace=isNormal||isRough?T.NoColorSpace:T.SRGBColorSpace;texture.needsUpdate=true;
  return texture;
 }));
 const mats=gltf.materials.map(m=>{
  const mat=new T.MeshStandardMaterial({name:m.name,color:0xffffff,side:T.DoubleSide});
  if(m.alphaMode==='BLEND'&&m.name!=='backboard'){mat.transparent=true;mat.opacity=m.pbrMetallicRoughness.baseColorFactor[3];mat.depthWrite=false;mat.forceSinglePass=true;}
  if(['glassRoom14','glassGate14'].includes(m.name)){
   mat.transparent=true;mat.opacity=m.name==='glassRoom14'?.41:.71;mat.depthWrite=false;mat.forceSinglePass=true;
  }
  if(m.name==='jet13'){mat.transparent=true;mat.opacity=.38;mat.depthWrite=false;}
  if(m.name==='backboard'){mat.transparent=true;mat.depthWrite=false;mat.forceSinglePass=true;}
  const pbr=m.pbrMetallicRoughness;
  mat.userData.baseColor=new T.Color(...(pbr.baseColorFactor||[1,1,1]).slice(0,3));
  if(m.name.startsWith('glass'))mat.userData.baseColor.setHex(0x344957);
  if(pbr.baseColorTexture && !pbr.baseColorTexture.texCoord)mat.map=maps[gltf.textures[pbr.baseColorTexture.index].source];
  if(pbr.metallicRoughnessTexture)mat.roughnessMap=maps[gltf.textures[pbr.metallicRoughnessTexture.index].source];
  if(m.normalTexture){
   mat.normalMap=maps[gltf.textures[m.normalTexture.index].source];
   mat.normalScale.setScalar(m.normalTexture.scale||1);
  }
  if(m.name.startsWith('leaf')||m.name.startsWith('fern'))mat.shadowSide=T.DoubleSide;
  detail(mat,/^(leaf|petal14|fern|green11|deep11)/.test(m.name)?'foliage':false);
  return mat;
 });
 const buckets=gltf.meshes.map(()=>[])
 for(const o of gltf.nodes){
  const m=new T.Matrix4().compose(new T.Vector3(...(o.translation||[0,0,0])),new T.Quaternion(...(o.rotation||[0,0,0,1])),new T.Vector3(...(o.scale||[1,1,1])))
  buckets[o.mesh].push(m)
 }
 const crowns=new Map();
 gltf.meshes.forEach((model,k)=>{
  const match=model.name?.match(/树冠与分枝 (\d+) · (近景|远景)/);
  if(match)crowns.set(match[1]+match[2],buckets[k]);
 });
 gltf.meshes.forEach((model,k)=>{
  const transforms=buckets[k],name=gltf.nodes.find(o=>o.mesh===k)?.name||model.name
  if(!transforms.length)return
  const species=model.name?.match(/树冠与分枝 (\d+) · (近景|远景)/);
  const overflow=species?.[2]==='远景'?crowns.get(species[1]+'近景'):null;
  const closeOnly=species?.[2]==='近景'&&crowns.has(species[1]+'远景');
  for(const p of model.primitives){
   const geo=new T.BufferGeometry()
   geo.setAttribute('position',attr(p.attributes.POSITION));geo.setAttribute('normal',attr(p.attributes.NORMAL));geo.setIndex(attr(p.indices))

   const mat=mats[p.material];
   if(p.attributes.TEXCOORD_0!=null && (mat.map||mat.name.startsWith('glass')))geo.setAttribute('uv',attr(p.attributes.TEXCOORD_0));
   const capacity=transforms.length+(overflow?.length||0);
   const mesh=new T.InstancedMesh(geo,mat,capacity);
   mesh.count=transforms.length;
   mesh.name=name;
   geo.setAttribute('surfaceId',new T.InstancedBufferAttribute(new Float32Array(capacity).fill(surface(mat.name)),1));
   transforms.forEach((m,j)=>{mesh.setMatrixAt(j,m);mesh.setColorAt(j,mat.userData.baseColor)});
   if(overflow)for(let j=transforms.length;j<capacity;j++)mesh.setColorAt(j,mat.userData.baseColor);
   mesh.receiveShadow=true;
   mesh.castShadow=!mat.transparent&&!/铭牌|外围|街区|虞城县|校名|场地|园路|球场地坪|椭圆跑道|步道|铺装|东侧窄通道|西侧内院|两侧列植区/.test(name);
   if(name.startsWith('乔木')||name.startsWith('塔边 · 乔木')){
    trees.push(mesh);mesh.layers.enable(4);
    let group=treeGroups.find(group=>group.transforms===transforms);
    if(!group){group={transforms,meshes:[],overflow,closeOnly};treeGroups.push(group)}
    group.meshes.push(mesh);
   }
   else if(name.startsWith('铭牌')){
    mesh.computeBoundingSphere();mesh.userData.center=mesh.boundingSphere.center;
    plaques.push(mesh);
   }else{
    if(/^(外围街区|16 · 北岸住宅)/.test(name))district.push(mesh);
    if(name.startsWith('16 · 课间同学'))people16.push(mesh);
    targets.push(mesh);
    mesh.layers.enable(4);
   }
   const localName=model.name||'';
   const cut=/^15 · 书本/.test(localName)?27:/^外机 ·/.test(localName)?34:/^课桌椅/.test(localName)?36:/^(单车 ·|长椅 ·)/.test(localName)?107:/^(沿阶草|沿阶花|藤叶|紫藤 · 花序)/.test(localName)?36:/^新叶 ·/.test(localName)?55:/^(植栽 ·|海棠 · 花枝)/.test(localName)?53:0;
   if(cut){
    if(!smallGroups.has(k))smallGroups.set(k,{meshes:[],transforms,cut,retain:/^(植栽 ·|海棠 · 花枝|紫藤 · 花序|新叶)/.test(localName)});
    smallGroups.get(k).meshes.push(mesh);
   }
   bind16(mesh);scene.add(mesh);
  }
 });
 splitFar16(scene);
 for(const [name,[l,b,z,r,t,h]] of Object.entries(BOUNDS_JSON)){
  if(!/^[ABCDG]\d+ |^南门|^椭圆/.test(name)||/^B3|^A4/.test(name))continue
  const el=document.createElement('span');el.innerText=name.startsWith('南门')?'南门':name.startsWith('椭圆')?'操场':name.startsWith('B2')||name.startsWith('A9')?'厕所':name.split(' ')[1]
  $('labels').append(el);labels.push([new T.Vector3((l+r)/2,h+1,-(b+t)/2),el])
 }

 const slug=location.hash.slice(1);if(slug==='NightGate'||slug==='NightGarden')mood='night';
 if(['Sunset','SunsetClass','SunsetGate','SunsetLake','SunsetHall'].includes(slug))mood='warm';
 const art={Overview:0,Sunset:lakeSpot-13,SunsetClass:lakeSpot-12,SunsetGate:lakeSpot-7,SunsetLake:lakeSpot,SunsetHall:lakeSpot-5,Mural16:lakeSpot-11,Camphor16:lakeSpot-10,Break16:lakeSpot-9,North16:lakeSpot-8,NightGate:lakeSpot-7,NightGarden:lakeSpot-2,Gate15:lakeSpot-7,Courtyard15:lakeSpot-6,SunCourt:lakeSpot-5,Pedal:lakeSpot-4,Studio:lakeSpot-3,P3Spring:lakeSpot-2,Approach:lakeSpot-1};
 const initial=Object.hasOwn(art,slug)?art[slug]:/^P[1-6]$/.test(slug)?photoStops[21+Number(slug[1])]:Object.hasOwn(yard,slug)?places.indexOf(yard[slug]):photoStops[Number(slug)-1];
 lighting();repath();jump(initial??lakeSpot-5,false);
 panel(false);
 $('progress').style.width='100%';
 $('status').textContent='全校漫游 · 22 秒航拍';
 $('status').style.setProperty('--dot','#9bf6d1');
 requestAnimationFrame(now=>{
   then=now;
   frame(now);
   $('loading').hidden=true;
   if(location.search==='?clean')document.body.classList.add('clean');
 });
}
boot().catch(e=>{
 $('loadState').textContent='加载失败 · '+e.message
 $('retry').hidden=false
 $('meter').hidden=true
 console.error(e)
});

