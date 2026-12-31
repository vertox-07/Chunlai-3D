// The ray points away from the eye. Scene units here are relative to the fixed exposure.
struct Drift {
 float h(float2 p) {
  float3 p3 = frac(p.xyx * float3(.1031,.1030,.0973));
  p3 += dot(p3,p3.yzx + 33.33);
  return frac((p3.x+p3.y)*p3.z);
 }
 float n(float2 p) {
  float2 a=floor(p), t=frac(p);
  t=t*t*(3.-2.*t);
  return lerp(lerp(h(a),h(a+float2(1,0)),t.x),lerp(h(a+float2(0,1)),h(a+1),t.x),t.y);
 }
 float f(float2 p){
  float v=0., a=.51;
  [unroll] for(int i=0;i<6;i++){
    v+=a*n(p); p=float2(1.76*p.x+1.12*p.y,-1.12*p.x+1.76*p.y)+12.5; a*=.495;
  }
  return v;
 }
};
Drift d;
float3 r=normalize(-Ray);
float z=saturate(r.z);
bool dusk=Mode>.5&&Mode<1.5, night=Mode>1.5&&Mode<2.5, ice=Mode>2.5;
float3 sun=normalize(dusk?float3(.684,.709,.174):night?float3(.917,.18,.357):float3(-.47,.69,.56));
float distS=length(r-sun);
float glow=exp2(-distS*(night?7.:3.4));
float3 zenith=night?float3(.002,.006,.023):ice?float3(.29,.405,.59):dusk?float3(.04,.086,.22):float3(.032,.157,.488);
float3 horizon=night?float3(.036,.058,.114):ice?float3(.87,.95,1.05):dusk?float3(1.37,.303,.052):float3(.96,1.34,1.70);
float3 sky=lerp(horizon,zenith,1.-exp(-z*(dusk?6.6:6.1)));
if(dusk)sky+=float3(.48,.048,.037)*exp(-abs(z-.24)*7.);
sky+=glow*(night?float3(.07,.119,.22):ice?float3(.35,.31,.27):dusk?float3(1.77,.491,.077):float3(1.9,1.55,1.12));
float2 p=r.xy/(.54+z)*5.8+float2(Tick*.0024,4.6);
float2 q=p*float2(1.06,1.05);
float fine=d.f(q*3.25+9.);
float clouds=d.f(q+fine*.36);
float mask=smoothstep(ice?.22:dusk?.46:.516,ice?.61:.696,clouds+.065*(fine-.5));
float rim=saturate(.55+(d.f(q-.075*sun.xy)-clouds)*7.4+(.57-clouds)*2.);
float3 lo=night?float3(.019,.029,.065):ice?float3(.466,.565,.708):dusk?float3(.113,.091,.164):float3(.435,.659,1.);
float3 hi=night?float3(.071,.096,.155):ice?float3(1.13,1.16,1.22):dusk?float3(1.61,.484,.223):float3(2.45,2.38,2.25);
float3 body=lerp(lo,hi,rim)*(.80+.36*fine);
float wisp=smoothstep(.53,.79,d.f(p*float2(.56,3.35)+float2(7.,Tick*.004)));
sky=lerp(sky,hi,wisp*(night?.11:.225)*smoothstep(.02,.31,z));
if(night){
 float2 st=r.xy/(.18+z)*265.;
 float lum=d.h(floor(st));
 float star=1.-smoothstep(0.,.2,length(frac(st)-.5));
 sky+=star*step(.983,lum)*smoothstep(.12,.45,z)*.94;
}
float sz=night?.016:dusk?.018:.008;
float disk=1.-smoothstep(sz*.89,sz,distS);
float flare=exp(-distS*(night?34.:16.));
sky+=ice?0.:night?float3(.52,.66,1.)*(disk*3.2+flare*.32):float3(1.,dusk?.59:.88,dusk?.21:.63)*(disk*19.+flare*3.8);
sky=lerp(sky,body+glow*hi*.52,mask*smoothstep(.008,.16,z)*(night?.66:.94));
return max(sky,.0002);
