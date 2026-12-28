"""Hangs a plain grid of cloth over the ridge line, lets it settle, and writes its resting shape to drape.json.

You only need this to change how the sheet hangs. Run it from the repository folder, then run build.py:
    blender -b --factory-startup --python-exit-code 1 -P source/drape.py

The sizes on the first line, and the ridge height and sag, have to match canvas_shelter.py. The cloth is fixed along the ridge and at the ten holes with pegs. A little wind stirs it, then dies away.
"""
import bpy, json, math, os, random, time; from mathutils import Vector,noise
t0=time.time(); W,L,HEM=3.1,3.05,.04; NX,NY=124,122; F,ZP,TOP,SAG=1.02,.11,1.2,.07; R=random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
top=lambda x: TOP-SAG*(1-(x/2.1)**2)
ex,ey=W/2-HEM/2,L/2-HEM/2; holes=[(-ex+i*ex/2,k*ey) for k in(-1,1) for i in range(5)]; aim={h:Vector((h[0]*.968+R.uniform(-.02,.02),(F+R.uniform(-.03,.022))*(1 if h[1]>0 else -1),ZP+R.uniform(-.015,.015))) for h in holes}
def start(x,y):   # a tidy ridge to begin with
    u=abs(y)/ey; k=1 if y>0 else -1; a=aim[min((h for h in holes if h[1]*k>0),key=lambda h:abs(h[0]-x))]; z=top(x)+.012; return Vector((x*.97,k*F*u,z+(ZP-z)*u+.006*noise.noise((x*3,y*3,0))))
flat=[(-W/2+W*i/NX,-L/2+L*j/NY) for j in range(NY+1) for i in range(NX+1)]; faces=[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NY) for i in range(NX)]
me=bpy.data.meshes.new('c'); me.from_pydata([(x,y,0) for x,y in flat],[],faces); o=bpy.data.objects.new('c',me); s.collection.objects.link(o); pin=o.vertex_groups.new(name='pin'); o.shape_key_add(name='Basis'); st=o.shape_key_add(name='flat',from_mix=False); st.value=0
for i,(x,y) in enumerate(flat):
    p=start(x,y); n=min(holes,key=lambda h:(h[0]-x)**2+(h[1]-y)**2); d=math.dist(n,(x,y)); e=abs(y)<.001
    if d<.022: q=aim[n]; dirv=Vector((x-n[0],(y-n[1])*.68,-(y-n[1])*.73*(1 if y>0 else -1))); p=q+dirv; pin.add([i],1,'REPLACE')
    elif e: p=Vector((x*.972+.010*noise.noise((x*2.3,7,0)),0,top(x)+.0078)); pin.add([i],1,'REPLACE')
    me.shape_keys.key_blocks['Basis'].data[i].co=p; me.vertices[i].co=p; st.data[i].co=(x,y,0)
cu=bpy.data.curves.new('r','CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(40)
for i,p in enumerate(sp.points): x=-2.1+4.2*i/40; p.co=(x,0,top(x),1)
cu.bevel_depth=.006; cu.bevel_resolution=3; r=bpy.data.objects.new('r',cu); s.collection.objects.link(r); bpy.context.view_layer.update(); rm=bpy.data.meshes.new_from_object(r.evaluated_get(bpy.context.evaluated_depsgraph_get())); r2=bpy.data.objects.new('r2',rm); s.collection.objects.link(r2); bpy.data.objects.remove(r); pass
m=o.modifiers.new('cloth','CLOTH'); q=m.settings; q.quality=10; q.mass=.35; q.tension_stiffness=q.compression_stiffness=260; q.shear_stiffness=40; q.bending_stiffness=.25; q.tension_damping=q.compression_damping=15; q.bending_damping=1; q.air_damping=5; q.vertex_group_mass='pin'; q.rest_shape_key=st; m.collision_settings.use_collision=False
w=bpy.data.objects.new('w',None); s.collection.objects.link(w); bpy.context.view_layer.objects.active=w; w.select_set(True); bpy.ops.object.forcefield_toggle(); w.field.type='TURBULENCE'; w.field.strength=2.; w.field.size=.7; w.field.seed=3
END=190; s.frame_end=END; m.point_cache.frame_end=END; w.field.keyframe_insert('strength',frame=70); w.field.strength=0; w.field.keyframe_insert('strength',frame=95); last=None
for f in range(1,END+1):
    s.frame_set(f)
    if f>=END-1:
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); now=[v.co.copy() for v in e.data.vertices]
        if last: print('SIM moving mm',round(max((a-b).length for a,b in zip(now,last))*1000,2),'low',round(min(v.z for v in now),3),'top',round(max(v.z for v in now),3),'secs',round(time.time()-t0))
        last=now
json.dump(dict(nx=NX,ny=NY,width=W,length=L,points=[round(c,4) for v in now for c in v]),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'drape.json'),'w'),separators=(',',':'))
