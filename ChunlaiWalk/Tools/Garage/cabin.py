"""Metric body, cockpit, hinge assemblies and the authored scissor-door cycle."""
back,hinge=-.674,.79
def form_body(rows):
 for group in [[r for r in rows if r[0][0]<=back],[r for r in rows if r[0][0]>=hinge]]:
  o=strip('Quarter shell',paint,group,True,True)
  for f in o.data.polygons[-2:]:f.use_smooth=False
  if car==2 and group[0][0][0]<0:
   o.data.materials.append(mats['Navy'])
   for f in o.data.polygons:
    if f.center.x<-.81:f.material_index=1
def sample(a,b,n=24):return [a+(b-a)*j/n for j in range(n+1)]
def edge(x,s):
 w,h,z,t=curve(cab,x)
 return (x,s*(t+.019),h-.045)
def belt(x,s):return (x,s*.786,section(x)[2]-.023)
def upper_shell():
 for a,b,k in [(cab[0][0],-.59,'Glass'),(-.59,.305,'Navy' if car==2 else paint),(.305,cab[-1][0],'Tint')]:
  rows=[]
  for x in sample(a,b):
   w,h,z,t=curve(cab,x)
   rows.append([(x,(t+.019)*r,h-.045*r**4) for r in sample(-1,1,18)])
  strip('Crystal' if k=='Tint' else 'Canopy',k,rows)
  if k!='Tint':strip('Headliner','Suede',[[(x,y,z-.035) for x,y,z in row] for row in rows])
 for s in [-1,1]:
  pipe(paint,[edge(x,s) for x in sample(cab[0][0],cab[-1][0],60)],.027,12)
  pipe('Carbon',[(x,y*.992,z-.023) for x,y,z in [edge(x,s) for x in sample(back,hinge)]],.017)
  for a,b in [(cab[0][0],back),(hinge,cab[-1][0])]:
   strip('Buttress',paint if a<0 else 'Carbon',[[edge(x,s),belt(x,s),(x,s*.85,section(x)[1]-.04)] for x in sample(a,b)])
  # A and B pillars have a rubber extrusion on the inside.
  for x in [back,hinge]:
   pipe('Carbon',[edge(x,s),belt(x,s),(x,s*.79,.27)],.033)
   pipe(paint,[edge(x,s),belt(x,s)],.023)
  for i in range(8):
   x=-1.006-i*.086;z=max(curve(cab,x)[1],section(x)[1])+.018
   box('Carbon',(x,s*.279,z),(.046,.53,.021),-.145,.007)
  pipe('Alloy',[(x,s*(curve(cab,x)[3]*.8),curve(cab,x)[1]+.004) for x in sample(-1.57,-.73)],.006)
  for i in range(4):
   x=-1.765-i*.074
   box('Void',(x,s*.35,section(x)[1]+.006),(.041,.48,.012),0,.006)
  # double windshield wipers
  pipe('Carbon',[(x,s*(.12+.44*i/8),curve(cab,x)[1]-.045*((.12+.44*i/8)/(curve(cab,x)[3]+.019))**4+.012) for i,x in enumerate(sample(1.052,.907,8))],.009)
def seats(s):
 y=s*.381
 skin=['Suede','Suede','Saddle'][car]
 insert=['Rosso','Verde','Ivory'][car]
 box('Carbon',(-.136,y,.267),(.625,.511,.148),.05,.058)
 box(skin,(-.078,y,.332),(.52,.413,.11),-.08,.043)
 box('Carbon',(-.398,y,.633),(.115,.494,.708),-.204,.054)
 box(skin,(-.339,y,.642),(.095,.396,.576),-.204,.046)
 for i in range(6):
  z=.437+.063*i
  box(skin,(-.27-.205*(z-.58),y,z),(.053,.308,.061),-.20,.02)
  box('Carbon',(-.234-.205*(z-.58),y,z-.026),(.004,.287,.004))
 for t in [-1,1]:
  v=y+t*.202
  box(skin,(-.099,v,.375),(.515,.098,.151),-.056,.044)
  box(skin,(-.287,v,.601),(.215,.119,.488),-.213,.051)
  pipe(insert,[(.145,v,.427),(.013,v,.449),(-.135,v,.452),(-.178,v,.494),(-.21,v,.629),(-.249,v,.788),(-.309,v,.842),(-.41,v,.908)],.008)
  box('Alloy',(-.31,y+t*.105,.814),(.074,.139,.066),-.2,.021)
  box('Void',(-.266,y+t*.105,.814),(.027,.119,.046),-.2,.014)
  # Harness webbing and clasp
  pipe(insert,[(-.258,y+t*.10,.806),(-.244,y+t*.115,.77),(-.207,y+t*.13,.52),(-.184,y+t*.137,.4)],.012)
 box(skin,(-.413,y,.949),(.155,.298,.226),-.18,.065)
 box(insert,(-.33,y,.961),(.012,.109,.023),-.18,.006)
 box('Tail',(-.166,y-s*.237,.407),(.072,.038,.066),.12,.009)
def cockpit():
 box('Void',(.054,0,.169),(1.515,1.733,.073),0,.018)
 box('Carbon',(-.62,0,.529),(.103,1.58,.727),0,.025)
 box('Carbon',(.622,0,.641),(.335,1.562,.206),.018,.064)
 box('Suede',(.6,0,.743),(.41,1.547,.08),-.062,.034)
 box('Carbon',(.094,0,.381),(1.166,.224,.277),-.075,.062)
 box('Alloy',(.02,0,.519),(.33,.166,.025),-.08,.009)
 box('Void',(.02,0,.531),(.292,.143,.021),-.08,.008)
 box('Chrome',(.076,0,.555),(.05,.114,.021),-.08,.008)
 for i in range(6):
  box('LCD',(.435,.033,.702-.016*i),(.006,.177-.018*i,.005))
 box('Glass',(.443,0,.668),(.013,.298,.155),0,.006)
 for s in [-1,1]:
  seats(s)
  pipe(paint,[(.438,.138*s,.58),(.438,.39*s,.575),(.451,.708*s,.623)],.009)
  for i in range(3):
   box('Chrome',(.31-.04*i,s*.058,.545),(.024,.04,.013),0,.005)
  for y in [.211,.682]:
   ring('Alloy',(.448,s*y,.686),[(-.012,.046),(-.022,.045)],0,24)
   ring('Void',(.426,s*y,.686),[(-.002,.039),(-.003,.039)],0,24)
   for i in range(-2,3):box('Gunmetal',(.42,s*y,.686+i*.012),(.011,.061,.004))
 for i in [-1,0,1]:
  ring('Carbon',(.438,.389+.083*i,.729),[(-.015,.048),(-.025,.045)],0,32)
  ring('LCD',(.407,.389+.083*i,.729),[(-.001,.032),(-.003,.032)],0,32)
  ring('Void',(.402,.389+.083*i,.729),[(-.001,.027),(-.003,.027)],0,32)
 ring('Gunmetal',(.365,.39,.649),[(.079,.047),(-.084,.039)],0,24)
 def steer(t,r=.156):
  return (.283+.027*cos(t),.39+r*sin(t),.652+max(-.128,r*cos(t)))
 pipe('Suede',[steer(t) for t in sample(0,tau,72)],.019,12)
 pipe(paint,[steer(t) for t in sample(-.058,.058,6)],.020,12)
 for t in [pi,pi*.51,-pi*.51]:pipe('Alloy',[(.278,.39,.645),steer(t,.145)],.019,10)
 box('Carbon',(.274,.39,.646),(.054,.17,.095),.12,.025)
 ring('Gold',(.242,.39,.65),[(0,.024),(-.006,.024)],0,24)
 for i in range(2):
  box('Alloy',(.592,.29+.147*i,.297),(.026,.078,.113),-.28,.009)
  for j in range(4):box('Void',(.571+.005*j,.29+.147*i,.269+.019*j),(.008,.066,.006))
def cabin():
 upper_shell();cockpit()
 for s in [1,-1]:
  # Proper rocker, finished tread plate, striker, hinge lugs
  rows=[]
  for x in sample(back,hinge):
   w=section(x)[0]
   rows.append([(x,s*y,z) for y,z in [(.667,.16),(.667,.263),(.77,.272),(w-.049,.249),(w-.008,.202),(w-.009,.161)]])
  strip('Entry sill','Carbon',rows,True,True)
  pipe(paint,[(x,s*(section(x)[0]-.007),.208) for x in sample(back,hinge)],.019)
  box('Alloy',(-.016,s*.782,.268),(.927,.094,.013),0,.006)
  for i in range(3):box(paint,(-.23+.056*i,s*.782,.278),(.041,.078,.005))
  for j in range(6):box('Gunmetal',(.01+.062*j,s*.782,.278),(.042,.068,.005))
  pipe('Tire',[(back,s*.778,.727),(back+.015,s*.77,.297),(back+.058,s*.77,.271),(.708,s*.77,.27),(.782,s*.77,.309),(.782,s*.77,.698)],.015)
  for x in [back,hinge]:
   box('Carbon',(x,s*.854,.499),(.02,.178,.452),0,.009)
  for z in [.54,.66]:
   box('Gunmetal',(.756,s*.835,z),(.095,.086,.074),0,.015)
   ring('Chrome',(.754,s*.898,z),[(-.011,.022),(.01,.022)],1,16)
  pipe('Alloy',[(back,s*.844,.559),(back+.037,s*.844,.559),(back+.037,s*.844,.618),(back,s*.844,.618)],.007)

def make_door(s):
 global parent
 pivot=Vector((.765,s*.91,.66))
 parent=door=empty(name+(' • Scissor L' if s==1 else ' • Scissor R'),pivot,root)
 a,b=back+.009,hinge-.009
 # Character line tapers up through the flanks; double skins close the jambs.
 rows=[]
 for x in sample(a,b,36):
  w,h,f,l=section(x);u=(x-a)/(b-a)
  z=.244+.014*cos(pi*u)
  t=sin(pi*u)
  row=[(.773,.282),(.82,.263),(w-.034,z),(w-.012,z+.012),(w-.012-.033*t,.339),(w-.008-.034*t,.409),(w-.002-.018*t,.463+.152*u),(w+.011,.503+.146*u),(w+.006,f-.065),(w-.008,f-.032),(w*.936,f-.011),(w*.866,f-.003),(.791,f-.016),(.769,f-.037),(.764,.557),(.764,.299)]
  rows.append([(x,s*y,z) for y,z in row])
 skin=strip('Scissor • outer pressing',paint,rows,True,True)
 for p in skin.data.polygons[-2:]:p.use_smooth=False
 pipe('Carbon',[r[2] for r in rows],.006)
 pipe('Carbon',[r[12] for r in rows],.012)
 for r in [rows[0],rows[-1]]:pipe('Carbon',r[2:13],.005)
 glass=[]
 for x in sample(a,b,36):
  p=Vector(belt(x,s));q=Vector(edge(x,s));q.z-=.02
  glass.append([p.lerp(q,u)+Vector((0,s*.016*sin(pi*u),0)) for u in sample(0,1,6)])
 strip('Frameless side window','Tint',glass)
 for points in [glass[0],glass[-1],[row[-1] for row in glass]]:pipe('Carbon',points,.011)
 pipe('Chrome' if car==2 else 'Gunmetal',[Vector(row[0])+Vector((0,s*.009,.015)) for row in glass],.006)
 # Interior card, pull recess, latch, accent, controls and speaker
 box('Carbon',(.029,s*.748,.495),(1.366,.061,.423),0,.03)
 box('Saddle' if car==2 else 'Suede',(.036,s*.711,.516),(1.242,.034,.281),0,.016)
 pipe(paint,[(-.562,s*.689,.572),(-.228,s*.688,.58),(.167,s*.688,.631),(.566,s*.688,.646)],.009)
 box('Void',(.064,s*.688,.523),(.381,.038,.077),-.055,.017)
 pipe('Alloy',[(-.125,s*.674,.492),(-.058,s*.636,.556),(.174,s*.64,.578),(.235,s*.675,.593)],.019,10)
 box('Carbon',(-.116,s*.665,.423),(.655,.115,.062),-.03,.023)
 for i in range(2):box('Gunmetal',(.081+.051*i,s*.642,.468),(.038,.045,.007))
 for r,k in [(.092,'Alloy'),(.084,'Void'),(.077,'Gunmetal'),(.061,'Carbon'),(.033,'Void')]:
  y=.697-.22*(.1-r)
  ring(k,(.465,s*y,.458),[(-.007,r),(.007,r)],1,32)
 box('Tail',(-.532,s*.709,.35),(.074,.014,.027),0,.006)
 # exterior mirror and indicator
 pipe('Carbon',[(.606,s*.805,.764),(.632,s*.909,.834),(.606,s*1.016,.863)],.022,12)
 box('Carbon',(.586,s*1.07,.865),(.187,.225,.072),.074,.034)
 box(paint,(.587,s*1.07,.895),(.189,.221,.075),.14,.036)
 box('Glass',(.491,s*1.068,.89),(.015,.162,.063),.14,.007)
 pipe('Led',[(.66,s*.996,.875),(.682,s*1.09,.869),(.652,s*1.159,.864)],.005)
 box('Void',(-.357,s*(section(-.357)[0]+.018),.659),(.167,.018,.041),0,.009)
 box('Alloy',(-.354,s*(section(-.357)[0]+.031),.664),(.139,.014,.017),0,.006)
 # Distinct recessed side blades on the moving panel.
 def side(x,z,dy=.024):return (x,s*(section(x)[0]+dy),z)
 outline=[[(-.643,.739),(-.604,.453),(-.494,.475),(-.09,.628),(-.36,.698)],[(-.645,.724),(-.598,.296),(-.478,.302),(.18,.593),(-.302,.636)],[(-.637,.72),(-.593,.335),(-.49,.302),(-.264,.343),(-.43,.592)]][car]
 panel('Void',[side(x,z) for x,z in outline],'Intake',(0,-s*.019,0))
 pipe(paint if car!=2 else 'Navy',[side(x,z,.041) for x,z in outline[:4]],.017)
 if car==0:pipe(paint,[side(-.638,.56,.043),side(-.435,.578,.043),side(-.103,.631,.041)],.018)
 if car==1:pipe('Carbon',[side(-.623,.691,.04),side(-.471,.354,.039),side(.35,.269,.016)],.023)
 if car==2:pipe('Chrome',[side(x,.235,.006) for x in sample(-.658,.72)],.014)
 # A telescoping shaft mates with the chassis guide as the hinge clears the sill.
 ring('Alloy',pivot,[(-s*.218,.023),(s*.001,.023)],1,24)
 ring('Carbon',pivot,[(-s*.059,.034),(s*.003,.034)],1,24)
 pipe('Gunmetal',[(.765,s*.903,.66),(.728,s*.851,.607),(.713,s*.824,.477)],.02,12)
 for p in door.children:p.location-=pivot
 parent=root
 return door
def aero():
 for s in [-1,1]:
  # Undercut diffuser, vent blades and inset stop lamps
  panel('Carbon',[(-L-.024,s*y,z) for y,z in [(.037,.179),(.052,.139),(.841,.149),(.889,.252),(.841,.228)]],'Lower valance',(.091,0,0))
  pipe('Gunmetal',[(-L-.035,s*y,z) for y,z in [(.049,.155),(.713,.156),(.838,.2),(.88,.279)]],.011)
  for j in range(4):
   box('Gunmetal',(-L-.022,s*.81,.309+j*.021),(.018,.117,.008))
  pipe('Carbon',[(x,s*.962,z) for x,z in [(-L+.36,.169),(-L+.24,.218),(-L+.18,.285)]],.018)
  box('Tail',(-L-.027,s*.302,.734),(.018,.22,.013),0,.005)
  if car==2:
   cc=[(-.68,.235),(-.821,.326),(-.925,.535),(-.927,.738),(-.85,.899),(-.664,1.068),(-.41,1.172),(-.13,1.212),(.3,1.2)]
   pipe('Chrome',[(x,s*(section(x)[0]+.018-max(z-.725,0)*.87),z) for x,z in cc],.022,12)
  else:
   # Deep vertical cheek leading into the engine duct.
   panel('Carbon',[(x,s*(section(x)[0]+.016),z) for x,z in [(-.91,.756),(-.88,.467),(-.685,.356 if car else .452),(-.685,.741)]],'Duct wall',(0,-s*.019,0))
   for j in range(4):
    x=-.868+j*.046
    pipe('Gunmetal',[(x,s*(section(x)[0]+.028),.467),(x-.019,s*(section(x)[0]+.028),.732)],.008)
   pipe(paint,[(x,s*(section(x)[0]+.013),z) for x,z in [(-.905,.74),(-.892,.46),(-.691,.347 if car else .444)]],.016)
  # Hood extractor panels and louvres
  if car!=2:
   x0=[1.35,1.49][car];y0=[.324,.405][car]
   strip('Extractor','Carbon',[[deck(x,s*(y+.145*(x-x0)),.007) for y in [y0-.077,y0+.077]] for x in sample(x0,x0+.32,10)])
   for x in sample(x0+.025,x0+.293,5):
    pipe('Gunmetal',[deck(x,s*(y+.145*(x-x0)),.016) for y in [y0-.065,y0+.065]],.008)
  else:
   pipe('Navy',[deck(x,.038*s,.004) for x in sample(1.21,L)],.012)
  # Rear naca recesses, stacked fins and a dense hexagonal mesh
  for j in range(8):
   y=.135+j*.059
   box('Gunmetal',(-L-.027,y*s,.377),(.041,.014,.067),.2)
  for j in range(14):
   for row in range(2):
    y=.286+.038*j+.019*(row%2);z=.47+.034*row
    if car==0 and y>.54:continue
    pipe('Gunmetal',[(-L-.024,s*(y+.021*cos(t)),z+.021*sin(t)) for t in sample(pi/6,pi/6+tau,6)],.0026,5)
  for j in range(3):
   pipe('Carbon',[(x,y*s,.145+j*.028) for x,y in [(L-.19,.932),(L-.057,.922),(L+.019,.805)]],.011)
  for j in range(2):
   pipe('Carbon',[(x,s*(section(x)[0]+.004),.161+j*.022) for x in sample(-.891,.86)],.012)
 # Sweep the bumper corners back. Subdivide long cross-car edges before bending.
 for ob in list(root.children):
  if ob.type!='MESH' or not any(abs(v.co.x)>L-.43 for v in ob.data.vertices):continue
  bm=bmesh.new();bm.from_mesh(ob.data)
  for _ in range(4):
   edges=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)>.132 and max(abs(v.co.x) for v in e.verts)>L-.46]
   if not edges:break
   bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
  for v in bm.verts:
   x,y,z=v.co
   t=min(1,max(0,(abs(x)-L+.45)/.44));u=t*t*(3-2*t)
   v.co.x-=copysign(u*abs(y)**2.6*([.27,.23,.19][car] if x>0 else .135),x)
  bm.to_mesh(ob.data);bm.free();ob.data.update()
def animate():
 sc.frame_start=1;sc.frame_end=73;sc.render.fps=30
 for i,doors in enumerate(rigs):
  for side,obj in zip([1,-1],doors):
   obj.rotation_mode='XYZ'
   for frame in range(1,74):
    t=max(0.,min(1.,(frame-1)/27.,(73-frame)/27.))
    u=t*t*(3-2*t)
    k=min(1.,t*3.0);k=k*k*(3-2*k)
    obj.location=(.765,side*(.91+.134*k),.66)
    obj.rotation_euler=(radians(-side*11*u),radians([66,74,69][i]*u),radians(-side*12*u))
    obj.keyframe_insert(data_path='location',frame=frame)
    obj.keyframe_insert(data_path='rotation_euler',frame=frame)
 for f,n in [(1,'Closed'),(28,'Open'),(46,'Close'),(73,'Latched')]:sc.timeline_markers.new(n,frame=f)
 sc.frame_set(1)

