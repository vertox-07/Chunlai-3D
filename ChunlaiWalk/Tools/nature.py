from geometry import *
import geometry
rng=np.random.default_rng(919)
cache={}
original=arr
geometry.arr=lambda k:cache[k] if isinstance(k,str) else original(k)
def unit(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def piece(slot,x,n,uv,idx,color):
 key=str(len(cache))
 for k,v in zip('pnti',(x,n,uv,idx)):cache[key+k]=np.array(v,dtype='u4' if k=='i' else 'f4')
 return dict(material=0,slot=slot,color=np.array(color),attributes=dict(POSITION=key+'p',NORMAL=key+'n',TEXCOORD_0=key+'t'),indices=key+'i')
def leaves(start,direction,width,normal,color,length,spread):
 # Blade made of a bent central vein, curled edges and a downturned apex.
 axis=unit(direction); side=unit(width); normal=unit(normal)
 count=len(start)
 section=np.array([[0,0],[.21,-.7],[.44,-1],[.72,-.74],[1,0],[.72,.74],[.44,1],[.21,.7],[.42,0]])
 t=section[:,0][None,:,None]; b=section[:,1][None,:,None]
 bend=rng.uniform(-.21,.18,(count,1,1))
 pos=start[:,None,:]+length[:,None,:]*(axis[:,None,:]*t+normal[:,None,:]*(bend*t*t+.057*np.sin(t*np.pi)+b*b*.043))+side[:,None,:]*b*spread[:,None,:]
 norms=unit(normal[:,None,:]+side[:,None,:]*(-b*.27)-axis[:,None,:]*(2*bend*t+.11*np.cos(np.pi*t)))
 uv=np.tile(np.column_stack([section[:,1]*.485+.5,section[:,0]*.99+.005]),(count,1))
 ix=(np.arange(count)[:,None,None]*9+np.array([[j,(j+1)%8,8] for j in range(8)])).reshape(-1,1)
 albedo=color[:,None,:]*(.68+t*.47+abs(b)*.09)
 return piece('Botanical',pos.reshape(-1,3),norms.reshape(-1,3),uv,ix,albedo.reshape(-1,3))
def trees():
 for i in range(36,42):
  p=M[i]['primitives']
  keep=[p[0]]
  for group,q in enumerate(p[1:]):
   v=arr(q['attributes']['POSITION']).reshape(-1,7,3)
   start=v[:,0];old=v[:,3]-start
   origin=start+old*.06
   d=unit(old)
   n=unit(np.cross(old,v[:,5]-v[:,1]))
   n=np.where(n[:,1:2]<0,-n,n)
   size=np.linalg.norm(old,axis=1,keepdims=True)
   size=np.clip(size*.67,.064,.169)
   for j in range(2):
    f=unit(d+rng.normal(0,.17 if j==0 else .55,d.shape))
    w=unit(np.cross(n+rng.normal(0,.29,d.shape),f))
    no=unit(np.cross(f,w)+unit(start-[0,5.7,0])*.43)
    co=np.array([[.061,.141,.026],[.105,.177,.039],[.036,.093,.016]][group])
    co=co*rng.uniform(.48,1.32,(len(v),1))*np.clip(.54+start[:,1:2]*.09,.45,1.38)
    co*=np.array([.85+.2*(i%3),1,1.18])
    ln=size*rng.uniform(.72,1.13,(len(v),1))
    keep.append(leaves(origin+old*(.19*j),f,w,no,co,ln,ln*rng.uniform(.175,.279,(len(v),1))))
  M[i]['primitives']=keep
 make('BotanicalTrees',range(36,42))
def shrubs():
 for i in range(5):
  n=222;l=6
  a=rng.uniform(0,6.283,(n,1));h=rng.uniform(-.96,1.,(n,1));r=np.sqrt(1-h*h)
  out=np.hstack([r*np.cos(a),h,r*np.sin(a)])
  orign=out*rng.uniform(.72,1.11,(n,1))
  axis=unit(out+[0,.58,0]+rng.normal(0,.36,out.shape))
  arm=unit(np.cross(axis,[0,1,0]))
  seq=np.arange(l)[None,:,None]
  org=(orign[:,None,:]+axis[:,None,:]*(seq-2.5)*.077).reshape(-1,3)
  f=unit((axis[:,None,:]*.8+arm[:,None,:]*np.cos(seq*2.94)+rng.normal(0,.27,(n,l,3))).reshape(-1,3))
  w=unit(np.cross(rng.normal(0,.38,f.shape)+[0,1,0],f))
  no=unit(np.cross(f,w)+np.repeat(out,l,axis=0)*.63+[0,.27,0])
  length=rng.uniform(.14,.266,(len(f),1))
  color=np.array([[.039,.119,.035],[.024,.079,.046],[.052,.137,.034],[.068,.125,.034],[.212,.30,.044]][i])
  co=color*rng.uniform(.49,1.45,(len(f),1))*np.clip(.85+org[:,1:2]*.4,.35,1.37)
  M.append(dict(name='Habit',primitives=[leaves(org,f,w,no,co,length,length*rng.uniform(.205,.30,(len(f),1)))]))
 make('BotanicalShrubs',range(273,278))
if __name__=='__main__':
 shrubs();trees()
