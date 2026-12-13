"""Unmodified 3+1 reduced selection model. No external data or dependencies."""
from pathlib import Path
import sys, math, csv, hashlib, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from three import selection as s
from math import pi, exp, sqrt, atan2
if not __debug__: raise RuntimeError("use assertions")
base=Path(__file__).resolve().parent
p=s.NextOneParams()
alpha=p.damping/(2*p.relative_inertia)
omega=sqrt(9*p.kappa/p.relative_inertia-alpha**2)
rate=p.growth_gain*p.branch_critical_energy
step=pi/omega
ratio=exp(-rate*step)
def case(seed,dt=.01,eta=.3,ell=1.8,end=120):
    param=s.NextOneParams(transport=eta)
    start=s.NextOneState(0.,ell,seed,0.)
    states=s.simulate_next_one(start,param,dt=dt,steps=round(end/dt))
    rotor=hashlib.sha256()
    event=first=None
    for i,z in enumerate(states):
        rotor.update(f"{z.phi.hex()} {z.ell.hex()}\n".encode())
        if first is None and abs(z.z)>=.1:
            first=i*dt
            event=atan2(-z.z_im,-z.z_re)
    z=states[-1]
    branch=s.selected_branch(z)
    assert s.rotor_energy(z,param)<.001
    assert all(s.selected_branch(v)==branch for v in states[-round(10/dt):])
    assert not seed or (abs(z.z)>1 and s.branch_lock_error(z)<.003)
    return dict(seed=seed,dt=dt,eta=eta,ell=ell,turns=3*z.phi/(2*pi),
        rotor_hash=rotor.hexdigest(),hit=first,angle_from_pi_at_hit=event,
        branch=branch,lock_error=s.branch_lock_error(z),radius=abs(z.z))
def main():
    rows=[]
    def run(group,*a,**kw):
        r=case(*a,**kw)
        rows.append(dict(group=group,**r))
        return r
    for dt in (.02,.01,.005):
        a=[run('pair',seed,dt) for seed in (1e-4,1e-7)]
        assert a[0]['rotor_hash']==a[1]['rotor_hash']
        assert [v['branch'] for v in a]==[1,2]
    for ell in (1.79,1.81,-1.8):
        for seed in (1e-4,1e-7):
            run('momentum',seed,ell=ell)
    for eta in (0.,.29,.31,1.):
        for seed in (1e-4,1e-7):
            run('transport',seed,eta=eta)
    run('zero',0.)
    for k in range(2,21):
        run('decades',10.**-k)
    for eta in (.3,.29,.31):
        for dt in ((.01,.005) if eta==.3 else (.01,)):
            for j in range(13):
                run('half',1e-12*ratio**j,dt,eta)
    with (base/'branch.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('alpha, omega, half-period, seed multiplier',alpha,omega,step,ratio)
    for group in ('pair','momentum','transport','zero','decades','half'):
        g=[r for r in rows if r['group']==group]
        for eta,dt in sorted(set((r['eta'],r['dt']) for r in g)):
            a=[r for r in g if (r['eta'],r['dt'])==(eta,dt)]
            print(group,eta,dt,''.join(str(r['branch']) for r in a),
                  [round(r['hit'],4) for r in a if r['hit']])
if __name__=='__main__':main()
