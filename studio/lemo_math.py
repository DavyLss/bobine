"""Python ports of Lemo-Opuscar's MIT gear, assembly, fold and articulation maths.
Copyright (c) 2026 Lemomo (LemoLab).
Copyright (c) 2026 SecondFirst Pty Ltd, trading as LemoLab.
See studio/canvas/vendor/lemo/LICENSE.txt and PROVENANCE.json.
Ported from blueprint/demo/{draw,machine}.js, instruction-manual/demo/rig.js
and papercut-red/demo/fold.js; geometry only, no film assets.
"""
import math

def gear_points(cx,cy,teeth,module,rotation=0):
 r=module*teeth/2;outer=r+module;root=r-1.25*module;points=[];step=math.tau/teeth
 for i in range(teeth):
  angle=rotation+i*step
  for radius,fraction in [(root,-.30),(outer,-.16),(outer,.16),(root,.30)]:
   a=angle+fraction*step;points.append((cx+math.cos(a)*radius,cy+math.sin(a)*radius))
  for k in range(1,4):
   a=angle+(.30+.4*k/4)*step;points.append((cx+math.cos(a)*root,cy+math.sin(a)*root))
 return points

def mesh_angle(angle,t1,t2,c1,c2):
 phi=math.atan2(c2[1]-c1[1],c2[0]-c1[0])
 return phi+math.pi-math.pi/t2-(angle-phi)*t1/t2

def explode_of(part,progress):
 order=['vane','net','cw','boom','head','mast','chain','bellows','base','gauge','crank','big','idler','pinion']
 if part not in order:return 0
 t=max(0,min(1,progress*(1+len(order)*.055)-order.index(part)*.055))
 return 4*t*t*t if t<.5 else 1-(-2*t+2)**3/2


def ik_point(a,c,upper,lower,hint):
 """Port of the Lemo two-bone IK; return the elbow, in 3D coordinates."""
 def dot(x,y):return sum(i*j for i,j in zip(x,y))
 def norm(x):
  length=math.sqrt(dot(x,x)) or 1
  return [i/length for i in x]
 delta=[j-i for i,j in zip(a,c)];length=math.sqrt(dot(delta,delta));u=norm(delta)
 length=max(min(length,(upper+lower)*.999),abs(upper-lower)*1.01+.01)
 ca=(upper*upper+length*length-lower*lower)/(2*upper*length);sa=math.sqrt(max(0,1-ca*ca))
 projection=dot(hint,u);v=norm([h-t*projection for h,t in zip(hint,u)])
 return [origin+upper*(axis*ca+bend*sa) for origin,axis,bend in zip(a,u,v)]

def fold_scale(progress):
 t=max(0,min(1,progress));e=4*t*t*t if t<.5 else 1-(-2*t+2)**3/2
 return math.cos(math.pi*e)
