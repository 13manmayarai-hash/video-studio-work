# Clothing and evidence close-ups. SHOT: row (25) glasses (34) finger (35) lining, neck, tongue (36) seam (37)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('BLUR','.10')
import desk; from desk import *
ART=f'{ROOT}/art'
def knit(col,scale=46,key='knit'):
    m=bpy.data.materials.new(key); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; uv=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale/8,scale/8,1); L.new(uv.outputs['UV'],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=img(f'{ART}/knit_h.png','Non-Color'); L.new(mp.outputs[0],t.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=tuple(c*.10 for c in col)+(1,); r.color_ramp.elements[1].color=tuple(col)+(1,); r.color_ramp.elements[1].position=.8; L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.45; b.inputs['Sheen Roughness'].default_value=.4; b.inputs['Specular IOR Level'].default_value=.15
    f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=1500; f.inputs['Detail'].default_value=3; L.new(uv.outputs['Object'],f.inputs['Vector']); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.22; L.new(f.outputs[0],ad.inputs[0]); L.new(t.outputs[0],ad.inputs[2]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.0022; L.new(ad.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); return m
def rayz(x,y,skip=()):
    dg=bpy.context.evaluated_depsgraph_get(); z=.6
    for _ in range(8):
        ok,q,n_,_,o,_=sc().ray_cast(dg,(x,y,z),(0,0,-1))
        if not ok: return Vector((x,y,.0)),Vector((0,0,1))
        if o.name.startswith(('Patch','thr','Fog','bit')): z=q.z-.0004; continue
        return q,n_
def ghost(cx,cy,rz,lw=.062,lh=.026,seed=1,bit=True,col=(.70,.64,.52),pale=1.,torn=1.):
    """what the scissors left: paler patch, needle holes, cut threads, one corner of the label still sewn in"""
    rr=random.Random(seed); R=Matrix.Rotation(math.radians(rz),2); P=lambda x,y,up=0: (lambda v,q: rayz(cx+v.x,cy+v.y)[0]+Vector((0,0,up)))(R@Vector((x,y)),0); bpy.context.view_layer.update()
    m=bpy.data.materials.get('patch') or picture('patch',f'{ART}/label_cut.png',.9); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=next(x for x in nt.nodes if x.type=='TEX_IMAGE'); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); thr=bpy.data.materials.get('cutthr') or flat('cutthr',col,.8); n=28; G={(i,j):P((i/n-.5)*lw*1.12,(j/12-.5)*lh*1.2,.0014) for i in range(n+1) for j in range(13)}; mb=MB()
    for i in range(n):
        for j in range(12): mb.quad([tuple(G[i,j]),tuple(G[i+1,j]),tuple(G[i+1,j+1]),tuple(G[i,j+1])],m,[(i/n,j/12),((i+1)/n,j/12),((i+1)/n,(j+1)/12),(i/n,(j+1)/12)])
    mb.obj('Patch',smooth=True)
    def tuft(p,k,L0=1.):
        for a in range(k):
            cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00015; sp=cu.splines.new('NURBS'); sp.points.add(4); sp.use_endpoint_u=True; d=Vector((rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(.3,1.2))).normalized(); L_=rr.uniform(.002,.008)*L0
            for i,pt in enumerate(sp.points): s_=i/4; v=p+d*L_*s_+Vector((rr.uniform(-1,1),rr.uniform(-1,1),-.4*s_))*.0010*i; pt.co=(*v,1)
            cu.materials.append(thr); link(bpy.data.objects.new('thr',cu))
    def stitch(a,b_):                                              # a stitch still in the cloth
        cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00020; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        for bp,q in zip(sp.bezier_points,(a,(a+b_)/2+Vector((0,0,.0007)),b_)): bp.co=q; bp.handle_left_type=bp.handle_right_type='AUTO'
        cu.materials.append(thr); link(bpy.data.objects.new('thr',cu))
    k=int(lw/.0036)
    for s in (-1,1):
        for i in range(k):
            x=(i/k-.5)*lw+rr.uniform(-.0004,.0004); a=P(x,s*lh/2,.0010)
            if rr.random()<.55: stitch(a,P(x+.0022,s*lh/2+rr.uniform(-.0003,.0003),.0010))
            else: tuft(a,rr.choice((1,2,2)),torn)
        for j in range(int(lh/.0040)):
            a=P(s*lw/2,(j*.0040/lh-.5)*lh,.0010); stitch(a,P(s*lw/2,(j*.0040/lh-.5)*lh+.0022,.0010)) if rr.random()<.5 else tuft(a,2,torn)
    if bit:
        cr=bpy.data.materials.get('labelbit') or flat('labelbit',(.62,.56,.44),.9,bump=.9,nscale=900); g=20; V={}
        for i in range(g+1):
            for j in range(g+1):
                u,v=i/g,j/g; q=.0125*u,.0105*v; p=P(lw/2-q[0],lh/2-q[1],.0016+.0040*(u*v)**1.2); V[i,j]=p
        mb=MB()
        for i in range(g):
            for j in range(g):
                if (i+j)/(2*g)+.10*math.sin(i*1.9)+.06*math.sin(j*3.1)<.62: mb.quad([tuple(V[i,j]),tuple(V[i+1,j]),tuple(V[i+1,j+1]),tuple(V[i,j+1])],cr)
        mb.keepn=1; o=mb.obj('bit',smooth=True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0004
        for a in range(9): tuft(P(lw/2-.0125*(a/8),lh/2-.0105*(1-a/8)*1.1,.0040),1,.6)
def settle(): sc().frame_set(1); bpy.context.view_layer.update()
def bring(file,names,loc,rz=0,rot=(0,0),anchor='min'):
    """loose objects from a cast file, set down on the table"""
    with bpy.data.libraries.load(f'{ROOT}/chars/{file}.blend',link=False) as (a,b): b.objects=[n for n in a.objects if n in names]
    obs=[o for o in b.objects if o]; e=link(bpy.data.objects.new('Set',None)); 
    for o in obs:
        for m in list(o.modifiers):
            if m.type in('ARMATURE','SURFACE_DEFORM'): o.modifiers.remove(m)
        w=o.matrix_parent_inverse@o.matrix_basis; o.parent=None; o.animation_data_clear(); link(o); o.matrix_world=w
    bpy.context.view_layer.update(); pts=[o.matrix_world@Vector(c) for o in obs for c in o.bound_box]; mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]; c=Vector(((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2])); print('BRING',names,mn,mx)
    for o in obs: w=o.matrix_world.copy(); o.parent=e; o.matrix_world=Matrix.Translation(-c)@w
    e.location=loc; e.rotation_euler=(math.radians(rot[0]),math.radians(rot[1]),math.radians(rz)); return e,obs
def laid(file,names,loc,rz=0,flat_=.13,seed=1,open_=0):
    """one of her real garments, laid on its back on the table, neck towards the lens, pressed flat with soft creases"""
    import mathutils
    with bpy.data.libraries.load(f'{ROOT}/chars/{file}.blend',link=False) as (a,b): b.objects=[n for n in a.objects if n in names]
    obs=[o for o in b.objects if o]; V=[]; out_=[]
    for o in obs:
        if o.animation_data: o.animation_data_clear()
        link(o); w=o.matrix_parent_inverse@o.matrix_basis; o.parent=None
        for m in list(o.modifiers):
            if m.type in('ARMATURE','SURFACE_DEFORM','CLOTH','COLLISION'): o.modifiers.remove(m)
        me=o.data.copy(); 
        if me.shape_keys: co=[k.co.copy() for k in me.shape_keys.key_blocks[0].data]; o.data=me; o.shape_key_clear(); [setattr(v,'co',c) for v,c in zip(o.data.vertices,co)]
        else: o.data=me
        for v in o.data.vertices: p=w@v.co; v.co=Vector((-p.x,-p.z,-p.y)); V.append(v.co)
        o.matrix_basis=Matrix(); out_.append(o)
    for o in out_:
        for m in o.data.materials:
            b_=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m and m.node_tree else None
            if b_:
                q=b_.inputs['Base Color']; g=m.node_tree.nodes.new('ShaderNodeHueSaturation'); g.inputs['Saturation'].default_value=.46; g.inputs['Value'].default_value=.62; g.inputs['Color'].default_value=q.default_value[:]
                if q.is_linked: m.node_tree.links.new(q.links[0].from_socket,g.inputs['Color'])
                m.node_tree.links.new(g.outputs[0],q)
                N=m.node_tree.nodes; L=m.node_tree.links; tc=N.new('ShaderNodeTexCoord'); hs=[]      # woven wool: warp, weft and stray fibres, so it never looks like clay
                for d_ in('X','Y'): wv=N.new('ShaderNodeTexWave'); wv.bands_direction=d_; wv.inputs['Scale'].default_value=EV('WEAVE',150.); wv.inputs['Distortion'].default_value=1.6; wv.inputs['Detail'].default_value=2; L.new(tc.outputs['Object'],wv.inputs['Vector']); hs.append(wv.outputs[1])
                nf=N.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=420; nf.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],nf.inputs['Vector']); hs.append(nf.outputs[0]); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(hs[0],ad.inputs[0]); L.new(hs[1],ad.inputs[1]); L.new(hs[2],ad.inputs[2])
                bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.0009; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b_.inputs['Normal']); mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=1.4; mr.inputs['To Min'].default_value=.22; mr.inputs['To Max'].default_value=.62; L.new(ad.outputs[0],mr.inputs['Value']); L.new(mr.outputs[0],g.inputs['Value']); b_.inputs['Roughness'].default_value=.95; b_.inputs['Sheen Weight'].default_value=.25
    y0=min(v.y for v in V); cx=(min(v.x for v in V)+max(v.x for v in V))/2; z0=min(v.z for v in V); mid=[v.z for v in V]; zc=sum(mid)/len(mid); nz=lambda p,s,k: mathutils.noise.noise(Vector((p.x*s+k,p.y*s,k*2.1)))
    for o in out_:
        for v in o.data.vertices:
            x,y,z=v.co.x-cx,v.co.y-y0,v.co.z; t=(z-z0); zz=t*flat_; q=Vector((x,y,0)); rd=lambda s_,k_,a_:a_*max(0,1-abs(nz(Vector((q.x+.25*q.y,q.y*.55,0)),s_,k_))*5.5)**1.6; zz+=EV('CR',1.)*(rd(5,seed,.013)+rd(9,seed+4,.007)+rd(17,seed+9,.0028)+.004*max(0,nz(q,7,seed+3))+.0015*nz(q,24,seed+6)+.001)*(1 if z>zc else .12)+(.0045 if any(k_ in o.name for k_ in('ollar','Gilt','Patch')) and z>zc else 0); v.co=Vector((x+.006*nz(q,4,seed+5),y+.006*nz(q,4,seed+7),zz+.002))
        o.data.update(); o.location=loc; o.rotation_euler=(0,0,math.radians(rz))
    return out_
def suitcase_inside(w=.62,d=.44,h=.13):
    """open suitcase seen from inside: paper-lined walls, leather rim, brass corners, two straps"""
    lin=pbr('quatrefoil_jacquard_fabric',2.6,(.30,.24,.17),rough=.9,bump=.5,sat=.45,key='caselining'); lea=pbr('brown_leather',4,(.42,.30,.22),rough=.7,key='caseleather'); mb=MB(); mb.box((-w/2,-d/2,-.004),(w/2,d/2,0),lin,3); mb.obj('Case floor'); 
    for a,b_ in (((-w/2-.004,-d/2-.004,0),(w/2+.004,-d/2,h)),((-w/2-.004,d/2,0),(w/2+.004,d/2+.004,h)),((-w/2-.004,-d/2,0),(-w/2,d/2,h)),((w/2,-d/2,0),(w/2+.004,d/2,h))): q=MB(); q.box(a,b_,lin,3); q.obj('Case wall')
    for a,b_ in (((-w/2-.012,-d/2-.012,h-.004),(w/2+.012,-d/2+.003,h+.008)),((-w/2-.012,d/2-.003,h-.004),(w/2+.012,d/2+.012,h+.008)),((-w/2-.012,-d/2-.012,h-.004),(-w/2+.003,d/2+.012,h+.008)),((w/2-.003,-d/2-.012,h-.004),(w/2+.012,d/2+.012,h+.008))): q=MB(); q.box(a,b_,lea,4); q.obj('Case rim',bevel=.003)
if __name__=='__main__':
    O=sys.argv[sys.argv.index('--')+1:]; out,W_,H_,SPP=O[0],int(O[1]),int(O[2]),int(O[3]); FR=[int(x) for x in O[4].split(',')]; SHOT=os.environ.get('SHOT','row'); EV=lambda k,d: type(d)(os.environ.get(k,d))
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(5); world((.25,.4,.6),.03)
    def go(cam,lens,fs,focus,expo=0,shake=.0010): camera(cam,lens,fs,focus,shake); setup(W_,H_,SPP,expo=EV('EXPO',float(expo))); render(out,FR)
    if SHOT=='row':        # 25: coat, dress, jumper, scarf laid in a row on the station table; every label is gone
        table('wood_table_worn',1.0,(.36,.31,.28),.7,size=4.0); C=[('isdal_outfit_2_belgian_antique_dealer',('Jacket','Patch pockets','Gilt buttons'),-.44,-4),('isdal_outfit_1_paris_saleswoman',('Dress','Collar'),-.06,3),('isdal_outfit_5_hotel_room_407',('Dressing gown','Shawl collar'),.345,-4),('isdal_outfit_3_tourist',('Dress.001','Dress'),.76,5)]
        for k,(f,n,x,rz) in enumerate(C): laid(f,n,(x,-.16+.02*(k%2),0),rz,.085,k+2)
        settle(); 
        for k,(f,n,x,rz) in enumerate(C): ghost(x+EV('GOX',0.),-.16+EV('GOY',.03)+.02*(k%2),rz,.056,.024,seed=k+2,bit=k%2==0)
        tp=flat('tagp',(.52,.44,.30),.9,noise=.3,nscale=90); ti=flat('tagi',(.03,.025,.03),.9); stg=flat('tagstring',(.5,.43,.3),.9)
        for k,(f,n,x,rz) in enumerate(C):                          # string tags with numbers, as the police laid them out
            tx_,ty_=x+(.10,.115,.10,.10)[k],-.205-.012*(k%2); t=MB(); t.box((-.030,-.016,0),(.030,.016,.0007),tp); o=t.obj('Tag',bevel=.0003); o.location=(tx_,ty_,rayz(tx_,ty_)[0].z+.0035); o.rotation_euler=(.04,-.05,math.radians((14,-10,18,-14)[k])); f_=bpy.data.curves.new('n','FONT'); f_.body='No. '+str(k+1); f_.size=.017; f_.align_x='CENTER'; f_.align_y='CENTER'; f_.font=bpy.data.fonts.load(f'{ROOT}/fonts/typed.ttf',check_existing=True); f_.materials.append(ti); q=link(bpy.data.objects.new('TagNo',f_)); q.parent=o; q.location=(.003,0,.0009)
        pencil((.13,-.235,0),12); 
        lamplight((-.62,.30,.52),(.10,-.10,.0),EV('KEY',58.),84,(1,.78,.52)); area((1.1,-.3,.6),(.2,-.1,0),5,.4,(.40,.60,1)); dustfog(.12)
        go([(1,(-.40,-.66,.50),(-.17,.055,.01)),(96,(.16,-.68,.52),(.30,.055,.01))],EV('RL',35.),4.5,[(1,(-.18,-.08,.02)),(96,(.28,-.08,.02))]) if not os.environ.get('TOP') else go([(1,(.1,-.1,1.9),(.1,.2,0)),(2,(.1,-.1,1.9),(.1,.2,0))],30,8,[(1,(0,0,0)),(2,(0,0,0))],2.5)
    elif SHOT=='lining':   # 36a: coat lining
        table('dark_wood'); drape((0,.02,0),(.42,.34),pbr('fabric_pattern_07',4.2,(.34,.30,.22),rough=.8,bump=.9,sat=.55,key='plaid'),((-.14,.10,.030),(.12,.09,.022),(-.02,-.13,.018)),9,90,40,7,.0022,name='Lining'); drape((-.02,.19,.01),(.56,.22),pbr('denim_fabric',5.5,(.22,.23,.28),rough=1,bump=1.7,sat=.25,key='wool'),((-.15,.03,.035),(.10,.02,.030)),5,90,40,3,.004,name='Coat'); settle(); ghost(.012,-.012,8,.070,.028,3)
        lamplight((.45,.20,.26),(0,0,.01),EV('KEY',11.),52,(1,.74,.46)); area((-.5,-.2,.35),(0,0,0),1.2,.3,(.40,.62,1)); go([(1,(-.085,-.215,.150),(.004,.000,.022)),(28,(-.045,-.190,.130),(.012,.000,.022))],55,4.0,[(1,(.005,-.02,.022)),(28,(.012,-.015,.022))])
    elif SHOT in('neck','seam'): # 36b, 37: jumper neck in ribbed wool; then the cut edge from very near
        table('dark_wood'); kn=knit((.30,.080,.045),420); mb=MB(); n=520; rows=26; P={}; rx,ry=.105,.070
        import mathutils
        for i in range(n+1):                                       # ribbed neckband standing up from the folded jumper
            a=6.28318*i/n; rib0=.0013*math.tanh(2.2*math.sin(a*62))
            for j in range(rows+1): v=j/rows; lean=.010*(1-math.cos(v*2.6)); hh=.030*math.sin(min(1.,v*1.18)*1.5708); rib=rib0*min(1,4*v,4*(1-v)); w_=1+.05*math.sin(a*2+1)+.03*math.sin(a*3); r_=1; fold=.0045*math.sin(math.pi*v); P[i,j]=((rx+lean+rib-fold*.5)*w_*math.cos(a),(ry+lean+rib-fold*.5)*w_*math.sin(a),.010+hh*(1+.14*math.sin(a+.6)))
        for i in range(n):
            for j in range(rows): mb.quad([P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]],kn,[(i/n*1.35,j/rows*.075),((i+1)/n*1.35,j/rows*.075),((i+1)/n*1.35,(j+1)/rows*.075),(i/n*1.35,(j+1)/rows*.075)])
        mb.keepn=1; o=mb.obj('Neckband',smooth=True); o.hide_render=o.hide_viewport=SHOT=='seam'; o.location=(0,-.015,.004); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0032
        drape((0,.0,0),(.52,.46),kn,((-.19,.15,.024),(.20,.14,.022),(-.18,-.19,.018),(.19,-.20,.020)),3,120,40,5,.0034,name='Jumper'); settle(); ghost(.004,.004,4,.052,.024,5,torn=1.3)
        lamplight((-.20,.10,.40),(0,0,.0),EV('KEY',14.),52,(1,.74,.46)); area((.5,-.1,.3),(0,0,0),1.1,.3,(.40,.62,1))
        if SHOT=='neck': go([(1,(.070,-.235,.165),(.0,-.004,.018)),(27,(.040,-.205,.150),(.002,-.002,.018))],50,3.6,[(1,(.0,-.003,.018)),(27,(.0,-.003,.018))])
        else: go([(1,(-.040,-.115,.075),(-.002,-.002,.006)),(62,(.006,-.110,.068),(.016,-.002,.006))],72,5.0,[(1,(-.002,-.006,.006)),(62,(.016,-.006,.006))],shake=.0006)
    elif SHOT=='tongue':   # 36c: shoe tongue
        table('wood_table_worn',1.0,(.36,.31,.28),.7); e,obs=bring('isdal_outfit_3_tourist',('Sandals','Sandal soles'),(.02,.0,0),0); e.rotation_euler=(0,0,math.radians(166)); settle(); print('SOLE',rayz(-.05,-.03)[0][:],rayz(.09,-.03)[0][:]); gx,gy=EV('SX',-.112),EV('SY',-.040); ghost(gx,gy,EV('SR',-12.),.034,.015,4,torn=.7)
        lamplight((-.40,.20,.42),(0,0,.03),EV('KEY',22.),58,(1,.78,.52)); area((.5,-.2,.35),(0,0,.03),3.2,.3,(.40,.62,1)); go([(1,(-.150,-.290,.250),(-.070,-.045,.02)),(27,(-.125,-.265,.225),(-.078,-.058,.02))],62,3.6,[(1,(-.09,-.08,.02)),(27,(-.09,-.08,.02))])
    elif SHOT=='glasses':  # 34: sunglasses in the open case, powder dusted on one lens
        suitcase_inside(); drape((.10,.08,0),(.40,.30),pbr('quatrefoil_jacquard_fabric',3.6,(.12,.15,.17),rough=.6,sat=.5,key='scarf2'),((-.08,.04,.030),(.10,-.02,.026),(.02,-.10,.014)),17,90,42,8,.0016); drape((-.17,.05,0),(.24,.30),pbr('denim_fabric',5.5,(.26,.23,.20),rough=1,bump=1.6,sat=.3,key='wool'),((0,.05,.035),(.02,-.08,.02)),-8,80,40,3,.004)
        settle(); e,obs=bring('isdal_outfit_3_tourist',('Sunglasses','Dark lenses'),(.01,-.075,.0),0); globals().update(E=e); print('GL',[(o.name,[tuple(round(x,3) for x in o.matrix_world@Vector(c)) for c in o.bound_box][::7],[m.name for m in o.data.materials]) for o in obs])
        lamplight((-.34,-.02,.40),(0,-.02,.02),EV('KEY',36.),62,(1,.78,.52)); area((.45,-.15,.35),(0,0,0),3.4,.3,(.40,.62,1)); area((.10,-.42,.10),(.03,-.06,.03),.5,.10,(1,.93,.82)); e.rotation_euler=(math.radians(EV('GX',78.)),0,math.radians(-20)); e.location=(.01,.075,EV('GZ',.030))
        ln=next(o for o in obs if 'lens' in o.name.lower()); L_=[v.co.copy() for v in ln.data.vertices]; M=e.matrix_world.inverted()@ln.matrix_world if False else ln.matrix_basis; W_L=[ln.matrix_local@v for v in L_]; hx=[v for v in W_L if v.x>0]; c_=[(min(v[i] for v in hx)+max(v[i] for v in hx))/2 for i in range(3)]; zt=max(v.z for v in hx); print('LENS',c_,zt)
        pm=bpy.data.materials.new('powder'); pm.use_nodes=True; N=pm.node_tree.nodes; K=pm.node_tree.links; b_=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=img(f'{ART}/powder_print.png','sRGB'); t.extension='CLIP'; b_.inputs['Base Color'].default_value=(.30,.30,.28,1); b_.inputs['Roughness'].default_value=1; tr=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=EV('PW',2.2); K.new(t.outputs[1],pw.inputs[0]); K.new(pw.outputs[0],x.inputs[0]); K.new(tr.outputs[0],x.inputs[1]); K.new(b_.outputs[0],x.inputs[2]); K.new(x.outputs[0],N['Material Output'].inputs['Surface'])
        dgx=[(v.x-c_[0],v.y-c_[1],v.z) for v in hx]; topz=lambda x_,y_: min(dgx,key=lambda q:(q[0]-x_)**2+(q[1]-y_)**2-(q[2]-zt)*.002)[2]; mb=MB(); n=14; w_,h_=.027,.035
        for i in range(n):
            for j in range(n): f=lambda u,v:(c_[0]+(u-.5)*w_,c_[1]+(v-.5)*h_,zt+.0009); mb.quad([f(i/n,j/n),f((i+1)/n,j/n),f((i+1)/n,(j+1)/n),f(i/n,(j+1)/n)],pm,[(i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n)])
        o=mb.obj('Powder print'); o.parent=e
        bpy.context.view_layer.update(); P0=sum((o.matrix_world@v.co for v in o.data.vertices),Vector())/len(o.data.vertices); nn=(o.matrix_world.to_3x3()@o.data.polygons[0].normal).normalized(); nn=nn if nn.y<0 else -nn; print('PRINT',P0[:],nn[:]); q=lambda x,y,z:(P0.x+x,P0.y+y,P0.z+z); go([(1,q(-.085,-.150,.085),q(.010,0,-.002)),(84,q(.000,-.150,.070),q(.004,0,-.001))],62,6.3,[(1,q(0,0,0)),(84,q(0,0,0))])
    elif SHOT=='finger':   # 35: the print card under the lamp; the name line is empty
        table('dark_wood',.9,(.40,.36,.34),.55); folder((-.03,.03,0),4,.36,.27); sheet(f'{ART}/fingerprint.jpg',.225,.150,(0,0,.0045),-3,.05,.10,3,name='Print card',wave=1.4); ip=flat('padtin',(.05,.055,.06),.4,.8,noise=.4); mb=MB(); mb.box((.150,-.035,0),(.250,.035,.010),ip,2); mb.obj('Pad tin',bevel=.003); mb=MB(); mb.box((.156,-.029,.0098),(.244,.029,.0106),flat('padink',(.006,.006,.010),.35,bump=.8,nscale=500)); mb.obj('Ink pad'); asset('magnifying_glass_01',(-.165,-.045,.004),38); pencil((.13,-.110,0),14); sheet(f'{ART}/note_h0.jpg',.0001,.0001,(5,5,0))
        lamplight((-.42,.26,.40),(0,0,0),EV('KEY',20.),48,(1,.72,.42)); area((.6,.1,.4),(0,0,0),2.0,.35,(.40,.62,1)); dustfog(.16)
        go([(1,(.055,-.265,.200),(-.012,.010,.004)),(84,(.000,-.205,.160),(-.020,.022,.004))],42,3.2,[(1,(-.02,.0,.006)),(50,(-.03,.03,.006)),(84,(-.03,.035,.006))])
