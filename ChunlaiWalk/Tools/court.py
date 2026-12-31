from architect import *
ground=[]
for x in [57,66,73,82,91]:
 z=-37.11
 ground.append(box([x,.035,z],[1.38,.09,1.36],[.086,.053,.029],'Rock'))
 for sign in [-1,1]:
  for j in range(3):
   ground.append(box([x+sign*.728,.065,z+.44*(j-1)],[.137,.16,.437],[.367,.337,.291],'Granite'))
   ground.append(box([x+.53*(j-1),.065,z+sign*.731],[.527,.16,.135],[.367,.337,.291],'Granite'))
for i in range(48):
 ground.append(box([55.8+i*.971,.018,-35.259],[.966,.058,.166],[.149,.15,.137],'Granite'))
 for k in range(5):
  ground.append(box([55.8+i*.971+(k-2)*.191,.05,-35.26],[.117,.008,.046],[.02,.022,.021],'Trim'))
# two expansion joints, long pavement panels
for i in range(0,57):
 x=48.36+i*.97
 for j in range(6):
  z=-35.38-j*.913
  if (z<-36 and z>-38.35) and any(abs(x-a)<1.16 for a in [57,66,73,82,91]):continue
  ground.append(box([x,.008,z],[.962,.039,.907],np.array([.376,.359,.333])*rng.uniform(.88,1.11),'Granite'))
for i in range(39):
 for j in [-1,1]:
  ground.append(box([62.84+.692*i,.191,-42+j*1.88],[.688,.048,.221],[.41,.39,.357],'Granite'))
# Curved blades in clumps, long and short patches.
sprays=[]
def blades(centre,height,num):
 n=len(centre)
 start=np.repeat(centre,num,axis=0)+rng.uniform([-0.028,0,-.028],[.028,0,.028],(n*num,3))
 h=np.repeat(height,num,axis=0)*rng.uniform(.51,1.23,(n*num,1))
 t=rng.uniform(0,2*math.pi,(n*num,1))
 d=np.hstack([np.sin(t),t*0,np.cos(t)])
 w=np.hstack([np.cos(t),t*0,-np.sin(t)])*h*rng.uniform(.032,.084,(n*num,1))
 p=start+[0,1,0]*h*.61+d*h*.18
 end=p+[0,1,0]*h*rng.uniform(.06,.47,(n*num,1))+d*h*rng.uniform(.24,.67,(n*num,1))
 v=np.stack([start-w,start+w,p-w*.72,p+w*.72,end],axis=1)
 norm=unit(np.repeat(unit(d+[0,1,0]*rng.uniform(.35,1.55,(len(d),1))),5,axis=0))
 uv=np.tile([[0,0],[1,0],[.15,.65],[.85,.65],[.5,1]],(len(h),1))
 tri=(np.arange(len(h))[:,None]*5+[0,1,2,2,1,3,2,3,4]).reshape(-1,1)
 col=np.array([.106,.185,.048])*rng.uniform(.5,1.21,(len(h),1))*rng.uniform([.64,.75,.57],[1.24,1.18,1.09],(len(h),3))
 colors=(col[:,None,:]*np.array([.36,.36,.97,1.,1.68])[None,:,None]).reshape(-1,3)
 sprays.append(piece('Botanical',v.reshape(-1,3),norm,uv,tri,colors))
pts=rng.uniform([62.8,.273,-43.7],[89.2,.274,-40.3],(12000,3))
blades(pts,.123+.039*np.sin(pts[:,0:1]*4)+.03*np.cos(pts[:,2:3]*5),5)
for x in [57,66,73,82,91]:
 pts=rng.uniform([x-.61,.071,-37.72],[x+.61,.075,-36.50],(180,3))
 blades(pts,rng.uniform(.12,.29,(len(pts),1)),7)
M.append(dict(name='Court',primitives=ground))
M.append(dict(name='Turf',primitives=sprays))
make('Court',[273,274])
