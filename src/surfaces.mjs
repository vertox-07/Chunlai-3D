// Adapted from https://github.com/Shanguier/zykj-3d/tree/main/viewer
// Copyright (c) 2026 ZYKJ-3D Contributors. MIT license in LICENSE-ZYKJ.txt.
import * as T from 'three';

// All distances in the browser are metres. One light vector drives the sky,
// grazing reflections, leaf transmission and the shadow camera.
const lightDir = {value:new T.Vector3()}, amber = {value:1};
const atlas = {value:null}, surveyReady = {value:0};
const dark={value:0},winter={value:0},pools={value:null};
export const fogStrength={value:.18};
const common = {uFogStrength:fogStrength,uNight:dark,uSnow:winter,uPools:pools,uSun:lightDir, uAmber:amber, uSurvey:atlas, uSurveyReady:surveyReady};
const maths = `
uniform vec3 uSun;
uniform float uFogStrength;
uniform float uAmber,uNight,uSnow;
float randCell(vec2 p){
 vec3 h=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 h+=dot(h,h.yzx+33.33);return fract((h.x+h.y)*h.z);
}
float noiseAt(vec2 p){
 vec2 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);
 return mix(mix(randCell(i),randCell(i+vec2(1,0)),a.x),mix(randCell(i+vec2(0,1)),randCell(i+1.),a.x),a.y);
}
float fine(vec2 uv){
 vec2 dp=fwidth(uv);
 return (noiseAt(uv)-.5)*(1.-smoothstep(.34,1.1,max(dp.x,dp.y)));
}
float seam(vec2 cell,vec2 w){
 vec2 d=.5-abs(fract(cell)-.5),dp=max(fwidth(cell),vec2(.0002));
 vec2 width=max(w,dp*.56);
 vec2 r=(1.-smoothstep(width-dp*.55,width+dp*.55,d))*w/width*(1.-smoothstep(vec2(.32),vec2(.92),dp));
 return max(r.x,r.y);
}
vec3 horizon(vec3 dir){
 float halo=pow(max(dot(dir,uSun),.0),5.);
 if(uAmber>.5)return vec3(.603,.153,.156)+vec3(1.37,.315,.014)*halo;
 if(uNight>.5)return vec3(.059,.074,.153)+vec3(.041,.053,.075)*halo;
 if(uSnow>.5)return vec3(.582,.733,.892)+vec3(.47,.341,.271)*halo;
 return mix(vec3(1.07,1.24,1.42),vec3(1.14,.816,.61),uAmber)+
   mix(vec3(.38,.32,.25),vec3(1.47,.612,.165),uAmber)*halo;
}
vec3 heavens(vec3 dir){
 float y=max(dir.y,0.);
 float sunDot=clamp(dot(dir,uSun),.0,1.);
 vec3 sky=horizon(dir);
 if(uAmber>.5){
  float west=pow(sunDot,3.);
  vec3 rose=mix(vec3(.392,.132,.216),vec3(1.39,.207,.061),west);
  sky=mix(sky,rose,smoothstep(.018,.176,y));
  sky=mix(sky,vec3(.127,.107,.263)+vec3(.216,.014,.008)*west,smoothstep(.108,.327,y));
  sky=mix(sky,vec3(.029,.077,.212),smoothstep(.266,.58,y));
  sky=mix(sky,vec3(.014,.032,.092),smoothstep(.46,1.,y));
  sky+=vec3(.724,.177,.014)*pow(sunDot,32.)+vec3(.8,.246,.027)*pow(sunDot,221.);
  return sky;
 }
 if(uNight>.5){
  sky=mix(sky,vec3(.012,.036,.104),smoothstep(.005,.24,y));
  sky=mix(sky,vec3(.002,.007,.032),smoothstep(.12,.79,y));
  sky+=vec3(.09,.19,.31)*(.39*pow(sunDot,14.)+.69*pow(sunDot,148.));
 }else if(uSnow>.5){
  sky=mix(sky,vec3(.194,.366,.563),smoothstep(.0,.48,y));
  sky+=vec3(.735,.44,.251)*(.29*pow(sunDot,12.)+.37*pow(sunDot,61.));
 }else{
  vec3 top=mix(vec3(.164,.318,.57),vec3(.038,.166,.39),uAmber);
  vec3 zen=mix(vec3(.247,.454,.803),vec3(.225,.486,.781),uAmber);
  sky=mix(sky,zen,smoothstep(0.,.27,y));
  sky=mix(sky,top,pow(smoothstep(.065,.87,y),.48));
  sky+=mix(vec3(1.2,1.09,.96),vec3(1.88,.741,.166),uAmber)*
    (.39*pow(sunDot,13.)+.54*pow(sunDot,87.));
 }
 return sky;
}
vec3 air(vec3 rgb, vec3 d, float metres){
 // Haze accumulates on long horizontal sightlines. Keep orthographic-like
 // overview and plan inspection readable even high above the campus.
 float slant=(1.-.75*smoothstep(.23,.88,abs(d.y)))*mix(1.,.25,smoothstep(300.,1320.,cameraPosition.y));
 float s=max(metres-15.,0.)*slant;
 float optical=mix(.00093,.00152,uAmber)*s+.000000164*s*s;
 optical+=uSnow*(.00052*s+.00000056*s*s)+uNight*(.00015*s+.00000024*s*s);
 float scatter=1.-exp(-optical*uFogStrength);
 vec3 mist=mix(vec3(.43,.65,.86),vec3(.275,.128,.219),uAmber);
 if(uSnow>.5)mist=vec3(.585,.702,.868);
 if(uNight>.5)mist=vec3(.015,.037,.086);
 mist=mix(mist,horizon(d),smoothstep(340.,2300.,s));
 mist+=vec3(.495,.128,.043)*uAmber*pow(max(0.,dot(uSun,d)),9.)*(1.-smoothstep(1100.,2300.,s));
 return mix(rgb,mist,scatter);
}
`;

// A top-down colour / height atlas is rebuilt only on geometry or layer changes.
// The same texture supplies local skyline reflections and ground contact shade.
const reflected = `
uniform sampler2D uSurvey,uPools;
float pathLight(vec3 point){
 return texture2D(uPools,.5+point.xz*vec2(1.,-1.)/2048.).a*(1.-smoothstep(.5,6.3,point.y));
}
uniform float uSurveyReady;
vec2 overheadUV(vec2 p){return vec2(.5)+p*vec2(1.,-1.)/1024.;}
vec3 reflectedView(vec3 p,vec3 ray,float jitter){
 vec3 result=heavens(ray);
 vec2 clouds=ray.xz/(.075+max(.0,ray.y))*vec2(2.82,1.66)+vec2(8.4,2.52);
 float skyCloud=.61*noiseAt(clouds)+.39*noiseAt(mat2(1.71,1.23,-1.23,1.71)*clouds+2.76);
 result+=mix(vec3(.43,.325,.226),vec3(.031,.049,.087),uNight)*smoothstep(.44,.79,skyCloud)*smoothstep(0.,.32,ray.y);
 if(uAmber>.5){
  float shineDot=max(dot(ray,uSun),0.);
  result+=vec3(3.6,1.22,.215)*pow(shineDot,580.)+vec3(.56,.06,.038)*skyCloud*exp(-abs(ray.y-.19)*8.);
 }
 if(ray.y<0.)result=mix(result,mix(vec3(.133,.162,.114),vec3(.012,.016,.024),uNight),smoothstep(.0,.29,-ray.y));
 if(uSurveyReady<.5 || ray.y>.67)return result;
 float distanceAlongRay=1.8+jitter;
 for(int i=0;i<18;++i){
  vec3 q = p+ray*distanceAlongRay;
  if(q.y>64.||q.y<0.)break;
  vec4 s=textureLod(uSurvey,overheadUV(q.xz),.18);
  float h=s.a*80.;
  if(h>q.y+.11){
   float green=step(s.r*1.075,s.g);
   vec3 obj=mix(s.rgb*vec3(.66,.64,.67)+vec3(.043,.034,.024),s.rgb*.69,green);
   float band=smoothstep(.38,.5,abs(fract(q.y/4.16)-.5));
   obj*=mix(.72+.25*band,1.,green);
   if(uAmber>.5)obj*=vec3(.69,.51,.64);
   if(uSnow>.5)obj=mix(obj,vec3(.55,.654,.75),.12+.66*smoothstep(h-3.6,h,q.y));
   if(uNight>.5){
    obj=obj*vec3(.085,.14,.265)+vec3(.003,.005,.014);
    float lit=randCell(floor(vec2((q.x+q.z)*.223,q.y*.24)));
    obj+=vec3(1.,.48,.16)*(1.-green)*(1.-band)*smoothstep(.57,.87,lit)*.94;
   }
   result=mix(result,obj,(.95-.24*smoothstep(60.,230.,distanceAlongRay))*smoothstep(.0,.71,h-q.y));
   break;
  }
  distanceAlongRay=distanceAlongRay*1.215+1.08;
 }
 return result;
}
`;

export function atmosphere(scene,sun,fill){
 const sky=new T.Mesh(new T.SphereGeometry(9200,40,24),new T.ShaderMaterial({
  side:T.BackSide,depthWrite:false,depthTest:true,uniforms:common,
  vertexShader:`varying vec3 dir;
    void main(){dir=position;vec4 v=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=v.xyww;}`,
  fragmentShader:`varying vec3 dir;
   ${maths}
   float vapour(vec2 x){
    mat2 twist=mat2(1.71,1.23,-1.23,1.71);
    float v=.50*noiseAt(x);x=twist*x+2.76;
    v+=.25*noiseAt(x);x=twist*x-4.6;
    v+=.135*noiseAt(x);x=twist*x;
    return v+.076*noiseAt(x)+.039*noiseAt(twist*x);
   }
      // Three cloud decks in direction space. Projecting onto a mildly curved
   // layer compresses the clouds near the skyline without an azimuth seam.
   vec3 afterglow(vec3 d,vec3 base){
    float h=max(d.y,0.);
    float facing=max(dot(d,uSun),0.);
    float r=length(d-uSun);
    float light=.18+.82*pow(facing,3.);
    vec2 axis=normalize(uSun.xz);
    vec2 plan=vec2(dot(d.xz,vec2(-axis.y,axis.x)),dot(d.xz,axis));
    vec2 uv=plan/(.075+sqrt(h*h+.019));
    vec2 curl=vec2(vapour(uv*.79+13.2),vapour(uv*.68-5.3))-.5;
    vec2 w=uv+curl*.36;
    vec2 m=w*vec2(1.36,2.63)+vec2(2.16,-3.1);
    m.y+=.37*noiseAt(m*.62)+.12*noiseAt(m*2.2);
    float f=vapour(m);
    float billow=vapour(2.74*m+vec2(-2.49,6.9));
    float density=.73*f+.27*billow;
    float veil=smoothstep(.023,.103,h)*(1.-.62*smoothstep(.45,.88,h));
    float openSun=smoothstep(.044,.19,r);
    float cover=smoothstep(.418,.642,density)*veil*(.34+.66*openSun);
    float underside=vapour(m+vec2(.013,.108)+.025*curl);
    float fringe=clamp(.39+2.7*(f-underside)+.59*(.56-billow),0.,1.);
    float rim=pow(1.-smoothstep(.444,.67,density),1.3);
    vec3 shadow=mix(vec3(.38,.086,.117),vec3(.055,.043,.104),smoothstep(.11,.51,h));
    vec3 gold=mix(vec3(2.56,.415,.071),vec3(.79,.098,.18),smoothstep(.085,.44,h));
    gold=mix(gold,vec3(.173,.065,.177),smoothstep(.31,.79,h));
    vec3 fire=mix(vec3(.34,.105,.194),gold,light);
    vec3 vapor=mix(shadow,fire,clamp(.09+.6*fringe+.67*rim,0.,1.));
    vapor+=vec3(1.4,.435,.059)*pow(facing,12.)*(rim*.7+.56*fringe);
    float feather=vapour((uv+curl*.71)*vec2(1.76,6.3)+vec2(27.5,-11.4));
    float streamer=smoothstep(.45,.688,feather)*smoothstep(.11,.24,h)*(1.-smoothstep(.36,.68,h));
    vec3 result=mix(base,fire*.91,streamer*.53);
    result=mix(result,vapor,cover*.94);
    // Ragged lower edges on the darker cloud banks catch the last direct rays.
    vec2 shelf=w*vec2(1.21,3.77)+vec2(4.2,12.75);
    shelf.y+=.37*noiseAt(w*1.37)+.28*curl.x;
    float scud=.81*vapour(shelf)+.19*vapour(shelf*3.23);
    float deck=smoothstep(.504,.617,scud)*smoothstep(.093,.231,h)*(1.-smoothstep(.32,.65,h));
    float line=smoothstep(.42,.532,scud)*(1.-smoothstep(.527,.627,scud));
    float lip=clamp(3.75*(scud-vapour(shelf+vec2(.05,.105)))+.42,0.,1.);
    vec3 core=mix(vec3(.221,.054,.109),vec3(.033,.029,.084),smoothstep(.16,.446,h));
    result=mix(result,core+fire*(.06+.23*lip),deck*.89);
    result+=fire*line*lip*.49*smoothstep(.11,.205,h)*(1.-smoothstep(.34,.65,h));
    // Low violet fragments across the orange horizon.
    vec2 q=plan*vec2(6.2,18.)/(h+.23)+curl*2.76+vec2(.4,3.7);
    float strand=.73*vapour(q)+.27*vapour(2.89*q+12.);
    float lint=smoothstep(.489,.662,strand)*smoothstep(.013,.058,h)*(1.-smoothstep(.14,.28,h));
    result=mix(result,mix(vec3(.121,.044,.089),vec3(.474,.092,.061),light),lint*.67);
    float sunGlow=exp(-r*13.6);
    result+=vec3(1.94,.431,.048)*sunGlow*(1.-.68*cover);
    float disc=1.-smoothstep(.0185-fwidth(r),.0185+fwidth(r),r);
    vec3 ember=mix(vec3(5.7,1.22,.073),vec3(12.,6.4,1.61),smoothstep(-.019,.018,d.y-uSun.y));
    result+=ember*(disc+.134*exp(-r*58.))*(1.-.78*lint)*(1.-.71*cover);
    return result;
   }

   float stars(vec3 d){
    // Directional star cells stay fixed in the sky while the camera moves.
    vec2 v=vec2(atan(d.z,d.x),asin(clamp(d.y,-1.,1.)))*115.;
    vec2 cell=floor(v),offset=vec2(randCell(cell+4.1),randCell(cell-7.3));
    float r=length(fract(v)-(.23+.54*offset));
    float power=smoothstep(.968,1.,randCell(cell+26.));
    return power*.47*exp(-r*r*242.)*smoothstep(.025,.24,d.y);
   }
   void main(){
    vec3 d=normalize(dir);
    float y=max(d.y,0.),a=max(dot(d,uSun),.0);
    vec2 p=d.xz/(y+.36);
    vec3 sky=heavens(d);
    vec2 u=p*vec2(.82,1.28)+vec2(2.4,5.2);
    float f=vapour(u),g=vapour(u+uSun.xz*.24);
    float edge=clamp((f-g)*3.9+.48,0.,1.);
    float opacity=smoothstep(mix(.477,.46,uAmber),.72,f)*smoothstep(.014,.23,y);
    vec3 cloud=mix(vec3(.44,.59,.77),mix(vec3(1.58,1.65,1.75),vec3(2.17,1.53,1.02),uAmber),edge);
    float radius=length(d-uSun);
    if(uNight>.5){
     sky+=vec3(.77,.87,1.)*stars(d);
     sky=mix(sky,mix(vec3(.011,.026,.065),vec3(.083,.128,.216),edge)+vec3(.102,.137,.166)*pow(a,22.),opacity*.68);
     float w=max(.0005,fwidth(radius));
     float disc=1.-smoothstep(.020-w,.020+w,radius);
     float maria=smoothstep(.34,.71,vapour((d.xy+d.zx*.6)*137.));
     sky+=vec3(.94,.962,1.)*(disc*(2.94-1.49*maria)+.82*exp(-radius*46.))*(1.-.28*opacity);
    }else if(uSnow>.5){
     sky=mix(sky,mix(vec3(.324,.458,.634),vec3(1.26,1.25,1.28),edge)+vec3(.62,.489,.342)*pow(a,8.),
       smoothstep(.23,.728,f)*smoothstep(.014,.14,y)*.86);
     sky+=vec3(1.,.717,.417)*(1.-opacity*.65)*(1.45*(1.-smoothstep(.014,.026,radius))+1.28*exp(-radius*16.));
    }else{
    if(uAmber>.5)sky=afterglow(d,sky);
    else {
    vec2 plane=d.xz/(.14+y)*1.65;
    vec2 turb=vec2(vapour(plane*1.4+4.1),vapour(plane*1.8-2.9))-.5;
    float mass=vapour(plane+turb*.55);
    float smoke=smoothstep(.44,.68,mass)*smoothstep(.012,.19,y);
    float glow=smoothstep(-.09,.11,mass-vapour(plane+turb*.55+uSun.xz*.18));
    sky=mix(sky,vec3(.77,.879,1.06),.19);
    sky=mix(sky,mix(vec3(.54,.65,.79),vec3(1.5,1.55,1.61),glow)+vec3(1.24,.75,.41)*pow(a,8.),smoke*.86);

    sky+=vec3(1.,.65,.27)*(1.-opacity*.63)*(31.*(1.-smoothstep(.017,.019,radius))+1.98*exp(-radius*31.));
    }
    }
    gl_FragColor=vec4(sky,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
   }`
 }));
 sky.renderOrder=900;sky.frustumCulled=false;sky.raycast=()=>{};scene.add(sky);
 const presets={
   // Light direction, direct colour / power, sky and ground bounce, fill.
   warm: [[-1.,.134,.118],0xff9453,3.27,0xc3caff,0xe6a391,.884],
   day:  [[1.23,1.18,1.32],0xffebd7,2.87,0xe1edff,0xe4d7c8,2.07],
   snow: [[-.89,.325,.41],0xffe1c1,2.96,0xd6e9ff,0xccdbed,1.86],
   night:[[-.89,.305,.41],0xa5caff,1.08,0xabcaff,0xa79ab0,.556]
 };
 return mode=>{
   amber.value=+(mode==='warm');dark.value=+(mode==='night');winter.value=+(mode==='snow');
   const [dir,key,power,skyTint,bounce,base]=presets[mode];
   lightDir.value.set(...dir).normalize();
   sun.color.setHex(key);sun.intensity=power;
   sun.position.copy(sun.target.position).addScaledVector(lightDir.value,2380);
   fill.color.setHex(skyTint);fill.groundColor.setHex(bounce);fill.intensity=base;
 };
}
export function positionSun(sun,center){
 sun.position.copy(center).addScaledVector(lightDir.value,2380);
 sun.target.position.copy(center);
}

// Material numbers come from the last component of each 16-float model record.
const facades=`
 float facing=clamp(abs(dot(fn,eye)),0.,1.);
 float edge=1.-facing;
 float grit=fine(uvM*vec2(11.1,17.4));
 float chips=fine(uvM*52.);
 float weather=noiseAt(uvM*vec2(.92,.28))-.5;
 float baseShade=1.-smoothstep(.0,2.55,wPos.y);
 if(kind==8||kind==9){
   float rain16=smoothstep(.44,.69,noiseAt(uvM*vec2(6.,.37)));
   cc=mix(cc,vec3(.098,.055,.03),(.068+.125*baseShade)*rain16);
 }else if(kind==12||kind==20||kind==3){
   float patch16=smoothstep(.32,.72,noiseAt(uvM*(kind==3?.28:.54)));
   cc*=1.-patch16*(kind==3?.215:.13);
 }
 vec3 refl=reflect(-eye,fn);
 if(kind==22){
  rough=.12+.033*weather;metal=.19;
  vec3 env15=reflectedView(wPos+.13*fn,refl,.21);
  shine+=env15*(.18+.56*edge*edge)+vec3(.19,.61,.81)*(.032+.52*uNight)*(.22+edge+grit*.44);
 }else if(kind==23){
  rough=.53;shine+=vec3(1.,.097,.016)*(.065+.28*uAmber+1.43*uNight);
 }else if(kind==21){shine+=cc*1.48;rough=.46;}else if(kind==20){
  float wear=noiseAt(uvM*.241+weather*.096)-.5;
  float scuff=noiseAt(uvM*vec2(.18,1.67)+grit*.074)-.5;
  cc*=1.02+.31*wear+.16*scuff+.19*chips;
  rough=.82+.084*scuff;
  bump=.0024*chips*closeUp;
 }else if(kind==27||kind==28){
    float dust=noiseAt(uvM*3.85+.08*grit);
    float bloom=noiseAt(uvM*vec2(13.,4.8)+.18*dust);
    cc*=.86+.16*weather+.18*dust+.1*bloom+.14*chips;
    rough=.69+.17*(dust-.5)+.09*grit;
    bump=closeUp*(.00092*chips+.00071*grit);
    if(kind==27){
     vec2 a=abs(wPos.xz-vec2(2.84,28.49))-vec2(5.16,1.02);
     vec2 b=abs(wPos.xz-vec2(2.84,34.))-vec2(13.76,2.47);
     float ao=min(length(max(a,0.)),length(max(b,0.)));
     float foot=min(abs(wPos.z-2.55)+max(6.6-wPos.x,0.),abs(wPos.x-6.56)+max(wPos.z,0.));
     cc*=1.-.39*exp(-3.7*min(foot,ao));
     cc*=1.-.13*exp(-.31*max(0.,length(wPos.xz-vec2(16.,16.))-4.1));
     rough+=.05*weather;
    }
 }else if(kind==26){
    float brush=fine(uvM*vec2(18.,530.));
    metal=.81;rough=.21+.21*brush;
    vec3 env22=reflectedView(wPos+.09*fn,refl,.32);
    shine=env22*cc*(.31+.32*edge);
  }else if(kind==18){
  cc*=.92+.11*grit;metal=.71;rough=.254+.078*grit;
  shine=reflectedView(wPos+fn*.12,refl,.2)*cc*(.36+.32*edge);
 }else if(kind==19){
  rough=.712+.145*weather;cc*=.96+.148*weather+.115*chips;
  bump=.0015*grit*closeUp;
 }else if(kind==8||kind==9){ // Original yellow pigment under a slightly weathered paint layer.
  float rain=noiseAt(uvM*vec2(5.6,.41)+.19*weather)-.5;
  float bloom=noiseAt(uvM*vec2(.25,.54))-.5;
  cc*=1.-.13*baseShade*smoothstep(.41,.7,rain+.5); if(kind==9)cc=mix(cc,vec3(.63,.295,.096),.06);
  cc*=.891+.14*weather+.17*bloom+.157*rain+.13*grit+.148*chips;
  cc=mix(cc,vec3(.083,.074,.061),baseShade*.225);
  rough=.806+.09*rain+.087*grit;
  bump=(.00072*chips+.00051*grit)*closeUp;
 }else if(kind==24){
  vec2 plank=uvM;
  float bend16=noiseAt(uvM*vec2(2.4,.51))-.5;
  float grain16=noiseAt(vec2(plank.x*56.+bend16*3.,plank.y*2.15))-.5;
  cc*=.97+.26*grain16+.1*weather+.07*grit;
  rough=.53+.14*grain16; bump=.00082*grain16*closeUp;
 }else if(kind==1){ // fired brick, recessed pale mortar, staggered horizontal bond
  vec2 brick=uvM/vec2(.255,.092);
  vec2 dp=fwidth(brick);
  float coverage=1.-smoothstep(.42,1.65,dp.y);
  brick.x+=.5*mod(floor(brick.y),2.);
  float joint=seam(brick,vec2(.021,.055));
  float pigment=randCell(floor(brick))-.5;
  float kiln=randCell(floor(brick)+35.7)-.5;
  vec3 clay=mix(cc,vec3(dot(cc,vec3(.28,.60,.12))),.19)*vec3(.91,1.025,1.08);
  clay*=1.+vec3(.35,.49,.59)*pigment*coverage+vec3(.15,.045,.01)*kiln*coverage+
     .17*grit+.18*chips+.13*weather+.12*(noiseAt(uvM*.18)-.5);
  cc=mix(clay,vec3(.38,.302,.232),mix(.064,.66*joint,coverage));
  cc*=1.-.18*baseShade;
  bump=(.0028*grit+.0006*chips-.0054*joint)*closeUp;
  rough=.88+grit*.09;
 }else if(kind==7){
  vec2 grid=uvM*10.;
  float visible=1.-smoothstep(.3,1.,max(fwidth(grid.x),fwidth(grid.y)));
  float grout=seam(grid,vec2(.025))*visible;
  cc*=.99+.06*weather+.037*grit+.11*(randCell(floor(grid))-.5)*visible-.21*grout;
  bump=-.002*grout*closeUp;rough=.52+.26*grout;
 }else if(kind==2||kind==4||kind==12||kind==0){ // sandstone, painted trim and paving
  vec2 slab=uvM/(kind==12?vec2(.77,.52):vec2(1.39,.56));
  float gap=kind==0?0.:seam(slab,vec2(.004,.011));
  float vein=noiseAt(uvM*vec2(.77,3.34)+.41*weather)-.5;
  cc*=.945+.095*weather+.075*vein+.086*grit+.16*chips-.29*gap+
     .092*(randCell(floor(slab))-.5)*closeUp;
  cc*=1.-baseShade*.14;
  if(kind==12){
   float wearLevel=noiseAt(uvM*.62)-.5;
   cc=mix(cc,vec3(.15,.14,.132),.19);
   cc*=.89+.27*wearLevel+.22*grit+.22*chips+.115*(randCell(floor(slab))-.5)-.28*gap;
  }
  rough=.83+.13*vein;bump=(.0021*grit-.004*gap)*closeUp;
 }else if(kind==3){ // standing seams, slate-blue zinc
  vec2 strip=vec2((abs(fn.x)>abs(fn.z)?wPos.z:wPos.x)/.52,.5);
  float ridge=seam(strip,vec2(.023,.0));
  cc=cc*vec3(.86,.99,1.)*(1.+.19*weather+.14*grit+.11*(randCell(floor(strip))-.5)*closeUp+.4*ridge);
  rough=.55+weather*.08;metal=.24;bump=.016*ridge*closeUp;
  shine=heavens(refl)*(.022+.057*edge*edge);
 }else if(kind==5||kind==13){ // glazing, lightly varied panes and recessed indoor light
  vec2 pane=uvM/vec2(2.72,4.18);
  vec2 room=floor(pane);
  float paneSeed=floor(paneCoord.x);
  if(paneSeed>.5)room=vec2(paneSeed,1.);
  float tint=randCell(room+7.);
  float blinds=randCell(room-11.);
  vec2 warp=vec2(noiseAt(uvM*.15),noiseAt(uvM*.24+1.58))-.5;
  refl=normalize(refl+vec3(.022*warp.x,.012*warp.y,.013*(tint-.5)));
  vec3 env=reflectedView(wPos+fn*sign(dot(fn,eye))*.6,refl,.8*tint);
  float glaze=.086+.775*pow(edge,5.);
  float shade=smoothstep(.57,.81,blinds)*smoothstep(.35,.44,fract(pane.y))*closeUp;
  cc=cc*.25+vec3(.023,.026,.029)*shade;
  if(paneSeed>.5){
   float fold=sin(paneCoord.x*71.);
   float x=abs(fract(paneCoord.x)-.5);
   float opening=mix(.56,.065,clamp((fract(paneSeed*.618034)-.32)/.66,0.,1.));
   float curtain=smoothstep(opening-.008,opening+.008,x-.012*fold)*smoothstep(.02,.09,paneCoord.y);
   vec3 fabric=mix(vec3(.049,.056,.053),vec3(.33,.314,.255),.5+.39*fold);
   cc=mix(mix(vec3(.019,.027,.032),vec3(.064,.089,.093),tint),fabric,curtain);
   cc*=1.-.53*smoothstep(.39,.5,x);
   cc*=.48+.52*smoothstep(0.,.6,paneCoord.y);
  }
  float lit=smoothstep(.841,.997,tint)*(.24+.76*uAmber);
  shine=env*mix(vec3(.56,.86,.96),vec3(.78,.91,1.),tint)*glaze*(.76+.39*blinds);
  shine+=vec3(.131,.076,.032)*lit*(.58+.42*shade)*(1.-glaze);
  if(uNight>.5||uSnow>.5||uAmber>.5){
   // One temperature and occupancy per bay and storey, even on tall panes.
   float floorY=(wPos.y-bay.y+.16)/3.55;
   float floorID=floor(floorY);
   vec2 key=floor(bay.xz*4.+.5)+floorID*vec2(31.,17.)+floor(uvM.x/3.8)*vec2(1.,5.);
   float choice=randCell(key+.32),shadeID=randCell(key-8.4);
   if(kind==13)choice*=.55;
   float height=fract(floorY);
   float occupied=smoothstep(.42,.58,choice);
   float blind=smoothstep(.43,.78,shadeID)*(1.-smoothstep(.28,.32,height));
   float frame=seam(vec2((uvM.x-(abs(fn.x)>abs(fn.z)?bay.z:bay.x))/.97+.5,floorY),vec2(.019,.017));
   float curtain=.79+.21*sin(uvM.x*3.4+shadeID*6.);
   float glow=(.46+.59*height+.43*smoothstep(.57,.77,height))*(1.-.68*blind)*(1.-frame*.82);
   vec3 lamp=mix(vec3(1.,.408,.124),vec3(1.,.741,.419),shadeID);
   if(shadeID>.85)lamp=vec3(.62,.79,1.);
   float pavilion=1.-smoothstep(5.,7.,length(wPos.xz-vec2(2.84,34.)));
   lamp=mix(lamp,vec3(.37,.67,.79),pavilion);
   shine+=(.09+.91*uNight+.173*uAmber)*lamp*glow*curtain*(.036+mix(occupied*.69,.048,pavilion))*(1.-.59*edge);
  }
  rough=.097+.056*blinds+.034*grit;metal=.04;
  if(kind==13){diffuseColor.a=.28+.41*edge*edge;shine+=env*.18;rough=.14;}
 }else if(kind==6){ // dark anodised mullions and trunks share an ID
  if(cc.r>cc.b*1.46){
   cc*=.72+.38*fine(uvM*vec2(12.,1.18))+.32*weather;rough=.954;
  }else{
   metal=.36;rough=.48;cc*=.83+.12*grit;
   shine=vec3(.012,.019,.024)*(.44+edge);
  }
 }else if(kind==11){ // aggregate, faded asphalt
  cc=cc*vec3(.88,.92,.99)*(.88+.155*weather+.27*grit+.4*chips);
  bump=.0037*grit*closeUp;rough=.87+weather*.1;
 }else if(kind==10){
   vec3 r=normalize(refl+vec3(fine(uvM*vec2(.2,2.))*.1,.02,fine(uvM*2.)*.11));
   shine=reflectedView(wPos,r,.5)*(.19+.61*edge*edge);
   rough=.15;
 }else if(kind==16){
  shine=vec3(2.38,1.19,.36)*(.32+uAmber+1.74*uNight);rough=.27;
 }else if(kind>=14){ // brushed bronze, copper roofs and cut lettering
  vec2 seamUV=uvM/vec2(.95,2.8);
  float patina=.5+.58*(noiseAt(uvM*vec2(.94,.26)+.23*grit)-.5);
  float rib=kind==14?seam(seamUV,vec2(.007,.001)):0.;
  float brush=fine(uvM*vec2(1.87,64.));
  cc*=vec3(.96,.87,.82)*(.87+.26*patina+.12*grit+.19*brush-.22*rib);
  vec3 skyMetal=mix(vec3(.18,.147,.115),heavens(refl),smoothstep(-.42,.36,refl.y));
  float band=pow(1.-min(1.,abs(refl.y-.085)),7.);
  shine=skyMetal*sqrt(max(cc,vec3(.0)))*(.23+.12*edge+band*.17);
  shine+=vec3(.043,.019,.006)*patina;
  rough=.32+.156*patina+.062*brush;metal=kind==15?.4:.69;
  bump=(.001*grit-.003*rib)*closeUp;
 }
 if(uSnow>.5&&kind!=5&&kind!=13&&kind!=16){
  float facingUp=smoothstep(.22,.73,fn.y);
  float tracks=noiseAt(wPos.xz*.194)+.29*fine(wPos.xz*1.12)+.11*grit;
  float cover=smoothstep(.05,.62,tracks+.39);
  if(kind==11||kind==12){
   // Cleared, damp carriageways keep their texture through the frost.
   cover=(kind==11?.055:.29)+(kind==11?.29:.62)*smoothstep(.52,.94,tracks);
   rough=.49+.22*weather;shine+=heavens(refl)*(.013+.088*pow(edge,4.));
  }else if(wPos.y<.35&&kind!=2)cover=.37+.56*smoothstep(.13,.86,tracks);
  if(wPos.x>7.16&&wPos.x<19.12&&abs(wPos.z+46.18+(.32+.004*(22.-wPos.x))*(22.-wPos.x))<1.61&&wPos.y<.46){
      float side=smoothstep(.75,1.51,abs(wPos.z+46.18+(.32+.004*(22.-wPos.x))*(22.-wPos.x)));
      float crust=.36*noiseAt(uvM*3.2)+.34*noiseAt(uvM*18.)+.24*noiseAt(uvM*51.)+.16*grit;
      cover=.14+.46*smoothstep(.34,.78,crust)+.23*side;
      rough=.26+.17*grit;
      cc*=.66;
      shine+=reflectedView(wPos+.06*fn,refl,.18)*(.039+.185*pow(edge,4.));
    }
    cover*=facingUp;
  cc=mix(cc,vec3(.806,.874,.949)*(.934+.107*tracks+.062*grit+.067*weather),cover);
  shine*=1.-.92*cover;metal*=1.-cover;rough=mix(rough,.948,cover);
  bump=mix(bump,.0028*grit*closeUp,cover);
 }
 if(uNight>.5){
  if(kind!=5&&kind!=13&&kind!=16){
   float pool=pathLight(wPos);
   vec2 gate=abs(wPos.xz-vec2(2.84,35.3));
   if(gate.x<16. && gate.y<9.){
    float arch=abs(wPos.y-9.73+.097*gate.x*gate.x);
    float bayLight=exp(-.128*pow(abs(gate.x-9.1),2.)-.103*gate.y*gate.y);
    float wash=exp(-.37*gate.y*gate.y)*(exp(-2.3*arch*arch)+.86*exp(-.6*pow(abs(wPos.y-7.47),2.)));
    shine+=vec3(1.,.52,.215)*(.037+cc)*(.85*wash+bayLight*(.24+.83*abs(fn.y)));
    shine+=vec3(.12,.48,.86)*exp(-1.81*pow(abs(gate.y-2.1),2.)-wPos.y)*(.3+cc);
   }
   vec2 garden=abs(wPos.xz-vec2(13.14,-46.18-(.32+.004*(22.-wPos.x))*(22.-wPos.x)));
   if(garden.x<6.1&&garden.y<2.6){
    float along=abs(mod(garden.x+1.375,2.75)-1.375);
    float dist15=length(vec2(along,garden.y-1.35));
    shine+=vec3(1.,.52,.154)*(.045+cc)*exp(-1.99*dist15-abs(wPos.y-.52)*.52)*2.5;
   }
   if(abs(wPos.z-1.)<2.15&&wPos.y<10.7&&abs(wPos.x-3.)<50.){
    float strip15=fract(wPos.y/3.55);
    float light15=.5+.5*cos(wPos.x*.917);
    shine+=vec3(1.,.57,.235)*(.025+cc)*(.12+.87*light15)*(.16+strip15*strip15);
   }
   shine+=vec3(1.,.51,.165)*pool*(.11+1.3*cc)*(.38+.62*abs(fn.y));
   if(kind==11||kind==12)rough=.47+.19*weather;
   // Grazing uplights at masonry piers and the perforated bronze landmark.
   float column=pow(.5+.5*cos(uvM.x*.934),6.);
   float glow=exp(-.187*wPos.y)*(.121+.83*column);
   if(kind==24||kind==1||kind==2||kind==4||kind==8||kind==9)shine+=vec3(1.,.485,.179)*cc*glow*(1.-abs(fn.y));
   if(kind==17||kind==14||kind==15)shine+=vec3(1.,.37,.089)*(.088+.51*glow)*sqrt(cc);
  }
 }
`;

const planting=`
 // Diffuse through the thinner edges of the canopy. The cutout atlas is
 // monochrome and carries the individual twig and leaflet brightness.
 if(uNight>.5&&abs(wPos.x-13.14)<6.1&&abs(wPos.z+46.18+(.32+.004*(22.-wPos.x))*(22.-wPos.x))<2.7)shine+=vec3(1.,.67,.49)*cc*.46;
 float edgeLeaf=.58+.25*noiseAt(wPos.xz*5.);
 float lightWrap=clamp(dot(fn,uSun)*.55+.55,.0,1.);
 float transmission=pow(max(dot(-eye,uSun),.0),3.);
 cc=mix(cc,vec3(dot(cc,vec3(.27,.62,.11))),.21)*vec3(.78,.80,.74);
 cc*=.79+.33*lightWrap+.41*max(.0,fn.y)+.15*edgeLeaf+.38*fine(wPos.xz*2.8+wPos.y)+.28*fine(wPos.xz*7.7+wPos.y*4.2);
 shine=cc*(.083+lightWrap*.095+transmission*edgeLeaf*.91)*vec3(1.27,.96,.39);
 if(uSnow>.5){
  float flakes=noiseAt(wPos.xz*1.34+wPos.y*.49)+.52*fine(wPos.xz*5.31+wPos.y);
  float load=smoothstep(-.33,.49,fn.y+.91*(flakes-.37)+.19*edgeLeaf);
  cc=mix(cc*vec3(.67,.64,.78),vec3(.735,.819,.921)*(.69+.29*flakes+.19*fn.y),load);
  shine=cc*vec3(.057,.064,.087);
 }
 if(uAmber>.5){cc*=vec3(.85,.71,.78);shine*=vec3(.65,.485,.47);}
 if(uNight>.5)shine=cc*(.037+.075*lightWrap)*vec3(.59,.87,1.36);
 rough=1.;
`;
export function detail(mat,mode=false){
 const leaves=mode==='foliage',ground=mode===true,outer=mode==='apron';
 const instanced=!ground&&!outer;
 mat.customProgramCacheKey=()=>'campus-light-7-'+mode;
 mat.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,common);
  if(ground)shader.uniforms.campusWater={value:mat.userData.waterTexture};
  const fields=(instanced&&!leaves?'flat varying vec3 bay; ':'')+'varying vec2 paneCoord; varying vec3 wPos; varying vec3 wNorm; varying float codeID;\n';
  shader.vertexShader=fields+(instanced?'attribute float surfaceId;\n':'')+
   shader.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
    paneCoord=uv;
    wPos=(modelMatrix*${instanced?'instanceMatrix*':''}vec4(transformed,1.)).xyz;
    ${instanced&&!leaves?'bay=instanceMatrix[3].xyz;':''}
    wNorm=inverseTransformDirection(transformedNormal,viewMatrix);
    codeID=${instanced?'surfaceId':'0.'};`);
  let code=leaves?planting:facades;
  
  shader.fragmentShader=(ground?'uniform sampler2D campusWater;\n':'')+fields+maths+
   (leaves||outer?'':reflected)+shader.fragmentShader
    .replace('#include <color_fragment>',`#include <color_fragment>
     vec3 eye=normalize(cameraPosition-wPos),fn=normalize(wNorm);
     vec2 uvM=abs(fn.y)>.76?wPos.xz:vec2(abs(fn.x)>abs(fn.z)?wPos.z:wPos.x,wPos.y);
     float metres=length(cameraPosition-wPos),closeUp=1.-smoothstep(64.,240.,metres);
     vec3 cc=diffuseColor.rgb,shine=vec3(0.);
     float rough=.92,metal=0.,bump=0.;
     int kind=int(codeID+.5);
     ${code}
     if(kind==25){
   float pores=noiseAt(uvM*360.);
   float damp=(1.-smoothstep(.04,.215,wPos.y))*(.48+.2*noiseAt(uvM*9.));
   cc*=(.76+.46*noiseAt(uvM*6.))*(1.-damp);
   rough=.48+.33*pores;
  }
  diffuseColor.rgb=max(cc,vec3(0.));`)
    .replace('#include <roughnessmap_fragment>',`float roughnessFactor=rough;
      #ifdef USE_ROUGHNESSMAP
       roughnessFactor = clamp(mix(rough,texture2D(roughnessMap,vRoughnessMapUv).g,.53),.11,.99);
      #endif
    `)
    .replace('#include <metalnessmap_fragment>','float metalnessFactor=metal;')
    .replace('#include <normal_fragment_maps>',leaves?`
     normal=normalize(mat3(viewMatrix)*fn);
    `:outer?'':`
     #include <normal_fragment_maps>
     vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);
     vec3 rr1=cross(sy,normal),rr2=cross(normal,sx);
     float detRelief=dot(sx,rr1);
     vec3 grad=sign(detRelief)*(dFdx(bump)*rr1+dFdy(bump)*rr2);
     normal=normalize((abs(detRelief)+1.e-10)*normal-grad);
    `)
    .replace('#include <opaque_fragment>',`
     outgoingLight=air(outgoingLight+shine,-eye,metres);
     #include <opaque_fragment>`)
    .replace('#include <fog_fragment>','');
 };
}

export function createSurvey(renderer,scene){
 const n=Math.min(1536,renderer.capabilities.maxTextureSize);
 const target=new T.WebGLRenderTarget(n,n,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
 atlas.value=target.texture;
 const eye=new T.OrthographicCamera(-512,512,512,-512,.1,180);
 eye.position.set(0,130,0);eye.up.set(0,0,-1);eye.lookAt(0,0,0);eye.layers.set(4);
 const override=new T.ShaderMaterial({
  side:T.DoubleSide, toneMapped:false,
  vertexShader:`varying vec4 data;void main(){
    vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);
    vec3 rgb=instanceColor;
    data=vec4(rgb,clamp(w.y/80.,0.,1.));
    gl_Position=projectionMatrix*viewMatrix*w;
  }`,
  fragmentShader:`varying vec4 data;void main(){if(data.a<.006)discard;gl_FragColor=data;}`
 });
 let dirty=true;
 return {
  invalidate(){dirty=true;surveyReady.value=0},
  update(enabled){
   if(!dirty||!enabled)return;
   const old=renderer.getRenderTarget(),bg=scene.background,shadows=renderer.shadowMap.enabled;
   const bgColor=renderer.getClearColor(new T.Color()),alpha=renderer.getClearAlpha();
   try{
    scene.background=null;scene.overrideMaterial=override;renderer.shadowMap.enabled=false;
    renderer.setRenderTarget(target);renderer.setClearColor(0,0);
    renderer.render(scene,eye);dirty=false;surveyReady.value=1;
   }finally{
    scene.overrideMaterial=null;scene.background=bg;renderer.setClearColor(bgColor,alpha);
    renderer.setRenderTarget(old);renderer.shadowMap.enabled=shadows;
   }
  }
 };
}

// Linear HDR composite. Derive contact occlusion from the viewer's perspective
// depth so it tracks plan toggles, streaming updates and camera motion.
export function createFinish(renderer,scene,cam,flakes){
 const gl=renderer.getContext();
 const raw=()=>{renderer.render(scene,cam);flakes.draw(renderer,cam)};
 if(!renderer.extensions.has('EXT_color_buffer_float'))return raw;
 const samples=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES);
 if(!samples?.includes(4))return raw;
 const frame=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,samples:4,
   depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)});
 const haze=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false});
 const pass=new T.Scene(),flat=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const uniforms={
  sceneRGB:{value:frame.texture},zMap:{value:frame.depthTexture},halo:{value:haze.texture},
  pixel:{value:new T.Vector2()},lens:{value:new T.Vector2()},clipPlanes:{value:new T.Vector2()},uAmber:amber,uNight:dark
 };
 const shader=source=>new T.ShaderMaterial({uniforms,depthWrite:false,depthTest:false,
  vertexShader:`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader:`varying vec2 st;uniform vec2 pixel;uniform sampler2D sceneRGB;
  ${source}`});
 const blur=shader(`void main(){
  vec3 c=vec3(0.);
  for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
   vec3 a=texture2D(sceneRGB,st+vec2(float(i),float(j))*pixel*1.49).rgb;
   c+=min(a,vec3(4.))*smoothstep(.38,1.29,dot(a,vec3(.25,.62,.13)));
  }
  gl_FragColor=vec4(c/9.,1.);
 }`);
 const resolve=shader(`
  uniform sampler2D zMap,halo;
  uniform float uAmber,uNight;
  uniform vec2 clipPlanes;
  uniform vec2 lens;
  vec3 atPoint(vec2 p){
   float z=clipPlanes.x*clipPlanes.y/mix(clipPlanes.y,clipPlanes.x,texture2D(zMap,p).r);
   return vec3((p*2.-1.)*lens,-1.)*z;
  }
  float contact(vec3 p){
   if(p.z< -820.)return 1.;
   vec3 l=p-atPoint(st-vec2(pixel.x,0.)),r=atPoint(st+vec2(pixel.x,0.))-p;
   vec3 b=p-atPoint(st-vec2(0.,pixel.y)),t=atPoint(st+vec2(0.,pixel.y))-p;
   vec3 n=cross(abs(l.z)<abs(r.z)?l:r,abs(b.z)<abs(t.z)?b:t);
   n*=inversesqrt(max(dot(n,n),1.e-18));
   float scale=max(.001,-p.z*pixel.y*lens.y*2.);
   float range=clamp(1.7+scale*5.,1.7,9.);
   float span=clamp(range/scale,4.,36.);
   float ao=0.;
   vec2 dir=vec2(.936,.352);
   for(int i=0;i<16;i++){
    float f=(float(i)+.5)/16.;
    vec2 off=round(dir*(1.3+span*f*f));
    vec3 q=atPoint(st+pixel*off)-p;
    float d=length(q);
    ao+=max(.0,dot(n,q)/max(.0001,d)-.07)*(1.-smoothstep(.12*range,range,d));
    dir=mat2(-.7374,.6755,-.6755,-.7374)*dir;
   }
   return 1.-min(.51,.098*ao)*(1.-smoothstep(400.,820.,-p.z));
  }
  void main(){
   vec3 c=texture2D(sceneRGB,st).rgb*contact(atPoint(st));
   vec3 glow=vec3(0.);
   for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){
    vec2 delta=vec2(float(i),float(j));
    glow+=texture2D(halo,st+delta*pixel*5.).rgb*exp(-.38*dot(delta,delta));
   }
   c+=glow*(.006+.007*uAmber+.042*uNight)*vec3(1.,.88,.73);
   vec2 edge=st-.5;c*=1.056-.48*dot(edge,edge);
   gl_FragColor=vec4(c,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   vec3 v=gl_FragColor.rgb;
   float l=dot(v,vec3(.25,.65,.10));
   v=mix(vec3(l),v, .858+.066*uNight+.089*uAmber);
   v+=uAmber*mix(vec3(.004,.002,.013),vec3(.009,.0,-.005),smoothstep(.12,.72,l));
   v+=.016*(v-.49)*(.96-abs(l-.5));
   float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5;
   v+=grain*.012;
   gl_FragColor.rgb=v;
  }`);
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),blur);quad.frustumCulled=false;pass.add(quad);
 const size=new T.Vector2();
 return (enabled,snowOnly=false)=>{
  renderer.getDrawingBufferSize(size);
  if(!enabled){raw();return}
  if(size.x*size.y>4200000)size.multiplyScalar(Math.sqrt(4200000/(size.x*size.y))).floor();
  frame.setSize(size.x,size.y);haze.setSize(Math.ceil(size.x/4),Math.ceil(size.y/4));
  uniforms.pixel.value.set(1/size.x,1/size.y);
  uniforms.clipPlanes.value.set(cam.near,cam.far);
  uniforms.lens.value.set(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5]);
  if(!snowOnly){
   renderer.setRenderTarget(frame);renderer.render(scene,cam);
   renderer.setRenderTarget(haze);quad.material=blur;renderer.render(pass,flat);
  }
  renderer.setRenderTarget(null);quad.material=resolve;renderer.render(pass,flat);
  flakes.draw(renderer,cam,frame.depthTexture);
 };
}

// A single lighting atlas plus instanced lamps keeps the entire road network
// independent of the renderer's per-light count. Nothing goes into the survey.
export function createPathLights(scene){
 const group=new T.Group();group.visible=false;scene.add(group);
 const image=document.createElement('canvas');image.width=image.height=2048;
 const map=new T.CanvasTexture(image);
 const ctx=image.getContext('2d');
 function bake(){
  const points=[];
  const place=(x,z,h=4.8)=>points.push([x,h,z]);

  // Street lamps in the Chunlai model, in metres (x, -north).
  for(const x of [-4,9])for(const y of [-7,17,29,56,74,91,122]){
    if(x!==9||y!==91)place(x,-y,5.50)
  }
  for(let x=-135;x<138;x+=24)for(const z of [59,81])place(x,z,7.9)
  for(const x of [-93,-7])for(const z of [-127,-173,-221])place(x,z,12.7)
  for(const x of [-10,16])place(x,38,4.2)
  for(const x of [13,40])for(const z of [-20,-50,-80])place(x,z,3.1)
  for(const x of [9,47,89])for(const z of [-120,-158,-190])place(x,z,4.3)
  ctx.clearRect(0,0,2048,2048);ctx.globalCompositeOperation='lighter';
  function spot(x,z,r,strength){
   const u=x+1024,v=z+1024,g=ctx.createRadialGradient(u,v,0,u,v,r);
   for(const [f,k] of [[0,1],[.12,.87],[.31,.49],[.54,.17],[.8,.035],[1,0]])g.addColorStop(f,`rgba(255,255,255,${k*strength})`);
   ctx.fillStyle=g;ctx.fillRect(u-r,v-r,r*2,r*2);
  }
  spot(2.84,34,18,.91);spot(28,-85,20,.85);
  const pole=new T.InstancedMesh(new T.CylinderGeometry(.052,.096,1,7),
   new T.MeshBasicMaterial({color:0x212736}),points.length);
  const lantern=new T.InstancedMesh(new T.CylinderGeometry(.164,.121,.36,8),
   new T.MeshBasicMaterial({color:new T.Color(4.1,2.08,.77)}),points.length);
  const m=new T.Matrix4();
  points.forEach(([x,h,z],i)=>{
   spot(x,z,h*4.1,.77);
   pole.setMatrixAt(i,m.makeScale(1,h,1).setPosition(x,h*.5,z));
   lantern.setMatrixAt(i,m.makeTranslation(x,h,z));
  });
  const dots=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(points.flat(),3));
  const halos=new T.Points(dots,new T.ShaderMaterial({
   transparent:true,depthWrite:false,blending:T.AdditiveBlending,
   vertexShader:`
    #include <common>
    #include <logdepthbuf_pars_vertex>
    varying float strength;
    void main(){
     vec4 v=viewMatrix*vec4(position,1.);
     strength=1.-smoothstep(230.,1030.,-v.z);
     v.xyz-=.26*normalize(v.xyz);
     gl_Position=projectionMatrix*v;
     gl_PointSize=clamp(1630.*projectionMatrix[1][1]/max(1.,-v.z),6.,167.);
     #include <logdepthbuf_vertex>
    }`,
   fragmentShader:`
    #include <logdepthbuf_pars_fragment>
    varying float strength;
    void main(){
     #include <logdepthbuf_fragment>
     float d=2.*length(gl_PointCoord-.5);
     gl_FragColor=vec4(vec3(1.,.487,.14)*(2.85*exp(-195.*d*d)+.39*exp(-d*4.4)),strength*(1.-smoothstep(.7,1.,d)));
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
    }`
  }));
  group.add(pole,lantern,halos);
  map.needsUpdate=true;
 }
 return {
  prepare(renderer,camera){
   bake();
   renderer.initTexture(map);
   renderer.compile(group,camera,scene);
  },
  update(enabled){
   group.visible=enabled;pools.value=enabled?map:null;
  }
 };
}

// The world-space flurry is composited after the colour pass. Still cameras
// can reuse the campus and its depth buffer while the snow keeps falling.
export function createSnowfall(){
 const layer=new T.Scene(),geometry=new T.BufferGeometry(),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let state=71011,previous=0;
 const positions=new Float32Array(3*16800);
 for(let i=0;i<positions.length;i++)positions[i]=(state=Math.imul(1664525,state)+1013904223>>>0)/4294967296;
 geometry.setAttribute('position',new T.BufferAttribute(positions,3));
 const uniforms={time:{value:0},size:{value:new T.Vector2()},depthAtlas:{value:null},manualDepth:{value:false},range:{value:1}};
 const material=new T.ShaderMaterial({
  uniforms,transparent:true,depthWrite:false,toneMapped:false,
  vertexShader:`
   #include <common>
    #include <logdepthbuf_pars_vertex>
   uniform float time;
   uniform vec2 size;
   varying float alpha,distanceZ;
   void main(){
    float n=fract(position.z*79.43+position.x*317.92);
    float phase=position.y*6.283+time*(.68+.49*n);
    vec3 drift=vec3(time*.31+.39*sin(phase),-time*(.58+.71*n),.23*cos(phase)+time*.13);
    vec3 off=mod(position*46.+drift-cameraPosition+23.,46.)-23.;
    vec4 v=viewMatrix*vec4(cameraPosition+off,1.);
    float d=length(off);
    distanceZ=-v.z;
    alpha=(.4+.49*n)*smoothstep(.87,3.7,d)*(1.-smoothstep(12.,23.,d))*smoothstep(.0,.32,cameraPosition.y+off.y);
    gl_Position=projectionMatrix*v;
    gl_PointSize=clamp(size.y*(.0135+.021*n)*projectionMatrix[1][1]/max(1.,distanceZ),1.32,19.);
    #include <logdepthbuf_vertex>
   }`,
  fragmentShader:`
   #include <logdepthbuf_pars_fragment>
   uniform bool manualDepth;
   uniform sampler2D depthAtlas;
   uniform vec2 size;
   uniform float range;
   varying float alpha,distanceZ;
   void main(){
    #include <logdepthbuf_fragment>
    if(manualDepth&&gl_FragCoord.z>texture2D(depthAtlas,gl_FragCoord.xy/size).r)discard;
    float f=length((gl_PointCoord-.5)*vec2(2.06,1.83));
    gl_FragColor=vec4(.978,.994,1.,alpha*(1.-smoothstep(.18,1.,f)));
   }`
 });
 const points=new T.Points(geometry,material);points.frustumCulled=false;layer.add(points);
 return {
  setTime(t){uniforms.time.value=t;previous=performance.now()},
  tick(now,refresh){
   if(reduced.matches||document.hidden)return false;
   if(!refresh&&now-previous<32)return false;
   uniforms.time.value+=Math.min(100,now-previous)*.001;previous=now;
   return true;
  },
  draw(renderer,cam,depth=null){
   if(!winter.value)return;
   renderer.getDrawingBufferSize(uniforms.size.value);
   uniforms.depthAtlas.value=depth;uniforms.manualDepth.value=!!depth;
   uniforms.range.value=Math.log2(1+cam.far);material.depthTest=!depth;
   const auto=renderer.autoClear;renderer.autoClear=false;
   try{renderer.render(layer,cam)}finally{renderer.autoClear=auto}
  }
 };
}
