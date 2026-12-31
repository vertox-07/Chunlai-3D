// Time of flight for each stream. Wave disturbances propagate from nozzle to basin.
float t=Tex.x, small=Seed.g;
float phase=Seed.r*6.283185;
float h=lerp(226.,26.,small);
float duration=sqrt(8.*h/981.);
float start=Tick-t*duration;
float pressure=.065*sin(start*2.4+phase)+.038*sin(start*4.7-phase*2.3)+.025*sin(start*3.47);
float s=sin(3.141593*t);
float wave=sin(start*23.+phase*3.)*.53+sin(start*52.+phase*8.)*.28+cos(start*87.)*.28;
float side=sin(start*13.+phase*5.)*.78+.38*sin(start*41.+phase);
float3 motion=float3((side+wave)*1.04,t*pressure*35.+wave*.92,pressure*h*4.*t*(1.-t)+wave*s*1.42);
motion.xy*=saturate(t*3.)*lerp(1.,.39,small);
return motion;
