"""Shandao | Rainbell  •  III. Blender 4.3 scene builder."""
import bpy as B, math, random, numpy as np, os, sys, time
from pathlib import Path
from mathutils import Vector, Quaternion
from math import cos,sin,tau,pi,atan2,sqrt
from functools import lru_cache
from contextlib import contextmanager
home=Path(__file__).resolve().parent.parent
target=home/'Shandao-Village-V3.blend'
if not B.app.background or target.exists():raise RuntimeError("Run the builder in background in a new folder with no existing .blend")
if B.app.version[:2]!=(4,3):raise RuntimeError('The scene builder requires Blender 4.3.x. The original packed .blend can also be used directly.')
random.seed(44781)
R=random.uniform; choice=random.choice; rand=random.random
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene;s.name='山道  •  Rainbell  •  III'
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=1;s.cycles.transmission_bounces=0;s.cycles.transparent_max_bounces=24
s.cycles.use_light_tree=False;s.cycles.use_animated_seed=False
s.cycles.preview_samples=8;s.render.use_persistent_data=True;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=10;s.render.filepath='//frames/blue-'
s.render.fps=24;s.frame_start=1;s.frame_end=288
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.render.film_transparent=False
s.world=B.data.worlds.new("Lapis");s.world.color=(.003,.048,.48)
s.render.filter_size=1.42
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
  if kind=='Cobalt':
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
 if k not in mats:mats[k]=mat(k)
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
def corbel(x,z,y):
 for w,d,off,col in [(.31,.4,0,wood),(.6,.53,.12,'742332'),(.44,.74,.24,red),(.84,.89,.36,'511528')]:
  box(x,y-.27*d,z+off,w,d,.119,col,'Carved')
 box(x,y-.48,z+.35,.15,.16,.12,'ceb079')
def section(w,h,tier,lit,rich):
 H=h-.86; pal=choice(['fa341b','ff4a1e','ff2c1b','c9261a','ff5c25','df1f2d']) if lit else choice(['101637','172650','25172c'])
 if lit and rand()<.09:pal='0ca9ad'
 windows=max(2,round(w/1.84));bay=(w-.47)/windows
 for j in range(windows):
  u=-w/2+.235+bay*(.5+j)
  base=.34 if tier==0 else .49
  ht=H-base
  front(u,-.036,base,bay-.16,ht,pal,'Paper' if lit else 'Ink')
  if rich:
   # Lattice transom over sliding panels
   for q in (.02,.72,.9,1):box(u,-.084,base+ht*q,bay-.09,.102,.062,black,'Carved')
   for a in range(1,8):
    q=u+bay*(a/8-.5);sub=a%2==1
    if not sub or tier==0:box(q,-.097,base+ht*.5,.038 if sub else .064,.094,ht,night,'Carved')
    if sub:front(q,-.116,base+ht*.72,.035,ht*.28,black)
    if a%2==1:
     v=base+ht*.81
     chain([(q-bay*.12,-.138,v),(q,-.138,v+.145),(q+bay*.12,-.138,v),(q,-.138,v-.145),(q-bay*.12,-.138,v)],.018,black)
   if tier==0:
    box(u,-.092,.44,bay-.1,.113,.86,choice([night,wood,'181532']),'Carved')
    for a in range(4):box(u+bay*((a+.5)/4-.5),-.16,.49,bay*.216,.055,.58,'22203b','Carved')
   else:
    for a in [-1,1]:box(u+a*bay*.456,-.11,base+ht/2,.05,.085,ht,wood)
   if lit and rand()<.66:
    for q in range(7):
     x=u+R(-.33,.33)*bay
     front(x,-.061,base+ht*.91,R(.015,.083),R(.08,.24),shade(pal,.71),'Paper')
   if tier==0 and rand()<.5:
    for q in range(4):
     x=u+bay*((q+.5)/4-.5)
     box(x,-.23,H-.21,bay*.23,.065,.45,choice(['65142a','531531','25172e']),'Carved')
     disk(x,-.266,H-.2,.058,'f84129',n=8)
  else:
   front(u,-.05,base+.77*ht,bay,.066,black,'Far')
   for a in [-.275,0,.275]:front(u+bay*a,-.053,base,.062,ht,night,'Far')
 for j in range(windows+1):
  x=-w/2+.235+bay*j
  box(x,-.103,h/2,.194,.235,h,choice([wood,'261529','3f131b']),'Carved')
  if rich:
   for q in [.26,H,H+.14]:box(x,-.115,q,.234,.27,.078,red)
   corbel(x,h-.68,-.13)
   box(x-.062,-.226,h/2,.018,.019,h*.88,'ad3930')
   if rich>1:
    for _ in range(22):
     x1=x+wear.uniform(-.092,.074)
     u1=wear.uniform(.31,h-.34)
     width=wear.uniform(.003,.035)
     face([(x1,-.226,u1),(x1+width,-.226,u1-.061),(x1+.006,-.226,u1+wear.uniform(.02,.29))],wear.choice(['100f1f','b35732','763b26','211526']))
    if wear.random()<.43:
     z=wear.uniform(.5,1.95)
     for t in (z,z+.131):
      box(x,-.15,t,.213,.218,.087,'15152b')
      for j in (-.064,.064):disk(x+j,-.27,t,.016,'b36336',n=6)
 for j in [.17,H+.14,h-.23]:box(0,-.134,j,w,.24,.17,wood,'Carved')
 if tier and rich:
  box(0,-.43,-.04,w+.25,1.12,.24,black,'Carved')
  for i in range(int(w*5)):
   a=-w/2+w*i/int(w*5);box(a,-.898,.42,.048,.084,.79,wood)
   if i%5==0:
    box(a,-.895,.48,.124,.13,1,night)
    box(a,-.895,.984,.16,.16,.07,'86202a')
  for q in [.19,.68,.8]:box(0,-.886,q,w+.12,.14,.077,red if q==.8 else night)
def shop(w,d,n,h,detail=1):
 box(0,d/2,n*h/2,w,d,n*h,choice(['0e0e27','12142d','22152b']),'Carved')
 for j in range(n):
  with loc(0,0,h*j):
   lit=rand()<(.72 if detail else .51)
   section(w,h,j,lit,detail)
   if j<n-1:
    with loc(0,.14,h-.038):roof(w+.43,2.92,0,.65,detail)
   if detail and (j==0 or rand()<.57):
    for xx in [-w*.39,w*.39]:
     if rand()>.78:continue
     f=R(.77,1.15)
     beam((xx,0,h-.42),(xx,-1.37,h-.42),.062,'490e1b')
     lamp(xx,-1.24,h-.66,f)
   if detail:
    # side panels
    for side in [-1,1]:
     with loc(side*(w/2+.01),d/2,0,side*pi/2):
      for q in [-1,0,1]:
       front(d*q*.27,-.026,.63,d*.203,h-1.6,choice(['0c1434','961e1a','cb2825']),'Paper')
       for i in [-1,0,1]:front(d*(q*.27+i*.053),-.032,.58,.055,h-1.47,night)
       front(d*q*.27,-.037,h-1.26,d*.26,.062,black)
 with loc(0,d/2-.19,n*h-.05):
  box(0,0,.55,w*.84,d*.74,1.17,dark)
  roof(w+1.04,d+2.02,0,1.38+w*.048,detail)
def buildings():
 layer('02  /  Eaves along the lane')
 for side in [-1,1]:
  for i,(y,w,n) in enumerate([(-26,8.4,3),(-17.34,7.9,2),(-7.56,6.8,2),(-.41,7.28,2),(6.51,6.33,3),(13,6.34,2),(19.7,6.85,2)]):
   if side>0 and i in [2,4,6]:n-=1
   if side<0 and i==3:n+=1
   with loc(side*R(4.34,4.85),y,0,-side*pi/2):shop(w,5.8,n,3.64,2 if i>1 else 1)
   finish('Quayside • '+('west' if side==-1 else 'east')+' %02d'%i)
 layer('03  /  Village  •  hillside')
 for row in range(2):
  for side in [-1,1]:
   for j in range(8):
    with loc(side*(11.64+9*row),-21+j*8.52,R(.14,2.2)+row*2.3,-side*pi/2):
     shop(R(6.5,8.5),6.7,random.randint(2,4),3.16,0)
   finish('Inland lane %s • %s'%(row,side))
 for row in range(4):
  for j in range(-5,6):
   if abs(j)<2 and row==0:continue
   with loc(j*8.53+R(-2.9,2.9),31+row*9+R(-.45,.45),R(-1,2)+2.8*row,R(-.24,.24)):
    shop(R(6,9),7.52,random.randint(1,4),3.07,0)
    box(0,4,-7,7,7,14,dark,'Far')
  finish('Skyline %02d'%row)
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
def tower():
 layer('05  /  Transmission')
 with loc(7.3,65):
  cyl(0,0,1,6.5,15,'041034','Far',32,r2=5.8)
  for (z,r,r2,h,n) in [(15,6.0,5.12,13,6),(28,5.24,4.42,4,2),(32,4.25,3.48,7,4),(39,3.58,3.24,4,2),(43,3.28,2.35,3.36,2)]:
   cyl(0,0,z,r,h,'081332','Far',36,r2)
   for a in range(36):
    with loc(0,0,z,a*tau/36):
     beam((0,-r,0),(0,-r2,h),.103,'091d4a','Far')
     for i in range(n):
      t=(i+.22)/n;xx=(r*(1-t)+r2*t)*.118
      if rand()<.43:continue
      for j in range(2):
       q=t+.056*j
       if q>.94:continue
       front(xx*.62,-(r*(1-q)+r2*q)-.02,h*q,xx*R(.37,.69),.25,'ff291c' if i%2 else 'ee213a','Fire')
   for q,ext,ch,off in [(r,.46,.46,0),(r,.95,.135,.44),(r,.63,.14,.72)]:
    cyl(0,0,z+off,q+ext,ch,'030922','Far',36)
   for a in range(20):
    with loc(0,0,z,a*tau/20):front(0,-r-.84,.37,.137,.29,'ff1335','Fire')
  for j in range(6):cyl(0,0,46+j*.414,2.85-j*.43,.41,'06112e','Far',24)
  cyl(0,0,48,.15,5,'0c2150',N=9,r2=.046)
  for i in [-1,1]:
   cyl(i*1.83,0,46,.081,2.66,dark,N=8,r2=.039)
   cyl(i*1.83,0,48.45,.09,.21,'ff3028','Fire')
  cyl(0,0,52.84,.136,.31,'ff2020','Fire')
 finish('Signal • red windows').scale.z=1.063
 # mountain silhouettes
 for j,y in enumerate([140,117,97]):
  path=[]
  for a in range(-100,101):
   x=1.53*a;z=27-j*6+3*cos(a*.22+j)+2*cos(a*.099-j)+R(-.8,.8)+1.7*sin(a*.51)+abs(a)*.26
   path.append((x,y,z))
  for a,b in zip(path,path[1:]):face([(a[0],y,-1),(b[0],y,-1),b,a],'061138','Far')
 finish('Three ridges')
 front(0,165,-285,850,850,'1159ec','Cobalt');finish('Cobalt cyclorama')
def street():
 layer('04  /  Rain')
 horiz(0,0,-.05,20,85,black)
 for i in range(-67,45):
  x=-6-R(0,1.5);y=i*.46
  while x<5:
   w=R(.54,1.62);z=R(.0,.008)
   X=x+w-.014;Y=y+.446;c=R(.027,.129)
   P=[(x,y+c,z),(x+c,y,z),(X-c,y,z),(X,y+c*.9,z),(X,Y-.046,z),(X-.06,Y,z),(x+c,Y,z),(x,Y-.036,z)]
   face(P,choice(['0a1549','20367a','193f8b','162a65','070d3a']),'Wet stone')
   for k in range(8):
    b=P[k];a=P[k-1];off=(0,.0,-.048)
    face([a,tuple(np.add(a,off)),tuple(np.add(b,off)),b],choice([dark,'142252',ink]))
   if rand()<.86:
    a=R(.07,.39)*w;dl=R(.08,.31)*w
    face([(x+a,y,z+.0007),(x+a+dl,y,z+.0007),(x+a+.05,y+R(.004,.018),z+.0007)],choice([slate,'142468','354273','020416','02061e']))
   if rand()<.29:
    n=x+w*.53
    for l in range(3):
     u=n+R(-.17,.17)
     face([(n,y+.123*l,z+.001),(u,y+.123*(l+1),z+.001),(n+.017,y+.123*l,z+.001)],black)
     n=u
   x+=w
 finish('Slate • mirrored seams')
 for side in [-1,1]:
  with loc(4.05*side,5,0,-side*pi/2):
   for i in range(-22,25):
    box(i,0,.08,.993,1.47,.215,choice(['22224a','111548','351931','0e1c51']))
    box(i,-.65,.165,.986,.24,.125,'132252')
    for j in range(3):box(i-.37+.26*j,-.36,.21,.029,.33,.02,black)
    for j in range(4):
     x=i+rand()-.5;z=R(.032,.139)
     face([(x,-.783,z),(x+.24,-.783,z+.009),(x+.167,-.783,z+.016)],'273361')
    if rand()<.44:
     for a in range(29):
      x=i+R(-.155,.155);y=-.84+R(-.108,.035)
      face([(x,y,.006),(x+R(-.24,.22),y+.044,R(.12,.38)),(x+.037,y,.01)],choice(['080923','0d1835','163065','39334e']))
  finish('Drainstones')
 # drifting pools of lacquer pigment along the street
 for i in range(450):
  x=R(-3.46,3.46);y=R(-15,20);f=R(.034,.167)
  with loc(x,y,.012,R(0,tau)):
   face([(-f,0,0),(0,-f*.27,0),(.53*f,0,.002),(0,.24*f,0)],choice(['05081a','06132b','371532','722039','dc3223']))
 finish('Fallen leaves')
def rail():
 layer('06  /  Through train')
 with loc(0,-12,6.4):
  box(0,0,-.45,90,3.9,.75,black);box(0,-1.97,-.35,90,.09,.35,'102154')
  for z in [-.78,-.147,-.02]:box(0,-2,z,90,.14,.058,slate)
  for y in [-1.7,-.9,0,.9,1.7]:box(0,y,-.866,90,.175,.165,'2e2b4f')
  for j in range(-18,19):
   box(j*2,0,-.853,.188,3.98,.195,'26162b')
   for a in [-1,1]:
    box(j*2+a*.38,-2.06,-.5,.58,.04,.16,'d52426' if j%3==0 else '1d1e42','Paper')
  for x in [-18,-3.88,3.88,18]:
   box(x,0,-3.65,.67,2.36,6.22,'0a1131');box(x,0,-1.11,.97,3.6,.51,'201534')
   for a in [-1,1]:
    beam((x,0,-2.68),(x+a*1.91,0,-.82),.24,'101530',N=4)
   for k in range(3):box(x,0,-2.3+k*.46,.787,2.5,.084,wood)
  for a in [-1,1]:
   beam((4*a,-1.7,.1),(4*a,-1.7,4.9),.083,'100f26')
   box(a*3,-1.7,4.59,2.15,.18,.14,dark)
   box(a*2.2,-1.7,4.33,.18,.18,.54,black)
   box(0,a*1.05,4.07,74,.037,.036,black)
  for j in range(-20,21):
   box(j*1.54,-1.84,.22,.052,.074,.64,black)
  box(0,-1.84,.525,68,.064,.063,night)
  finish('Overpass / riveted steel')
  for i in range(5):
   with loc(-i*12.21,0,.17):
    box(0,0,1.56,11.99,2.86,2.83,'338988','Carved')
    box(0,0,2.92,11.75,2.68,.33,'457582')
    box(0,0,.262,11.83,2.87,.34,night)
    # Livery, a single continuous line of reflected amber along lower doors
    for j in (-5,-1,1,5):
     front(j,-1.56,1.15,1.82,.035,'52edd6','Fire')
    for ax in range(30):
     box(ax*.38-5.6,0,3.097,.036,2.44,.038,'153657')
    for a in [-4,4]:
     box(a,0,3.179,2.66,1.91,.28,'12294a')
     box(a,0,.02,1.4,2.64,.32,black)
    for z,d,h,c in [(.56,.11,.093,'ff0a71'),(.72,.098,.04,'ffcf59'),(2.74,.06,.056,'0effda')]:
     box(0,-1.46,z,11.96,d,h,c,'Fire')
    for j in range(-5,6,2):
     for x1 in [j-.82,j+.82]:
      front(x1,-1.52,.877,.088,.069,'191331')
     front(j,-1.524,.831,1.83,.037,'171730')
     if j in [-3,3]:
      for a in [-1,1]:
       x=j+a*.417;box(x,-1.463,1.63,.81,.038,2.45,night)
       front(x,-1.487,.46,.751,2.32,'278991')
       front(x,-1.51,1.26,.61,1.24,black)
       front(x,-1.52,1.32,.51,1.12,'09e2da','Paper')
       front(x,-1.54,.58,.739,.154,'ff0e7e','Fire')
     else:
      box(j,-1.478,1.856,1.832,.048,1.54,night)
      front(j,-1.51,1.21,1.645,1.31,'13a4ba','Paper')
      front(j,-1.53,1.21,1.645,.15,'ffb639','Paper')
      front(j,-1.53,2.31,1.645,.137,'91fff2','Fire')
      for a in [-1,1]:
       front(j+.49*a,-1.541,1.28,.04,1.19,night)
      front(j,-1.54,2.17,1.645,.041,night)
      for a in range(9):front(j-.602+a*.15,-1.538,2.064,.044,.199,'0c4f6a')
    for x1 in (-5,1,5):
     front(x1,-1.58,2.688,.99,.222,'001529')
     for line in range(11):
      front(x1-.387+line*.072,-1.593,2.74,.042,.108 if line%3 else .065,'fa4315','Paper')
    # Amber grab rings, scattered reflections and panel repairs
    for j in (-5,-1,1,5):
     for x2 in (-.61,-.21,.21,.61):
      front(j+x2,-1.552,2.08,.026,.22,'113344')
      ring(j+x2,-1.553,2.022,.058,.024,'102f41',n=12)
     for x2 in (-.5,.41):
      face([(j+x2,-1.558,1.477),(j+x2+.135,-1.558,1.477),(j+x2+.427,-1.558,2.38),(j+x2+.335,-1.558,2.38)],'58dedf','Silk')
    for j in range(24):
     x2=wear.uniform(-5.73,5.76)
     front(x2,-1.549,wear.uniform(.78,1.0),wear.uniform(.08,.32),wear.uniform(.004,.019),'6dc0b7')
    box(6.002,0,1.8,.042,2.59,1.3,night)
    box(6.04,0,1.88,.045,2.15,.944,'00a5a4','Paper')
    for y in [-1,1]:box(6.05,y,.94,.048,.33,.18,'d8ffff','Fire')
  ob=finish('Crossing • five cars',(0,-12,6.4))
  for f,X in [(1,-14),(97,89)]:
   ob.location.x=X;ob.keyframe_insert('location',frame=f)
  for fc in ob.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='LINEAR'
def lines():
 layer('07  /  Wires')
 for idx,(y,z) in enumerate([(-28,7.1),(-20,14.8),(-9.27,8.2),(-1.2,7.4),(7.5,9.75),(13.9,7.12),(19,8.76)]):
  for a in range(random.randint(3,6)):
   v=R(-3.6,3.6);sag=R(.82,2.74);dz=R(-1.94,1.94)
   chain([(-6+12*t,y+t*v,z+dz*t-sag*4*t*(1-t)) for t in np.linspace(-.38,1.38,39)],R(.014,.032),black)
 for side in [-1,1]:
  for i in range(4):
   y=-4+7*i;x=side*3.59
   cyl(x,y,0,.084,8.8,'121326',N=7)
   box(x,y,8,1.44,.141,.082,night)
   for u in [-.54,-.23,.38]:
    cyl(x+u,y,8,.072,.262,black,N=6)
    chain([(x+u,y+7*t,8.18-3.1*t*(1-t)) for t in np.linspace(0,1,12)],.016,black)
 finish('Copper braid')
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
   for j in range(100):
    dx=R(-1,1)*scale;dy=R(-.64,.64)*scale;dz=R(-.37,.37)*scale
    f=R(.047,.175)*scale
    p=x+dx;q=y+dy;u=z+dz*.85-dx*dx*.096;f*=.84 if light else .63
    c=shade(hue,R(.45,1.13)) if rand()<.87 else choice(['fe4b19','f5311c','ff7334','b71827'])
    phi=R(-1.4,1.4);h1=cos(phi);h2=sin(phi)
    if not light and u<4.52:continue
    pts=[(-1,0),(-.44,.06),(-.72,.5),(-.133,.29),(0,.99),(.27,.29),(.84,.6),(.46,.12),(1,0),(.16,-.3),(0,-.52),(-.14,-.28)]
    face([(p+(i*h1-k*h2)*f,q+k*f*.85,u+(i*h2+k*h1)*f*.68) for i,k in pts],c,'Far')
 bough(x,y,z,scale*1.59,rootang,0,scale*.29,5)
def shrineLamp(x,y,z,f):
 with loc(x,y,z,pi/4):
  for w,u,h in [(1,0,.14),(.77,.14,.17),(.52,.31,.13),(.34,.44,.71),(.69,1.15,.12),(.78,1.27,.076),(.84,1.91,.115)]:
   box(0,0,(u+h*.5)*f,f*w,f*w,h*f,'171c3a')
  for x1 in [-.27,.27]:
   for y1 in [-.27,.27]:box(x1*f,y1*f,1.62*f,.056*f,.056*f,.61*f,'120e21')
  box(0,0,1.62*f,.44*f,.44*f,.59*f,'ff8429','Fire')
  for u in (1.4,1.76):box(0,0,u*f,.56*f,.56*f,.034*f,night)
  cyl(0,0,1.98*f,.741*f,.367*f,night,N=4,r2=.089*f)
  cyl(0,0,2.26*f,.135*f,.19*f,'48213a',N=8,r2=.052*f)
def gate():
 layer('08  /  Aperture')
 with loc(0,24.25,0):
  z=3.16;r=2.52;n=108
  # stone sleeves and radial masonry
  for j in range(n):
   a=j*tau/n;b=(j+1)*tau/n
   def pt(ang,R,Y):return (R*cos(ang),Y,z+R*sin(ang))
   def stretch(ang):
    k=5.5/max(abs(cos(ang)),.001);l=(3.22 if sin(ang)>0 else 3.22)/max(abs(sin(ang)),.001)
    return pt(ang,min(k,l),0)
   face([pt(a,r,0),stretch(a),stretch(b),pt(b,r,0)],'192452','Wash')
   face([pt(a,r,-.23),pt(b,r,-.23),pt(b,r,1),pt(a,r,1)],'9c3125' if j<60 else 'e34b22','Paper')
   face([pt(a,r+.12,-.112),pt(a,r+.48,-.112),pt(b-.003,r+.48,-.112),pt(b-.003,r+.12,-.112)],choice(['3c2745','293862','232c51','331b39','141d48']))
  for radius,width,depth,col,k in [(r,.031,-.25,'ffb54b','Fire'),(r+.031,.063,-.241,'ae2311','Paper'),(r+.094,.069,-.231,black,'Ink'),(r+.163,.036,-.212,'92432f','Ink'),(r+.48,.084,-.132,night,'Ink'),(r+.564,.024,-.129,'814631','Ink'),(r+.588,.064,-.123,black,'Ink')]:
   ring(0,depth,z,radius,width,col,k,108)
  for j in range(48):
   a=(j+.5)*tau/48
   if j%4==0:disk((r+.34)*cos(a),-.151,z+(r+.34)*sin(a),.052,'d77743',n=9)
  for side in [-1,1]:
   for j in range(17):
    ht=j*.355+.09;startx=sqrt(max(0,3.17**2-(z-ht)**2))
    lx=max(.03,startx)
    while lx<5.46:
     dx=min(R(.5,1.67),5.5-lx)
     if dx<.029:break
     box(side*(lx+dx*.5),-.028,ht,dx-.018,.071,.337,choice(['202652','181f42','111d41','141938','1b2545']),'Wash')
     lx+=dx
   for x in [3.47,4.43]:
    box(x*side,-.22,3.55,.263,.467,5.78,wood,'Carved')
    box(x*side,-.31,1.53,.47,.57,.98,'1a1532')
    corbel(x*side,5.9,-.36)
   box(side*3.95,-.2,3.88,.69,.204,3.89,night)
   with loc(side*3.95,-.304,2.16):tex(0,-.019,0,.611,3.51,'linen0')
   box(side*3.24,-.15,5.993,2.66,2,.131,'4a1530')
   lamp(side*3.1,-1.03,5.862,1.32)
  for v,col in [(6.14,'190914'),(6.29,'6d1c27'),(6.43,night)]:box(0,-.087,v,11.62,.69,.136,col)
  with loc(0,.42):
   roof(12.46,3.45,6.55,1.21,2)
   box(0,0,6.845,11,.98,.74,dark)
   box(0,0,7.39,10.39,.47,.73,night)
  finish('The moon gate • stone and copper')
  # steps
  for j in range(8):
   y=-4.34+j*.433;h=.14*(j+1)
   box(0,y,h*.5,8.52,.46,h,'131c43','Wash')
   box(0,y-.197,h-.024,8.54,.091,.041,slate)
   for q in range(-4,4):
    horiz(q+.51,y,h+.005,.99,.424,choice(['142044','441c33','101847']),'Wet stone')
    if abs(q+.59)<1.79:
     box(q+.52,y-.248,h-.011,R(.35,.95),.014,.018,choice(['e3411c','ff8c46','ec3109']),'Paper')
  box(0,.55,.55,9.88,2.71,1.1,'09132b');horiz(0,1,1.122,11,3.76,'432332','Wet stone')
  for side in [-1,1]:
   for j in range(8):
    x=side*2.98;y=-4.35+j*.433;h=.14*(j+1)
    box(x,y,(h+.12)*.5,.47,.451,h+.24,'141330')
    if j in (0,6):shrineLamp(x,y,h+.25,.918)
  finish('Eight steps')
  # Courtyard beyond. Wide warm disc behind a real tree silhouette
  horiz(0,8,1.102,16,14,'371630','Wet stone')
  # The sunset chamber rises behind the gate under a second pair of eaves
  front(0,12,.98,14,12.7,'e93816','Dusk')
  for j in range(2):
   y=11.5-j*.43
   pts=[]
   for i in range(-30,31):
    x=i*.28;zz=2.62-j*.58+.15*cos(i*.6)+R(-.13,.13)+.11*abs(i)
    pts.append((x,y,zz))
   for a,b in zip(pts,pts[1:]):face([(a[0],y,1),(b[0],y,1),b,a],['ab192a','580e22'][j],'Ink')
  disk(.54,10.87,4.48,1.6,'ffcf76','Sun',144)
  for h in [3.48,3.51,3.57]:
   front(1.98,10.73,h,R(1.2,3.29),.022,'ed5220','Paper')
  for i in range(-6,7):
   x=i*.85
   box(x,6,1.61,.09,.094,.97,black)
   box(x,6,2.118,.18,.17,.086,wood)
   cyl(x,6,2.15,.057,.13,'fa7e21','Paper',r2=.012)
  for zz in [1.44,1.84,1.97]:box(0,6,zz,12,.1,.078,night)
  finish('Twilight • vermilion')
  keep=random.getstate()
  with loc(0,6.3,0):
   # Steep tiled surface protects the top of the distant diorama
   for j in range(-41,41):
    x=j*.185
    face([(x,-5.86,10.15),(x+.186,-5.86,10.15),(x+.186,6.3,13.79),(x,6.3,13.79)],choice([night,'0a1e40','0d2a51']))
    beam((x,-5.86,10.15),(x,6.3,13.79),.059,top,N=4)
   box(0,-5.9,8.39,12.92,.46,3.53,'121938','Carved')
   for x in [-5.41,-3.57,-1.79,0,1.79,3.57,5.41]:
    front(x,-6.15,8.24,1.19,1.6,'9b1e21','Paper')

    for a in [-.34,0,.34]:front(x+a,-6.16,8.15,.058,1.86,night)
    box(x-.8,-6.21,9.13,.153,.36,2.03,wood)
    for z1 in (9.5,):front(x,-6.2,z1,1.31,.054,black)
   with loc(0,-4.7):roof(14.84,4.48,10.44,1.06,1)

  finish('Temple above the evening court')
  random.setstate(keep)
  maple(-1.84,3.12,1.1,1.11,1.37,1)
  finish('The far maple')
  shrineLamp(.76,3.71,1.107,.67);shrineLamp(1.91,4.2,1.107,.5)
  finish('Inside')
def pail(x,y,z,r,paint=False):
 col=choice(['682d29','50332b','462536'])
 cyl(x,y,z,r*.74,r*1.52,col,'Carved',14,r)
 for a in [.18,1.18,1.44]:
  cyl(x,y,z+a*r,r*(.795+.168*a),r*.076,'1c1222',N=15)
 for j in range(14):
  a=j*tau/14
  beam((x+.74*r*cos(a),y+.74*r*sin(a),z),(x+r*cos(a),y+r*sin(a),z+1.52*r),.007,night)
 if paint:
  cyl(x,y,z+1.52*r,r*.94,.009,'e21535','Ink')
  beam((x,y,z+r),(x-.7*r,y-r*.46,z+2.61*r),.044,'c2805c',N=8)
  for i in range(7):
   a=4.1+R(-1,1)
   beam((x+r*cos(a),y+r*sin(a),z+r*1.54),(x+r*.93*cos(a),y+r*.93*sin(a),z+r*R(.76,1.5)),.02,'ee2432',r2=.008)
def herbs(x,y,z,r):
 for a in range(13):
  u=x+R(-.23,.23)*r;v=y+R(-.2,.2)*r;h=z-r*R(.47,1.27)
  beam((x,y,z),(u,v,h),.009,choice(['5f4731','863727','446136']),N=3)
  for i in range(6):
   k=R(.21,.98);j=x+(u-x)*k;d=y+(v-y)*k;l=z+(h-z)*k
   g=r*R(-.21,.21)
   face([(j,d,l),(j+g*.74,d-.046,l-r*.049),(j+g,d-.067,l-.24*r),(j+g*.23,d,l-r*.12)],choice(['795133','303622','1f2533','b96b24','130e19']))
 cyl(x,y,z-.134*r,.088*r,.11*r,'ba352a',N=7)
def props():
 layer('09  /  The apothecary')
 # The sign is an enamel blade with its own bracket, clear of the shop wall
 with loc(2.67,2.55,3.03,-.108):
  box(0,0,1.588,1.29,.27,3.195,'221b39')
  tex(0,-.144,0,1.319,3.203,'tube')
  for z in (.422,2.738):
   box(1.18,0,z,1.69,.23,.148,black)
   box(1.1,-.146,z,1.72,.023,.073,'f50e65','Fire')
  for x in (-.597,.44):box(x,-.122,1.619,.022,.03,3.04,'ff4592','Fire')
  chain([(.51,0,2.83),(.87,-.05,2.373),(1.41,.11,2.42),(1.62,0,2.8)],.023,black)
 finish('山道 • 04B blade')
 for side,y in [(-1,.67),(1,11.45)]:
  with loc(side*3.92,y,.173,-side*pi/2):
   box(0,0,1.26,4.86,.24,2.61,'261626')
   tex(0,-.129,.15,4.59,2.33,'wash'+str(int(side==1)))
   for x in [-2.38,2.38]:box(x,-.14,1.36,.15,.18,2.8,'30162b','Carved')
   for z in [.12,2.57]:box(0,-.197,z,4.92,.135,.16,night)
   box(0,-.26,2.81,5.3,1.12,.18,'162050')
   for x in [-1.42,1.93,.72]:
    pail(x,-.52,.04,R(.186,.325),True)
   for j in range(33):
    xx=R(.36,1.78);yy=R(-1.22,-.4)
    horiz(xx,yy,.051 if yy>-.63 else -.15,R(.012,.1),R(.014,.053),'b42043')
  finish('Three peaks • brushed plaster')
 for side,y in [(-1,5.18),(1,6.12),(-1,15.71),(1,-6.91)]:
  with loc(side*4.21,y,.22,-side*pi/2):
   box(0,-.37,.42,3.7,1.12,.85,'180e22','Carved')
   for i in range(-8,9):
    box(i*.212,-.966,.44,.202,.077,.78,choice(['261728','14223b','371628']),'Carved')
   box(0,-.42,.909,3.84,1.17,.106,'7c3033','Carved')
   beam((-1.91,-.746,2.46),(1.91,-.746,2.46),.053,wood)
   for j in range(-3,4):
    x=j*.507
    if j%3!=1:herbs(x,-.754,2.47,R(.54,.84))
    Rj=R(.142,.231)
    cz=choice(['811e21','222248','534568','422e36','163f60'])
    cyl(x,-.634,.966,Rj*.64,.16,cz,N=14,r2=Rj)
    cyl(x,-.634,1.126,Rj,.188,cz,N=14,r2=Rj*.68)
    cyl(x,-.634,1.313,Rj*.57,.07,wood,N=12)
    front(x,-.638-Rj,1.135,.147,.142,'d88652')
    front(x,-.644-Rj,1.166,.026,.078,red)
   for j in [-1.68,1.68]:
    box(j,-.77,1.42,.1,.115,2.88,wood)
    pail(j,-1.31,-.185,R(.26,.4))
  finish('Herbs under eaves')
 for i,(x,y,z) in enumerate([(-3.01,-4.47,3.22),(3.06,-5.4,2.82),(-2.87,7.17,3.94),(2.74,10.56,3.73),(-3.23,15.22,2.68),(3.11,17.2,2.58)]):
  with loc(x,y,z,.15*(-1 if x>0 else 1)):
   box(1.04*(1 if x>0 else -1),0,2.42,3.02,.092,.081,night)
   tex(0,0,0,.744,2.39,'linen'+str((i+2)%3))
   for j in [-1,1]:cyl(j*.36,0,-.071,.024,2.5,wood,N=5)
   box(0,0,.021,.79,.067,.055,black)
 finish('Apothecary banners')
 # Fragmented screens below the windows
 for j in range(9):
  side=1 if j%2 else -1
  with loc(4.18*side,-6.1+j*3.18,.0,-side*pi/2):
   if j in (2,5):continue
   pail(0,-.895,.012,.328)
   for l in range(34):
    x=R(-.48,.48);z=R(.68,1.66);y=R(-1.26,-.71)
    face([(0,-.91,.52),(x-.05,y-.05,z-.23),(x*1.16,y,z),(x+.05,y-.074,z-.26)],choice(['13203f','0e212f','1c3952','124649']))
 finish('Woven baskets')
def canopy():
 layer('10  /  Red maple')
 maple(-3.37,9.94,.04,1.49,1.48);finish('Maple • near')
 maple(3.42,17.47,.03,1.53,1.47);finish('Maple • lantern')
 maple(-4.88,-15.44,0,1.62,1.62);finish('Maple • rail')
 # Small cut foil wishes suspended from the cross lane and a knot of string
 for y,z in [(10.6,6.77),(18.3,6.4)]:
  def P(t):return (-4.07+8.14*t,y+.74*t,z-4.4*t*(1-t))
  chain([P(i/32)for i in range(33)],.014,night)
  for i in range(24):
   x,b,height=P(R(.03,.98));f=R(.163,.538);u=R(.08,.183);wind=R(-.16,.068)
   face([(x,b,height),(x+u,b,height),(x+u+wind,b+.037,height-f),(x+wind,b+.037,height-f)],choice(['d72123','7a1423','e79436','15152a','64182b']))
 finish('Paper vows')
def drifting():
 layer('11  /  Crosswind')
 for j in range(34):
  x=R(-2.9,3.5);y=R(-10.3,24);z=R(.5,6);a=R(-1.6,1.6)
  for i in range(6):
   p=R(-1.2,1.2);q=R(-3,3);u=R(-1.2,1.2);f=R(.013,.052)
   face([(p+f*a1,q+f*b1*.36,u+f*(b1+.27*a1)) for a1,b1 in [(-1,0),(-.22,.1),(-.41,.52),(.13,.26),(.15,.89),(.36,.21),(.98,0),(.32,-.14),(.59,-.47),(-.175,-.17)]],choice(['fd422b','ed3225','cb1431','fe7535','fe371c']),'Paper')
  ob=finish('Wind • %02d'%j)
  for f in [1,74,147,220,288]:
   t=f/288
   ob.location=(x+sin(t*7+a*3)*1.37,y+t*2.9,z+1.38-t*3.27+cos(a+t*9)*.42)
   ob.rotation_euler=(a+t*1.62,a*.34+t*3.52,a+t*1.73)
   ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_euler',frame=f)
def mist():
 layer('12  /  Blue smoke')
 def sheet(x,y,z,w,h,rot=0):
  with loc(x,y,z,rot):
   face([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],'ffffff','Atmosphere',[(0,0),(1,0),(1,1),(0,1)])
 for q in [-1,1]:
  for x,y,z,w,h in [(3,-8,.72,4,1.51),(3.05,1.82,1.9,3.8,1.14),(2.9,4,.54,3.4,1.35),(3.3,9.58,.96,4.42,1.75),(3.28,16,.35,5.41,1.18),(3.21,18.95,2,3.41,1.64)]:
   sheet(q*x,y+q*R(-1.35,1.5),z*R(.43,1.24),w,h,q*R(-.49,.49))
  for i in range(10):
   sheet(q*R(4,21),R(13,46),R(7,15),R(8,19),R(1.8,4),R(-.4,.4))
 finish('Mist ‹ layered washes ›')
def camera():
 layer('00  /  Camera • 24 fps')
 cam=B.data.cameras.new('Portrait • fall and glide')
 ob=B.data.objects.new('01  /  Passage',cam);coll.objects.link(ob);s.camera=ob
 cam.lens=24;cam.sensor_fit='VERTICAL';cam.sensor_height=36;cam.clip_end=330;cam.clip_start=.06
 # frame,X,Y,Z, yaw, pitch, bank, lens
 for f,x,y,z,yaw,pitch,roll,L in [
  (1,-3.38,-35.4,15.8,6.8,-6,-3.5,29.5),
  (43,-1.68,-26.78,11.62,5.2,-8.8,-1.5,26.6),
  (76,.134,-19.6,6.59,1.1,-11.01,1.85,24),
  (104,.55,-13.82,2.39,-2.23,-.27,1.98,22.5),
  (132,-.08,-8.72,1.32,1.3,8,0,22.8),
  (159,-.72,-4.35,1.24,5.6,10.88,-1.68,23.1),
  (194,-.21,1.96,1.75,1.92,7.8,-.32,25.4),
  (226,.29,8.40,2.13,-1.98,5.95,.92,27.93),
  (254,.199,13.54,2.47,-1.1,4.65,.2,29.27),
  (276,-.013,15.41,2.79,.06,3.45,0,28.85),
  (288,-.027,15.49,2.84,.18,3.31,0,28.82)]:
  ob.location=(x,y,z)
  ob.rotation_mode='QUATERNION'
  ob.rotation_quaternion=Quaternion((0,0,1),math.radians(-yaw)) @ Quaternion((1,0,0),math.radians(90+pitch)) @ Quaternion((0,0,1),math.radians(roll))
  ob.keyframe_insert('location',frame=f);ob.keyframe_insert('rotation_quaternion',frame=f)
  cam.lens=L;cam.keyframe_insert('lens',frame=f)
 for v in [ob,cam]:
  for fc in v.animation_data.action.fcurves:
   for p in fc.keyframe_points:
    p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
 for f,lab in [(1,'I   /   Rooftops'),(76,'II   /   Crossing'),(126,'III   /   Ink'),(193,'IV   /   Blue lane'),(252,'V   /   Threshold')]:s.timeline_markers.new(lab,frame=f)
 s.use_nodes=True
 n=s.node_tree.nodes;n.clear();links=s.node_tree.links
 render=n.new('CompositorNodeRLayers');render.location=(-340,0)
 glare=n.new('CompositorNodeGlare');glare.glare_type='FOG_GLOW';glare.quality='HIGH';glare.threshold=.53;glare.size=8;glare.mix=-.23;glare.location=(-90,0)
 end=n.new('CompositorNodeComposite');end.location=(200,0)
 links.new(render.outputs['Image'],glare.inputs[0]);links.new(glare.outputs[0],end.inputs[0])
def save():
 print('FACES',total,flush=True)
 s.frame_set(119)
 for screen in B.data.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=0;sp.clip_end=380;sp.shading.color_type='VERTEX';sp.shading.light='FLAT'
 B.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
camera();buildings()
pagoda(-7.9,31,8)
tower();street();rail();lines();gate()
props();canopy();drifting();mist()
# II • The apothecary after rain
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
def chime(X,Y,Z,L):
 with loc(X,Y,Z):
  for a,b,c,d,e in [(0,.081,.064,.17,'74442d'),(.081,.11,.17,.185,'f19a45'),(.11,.32,.18,.213,'804035'),(.32,.4,.21,.274,'5b3037'),(.4,.44,.277,.281,'e2782f'),(.44,.46,.278,.258,'381127')]:
   cyl(0,0,-b*L,L*d,(b-a)*L,e,N=12,r2=L*c)
  for j in range(10):
   with loc(0,0,0,j*tau/10):
    face([(0,-.171*L,-.09*L),(.045*L,-.214*L,-.282*L),(0,-.266*L,-.381*L),(-.043*L,-.211*L,-.28*L)],'ffc275' if j%3==0 else 'ca7336')
  cyl(0,0,-.64*L,.019*L,.21*L,'270823')
  cyl(0,0,-.59*L,.057*L,.08*L,'e46b32')
  # Cut silhouettes of a tied silk wish
  for t in (-1,1):
   u=-.7*L
   face([(0,0,-.60*L),(t*.07*L,0,u),(t*.114*L,-.057*L,-1.19*L),(t*.018*L,0,-1.06*L)],'fa221b' if t>0 else 'b5071f','Silk')
  disk(.015*L,-.04*L,-.735*L,.041*L,'ffb448','Silk',10)
 sway(finish('Wind bell  /  bronze and silk',(X,Y,Z)),1.25)
def ropes():
 layer('13  /  Drying poles and silk')
 for j,(y,z,dz,ang) in enumerate([(-4.72,5.28,.21,.17),(1.29,5.49,-.12,-.15),(8.07,5.34,.24,.115),(15.4,5.66,-.16,-.076)]):
  def point(x):return (x,y+x*ang,z+.063*x*x+x*dz)
  chain([point(k*.24) for k in range(-18,19)],.023,'140c1d')
  chain([(x,b-.014,c+.018) for x,b,c in [point(k*.24) for k in range(-18,19)]],.009,'96533b')
  finish('Hemp rope %d'%j)
  for i,x in enumerate([ -2.93,-2.37,-1.77,-1.1,-.42,.41,1.24,1.87,2.39,2.94]):
   if j==1 and x>1:continue
   if j==0 and x>.8 and x<2.37:continue
   if j==2 and x<-.54:continue
   if j==3 and x>.46:continue
   X,Y,Z=point(x+R(-.066,.066))
   if abs(x)<.51 and (i+j)%2:continue
   if (x==-.42 and j==0) or (x==1.24 and j==2) or (x==-1.1 and j in [1,3]):chime(X,Y,Z,R(.94,1.05))
   else:sprig(X,Y,Z,R(.88,1.34) if abs(x)>.8 else .69,(j+i)%4)
 for side,y1,hg in [(-1,3.77,3.4),(1,6.6,3.2),(-1,13.7,3.97),(1,15.48,3.2),(-1,-1,3.26)]:
  for x in (2.16,3.11):beam((4.47*side,y1,hg),(x*side,y1,hg),.046,'52282a')
  finish('Drying poles')
  for k in range(3):sprig((2.32+.54*k)*side,y1,hg,R(.69,1.07),(int(y1)+k)%4)
ropes()
def scrim(x,y,z,w,h,mat,angle=0):
 with loc(x,y,z,angle):
  face([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],'ffffff',mat,[(0,0),(1,0),(1,1),(0,1)])
layer('14  /  Valley layers')
for x,y,z,w,h in [(-14,40,16,27,5.5),(12,49,17.3,32,5),(-3,62,27.3,28,3.7),(23,63,31,25,6),(-10,21,8,22,4.1),(11,10,11,19,3.8),(-6,-9,9.7,9,2.5),(0,41,10,32,5.6),(-8,60,14.6,37,5.7)]:
 scrim(x,y,z,w,h,'Veil')
for a in (-1,1):
 for b in (-3,6.9,13.9,19.9):
  scrim(a*3.32,b+a*.53,.37,5,1.33,'Veil',a*.08)
for y,z,h in [(34.85,3.38,1.32),(33.61,2.4,.88),(29.88,1.32,.67),(27.17,1.28,.53)]:
 for a in [-1,1]:
  scrim(a*2.95,y,z,.78*y/4,h,'Valley')
finish('Mist • lapis and ember')
layer('15  /  Lotus lintel')
# Copper filigree, folded petals and inset patinated cloud scrolls
def lotus(x,y,z,r,light=False):
 disk(x,y,z,r*1.12,'150c27',n=24)
 ring(x,y-.003,z,r*.93,r*.07,'d2863d','Ink',28)
 for j in range(8):
  a=j*pi*.25
  def P(u,v,k=0):return (x+r*(cos(a)*v+sin(a)*u),y-.012-k,z+r*(sin(a)*v-cos(a)*u))
  face([P(0,.15),P(-.20,.53),P(0,.885),P(0,.5,.027)],'ffbd59' if light else 'e68637','Silk')
  face([P(0,.15),P(.20,.53),P(0,.885),P(0,.5,.027)],'cc4537' if light else '793421')
 disk(x,y-.036,z,.23*r,'ffd878','Fire',n=10)
def medallion():
 Z=3.16;Y=24.25
 def p(a,r,dep):return (r*cos(a),Y-dep,Z+r*sin(a))
 # thin tooling along the opening
 for r,w,d,c in [(2.736,.017,.152,'cc773e'),(2.985,.014,.152,'ba6a43'),(3.02,.019,.164,'67403f'),(2.707,.026,.224,'341832')]:
  ring(0,Y-d,Z,r,w,c,'Ink',160)
 for i in range(12):
  a=(i*4+.5)*tau/48
  if sin(a)<-.74:continue
  x,y,z=p(a,2.86,.19)
  lotus(x,y,z,.174)
  for side in (-1,1):
   for j in range(2):
    arc=a+side*(.07+j*.088)
    T=[(arc+side*.08*t,2.856+.068*sin(t*tau)) for t in np.linspace(0,1,15)]
    for (u,r1),(v,r2) in zip(T,T[1:]):
     face([p(u,r1-.008,.155),p(v,r2-.008,.155),p(v,r2+.01,.155),p(u,r1+.01,.155)],'c87949')
    for b in (-1,1):
     u=arc+side*(.02 if b==-1 else .064)
     face([p(u-.013,2.858+.042*b,.158),p(u,2.86+.087*b,.158),p(u+.013,2.86+.042*b,.158),p(u,2.86+.013*b,.158)],'f59b52' if j==1 else '5cac94')
 for i in range(304):
  a=R(-.76,3.91);u=a+R(.003,.026)
  r=R(2.758,3.04)
  face([p(a,r,.143),p(u,r+.019,.143),p(a+.004,r+.031,.143)],choice(['071039','421639','945842','060b23']))
 # A shallow circular boss and a tied pendant on the lintel
 box(0,23.74,6.34,4.31,.1,.29,'371527','Carved')
 for side in (-1,1):
  for i in range(4):
   x=side*(.51+i*.436)
   chain([(x-.185,23.661,6.32),(x,23.661,6.422),(x+.185,23.661,6.32),(x,23.661,6.235),(x-.185,23.661,6.32)],.012,'be7649')
   disk(x,23.65,6.319,.046,'b97835','Silk',8)
 lotus(0,23.58,6.31,.305,True)
 for side in (-1,1):
  for k in range(3):
   x=side*(2.23+.21*k);L=.53+.18*k
   cyl(x,23.17,6.442-L,.017,L+.42,'1c152f')
   cyl(x,23.17,6.407-L,.041,.123,'e38e34')
   for u in range(6):
    beam((x,23.17,6.404-L),(x+R(-.075,.075),23.15,6.06-L+R(-.1,.013)),.014,choice(['ed381a','b7181b','fe4436']),'Silk',3)
 finish('Engraved bronze  /  copper blossoms')
medallion()
layer('16  /  Offerings')
def candle(x,y,z,r):
 # bronze foot and two translucent pink paper whorls
 with loc(x,y,z):
  cyl(0,0,0,r*.51,r*.24,'381828',N=10,r2=.82*r)
  cyl(0,0,r*.22,r*.87,r*.085,'dd8e39',N=12)
  for k in range(2):
   for j in range(7):
    with loc(0,0,0,(j+k*.5)*tau/7):
     def pt(x,y,z):return (x*r,y*r,z*r)
     base=pt(0,-.46,.25)
     A=pt(-.34,-.81+.2*k,.52+.2*k)
     C=pt(.34,-.81+.2*k,.52+.2*k)
     tip=pt(0,-1.07+.45*k,.81+.38*k)
     mid=pt(0,-.92+.25*k,.51+.22*k)
     face([base,A,tip,mid],['c91b46','f56d39'][k],'Paper')
     face([base,mid,tip,C],['b3143c','fc4317'][k],'Paper')
     face([A,tip,pt(-.12,-.86+.25*k,.614+.29*k)],'ffac5c','Silk')
  cyl(0,0,r*.31,r*.31,.55*r,'ff9223','Fire',9)
  cyl(0,0,r*.83,r*.193,r*.71,'ffde81','Fire',8,.006)
for i in (0,1,2,3,4,5,6,7):
 y=19.91+i*.433
 h=.14*(i+1)
 for a in [-1,1]:
  if i in (1,3,5,7):candle(a*(1.72+R(-.16,.16)),y,h+.007,R(.134,.2))
  if i in (1,4):candle(a*2.27,y-.03,h+.007,.131)
  # small cracks, chips and scuff marks on the stone lip
  for j in range(29):
   x=R(.01,2.84)*a;sz=R(.019,.18);t=R(.004,.026);Z=h-R(.002,.04)
   face([(x,y-.251,Z),(x+sz,y-.251,Z-.008),(x+sz*.33,y-.251,Z-t)],choice(['0e1031','090c2b','3b487e','0c1024','463865']))
  for j in range(9):
   x=R(1.1,2.75)*a;xx=y+R(-.167,.11);l=R(.025,.14)
   with loc(x,xx,h+.012,R(0,6.28)):
    face([(-l,0,0),(-.42*l,l*.18,.014),(-.61*l,.49*l,0),(0,.32*l,.008),(.218*l,l,0),(.34*l,.22*l,0),(l,.39*l,.01),(.29*l,-.1*l,0),(0,-.41*l,0)],choice(['ee4b17','bf201e','6f1f30','91201d']))
for a in (-1,1):
 x=a*2.21;y=23.34
 with loc(x,y,1.128):
  for j in (-1,1):
   beam((j*.29,0,.01),(j*.19,0,.27),.057,'190e24')
   chain([(j*.27,0,.345),(j*.49,0,.593),(j*.405,0,.651),(j*.37,0,.542)],.044,'a05222')
  for z,r,r2,h,c in [(.14,.22,.36,.24,'4b3030'),(.37,.36,.33,.089,'9d5a30'),(.46,.34,.355,.053,'281823'),(.51,.365,.366,.035,'f6a54e')]:
   cyl(0,0,z,r,h,c,N=16,r2=r2)
  lotus(0,-.369,.341,.085)
  for i in range(-1,2):
   beam((.08*i,0,.498),(i*.163,0,.995+.14*(i==0)),.013,'9e271b')
   disk(i*.163,-.01,.995+.14*(i==0),.024,'ff5422','Fire',10)
 scrim(x,y-.016,3.248,1.58,2.14,'Sandalwood',a*.14)
 scrim(x-.16*a,y+.08,3.018,1.5,1.84,'Sandalwood',-a*.24)
finish('Incense, lotus lights and worn steps')
# Distant tiled tower on a far ridge
layer('17  /  Across the water')
with loc(3.04,34.84,2.94):
 for i in range(5):
  z=i*.322
  w=.565-i*.069
  front(0,0,z-.08,w*1.01,.403,'430f28','Amber')
  for j in range(-2,3):
   front(j*w*.18,-.018,z+.12,w*.067,.106,'ff9e35','Silk')
  face([(-w,-.03,z+.215),(-w*1.14,-.03,z+.361),(-w*.73,-.03,z+.321),(0,-.03,z+.519),(w*.73,-.03,z+.321),(w*1.14,-.03,z+.361),(w,-.03,z+.215)],'3b112a','Amber')
 front(0,-.04,1.61,.042,.55,'3a0e23','Amber')
 for j in range(3):disk(0,-.05,1.86+.069*j,.047-j*.009,'490b21','Amber',n=8)
for j in range(56):
 x=2.13+R(-.52,1.83);h=R(.35,.85)*min(1,(x-1.61)*1.27);z=2.26+.34*(x-1.54)
 face([(x,34.88,z-.28),(x+.32,34.88,z+h),(x+.54,34.88,z-.1)],choice(['571532','491431','7d1b2a']),'Amber')
finish('The distant monastery')
# The ridge beneath the eaves
face([(1.81,34.73,2.03),(2.09,34.73,2.54),(2.44,34.73,2.75),(2.75,34.73,3.05),(3.35,34.73,3.05),(3.79,34.73,3.27),(5.25,34.73,3.38),(5.8,34.73,1.13),(1.99,34.73,1.18)],'4f1430','Amber')
for k in range(22):
 x=R(1.92,4.26);h=R(.072,.187);z=2.67+(x-2)*.34
 face([(x-h,34.71,z-.12),(x-.03,34.71,z+h),(x+h,34.71,z+.01)],'55132b','Amber')
finish('Pine ridge')
# A small flock crossing the last light, each with an articulated downstroke
for j,(off,h,f) in enumerate([(.09,4.68,1.33),(-.54,4.49,1.0),(-1.01,4.91,1.154)]):
 body=B.data.objects.new('Swift %d • path'%j,None);coll.objects.link(body)
 face([(-.132,0,0),(-.027,0,.033),(.036,0,.026),(.081,0,.023),(.129,0,.009),(.058,0,0),(.013,0,-.027),(-.048,0,-.013),(-.115,0,-.04),(-.074,0,-.008)],'180920','Amber')
 ob=finish('Swift • body');ob.parent=body
 for side in (-1,1):
  face([(.041,0,0),(.044,side*.085,.059),(.028,side*.155,.106),(-.095,side*.276,.166),(-.035,side*.157,.056),(-.043,side*.121,.058),(-.043,side*.091,.03),(-.032,0,-.011)],'180920','Amber')
  ob=finish('Swift • wing');ob.parent=body
  for fr in range(150,300,2):
   ob.rotation_euler.x=side*(-.38+(.52+.29*cos(fr*.129+j))*sin(.52*fr+j*1.91))
   ob.keyframe_insert('rotation_euler',frame=fr)
 body.scale=(f,f,f)
 for fr in (1,155,178,201,224,247,270,293):
  body.location=(max(-9,(fr-265)*.097+.54)+off,32.57+j*.32,h+.127*sin(fr*.097+j*1.3))
  body.rotation_euler.y=.097*cos(fr*.097+j*1.3)
  body.keyframe_insert('location',frame=fr);body.keyframe_insert('rotation_euler',frame=fr)
layer('18  /  Old timber and new steel')
for i in range(-8,9):
 x=i*.88
 box(x,-14.074,5.92,.044,.03,.638,'030921')
 for z in (5.75,6.11):
  disk(x,-14.112,z,.046,'190d22',n=10);disk(x,-14.115,z+.012,.023,'38456e',n=8)
 for j in range(7):
  a=x+R(.01,.47);h=R(.038,.183)
  face([(a,-14.073,6.246),(a+.048,-14.073,6.246),(a+.024,-14.073,6.246-h)],choice(['531933','140f2c','323153']))
for side in [-1,1]:
 chain([(3.7*side,-14,5.41),(2.92*side,-14,5.21),(1.51*side,-14,5.02),(0,-14,5.04)],.027,'03071b')
 for y in (-13.68,-10.21):
  for j in range(3):
   box((1.45+.29*j)*side,y,5.415,.177,.38,.07,'fc752d' if j>0 else 'e21c30','Paper')
finish('Bridge • joins and rusty drips')
# extra strands of vines on the apothecary balconies
for side in (-1,1):
 for j in range(24):
  xx=3.2*side
  y=R(-9,19);z=choice([3.55,7.21]);m=R(.45,1.56)
  u=R(0,6.28)
  for i in range(9):
   t=i/9;X=xx+cos(u+4*t)*.12;Y=y+.21*t;Z=z-m*t
   beam((X,Y,Z),(xx+cos(u+4*(t+.114))*.12,Y+.026,Z-m*.114),.008,'122137',N=3)
   a=(-1)**i*R(.048,.177);v=R(.084,.199)
   face([(X,Y,Z),(X+a*.84,Y,Z-.036),(X+a,Y,Z-v),(X+.29*a,Y,Z-.72*v)],choice(['152a44','286654','44734d','103238','2a5e50','a1813d']))
finish('Herbs • vines below the balconies')

# III — Rainbell
random.seed(483021)
layer('19  /  On the wind')
def leaves(x,y,z,H,a,variant):
 # Pendant fronds and long folded leaf blades, each frond turns from its own knot.
 spr=R(-.24,.14);phase=R(-.15,.15)
 with loc(x,y,z,a):
  def node(t):return (spr*t+.068*sin(6*t),.082*sin(4*t+phase),-t*H)
  n=max(6,int(H*9))
  for i in range(n):
   p=node(i/n);q=node((i+1)/n)
   beam(p,q,.011 if variant==0 else .008,'101931',N=3,r2=.007)
   for side in [-1,1]:
    A=Vector(p).lerp(Vector(q),R(0,.68));v=R(.117,.241)*min(H,1.6)
    tip=A+Vector((side*v*R(.63,1.4),v*R(-.5,.5),-v*R(1.23,2.19)))
    mid=A.lerp(tip,.44)+Vector((side*v*.18,-v*.08,v*.03))
    axis=Vector((side*v*.19,v*.052,v*.114))
    sc=['050825','182843','296473','272f4b'] if variant==0 else ['40112b','194241','884126','394342']
    bc=choice(sc);shade1=choice(['264068','486699','397a70','427374']) if variant==0 else choice(['3e9993','77984b','ac4b24','fea24b'])
    face([A,mid-axis,tip,mid],bc,'Far')
    face([A,mid,tip,mid+axis],shade1 if rand()>.24 else bc,'Ink')
    if rand()<.42:
     face([A,mid+axis,mid+axis*.69-Vector((0,.002,.0))],choice(['90c7d9','ba7993','2c9096']) if variant==0 else 'ee9847','Silk')
   if rand()<.23:
    u,v,k=p;d=R(.014,.043);disk(u,v-.01,k,d,choice(['ff4b43','c70d41','fe9253']),'Paper',8)
 sway(finish('Willow / folded blades',(x,y,z)),R(.36,.69))
def bough(P,rad,v):
 Q=[Vector(p) for p in P]
 for i,(p,q) in enumerate(zip(Q,Q[1:])):
  rr=rad*(1.-i/len(Q))
  beam(p,q,rr,'0a0b23',N=7,r2=rr-rad/len(Q))
  beam(p+Vector((0,-.52*rr,.79*rr)),q+Vector((0,-.51*rr,.49*rr)),rr*.1,'31559d' if v==0 else 'a13a1a',N=4)
  j=p.lerp(q,.36);k=q+Vector((.36,-.43,.24))
  beam(j,k,rr*.28,'0f122b',N=4,r2=.013)
 finish('Brushwood')
 for i in range(1,len(Q)):
  p=Q[i]
  for a in range(3):
   v1=p.lerp(Q[i-1],.27*a)
   h=R(.73,1.91) if v==0 else R(.36,1.32)
   leaves(*v1,h,R(-1.2,1.2),v)
P=[(-7.8,-24.6,16.4),(-6.3,-24.41,18.95),(-5.27,-24.29,19.28),(-4.38,-24.21,19.87),(-3.16,-24.19,20.02),(-2.56,-24.23,20.48)]
bough(P,.24,0)
bx,by,bz=P[3]
for t in (-1,1):
 chain([(bx+.088*t,by-.034,bz+.06),(bx+.032*t,by-.045,bz-.48),(bx,by-.05,bz-1.23)],.023,'36172b')
 for i in range(5):
  cyl(bx,by-.04,bz-.29-.045*i,.09,.032,'ad622e',N=9)
ring(bx,by-.045,bz-1.21,.078,.024,'d39651',n=20)
finish('Twine and copper')
chime(bx,by-.05,bz-1.28,1.67)
for sign in (-1,1):
 bough([(4.36*sign,22.26,6.64),(3.14*sign,22.35,6.94),(2.56*sign,22.28,7.47),(1.9*sign,22.43,7.27),((1.26 if sign==1 else 1.48)*sign,22.61,7.56)],.151,1)
for sign,y,z in [(-1,6.67,5.3),(1,11.17,5.18),(-1,15.48,5.61)]:
 bough([(3.84*sign,y,z),(3.08*sign,y+.1,z+.31),(2.52*sign,y+.29,z+.52),(2.02*sign,y+.37,z+.65)],.114,1)
layer('20  /  Copper joints')
# Flaring shoulders at the top of the transmitter, four linked hoops and small brass spires
with loc(7.3,65):
 for z,R0 in [(27.97,5.26),(38.99,3.53),(43.04,3.31),(46.44,2.79)]:
  for i in range(12):
   a=i*tau/12;b=(i+1)*tau/12
   def e(t,scale,h):return (cos(t)*scale,sin(t)*scale,z+h)
   A=e(a,R0+1.9,.93);B1=e((a+b)*.5,R0+1.12,.35);C=e(b,R0+1.9,.93)
   D=e(b,R0,1.72);E=e(a,R0,1.72)
   face([A,B1,E],'061035','Far');face([B1,C,D,E],'0a1233','Far')
   for p,q in [(A,B1),(B1,C)]:
    beam(p,q,.119,'070621','Far')
    beam(Vector(p)+Vector((0,0,.105)),Vector(q)+Vector((0,0,.105)),.043,'4794d7','Far',4)
   beam(A,e(a,R0+2.14,1.46),.164,'07122d','Far',5,r2=.018)
   cyl(A[0],A[1],z+.12,.033,.82,'070f24','Far',3)
   cyl(A[0],A[1],z+.18,.082,.19,'ff4917','Fire',6)
 for i in range(7):
  cyl(0,0,48.52+i*.44,1.04-i*.12,.089,'0a0929','Far',12)
finish('Twelve upturned eaves').scale.z=1.063
# Hand-carved upper lattice at the monastery and gold hooked corbels
for k in (-2,-1,0,1,2):
 with loc(1.79*k,24.33,8.24):
  for side in (-1,1):
   x=side*.57
   chain([(x,-.031,.05),(x*.68,-.031,.05),(x*.68,-.031,.19),(x*.3,-.031,.19),(x*.3,-.031,.05),(0,-.031,.05)],.023,'161128')
   for i in (0,.41):
    X=x*(1.33-i*.73)
    box(X,0,-.21,.147,.37,.37,'40112a','Carved')
    box(X,-.06,-.23,.184,.39,.053,'c76522')
    box(X,.0,-.03,.211,.47,.125,'852325')
    disk(X,-.248,-.031,.032,'f89735','Silk',10)
  box(0,-.15,-.407,1.77,.15,.084,'a24a27')
  box(0,-.25,-.477,1.79,.102,.074,'150916')
finish('The moon gate / carved red lattice and copper brackets')
# Sunset — slivers of gold dry-brushed between the distant ridges
for i in range(39):
 X=R(-5,4.52);Z=R(3.76,6.21);W=R(.39,1.96);H=R(.006,.041)
 yy=35.27+i*.002
 face([(X-W,yy,Z),(X,yy,Z+.25*H),(X+.26*W,yy,Z+H),(X+W,yy,Z-H*.5)],choice(['ffbf67','f85130','ffa450','ff7029']),'Silk')
o=finish('Gold strands')
for f,off in [(1,-1.75),(288,.75)]:
 o.location.x=off;o.keyframe_insert('location',frame=f)
for sign in (-1,1):
 for i in range(16):
  x=R(2.35,4.68)*sign;y=34.63-i*.014;z=2.42+(abs(x)-2)*.37
  h=R(.187,.62)
  if sign>0 and abs(x)<3.53:h*=.57
  face([(x-.023,y,z-.21),(x,y,z+h),(x+.023,y,z-.21)],'3a1023','Amber')
  for d in range(5):
   w=h*(.27-.035*d);zz=z+h*(.14+d*.17)
   face([(x-w,y,zz-.02),(x-w*.42,y,zz+h*.14),(x,y,zz+h*.32),(x+w*.77,y,zz+.02),(x+w,y,zz-.01),(x,y,zz+.014)],choice(['49102d','5a1324','420e1e']),'Amber')
finish('Ridge line / pines')
layer('21  /  Fine rain')
# Six columns of fine rain with unbroken trajectories. Fade away in the near field.
def linear_motion(o):
 for fc in o.animation_data.action.fcurves:
  for key in fc.keyframe_points:key.interpolation='LINEAR'
for g in range(6):
 speed=R(.285,.399);dx=R(.037,.065)
 for i in range(2200):
  z=R(.09,288*speed+22);y=R(-24.4,23.14)
  land=R(-3.9,4.3);x=land-z*dx/speed
  tint=choice(['214674','365a85','525487','4566ad','7196c3','335d9a','455c8c','3863a2'])
  if abs(land)>2.29 and rand()<.47:tint=choice(['ec8754','c86448','be5c67','fe9953'])
  if land>1.85 and .14<y<3.66:tint='e188bf'
  L=R(.062,.172);w=R(.00155,.0046);dv=L*dx/speed
  face([(x,y,z),(x+w+dv*.25,y,z-.25*L),(x+dv,y,z-L),(x-w+dv*.25,y,z-.25*L)],tint,'Drizzle')
 ob=finish('Rainslant %02d'%g)
 for f in (1,289):
  ob.location=(dx*(f-1),0,-speed*(f-1));ob.keyframe_insert('location',frame=f)
 linear_motion(ob)
# Sparks in the last few metres, rising from the incense urns
for j in range(9):
 for ii in range(7):
  xx=choice([-1,1])*R(1.81,2.69);h=R(1.36,4.8)
  disk(xx,R(21.74,23.31),h,R(.0035,.0096),choice(['ff8223','ffb356','d74b1a']),'Fire',n=5)
 o=finish('Ash / fire flecks')
 phase=R(0,6.28)
 for f in range(1,318,19):
  t=f/24
  o.location=(.16*cos(t*1.91+phase),.14*sin(t*2.7+phase),.11*sin(t*2.34+phase)+.14*(t-11))
  o.keyframe_insert('location',frame=f)

save()
