from nature import *
def revolve(slot,cen,profile,rgb,res=56,ribs=0,amp=0.0,droop=0):
 ag=np.linspace(0,2*np.pi,res+1)[None,:]
 s=np.sin(ag);c=np.cos(ag)
 y,r=np.asarray(profile).T[:,:,None]
 R=r*(1+amp*np.cos(ribs*ag))
 X=R*c;Z=R*s
 Y=y+droop*(-y)**2*c
 ps=np.stack([X,Y,Z],axis=-1)
 normals=unit(np.cross(np.gradient(ps,axis=0),np.gradient(ps,axis=1)))
 uv=np.stack(np.meshgrid(np.linspace(.001,.999,res+1),np.linspace(.001,.999,len(profile))),axis=-1)
 idx=np.arange(len(profile)*(res+1)).reshape(len(profile),-1)[:-1,:-1].ravel()
 tri=idx[:,None]+np.array([0,res+1,1,1,res+1,res+2])
 col=np.tile(rgb,(len(profile),res+1,1))
 if ribs:col*=np.clip(1+amp*5*np.cos(ribs*ag),.64,1.25)[:,:,None]
 return piece(slot,ps.reshape(-1,3)+cen,normals.reshape(-1,3),uv.reshape(-1,2),tri.reshape(-1,1),col.reshape(-1,3))
def ring(center,h,r,r2,col):
 profile=[(h+r2*math.sin(k*math.pi/8),r+r2*math.cos(k*math.pi/8)) for k in range(17)]
 return revolve('Bronze',center,profile,col,80)
gold=[.71,.372,.071];old=[.213,.087,.022];red=[.62,.019,.016]
def lamps():
 keep=[p for p in M[27]['primitives'] if p['material'] not in [114,115]]
 for p in keep:
  if p['material'] in [109,110,112]:p['slot']='Granite'
  if p['material'] in [116,117]:p['slot']='Tile'
 for q in range(6):
  a=q*math.pi/3
  base=np.array([3.61*math.cos(a),3.59,-3.61*math.sin(a)])
  prof=[(.228*math.sin(t),.348*math.cos(t)**.91) for t in np.linspace(-1.19,1.19,29)]
  keep.append(revolve('Silk',base,prof,red,144,24,.018))
  for j in [1,-1]:
   keep.append(revolve('Bronze',base,sorted([(j*h,r) for h,r in [(.197,.144),(.214,.166),(.224,.153),(.24,.142),(.248,.116),(.27,.109),(.28,.094),(.293,.07),(.303,.015)]]),gold,64,24,.024))
   for h,r,rd,col in [(.212,.167,.007,old),(.24,.145,.006,gold),(.276,.111,.005,old)]:
    keep.append(ring(base,h*j,r,rd,col))
  keep.append(revolve('Cord',base,[(-.48,.009),(-.292,.009)],red,14))
  keep.append(revolve('Silk',base,[(-.54,.01),(-.49,.066),(-.45,.018),(-.414,.05),(-.37,.009)],red,32,8,.068))
  keep.append(ring(base,-.541,.021,.009,gold))
  for j in range(29):
   ang=math.tau*j/29
   delta=np.array([.018*math.cos(ang),0,.018*math.sin(ang)])
   keep.append(revolve('Cord',base+delta,[(-rng.uniform(.852,.937),.005),(-.709,.005),(-.541,.004)],np.array(red)*rng.uniform(.49,1.0),6))
 M[27]['primitives']=keep
 ps=[M[268]['primitives'][0]]
 ps[0]['slot']='Bronze'
 for p in M[268]['primitives'][1:]:
  k=p['material'];v=arr(p['attributes']['POSITION'])
  for chunk in v.reshape(-1,74 if k==340 else 146,3):
   center=(chunk.max(0)+chunk.min(0))/2
   prof=[(.175*math.sin(a),.145*math.cos(a)) for a in np.linspace(-1.47,1.47,21)]
   ps.append(revolve('Ruby',center,prof,[.415,.026,.02] if k==340 else [.84,.515,.173],48,12,.01))
   ps.append(ring(center,-.147,.084,.009,old))
   ps.append(revolve('Bronze',center,[(-.26,.034),(-.19,.055),(-.145,.086)],old))
 M[268]['primitives']=ps
 make('Handcraft',[27,268])
def box(c,s,col,slot):
 cube=np.array([[i,j,k] for i in [-1,1] for j in [-1,1] for k in [-1,1]])*np.array(s)*.5
 f=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
 points=cube[f]
 norms=unit(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]))
 tri=np.arange(6)[:,None]*4+[0,1,2,0,2,3]
 return piece(slot,points.reshape(-1,3)+np.array(c),np.repeat(norms,4,0),np.tile([[0,0],[1,0],[1,1],[0,1]],(6,1)),tri.reshape(-1,1),col)
def facades():
 for i in [0,1,2,4,5,6,7,10,13,14]:
  m=M[i]; extra=[]
  for p in m['primitives']:
   mat=p['material'];v=arr(p['attributes']['POSITION'])
   if 'glass' not in T[mat]['name'].lower() or len(v)%24:continue
   color=np.tile([.069,.105,.138],(len(v),1))
   for j,g in enumerate(v.reshape(-1,24,3)):
    x,y,z=(g.max(0)+g.min(0))/2
    w,h,d=g.max(0)-g.min(0)
    if not(.59<w<4.2 and .64<h<2.9 and d<.2):continue
    color[j*24:j*24+24]*=rng.uniform(.41,1.57)*np.array([rng.uniform(.8,1.35),1.,rng.uniform(.78,1.13)])
    sign=1 if z>0 else -1
    if i>7 and j%2:continue
    extra.append(box([x,y-h*.5-.039,z+sign*.058],[w+.14,.062,.21],[.31,.295,.264],'Granite'))
    extra.append(box([x,y+h*.5+.026,z+sign*.03],[w+.1,.051,.108],[.36,.345,.303],'Granite'))
    for off in [-w/2,0,w/2]:extra.append(box([x+off,y,z+sign*.038],[.041,h,.074],[.161,.158,.155],'Trim'))
    extra.append(box([x,y+h*.24,z+sign*.049],[w,.029,.061],[.214,.21,.204],'Trim'))
   p['color']=color
  if i<=7:
   q=next((p for p in m['primitives'] if p['material'] in [1,31,32]),None)
   if q:
    v=arr(q['attributes']['POSITION']);xmin,_,zmin=v.min(0);xmax,high,zmax=v.max(0)
    for xx in [xmin+.3,xmax-.3]:
     base=[xx,0,zmin-.158]
     extra.append(revolve('Trim',base,[(.12,.069),(high-.08,.069)],[.414,.383,.315],24))
     for yy in np.arange(.36,high-.1,1.74):
      extra.append(revolve('Trim',base,[(yy,.08),(yy+.08,.08)],[.135,.118,.093],24))
      extra.append(box([xx,yy+.04,zmin-.034],[.112,.043,.244],[.159,.139,.11],'Trim'))
    for xx in [xmin,xmax]:
     for yy in np.arange(1.79,high,3.55):
      extra.append(box([xx+np.sign(xx)*.01,yy,0],[.037,.029,zmax-zmin],[.176,.098,.044],'Trim'))
  m['primitives']+=extra
 make('Facades',[0,1,2,4,5,6,7,10,13,14])
if __name__=='__main__':
 lamps()
 facades()
