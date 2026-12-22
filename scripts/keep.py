from diag8 import *
from cycles_render import *
from math import sin,cos,pi,asin
import random,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context
sc,cam=setup_cycles_stage(1600,1112,200,(800,556),0,asin(.395),16)
sc.view_settings.exposure=-.12
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.49
bpy.data.lights['HeroSun'].angle=.16
bpy.data.lights['HeroSun'].energy=5.1
sc.render.use_persistent_data=True
mats=[]
def mat(name,c,metal=0,glow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;tree=m.node_tree;n=tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*c,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=.31 if metal else .68
 m.diffuse_color=(*c,1)
 if glow:n.inputs['Emission Color'].default_value=(*c,1);n.inputs['Emission Strength'].default_value=glow
 if not metal and not glow:
  tex=tree.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=38
  bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.008
  tree.links.new(tex.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],n.inputs['Normal'])
 mats.append(m);return len(mats)-1
rock=[mat('Pearl granite '+str(j),(.41*t,.37*t,.44*t)) for j,t in enumerate([.73,.93,1,1.26,1.1])]
iv=mat('Alabaster',(.88,.76,.57));dg=mat('Basalt',(.084,.06,.116));au=mat('Gilt bronze',(.88,.42,.076),.71);br=mat('Patina',(.29,.122,.038),.58)
tile=mat('Amethyst',(.115,.02,.28),.42);light=mat('Void crystal',(.37,.033,1),.12,2.4);coal=mat('Recess',(.009,.004,.023));wood=mat('Oak',(.21,.068,.033));blue=mat('Rim',(.23,.64,1),0,3)
def stone():return random.choice(rock)
parts={}
def begin(tag):
 global name,V,F,M
 name=tag;V=[];F=[];M=[];random.seed(tag)
def solid(lo,hi,m):
 k=len(V);n=len(lo);V.extend(lo+hi)
 fs=[list(range(n))[::-1],list(range(n,n*2))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
 for face in fs:F.append([k+j for j in face]);M.append(m)
def box(x,y,z,w,d,h,m,r=0):
 a=[(x+i*cos(r)-j*sin(r),y+i*sin(r)+j*cos(r)) for i,j in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
 solid([(u,v,z) for u,v in a],[(u,v,z+h) for u,v in a],m)
def drum(x,y,z,r,h,m,b=None,n=12):
 def ring(z,r):return [(x+r*cos((i+.5)*2*pi/n),y+r*sin((i+.5)*2*pi/n),z) for i in range(n)]
 solid(ring(z,r),ring(z+h,r if b==None else b),m)
def front(poly,y,d,m):
 solid([(a,y+d,b) for a,b in poly],[(a,y,b) for a,b in poly],m)
def gem(x,y,z,w):
 for j,(k,m) in enumerate([(1,au),(.75,coal),(.56,light),(.21,blue)]):
  t=w*k;front([(x,z+t*1.55),(x-t,z),(x,z-t*1.55),(x+t,z)],y-j*1.1,3,m)
def gem_x(x,y,z,w):
 for j,(k,m) in enumerate([(1,au),(.75,coal),(.56,light),(.21,blue)]):
  t=w*k;dx=t*1.1;dy=t*1.7;px=x-j*1.0;py=y-j*0.7
  poly=[(px,py,z+t*1.55),(px-dx,py+dy,z),(px,py,z-t*1.55),(px+dx,py-dy,z)]
  solid([(u+3,v+2,h) for u,v,h in poly],poly,m)
def herm(t,ta,tb,pa,pb,ma,mb):
 dt=tb-ta;s=max(0.0,min(1.0,(t-ta)/dt));s2=s*s;s3=s2*s
 return (2*s3-3*s2+1)*pa+(s3-2*s2+s)*ma*dt+(-2*s3+3*s2)*pb+(s3-s2)*mb*dt
def GX(t):
 if t<=277 or t>=360:return X(t)
 if t<=301:return herm(t,277,301,X(277),494.0,-0.1776,0.68)
 if t<=335:return 494.0+(t-301.0)*0.68
 return herm(t,335,360,517.12,X(360),0.68,0.1058)
def crown(t):
 if t<=277 or t>=360:return 66.0
 return 66.0+38.0*cos(pi*(t-318.0)/83.0)**2
def arch_h(t):
 q=(t-318.0)/16.5
 return 42.0+38.0*(max(0.0,1.0-q*q))**.5
def finish():
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([((x-580)/100,(y+700)/100,z/100) for x,y,z in V],[],F);mesh.update()
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',M)
 o=bpy.data.objects.new(name,mesh);C.collection.objects.link(o)
 md=o.modifiers.new('Cut edges','BEVEL');md.width=.0055;md.segments=2;md.use_clamp_overlap=False;md.harden_normals=True
 parts[name]=o
def ruins(x,y,r,count):
 for _ in range(count):
  a=x+random.uniform(-r,r);b=y+random.uniform(-r,r)
  box(a,b,random.uniform(-1,2),random.uniform(4,13),random.uniform(4,9),random.uniform(2,7),random.choice([stone(),dg,br,stone()]),random.random()*pi)
def post(x,y,z,r,h,spire=True):
 drum(x,y,z,r*1.25,7,dg,r);drum(x,y,z+6,r,h-6,iv,r*.82)
 for a in [7,h-8,h]:drum(x,y,z+a,r*1.13,3,au,r*1.06)
 if spire:
  drum(x,y,z+h+3,r*1.25,3,br);drum(x,y,z+h+6,r*1.22,3.4*r,tile,.9)
  for j in range(3):drum(x,y,z+h+6+j*r,r*(1.26-j*.34),1.7,au)
  drum(x,y,z+h+6+3.25*r,1.8,10,au,.45)
def X(t):return 502+.0024*(t-314)**2+max(0,215-t)*.98+(max(0,480-t)*.115 if t>340 else 0)
def Y(t):return -t/.395
def wall(a,b,tag,state):
 begin(tag)
 def strip(u,v,z,w,h,m,off=0,slope=0):
  lo=[(X(i)+j+off,Y(i),z) for i,j in [(v,-w/2),(v,w/2),(u,w/2),(u,-w/2)]]
  solid(lo,[(x,y,z+h+(slope if k<2 else 0)) for k,(x,y,_) in enumerate(lo)],m)
 a-=2;b+=2
 def limit(t):
  t=(t-a)/(b-a)
  if state==1:return 80
  return (66-32*sin(pi*t) if state==2 else 33-41*sin(pi*t))+random.uniform(-6,6)
 for j in range(10):
  u=a
  while u<b:
   v=min(b,u+(3.5 if u==a and j%2 else random.uniform(6.2,8.4)))
   if j*7<limit((u+v)/2):
    strip(u,v,j*7,38 if j==0 else random.uniform(30,31.4),6.94,stone() if j else dg)
   u=v
 if state==1:
  for z,w,h,m in [(6,37,3,br),(9,35,3,iv),(52,34,4,dg),(56,37,3,au),(59,39,4,iv),(63,36,3,dg)]:
   for i in range(a,b,5):strip(i,min(i+5,b),z,w,h,m)
  for i in range(a,b,5):
   strip(i,min(i+5,b),66,30,4,dg)
   for s in [-1,1]:
    strip(i,min(i+5,b),69,7,6,iv,s*15)
    if (i-a)%10==0:
     strip(i,min(i+5,b),75,8,8,stone(),s*15);strip(i,min(i+5,b),83,9,2,au,s*15)
  for i in range(a+10,b,19):
   x=X(i)+(15 if i<315 else -15)
   post(x,Y(i),0,5,58,False)
   gem(x,Y(i)-6,39,3.8)
 else:
  for i in range(a,b,8):
   ruins(X(i),Y(i),19,19)
   for _ in range(14):
    z=max(0,limit(i)-4)
    box(X(i)+random.uniform(-12,12),Y(i)+random.uniform(-9,9),z,random.uniform(4,11),8,random.uniform(6,13),random.choice([stone(),dg,br]),random.random()*3)
 finish()
for a,b,tag in [(181,207,'WA6'),(207,229,'WA5'),(229,277,'WA4'),(360,430,'WA3'),(430,479,'WA2'),(479,534,'WA1')]:
 if tag in ['WA2','WA5']:wall(a,b,tag,1)
 else:
  for st in [1,2,3]:wall(a,b,tag+str(st),st)
begin('ARCH')
# C1-continuous gatehouse spine bound to X(t), Y(t) with curved spandrels & dressed arch
def gstrip(u,v,z0,z1,w,h,m,off=0):
 lo=[(GX(v)-w/2+off,Y(v),z1),(GX(v)+w/2+off,Y(v),z1),(GX(u)+w/2+off,Y(u),z0),(GX(u)-w/2+off,Y(u),z0)]
 solid(lo,[(px,py,pz+h) for px,py,pz in lo],m)
def arc_pt(ang,rt,rz):
 t=318.5+cos(ang)*rt
 return t,42.0+sin(ang)*rz
for j in range(20):
 a0=j*pi/20;a1=(j+1)*pi/20
 for rt,Rt,rz,Rz,xo,xi,m in [
  (16.2,19.8,37.5,43.5,-15.5,15.5,dg),
  (16.0,16.8,37.2,39.0,-18.5,15.5,au),
  (16.8,19.4,39.0,43.0,-17.8,15.5,iv),
  (19.4,20.2,43.0,44.6,-18.5,15.5,au),
 ]:
  t0,z0=arc_pt(a0,rt,rz);t1,z1=arc_pt(a0,Rt,Rz);t2,z2=arc_pt(a1,Rt,Rz);t3,z3=arc_pt(a1,rt,rz)
  p_in=[(GX(t)+xi,Y(t),z) for t,z in [(t0,z0),(t1,z1),(t2,z2),(t3,z3)]]
  p_out=[(GX(t)+xo,Y(t),z) for t,z in [(t0,z0),(t1,z1),(t2,z2),(t3,z3)]]
  solid(p_in,p_out,m)
step=3.0;u=275.0
while u<362.0:
 v=min(362.0,u+step);tm=(u+v)/2;cu,cv=crown(u),crown(v)
 for dz,w,h,m in [(-14,34,4,dg),(-10,37,3,au),(-7,39,4,iv),(-3,36,3,dg),(0,30,4,dg)]:
  gstrip(u,v,cu+dz,cv+dz,w,h,m)
 for s in [-1,1]:
  gstrip(u,v,cu+3,cv+3,7,6,iv,s*15)
  if int(round((u-275.0)/step))%3==0 and (tm<295 or tm>342 or abs(tm-318.5)<11):
   gstrip(u,v,cu+9,cv+9,8,8,stone(),s*15);gstrip(u,v,cu+17,cv+17,9,2,au,s*15)
 if tm<302.0 or tm>335.0:
  for j in range(0,int(min(cu,cv)-14),7):
   gstrip(u,v,j,j,38 if j==0 else random.uniform(30,31.4),6.94,stone() if j else dg)
  gstrip(u,v,6,6,37,3,br);gstrip(u,v,9,9,35,3,iv)
 else:
  ah0,ah1=arch_h(u),arch_h(v);top0,top1=cu-13,cv-13
  if top0>ah0 and top1>ah1:
   gstrip(u,v,ah0,ah1,31,max(2.0,(top0+top1)/2-(ah0+ah1)/2),stone())
 u=v
for tg in [298.5,338.5]:
 for off in [-16,16]:
  post(GX(tg)+off,Y(tg),0,7.4,108,False)
  post(GX(tg)+off,Y(tg),103,8.4,10,True)
  if off==-16:
   box(GX(tg)-23,Y(tg),30,3,13,44,tile)
   gem_x(GX(tg)-25,Y(tg),66,4.2)
for tg in [277.0,360.0]:
 for off in [-15.5,15.5]:
  post(GX(tg)+off,Y(tg),0,5.2,67,False)
for tg in [286.0,351.0]:
 post(GX(tg)-15.5,Y(tg),0,4.2,crown(tg)-12,False)
 gem_x(GX(tg)-20.5,Y(tg),42,3.1)
# Heraldic chevron pediment & glowing astral keystone
for sgn in [-1,1]:
 for j in range(3):
  t0=318.0;t1=318.0+sgn*(11.5-j*2.5);t2=t1-sgn*2;z1=114-j*5;dx=-17.5-j*1.0
  poly=[(GX(t0)+dx,Y(t0),96),(GX(t1)+dx,Y(t1),z1),(GX(t2)+dx,Y(t2),z1-11),(GX(t0)+dx,Y(t0),88)]
  solid([(u+3.5,v+1.5,h) for u,v,h in poly],poly,iv if j%2 else au)
gem_x(GX(318.0)-20.0,Y(318.0),96,6.0)
finish()
for st in range(1,4):
 begin(['DOOR','DRW2','DRW3'][st-1])
 # Recessed portal void matching exact arch profile
 for j in range(16):
  tu=302.0+j*33.0/16;tv=302.0+(j+1)*33.0/16;zm=(arch_h(tu)+arch_h(tv))/2
  lo=[(GX(tv)-11,Y(tv),0),(GX(tv)-5,Y(tv),0),(GX(tu)-5,Y(tu),0),(GX(tu)-11,Y(tu),0)]
  solid(lo,[(px,py,zm) for px,py,_ in lo],coal)
 if st==1:
  for j in range(12):
   tu=302.4+j*32.2/12;tv=302.4+(j+1)*32.2/12;zm=min(arch_h(tu),arch_h(tv))-1
   lo=[(GX(tv)-13.2,Y(tv),0),(GX(tv)-9.5,Y(tv),0),(GX(tu)-9.5,Y(tu),0),(GX(tu)-13.2,Y(tu),0)]
   solid(lo,[(px,py,zm) for px,py,_ in lo],wood)
   tm=(tu+tv)/2;box(GX(tm)-13.6,Y(tm),0,2.2,3.0,zm-2,br)
  for z in [7,25,45,61]:
   for j in range(10):
    tu=303.0+j*31.0/10;tv=303.0+(j+1)*31.0/10;tm=(tu+tv)/2
    if z<arch_h(tm)-4:
     lo=[(GX(tv)-15.0,Y(tv),z),(GX(tv)-12.0,Y(tv),z),(GX(tu)-12.0,Y(tu),z),(GX(tu)-15.0,Y(tu),z)]
     solid(lo,[(px,py,z+4.5) for px,py,_ in lo],dg)
     box(GX(tm)-15.8,Y(tm),z+1.2,1.6,2.2,2.2,au)
  gem_x(GX(318.5)-16.5,Y(318.5),36,7.2)
 else:
  # Interior stone jambs, glowing sconces, threshold steps, and portcullis spikes
  for sgn in [-1,1]:
   tj=318.5+sgn*15.2
   for k in range(7):box(GX(tj)-13,Y(tj),k*6.5,6,5.5,6.2,dg)
   box(GX(tj)-16,Y(tj),30,3.5,3.5,8,br);drum(GX(tj)-16,Y(tj),38,1.7,7,light,.3)
  for j in range(3):
   box(GX(318.5)-14-j*3.5,Y(318.5),j*2.5,5,74-j*6,2.6,dg)
  for j in range(9):
   tp=305.0+j*27.0/8
   box(GX(tp)-13.5,Y(tp),57-abs(j-4)*1.3,3,3.5,14,br)
   drum(GX(tp)-13.5,Y(tp),52-abs(j-4)*1.3,.25,5,au,1.6)
  # Drawbridge deck across moat with basalt curbs, gilt-bronze straps & taut suspension chains
  bx0=399.0;bw=76.0;yc=Y(318.0)
  for i in range(15):
   if st==3 and i in [2,3,6,9,10]:continue
   px=bx0+i*7.1
   if px>GX(333.0)-10:continue
   box(px,yc,1,6.6,bw,4.2,wood if i%3 else dg)
   if i%3==1:
    box(px,yc,5.0,2.2,bw-4,1.3,br)
    for rj in [-30,-15,0,15,30]:box(px,yc+rj,6.2,1.8,2.2,1.2,au)
  for sgn in [-1,1]:
   vy=yc+sgn*(bw/2+1.5);t_edge=318.0-sgn*15.0;bx1=GX(t_edge)-11.0
   box((bx0+bx1)/2,vy,1,bx1-bx0+4,5.5,7.5,dg)
   box((bx0+bx1)/2,vy,8.5,bx1-bx0+2,3.6,2.0,au if st==2 else br)
   for i in range(8):
    if st==3 and i in [2,5]:continue
    px=bx0+4+i*12
    if px<bx1:box(px,vy,10.2,2.6,3.2,2.5,au)
   # Taut drawbridge suspension chains from outer bridge corners to gatehouse piers
   n_links=26 if st==2 else 9
   for k in range(n_links):
    f=k/25.0
    cx=(bx0+14)*(1-f)+(GX(t_edge)-16)*f
    cz=9.5*(1-f)+64.0*f-2.8*sin(pi*f)
    box(cx,vy,cz,4.0,2.2,2.4,br if k%2 else au,0.55)
  if st==3:
   ruins(478,yc,18,34);ruins(428,yc,18,22)
   box(442,yc-12,3,26,7,4,wood,.35);box(458,yc+15,4,22,6,4,wood,-.45)
 finish()
def tower(tag,x,t,r,h):
 y=Y(t)
 for st in [1,2,3]:
  begin(tag+('C' if st==3 else str(st)))
  if st!=3:
   drum(x,y,0,r*1.16,7,dg,r*1.08,n=16);drum(x,y,7,r*1.08,5,br,r*1.0,n=16);drum(x,y,12,r*1.01,3,au,r*.99,n=16)
   for j in range(15,int(h-14 if st==1 else 26),7):drum(x,y,j,r*.92,6.95,stone(),n=16)
   if st==1:
    if tag=='MAN':
     drum(x,y,0,r*1.26,12,dg,r*1.16,n=16);drum(x,y,12,r*1.16,4,au,r*1.10,n=16)
     for j in range(4):
      for i in range(9):box(x+19+10*j,y+36+5*j,i*7,10,25,7,stone())
      box(x+19+10*j,y+36+5*j,63,10,28,4,au)
      box(x+19+10*j,y+27+5*j,67,7,9,8,iv)
     for z in (22,26,78,82):drum(x,y,z,r*.99,2.5,br if z in (22,78) else au,n=16)
     for j in [-1,0,1]:
      u=x+17*j;v=y-30+6*abs(j)
      box(u,v,34,8,4,36,dg);box(u,v-1,36,4.5,4,32,tile)
      box(u,v-2,40,1.8,4,23,light)
      gem(u,v-3,72,4)
    else:
     # Glowing astral lancet arrow-slits on flanking faces of TW1/TW2
     for a in [pi*0.75,pi*1.25,pi*1.75]:
      u=x+r*.92*cos(a);v=y+r*.92*sin(a)
      box(u,v,20,7.5,4,22,dg,a+pi/2);box(u,v,22,4.2,4.5,18,tile,a+pi/2)
      box(u,v,24,1.7,5.0,13,light,a+pi/2)
    for j in range(10):
     a=j*pi/5
     post(x+r*.88*cos(a),y+r*.88*sin(a),8,4.4,h-22,False)
    # Machicolation corbel brackets supporting flared crown gallery
    for j in range(16):
     a=(j+.5)*pi/8;u=x+r*.99*cos(a);v=y+r*.99*sin(a)
     box(u,v,h-19,4.5,6.5,7,dg,a);box(u,v,h-13,5.2,8.5,5,iv,a)
    for z,w,m in [(h-15,1.03,dg),(h-11,1.11,au),(h-7,1.16,iv),(h-3,1.18,br),(h,1.16,dg)]:drum(x,y,z,r*w,4,m,n=16)
    drum(x,y,h+4,r*.86,1,au,n=16);drum(x,y,h+5,r*.78,1,dg,n=16)
    box(x,y-r,h-48,16,3.5,33,tile);box(x,y-r-.8,h-48,18,2,3,au)
    front([(x-8,h-48),(x,h-56),(x+8,h-48)],y-r-1.5,2,tile);gem(x,y-r-2,h-31,7)
   else:
    for j in range(80):
     a=random.random()*6.28;u=random.random()*r
     box(x+u*cos(a),y+u*sin(a),24,10,9,random.uniform(3,12),random.choice([dg,stone(),br]),a)
    ruins(x,y-r,r,42)
  for j in range(16):
   if st==2 or (st==3)!=(j>=8):continue
   a=(j+.5)*pi/8;u=x+r*1.02*cos(a);v=y+r*1.02*sin(a)
   box(u,v,h+3,8.2,r*.42,6,stone(),a);box(u,v,h+9,8.2,r*.26,7.5,iv,a);box(u,v,h+16.5,9.2,r*.29,2.2,au,a)
  finish()
tower('TW2',608,164,34,61);tower('MAN',760,356,33,138);tower('TW1',608,536,34,79)
begin('REAR')
for j in range(18):
 u=604+j*11.5;v=Y(134-j*2.1)
 for i in range(8):box(u,v,i*7,12,24,7,stone())
 box(u,v,55,12,27,4,au);box(u,v-7,59,8,9,9,iv)
 if j%5==3:post(u,v-13,0,7,67)
finish()
def visible(tag):return tag in ['WA2','WA5','REAR','ARCH','DOOR'] or tag.endswith(('1','C'))
for tag,o in parts.items():o.hide_render=o.hide_viewport=not visible(tag)
cam.location.x=-1.8
sc.render.resolution_x=1600;sc.render.resolution_y=1112;cam.data.ortho_scale=8
bpy.ops.wm.save_as_mainfile(filepath=str(Path('AstralKeep.blend').resolve()))
for tag,o in parts.items():o.hide_render=o.hide_viewport=True
for tag,o in parts.items():
 if len(sys.argv)>1 and tag not in sys.argv:continue
 o.hide_render=o.hide_viewport=False
 pts=[(v.co.x*100+580,(-v.co.y*100+700)*.395-v.co.z*91.868) for v in o.data.vertices]
 l=max(0,int(min(p[0] for p in pts))-4);r=min(800,int(max(p[0] for p in pts))+5)
 t=max(0,int(min(p[1] for p in pts))-4);b=min(556,int(max(p[1] for p in pts))+5)
 sc.render.resolution_x=(r-l)*3;sc.render.resolution_y=(b-t)*3;cam.data.ortho_scale=(r-l)/100
 cam.data.shift_x=(l+sc.render.resolution_x/6-400)/(r-l);cam.data.shift_y=(278-t-sc.render.resolution_y/6)/(r-l)
 if tag=='ARCH':
  cut=parts['DOOR'];cut.hide_render=cut.hide_viewport=False;cut.is_holdout=True
 img=render_cycles_img('temp9.png')
 if tag=='ARCH':cut.is_holdout=False;cut.hide_render=cut.hide_viewport=True
 a=Image.new('RGBA',(1600,1112));a.alpha_composite(img.resize(((r-l)*2,(b-t)*2),Image.Resampling.LANCZOS),(l*2,t*2));a.save('b_'+tag+'.png')
 print('done',tag,img.getbbox(),img.size,flush=True)
 o.hide_render=o.hide_viewport=True




