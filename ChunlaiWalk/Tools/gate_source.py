"""Run with NumPy alongside geometry.py and the original v30 glTF."""
from geometry import *
# Keep every non-water part and the original nozzle positions.
q=next(q for q in M[69]['primitives'] if q['material']==122)
v=arr(q['attributes']['POSITION']).reshape(33,-1,3)
nozzles=(v.min(1)+v.max(1))*.5
(out/'Nozzles.json').write_text(json.dumps([[round(float(x)*100,3),round(float(z)*100,3),43.] for x,y,z in nozzles]))
for i in [69,208]:
 mesh=M[i]
 mesh['primitives']=[q for q in mesh['primitives'] if q['material'] not in (190,191)]
 for q in mesh['primitives']:
  if q['material']==278:q['slot']='Basin'
  if q['material']==270:q['slot']='Lamp'
  if q['material'] in (122,123):q['slot']='Metal'
make('GateDry',[69,208])
