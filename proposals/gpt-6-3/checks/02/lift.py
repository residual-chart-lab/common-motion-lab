"""Two reference frames, relative-order crossings, and the existing Free Numbers runtime."""
from pathlib import Path
import sys, math, itertools
sys.path.insert(0,str(Path(__file__).resolve().parent))
from three import geometry as g, dynamics as d
from gaps import measure,decode,area
from math import pi
if not __debug__: raise RuntimeError('use assertions')
vertices=[(0,0),(1,0),(1,1)]
def edges(seq):
    return [(vertices[j%3][0]-vertices[i%3][0],vertices[j%3][1]-vertices[i%3][1])
            for i,j in zip(seq,seq[1:])]
def direct():
    rays=g.transverse_rays()
    for i,j in itertools.product(range(3),repeat=2):
        val=g.oriented_area((0,0,1),rays[i],rays[j])/(math.sqrt(3)/2)
        assert abs(val-((j-i+1)%3-1))<1e-12
    count=0
    for n in range(1,13):
        for signs in itertools.product((1,-1),repeat=n):
            seq=list(itertools.accumulate(signs,initial=0))
            if seq[-1]%3==0:
                assert area(edges(seq))==seq[-1]//3
                count+=1
    print('closed vertex walks',count)
def sample(momentum,dt):
    p=d.DualRotorParams()
    start=d.DualRotorState(0.,0.,momentum,-momentum)
    states=d.simulate_dual_rotor(start,p,dt=dt,steps=round(5/dt))
    regime=d.relative_regime(start,p)
    angles=[d.relative_phase(state) for state in states]
    assert max(abs(3*(b-a)) for a,b in zip(angles,angles[1:])) < pi
    q=[complex(*g.tetrahedral_relative_order(state.theta_plus,state.theta_minus)) for state in states]
    turns=[0]
    phase=0.
    for u,v in zip(q,q[1:]):
        z=u.conjugate()*v
        phase+=math.atan2(z.imag,z.real)
        if phase>=2*pi*(turns[-1]+1)/3:
            turns.append(turns[-1]+1)
        elif phase<=2*pi*(turns[-1]-1)/3:
            turns.append(turns[-1]-1)
    assert abs(phase-3*(angles[-1]-angles[0]))<1e-10
    assert abs(phase/(2*pi)-3*d.relative_winding(states))<1e-10
    # These constant-energy cases either stay inside the first vertex threshold
    # or traverse vertices monotonically. Retain the completed turns only.
    seq=turns[:1+3*((len(turns)-1)//3)]
    path=edges(seq)
    back=decode(measure(path)) if path else []
    assert back==path
    h=area(back)
    assert h==seq[-1]//3
    print(momentum,dt,regime,'q turns',round(phase/(2*pi),7),'complete',h,
          'label',h%3,'total L',d.total_momentum(start))
    return h
if __name__=='__main__':
    direct()
    for m in (1.,1.8,-1.8):
        h=sample(m,.01)
        assert sample(m,.005)==h
        assert (h==0)==(abs(m)==1)
    for n in (-1,0,1,3):
        q=g.tetrahedral_relative_order(n*2*pi/3,0)
        assert math.dist(q,(1,0))<1e-12
    print('endpoint ambiguity checked for turns -1,0,1,3')
