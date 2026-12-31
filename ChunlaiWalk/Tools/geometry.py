"""Convert the v30 glTF into UE import batches. Keep the authoring model untouched."""
import numpy as np, os, sys, math, re
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
out=Path('ChunlaiWalk/Tools/Source')
out.mkdir(exist_ok=True)
import json,collections,struct
f=open('Chunlai/Render/Chunlai-30.glb','rb')
f.seek(12)
g=json.loads(f.read(int.from_bytes(f.read(4),'little')+4)[4:])
M,N,A,T=g['meshes'],g['nodes'],g['accessors'],g['materials']

f.seek(8,1)
buf=f.read()
def arr(i):
 a=A[i]; v=g['bufferViews'][a['bufferView']]
 d={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]
 return np.frombuffer(buf,d,count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def make(file,ids):
 raw=bytearray()
 doc=dict(asset=dict(version='2.0'),accessors=[],bufferViews=[],meshes=[],nodes=[],scene=0,scenes=[dict(nodes=[])],materials=[])
 slots={}
 def access(a,idx=False):
  a=np.ascontiguousarray(a,dtype='u4' if idx else 'f4')
  item=dict(bufferView=len(doc['bufferViews']),componentType=5125 if idx else 5126,count=len(a),type='SCALAR' if idx else 'VEC'+str(a.shape[1]))
  if not idx and a.shape[1]==3:item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  doc['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=a.nbytes))
  doc['accessors'].append(item)
  raw.extend(a.tobytes())
  return len(doc['accessors'])-1
 for i in ids:
  m=M[i]; groups=collections.defaultdict(list)
  rng=np.random.default_rng(i)
  for p in m['primitives']:
   k=p['material'];t=T[k];s=t['name'].lower()
   mat=t.get('pbrMetallicRoughness',{})
   color=np.array(mat.get('baseColorFactor',[1,1,1,1])[:3])
   tex=mat.get('baseColorTexture',{}).get('index')
   group={4:'Stone',7:'Plaster',10:'Rock',13:'Stone',16:'Paving',19:'Grass',22:'Road',3:'Window'}.get(tex,'Plain')
   if ('leaf' in s or s in ['cedar','fern','fern2','c28_green','c29_lime','c29_pine','moss15','sap15']):group='Leaf'
   if 'wood' in s or 'teak' in s or 'bark' in s: group='Timber'
   if 'glass' in s or k in [335,336]:group='Window'
   if 'sunflower' in s or k==334:color=color*.73+[.085,.06,.054]
   if k in (348,):group='Paving';color=np.array([.40,.42,.435])
   if k in (310,341,326) and i in [266,271,272]:group='Brick'
   if k in (316,343,325,323,317,339,333,337):group='Rock'
   if k in (109,110,112):group='Rock';color=color*.72+[.105,.09,.064]
   if group=='Window':color=np.array([.055,.091,.117])
   if group=='Leaf':color=color*np.array([.57,.70,.65])
   att=p['attributes'];x=arr(att['POSITION']);n=arr(att['NORMAL']);tri=arr(p['indices']).ravel()
   if 'TEXCOORD_0' in att:uv=arr(att['TEXCOORD_0'])
   else:
    uv=np.where((np.abs(n[:,1:2])>.62),x[:,[0,2]],np.column_stack((np.where(abs(n[:,0])>.65,x[:,2],x[:,0]),-x[:,1])))/3.4
    if group=='Timber':uv=uv*[4.0,1.05]
    if group=='Brick':uv=uv*1.94
   rgba=np.ones((len(x),4),'f4');rgba[:,:3]=color
   if group=='Leaf':
    rgba[:,:3]*=(.77+.17*np.sin(x[:,0]*4+x[:,1]*3.6+x[:,2]*1.2)+.32*rng.random(len(x)))[:,None]
   if group=='Brick':
    rgba[:,:3]*=(.86+.22*np.sin(np.floor(x[:,0]*3.0)*11+np.floor(x[:,2]*3.1)*7))[:,None]
   group=p.get("slot",group)
   if "color" in p:rgba[:,:3]=p["color"]
   groups[group].append((x,n,uv,rgba.clip(.001,1),tri))
  name='CL%03d'%i
  prim=[]
  for group,pieces in groups.items():
   if group not in slots:
    slots[group]=len(slots)
    doc['materials'].append(dict(name='Slot'+group,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.68)))
   x,n,uv,rgba=[np.concatenate([q[j] for q in pieces]) for j in range(4)]
   indices=np.concatenate([q[4].astype('u4')+int(offset) for offset,q in zip(np.cumsum([0]+[len(q[0]) for q in pieces]),pieces)])
   prim.append(dict(attributes=dict(POSITION=access(x),NORMAL=access(n),TEXCOORD_0=access(uv),COLOR_0=access(rgba)),indices=access(indices,True),material=slots[group]))
  doc['scenes'][0]['nodes'].append(len(doc['nodes']))
  doc['nodes'].append(dict(name=name,mesh=len(doc['meshes'])))
  doc['meshes'].append(dict(name=name,primitives=prim))
 doc['buffers']=[dict(byteLength=len(raw))]
 data=json.dumps(doc,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4)
 with open(out/(file+'.glb'),'wb') as fo:
  fo.write(struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(raw),len(data),0x4e4f534a))
  fo.write(data);fo.write(struct.pack('<II',len(raw),0x004e4942));fo.write(raw)
 print(file,len(ids),len(raw),flush=True)

