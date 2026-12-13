"""Production scene construction. Each plate has a camera-space coordinate system.
All animation is baked to editable transforms, material keys and shapes. No drivers."""
import bpy as b, math as m, random as r, sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
r.seed(914)
import tempfile
# Read packed sources in a new scratch directory. Run in a NEW background session.
args=sys.argv[sys.argv.index('--')+1:]
if len(args)!=2: raise SystemExit('Provide study number and a new destination directory')
S=int(args[0])
if not 2<=S<=5:raise SystemExit('Study 02–05 expected')
out=Path(args[1]).resolve()
out.mkdir(parents=True,exist_ok=False)
src=next((Path(__file__).resolve().parents[1]/'scenes').glob(f'{S:02d}-*.blend'))
b.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
tmp=tempfile.TemporaryDirectory()
base=web=Path(tmp.name)
for im in b.data.images:
 if im.packed_file:
  p=base/Path(im.name).name
  p.write_bytes(im.packed_file.data)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name=['','','02   /   The apothecary','03   /   The crossing','04   /   The keeper','05   /   Afterimage'][S]
s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=12;c.use_denoising=False;c.use_adaptive_sampling=False;c.max_bounces=1;c.transparent_max_bounces=24;c.use_light_tree=False
s.render.threads_mode='FIXED';s.render.threads=6;s.render.fps=24;s.frame_start=1;s.frame_end=288
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.film_transparent=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=20;s.render.use_persistent_data=True
s.render.filepath=f'//review/{S:02d}/';s.view_settings.view_transform='Standard';s.render.dither_intensity=.55
s.world=b.data.worlds.new('Blue hour');s.world.color=(.002,.002,.007)
X=0
def group(name):
 global g
 g=b.data.collections.new(name);s.collection.children.link(g)
def obj(name,data=None,par=None):
 o=b.data.objects.new(name,data);g.objects.link(o)
 if par:o.parent=par
 return o
def key(o,attr,f,val):
 setattr(o,attr,val);o.keyframe_insert(data_path=attr,frame=f)
def lin(o):
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
def mark(f,name):s.timeline_markers.new(name,frame=f)
def pos(u,v,z=0):return (X+(u-.5)*9,(.5-v)*16,z)
def rgb(h):
 return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/(255*12.92) for v in bytes.fromhex(h))+(1,)
def mesh(name,vs,fs,mat=None,uv=None,par=None):
 d=b.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();o=obj(name,d,par)
 if mat:d.materials.append(mat)
 if uv:
  l=d.uv_layers.new(name='Plate')
  for loop in d.loops:l.data[loop.index].uv=uv[loop.vertex_index]
 return o
def quad(name,left,top,right,bottom,mat,z=0,angles=(0,0,1,1),par=None):
 u,v,w,h=angles
 return mesh(name,[(left,top,z),(left,bottom,z),(right,bottom,z),(right,top,z)],[(0,1,2,3)],mat,[(u,1-v),(u,1-h),(w,1-h),(w,1-v)],par)
def shader(name):
 mat=b.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();link=mat.node_tree.links.new
 def node(kind,x=0,y=0):
  a=n.new('ShaderNode'+kind);a.location=(x,y);return a
 target=node('OutputMaterial',850);emit=node('Emission',380)
 link(emit.outputs[0],target.inputs[0])
 return mat,node,link,target,emit
def solid(name,h,p=1):
 mat,nd,l,st,e=shader(name);e.inputs[0].default_value=rgb(h);e.inputs[1].default_value=p;mat.diffuse_color=rgb(h)
 return mat
def power(e,ks):
 q=e.inputs[1]
 for f,v in ks:key(q,'default_value',f,v)
def tex(name,file,ks=[],alpha=False):
 mat,nd,l,st,e=shader(name)
 t=nd('TexImage',-150);t.image=b.data.images.load(str(file),check_existing=True);t.extension='EXTEND';t.interpolation='Linear'
 l(t.outputs[0],e.inputs[0]);power(e,ks)
 if alpha:
  mix=nd('MixShader',620);tr=nd('BsdfTransparent',380,-170)
  l(t.outputs[1],mix.inputs[0]);l(tr.outputs[0],mix.inputs[1]);l(e.outputs[0],mix.inputs[2]);l(mix.outputs[0],st.inputs[0])
 return mat
def plate(name,file,ks=[]):return quad(name,X-4.5,8,X+4.5,-8,tex(name,file,ks))
def curve(name,points,width,mat,par=None,radii=None):
 d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=width;d.bevel_resolution=1;d.resolution_u=2
 p=d.splines.new('POLY');p.points.add(len(points)-1)
 for i,(q,v) in enumerate(zip(p.points,points)):
  q.co=(*v,1)
  if radii:q.radius=radii[i]
 d.materials.append(mat);return obj(name,d,par)
def add(nt,l,st,e):
 a=nt('AddShader',620,20);l(nt('BsdfTransparent',350,220).outputs[0],a.inputs[0]);l(e.outputs[0],a.inputs[1]);l(a.outputs[0],st.inputs[0])
def pool(name,u,v,w,h,color,ks,z=.2,angle=0,travel=[],sharp=2.5):
 mat,nd,l,st,e=shader(name);add(nd,l,st,e)
 coord=nd('TexCoord',-900);d=nd('VectorMath',-660);d.operation='DISTANCE';d.inputs[1].default_value=(.5,.5,0)
 l(coord.outputs['UV'],d.inputs[0]);fall=nd('Math',-450);fall.operation='MULTIPLY_ADD';fall.inputs[1].default_value=-2;fall.inputs[2].default_value=1;fall.use_clamp=True
 l(d.outputs[1],fall.inputs[0]);pow=nd('Math',-240);pow.operation='POWER';pow.inputs[1].default_value=sharp;l(fall.outputs[0],pow.inputs[0])
 tint=nd('VectorMath',-20);tint.operation='SCALE';tint.inputs[0].default_value=rgb(color)[:3];l(pow.outputs[0],tint.inputs['Scale']);l(tint.outputs[0],e.inputs[0])
 if isinstance(ks,list):power(e,ks)
 else:e.inputs[1].default_value=ks
 o=quad(name,-w/2,h/2,w/2,-h/2,mat);o.location=pos(u,v,z);o.rotation_euler.z=angle
 for f,a,c in travel:key(o,'location',f,pos(a,c,z))
 return o
def glint(u,v,fc,size=1,tone='ffa33c',z=.28,angle=.15):
 for w,h,p,a in [(1.7,1.5,1.1,0),(2.1,.07,5,angle),(.08,1.11,4,angle),(.24,.24,9,0)]:
  pool('Dancing reflection',u,v,w*size,h*size,tone,[(fc-14,0),(fc-3,p*.15),(fc,p),(fc+4,p*.38),(fc+21,0)],z,a)
def motes(name,n,bounds,z,period,hue,lo=.008,hi=.021,wind=1):
 mat=solid(name,hue,1.42)
 for i in range(n):
  x=r.uniform(bounds[0],bounds[1]);y=r.uniform(bounds[2],bounds[3]);zz=r.uniform(*z)
  size=r.uniform(lo,hi);scale=r.uniform(.7,1.6);off=r.random()*6
  o=mesh(name,[(cos(a*pi/3),sin(a*pi/3),0) for a in range(6)],[tuple(range(6))],mat)
  for f in range(period[0]-4,period[1]+29,24):
   t=(f-period[0])/24
   key(o,'location',f,Vector(pos(x,y,zz))+Vector((wind*(.21*t*scale+.28*sin(t+off)),.16*t+.41*cos(t*.6+off),.52*sin(t*1.37+off))))
   sc=size*(.65+.36*sin(t*1.68+off));key(o,'scale',f,(sc,sc,sc))
def cam(path):
 for f,u,v,zoom,deg in path:
  key(C,'location',f,pos(u,v,25/zoom));key(C,'rotation_euler',f,(0,0,deg*pi/180))
def linear_range(o,frames):
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:
   if int(k.co.x) in frames:k.interpolation='CONSTANT'
def switch(start,name):
 global X
 X=40;mark(start,name)
def rain(p,q,xlo,xhi,ylo,yhi,depth,count,velocity,drift,dist=.19):
 mat,nd,l,st,e=shader('Rain · fine silver');add(nd,l,st,e);e.inputs[0].default_value=rgb('85caff');e.inputs[1].default_value=.29
 # Periodic, physical streaks sliding down independent planes of depth
 for layer in range(3):
  t=(q-p)/24;vel=velocity*(1+.24*layer)
  vs=[];fs=[]
  for _ in range(count):
   x=r.uniform(xlo-drift*t,xhi); y=r.uniform(ylo,yhi+t*vel); z=r.uniform(*depth)
   du=dist*r.uniform(.47,1.16);w=r.uniform(.003,.012);j=len(vs)
   vs.extend([(x,y,z),(x+du*drift/vel+w,y-du,z),(x+du*drift/vel-w,y-du,z)]);fs.append((j,j+1,j+2))
  o=mesh('Rain | depth '+str(layer),vs,fs,mat);key(o,'location',p,(X,0,0));key(o,'location',q,(X+drift*t,-t*vel,0));lin(o)
def bundle(i,u,v,width,z,begin,end,sway):
 crop=[(.001,.219,.112),(.220,.493,.358),(.494,.741,.613),(.742,1,.864)][i]
 a,d,p=crop;h=width/(d-a)*2/3
 mat=tex('Botanical · '+str(i+1),web/'bundles.png',[(begin,.75),(end,.98)],True)
 # Irregular edge follows the two outer clusters where leaves touch
 o=quad('Hanging herbs %02d'%(i+1),width*(a-p)/(d-a),h*.182,width*(d-p)/(d-a),-h*.818,mat,0,(a,0,d,1))
 o.location=pos(u,v,z)
 for f in range(begin-5,end+14,10):
  t=f/24;key(o,'rotation_euler',f,(.03*cos(t*2+i),.11*sin(i+t*1.6),sway*(.72*cos(2.1*t+i*.57)+.28*sin(3.8*t+2*i))))
 return o
def leaf(name,path,color='d53716'):
 # Folded, tapered maple. Seven hand-shaped lobes with separate veins and a bent stem
 a,bm,c,d=[solid(name+h,h) for h in (color,'982024','ff6230','53192b')];pivot=obj(name)
 pts=[];fac=[]
 for i,(deg,radius,wd) in enumerate([(-120,.52,.119),(-76,.84,.186),(-39,.94,.19),(0,1.14,.202),(39,.94,.19),(76,.84,.186),(120,.52,.119)]):
  an=m.radians(deg)
  def rel(u,t,z):
   return (t*sin(an)*radius+u*cos(an)*wd,t*cos(an)*radius-u*sin(an)*wd,z-.14*t*t+.077*cos(an)*t)
  j=len(pts);ts=[0,.26,.42,.47,.64,.66,.81,1]
  for k,(t,w) in enumerate(zip(ts,[0,.74,1,.79,.95,.63,.49,0])):
   for wv in (-w,0,w):pts.append(rel(wv,t,-abs(wv)*.105))
   if k:
    for a1 in (0,1):
     p0=j+3*(k-1)+a1;fac.append((p0,p0+1,p0+4,p0+3))
  curve('Gold rib',[rel(0,t,.009) for t in ts],.011,c,pivot,[1,.85,.75,.65,.55,.4,.22,.03])
 blade=mesh(name+'  /  lamina',pts,fac,a,par=pivot);blade.data.materials.append(bm)
 for f in blade.data.polygons:f.material_index=f.index%2
 curve('Stem',[(0,0,-.01),(.03,-.3,-.08),(-.11,-.69,-.11)],.024,d,pivot,[1,.88,.35])
 for f,u,v,z,scale,ax,ay,az in path:
  key(pivot,'location',f,pos(u,v,z));key(pivot,'scale',f,(scale,)*3);key(pivot,'rotation_euler',f,(ax,ay,az))
 return pivot
group('00  /  Lens')
camdata=b.data.cameras.new('Portrait • 56.25 mm');camdata.sensor_fit='VERTICAL';camdata.sensor_height=36;camdata.lens=56.25;camdata.clip_end=160
C=obj('Dolly',camdata);s.camera=C
if S==2:
 group('01  /  Four specimens')
 mark(1,'Window · honey on timber')
 plate('West window',web/'sunroom.png',[(1,1.25),(57,1),(125,.83)])
 for i,u in enumerate([.215,.373,.56,.696]):
  bundle(i,u,.194,[1.32,1.55,1.36,1.31][i],[1.49,1.86,1.64,1.83][i],1,125,.123)
 group('02  /  Cut light')
 pool('Late sun',.094,.336,10,12,'ffbf4f',[(1,1.21),(22,.72),(58,.36),(125,.18)],3.1)
 for i in range(4):
  pool('Lattice shaft',.31,.52,15-i*.57,.74-.1*i,'ffbc74',[(1,.23),(35,.12),(80,.085),(125,.041)],2.46,-.81,[(1,.27,.43-i*.04),(125,.36,.49-i*.046)],1.4)
 motes('Pollen',119,(.04,.75,.35,.94),(.33,5.6),(1,125),'ffda7c',.009,.032)
 glint(.881,.709,112,.46,z=.2)
 cam([(1,.227,.375,2.43,-1.1),(53,.425,.397,1.302,.42),(84,.52,.471,1.113,.4),(125,.695,.632,1.83,0)])
 switch(126,'The enclosed leaf')
 group('03  /  Bottle and table')
 plate('Stoppered maple',base/'02.png',[(126,.84),(166,1),(215,.78),(248,.96),(288,.78)])
 cam([(126,.45,.48,1.208,-2.35),(188,.503,.497,1.047,-.34),(236,.512,.528,1.13,.7),(267,.499,.565,1.56,1.55),(288,.494,.567,1.93,1)])
 group('04  /  Glass and caustics')
 motes('Summer dust',58,(.01,.88,.12,.92),(.4,4),(126,288),'ffcc7c',.007,.022)
 pool('Shutters',.34,.602,14,1.36,'ff9635',[(126,.085),(171,.15),(237,.075),(282,.16)],1,-.59,[(126,.319,.49),(288,.515,.61)],1.2)
 pool('Light gathered in the foot',.686,.78,4.3,.76,'ff4d15',[(126,.11),(183,.44),(214,.18),(255,.52)],.18,-.61)
 pool('Glass · returning red',.495,.571,3.26,3.21,'ff2d04',[(126,0),(218,.037),(247,.41),(256,.064),(283,.28),(288,.53)])
 pool('Crossing train · reflected',.42,.438,.25,7.1,'ff127c',[(207,0),(217,.88),(238,.45),(243,0)],.095,.033,[(207,.299,.54),(243,.684,.513)])
 glint(.295,.377,153,.89);glint(.624,.687,193,.84,angle=-.43);glint(.469,.584,255,.67);glint(.497,.566,286,.86,'ff4135')
 linear_range(C,[125])
def pierced(name,file,ks):
 mat=tex(name,file,ks);coords=[];corners=[]
 for cx,cy,a,x,y in [(102,100,pi,0,0),(837,100,1.5*pi,1,0),(841,363,2*pi,1,1),(100,363,2.5*pi,0,1)]:
  for i in range(15):
   q=a+pi*.5*i/14;coords.append(((cx+69*cos(q))/941,(448+cy+69*sin(q))/1672));corners.append((x,y))
 n=len(coords);vs=[pos(u,v) for u,v in coords+corners];fs=[]
 for i in range(n):
  j=(i+1)%n
  if corners[i]==corners[j]:fs.append((i,j,n+i))
  else:fs.append((i,j,n+j,n+i))
 return mesh(name,vs,fs,mat,[(u,1-v) for u,v in coords+corners])
def tube(name,x,z,radius,stops,keys):
 vs=[];faces=[];n=64
 for i in range(n):
  an=i*2*pi/n
  for y in (-11,11):vs.append((radius*sin(an),y,radius*cos(an)))
  faces.append((2*i,(2*i+1),(2*i+3)%(n*2),(2*i+2)%(n*2)))
 o=mesh(name,vs,faces)
 for count,(a,h) in enumerate(stops):
  o.data.materials.append(solid('Rail '+h,h))
  for p in o.data.polygons:
   if p.index>=a:p.material_index=count
 for f,dx in keys:key(o,'location',f,(X+x+dx,0,z))
 return o
def moves(o,keys):
 for f,x in keys:key(o,'location',f,(x,0,0))
 lin(o)
if S==3:
 mark(1,'The crossing')
 group('01  /  Carriage · open window')
 levels=[(1,.65),(19,1.08),(57,.99),(65,.59),(71,.56),(80,.96),(108,.88),(130,1),(157,.65),(165,.411),(172,.71),(192,1.03),(223,.94),(244,1.08),(285,.85)]
 pierced('Teal enamel · pierced window',base/'03.png',levels)
 group('02  /  Village • far bank')
 # Projected to fill the open port through the entire move
 village=quad('Mountain pass',-10.95,5.31,10.95,-1.99,tex('Temple haze',web/'village.png',[(1,.91),(44,1.1),(96,1),(162,.82),(178,1.09)]),-4.7)
 moves(village,[(1,5.32),(288,-5.3)])
 group('03  /  Catenary')
 ink=solid('Steel in shadow','080f26');blue=solid('Indigo','123e70');pink=solid('Hot edge','f52a60')
 for i,t0 in enumerate([-5,27,66,105,143,180,218,256]):
  rig=obj('Pier %02d'%i);moves(rig,[(t0-11,7),(t0+11,-7)])
  for x,w,mat in [(0,.156,ink),(.115,.037,blue),(.172,.011,pink)]:
   rail=quad('Rivet edge',x-w,5.75,x+w,-1.7,mat,-2.12,par=rig)
  curve('Brace',[(-1,4,-2.1),(0,2.88,-2.1),(1,4,-2.1)],.055,ink,rig)
  if i in (2,5):
   for offset in [-.42,.42]:quad('Bridge girder',offset-.1,5.6,offset+.1,-1.6,ink,-2,par=rig)
 for j in [0,1]:
  cable=curve('Telephone lines',[(i*.25,3.44+.28*j-.43*cos(i*.25*.65),-2.56) for i in range(-70,72)],.015 if j else .026,ink)
  moves(cable,[(1,10),(288,-10)])
 rain(1,288,-4.7,4.7,-1,4.4,(-1.5,-.36),1500,3.4,2.1,.177)
 group('04  /  Glass · interior and exterior light')
 pool('Carriage neon',.50,.093,10,2.35,'ff168a',[(1,.4),(65,.21),(69,.07),(73,.39),(112,.22),(142,.38),(151,.28),(194,.55)],.04)
 pool('Yellow bounce',.495,.707,5,2,'ffc65c',[(1,.02),(137,.035),(168,.011),(206,.095),(224,.024),(252,.14),(282,.018)],.04)
 pool('Lamp in glass',.46,.337,13,.132,'25ffdf',.115,-.15,.006)
 for j,at in enumerate([7,32,78,122,174,214,258]):
  col=['ea0969','51c6ff','fdb95c'][j%3]
  pool('Tunnel light on glass',.5,.39,3.34,.146,col,.82,-.39,.025,[(at-14,1.43,.342+j%2*.123),(at+14,-.43,.369+j%2*.12)])
  pool('Reflecting car',.5,.606,2.41,17,col,[(at-13,0),(at,.082),(at+16,0)],.14,-.16,[(at-14,1.26,.46),(at+14,-.37,.49)],1.45)
 glint(.039,.494,53,.68,'ff3888');glint(.903,.275,107,.56,'40e3ff');glint(.433,.707,240,.39,'ffbf56')
 group('05  /  Near field · bronze poles')
 finish=[(0,'391e29'),(2,'c27347'),(3,'f9d695'),(4,'ba895e'),(6,'513036'),(11,'191326'),(13,'b92a4b'),(14,'fb6479'),(15,'160f20'),(48,'080c19'),(50,'154263'),(53,'23b2bf'),(54,'1f3d42'),(57,'161c27'),(62,'47333a')]
 tube('Brass · camera left',-3.8,5.3,.134,finish,[(1,0),(100,.07),(164,0)])
 tube('Brass · camera right',3.79,5.3,.134,finish,[(1,0),(100,.04),(164,0)])
 # Two physical passers of shadow create the seat insert
 for f in range(1,159,4):
  t=(f-1)/157
  cam([(f,.628-.207*t+.002*sin(f*.18),.422+.069*t+.002*sin(f*.41),1.43-.339*sin(t*2.55),-1.1*cos(f*.046)-.22*sin(f*.181))])
 cam([(159,.421,.49,1.30,-.62),(160,.53,.584,1.64,1.6),(195,.491,.63,1.52,.84),(222,.473,.646,1.56,-.45),(251,.484,.674,1.79,-.4),(288,.5,.691,2.52,.78)])
 linear_range(C,[159]);mark(160,'Insert · a parcel for no one')
def petal(parent,x,y,z,k,az,colors):
 pts=[(0,.32,0),(-.29,.1,.1),(-.53,-.48,.13),(-.35,-.92,.25),(-.15,-1,.29),(0,-.87,.18),(.24,-1,.2),(.42,-.82,.1),(.46,-.44,.08),(.3,-.03,0),(0,-.49,-.08)]
 o=mesh('Wisteria petal',pts,[(i,(i+1)%10,10) for i in range(10)],colors[0],par=parent)
 for mx in colors[1:]:o.data.materials.append(mx)
 for i,p in enumerate(o.data.polygons):p.material_index=[2,1,1,1,2,0,0,0,0,2][i]
 o.location=(x,y,z);o.scale=(k,k,k);o.rotation_euler=(r.uniform(-.68,.49),r.uniform(-.7,.66),az)
 return o
def blooms(a,q,which):
 sets=[[solid('Raceme '+k,k) for k in cols] for cols in [('ffb5b8','ce608a','f9a2d1'),('b477cd','7d3d96','683676'),('c97dd4','924fbd','efb7e1'),('714085','472e60','57256e')]]
 stem=solid('Wisteria • stem','512032')
 for i,(x,y,z,n) in enumerate(which):
  cluster=obj('Climbing wisteria %02d'%i);cluster.location=pos(x,y,z)
  curve('Flower stem',[(.062*sin(v*.77),-v*.205,0) for v in range(n)],.017,stem,cluster)
  for j in range(n):
   for sign in (-1,1):
    sz=(1-j/(n+3))*.4+.11
    petal(cluster,.065*sin(j*.77)+sign*sz*.37,-j*.202,r.uniform(-.06,.14),sz,sign*.45+r.uniform(-.35,.37),r.choice(sets))
  for f in range(a-5,q+11,10):
   t=(f-a)/24;key(cluster,'rotation_euler',f,(.12*sin(t*2.5+i),.2*cos(t*1.9+i),.135*sin(t*2.2+i*.7)-.04*cos(t*3)))
 for i in range(15):
  start=r.randint(a-88,q-27);u=r.uniform(-.1,.75);size=r.uniform(.039,.126);z=r.uniform(.5,4.35)
  o=petal(None,0,0,0,size,0,r.choice(sets))
  for step in range(0,196,9):
   t=step/24
   key(o,'location',step+start,pos(u+.058*t+.095*sin(t*2.56+i),-.08+.176*t+.035*sin(t*3+i),z+.65*sin(t*1.2)))
   key(o,'rotation_euler',step+start,(t*3.3+i,t*2.5+i,t*2.1))
def bez(t,a,b,c,d):return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
def eyelid(side):
 def bez2(t,ps):return Vector([bez(t,*p) for p in zip(*ps)])
 paths=[([(269,930),(300,934),(366,941),(378,975)],[(269,930),(276,969),(309,989),(378,975)]),
 ([(547,921),(523,926),(466,934),(448,973)],[(547,921),(538,967),(507,980),(448,973)])]
 upper,lower=paths[side];n=32
 # A cel rides the upper lash, a second one rises from below. Only the eyes close.
 for field in [0,1,2]:
  def shape(v):
   vs=[]
   for i in range(n+1):
    t=i/n;u=bez2(t,upper);d=bez2(t,lower);e=m.sin(t*pi)**.59
    line=u.lerp(d,.72);line.y+=3.7*e
    sweep=u.lerp(line,v);th=5.9*e
    pair=[(u-Vector((0,.8*e)),sweep),(d+Vector((0,1.6*e)),d.lerp(line,v)),(sweep-Vector((0,th*.64)),sweep+Vector((0,th*.52)))][field]
    for x,y in pair:vs.append(pos(x/941,y/1672,.009 if field==2 else .003))
   return vs
  vs=shape(0)
  mat=solid('Brush edge','180f1c') if field==2 else solid('Warm calico • shade' if field==0 else 'Warm calico • light','d18c62' if field==0 else 'efbc92')
  o=mesh('Blink · '+'Lid Rim Ink'.split()[field]+str(side+1),vs,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],mat)
  o.shape_key_add(name='Open');k=o.shape_key_add(name='Slow blink')
  for point,xyz in zip(k.data,shape(1)):point.co=xyz
  for f,v in [(1,0),(183,0),(187,.52),(191,1),(197,1),(201,.7),(209,.06),(211,0),(288,0)]:key(k,'value',f,v)
if S==4:
 group('01  /  Lantern lane')
 mark(1,'Through the rain')
 plate('Rainbell · approach',web/'alley.png',[(1,.82),(32,1.07),(66,.79),(93,.94)])
 rain(1,93,-4.8,4.65,-7.9,7.9,(.15,4.1),730,8,.64,.301)
 for u,v,i in [(.355,.402,0),(.37,.593,1),(.792,.453,2),(.615,.695,1)]:
  pool('Rice paper lantern',u,v,1.23,1.61,'ff4511',[(f,.45+.18*sin(f*.35+i)+.094*cos(f*.84)) for f in range(1,96,5)],.12)
 pool('Gate · inside ember',.619,.699,5,5,'ff2b08',[(1,.014),(59,.126),(93,.36)])
 group('02  /  Wisteria · near')
 blooms(1,93,[(.35,.155,3.4,14),(.419,.162,3.3,10),(.285,.135,2.9,16),(.76,.157,3.1,8)])
 cam([(1,.466,.488,1.19,-1.72),(40,.545,.569,1.446,-.61),(71,.588,.652,1.889,.26),(93,.613,.688,2.63,.13)])
 switch(94,'Keeper · threshold')
 group('03  /  The offering')
 plate('Front counter',base/'04.png',[(94,.813),(129,.97),(154,.91),(191,.833),(237,1.02),(288,.9)])
 cam([(94,.347,.744,2.194,-1.6),(124,.429,.669,1.40,-1.28),(149,.49,.512,1.054,.04),(167,.494,.499,1.027,.17),(187,.486,.515,1.08,.18),(218,.456,.565,1.345,.3),(245,.44,.579,1.54,.48),(288,.443,.574,2.038,-.24)])
 linear_range(C,[93])
 group('04  /  Lantern and falling blossoms')
 blooms(94,288,[(.177,-.023,1.27,14),(.322,-.017,1.46,8),(.099,.031,1.21,17),(.502,-.05,1.59,9)])
 pool('Temple lamp',.81,.122,4.6,5.7,'eaff1a',[(f,.28+.144*sin(f*.21)+.064*cos(f*.57)) for f in range(94,290,4)])
 pool('Spilled light · citron',.916,.822,1.19,2.8,'cdff00',[(f,.27+.12*sin(f*.21)+.08*cos(f*.57)) for f in range(94,290,4)])
 pool('Pale reflection in the lacquer',.31,.846,6.9,.305,'ff2e76',[(94,.031),(124,.25),(153,.06),(189,.08),(233,.042)],.13,-.046,[(94,.13,.842),(199,.42,.874)])
 group('05  /  Calico · eyelids')
 eyelid(0);eyelid(1);mark(191,'The slow blink');mark(237,'Watch the left catchlight')
 glint(.329,.557,238,.274,'ffce76',z=.048,angle=-.28);glint(.523,.553,240,.223,'ffbc65',z=.05,angle=-.28)
 glint(.349,.804,112,.438,'ffa64b',angle=-.62)
def silk(label,points,wind,period,width,mat):
 q=curve(label,[pos(u,v,.076) for u,v in points],width,mat,radii=[.16+.9*sin(pi*i/(len(points)-1))**.6 for i in range(len(points))])
 q.data.splines[0].type='NURBS';q.data.splines[0].use_endpoint_u=True;q.data.resolution_u=6
 for frame in range(period[0]-3,period[1]+10,7):
  for i,point in enumerate(q.data.splines[0].points):
   t=frame/24;j=i/(len(points)-1)
   u,v=points[i];u+=wind*j*j*(.61*sin(t*2.18-j*4)+.39*cos(t*3.1-j*2))
   v+=wind*.62*j*(.8*sin(t*2.11-j*3)+.33*sin(t*3.2-j*2.12))
   key(point,'co',frame,(*pos(u,v,.08),1))
def reflection():
 # Cut strips of jade windows sweep over the near curved glass then disappear under its rim
 for i in range(10):
  mat,nd,l,st,e=shader('Reflected carriage · '+str(i));add(nd,l,st,e);e.inputs[0].default_value=rgb('42eace' if i%4!=3 else 'fcb672')
  t=211+5*i
  power(e,[(t,0),(t+4,.34),(t+9,.22),(t+18,.47),(t+21,0)])
  o=quad('Window '+str(i),-.074,.079,.074,-.079,mat)
  for delta,u,v,rot,sc in [(0,.218,.381,-.13,.33),(6,.239,.387,-.105,.89),(15,.298,.386,.08,1),(21,.331,.379,.21,.32)]:
   key(o,'location',t+delta,pos(u,v,.048));key(o,'rotation_euler',t+delta,(0,0,rot));key(o,'scale',t+delta,(sc,.78+.21*sc,1))
if S==5:
 mark(1,'A pair of boots · wet stone')
 group('01  /  The witness')
 plate('Maomao · after the rain',web/'apothecary.webp',[(1,.75),(42,1),(88,.98),(112,.91),(145,.86)])
 cam([(1,.436,.771,2.42,1),(26,.423,.677,1.84,1.4),(61,.491,.498,1.055,.79),(80,.496,.479,1.085,.036),(105,.46,.369,1.49,-.5),(136,.414,.236,2.24,-1.46)])
 group('02  /  Lift of wind')
 for i in range(4):
  pts=[(.592,.108),(.685,.207-i*.01),(.734,.22),(.88-i*.021,.271),(.841-i*.032,.306),(.783-i*.033,.331-i*.016)]
  silk('Loose strand',pts,.052+i*.008,(1,136),.012+i*.003,solid('Jade black '+str(i),'131528' if i!=3 else '19231c'))
 leaf('Windblown maple',[(1,.148,.665,1.2,.27,1.2,-.3,-.68),(24,.248,.729,2.5,.29,.6,1.37,.18),(48,.44,.756,4.1,.337,-.43,2,.64),(69,.704,.565,5.6,.369,1.01,3.36,1.95),(88,.828,.47,6.47,.433,1.61,4.28,2.1),(112,1.15,.25,7,.53,2.86,5.88,1.72)])
 rain(1,136,-5,5,-8.1,7.9,(.2,1),277,6.58,.7,.22)
 for j in range(4):
  pool('Oil on pavement',.742,.896+.019*j,1.65,.089,'ff1169',[(1,.09),(12+j*3,.48),(37,.08),(62+j*4,.27),(85,.1)],.254,.15,[(1,.643,.896+.019*j),(81,.848,.9+.019*j)])
 glint(.465,.438,84,.382,'ffce90');glint(.313,.091,126,.439,'ff9239')
 switch(137,'What she saw in the bottle')
 group('03  /  Maomao · close')
 plate('Maomao · the second look',base/'05.png',[(137,.92),(173,1),(211,.88),(238,.81),(258,.96),(278,.89),(288,.82)])
 cam([(137,.442,.423,1.27,-1.08),(170,.488,.479,1.066,-.12),(199,.484,.453,1.15,0),(238,.439,.408,1.367,.304),(265,.423,.412,1.57,.211),(288,.406,.416,1.71,-.3)])
 linear_range(C,[136])
 group('04  /  Near strand · eave breeze')
 silk('Edge ink • temple',[(.802,.208),(.88,.29),(.909,.395),(.893,.435),(.83,.478),(.802,.508),(.788,.548)],.029,(137,288),.015,solid('Ink · dark green','141321'))
 silk('Filament',[(.804,.222),(.885,.303),(.924,.408),(.834,.482),(.796,.545)],.036,(137,288),.009,solid('Ink • raw umber','46292b'))
 group('05  /  Light through glass')
 pool('Lantern reflection',.9,.06,3.9,3.32,'d5ff00',[(137,.155),(167,.41),(204,.17),(226,.09),(245,.3)])
 pool('Ember · enclosed',.276,.423,2.1,2.21,'ff3e06',[(137,.06),(164,.15),(192,.043),(217,.01),(258,.093),(278,.291),(288,.056)],.072)
 pool('Refraction over cheek',.477,.455,2.08,.2,'ff9019',[(137,.1),(175,.39),(205,.05),(233,.53),(251,.09),(282,.67),(288,.21)],.045,-.532,[(137,.497,.461),(205,.468,.456),(260,.484,.45),(288,.49,.46)])
 pool('Neon • second pass',.411,.433,.99,.15,'ff156b',[(162,0),(186,.285),(202,0)],.054,-.32,[(162,.299,.422),(202,.607,.468)])
 reflection()
 glint(.234,.353,150,.45,'ffc943',angle=.2);glint(.444,.435,191,.238,'ff8141');glint(.703,.385,208,.222,'f2deff')
 glint(.323,.367,234,.243,'49ffef');glint(.269,.423,277,.65,'ffa228',angle=.27)
 glint(.429,.437,281,.32,'ffab34',angle=-.23)
 mark(211,'A line of carriage windows');mark(277,'Bell returns')
s.frame_set(1)
s['Format']='24 fps   /   12 seconds   /   portrait   /   Cycles CPU'
s['Project']='shāndào 山道  ·  Studies 02–05'
s['Notes']='Press Numpad 0 in camera view, then Z → Rendered for lighting. All art is packed. External mix begins at Study 02.'
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
   space.shading.color_type='TEXTURE';space.shading.light='FLAT'
for image in b.data.images:
 if image.source=='FILE' and image.size[0]:
  image.pack();image.filepath='//art/'+image.name
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/('%02d-'%S+['','','Apothecary','Crossing','Keeper','Afterimage'][S]+'.blend')),compress=True,relative_remap=False)

tmp.cleanup()
