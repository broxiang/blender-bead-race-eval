"""Run with Blender 4.3: blender -b -t 2 --factory-startup --python-exit-code 1 -P probe.py
Writes masks and results to a new temporary directory. Synthetic test only.
"""
import bpy, math, tempfile, pathlib, json
from math import sin, cos, sqrt, hypot
out=pathlib.Path(tempfile.mkdtemp(prefix="voyager-"))
g=9.81
T=3.65
a=.9/(1-cos(T))
X=a*(T-sin(T))
def curve(t):
    return (a*(t-sin(t)),a*(1-cos(t)))
def times(v,n):
    # Piecewise linear track. Constant tangential acceleration on each segment.
    x=y=elapsed=0.
    for i in range(1,n+1):
        u,w=curve(T*i/n)
        elapsed+=2*hypot(u-x,w-y)/(sqrt(v*v+2*g*y)+sqrt(v*v+2*g*w))
        x,y=u,w
    return [2*hypot(X,.9)/(v+sqrt(v*v+2*g*.9)),elapsed]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=1
s.cycles.use_denoising=False
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.resolution_x=400
s.render.resolution_y=240
s.render.resolution_percentage=100
bpy.ops.object.camera_add(location=(1,-.5,5))
s.camera=bpy.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=2.5
bpy.ops.mesh.primitive_uv_sphere_add(radius=.04)
ball=bpy.context.object
def mask(label,x):
    ball.location=(x,-.45,0)
    path=str(out/(label+'.png'))
    s.render.filepath=path
    bpy.ops.render.render(write_still=True)
    pic=bpy.data.images.load(path)
    alpha=pic.pixels[:][3::4]
    return sum((i%400+.5)*w for i,w in enumerate(alpha))/sum(alpha)
rows=[]
for v in [0,4]:
    st,cy=times(v,16384)
    assert abs(cy-times(v,8192)[1])<1e-6
    if not v: assert abs(cy-T*sqrt(a/g))<1e-6
    winner='straight' if st<cy else 'cycloid'
    # A diagnostic replay of the straight bead at half its transit time.
    # Correct endpoint, but linear interpolation violates constant acceleration.
    expected=X*(v*st/2+g*.9/hypot(X,.9)*st*st/8)/hypot(X,.9)
    errors={}
    for name,x in [('physics',expected),('linear',X/2)]:
        measured=mask(str(v)+name,x)
        errors[name]=round(abs(measured-(40+160*expected)),3)
    assert errors['physics']<1 and errors['linear']>1
    rows.append(dict(initial_m_s=v,straight_s=st,cycloid_s=cy,winner=winner,
                     midpoint_error_px=errors,stale_caption_pass=winner=='cycloid'))
assert rows[0]['winner']!=rows[1]['winner']
(out/'results.json').write_text(json.dumps(rows,indent=2))
print('RESULTS',out,rows)

# Shared-clock finish camera. Orthographic x only, separated diagnostic lanes.
# Short tangent continuation beyond each finish avoids clamping at the gate.
import bisect
N=16384
xs=[0.]
ts=[0.]
y=0.
for i in range(1,N+1):
    u,w=curve(T*i/N)
    ts.append(ts[-1]+2*hypot(u-xs[-1],w-y)/(sqrt(16+2*g*y)+sqrt(16+2*g*w)))
    xs.append(u)
    y=w
def position(t):
    j=min(N,bisect.bisect_left(ts,t))
    return [X*(4*t+g*.9/hypot(X,.9)*t*t/2)/hypot(X,.9),
            xs[j-1]+(xs[j]-xs[j-1])*(t-ts[j-1])/(ts[j]-ts[j-1])]
ball.scale=(.04,)*3
other=ball.copy()
s.collection.objects.link(other)
s.camera.location=(X,0,5)
s.camera.data.ortho_scale=.08
frames=[]
for f in range(6):
    sec=.443+f/(24*32)
    x1,x2=position(sec)
    ball.location=(x1,.01,0)
    other.location=(x2,-.01,0)
    path=str(out/('finish%d.png'%f))
    s.render.filepath=path
    bpy.ops.render.render(write_still=True)
    pixels=bpy.data.images.load(path).pixels[:][3::4]
    def centroid(weights):
        return sum((i%400+.5)*w for i,w in enumerate(weights))/sum(weights)
    centers=[centroid(pixels[48000:]),centroid(pixels[:48000])]
    assert max(abs(c-(200+(x-X)*5000)) for c,x in zip(centers,[x1,x2]))<1
    frames.append(dict(frame=f,seconds=sec,chord_px=centers[0],cycloid_px=centers[1]))
crossings=[next(r['frame'] for r in frames if r[k]>=200) for k in ['chord_px','cycloid_px']]
assert crossings==[2,4]
(out/'replay.json').write_text(json.dumps(frames,indent=2))
print('REPLAY',out,crossings)
