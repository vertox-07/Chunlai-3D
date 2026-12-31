float2 pix=Screen.xy*Size.xy;
float width=min(.88*Size.x,1.6*Size.y);
float scale=width/2048.;
float lod=max(0.,-log2(scale)-.35);
float3 base=Scene.rgb;
if(Menu>.5){
 float2 p=(pix-.5*Size.xy)/scale+float2(1024,512);
 base*=float3(.23,.26,.30);
 if(any(p<0.)||p.x>2048.||p.y>1024.)return base;
 float4 a=Texture2DSampleLevel(Atlas,AtlasSampler,p/2048.,lod);
 float2 delta=abs(p-float2(368.+656.*(Hover-1.),540.))-float2(296.,284.);
 float edge=length(max(delta,0.))+min(0.,max(delta.x,delta.y))-24.;
 if(Hover>.5){
  if(edge<0.)a.rgb*=1.16;
  a.rgb=lerp(a.rgb,float3(.99,.84,.56),1.-smoothstep(3.,5.,abs(edge)));
 }
 return lerp(base,a.rgb,a.a);
}
if(Prompt<.5)return base;
float2 p=(pix-float2(.026,.042)*Size.xy)/(scale*.84);
float hintIndex=round(Prompt)-1.;
if(p.x>=0.&&p.x<1800.&&p.y>=0.&&p.y<120.){
 float4 a=Texture2DSampleLevel(Atlas,AtlasSampler,(p+float2(0.,1026.+hintIndex*120.))/2048.,lod);
 base=lerp(base,a.rgb,a.a*.97);
}
if(abs(Prompt-3.)<.1||abs(Prompt-5.)<.1){
 float2 d=(pix-float2(.966,.94)*Size.xy)/(scale*.73)+float2(492.,182.);
 float2 v=abs(d-float2(246.,91.))-float2(222.,67.);
 if(length(max(v,0.))<24.){
  base=lerp(base,float3(.046,.075,.105),.93);
  if(d.x<314.){
   float i=floor(d.x/104.);
   float glyph=fmod(floor(round(abs(Speed)*.036)/pow(10.,2.-i)),10.);
   float4 a=Texture2DSampleLevel(Atlas,AtlasSampler,float2(d.x-104.*i+glyph*128.,1756.+d.y)/2048.,lod);
   base=lerp(base,a.rgb,a.a);
  }else{
   float4 a=Texture2DSampleLevel(Atlas,AtlasSampler,float2(d.x+1002.,1754.+d.y)/2048.,lod);
   base=lerp(base,a.rgb,a.a);
  }
  if(d.y>158.&&d.y<165.&&d.x>20.&&d.x<20.+450.*saturate(abs(Speed)/3100.))base=float3(.99,.79,.49);
 }
}
return base;



