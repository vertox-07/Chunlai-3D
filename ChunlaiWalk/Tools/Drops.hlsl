// Each quad carries its launch point, a free-running clock and a random direction.
// Velocities and gravity in cm/s. Seed.b marks the low bubbling outlets.
float3 p=World-float3((Tex-.5)*2.,0.);
float phase=Seed.g*6.283185;
float2 r=float2(cos(phase),sin(phase));
float low=step(.5,Seed.b);
float spray=step(.40,Seed.r);
float fall=lerp(1.355,.45,low);
float period=lerp(fall,.15+.30*Seed.a,spray);
float t=frac(Tick/period+Seed.r*3.817);
float age=t*period;
float st=Tick-age;
float height=490.5*period*period;
float power=1.+.124*sin(st*4.2+phase)+.06*sin(st*2.32+.3*phase);
p.xy+=lerp(float2(0.,57.)*(1.-low)+r*lerp(17.,13.,low),r*(6.+Seed.a*15.),spray)*t;
p.z+=height*t*(1.-t)*power-lerp(8.,2.,spray)*t;
float3 toward=normalize(Eye-p);
float3 right=normalize(cross(toward,abs(toward.z)>.995?float3(1,0,0):float3(0,0,1)));
float3 up=cross(right,toward);
float size=(1.02+1.43*Seed.a)*smoothstep(0.,.06,t)*(1.-smoothstep(.86,1.,t));
float elongate=1.+(1.-spray)*abs(2.*t-1.)*2.5;
return p-World+size*(right*(Tex.x-.5)+up*(Tex.y-.5)*elongate);
