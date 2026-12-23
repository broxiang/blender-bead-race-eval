"""Check a saved run with an independent time integral. Python 3, no packages."""
from math import sin,cos,hypot,sqrt,ceil,isclose
from pathlib import Path
import json,sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
def read(name):
    return json.loads((root/name).read_text())
def require(ok,label):
    if not ok: raise ValueError(label)
g=9.81
theta=3.65
a=.9/(1-cos(theta))
X=a*(theta-sin(theta))
length=hypot(X,.9)
def duration(v):
    # ds = 2 a sin(t/2) dt. Midpoint quadrature in angle, no segments.
    n=100000
    def integrand(t):
        z=sin(t/2)
        return 2*a*z/sqrt(v*v+4*g*a*z*z)
    return theta/n*sum(integrand(theta*(i+.5)/n) for i in range(n))
data=read('results.json')
require([r['initial_m_s'] for r in data]==[0,4],'conditions')
for row in data:
    v=row['initial_m_s']
    straight=(sqrt(v*v+2*g*.9)-v)*length/(g*.9)
    curve=duration(v)
    require(abs(straight-row['straight_s'])<1e-6 and abs(curve-row['cycloid_s'])<1e-6,'arrival')
    require(row['winner']==('straight' if straight<curve else 'cycloid'),'winner')
    e=row['midpoint_error_px']
    require(e['physics']<1 and e['linear']>1,'control')
    print(v,'m/s, straight minus cycloid (ms)',round((straight-curve)*1000,5))
require(ceil(straight*24)==ceil(curve*24),'normal speed')
frames=read('replay.json')
require(len(frames)==6,'sample count')
for i,r in enumerate(frames):
    require(r['frame']==i and isclose(r['seconds'],.443+i/768,abs_tol=1e-10),'clock')
for key,t in [('chord_px',straight),('cycloid_px',curve)]:
    xs=[r[key] for r in frames]
    require(all(0<x<400 for x in xs) and all(x<y for x,y in zip(xs,xs[1:])),'motion')
    first=next(i for i,x in enumerate(xs) if x>=200)
    require(first==ceil((t-.443)*768),'finish order')
    print(key,'first crossing frame',first)
print('PASS')
