"""山外 | Beyond the Mountain. Building on the actual opening set. Run in background, Blender 4.3.2."""
import bpy as B, math, random, numpy as np, os, sys, time
from pathlib import Path
from mathutils import Vector, Quaternion
from math import cos,sin,tau,pi,atan2,sqrt
from functools import lru_cache
from contextlib import contextmanager
home=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
target=Path(args[0]).resolve()
if not B.app.background or target.exists():raise RuntimeError("Choose a fresh .blend destination, in a background process")
if B.app.version[:2]!=(4,3):raise RuntimeError('Builder uses Blender 4.3.x. For playback or rendering just open the packed study.')
random.seed(5611822)
R=random.uniform; choice=random.choice; rand=random.random
B.ops.wm.open_mainfile(filepath=str(home/'Shandao-Village-V3.blend'),load_ui=False,use_scripts=False)
s=B.context.scene;s.name='06   /   Beyond the Mountain   •   山外'
s.render.filepath='//beyond/frame_';s.frame_start=1;s.frame_end=576
s.render.threads_mode='FIXED';s.render.threads=6
s.render.use_persistent_data=True;s.cycles.min_transparent_bounces=12
C=s.camera
# Frame 577 is a registration witness only. Preserve the original actions in place on the set.
for act in list(B.data.actions):
 for fc in act.fcurves:
  for k in fc.keyframe_points:
   k.co.x+=576;k.handle_left.x+=576;k.handle_right.x+=576
  fc.update()
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
for f,m in [(1,'Through the vial'),(79,'Veins'),(110,'01  /  River of light'),(193,'02  /  Karst and temples'),(290,'03  /  Jade line'),(415,'04  /  Overpass'),(502,'05  /  Offerings'),(576,'Six into one'),(577,'Witness frame  •  do not include')]:s.timeline_markers.new(m,frame=f)
s.frame_set(577)
wp=C.location.copy();wq=C.rotation_quaternion.copy();wl=C.data.lens
s.frame_set(578);dp=C.location-wp;dq=C.rotation_quaternion-wq;dl=C.data.lens-wl
C.animation_data_clear();C.data.animation_data_clear();C.name='Mountain road    /    travelling lens'
C.data.clip_end=330;C.data.clip_start=.06
# Flux continuity for the hanging bell, willow and rain through the return move
for ob in list(s.objects):
 if not ob.animation_data or not ob.animation_data.action:continue
 if ob.name.startswith(('Wind bell','Willow /','Bunched stems','Rain','Mist','Tied')):
  for fc in ob.animation_data.action.fcurves:
   if len(fc.keyframe_points)<2:continue
   if ob.name.startswith('Rainslant'):
    a,b=fc.keyframe_points[:2]
    slope=(b.co.y-a.co.y)/(b.co.x-a.co.x)
    if abs(slope)>1.e-7:fc.keyframe_points.insert(460,a.co.y-117*slope).interpolation='LINEAR'
   elif 'rotation' in fc.data_path:
    pts=fc.keyframe_points
    goal=fc.evaluate(577)
    val,der=pts[0].co.y,fc.evaluate(pts[0].co.x+1)-pts[0].co.y
    for t in range(1,17):fc.keyframe_points.insert(576-10*t,val-.71*der*sin(t*.89)/.089+.025*sin(t*1.16))
    fc.keyframe_points.insert(577,goal)
   fc.update()
def kset(o,a,f,v):
 setattr(o,a,v);o.keyframe_insert(data_path=a,frame=f)
def linmotion(o):
 for fc in o.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
def camkeys(keys):
 # Cubic Hermite in positions and angle space with explicit derivatives at the landing.
 v=np.asarray(keys,dtype=float)
 for i in range(len(v)-1):
  p,q=v[i],v[i+1];a=v[max(0,i-1)];d=v[min(len(v)-1,i+2)]
  m1=(q[1:]-a[1:])/(q[0]-a[0]);m2=(d[1:]-p[1:])/(d[0]-p[0])
  if q[0]==577:m2=np.array([*dp,0,0,0,dl])
  for f in range(int(p[0]),int(q[0])+int(i==len(v)-2)):
   u=(f-p[0])/(q[0]-p[0]);mix=u*u*(3-2*u)
   x,y,z,yaw,pitch,roll,L=p[1:]*(1-mix)+q[1:]*mix+(q[0]-p[0])*u*(1-u)*((1-u)*m1-u*m2)
   rot=Quaternion((0,0,1),math.radians(-yaw))@Quaternion((1,0,0),math.radians(90+pitch))@Quaternion((0,0,1),math.radians(roll))
   if f>=573:
    u=(577-f);w=1-u/5;rot=rot.slerp(Quaternion(tuple(aa-u*bb for aa,bb in zip(wq,dq))).normalized(),w)
   if f==577:rot=wq
   kset(C,'location',f,(x,y,z));kset(C,'rotation_quaternion',f,rot);kset(C.data,'lens',f,L)
camkeys([(1,468.99,-10.27,.48,-2.18,-2.18,-8,85),(44,468.56,-8.56,.54,-3.7,-2.44,-4,85),(83,467.72,-4.02,.195,3.94,-2.6,2,85),(109,467.963,-1.04,-.01,2,.55,9,85)])
camkeys([(110,-4,-134,73,5,-72,9,45),(142,-6.4,-128,68,8,-57,4,39),(194,-9.3,-116,55,12,-32,-4.2,32),(237,-8.7,-108,42.7,13.5,-21,-5,30),(257,-7.83,-104.75,37.3,11.4,-16,-3,29.5)])
# Compressed view along the railway, follow the leading car, then cut below the granite lip.
camkeys([(258,-5.6,-119,18.84,-9.52,8.3,-1,89),(276,-5.23,-118.7,18.65,-7.55,7.8,.33,89),(303,-4.31,-118.39,18.9,3.81,7.6,1,89),(326,-3.95,-118,19.55,14.84,7.41,-.24,89)])
camkeys([(327,1.92,-84.15,18.67,-8.41,19,-5.6,21),(350,4.37,-81.58,22.97,-9.71,10.79,-3.11,21),(376,6.31,-78.45,28.37,-8.36,-7.1,1.56,21),(406,7.14,-74.8,33.6,-6.13,-29,4.5,21),(445,5.79,-66.27,34,-9.1,-28,2.22,24.2),(481,2.1,-57.64,28,-4.1,-19.7,-3.2,26.5),(521,-2.1,-47.2,21,4,-12,-5,28),(551,-3.77,-40.7,18.09,7.4,-7.5,-4.15,29.3),(577,*wp,6.8,-6,-3.5,wl)])
linmotion(C);linmotion(C.data)
s.timeline_markers.new('89 mm   /   ridge compression',frame=258)
s.timeline_markers.new('21 mm   /   rising crane',frame=327)
@lru_cache(None)
def rgb(c):
 if type(c)==tuple:return c
 if type(c)==int:return ((c>>16)&255,(c>>8)&255,c&255)
 return tuple(int(c[i:i+2],16) for i in (0,2,4))
@lru_cache(None)
def shade(c,f):return tuple(min(255,int(a*f)) for a in rgb(c))
def lin(c):
 a=np.array(rgb(c),float)/255
 return tuple(np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92))+(1.,)
# Shader palette. Ink and pigment are authored per face. Fog is evaluated at render time.
def mat(kind):
 m=B.data.materials.new(kind);m.use_nodes=True
 m.cycles.emission_sampling='NONE'
 tree=m.node_tree;nodes=tree.nodes;nodes.clear()
 def put(n,k,v):
  if v is None:return
  if isinstance(v,B.types.NodeSocket):tree.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def node(typ,*args,**kw):
  n=nodes.new('ShaderNode'+typ)
  for k,v in kw.items():setattr(n,k,v)
  for i,v in enumerate(args):put(n,i,v)
  return n
 def op(k,a,b=None):return node('Math',a,b,operation=k).outputs[0]
 def clamp(a):return node('Clamp',a).outputs[0]
 def mix(f,a,b,mode='MIX'):return node('MixRGB',f,a,b,blend_type=mode).outputs[0]
 def vec(k,a,b):return node('VectorMath',a,b,operation=k).outputs[0]
 def noise(p,scale,det=2,rough=.59):return node('TexNoise',p,None,scale,det,rough).outputs[0]
 def add(a,b):return op('ADD',a,b)
 def mul(a,b):return op('MULTIPLY',a,b)
 def separate(a):return node('SeparateXYZ',a).outputs
 def shift(a,b,weight=1):return add(mul(a,weight),b)
 def timeV(a,b):
  n=node('Value');n.outputs[0].default_value=a;n.outputs[0].keyframe_insert('default_value',frame=1);n.outputs[0].default_value=b;n.outputs[0].keyframe_insert('default_value',frame=288)
  for curve in tree.animation_data.action.fcurves:
   for key in curve.keyframe_points:key.interpolation='LINEAR'
  return n.outputs[0]
 out=node('OutputMaterial');geo=node('NewGeometry');p=geo.outputs['Position'];x,y,z=separate(p)
 cam=node('CameraData');d=cam.outputs['View Distance']
 src=node('VertexColor',layer_name='Pigment').outputs[0]
 # reflected rays get the same palette, including atmospheric perspective
 if kind.startswith('map.'):
  img=B.data.images.load(str(home/'maps'/(kind[4:]+'.png')),check_existing=True);img.pack()
  src=node('TexImage',image=img,interpolation='Linear',extension='EXTEND').outputs[0]
 if kind=='Drizzle':
  weight=mul(.74,clamp(shift(d,-.52,.58)))
  tr=node('BsdfTransparent',add(1,mul(weight,-1)))
  em=node('Emission',src,weight)
  put(out,0,node('AddShader',tr.outputs[0],em.outputs[0]).outputs[0])
 elif kind=='Wet stone':
  t=timeV(0,1.17)
  p2=vec('ADD',p,node('CombineXYZ',t,mul(t,.25),0).outputs[0])
  wave=noise(vec('MULTIPLY',p2,(1.3,10,1)),1.83,1)
  grain=noise(p,8.4,1)
  ripple=noise(vec('MULTIPLY',p2,(2.8,38,1)),1.3,1)
  sheen=clamp(shift(add(noise(p,1.55,2),mul(wave,.48)),-1.97,3.6))
  # Impacts travel out in two concentric wave fronts across the street's wet slate.
  cell=node('TexVoronoi',voronoi_dimensions='2D',feature='F1')
  put(cell,'Vector',p);put(cell,'Scale',1.12);put(cell,'Randomness',.82)
  tc=timeV(.04,9.38)
  r1=cell.outputs['Distance']
  phase=op('FRACT',add(tc,separate(cell.outputs['Color'])[0]))
  gate=mul(clamp(mul(phase,13.)),clamp(shift(phase,1.59,-2.03)))
  ds=add(r1,mul(phase,-.39))
  wave1=clamp(shift(op('ABSOLUTE',ds),1,-83))
  wave2=clamp(shift(op('ABSOLUTE',add(ds,.041)),1,-99))
  ridge=mul(gate,add(wave1,mul(wave2,.43)))
  push=mul(ridge,.067)
  dx,dy,_=separate(node('VectorMath',vec('SUBTRACT',p,cell.outputs['Position']),operation='NORMALIZE').outputs[0])
  norm=node('CombineXYZ',add(mul(dx,push),add(shift(wave,-.021,.042),shift(grain,-.007,.014))),add(mul(dy,push),add(shift(ripple,-.006,.012),shift(wave,-.014,.028))),1).outputs[0]
  refl=mix(sheen,lin('25223c'),lin('b8b6df'))
  mirror=node('BsdfAnisotropic',refl,0,0,0,norm)
  drop=mix(clamp(shift(x,.43,.221)),lin('73a2e5'),lin('f098bc'))
  base=node('Emission',mix(mul(ridge,.31),mix(grain,src,lin('041334')),drop),.83)
  put(out,0,node('AddShader',base.outputs[0],mirror.outputs[0]).outputs[0])
 else:
  strength=1.
  if kind=="Cobalt":
   v=separate(cam.outputs[0])[1]
   # sky is a vertical cyclorama behind every building
   factor=clamp(shift(z,-.086,.0077))
   src=mix(factor,lin('0786f5'),lin('100b53'))
   twist=vec('ADD',p,node('CombineXYZ',timeV(0,29),0,0).outputs[0])
   cloud=noise(vec('MULTIPLY',twist,(1,1,4)),.023,4,.55)
   src=mix(mul(clamp(shift(cloud,-6.05,10.65)),.68),src,lin('2f9aeb'))
  elif kind in ('Atmosphere','Sandalwood','Valley','Veil'):
   uv=node('TexCoord').outputs['UV']
   U,V,_=separate(uv)
   val=add(op('POWER',op('ABSOLUTE',shift(U,-1,2)),2),op('POWER',op('ABSOLUTE',shift(V,-1,2)),2))
   offset=node('CombineXYZ',timeV(1.2,-4.9),0,0).outputs[0]
   xyz=vec('ADD',offset,vec('MULTIPLY',p,(1.13,1.32,2.8)))
   ch=noise(xyz,.57,2,.56)
   env=clamp(shift(val,1.04,-1.18))
   a=mul(env,add(mul(clamp(shift(ch,-4.8,10)),.42),mul(clamp(shift(ch,-12.58,22)),.43)))
   col=mix(clamp(shift(d,-.12,.078)),lin('103fa5'),lin('457df1'))
   if kind=='Sandalwood':
    # A tapering core, curling upward. UV coordinates stay fixed on the source vessel.
    bend=mul(V,add(mul(op('SINE',add(mul(V,11),timeV(6,-21))),.4),mul(op('SINE',add(mul(V,5),timeV(1,-5))),.19)))
    curl=noise(node('CombineXYZ',mul(U,2),add(mul(V,4),timeV(2,-9)),y).outputs[0],1.2,3)
    X=op('ABSOLUTE',add(shift(U,-1,2),add(bend,mul(V,shift(curl,-.46,.92)))))
    radius=add(.032,mul(V,.56))
    density=clamp(shift(op('DIVIDE',X,radius),1.0,-1))
    a=mul(mul(mul(density,add(1,mul(V,-1))),shift(curl,-.36,2.1)),.75)
    col=mix(V,lin('ffe3ba'),lin('8ea5ff'))
   elif kind=='Valley':
    a=mul(env,clamp(shift(ch,-.195,.899)))
    col=lin('ff843c')
   elif kind=='Veil':
    a=mul(env,mul(clamp(shift(ch,-2.09,5)),.42))
    col=mix(clamp(shift(d,-.08,.025)),lin('174abb'),lin('529af8'))
   # A thin wash of mist, straight through, with a dry-brush edge
   em=node('Emission',col,a)
   tr=node('BsdfTransparent',add(1,mul(a,-.57)))
   put(out,0,node('AddShader',tr.outputs[0],em.outputs[0]).outputs[0])
  else:
   if kind in ['Carved','Wash','Ink']:
    tiling=(2.2,2.2,.38) if kind=='Carved' else (.7,.7,.7)
    n=noise(vec('MULTIPLY',p,tiling),5.2,1,.66)
    n2=noise(p,33,0,.56)
    gain=clamp(shift(add(n,mul(n2,.44)),-.12,1.25))
    # Cel ramp on geometric planes with a cool skylight and narrow lacquer ink at glancing angles
    N=geo.outputs['Normal']
    ang=op('ABSOLUTE',node('VectorMath',N,geo.outputs['Incoming'],operation='DOT_PRODUCT').outputs[1])
    sideLight=node('VectorMath',N,(-.61,-.39,.759),operation='DOT_PRODUCT').outputs[1]
    tonal=add(.65,add(mul(op('GREATER_THAN',sideLight,-.35),.18),mul(op('GREATER_THAN',sideLight,.44),.25)))
    edgeInk=add(.36,mul(clamp(shift(ang,-.67,9.7)),.64))
    modulate=mul(tonal,edgeInk)
    src=mix(mul(gain,modulate),mix(1,src,(.105,.135,.26,1),'MULTIPLY'),src)
    if kind=='Carved':
     rim=mul(op('GREATER_THAN',sideLight,.59),clamp(shift(ang,1.45,-2.7)))
     src=mix(mul(rim,.28),src,lin('507aa7'))
    if kind in ('Carved','Wash'):
     # Thinned lacquer, split grain and mineral damage in the relief
     grain=noise(vec('MULTIPLY',p,(15,15,.61) if kind=='Carved' else (1.63,1.63,2.1)),1.8,2,.61)
     mask=clamp(shift(add(add(n,mul(grain,.73)),mul(n2,.44)),-24,17.9))
     src=mix(mul(mask,.51),src,lin('b66b46' if kind=='Carved' else '7987ab'))
     src=mix(mul(clamp(shift(grain,4.65,-13)),.65),src,lin('070b21'))
   if kind=='Dusk':
    # A layered flat lacquer sky for the view inside the courtyard
    skyT=clamp(shift(z,-.48,.18))
    src=mix(skyT,lin('ffaf43'),lin('a20538'))
    skyF=noise(vec('MULTIPLY',p,(1,1,3.5)),1.7,4)
    src=mix(mul(clamp(shift(skyF,-3.5,6.7)),.31),src,lin('fa3123'))
   if kind=='Paper':
    n=noise(p,3.6,1)
    # Slight asynchronous pulsation across the lanterns
    time=timeV(0,56)
    wav=add(op('SINE',add(mul(x,4.7),time)),op('SINE',add(mul(y,3.82),mul(time,1.49))))
    strength=add(shift(n,.75,1.29),mul(wav,.068))
   if kind=='Fire':strength=1.89
   if kind=='Sun':strength=2.97
   if kind=='map.tube':strength=1.58
   if kind=='Silk':strength=1.15
   # exponential blue perspective with long near-black toe
   fog=add(1,mul(-1,op('EXPONENT',mul(-.000082,mul(d,d)))))
   fog=mul(fog,.96)
   if kind in ('Paper','Fire','Silk','Dusk','Amber','Sun'):fog=mul(fog,.24)
   if kind not in ['Far','Silk','Fire','Paper','map.tube','Amber','Dusk']:
    # blowing low blue vapour, sampled on a horizontal plane
    breeze=vec('ADD',p,node('CombineXYZ',timeV(-3,4),timeV(0,1.7),0).outputs[0])
    fogNoise=noise(vec('MULTIPLY',breeze,(1,.65,3.8)),.26,1,.61)
    curtain=mul(clamp(shift(z,1.08,-.29)),clamp(shift(d,-.04,.047)))
    fog=add(fog,mul(mul(curtain,clamp(shift(fogNoise,-2.65,4.95))),.24))
   src=mix(clamp(fog),src,lin('0642a9'))
  if kind not in ('Atmosphere','Sandalwood','Valley','Veil'):put(out,0,node('Emission',src,strength).outputs[0])
 # readable shader graph
 seen={}
 def depth(n,d):
  if seen.get(n,-1)>=d:return
  seen[n]=d
  for j in n.inputs:
   for l in j.links:depth(l.from_node,d+1)
 depth(out,0);heights={}
 for n in nodes:
  k=seen.get(n,22);n.location=(-265*k,heights.get(k,0));heights[k]=n.location.y-(490 if n.type in ['TEX_IMAGE','TEX_NOISE'] else 285)
 m.diffuse_color=lin('163368')
 return m
mats={}
def material(k):
 if k not in mats:mats[k]=B.data.materials.get(k) or mat(k)
 return mats[k]
layers={}
def layer(name):
 global coll
 if name not in layers:
  coll=B.data.collections.new(name);s.collection.children.link(coll);layers[name]=coll
 coll=layers[name]
lamps=[]
def start():
 global verts,loops,starts,colors,indices,mkeys,fuv
 verts=[];loops=[];starts=[];colors=[];indices=[];mkeys={};fuv=[]
start()
total=0
def finish(name,center=(0,0,0)):
 global total
 if not verts:return
 total+=len(starts)
 me=B.data.meshes.new(name)
 nv=len(verts);nf=len(starts);nl=len(loops)
 v=np.asarray(verts,dtype='f');v-=np.array(center,dtype='f')
 me.vertices.add(nv);me.vertices.foreach_set('co',v.ravel())
 me.loops.add(nl);me.loops.foreach_set('vertex_index',np.array(loops,dtype='i'))
 me.polygons.add(nf);me.polygons.foreach_set('loop_start',np.array(starts,dtype='i'))
 for k in mkeys:me.materials.append(material(k))
 me.polygons.foreach_set('material_index',np.array(indices,dtype='i'))
 col=me.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='CORNER')
 c=np.ones((nf,4),dtype='f');c[:,:3]=np.array(colors,dtype='f')/255.
 cc=np.repeat(c,np.diff(starts+[nl]),axis=0)
 if name.startswith(('Quayside','Herbs','Drain','Aperture','The moon','Apothecary','Maple','Three peaks','Woven','Slate')):
  pts=v[np.array(loops,dtype='i')]
  points=lamps+[(2.7,2.56,4.6)]
  lo=pts.min(axis=0)-4;hi=pts.max(axis=0)+4
  for i,centerL in enumerate(points):
   cp=np.array(centerL,dtype='f')
   if (cp<lo).any() or (cp>hi).any():continue
   delta=pts-cp
   sign=i==len(points)-1
   if sign:delta[:,2]*=.46
   distance=np.einsum('ij,ij->i',delta,delta)
   power=np.clip(1-distance/(12 if sign else 6.1),0,1)**2
   power*=.21 if name.startswith('Slate') else 1.
   cc[:,:3]+=power[:,None]*np.array([.59,.01,.24] if sign else [.464,.105,.02])
  cc=np.clip(cc,0,1)
 col.data.foreach_set('color_srgb',cc.ravel())
 if fuv:
  uv=me.uv_layers.new();data=np.zeros((nl,2),'f')
  for i,q in fuv:data[i:i+len(q)]=q
  uv.data.foreach_set('uv',data.ravel())
 me.update()
 o=B.data.objects.new(name,me);coll.objects.link(o);o.location=center
 start()
 return o
AX,AY,AZ,CO,SI=0,0,0,1,0
@contextmanager
def loc(x,y,z=0,rot=0):
 global AX,AY,AZ,CO,SI
 old=AX,AY,AZ,CO,SI
 AX,AY,AZ=world((x,y,z));CO,SI=CO*cos(rot)-SI*sin(rot),CO*sin(rot)+SI*cos(rot)
 try: yield
 finally:AX,AY,AZ,CO,SI=old
def world(p):
 x,y,z=p;return (AX+CO*x-SI*y,AY+SI*x+CO*y,AZ+z)
def face(points,c,k='Ink',uv=None):
 i=len(verts);starts.append(len(loops));indices.append(mkeys.setdefault(k,len(mkeys)));colors.append(rgb(c))
 if uv is not None:fuv.append((len(loops),uv))
 verts.extend(map(world,points));loops.extend(range(i,i+len(points)))
def tex(x,y,z,w,h,key):
 face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],'ffffff','map.'+key,[(0,0),(1,0),(1,1),(0,1)])
def box(x,y,z,w,d,h,c,k='Ink',slim=False):
 a=x-w/2;b=x+w/2;f=y-d/2;t=y+d/2;l=z-h/2;u=z+h/2
 p=[(a,f,l),(b,f,l),(b,t,l),(a,t,l),(a,f,u),(b,f,u),(b,t,u),(a,t,u)]
 i=len(verts);verts.extend(map(world,p));m=mkeys.setdefault(k,len(mkeys))
 for ix,col in (((0,1,5,4),c),((1,2,6,5),shade(c,.74)),((3,7,6,2),shade(c,.87)),((0,4,7,3),shade(c,.68)),((4,5,6,7),shade(c,1.35)),((0,3,2,1),shade(c,.51))):
  if slim and ix[0]==0 and ix[1]==3:continue
  starts.append(len(loops));loops.extend(i+j for j in ix);indices.append(m);colors.append(rgb(col))
def beam(a,b,r,c,k='Ink',N=5,r2=None):
 A=Vector(a);V=Vector(b)-A
 if V.length<.00001:return
 V.normalize();D=V.cross(Vector((0,0,1))) if abs(V.z)<.98 else Vector((0,1,0))
 D.normalize();E=V.cross(D);B1=Vector(b);r2=r if r2 is None else r2
 ring=[D*cos(i*tau/N)+E*sin(i*tau/N) for i in range(N)]
 P=[tuple(A+r*v) for v in ring];Q=[tuple(B1+r2*v) for v in ring]
 for i in range(N):
  face([P[i-1],P[i],Q[i],Q[i-1]],shade(c, (1.24 if ring[i].z>.42 else .64 if ring[i].z<-.42 else 1) if k not in ('Fire','Paper') else 1),k)
 if N>=7:face(P[::-1],shade(c,.6),k);face(Q,shade(c,1.13),k)
def chain(pp,r,c,k='Ink',N=4):
 for a,b in zip(pp,pp[1:]):beam(a,b,r,c,k,N)
def ring(x,y,z,r,th,c,k='Ink',n=54):
 for i in range(n):
  a,b=tau*i/n,tau*(i+1)/n
  face([(x+cos(u)*v,y,z+sin(u)*v) for u,v in [(a,r),(a,r+th),(b,r+th),(b,r)]],c,k)
def disk(x,y,z,r,c,k='Ink',n=60):
 face([(x+r*cos(tau*i/n),y,z+r*sin(tau*i/n)) for i in range(n)],c,k)
def cyl(x,y,z,r,h,c,k='Ink',N=12,r2=None):beam((x,y,z),(x,y,z+h),r,c,k,N,r2)
def horiz(x,y,z,w,d,c,k='Ink'):
 face([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)],c,k)
def front(x,y,z,w,h,c,k='Ink'):
 face([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],c,k)
black='030415';night='060a20';dark='071031';edge='38549b';red='ad1f21';wood='481426';ink='05091a';glow='ff4221';top='102f67';slate='1f4784';gold='ff9452'
# The roof follows two parabolas. A second line of ridges catches blue skylight.
wear=random.Random(69204)
def roof(w,d,z,rise,rich=1,h=0):
 phase=wear.random()*11
 # Bow the long ridgelines. The hip rafters remain pinned at the corners.
 W=w/2; D=d/2
 for sign in (-1,1):
  with loc(0,0,0,0 if sign==-1 else pi):
   def P(u,t,off=0):
    return (u*(W-t*min(D*.68,W*.64)), -D*(1-t)-abs(u)**5*(1-t)*.19,z+(.031*sin(phase+10*u)+.082*(u*u-1))*(1-abs(u)**7)*(1-t*.72)+rise*(.35*t+.65*t*t)+(.19+W*.108)*(abs(u)**6)*(1-.53*t)+off)
   nx= max(13,int(w/.215)) if rich else 10
   ny=5 if rich else 3
   for a in range(nx):
    u=a*2/nx-1;v=(a+1)*2/nx-1
    C=choice(['103171','0c2756','0a2857','113061','0c2551'])
    for j in range(ny):
     t=j/ny;b=(j+1)/ny
     fq=[P(u,t),P(v,t),P(v,b),P(u,b)]
     face(fq,shade(C,1+.1*j),'Ink' if rich else 'Far')
     if rich:
      q=P(u,t,.062);q2=P(u,b,.062);ui=u+.37*(v-u)
      face([q,P(ui,t),P(ui,b),q2],black)
      face([P(u-.32*(v-u),t),q,q2,P(u-.32*(v-u),b)],choice(['1f53a1','2560ac','17386d','264a8a']))
      if rich>1:
       for cut in (t+.026,b-.066):
        face([P(ui,cut,.008),P(v,cut,.008),P(v,cut+.012,.008),P(ui,cut+.012,.008)],'040c22')
    for lo,hi,col in [(-.23,-.085,black),(-.085,-.045,'0e244b'),(-.045,.007,'3260a1')]:
     face([P(u,0,lo),P(v,0,lo),P(v,0,hi),P(u,0,hi)],col)
    face([P(u,0,-.22),P(v,0,-.22),P(v,.72,-.48),P(u,.72,-.48)],'13091b')
    if rich:
     x,y,zz=P(u,0);disk(x,y-.01,zz-.006,.072,night,n=8)
     if rich>1:
      disk(x,y-.012,zz-.006,.035,slate,n=7)
      if wear.random()<.28:
       t1=wear.uniform(.014,.20); off1=wear.uniform(-.09,-.033)
       face([P(u,0,.008),P(v,0,.013),P(v,.066,.011),P(u,t1,.009)],wear.choice(['040827','050816','273778','3d5893']))
       face([(x,y-.013,zz-.074),(x+.19,y-.013,zz-.082),(x+.13,y-.014,zz-.08+off1)],'040822')
      if wear.random()<.13:
       for q in range(4):
        x1=x+q*.045;length=wear.uniform(.04,.28)
        face([(x1,y-.043,zz),(x1+.068,y-.05,zz),(x1+wear.uniform(-.09,.06),y-.12,zz-length)],wear.choice(['09334b','1e6260','143b55']))
      
     if not a%2:beam(P(u,0,-.18),P(u,.4,-.35),.048,'653144','Carved',4)
   for U in (-1,1):
    for j in range(ny):
     t=j/ny;q=(j+1)/ny
     face([P(U,t),P(U,t,-.25),P(U,q,-.25),P(U,q)],black)
     beam(P(U,t,.068),P(U,q,.068),.128,top,'Far',5)
    a,b,c=P(U,0,.028)
    chain([(a-.32*U,b+.1,c-.18),(a,b,c),(a+.21*U,b-.03,c+.26),(a+.25*U,b+.04,c+.56)],.08,dark,'Ink',5)
    beam((a,b,c),(a+.23*U,b,c+.39),.135,'183263',N=6,r2=.015)
   for i in range(-3,3):
    u=i/3;v=(i+1)/3
    face([P(u,1),P(v,1),P(v,1,.27),P(u,1,.27)],night)
    beam(P(u,1,.27),P(v,1,.27),.07,'183a72')
   # hip slopes
   for side in (-1,1):
    for k in range(ny):
     t=k/ny;t2=(k+1)/ny
     a=P(side,t);b=P(side,t2)
     face([a,(a[0],0,a[2]-.08),(b[0],0,b[2]-.08),b],shade('081a40',1+(.25 if side>0 else 0)),'Far')
    if rich:
     for i in range(9):
      s1=(i+.5)/9
      if k>0 and i%2:continue
      beam((a[0],a[1]*s1,a[2]-.066*(1-s1)),(b[0],b[1]*s1,b[2]-.066*(1-s1)),.049,('0b2044' if i%2 else '16356b'),N=4)
def lamp(x,y,z,f=1):
 # z is top of body
 lamps.append(world((x,y,z-f*.47)))
 N=10
 def bulb(a,b,r,t,c,k='Ink'):cyl(x,y,z+a*f,r*f,(b-a)*f,c,k,N,t*f)
 bulb(-.16,0,.27,.14,black);bulb(-.21,-.144,.29,.27,'af3926')
 bulb(-.71,-.21,.29,.29,'ff5718','Paper');bulb(-.84,-.71,.168,.291,'ff3f0d','Paper')
 bulb(-.87,-.81,.2,.22,'40162a');bulb(-.92,-.87,.14,.14,'e0420f')
 for i in range(N):
  a=tau*(i+.5)/N; X=x+.28*cos(a)*f;Y=y+.28*sin(a)*f
  cyl(X,Y,z-.765*f,.013*f,.59*f,wood,N=4)
 for a in (-.7,-.29,-.255,-.67):bulb(a-.014,a,.296,.296,'ab2c19')
 for a in (-.08,.02,.045):cyl(x+a*f,y,z-1.26*f,.026*f,.35*f,'dc2e15','Paper',4)
 cyl(x,y,z,.033*f,.38*f,black,N=5)
def pagoda(x,y,h):
 with loc(x,y,0,.16):
  box(0,0,h/2,6.65,6.65,h,night)
  for i in range(5):
   w=6.04-i*.75
   with loc(0,0,h+i*2.34):
    box(0,0,1,w,w,2.1,wood)
    for a in range(4):
     with loc(0,0,0,a*pi/2):
      front(0,-w/2-.045,.25,w-.54,1.27,choice(['bf1d1d','cd281f']),'Paper')
      for k in range(-5,6):front(w*k/11.6,-w/2-.055,.0,.103,1.9,night)
    roof(w+2.7,w+2.7,1.74,1.25,1)
  cyl(0,0,h+12,1.18,2.16,dark,N=6,r2=.09)
  cyl(0,0,h+14,.092,1.83,'85302c',N=10,r2=.022)
 finish('Pagoda')
random.seed(906)
def sway(ob,w=1):
 phase=R(0,6)
 for f in range(0,313,13):
  t=f*.071+phase
  ob.rotation_euler=(w*(.075*sin(t*.94)+.04*cos(t*1.72)),w*(-.09+.145*sin(t)+.055*sin(t*1.55)),.096*w*sin(t*.57))
  ob.keyframe_insert('rotation_euler',frame=f)
def sprig(X,Y,Z,L,var):
 # Bundles tied at the cut ends. Folded leaves on individual stems.
 with loc(X,Y,Z):
  palette=[('17484c','439b79','a6bd62','142f39'),('2c2a43','8774f6','ffa1c2','4c4265'),('483427','b87930','ffce60','87632e'),('132833','14806f','65d390','174838')][var]
  stem,accent,light,shadow=palette
  for j in range(11):
   theta=2.4*j
   x=L*(.035+.013*j)*cos(theta)
   y=L*(.035+.012*j)*sin(theta)
   l=L*R(.64,1.04)
   def stalk(t):return (t*x*(.58+.46*t),y*t,-t*l)
   chain([(0,0,.094),stalk(.48),stalk(1.02)],.008*L,choice(['5a3a36','997641','92644a']),N=3)
   for k in range(10):
    t=.17+.079*k
    a,b,c=stalk(t)
    u=(k%2*2-1)*R(.071,.172)*L;d=R(.067,.154)*L
    w=d*R(.13,.24)
    if var==1 and k>4:
     for j1 in [-1,1]:
      T=.053*L*j1
      face([(a,b,c),(a+.24*T,b-.01,c-.063*L),(a+T,b-.009,c-.075*L),(a+.71*T,b-.022,c-.023*L)],choice([accent,light,'e45c81','9f3171']),'Silk')
     continue
    if var==2 and k>=7:
     for j1 in range(4):
      disk(a+R(-.04,.04)*L,b-.012,c+R(-.04,.04)*L,.024*L,choice(['f99c2c','ffc164','f05013','9a2420']),'Silk',6)
     continue
    tip=(a+u,b-.05,c-d)
    mid=(a+u*.56,b-.046,c-d*.29)
    startp=(a,b,c)
    face([startp,(a+.45*u,b,c-d*.24+w),tip,mid],choice([accent,accent,stem,light]),'Far')
    face([startp,mid,tip,(a+u*.37,b-.015,c-d*.44-w)],choice([stem,shadow]),'Far')
  for i in range(4):
   cyl(0,0,-(.071+.022*i)*L,.059*L,.024*L,['efa35d','901820','db2129','fe4832'][i],N=10)
  a=L*.06
  for m in [1,-1]:
   chain([(0,-a,-2*a),(m*a*1.64,-a,-2.4*a),(m*1.72*a,-a,-1.43*a),(0,-a,-2*a),(m*.8*a,-a,-4.7*a)],.014*L,'ce302b')
 sw=finish('Bunched stems  /  '+['mugwort','violet spikes','safflower','mint'][var],(X,Y,Z));sway(sw)
def scrim(x,y,z,w,h,mat,angle=0):
 with loc(x,y,z,angle):
  face([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],'ffffff',mat,[(0,0),(1,0),(1,1),(0,1)])
layer('14  /  Valley layers')
# A new set to the east of the valley. The macro takes place inside a hand-blown vial.
def wash(name,colour,amount=1,transparent=0):
 m=B.data.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE';nt=m.node_tree;nt.nodes.clear()
 e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=lin(colour);e.inputs[1].default_value=amount
 so=e.outputs[0]
 if transparent:
  tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(transparent,)*3+(1,);a=nt.nodes.new('ShaderNodeAddShader');nt.links.new(tr.outputs[0],a.inputs[0]);nt.links.new(so,a.inputs[1]);so=a.outputs[0]
 nt.links.new(so,nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]);mats[name]=m
 return e
def gain(shader,keys):
 for f,v in keys:kset(shader.inputs[1],'default_value',f,v)
def hinge(o,path):
 for f,x,y,z in path:kset(o,'rotation_euler',f,(x,y,z))
def blob(x,y,z,r,col,kind='Paper',n=8):
 for j in range(4):
  a=(j-2)*pi/4;b=a+pi/4
  cyl(x,y,z+sin(a)*r,cos(a)*r,r*(sin(b)-sin(a)),col,kind,n,cos(b)*r)
layer('22   /   Through the vial   ·   ground crystal')
with loc(468,0,0):
 front(0,6,-9,23,20,'100819','Far')
 for i in range(48):
  t=R(-4.83,4.83);h=R(-5.4,5.4);q=R(.011,.114)
  disk(t,R(2.6,5.2),h,q,choice(['420d42','9d2d31','661022','134679','15265c']),'Ink',16)
 for sign in (-1,1):
  for j in range(13):
   x=sign*R(.48,3.26);w=R(.006,.056)
   face([(x,2.46,-3),(x+w,2.46,-3),(x+.54+w,2.46,3),(x+.54,2.46,3)],choice(['5f2146','312048','39184c','170d27','531927','163358']),'Far')
 # Rotational profile, highlights that follow the surface normals, hollow core.
 glass=B.data.materials.new('Blown walls • pink and gilt');glass.use_nodes=True;glass.cycles.emission_sampling='NONE'
 g=glass.node_tree;g.nodes.clear();n=g.nodes.new;join=g.links.new
 tr=n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.958,.928,.951,1)
 fr=n('ShaderNodeLayerWeight');fr.inputs[0].default_value=.47
 rr=n('ShaderNodeValToRGB');ra=rr.color_ramp
 ra.elements[0].color=(0,0,0,1);ra.elements[1].color=lin('ffcca3')
 for u,co in [(.075,'130922'),(.28,'311932'),(.52,'552131'),(.56,'9e4041'),(.59,'57142c'),(.79,'ffbc83'),(.85,'681834'),(.97,'fff0cd')]:ra.elements.new(u).color=lin(co)
 join(fr.outputs['Facing'],rr.inputs[0])
 em=n('ShaderNodeEmission');join(rr.outputs[0],em.inputs[0]);em.inputs[1].default_value=.66
 ad=n('ShaderNodeAddShader');join(tr.outputs[0],ad.inputs[0]);join(em.outputs[0],ad.inputs[1]);join(ad.outputs[0],n('ShaderNodeOutputMaterial').inputs[0]);mats['Glass']=glass
 profile=[(-1.736,.014),(-1.729,.91),(-1.7,1.06),(-1.62,1.126),(-1.56,1.14),(1.227,1.14),(1.336,1.12),(1.45,1.017),(1.51,.821),(1.552,.737),(1.635,.725),(1.689,.803),(1.755,.839),(1.836,.836),(1.9,.742),(1.917,.627)]
 for (z,r),(z1,r1) in zip(profile,profile[1:]):cyl(0,0,z,r,z1-z,night,'Glass',120,r1)
 for zz,rad in [(-1.65,1.109),(-1.61,1.13),(-1.528,1.115),(1.318,1.119),(1.689,.8),(1.866,.812)]:
  for a in [-2.94,-2.06,-1.22,-.742]:
   p=[(rad*cos(a+j*.014),rad*sin(a+j*.014),zz+.011*sin(.43*j)) for j in range(26)]
   chain(p,R(.004,.016),choice(['ffac55','ffdabb','ff8354','ff68a8']),'Fire')
 for a in [-2.93,-2.83,-2.71,-2.44,-2.39,-.69,-.51,-.28,-.21,-.185,2.68,.37]:
  t0=R(-1.46,.08);t1=R(.98,1.335);da=R(.003,.029)
  def P(t,z,r=1.145):return (r*cos(t),r*sin(t),z)
  face([P(a,t0),P(a+da,t0+.43),P(a+da+.066,t1),P(a+.066,t1-.11)],choice(['ffc675','ff874e','ff2190','ffdaae']),'Fire')
 cyl(0,0,1.638,.637,.82,'aa5532','Carved',48,.872)
 for i in range(397):
  a=R(0,tau);z=R(1.85,2.46);t=.64+.284*(z-1.64)
  cyl(t*cos(a),t*sin(a),z,R(.002,.019),R(.004,.068),choice(['541928','471733','ffb169']),'Ink',4)
 finish('Glass   /   turned foot, gold lip and cork')
layer('23   /   Acer • sapwood and neon')
vein=wash('Sap • passage','ff9e24',1.18)
gain(vein,[(1,1.78),(43,.98),(78,2.81),(95,4),(109,4.92)])
# A one-piece branching maple folded up the centre of each leaflet.
with loc(468,0,0):
 for j,(angle,ln,wd) in enumerate([(-119,.513,.089),(-82,.894,.155),(-46,1.004,.168),(-2,1.279,.184),(40,1.1,.202),(77,1.026,.166),(115,.65,.108)]):
  a=math.radians(angle);rise=R(-.21,.16);curl=R(-.1,.1)
  def P(t,k,off=0):
   d=ln*t;w=wd*k+curl*t*t
   return (d*sin(a)+w*cos(a),.077*abs(k)+rise*t*t-.026*sin(4.7*t)+.07*t+off,d*cos(a)-w*sin(a))
  N=42
  for sign in [-1,1]:
   def lim(i):return (max(0,sin(pi*i/N))**.844)*(1.05-.27*i/N)*(1 if i%3!=1 else .804)
   for i in range(N):
    t=i/N;b=(i+1)/N
    p1=P(t,sign*lim(i));p2=P(b,sign*lim(i+1))
    hue=choice(['ab0718','b51016','c91012','cc120d','d4140f']) if sign>0 else choice(['fa2a0b','f0240a','ff3809','f92807'])
    face([P(t,0),P(b,0),p2,p1],hue,'Ink')
    face([P(t,sign*lim(i)*.87,-.0007),p1,p2,P(b,sign*lim(i+1)*.87,-.0007)],shade(hue,.77),'Ink')
    beam(p1,p2,.0032,'ff5c16' if sign==-1 else '79152c','Paper',3)
    if i>4 and i%3==0 and i<41:
     q=(i-4.15)/N
     beam(P(q,0,-.001),P(t,sign*lim(i),-.001),.00293,'ff4c12','Sap • passage' if i%9==0 else 'Paper',3,.00052)
     for k in range(1,4):
      v=k/5;beam(P(q+(t-q)*v,sign*lim(i)*v,-.002),P(q+(t-q)*v+.065,sign*lim(i)*(v+.083),-.002),.00094,'76102a','Ink',3,.00035)
   for i in range(N):beam(P(i/N,0,-.002),P((i+1)/N,0,-.002),.009*(1-.92*i/N),'ffbf55','Sap • passage',5,.009*(1-.92*(i+1)/N))
 chain([(0,0,0),(-.064,.02,-.246),(-.246,.112,-.804),(-.285,.12,-1.22)],.016,'af3814','Ink',7)
 chain([(0,-.017,0),(-.064,.001,-.246),(-.246,.094,-.804),(-.285,.1,-1.22)],.0048,'ff7010','Sap • passage',4)
 blade=finish('Acer • seven lobes  /  7 primary meridians',(468,0,0))
 hinge(blade,[(1,-.064,.484,-.13),(43,.092,.203,.218),(81,.023,-.03,-.034),(109,0,0,0)])
 for m in range(7):
  for j in range(30):
   a=R(0,tau);d=R(.185,.958)
   disk(d*cos(a),R(-.78,.82),R(-1.98,1.44),R(.0013,.008),choice(['ff9960','ffbe69','fb2d49','ffc672']),'Paper',7)
  o=finish('Vial dust • convection',(468,0,0))
  for f in range(1,130,12):kset(o,'location',f,(468+.054*sin(f*.078+m),0,(f-1)*(.0024+.00049*m)))
# Bokeh, physical focus pull. The bottle falls out of focus as we close on the sap.
C.data.dof.aperture_blades=8
for f in [1,31,44,67,83,97,109,110]:
 s.frame_set(f)
 kset(C.data.dof,'use_dof',f,f<110)
 kset(C.data.dof,'aperture_fstop',f,1.45 if f<61 else (3.6 if f<85 else 10))
 kset(C.data.dof,'focus_distance',f,max(.12,(C.location-Vector((468,0,0))).length-(.77 if f==1 else .003)))
# The land is built in front of the existing village. All positions are true XYZ.
layer('24   /   The seven rivers')
def custom(kind):
 m=B.data.materials.new(kind);m.use_nodes=True;mats[kind]=m;m.cycles.emission_sampling='NONE'
 nt=m.node_tree;nt.nodes.clear()
 def setp(n,i,v):
  if isinstance(v,B.types.NodeSocket):nt.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def make(typ,*args,**kwargs):
  q=nt.nodes.new('ShaderNode'+typ)
  for k,v in kwargs.items():setattr(q,k,v)
  for i,v in enumerate(args):
   if v is not None:setp(q,i,v)
  return q.outputs[0]
 def mul(x,y):return make('Math',x,y,operation='MULTIPLY')
 def sq(x):return mul(x,x)
 def add(x,y):return make('Math',x,y,operation='ADD')
 def mix(t,a,b):return make('MixRGB',t,a,b)
 def rem(x,a,b):return make('Clamp',mul(add(x,-a),1/(b-a)))
 def noise(pos,A,B,C,freq=1,d=4):
  return make('TexNoise',make('VectorMath',pos,(A,B,C),operation='MULTIPLY'),None,freq,d,.565)
 def keyed(points):
  v=make('Value')
  for f,a in points:kset(v,'default_value',f,a)
  return v
 p=make('NewGeometry');x,y,z=make('SeparateXYZ',p).node.outputs
 d=make('CameraData').node.outputs['View Distance']
 o=nt.nodes.new('ShaderNodeOutputMaterial')
 src=make('VertexColor',layer_name='Pigment')
 nd=noise(p,.32,.27,.11,d=4);j=noise(p,2.4,2.4,1.3,d=2)
 if kind=='Riverbed':
  n=noise(p,.035,.032,.07)
  v=add(n,add(mul(nd,.46),mul(j,.24)))
  base=mix(rem(v,.47,1.13),lin('060c25'),lin('254c89'))
  e=make('Emission',mix(keyed([(110,1),(134,.77),(169,0)]),base,mix(rem(v,.58,1),lin('3d0411'),lin('f93409'))))
 if kind=='Torrent':
  t=keyed([(110,0),(492,13)])
  ed=make('VectorMath',p,make('CombineXYZ',0,t,0),operation='ADD')
  n=noise(ed,1.39,.197,1.0,d=3)
  v=add(n,mul(noise(ed,.54,1.76,1,d=2),.49))
  cold=mix(rem(v,.47,1.04),lin('142987'),lin('00d9ff'))
  hot=mix(rem(v,.45,.92),lin('ff5223'),lin('ffcb44'))
  e=make('Emission',mix(keyed([(110,1),(134,.77),(168,0)]),cold,hot),keyed([(110,3.67),(153,1.41),(242,.97)]))
 if kind=='Stratus':
  time=keyed([(110,-3),(335,6),(500,12)])
  pn=make('VectorMath',p,make('CombineXYZ',time,mul(time,.24),0),operation='ADD')
  n=noise(pn,.052,.076,.099,d=6);f=noise(pn,.31,.37,.67,d=3)
  island=add(n,mul(.305,f))
  alpha=mul(rem(island,.565,.79),rem(d,.6,11))
  a=mul(alpha,keyed([(110,.0),(142,.18),(177,.76),(221,.625),(260,.31),(303,.16),(398,.23),(487,.12),(541,0)]))
  tone=mix(rem(island,.60,.873),lin('113997'),lin('88c5ff'))
  e=make('AddShader',make('Emission',tone,a),make('BsdfTransparent',add(1,mul(-.91,a))))
 if kind=='Basalt':
  n=noise(p,1.36,1.27,.099,d=4)
  a=rem(add(n,mul(nd,.46)),.467,1)
  b=rem(add(n,mul(nd,.486)),.778,.797)
  stone=mix(mul(.65,b),mix(a,lin('040820'),src),lin('265893'))
  mist=mul(.71,rem(d,16,162))
  e=make('Emission',mix(mist,mix(mul(.25,rem(j,.67,.71)),stone,lin('39507b')),lin('185ab6')))
 setp(o,0,e)
 levels={}
 def walk(n,i=0):
  if levels.get(n,-1)>=i:return
  levels[n]=i
  for p in n.inputs:
   for l in p.links:walk(l.from_node,i+1)
 walk(o);height={}
 for n in nt.nodes:
  d=levels.get(n,24);n.location=(-255*d,height.get(d,0));height[d]=n.location.y-392
for k in ['Riverbed','Torrent','Stratus','Basalt']:custom(k)
horiz(0,-102,-.18,300,151,night,'Riverbed')
origin=Vector((-1.96,-110.35,0))
def river(origin,angle,width,total,n,branches=True):
 points=[]
 for i in range(n+1):
  t=i/n;a=math.radians(angle);x=width*.35*sin(12*t)+2*t*sin(8*t+angle)+R(-.2,.2)*t
  v=Vector((sin(a)*t*total+cos(a)*x,cos(a)*t*total-sin(a)*x,.072))
  ctr=origin+v;pts=[]
  size=width*(1-.64*t)*(1+.134*sin(t*38))
  for j in (-1,1):
   p=ctr+Vector((cos(a),-sin(a),0))*size*.5*j
   pts.append(p)
   if i and rand()<.78:
    s0=R(.022,.105);box(p.x,p.y,p.z+.004,s0*1.7,s0,.008,'ff6626' if rand()<.86 else '5fff97','Fire')
  if i:
   face([pts[0],pts[1],prev[1],prev[0]],'ffd639','Torrent')
   for j in range(2):beam(pts[j],prev[j],.055 if branches else .022,'ff9552','Fire',3)
  prev=pts
  if branches and i%9==4:
   river(ctr,angle+choice([-1,1])*R(19,48),size*.27,R(5,12),13,False)
for a,w,l in [(-122,1.2,52),(-84,1.76,84),(-47,2.36,64),(-1,3,80),(40,1.96,68),(77,2,55),(115,1.07,46),(192,1.35,62)]:
 river(origin,a,w,l,66)
finish('Blood of the mountain • streams and mineral banks')
layer('25   /   Karst')
def pine(x,y,z,H,pal=False):
 shade1=choice(['0f2241','05244b','0c1640','061841','0a1330'] if not pal else ['83132b','c92431','d82a27','641126'])
 beam((x,y,z-.4),(x+.06*H,y,z+H),H*.044,'171028','Far',4,.008)
 for i in range(5):
  a=i*2.4;t=(i+1)*.166;u=x+H*(.06*t+.168*cos(a)*(1.2-t));v=y+H*.149*sin(a);w=z+H*t;r=H*(.35-.185*t)
  beam((x,y,w-.13*H),(u,v,w),H*.018,'16102c','Far',3)
  cyl(u,v,w,r,.145*H,shade(shade1,.76),'Far',6,r*.87)
  cyl(u,v,w+.13*H,r*.98,.12*H,shade(shade1,1.38),'Far',5,.005)
def crag(X,Y,Z,rx,ry,N=29,trees=6,occupied=False):
 phase=R(0,6);peak=[];sh=choice(['04154b','0c1741','161330','081135'])
 for i in range(N):
  a=i*tau/N
  q=1+.19*cos(a*4+phase)+R(-.09,.098)
  h=Z if occupied else Z+Z*(.057*sin(a*2+phase)+R(-.052,.061))
  peak.append((cos(a)*q*rx,sin(a)*q*ry,h))
 for j,(k,v) in enumerate([(-.41,1.57),(.12,1.27),(.5,1.12),(.83,1.01),(.974,1.035),(1,.93)]):
  new=[]
  for i,(x,y,z) in enumerate(peak):
   p=(X+x*v+R(-.16,.16),Y+y*v+R(-.15,.15),z*k);new.append(p)
   if j==5:face([p,(X,Y,Z),new[i-1] if i else (X+peak[-1][0]*.93,Y+peak[-1][1]*.93,peak[-1][2])],sh,'Far')
  if j:
   for i,p in enumerate(new):
    face([new[i-1],p,last[i],last[i-1]],shade(sh,R(.81,1.53)),'Basalt')
    if rand()<.39:
     a,b=last[i],new[i];beam(a,b,R(.044,.31),shade(sh,R(.54,1.8)),'Ink',3,r2=R(.018,.14))
  last=new
 for k in range(trees):
  u,v,z=choice(peak);pine(X+.81*u,Y+.81*v,z-.15,R(.88,4.6),rand()<.19)
for sign in (-1,1):
 for k in range(11):
  y=-126+11.8*k
  for j in (0,1):
   x=sign*(R(32,46)+j*22)
   crag(x,y,R(28,65)+18*j,R(7,15),R(6,13),24,6)
 for i in range(43):
  x=sign*R(7,33);y=R(-121,-42)
  if -81<y<-60:continue
  crag(x,y,R(1.4,12.8),R(1.86,6),R(1.7,4.5),17,3)
for j in range(6):crag(R(-25,25),-126-R(0,9),R(2,10),R(3,7),R(2,5),19,4)
finish('Limestone • fluted stacks, pines and cinnabar')
layer('26   /   The twin monasteries')
for i,(x,y,z,k) in enumerate([(-17,-59,24,1),(15.6,-56.2,27,1),(-23,-28,28,1),(26,-37,32,1),(-18.8,-86,13,0),(14,-97,11.5,0),(-13,-44,13,0),(11,-47.7,10,0),(-29,-101,23,1)]):
 crag(x,y,z,6.72,6,34,7,True)
 with loc(x,y,z):
  box(0,0,.19,8.24,8.26,.53,'060919')
  for a in range(4):
   with loc(0,0,0,a*pi/2):
    box(0,-4.1,.45,8.38,.12,.081,'ba342d','Paper')
    for u in [-3.92,-2.94,0,2.92,3.92]:cyl(u,-4,.45,.078,.84,'8d2034','Ink',6)
    box(0,-4,1.22,8.28,.086,.087,'761b28')
  if not k:
   box(0,0,2.5,6.8,6.74,4.59,'52172c')
   for a in range(4):
    with loc(0,0,0,a*pi*.5):
     front(0,-3.38,1.67,5.96,2.05,'fa392a','Paper')
     for j in range(-6,7):box(j*.48,-3.43,2.66,.13,.12,2.6,night)
     for u in (-2.7,0,2.7):lamp(u,-3.99,4.38,.91)
   roof(8.49,8.39,4.75,2.48,1)
 if k:pagoda(x,y,z+.38)
 else:finish('Shrine • copper undercroft')
layer('27   /   Cloud shelf')
for j in range(5):
 horiz(0,-97+7*j,12+j*8,210,116,'333559','Stratus')
finish('Orographic cloud layers   /   travelling turbulence')
layer('28   /   Nine arches • grandfather stones')
with loc(0,-69,24):
 for col in range(-4,5):
  with loc(col*13,0,0):
   for j in range(26):
    a=j*pi/26;d=(j+1)*pi/26
    def arc(a,r,s):return (r*cos(a),s,-9+r*sin(a))
    face([arc(a,5.72,-1.99),arc(d,5.72,-1.99),arc(d,5.72,1.99),arc(a,5.72,1.99)],'0e132c' if j%2 else '0d1036','Ink')
    for sign in (-1,1):
     y=sign*2.023
     face([arc(a,5.71,y),arc(d,5.71,y),(5.71*cos(d),y,-.71),(5.71*cos(a),y,-.71)],choice(['152849','13244c','102149']),'Wash')
     for r0,dr,co,m in [(5.73,.49,choice(['3e4565','383555','212442']),'Wash'),(6.25,.111,'061527','Ink'),(5.676,.047,'ff5031','Fire')]:
      y=sign*2.079
      face([arc(a,r0,y),arc(d-.002,r0,y),arc(d-.002,r0+dr,y),arc(a,r0+dr,y)],co,m)
   box(-6.5,0,-14,1.615,4.25,26,'142440','Wash')
   for z in [-19,-12,-9,-8.71,-3.21,-1.56]:box(-6.5,0,z,1.95,4.48,.198,'2c345a')
   for j in range(6):
    with loc(-5.65+j*2.26,-2.1):
     box(0,0,-1.12,.09,.17,.6,night)
     box(0,0,-1.49,.53,.064,.055,'ffc347' if j==2 else '8f2a1f','Paper')
   for sign in (-1,1):
    x=6.46*sign
    box(x,-2.18,-3.06,.091,.115,3.99,'c7322c','Paper')
   ring(0,-2.18,-2.13,.56,.042,'ffa436','Fire')
   for j in range(8):
    a=j*pi/4
    face([(0,-2.21,-2.13),(.32*cos(a-.21),-2.21,-2.13+.32*sin(a-.21)),(.54*cos(a),-2.21,-2.13+.54*sin(a)),(.32*cos(a+.21),-2.21,-2.13+.32*sin(a+.21))],'ff6921','Fire')
   for x in (-4.2,-2.1,2.1,4.2):lamp(x,-2.48,-1.76,.91)
   for x in (-4.95,5.41):
    for j in range(5):
     xx=x+j*.054;L=R(.44,2.2)
     box(xx,-2.19,-1.553-L/2,.035,.04,L,choice(['a82245','4e1541','f23724']))
   for j in range(66):
    x=R(-6.38,6.38);z=R(-2.88,-.6);w=R(.019,.76)
    front(x,-2.113,z,w,R(.014,.075),choice(['0c1035','1d2f53','3d3453']))
 for z,w,h,c in [(-.988,4.36,.325,'0a1228'),(-.51,4.2,.803,'0d1532'),(-.32,4.31,.19,'363755'),(-.037,4.57,.146,'171a2d')]:box(0,0,z,118,w,h,c,'Ink')
 for y in [-2.22,2.22]:
  for z in (-.806,-.39):box(0,y,z,118,.094,.044,'f93d3a' if z<-.6 else 'ef8e3e','Paper')
  box(0,y,.572,118,.064,.062,night)
  for i in range(-80,81):box(i*.73,y,.222,.035,.042,.72,night)
 for i in range(-102,103):box(i*.555,0,.113,.112,3.33,.086,'422333')
 for y in (-.944,.944):box(0,y,.182,117,.13,.13,'2e4374')
 for i in range(-4,5):
  with loc(13*i+1.714,2.16,0):
   cyl(0,0,0,.09,5.92,night,N=7,r2=.046);beam((0,0,5.43),(0,-2.78,5.43),.052,night)
   beam((0,0,4.1),(0,-1.82,5.465),.048,night);cyl(0,-2.25,4.73,.042,.7,black)
   for j in range(5):cyl(0,-2.25,4.86+j*.082,.084,.038,'515682',N=6)
   cyl(0,0,5.88,.105,.164,'ff2d46','Fire',7)
 for i in range(2):
  chain([(x*.5,-.08+i*.19,4.71+i*.59-.11*cos(x*.242)) for x in range(-102,103)],.022,black)
finish('Arches of the express • inset rosettes and lamps')
layer('29   /   Morning express')
# Exact sister train from the village, with new roof trusses, couplings and lamps.
source=next(o for o in s.objects if o.name.startswith('Crossing • five'))
train=source.copy();train.animation_data_clear();coll.objects.link(train);train.name='Express • 5 articulated cars'
for f in (1,238,431,576):kset(train,'location',f,((f-304)*.645-6,-69,24.1))
linmotion(train)
for j in range(5):
 with loc(-12.21*j,0):
  for side in (-1,1):
   if j<4:box(-6.137,0,1.33,.22,2.31,2.29,night)
   for x in (-4.747,-3.24,3.246,4.746):
    disk(x,side*1.372,.278,.205,'0b1121');disk(x,side*1.381,.278,.099,'484756')
   for k in (-5.51,5.48):
    cyl(k,side*1.093,3.11,.079,.127,'ff2854','Fire',8)
   if j%2==0:
    chain([(-.95,side*.374,3.126),(-1.94,side*.374,3.87),(.154,side*.374,4.504)],.043,'221c32')
  if j%2==0:box(.143,0,4.525,.088,1.135,.099,night)
  for side in (-1,1):
   if j==0:box(6.073,side*.93,1.09,.095,.56,.065,'ddffcc','Sun')
  for i in range(6):
   box(R(-5.6,5.6),R(-.84,.84),3.128,R(.11,1.73),R(.038,.196),.012,'53b3b2')
finish('Roof equipment • insulators and joints').parent=train
def maple(x,y,z,scale,rootang=1.39,light=0):
 # densely flecked boughs, forked branch rhythm
 def bough(x,y,z,l,a,b,r,n):
  co='1e0c26' if light else '0a0922'
  for j in range(3):
   A=a+R(-.48,.48);B=b+R(-.21,.21)
   u=x+cos(A)*l*(.34 if light else .252);v=y+sin(B)*l*.34;w=z+sin(A)*l*.34
   if not light and n<5:
    w=max(z-.03,w,z+(.175*l if n>2 else -.04))
    if y>13 and w<4.36:u=max(u,2.06+.19*(4.36-w))
   beam((x,y,z),(u,v,w),r,co,N=6,r2=r*.89)
   if r>.052:beam((x,y-r,z),(u,v-.89*r,w),r*.086,choice(['fa5325','90142b','461637']) if light else '352550',N=4)
   x,y,z,r=u,v,w,r*.87
  if n>0:
   bough(x,y,z,l*R(.74,.91),a+R(-.83,.05),b+.35,r*1.04,n-1)
   bough(x,y,z,l*R(.7,.86),a+R(.32,1.13),b-.6,r*.89,n-1)
   if n>2 and rand()<.6:bough(x,y,z,l*.75,a+R(-.62,.59),b+.81,r*.93,n-1)
  if n<=1:
   hue=choice(['6e1028','99132c','c5192e','4c0c2c','2f0e26'] if light else ['580d2d','9d122d','3a0e2b','290d30','14102b'])
   for j in range(49):
    dx=R(-1,1)*scale;dy=R(-.64,.64)*scale;dz=R(-.37,.37)*scale
    f=R(.047,.175)*scale
    p=x+dx;q=y+dy;u=z+dz*.85-dx*dx*.096;f*=.84 if light else .63
    c=shade(hue,R(.45,1.13)) if rand()<.87 else choice(['fe4b19','f5311c','ff7334','b71827'])
    phi=R(-1.4,1.4);h1=cos(phi);h2=sin(phi)
    if not light and u<4.52:continue
    pts=[(-1,0),(-.44,.06),(-.72,.5),(-.133,.29),(0,.99),(.27,.29),(.84,.6),(.46,.12),(1,0),(.16,-.3),(0,-.52),(-.14,-.28)]
    face([(p+(i*h1-k*h2)*f,q+k*f*.85,u+(i*h2+k*h1)*f*.68) for i,k in pts],c,'Far')
 bough(x,y,z,scale*1.59,rootang,0,scale*.29,3)
layer('30   /   Under the ridge • stair gardens')
# Past the bridge, the lower canal terminates in an arch cut into the old city.
with loc(-1,-35.8,0):
 for a in [-1,1]:
  box(a*5.7,0,3.7,9.52,3,7.9,'1b2347','Wash')
  for j in range(13):box(a*5.84,-1.55,1+.39*j,9.9,.177,.065,'343059')
  for k in range(20):box(a*(3.3+k*.14),-1.6-k*.31,6.77-k*.32,2.47,.45,.32,'262853','Wash')
  for k in range(6):lamp(a*(3.79+k*.41),-2.13-k*.93,7.64-k*.96,.61)
 ring(0,-1.6,.3,1.19,.23,'ff671e','Fire')
 box(0,0,5.5,2,3,4.16,'111c31')
 box(0,-1,7.4,20,1.45,.56,'431d31')
 for i in range(-15,16):cyl(i*.63,-1.69,7.65,.06,1,'b03524',N=5)
 box(0,-1.69,8.42,19.28,.128,.11,'fa3622','Paper')
for sign in (-1,1):
 for j in range(4):
  x=sign*(7.4+R(-.54,.51));y=-32-j*7.18;z=R(8.6,12.75)-.72*j
  with loc(x,y,.0,-sign*1.51):
   box(0,0,z*.5,6.43,5.88,z,'171d31','Carved')
   for q in range(2):
    for a in range(4):
     with loc(0,0,z-5.6+2.74*q,a*pi*.5):
      for u in (-1.7,0,1.7):
       front(u,-3.26,.45,1.43,1.92,choice(['fe3521','83162b','d71e25','ff6e25']),'Paper')
       for h in range(6):box(u+(h-2.5)*.251,-3.274,1.35,.058,.072,2.12,night)
      for h in (.45,.55,1.39,1.56,2.41):box(0,-3.29,h,6,.07,.085,night)
   roof(7.55,7.38,z,1.903,1)
for i in [-1,1]:
 for j in range(9):
  x=i*R(2.45,4.33);y=-39.8-j*2.094
  h=R(1.38,2.1)
  maple(x,y,R(.084,1.7),h,R(1.3,1.76),int(j%4==1))
finish('Lacquer galleries and cliff stairs')
layer('31   /   Offerings at the roof line')
def line(x):return (x,-43.6+.11*x,22.29+.031*x*x-.18*x)
def rib(i,x,L,w):
 # Two hinged strips at the fork. The phase travels down the tape and the knot remains at rest.
 xx,yy,zz=line(x);target=choice(['f92037','f92c26','e51e2e','fb2941','e43214','f8782a'])
 def pt(t,q,f):
  a=t*5-f*.116+i*1.5
  return (xx+L*(.071*sin(a)-.14)*t+q*w*cos(.94*sin(a)*t+.2),yy+L*t*(.239*sin(a*.67)+.11)+q*w*.73*sin(a)*t,zz-L*t*(.97-.035*cos(a))+.086*q*t)
 for j in range(13):
  for side in (-1,1):
   a=j/13;d=(j+1)/13
   face([pt(a,side,0),pt(a,0,0),pt(d-.066*(j==12),0,0),pt(d,side,0)],(choice(['ffb832','ec9534']) if j in (1,10) else shade(target,(.94 if side==1 else .69)*R(.87,1.08))),'Silk')
 o=finish('Red prayer silk %02d'%i,(xx,yy,zz))
 o.shape_key_add(name='Knot')
 for f in range(425,566,5):
  k=o.shape_key_add(name='Breeze  %d'%f,from_mix=False)
  for id,p in enumerate(k.data):
   j=id//8;cor=id%4;t=(j+(cor>1))/13
   if cor==2 and j==12:t-=.066
   q=(-1 if id%8<4 else 1) if cor in [0,3] else 0
   p.co=Vector(pt(t,q,f))-o.location
  for h,c in ((f-5,0),(f,1),(f+5,0)):kset(k,'value',h,c)
for x in [-10,10]:
 a,b,c=line(x)
 cyl(a,b,0,.166,c+.5,'692b29',N=9)
 for j in range(4):cyl(a,b,c-.08*j,.22,.055,'d9863a',N=10)
 lamp(a,b,c-.48,1.6)
chain([line(i*.4) for i in range(-25,26)],.027,'703026','Ink',6)
finish('Cross wind • braided cord')
for i,x in enumerate([-6.9,-5.9,-5.17,-4.5,-3.23,-1.78,-.37,.82,2.06,3.4,4.57,5.66,6.55]):
 p=line(x);cyl(*p,.105,.082,'984126',N=7)
 finish('Knot')
 if i in (2,4,7,9,11):sprig(*p,R(1.73,2.06),i%4)
 else:rib(i,x,R(1.37,2.22),R(.085,.165))
layer('32   /   A flight of swifts')
# Dark, fork-tailed shapes scatter above the fast train. Shoulder and carpal joints beat separately.
for j in range(13):
 body=B.data.objects.new('Air current %02d'%j,None);coll.objects.link(body)
 beam((-.18,0,-.025),(.139,0,.012),.034,'070b21','Far',7,.041)
 beam((.11,0,.01),(.209,0,.007),.052,'03051d','Far',8,.003)
 for a in (-1,1):
  face([(-.09,0,-.03),(-.14,a*.038,-.01),(-.275,a*.114,-.024),(-.17,0,0)],'040720','Far')
 finish('Body and fork').parent=body
 for side in (-1,1):
  face([(.1,0,0),(.146,side*.237,.025),(-.02,side*.231,-.018),(-.118,0,-.016)],'070921','Far')
  inner=finish('Shoulder');inner.parent=body
  face([(.146,side*.237,.025),(.05,side*.378,.081),(-.231,side*.576,.176),(-.045,side*.291,.006),(-.019,side*.227,-.018)],'07091c','Far')
  outer=finish('Sickle wing',(.05,side*.23,.007));outer.parent=inner
  for f in range(318,410,2):
   phase=.56*f+1.21*j;beat=.39+.19*sin(f*.21+j)
   kset(inner,'rotation_euler',f,(side*(.16+beat*sin(phase)),0,0))
   kset(outer,'rotation_euler',f,(side*(.52*sin(phase-.93)-.23),0,0))
 x=R(-8.3,5.86);y=R(-65.5,-56.8);h=R(29.69,37.48)
 body.scale=(.7,)*3
 for f in range(318,419,5):
  t=f-350
  kset(body,'location',f,(x+.227*t,y+.108*t,h+.12*t+.155*sin(.56*f+1.21*j)))
  kset(body,'rotation_euler',f,(.52*sin(j+t*.06),-.36+.11*cos(t*.15+j),.484+.3*cos(t*.07+j)))
# Remove the off-axis approach units on the lens cut. Clip their exposure once completely behind camera.
for group in layers.values():
 if group.name.startswith(('30 ','31 ','32 ')):
  for o in group.objects:
   kset(o,'hide_render',1,True);kset(o,'hide_render',327,False)
   if group.name.startswith('32 '):kset(o,'hide_render',423,True)
# Add the intangible sparking wake of the engine and a small canopy of sparks.
layer('33   /   Spark drafts')
for i in range(6):
 for j in range(64):
  x=R(-18,19);h=R(24,33)
  disk(x,R(-75,-70),h,R(.003,.028),choice(['ff682f','ff5422','ffaa55','ff3669']),'Fire',7)
 o=finish('Rail dust')
 for f in range(319,427,15):
  kset(o,'location',f,((f-362)*.101,.35*sin(i+f*.044),i*.165+sin(i+.051*f)+.043*(f-357)))
 for f,val in [(1,True),(327,False),(420,True)]:kset(o,'hide_render',f,val)
# Match the precise Rainbell population by the final frame when the new set is behind the camera.
for name,grp in layers.items():
 if name[:2].isdigit() and int(name[:2])>=22:
  for ob in grp.objects:
   if ob.hide_render or name.startswith(('32 ','33 ')):continue
   kset(ob,'hide_render',565,False);kset(ob,'hide_render',566,True)
s.frame_set(1)
# Preserve the incoming camera and path tracer at the handoff.
try:
 kset(s.cycles,'min_transparent_bounces',476,12)
 kset(s.cycles,'min_transparent_bounces',565,0)
except TypeError:
 s.cycles.min_transparent_bounces=12
s['Study']='06 • 576 frames at 24 fps. Frame 577 matches the first frame of Rainbell III.'
s.render.filepath='//mountain/';s.frame_set(1)
for screen in B.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=0;sp.clip_end=900;sp.shading.color_type='VERTEX';sp.shading.light='FLAT'
print('NEW FACES',total)
B.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
