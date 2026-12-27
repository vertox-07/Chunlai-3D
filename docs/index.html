<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>春来高中 · 清晰漫游版 19</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 64 64%22%3E%3Crect width=%2264%22 height=%2264%22 rx=%2214%22 fill=%22%23102329%22/%3E%3Cpath d=%22M8 25L32 10L56 25V29H8ZM13 33H21V47H13ZM28 33H36V47H28ZM43 33H51V47H43ZM8 50H56V55H8Z%22 fill=%22%23a4f2d8%22/%3E%3C/svg%3E">
<meta name="description" content="虞城春来高级中学 3D 校园漫游。自由探索教学楼、操场与校门，切换晴昼、夕阳、夜景与雪景。">
<meta property="og:image" content="https://vertox-07.github.io/Chunlai-3D/sunset.png">
<style>
*{box-sizing:border-box}
body{margin:0;overflow:hidden;background:#152329;font:14px 'Microsoft YaHei',system-ui,-apple-system,sans-serif;color:#f4faf9;--accent:#a4f2d8;--bg:#102329ed;--edge:1px solid #ffffff26}
#stage,#veil{position:fixed;inset:0}
canvas{display:block;touch-action:none}
#veil{pointer-events:none;background:linear-gradient(180deg,#031d3033,transparent 16%,transparent 81%,#04182450)}
button,select{font:inherit;border:0;color:inherit;border-radius:8px;padding:9px 12px;background:transparent;cursor:pointer;white-space:nowrap}
option{background:#153238}
button:hover,select:hover{background:#ffffff25}
button.on,#play{background:var(--accent);color:#102c2a;font-weight:600}
button:focus-visible,select:focus-visible{outline:2px solid var(--accent)}
.panel,dialog{background:var(--bg);border:var(--edge);border-radius:14px;box-shadow:0 6px 30px #01182026;backdrop-filter:blur(14px)}
header,footer,#side,#tools,#hud,#tip,#restore{position:fixed}
header{top:20px;left:24px;padding:14px 18px;min-width:242px}
small{font:600 10px Arial,sans-serif;letter-spacing:2px;color:var(--accent)}
h1{margin:6px 0 10px;font-size:19px;letter-spacing:1px}
h1 span{font-weight:400;color:#c3d3d5;font-size:14px;letter-spacing:0}
#status{font-size:12px;color:#e0ebe9}
#status:before{content:'';display:inline-block;width:7px;height:7px;background:var(--dot,#93a5ad);margin-right:8px;border-radius:50%}
#progress{display:block;height:2px;width:0;background:var(--accent);transition:width .3s}
#tools{top:20px;right:24px;display:flex;padding:5px;gap:3px;align-items:center}
#side{right:24px;top:86px;width:206px;padding:10px;max-height:calc(100% - 212px);overflow:auto;scrollbar-width:thin}
#side b{display:block;font-size:12px;color:#afc5c7;padding:6px 7px 10px;font-weight:500;letter-spacing:1px}
#places,#actions{display:grid;grid-template-columns:1fr 1fr;gap:3px}
#side button{font-size:13px;padding:8px 3px;background:#ffffff0a}
#side button:hover{background:#ffffff22}
#side button.on{background:var(--accent);color:#102c2a}
#actions{border-top:var(--edge);margin-top:10px;padding-top:10px}
#hud{left:24px;bottom:113px;padding:10px 14px;display:flex;align-items:center;gap:14px;font-size:13px}
#info{color:#c5d9d9;font:12px Consolas,monospace}
#compass{display:inline-block;color:var(--accent);font-size:21px;line-height:1}
#tip{bottom:119px;left:50%;transform:translateX(-50%);background:#0b202bd9;border-radius:9px;font-size:12px;padding:8px 12px;white-space:nowrap}
footer{left:24px;right:24px;bottom:22px;display:flex;align-items:center;gap:12px;padding:12px}
#line{flex:1;accent-color:var(--accent);cursor:pointer;min-width:40px}
time{font:13px Consolas,monospace}
#play{min-width:96px}
#end{opacity:.65}
#restore{top:18px;right:18px;opacity:.55}
#restore:hover{opacity:1}
body.clean .chrome,[hidden]{display:none!important}
dialog{color:white;padding:16px;max-width:94vw;max-height:92vh}
dialog::backdrop{background:#041721b8}
dialog img{display:block;max-width:87vw;max-height:75vh;margin:auto;cursor:pointer}
#caption{padding-top:10px;text-align:center;font-size:13px}
#help{width:min(500px,92vw);padding:22px;max-height:92vh;overflow:auto}
#help p{line-height:1.8;color:#c3d8dc;margin-block:9px}
#help strong{color:var(--accent)}
#loading{position:fixed;inset:0;z-index:100;background:linear-gradient(transparent 22%,#080f1bf5),url('./sunset.png') center/cover #112b34;display:flex;align-items:flex-end;padding:8vh 7vw;letter-spacing:1px}
#loading section{width:min(470px,86vw)}
#loading strong{display:block;font-size:clamp(28px,5vw,56px);letter-spacing:.08em;margin:8px 0 22px}
#meter{width:100%;height:6px;accent-color:var(--accent)}
#loadState{font-variant-numeric:tabular-nums;font-size:14px;line-height:1.7}
#notice{position:fixed;top:20%;left:50%;transform:translateX(-50%);padding:10px 16px;pointer-events:none;z-index:40}
#focus{margin-top:9px;font-size:12px;background:#23534e;max-width:275px;text-overflow:ellipsis;overflow:hidden;display:block}
#scope{font-size:11px;color:#9eb7b9;margin-top:5px}
#measureResult{position:fixed;bottom:164px;left:24px;padding:11px 15px;font-variant-numeric:tabular-nums;color:var(--accent);pointer-events:none;z-index:15}
#coordResult{position:fixed;bottom:164px;left:24px;padding:10px 14px;display:flex;align-items:center;gap:12px;font-variant-numeric:tabular-nums;color:#f4faf9;font-size:12px;z-index:16}
#coordResult .coordText{font:12px Consolas,monospace;color:#c9fff0}
#coordResult button{padding:5px 10px;font-size:12px;background:var(--accent);color:#102c2a;font-weight:600}
#coordResult button:hover{filter:brightness(1.06)}
#before{border-radius:6px}
#plan.on{background:#f3ce87;color:#102c2a}
#liveLink{display:block;color:var(--accent);font-size:12px;margin-top:8px}
#side #lakeView{width:100%;margin-bottom:4px;color:var(--lakeTone,#ffe4c4);background:linear-gradient(110deg,#acd4ee17,#cedafe07)}
#lighting{display:grid;grid-template-columns:repeat(2,1fr);gap:4px;margin:0 0 6px}
#lighting #warm{--tone:#ffa67f}
#lighting #day{--tone:#86d8ff}
#lighting #snow{--tone:#e0f6ff}
#lighting #night{--tone:#b4b8ff}
#lighting button{display:flex;align-items:center;justify-content:center;gap:8px;letter-spacing:1px}
#lighting button:before{content:'';width:8px;height:8px;border-radius:50%;background:var(--tone);box-shadow:0 0 8px var(--tone)}
#lighting button[aria-pressed=true]{color:#102634;background:var(--tone);font-weight:600}
#lighting button[aria-pressed=true]:before{background:currentColor;box-shadow:none}
#review{display:grid;grid-template-columns:1fr 1fr;gap:4px;padding-bottom:10px;border-bottom:var(--edge)}
#review button{background:#345d56;color:#d7f8e9;font-size:13px;padding:7px 4px}
#livebar{position:fixed;bottom:22px;left:24px;width:330px;padding:12px 15px;z-index:12}
#livebar>div:first-child{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:#bad2d0;margin-bottom:5px}
#liveTag{color:var(--accent);letter-spacing:1px}
#task{display:block;font-size:14px;font-weight:500;line-height:1.5}
#taskDetail{font-size:11px;color:#adc1c5;margin:4px 0 8px;line-height:1.6}
.liveButtons{display:flex;gap:5px}
.liveButtons button{padding:6px 9px;font-size:12px}
#events{padding:0;margin:10px 0 0;max-height:190px;overflow:auto;list-style:none;border-top:var(--edge)}
#events li{font-size:11px;color:#cee0df;padding-top:8px;line-height:1.5}
#events time{font-size:10px;color:#91adad;margin-right:8px}
#liveFold{padding:0 5px;font-size:16px;line-height:18px;margin-left:7px}
#pulse{margin-left:auto;font-size:10px}
#livebar.folded #taskDetail,#livebar.folded .liveButtons,#livebar.folded #events{display:none}
#livebar.folded{padding-bottom:9px}
#livebar.folded #liveFold{transform:rotate(180deg)}
#side{z-index:13}
#tools{z-index:14}
header{z-index:12}
footer{z-index:11;left:auto;max-width:calc(100% - 400px)}
#hud{z-index:10;pointer-events:none;bottom:84px}
body.hasLive #hud{bottom:184px}
body.hasLive #measureResult,body.hasLive #coordResult{bottom:232px}
body:not(.timeline) #play,body:not(.timeline) #at,body:not(.timeline) #line,body:not(.timeline) #end,body:not(.timeline) #rate{display:none}
body.timeline #livebar{bottom:103px}
body.timeline #hud{bottom:102px}
body.hasLive.timeline #hud{bottom:260px}
body.timeline footer{left:24px;max-width:none}
#tip{bottom:81px}
button{touch-action:manipulation}
@media(max-width:1130px){#tip{display:none}#side{width:178px}#tools button,#tools select{padding:8px}footer{gap:5px}footer button{padding:9px}}
@media(max-width:850px),(max-height:620px){
  header{top:10px;left:10px;padding:9px 12px;min-width:0}
  header small,#scope{display:none}
  h1{font-size:15px;margin:0 0 4px}
  #tools{top:10px;right:10px;font-size:12px}
  #side{top:74px;right:10px;width:175px;max-height:calc(100% - 155px)}
  #hud{left:10px;bottom:72px;font-size:11px;padding:6px 9px}
  #measureResult,#coordResult{left:10px;bottom:122px;max-width:calc(100% - 20px);flex-wrap:wrap}
  footer{bottom:10px;left:auto;right:10px;font-size:12px;padding:8px;max-width:calc(100% - 20px)}
  #full,#end{display:none}
  #play{min-width:73px}
  #livebar{left:10px;bottom:66px;width:280px;padding:8px 11px}
  body.menuOpen #livebar,body.menuOpen #hud{visibility:hidden}
}
@media(max-width:690px){
  header{top:10px;right:10px;width:max-content;max-width:calc(100% - 20px)}
  #tools{left:10px;right:auto;top:78px;max-width:calc(100% - 20px);overflow-x:auto}
  #side{top:132px;left:10px;right:10px;bottom:62px;width:auto;max-height:none;padding:8px;overflow-y:auto;background:#102329f5}
  #lighting{grid-template-columns:repeat(4,minmax(0,1fr))}
  #places,#actions{grid-template-columns:repeat(3,minmax(0,1fr))}
  #side button{min-height:38px}
  footer{left:10px;right:10px;justify-content:flex-end;gap:7px;max-width:none;padding:5px 7px;bottom:10px}
  #line{min-width:calc(100% - 152px)}
  #notice{top:35%}
  #hud{bottom:66px}
}

#labels{position:fixed;inset:0;pointer-events:none}
#labels span{position:absolute;transform:translate(-50%,-50%);padding:4px 9px;color:white;border-radius:6px;background:#0f292fe6;font-size:12px}
#film.on{background:#a4f2d830;color:var(--accent)}
#side{scrollbar-color:#76c3af70 transparent}
#side b{padding:9px 6px 7px}
#side #actions{margin:4px 0 9px;padding:7px 0;border-bottom:var(--edge)}
#side #review{padding-bottom:8px}
#side #review button.on{background:var(--accent);color:#102c2a}
#side #review button:nth-child(-n+5){font-size:12px}
#reference{display:block;margin:2px 0 9px;font-size:12px;line-height:1.6;color:#e7cf9a;font-variant-numeric:tabular-nums}
#reference:empty{display:none}
#progress{margin-top:8px}
#tools{max-width:calc(100% - 20px);overflow-x:auto}
#help a{color:var(--accent)}
button:focus-visible{outline-offset:-2px}
@media(min-width:851px) and (min-height:621px){body.timeline #tip{bottom:98px} #side{width:211px;max-height:calc(100% - 177px)} #side button{padding:7px 3px} }
@media(max-width:690px){
 #tools{top:74px} #side{top:125px;bottom:84px}
 body.timeline footer{left:10px;bottom:9px;flex-wrap:wrap;justify-content:center;gap:3px}
 #line{flex:1;min-width:40px}
 body.timeline #hud{bottom:89px}
 #at{font-size:11px}footer button,footer select{padding:6px 7px}
 #full{display:block}
 #measureResult,#coordResult{bottom:138px}
 #lighting button{font-size:12px;gap:5px}
 #side #review{grid-template-columns:repeat(3,minmax(0,1fr))}
}
@media(max-width:500px){body.timeline #home{margin-left:10%}body.timeline #rate{margin-right:8%}body.timeline #line{min-width:calc(100% - 235px)}}
@media(max-width:400px){#tools{gap:1px} #tools button,#tools select{padding:7px 6px}}
#springViews{display:grid;grid-template-columns:1fr 1fr;gap:5px}#springViews button:last-child{grid-column:span 2}#springViews button{background:#475444;color:#fbf5d9}#springViews button.on{background:#f8d48b;color:#202727}
#lighting #warm{letter-spacing:0;gap:4px} @media(max-width:390px){#lighting #warm:before{display:none}}
#fps{color:#a4f2d8;font:12px Consolas,monospace;white-space:nowrap}@media(max-width:450px){#hud{gap:6px}#info{font-size:10px}}
#recordTools{display:grid;grid-template-columns:1fr 1fr;gap:5px;margin:4px 0 8px}
#fogRow{grid-column:1/-1;display:flex;align-items:center;gap:6px;font-size:12px;color:#e4fff7;padding:5px 3px}
#fogRow input{flex:1;min-width:0;width:60px;accent-color:var(--accent)}
#fogValue{width:34px;text-align:right;font-variant-numeric:tabular-nums}
#exportDialog{width:min(340px,85vw);padding:22px;line-height:1.6}
#exportDialog::backdrop{background:#07131caa}
#exportDialog progress{width:100%;accent-color:var(--accent)}
#exportDialog button{margin-top:10px}
#exportDialog a{color:var(--accent);margin-right:22px}
body.exporting canvas{width:100vw!important;height:100vh!important;object-fit:contain}
</style>
<body class="timeline">
<div id="stage"></div>
<div id="labels" class="chrome" hidden></div>
<div id="veil" class="chrome"></div>

<header class="panel chrome">
  <small>CHUNLAI / CAMPUS 19</small>
  <h1>春来高级中学 <span>虞城</span></h1>
  <span id="status" role="status">正在载入模型</span>
  <div id="scope">可旋转的三维校园 · 机位内可切换昼夜</div>
  <i id="progress"></i>
</header>

<div id="tools" class="panel chrome">
  <button id="orbit" class="on">环绕</button>
  <button id="fly">自由飞行</button>
  <select id="speed" aria-label="移动速度">
    <option value="4">步行</option>
    <option value="20" selected>巡游</option>
    <option value="80">疾速</option>
  </select>
  <button id="twilight">切到夜景</button><button id="menu" class="on">机位</button>
  <button id="guide">操作</button>
  <button id="hide" title="H 隐藏界面">净屏</button>
</div>

<aside class="panel chrome" id="side">
  <div id="lighting" role="group" aria-label="场景光照">
    <button id="warm">夕阳残霞</button>
    <button id="day">晴昼</button>
    <button id="snow">雪景</button>
    <button id="night">夜景</button>
  </div>
  <button id="lakeView">湖心斜阳</button>
  <div id="recordTools">
    <label id="fogRow">雾量<input id="fog" type="range" min="0" max="100" value="18" step="1"><output id="fogValue" for="fog">18%</output></label>
    <button id="steady" aria-pressed="true" class="on">录屏优化</button>
    <button id="exportTour">导出航拍</button>
  </div>
  <b>春来近景</b><nav id="springViews"></nav><b>实景对照机位</b><nav id="review"></nav><span id="reference"></span>
  <div id="actions">
    <button id="people" class="on">人物</button><button id="tags">楼名</button><button id="trees" class="on">树木</button>
    <button id="measure">测距</button><button id="pickCoord">拾取坐标</button>
    <button id="route">航线</button><button id="steps">分区演示</button>
    <button id="quality">画质 · 高</button><button id="film" class="on" aria-pressed="true">航拍时间轴</button>
    <button id="district" class="on">周边</button><button id="reset">机位复位</button>
  </div>
  <b>校园机位与路口</b>
  <nav id="places"></nav>
</aside>
<div id="hud" class="panel chrome"><span id="compass">↑</span><strong id="spot">全景</strong><span id="info"></span><span id="fps" hidden></span></div>
<div id="tip" class="chrome"></div>

<footer class="panel chrome">
  <button id="play">▶ 航拍</button>
  <time id="at">00:00</time>
  <input type="range" id="line" min="0" max="22" value="0" step="0.01" aria-label="航线时间">
  <time id="end">00:22</time>
  <select id="rate" aria-label="航拍倍速">
    <option>0.25×</option><option>0.5×</option><option selected>1×</option><option>1.5×</option><option>2×</option>
  </select>
  <button id="home">全景复位</button>
  <button id="capture">截图</button>
  <button id="full">全屏</button>
</footer>

<div id="measureResult" class="panel chrome" hidden></div>
<div id="coordResult" class="panel chrome" hidden><span class="coordText" id="coordText">点击建筑或地面拾取坐标 · Esc 退出</span><button id="copyCoord" hidden>复制坐标</button></div>
<button id="restore" class="panel" hidden>显示界面</button>
<div id="notice" class="panel" hidden></div>

<dialog id="exportDialog" aria-labelledby="exportTitle">
  <strong id="exportTitle">导出 22 秒航拍</strong>
  <p id="exportText" role="status">正在准备画面…</p>
  <progress id="exportBar" value="0" max="1"></progress>
  <a id="saveTour" hidden>保存 MP4</a><button id="cancelTour">取消</button>
</dialog>
<dialog id="help">
  <strong>春来高级中学 · 校园漫游</strong>
  <p>左键环绕，右键平移，滚轮缩放，双击聚焦。按 F 切换自由飞行，按住鼠标拖动转向。WASD 移动，Q 下降，E 上升，Shift 三倍加速。按 R 回全景，H 隐藏界面。</p>
  <p>按空格播放或暂停 22 秒航拍，左右方向键逐秒查看。拖动画面即可接管镜头。点击「机位」选择地点、时间和天气，切换人物、树木与楼名。画面卡顿时可切到流畅画质。</p>
  <p>测距时依次点击两个位置。坐标按 Blender 的 X 东、Y 北、Z 高显示，单位为米。按 Esc 退出测距或坐标拾取。</p>
  <p>「机位」里的雾量调到 0 即可关闭雾效。录屏优化会固定阴影范围并限制实时渲染像素，关闭后可恢复高画质。选择「导出航拍」按当前光照和雾量逐帧生成无界面的 22 秒 MP4，完成后点「保存 MP4」。</p>
  <p>第 19 版沿用简化的周边街景。人物和宣传栏图文为示意。花期、陈设、教室内部、尺寸和周边环境为模拟。漫游控制、界面与着色器改编自 <a href="https://github.com/Shanguier/zykj-3d" target="_blank" rel="noopener">ZYKJ-3D</a>，遵循 MIT 许可。</p>
  <button class="on" onclick="this.closest('dialog').close()">知道了</button>
</dialog>
<div id="loading"><section>
 <small>虞城　/　3D 校园漫游</small>
 <strong>春来高级中学</strong>
 <progress id="meter" value="0" max="100"></progress>
 <p id="loadState" role="status">正在准备场景…</p>
 <button class="on" id="retry" hidden onclick="location.reload()">重新加载</button>
</section></div>
<script src="./viewer.js" onerror="document.getElementById('loadState').textContent='未能加载漫游程序，请刷新页面。'"></script>
</body>
</html>
