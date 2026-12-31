<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>春来高中 · 校园漫游 30</title>
<style>*{box-sizing:border-box}
:root{color-scheme:dark;--pad:clamp(9px,1.7vw,22px);--top:max(var(--pad),env(safe-area-inset-top));--bottom:max(var(--pad),env(safe-area-inset-bottom));--edge:1px solid #e1fef225;--accent:#abe7c5;--glass:rgba(18,37,40,.95);--line:#cee5dd2c}
body{margin:0;overflow:hidden;background:#112525;color:#f3f7f3;font:14px/1.45 "Microsoft YaHei",system-ui,sans-serif}
#stage,#veil,#labels,#loading{position:fixed;inset:0}
canvas{display:block;touch-action:none}
#veil{pointer-events:none;background:linear-gradient(180deg,#041a2524,transparent 19%,transparent 85%,#041a2524)}
#labels{pointer-events:none}
#labels span{position:absolute;transform:translate(-50%,-50%);padding:4px 9px;color:white;border-radius:6px;background:#0f292fe6;font-size:12px;white-space:nowrap}
.panel,dialog{position:fixed;background:var(--glass);border:var(--edge);border-radius:14px;box-shadow:0 6px 26px #071e2229;backdrop-filter:blur(12px);color:inherit}
button,select{min-width:0;border:0;border-radius:9px;cursor:pointer;touch-action:manipulation;font:inherit;color:inherit;background:transparent;padding:9px 12px;line-height:20px;white-space:nowrap}
button:hover,select:hover{background:#ffffff20}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
button.on,#play,#side button.on,#side button[aria-pressed=true]{background:var(--accent);color:#102d26;font-weight:600}
header{left:var(--pad);top:var(--top);display:flex;align-items:center;gap:13px;height:50px;padding:0 16px}
h1{font-size:16px;letter-spacing:1px;margin:0}small{font:11px/1.4 system-ui;letter-spacing:.1em;color:var(--accent)}
#progress{position:absolute;left:0;bottom:0;height:2px;background:#92efca}
#tools{top:var(--top);right:var(--pad);padding:5px;display:flex;gap:3px;z-index:18}
#menu{color:var(--accent);background:#a5ecc719}
#side{z-index:17;top:calc(var(--top) + 59px);right:var(--pad);max-height:calc(100vh - var(--top) - var(--bottom) - 59px);max-height:calc(100dvh - var(--top) - var(--bottom) - 59px);width:min(340px,100vw - 2 * var(--pad));padding:0 14px 14px;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#77998f60 transparent}
#tabs{display:grid;grid-template-columns:1fr 1fr;position:sticky;top:0;background:#14282b;z-index:2;padding:8px 0 9px;gap:6px;border-bottom:1px solid var(--line)}
#side b{display:block;font-size:12px;color:#bdcec7;font-weight:500;margin:13px 2px 8px;letter-spacing:1px}
#places,#actions,#lighting,#qualityRow,#modes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
#side button,#side select{font-size:13px;min-height:38px;background:#e7fff40b;padding:8px 4px;white-space:normal;overflow-wrap:anywhere}
#side button:hover{background:#e7fff41e}
#tabs button[aria-selected=true]{color:var(--accent);background:#9af0be19}
#tabs button[aria-selected=false]{color:#c6d6d5;background:none}
#places button{text-align:left;padding-left:12px}
#places button:after{content:'↗';float:right;opacity:.58;margin-right:6px}
#lighting{grid-template-columns:repeat(4,minmax(0,1fr))}
#fogRow{display:flex;align-items:center;gap:10px;margin:12px 2px 1px;color:#d9e7e1;font-size:13px}
input[type=range]{accent-color:var(--accent);flex:1;min-width:0;width:30px;cursor:pointer}
#fogValue{width:37px;text-align:right}
#actions{grid-template-columns:repeat(3,minmax(0,1fr))}
#modes{grid-template-columns:1fr 1fr 1fr}
select{text-align:center}option{background:#102329}
#hud{bottom:var(--bottom);left:var(--pad);display:flex;align-items:center;gap:12px;padding:10px 13px;pointer-events:none;max-width:calc(100vw - 2 * var(--pad));font-size:13px}
#compass{display:inline-block;color:var(--accent);font-size:18px}
#info,#fps,time{font:12px Consolas,monospace;color:#c9dfda;white-space:nowrap}
#fps{color:var(--accent)}
#tip{position:fixed;bottom:calc(var(--bottom) + 5px);right:var(--pad);font-size:12px;line-height:19px;background:#112a33c9;padding:9px 14px;border-radius:10px;pointer-events:none}
footer{left:var(--pad);right:var(--pad);bottom:var(--bottom);padding:5px;display:flex;align-items:center;gap:10px}
#play{min-width:84px}
body.airborne #tip,body.menuOpen #tip,body:not(.airborne) footer,body.menuOpen footer,body.clean .chrome,[hidden]{display:none!important}
body.airborne #hud{bottom:calc(var(--bottom) + 60px)}
#restore{top:var(--top);right:var(--pad)}
#notice{top:22%;left:50%;transform:translateX(-50%);padding:12px;pointer-events:none;z-index:20}
#measureResult,#coordResult{bottom:calc(var(--bottom) + 62px);left:var(--pad);max-width:calc(100vw - 2 * var(--pad));padding:9px 14px;color:var(--accent);font-size:12px;overflow-wrap:anywhere}
#measureResult{pointer-events:none}
#coordResult button{padding:5px}
dialog{padding:20px;max-width:94vw;max-height:88vh;max-height:88dvh;overflow:auto;width:480px}
dialog::backdrop{background:#061823a8}
#help p{line-height:1.8;color:#c3d8dc;margin-block:9px}
#help strong,#help a{color:var(--accent)}
#loading{background:#112b34;display:grid;place-items:center;letter-spacing:1px;z-index:30}
@media(max-width:820px){#tip,small{display:none}body.menuOpen #hud,body.menuOpen #coordResult,body.menuOpen #measureResult{visibility:hidden}}
@media(max-width:860px){header{display:none}#tools{left:var(--pad);display:grid;grid-template-columns:1fr 1.48fr 1fr 1.48fr 1.48fr 1fr;gap:2px}#tools button{font-size:13px;padding:9px 2px}#hud{gap:8px}#side{width:auto;left:var(--pad)}#end{display:none}footer{gap:6px}#rate{font-size:12px;padding:8px 2px}#play{min-width:70px;padding-inline:6px}}
@media(max-width:430px){#info{display:none}#hud{font-size:12px}}
@media(max-height:460px){#tip{display:none}body.airborne #hud{display:none}:root{--pad:6px}#side{width:auto;left:var(--pad)}#places,#actions{grid-template-columns:repeat(4,minmax(0,1fr))}#places button{text-align:center;padding:7px 2px}#places button:after{display:none}}
@media(max-width:520px) and (max-height:460px){#places,#actions{grid-template-columns:repeat(2,minmax(0,1fr))}}

@media(max-width:495px){
 #tools{grid-template-columns:repeat(3,minmax(0,1fr))}
 #side{top:calc(var(--top) + 99px);max-height:calc(100vh - var(--top) - var(--bottom) - 99px);max-height:calc(100dvh - var(--top) - var(--bottom) - 99px)}
}
</style>
<body>
<div id="stage"></div><div id="labels" class="chrome" hidden></div><div id="veil" class="chrome"></div>
<header class="panel chrome"><h1>春来高级中学</h1><small>虞城 · CAMPUS 30</small><i id="progress"></i></header>
<div id="tools" class="panel chrome" role="toolbar" aria-label="校园漫游">
 <button id="home" title="回到全校视图 R">全景</button>
 <button id="aerial">航拍镜头</button>
 <button id="measure">测距</button><button id="pickCoord">拾取坐标</button>
 <button id="twilight">切到夜景</button>
 <button id="menu" aria-expanded="false" aria-controls="side">菜单</button>
</div>
<aside id="side" class="panel chrome" hidden aria-label="漫游菜单">
 <div id="tabs"><button id="campus" aria-selected="true" aria-controls="area">校园</button><button id="utilities" aria-selected="false" aria-controls="more">工具</button></div>
 <div id="area">
 <b>前往地点</b><nav id="places"></nav>
 <b>光照与天气</b>
 <div id="lighting" role="group" aria-label="场景光照"><button id="day">晴昼</button><button id="warm">夕阳</button><button id="night">夜景</button><button id="snow">雪景</button></div>
 <b>画质</b>
 <div id="qualityRow"><button id="steady" aria-pressed="true" class="on">漫游画质</button><button id="quality" aria-pressed="false">极致画质</button></div>
 <label id="fogRow">雾量<input id="fog" type="range" min="0" max="100" value="18" step="1"><output id="fogValue" for="fog">18%</output></label>
 </div>
 <div id="more" hidden>
 <b>移动方式与速度</b><div id="modes"><button id="orbit" class="on">环绕</button><button id="fly">自由飞行</button>
 <select id="speed" aria-label="移动速度"><option value="4">慢速</option><option value="20" selected>巡游</option><option value="80">疾速</option></select></div>
 <b>显示与操作</b>
 <div id="actions">
 <button id="tags">楼名</button><button id="trees" class="on">树木</button><button id="people">人物</button>
 <button id="district" class="on">周边</button><button id="route">航拍路线</button><button id="reset">复位</button>
 <button id="capture">截图</button>
 <button id="full">全屏</button><button id="hide">净屏</button><button id="guide">操作说明</button>
 </div></div>
</aside>
<div id="hud" class="panel chrome"><span id="compass">↑</span><strong id="spot">中心花园</strong><span id="info"></span><span id="fps" hidden></span></div>
<div id="tip" class="chrome"></div>
<footer class="panel chrome">
 <button id="play">▶ 航拍</button><time id="at">00:00</time>
 <input type="range" id="line" min="0" max="22" value="0" step="0.01" aria-label="航拍进度"><time id="end">00:22</time>
 <select id="rate" aria-label="航拍倍速"><option>0.25×</option><option>0.5×</option><option selected>1×</option><option>1.5×</option><option>2×</option></select>
</footer>

<div id="measureResult" class="panel chrome" hidden></div>
<div id="coordResult" class="panel chrome" hidden><span class="coordText" id="coordText">点击建筑或地面拾取坐标 · Esc 退出</span><button id="copyCoord" hidden>复制坐标</button></div>
<button id="restore" class="panel" hidden>显示界面</button>
<div id="notice" class="panel" hidden></div>


<dialog id="help">
  <strong>春来高级中学 · 校园漫游</strong>
  <p>左键环绕，右键平移，滚轮缩放，双击聚焦。按 F 切换自由飞行，按住鼠标拖动转向。WASD 移动，Q 下降，E 上升，Shift 三倍加速。按 R 回全景，H 隐藏界面。</p>
  <p>点「航拍镜头」从南门飞至操场上空，最后回望全校。空格暂停或继续，左右方向键逐秒查看，拖动画面可接管镜头。点击「菜单」选择地点、光照和天气，在「工具」里切换人物、树木与楼名。</p>
  <p>测距时依次点击两个位置。坐标按 Blender 的 X 东、Y 北、Z 高显示，单位为米。按 Esc 退出测距或坐标拾取。</p>
  <p>「菜单」里的雾量调到 0 即可关闭雾效。漫游画质优先保证移动流畅，极致画质增强近景细节、光影和反射。截图保存无标记画面。</p>
  <p>第 30 版按航拍图重建中心花园。楼距、卫生间位置及遮挡处的楼梯转向为估计。人物和宣传栏图文为示意。花期、陈设、教室内部、尺寸和周边环境为模拟。漫游控制、界面与着色器改编自 <a href="https://github.com/Shanguier/zykj-3d" target="_blank" rel="noopener">ZYKJ-3D</a>，遵循 MIT 许可。</p>
  <button class="on" onclick="this.closest('dialog').close()">知道了</button>
</dialog>
<div id="loading"><section style="text-align:center"><strong>春来高级中学</strong><p id="loadState" role="status">正在准备场景…</p><progress id="meter" max="100" value="0"></progress><p><button class="on" id="retry" hidden onclick="location.reload()">重新加载</button></p></section></div>
<script src="./viewer.js?v=30" onerror="document.getElementById('loadState').textContent='加载失败，请刷新页面'"></script></body></html>