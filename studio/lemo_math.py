"""Python ports of Lemo-Opuscar's MIT gear and exploded-view maths.
Copyright (c) 2026 Lemomo (LemoLab).
Copyright (c) 2026 SecondFirst Pty Ltd, trading as LemoLab.
See studio/canvas/vendor/lemo/LICENSE.txt and PROVENANCE.json.
Ported from blueprint/demo/{draw,machine}.js; geometry only, no film assets.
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
