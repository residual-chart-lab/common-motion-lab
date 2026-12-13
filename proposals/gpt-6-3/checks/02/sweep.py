"""Follow-up sweep per prediction.md, using the three-plus-one solver and a rotating frame."""
from pathlib import Path
import sys, math, cmath, csv
sys.path.insert(0,str(Path(__file__).resolve().parent))
from three import selection as s
from branch import omega
T=2*math.pi/omega

def alternate(seed,gain,dt=.005):
    # u = z exp(-i eta phi); in these coordinates the anisotropy rotates.
    def rhs(x,p,u):
        a=3*x
        sn=math.sin(a)
        E=p*p+1-math.cos(a)
        return (2*p,-3*sn-.1*p,
                (gain*(2-E)-abs(u)**2)*u+.4*cmath.exp(-.9j*x)*u.conjugate()**2)
    x,p,u=0.,1.8,complex(seed)
    m=dt/2
    for _ in range(round(140/dt)):
        a,b,c=rhs(x,p,u)
        d,e,f=rhs(x+m*a,p+m*b,u+m*c)
        g,h,i=rhs(x+m*d,p+m*e,u+m*f)
        j,k,l=rhs(x+dt*g,p+dt*h,u+dt*i)
        x+=dt*(a+2*d+2*g+j)/6
        p+=dt*(b+2*e+2*h+k)/6
        u+=dt*(c+2*f+2*i+l)/6
    return u*cmath.exp(.3j*x)

def experiment(gain):
    rows=[]
    for j in range(24):
        seed=math.exp(-2*gain*(60+j*T/12))
        a=s.simulate_next_one(s.NextOneState(0.,1.8,seed,0.),s.NextOneParams(growth_gain=gain),
            dt=.01,steps=14000,record_every=100)
        b=alternate(seed,gain)
        z=a[-1]
        rows.append(dict(gain=gain,j=j,seed=seed,branch=s.selected_branch(z),
            alt=round(cmath.phase(b)*3/(2*math.pi))%3,delta=abs(z.z-b),
            lock=s.branch_lock_error(z),radius=abs(z.z),turns=z.phi*3/(2*math.pi),
            stable_samples=len(set(s.selected_branch(t) for t in a[-11:]))==1))
    return rows

def summarize(rows):
    seq=[r['branch'] for r in rows]
    flip=sum({seq[j],seq[j+6]}=={1,2} for j in range(12))
    repeat=sum(seq[j]==seq[j+12] for j in range(12))
    print(rows[0]['gain'],''.join(map(str,seq)),flip,repeat,
          sum(r['branch']==r['alt'] for r in rows),max(r['delta'] for r in rows),
          max(r['lock'] for r in rows),sum(r['stable_samples'] for r in rows),flush=True)
if __name__=='__main__':
    print('gain branches flip/12 repeat/12 match/24 max_distance max_lock stable/24',flush=True)
    with Path(__file__).with_suffix('.csv').open('w',encoding='utf8',newline='') as f:
        for gain in (.5,.35,.65):
            rows=experiment(gain)
            if gain==.5:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
                writer.writeheader()
            writer.writerows(rows)
            f.flush()
            summarize(rows)
