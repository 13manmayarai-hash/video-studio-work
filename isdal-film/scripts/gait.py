# Foot-locked procedural walk for the family/police mannequin rigs (bones thigh/shin/foot .L/.R, uarm/farm).
import bpy, math
from mathutils import Vector, Matrix, Quaternion
def _e(name,sc):
    o=bpy.data.objects.new(name,None); sc.collection.objects.link(o); o.empty_display_size=0.03; return o
def setup_walk(arm,start,heading,ground,f0,f1,fps=24,T=2.6,step=0.45,phase0=0.0,pole_angle=-90.0,arm_swing=14.0,lift=0.085,sc=None):
    """arm walks from world point start (x,y) along heading (radians, direction of travel in world XY),
    frames f0..f1. ground(x,y)->z. T = seconds per full stride cycle (slow motion when large)."""
    sc=sc or bpy.context.scene
    B=arm.data.bones
    hipL=B['thigh.L'].head_local; kneeL=B['shin.L'].head_local; ankL=B['foot.L'].head_local
    l1=(kneeL-hipL).length; l2=(ankL-kneeL).length; ank_h=ankL.z; side=abs(ankL.x)
    hip_h=hipL.z; base=max(0.,arm.get('base',0.)-.004)             # soles stand on the ground, not in it
    # world frame of the walker: char forward is local -Y
    fwd=Vector((math.cos(heading),math.sin(heading),0)); left=Vector((-fwd.y,fwd.x,0))
    # rz so that local -Y maps to fwd: R(rz)@(0,-1,0)=fwd -> rz=heading+pi/2
    rz=heading+math.pi/2; arm.rotation_euler=(0,0,rz)
    v=2*step/T; d=0.6*step
    maxd=math.sqrt(max(0.0,(l1+l2-0.004)**2-d**2)); base_drop=(hip_h-ank_h)-maxd+0.004
    legs={}
    for sd,sgn in (('L',1),('R',-1)):
        ik=_e(f'{arm.name}_ik{sd}',sc); pole=_e(f'{arm.name}_pole{sd}',sc); fr=_e(f'{arm.name}_frot{sd}',sc); fr.rotation_mode='QUATERNION'
        c=arm.pose.bones[f'shin.{sd}'].constraints.new('IK'); c.target=ik; c.pole_target=pole; c.chain_count=2; c.pole_angle=math.radians(pole_angle)
        cr=arm.pose.bones[f'foot.{sd}'].constraints.new('COPY_ROTATION'); cr.target=fr
        legs[sd]=(sgn,ik,pole,fr)
    for pb in arm.pose.bones: pb.rotation_mode='XYZ'
    Rarm=Matrix.Rotation(rz,3,'Z')
    rest_foot={sd:(Rarm@B[f'foot.{sd}'].matrix_local.to_3x3()).to_quaternion() for sd in 'LR'}
    for f in range(f0,f1+1):
        t=(f-f0)/fps; G=Vector((start[0],start[1],0))+fwd*(v*t)
        pL=(phase0+t/T)%1.0
        gz=ground(G.x,G.y)+base
        bob=-base_drop-0.012*(1+math.cos(4*math.pi*pL))*0.5
        arm.location=(G.x,G.y,gz+bob); arm.keyframe_insert('location',frame=f)
        for sd in 'LR':
            sgn,ik,pole,fr=legs[sd]
            p=(pL+(0.0 if sd=='L' else 0.5))%1.0
            pitch=0.0; up=0.0
            if p<0.6:
                s=p/0.6; off=d-2*d*s
                if s<0.12: pitch=math.radians(-12)*(1-s/0.12)          # heel strike, toe up
                if s>0.7:
                    k=(s-0.7)/0.3; pitch=math.radians(32)*k*k; up=0.22*math.sin(pitch)   # heel peel, rolls on toe
            else:
                s=(p-0.6)/0.4; s2=(1-math.cos(math.pi*s))/2; off=-d+2*d*s2; up=lift*math.sin(math.pi*s)+0.22*math.sin(math.radians(32))*(1-s)**2
                pitch=math.radians(32)*(1-s)**2 - math.radians(12)*max(0,(s-0.75)/0.25)
            A=G+fwd*off+left*(side*sgn); A.z=ground(A.x,A.y)+base+ank_h+up
            ik.location=A; ik.keyframe_insert('location',frame=f)
            K=G+fwd*0.9+left*(side*sgn); K.z=gz+0.5; pole.location=K; pole.keyframe_insert('location',frame=f)
            q=Quaternion(left,pitch)@rest_foot[sd]; fr.rotation_quaternion=q; fr.keyframe_insert('rotation_quaternion',frame=f)
            # arms swing opposite the same-side leg: leg front (off>0) -> arm back
            ua=arm.pose.bones.get(f'uarm.{sd}')
            if ua:
                ua.rotation_euler=(math.radians(arm_swing*(off/d)),0,0); ua.keyframe_insert('rotation_euler',frame=f)
                fa=arm.pose.bones.get(f'farm.{sd}')
                if fa: fa.rotation_euler=(math.radians(-8-6*max(0,-off/d)),0,0); fa.keyframe_insert('rotation_euler',frame=f)
        sp=arm.pose.bones.get('chest')
        if sp: sp.rotation_euler=(0,0,math.radians(3*math.cos(2*math.pi*pL))); sp.keyframe_insert('rotation_euler',frame=f)
    return dict(v=v,d=d,drop=base_drop,legs=legs)
