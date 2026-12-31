// Two world-locked volumes. Fade the edges so wrapping never follows the lens.
float2 seed=Rand.xy;
float3 center=World.xyz-float3((Tex.xy-.5)*2.,0.);
float layer=step(.68,seed.y);
float phase=seed.x*31.7+seed.y*6.2;
float wave=Tick*(.68+.57*seed.y)+phase;
float fall=39.+seed.x*52.+seed.y*11.;
float3 drift=float3(Tick*(15.+7.*seed.y)+23.*sin(wave)+13.*sin(.48*Tick+center.y*.002),
    13.*sin(wave*1.37)+8.*cos(Tick*.55+center.x*.006),-Tick*fall+5.*sin(wave*.94));
float3 cell=lerp(float3(1540.,1540.,1250.),float3(3510.,3510.,2230.),layer);
float3 q=frac((center+drift-Eye.xyz)/cell+.5)-.5;
float3 p=q*cell+Eye.xyz;
float3 toward=normalize(Eye.xyz-p);
float3 right=normalize(cross(toward,abs(toward.z)>.999?float3(1,0,0):float3(0,0,1)));
float3 up=cross(right,toward);
float dist=length(q*cell);
float fade=smoothstep(34.,142.,dist)*(1.-smoothstep(.40,.5,max(max(abs(q.x),abs(q.y)),abs(q.z))));
float size=(.94+1.32*seed.x*seed.x+.92*layer)*fade*(.86+.14*sin(wave*2.));
size*=smoothstep(14.,28.,p.z)*(1.-smoothstep(.28,.73,shelter.cover(p*.01)));
// Precipitation thins above roof level, leaving the full-campus view readable.
size*=1.-smoothstep(3600.,9800.,p.z);
float2 v=Tex.xy-.5;
return p-World.xyz+size*(right*(v.x+.13*sin(wave)*v.y)+up*v.y*(1.12+.26*seed.y));

