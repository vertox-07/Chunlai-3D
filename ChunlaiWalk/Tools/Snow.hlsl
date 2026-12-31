if (Mode<2.5) return Albedo.rgb;
struct Powder {
 float hash(float2 q){
  float3 h=frac(q.xyx*float3(.1031,.1030,.0973));
  h+=dot(h,h.yzx+33.33);
  return frac((h.x+h.y)*h.z);
 }
 float noise(float2 p){
  float2 i=floor(p),f=frac(p); f=f*f*(3.-2.*f);
  return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1.),f.x),f.y);
 }
 // Alternating worn heel and toe impressions, partly filled by new snow.
 float printAt(float2 q){
  float k=floor(q.x/.63), side=frac(k*.5)*4.-1.;
  float jitter=hash(k.xx+3.1)-.5;
  float2 d=float2(q.x-(k+.5)*.63+.11*jitter,q.y-.103*side+.09*jitter);
  d.y+=d.x*(.13*side+.23*jitter);
  float sole=min(length((d-float2(.052,0.))/float2(.091,.054)),length((d+float2(.078,0.))/float2(.055,.045)));
  return (1.-smoothstep(.62,1.29,sole))*(.66+.34*hash(k.xx));
 }
};
Powder f;
float3 p=World.xyz*.01;
float2 uv=p.xy+float2(.37,.68)*p.z;
float a=f.noise(uv*.82), b=f.noise(uv*3.8+4.7), c=f.noise(uv*13.1), d=f.noise(uv*42.);
float n=.44*a+.29*b+.18*c+.09*d;
float grain=(f.hash(floor(uv*245.))-.5)*saturate(1.-length(fwidth(uv))*77.);
float3 old=Albedo.rgb;
float3 snow=float3(.807,.876,.94)*(.88+.18*n+.06*(c-.5)+.042*grain);
float slope=normalize(Facing.xyz).z;
float up=smoothstep(.34,.84,slope+(n-.5)*.62);
float cover=up;
float shade=shelter.cover(p);
if(Foliage>.5){
 float3 winter=dot(old,float3(.23,.62,.15))*float3(.44,.64,.48);
 old=lerp(old,winter,.58)+float3(.01,.013,.016);
 // Keep the lower parts of hedges and the undersides of leaves dark.
 float crown=smoothstep(.80,1.30,p.z+.32*(b-.5));
 float clumps=smoothstep(.35,.69,n+.30*(slope-.48));
 cover=lerp(.13,.94,crown)*clumps*smoothstep(.01,.72,slope+.22*(b-.5));
 if (Foliage>1.5) cover=.78+.2*n;
}
if (Ground>.5 && p.z<.28) {
 float x=p.x, y=-p.y;
 float w=22.-x;
 float offset=y-(46.18+.32*w+.004*w*w-.18*max(x-21.,0.));
 float lane=abs(offset+.19*(a-.5));
 float foot=0.,packed=0.;
 if (x>6. && x<27. && lane<2.2) {
  float run=smoothstep(6.,8.,x)*(1.-smoothstep(25.7,27.,x));
  packed=run*(1.-smoothstep(.26,1.23,lane+(n-.5)*.9));
  foot=run*max(f.printAt(float2(x*1.08,offset-.25-.09*sin(x*1.9))),
             .67*f.printAt(float2(4.-x*1.02,offset+.34+.13*sin(x*1.3))));
 }
 float traffic=Ground>1.5?.26:.11;
 float thin=smoothstep(.29,.67,n+traffic*.52-.18*packed+.095*(d-.5));
 float slush=saturate(.39+.67*thin-.27*packed-.49*foot);
 cover=up*slush;
 old*=float3(.57,.61,.65);
 snow*=lerp(.79,1.02,smoothstep(.01,.22,Albedo.r))*(1.-.10*packed-.32*foot);
}
// At campus scale let traffic and wind reveal the layout through the snow.
if (p.z<.12) {
 float blown=f.noise(p.xy*float2(.105,.19)+.32*a);
 float wind=smoothstep(.18,.84,.62*blown+.38*n);
 float2 field=abs(p.xy-float2(-50.446,-174.944));
 float track=length(float2(field.x,max(0.,field.y-42.)));
 if(track<41.05 && p.z>.01){
  if(track>34.37) cover*=.26+.52*wind;
  else if(field.x<30.58 && field.y<60.6) cover*=.32+.51*wind;
  else cover*=.71+.24*wind;
 } else if(Ground>.5) {
  float tyres=1.-smoothstep(.08,.32,abs(abs(p.x-3.+.11*sin(.34*p.y))-1.14));
  cover*=.48+.43*wind-.28*tyres;
 } else if(p.z<-.30 && abs(p.y+318.)<24.51 && p.z>-.36) {
  float ice=smoothstep(16.,25.,abs(p.y+318.)+4.*(blown-.5));
  cover*=.04+.86*ice;
  old*=float3(.52,.65,.78);
 } else cover*=.78+.20*wind;
}
return lerp(old,snow,saturate(cover*(1.-shade*.975)));

