import {loadCampus} from './load.mjs';
import drift23 from './snow.json' with {type:'json'};
let driftMesh23
import {flight,poses,tourNames,seconds} from './aerial.mjs';
const spring23=[]
// Adapted from https://github.com/Shanguier/zykj-3d/tree/main/viewer
// Copyright (c) 2026 ZYKJ-3D Contributors. MIT license in LICENSE-ZYKJ.txt.


import {fogStrength,detail,atmosphere,createSurvey,positionSun,createFinish,createSnowfall,createPathLights} from './surfaces.mjs';
// Look-at, camera position and vertical field of view in campus coordinates.
const places=[
 ['全景',-8,85,109,-310,294,39,2],
 ['校门内',2.84,-26.6,2.85,-14.72,2.45,48,2.76],
 ['创新楼前',-53.28,38.8,-60,67.4,16,59,4.68],
 ['中心花园',27.5,36.5,23,-12.5,42,36.7,1],
 ['操场南侧',-17,73,17,48.4,22.4,53,4.96],
 ['东宿舍区',4,189.3,.85,148.4,8.15,44,5.89],
 ['四号楼',96.3,-3.21,81.3,-7.55,5.83,52,4.52]
];
const lakeNames={day:1,warm:1,snow:1,night:1};
import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const $ = id => document.getElementById(id);
const ui = $('stage');
const point = (x,y,z=0) => new T.Vector3(x,z,-y);
const people16=[],treeGroups=[], targets=[], trees=[], district=[], plaques=[], labels=[];
let labelOn=false,selected=0;

const cam = new T.PerspectiveCamera(49, 1, 0.25, 11000);
const scene = new T.Scene();
scene.background = new T.Color(0xc9dfed);

// Standard depth lets the GPU reject occluded fragments before evaluating the campus materials.
const renderer = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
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

let steady=true, baking=false;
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

$('twilight').onclick=()=>$(mood==='night'?'day':'night').click();
function lighting() {
  $('twilight').textContent=mood==='night'?'切到白天':'切到夜景';
  // Three.js includes the number of visible lights in every material's shader key.
  // Keep the three passage lights in the scene across all lighting presets.
  for(const l of laneLights)l.intensity=mood==='night'?12:0;
  setLight(mood);
  if(driftMesh23){
   const snow=mood==='snow'
   if(driftMesh23.visible!==snow)survey.invalidate()
   driftMesh23.visible=snow
   for(const m of spring23)m.visible=!snow
  }
  document.body.dataset.light = mood;
  for (const b of $('lighting').children) b.setAttribute('aria-pressed', String(mood === b.id));

  renderer.shadowMap.needsUpdate = needs = true;
}
for (const b of $('lighting').children) {
  b.onclick = () => {

    if (mood !== b.id) {
      mood = b.id;
      try{sessionStorage.setItem('chunlai18-light', mood)}catch{}
      lighting();
    }
    if (compact.matches) panel(false);
  };
}

let clock = 0;
let then = performance.now();
let playing = false;
let explore = true;
let needs = true;
let trace;
let move = null;

function size() {

  const limit=steady?2073600:4200000;
  renderer.setPixelRatio(Math.min(steady?devicePixelRatio:Math.max(1.35,devicePixelRatio),1.75,Math.sqrt(limit/Math.max(1,innerHeight*innerWidth))));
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
const unfollow=()=>panel(false);
$('aerial').onclick=()=>{
  if (!explore) {mode(false);return}
  clock=0;$('play').click()
};

function toast(text) {
  clearTimeout(timer);
  $('notice').textContent = text;
  $('notice').hidden = false;
  timer = setTimeout(() => { $('notice').hidden = true; }, 2200);
}
function stop() { keys.clear(); velocity.setScalar(0); wheel.setScalar(0); drag = null; }
function pause() { playing = false; $('play').textContent = clock >= seconds ? '↻ 重播' : clock ? '▶ 继续' : '▶ 航拍'; }
function manual() {
  document.body.classList.remove('airborne');$('aerial').classList.remove('on');$('aerial').textContent='航拍镜头';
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
function label(text,i=-1) {
 $('spot').textContent=text
 for(const b of $('places').children)b.classList.toggle('on',i===Number(b.dataset.place))
}
function jump(i,animate=true){
 stopTools()
 selected=i
 const [name,x,y,a,b,h,fov,z]=places[i]
 const aim=point(x,y,z),end=point(a,b,h)
 const fit=Math.min(104,2*Math.atan(Math.tan(fov*Math.PI/360)*Math.max(1,(i===1?.92:1.09)/cam.aspect))*180/Math.PI)
 if(!i)end.sub(aim).multiplyScalar(clamp(1.04/cam.aspect,1,1.45)).add(aim)
 travel(end,aim,fit,animate)
 label(name,i)
 panel(false)
}
places.forEach(([name],i)=>{
 if(!i)return
 const b=document.createElement('button');b.textContent=name;b.dataset.place=i
 b.onclick=()=>jump(i)
 $('places').append(b)
})

const compact = matchMedia('(max-width:850px),(max-height:620px)');
function panel(on) {
  $('side').hidden = !on;
  $('menu').setAttribute('aria-expanded',String(on));
  $('menu').textContent=on?'收起':'菜单';
  if(on)tab28(false);
  $('menu').classList.toggle('on', on);
  document.body.classList.toggle('menuOpen', on);
}
function tab28(useTools){
 $('area').hidden=useTools;$('more').hidden=!useTools
 $('campus').setAttribute('aria-selected',String(!useTools))
 $('utilities').setAttribute('aria-selected',String(useTools))
 $('side').scrollTop=0
}
$('campus').onclick=()=>tab28(false)
$('utilities').onclick=()=>tab28(true)
addEventListener('keydown',e=>{
 if(e.key==='Escape'&&!document.querySelector('dialog[open]'))panel(false)
})

$('menu').onclick = () => panel($('side').hidden);
$('orbit').onclick = () => { unfollow(); mode(false); };
$('fly').onclick = () => { unfollow(); mode(true); };
$('home').onclick = () => { unfollow(); jump(0); };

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
// Keep the shadow shader variant across quality changes. In smooth mode skip
// shadow draws and lookups, retaining only the already allocated atlas.
const shadowReceivers=[];
function setShadows(on){
  sun.shadow.autoUpdate=on;
  sun.shadow.needsUpdate=on;
  for(const mesh of shadowReceivers)mesh.receiveShadow=on;
}
function profile(){
  detailOrigin.setScalar(Infinity);treeOrigin.setScalar(Infinity);
  $('steady').classList.toggle('on',steady);
  $('steady').setAttribute('aria-pressed',String(steady));
  $('quality').classList.toggle('on',!steady);
  $('quality').setAttribute('aria-pressed',String(!steady));
  setShadows(high);
  renderer.shadowMap.needsUpdate = needs = true;
  size();
}
for(const id of ['quality','steady']) $(id).onclick=()=>{
 const next=id==='steady';if(next===steady)return;
 steady=next;profile();toast(steady?'漫游模式':'极致画质 · 近景精细阴影')
};

function repath() {
  const geo=new T.BufferGeometry().setFromPoints(poses.map(p=>new V(p[1],p[2],p[3])))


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
  if(trace?.visible)$('route').click();
  if (explore) {
    stopTools();
    unfollow();
    mode(false);
    settle();
    document.body.classList.add('airborne');explore = false; $('aerial').classList.add('on');$('aerial').textContent='结束航拍';
    controls.enabled = false;
    $('tip').textContent = '拖动画面接管镜头　空格暂停　← / → 逐秒查看';
  }
  clock = clamp(t, 0, seconds);
  flight(cam,clock);
  $('at').textContent = [Math.floor(clock / 60), Math.floor(clock % 60)].map(v => String(v).padStart(2, '0')).join(':');
  $('line').value = clock;
  const name=tourNames.findLast(([t])=>t<=clock)[1];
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
  if(e.target.tagName==='SELECT'||(e.target.tagName==='INPUT'&&e.target.id!=='line'))return
  if(e.target.tagName==='BUTTON'&&e.code==='Space'&&e.target.matches(':focus-visible')&&e.target.id!=='aerial'&&e.target.id!=='play')return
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

  const elapsed = Math.max(0, (now - then) / 1000);
  const dt = Math.min(0.1, elapsed);
  then = now;
  if (playing) {
    seek(clock + elapsed * parseFloat($('rate').value));
    if (clock >= seconds) mode(false);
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
  // Keep depth precision on long shots without clipping the gate at eye level.
  const clip=Math.max(.32,Math.min(8,(cam.position.y-24)*.055));
  if(cam.near!==clip){cam.near=clip;cam.updateProjectionMatrix()}
  if (high) {
    const local = !steady && cam.position.y < 55;
    const south=steady&&cam.position.y<16&&cam.position.z>-14&&cam.position.z<80&&Math.abs(cam.position.x-3)<44;
    const nearGround=local&&cam.position.y<14;const span=steady?(south?82:235):nearGround?39:local?81:285;
    const f = cam.getWorldDirection(new V());
    f.y = 0;
    f.normalize();
    const c = local ? cam.position.clone().addScaledVector(f, nearGround?24:39) : south?new V(3,0,23):new V(0,0,-81);
    c.y = 0;
    if (sun.shadow.camera.right !== span || c.distanceTo(sun.target.position) > (nearGround?11:22)) {
      positionSun(sun, c);
      Object.assign(sun.shadow.camera, { left: -span, right: span, top: span, bottom: -span });
      sun.shadow.camera.updateProjectionMatrix();
      renderer.shadowMap.needsUpdate = true;
    }
  }
  cam.updateMatrixWorld();
  annotate();
  for (const m of plaques) m.visible=cam.position.distanceToSquared(m.userData.center)<(high?160:86)**2;
  const complete = high;
  // Populate a stationary shadow atlas from the entire campus, independently of the first viewpoint.
  if(steady&&renderer.shadowMap.needsUpdate){
    const target=renderer.getRenderTarget();
    baking=true;
    try{
      treeOrigin.setScalar(Infinity);detailOrigin.setScalar(Infinity);
      placeTrees();
      // Street lamps do not cast shadows. Keep them out of this offscreen pass.
      pathLights.update(false);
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
  finish(high&&(!steady));
}



$('reset').onclick=()=>jump(selected)
for(const id of ['guide','hide','orbit','fly','full','capture','measure','pickCoord','route']){
 $(id).addEventListener('click',()=>panel(false))
}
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
 function stopTools(){if(measuring)setMeasuring(false);if(picking)setPicking(false)}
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
     drawWorld();
     ctx.drawImage(src, 0, 0);
     const title = $('spot').textContent + (explore ? ' · 自由视角' : ' · ' + clock.toFixed(2) + ' 秒');
     image.toBlob(blob => {
       if (!blob) return;
       const a = document.createElement('a');
       a.href = URL.createObjectURL(blob);
       a.download = 'Chunlai_' + title + '.png';
       a.click();
       setTimeout(() => URL.revokeObjectURL(a.href), 15000);
     }, 'image/png');
   };

function surface(name){
 if(name.startsWith('C28_'))return /pane|glaze/.test(name)?5:/steel|grey/.test(name)?6:/stone2|cream2/.test(name)?28:0;
 if(name.startsWith('C26_slab'))return 27;
 if(/^C26_(bronze|coal|trim|copper)$/.test(name))return 18;
 if(/^C26_(stone|carve|border|coping|basalt)$/.test(name))return 28;
 if(name==='aluminium')return 26;
 if(name.startsWith('Stone20_'))return 25;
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
   const distance=baking?45:v.distanceTo(cam.position)/(steady?.76:rich?1:.67);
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
    const threshold16=steady?125:(typeof high==='undefined'||high)?174:108;
    if(group.middle&&d>=threshold16||group.distant&&d<threshold16)return;
    if(d>Math.max(187,cam.position.y*2.6+160))return;
    const nearLimit=steady?30:(typeof high==='undefined'||high)?54:27; if((fallback&&d<nearLimit)||(closeOnly&&d>=nearLimit))return;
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
   mat.transparent=true;mat.opacity=m.name==='glassRoom14'?.36:.65;mat.depthWrite=false;mat.forceSinglePass=true;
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
  detail(mat,/^(leaf|C26_leaf|petal14|fern|green11|deep11)/.test(m.name)?'foliage':false);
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
   if(/乔灌木层|棕榈组团/.test(name))trees.push(mesh);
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
    if(name.startsWith('16 · 课间同学')){people16.push(mesh);mesh.visible=false;}
    targets.push(mesh);
    mesh.layers.enable(4);
   }
   const localName=model.name||'';
   const cut=localName.includes("香樟池缘低草")?68:/^15 · 书本/.test(localName)?27:/^外机 ·/.test(localName)?34:/^课桌椅/.test(localName)?36:/^(单车 ·|长椅 ·)/.test(localName)?107:/^(沿阶草|沿阶花|藤叶|紫藤 · 花序)/.test(localName)?36:/^新叶 ·/.test(localName)?55:/^(植栽 ·|海棠 · 花枝)/.test(localName)?53:0;
   if(cut){
    if(!smallGroups.has(k))smallGroups.set(k,{meshes:[],transforms,cut,retain:/^(植栽 ·|海棠 · 花枝|紫藤 · 花序|新叶)/.test(localName)});
    smallGroups.get(k).meshes.push(mesh);
   }
   if(/^(紫藤 · 花序|藤叶 ·|藤廊 · 落英|沿阶花 ·)/.test(localName))spring23.push(mesh)
   bind16(mesh);scene.add(mesh);
  }
 });
 splitFar16(scene);
 const bank=new T.BufferGeometry()
 bank.setAttribute('position',new T.Float32BufferAttribute(drift23.xyz,3))
 bank.setAttribute('normal',new T.Float32BufferAttribute(drift23.norm,3))
 bank.setIndex(drift23.idx)
 driftMesh23=new T.Mesh(bank,new T.MeshStandardMaterial({color:0xddeaf9,roughness:.92,side:T.DoubleSide}))
 driftMesh23.name='冬季 · 藤廊积雪'
 driftMesh23.visible=false;driftMesh23.receiveShadow=driftMesh23.castShadow=true
 scene.add(driftMesh23)
 scene.traverse(obj=>{if(obj.receiveShadow)shadowReceivers.push(obj)})
 for(const [name,[l,b,z,r,t,h]] of Object.entries(BOUNDS_JSON)){
  if(!/^[ABCDG]\d+ |^南门|^椭圆/.test(name)||/^B3|^A4/.test(name))continue
  const el=document.createElement('span');el.innerText=name.startsWith('南门')?'南门':name.startsWith('椭圆')?'操场':name.startsWith('B2')||name.startsWith('A9')?'厕所':name.split(' ')[1]
  $('labels').append(el);labels.push([new T.Vector3((l+r)/2,h+1,-(b+t)/2),el])
 }

 const slug=location.hash.slice(1);if(slug==="SnowP3")mood="snow";if(slug==='NightGate'||slug==='NightGarden')mood='night';
 if(['Sunset','SunsetClass','SunsetGate','SunsetLake','SunsetHall'].includes(slug))mood='warm';
 const initial=({Overview:0,Gate:1,School:2,Garden:3,South:4,Dorm:5,Four:6,NightGarden:3,SunsetClass:6,Sunset:0})[slug];
 lighting();repath();jump(Number.isInteger(initial)?initial:3,false);
 pathLights.prepare(renderer,cam);
 panel(false);
 $('progress').style.width='100%';
 $('progress').hidden=true;
 requestAnimationFrame(now=>{
   then=now;
   frame(now);
   $('loading').hidden=true;
   if(location.search==='?clean')document.body.classList.add('clean');
 });
}
boot().catch(e=>{$('loadState').innerText='加载失败 · '+e.message;$('retry').hidden=false;console.error(e)});
