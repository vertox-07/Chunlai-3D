import numpy as np,struct
from pathlib import Path
root=Path(__file__).parent/'Source'
rng=np.random.default_rng(2027)
def tga(name,rgb):
 rgb=(np.clip(rgb,0,1)*255).astype('u1')
 h,w,_=rgb.shape
 (root/(name+'.tga')).write_bytes(struct.pack('<BBB5xHHHHBB',0,0,2,0,0,w,h,24,32)+rgb[:,:,::-1].tobytes())
def field(w,h,X=None,Y=None):
 if X is None:X=x
 if Y is None:Y=y
 a=rng.normal(0,1,(h,w)).astype('f')
 px=X*w;py=Y*h
 i=np.floor(px).astype(int);j=np.floor(py).astype(int)
 u=px-i;v=py-j;u*=u*(3-2*u);v*=v*(3-2*v)
 return ((a[j%h,i%w]*(1-u)+a[j%h,(i+1)%w]*u)*(1-v)+(a[(j+1)%h,i%w]*(1-u)+a[(j+1)%h,(i+1)%w]*u)*v).astype('f')
def maps(name,albedo,z):
 tga(name+'_D',albedo)
 dx,dy=[np.roll(z,1,i)-np.roll(z,-1,i) for i in [1,0]]
 vec=np.stack((dx,dy,np.ones_like(z)),axis=2)
 vec/=np.linalg.norm(vec,axis=2,keepdims=True)
 tga(name+'_N',vec*.5+.5)
def grid(n):
 global x,y,grit
 y,x=np.mgrid[0:n,0:n].astype('f')/n
 grit=rng.normal(size=x.shape).astype('f')
def rgb(f):return np.stack([f,f,f],axis=2)
grid(512)
d=abs(x-.5-.006*np.sin(y*11))
vein=np.exp(-d*158)
mid=np.maximum(0,np.cos(y*64-d*13-3*d*d+np.sin(y*8)))**14
z=vein*.17+mid*.045+field(85,166)*.015
m=.774+.14*y+.22*vein+.09*mid-.19*d+field(9,8)*.045+field(3,3)*.033+grit*.028
maps('Blade',np.stack([m*1.038,m,m*.87],axis=2),z)
grid(1024)
weave=np.sin(x*np.pi*592)*np.cos(y*np.pi*464)
ribs=np.cos(x*np.pi*48)
rib=(.5-.5*ribs)**13
g=.879+.048*ribs-.125*rib+.046*weave+.029*grit+.032*field(140,4)-.165*abs(2*y-1)**3
maps('Satin',rgb(g),weave*.023-.195*rib+grit*.008)
grid(2048)
streak=np.clip(field(70,3)*.66+.32*field(202,7)+field(450,13)*.24,.2,2.)
slow=field(7,9)*.38+field(19,22)*.32+field(44,51)*.23
fleck=field(466,448)*.31+grit*.73
wash=.891-.142*streak*np.clip(.75+.36*field(7,6),0,1.45)+slow*.073+fleck*.042
maps('RenderCoat',np.stack((wash,wash*.987,wash*.964),axis=2),fleck*.049+field(136,116)*.036)
mineral=.78+slow*.095+field(156,177)*.057+fleck*.105
maps('DressedStone',np.stack([mineral*.93,mineral*.965,mineral],axis=2),.081*fleck+.055*field(170,146))
