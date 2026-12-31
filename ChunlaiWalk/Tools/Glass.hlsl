// Campus captures supplement the realtime specular lobe when the reflected
// facade is outside the screen. Work in metres, UE Z up.
float3 p=World*.01;
float3 eye=normalize(ViewDir);
float3 n=normalize(Facing);
float3 ray=reflect(-eye,n);
float fres=pow(1.-saturate(abs(dot(eye,n))),4.);
float panel=floor((p.x+p.y)*.84)+floor(p.z/3.55)*17.;
float rnd=frac(sin(panel*43.11)*373.224);
ray.z+=.0025*(rnd-.5);
float3 env=0.;
float3 trans=0.;
bool gate=abs(p.x-2.84)<4.74 && abs(p.y-34.)<2.50 && p.z<4.9;
float rough=.46+.35*rnd;
if(gate){
 float3 r=ray+float3((p.x-2.84)/36.,0.,(p.z-2.4)/36.);
 if(n.y>0.){
  env=TextureCubeSampleLevel(Entry,EntrySampler,r,rough).rgb;
  trans=TextureCubeSampleLevel(Inner,InnerSampler,-eye+float3((p.x-2.84)*.036,0.,(p.z-2.6)*.036),1.1).rgb;
 } else {
  env=TextureCubeSampleLevel(Inner,InnerSampler,r,rough).rgb;
  trans=TextureCubeSampleLevel(Entry,EntrySampler,-eye,1.2).rgb;
 }
} else if(p.x>50. && p.x<108. && p.y<-18. && p.y>-70.){
 float3 shift=float3((p.x-73.1)*.012,0.,(p.z-5.4)*.028);
 env=TextureCubeSampleLevel(Court,CourtSampler,ray+shift,rough).rgb;
} else if(p.x<-15. && p.y>-70.){
 env=TextureCubeSampleLevel(Science,ScienceSampler,ray,rough).rgb;
} else {
 env=TextureCubeSampleLevel(Garden,GardenSampler,ray,rough).rgb;
}
float3 light=Mode<.5?float3(1,1,1):Mode<1.5?float3(.85,.44,.235):Mode<2.5?float3(.032,.055,.095):float3(.65,.73,.82);
if(Mode>2.5)env=lerp(env,dot(env,float3(.27,.64,.09)).xxx,.75);
float3 glint=min(env,3.0)*float3(.81,.935,1.)*(.16+.27*fres)*(.90+.16*rnd);
if(gate){
 trans=lerp(trans,dot(trans,float3(.27,.64,.09)).xxx,Mode>2.5?.89:.16);
 glint=glint*.55+min(trans,1.8)*float3(.068,.105,.095)*(1.-fres);
}
return glint*light+Glow.rgb*(gate?0.:.82);
