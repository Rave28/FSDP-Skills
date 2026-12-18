"""Reusable educational CAD component constructors (illustrative parameters).
Each returns (solid compound, local anchor). No installation tolerances or manufacturer claim.
"""
import math

def _positive(*v):
    if not all(isinstance(n,(float,int)) and math.isfinite(n) and n>0 for n in v):raise ValueError('positive finite dimensions required')
def prism(l,w,h,x=0,y=0,z=0):
    import cadquery as cq
    _positive(l,w,h);return cq.Solid.makeBox(l,w,h,cq.Vector(x,y,z))
def cylinder(r,l,x=0,y=0,z=0,axis=(0,0,1)):
    import cadquery as cq
    _positive(r,l)
    if tuple(axis) not in ((1,0,0),(0,1,0),(0,0,1)):raise ValueError('axis must be +X, +Y or +Z')
    return cq.Solid.makeCylinder(r,l,cq.Vector(x,y,z),cq.Vector(*axis))
def motor(x,y,z,scale=1.0,fins=5):
    import cadquery as cq
    _positive(scale)
    if type(fins)!=int or not 0<=fins<=10:raise ValueError('0..10 illustrative fins')
    def b(l,w,h,dx,dy,dz):return prism(l*scale,w*scale,h*scale,x+dx*scale,y+dy*scale,z+dz*scale)
    def c(r,l,dx,dy,dz):return cylinder(r*scale,l*scale,x+dx*scale,y+dy*scale,z+dz*scale,(0,1,0))
    ps=[c(10,20,0,-30,0),c(7,5,0,-35,0),c(3,10,0,-10,0),b(14,14,7,-7,-25,10),b(18,19,3,-9,-29,-13)]
    ps += [c(11.5,1.7,0,-28+k*(15/max(1,fins-1)),0) for k in range(fins)]
    return cq.Compound.makeCompound(ps),(x,y-35*scale,z+2*scale)
def sensor(x,y,z,w=8,d=9,h=9,stand=18):
    import cadquery as cq
    _positive(w,d,h,stand);return cq.Compound.makeCompound([prism(w,d,h,x,y,z+stand),prism(3,4,stand,x+w/2-1.5,y+d/2-2,z)]),(x+w/2,y+d/2,z+stand+h/2)
def actuator(x,y,z,r=8,body=28,rod=15):
    import cadquery as cq
    _positive(r,body,rod);return cq.Compound.makeCompound([cylinder(r,body,x,y,z+rod),cylinder(r*.36,rod,x,y,z),cylinder(r*1.6,3,x,y,z-3)]),(x,y,z+rod+body/2)
