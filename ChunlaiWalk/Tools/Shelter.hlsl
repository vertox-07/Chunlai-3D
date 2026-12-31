// xy follows the UE map in metres, north is -Y. Match the three curved trellises.
struct Shelter {
 float cover(float3 p) {
  float x=p.x, y=-p.y;
  float pavilion=1.-smoothstep(1.76,2.44,length(p.xy-float2(28.95,-42.28)));
  float a=22.-x, b=x-35., c=x-34.;
  float west=max(abs(y-(46.18+.32*a+.004*a*a))-.92,abs(x-13.14)-5.86);
  float east=max(abs(y-(48.09+.42*b-.007*b*b))-.94,abs(x-40.7)-4.05);
  float south=max(abs(y-(29.43-.42*c+.005*c*c))-.94,abs(x-40.83)-3.95);
  float trellis=1.-smoothstep(-.23,.45,min(west,min(east,south)));
  return max(trellis*.82,pavilion)*(1.-smoothstep(2.32,2.76,p.z));
 }
};
Shelter shelter;
