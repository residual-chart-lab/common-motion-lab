"""Second receiver. No retained z at handoff. Same growth-rate signal and initial seed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from experiment import *

def reconstruct(seed,dt,observed,growth,mode):
    """Offline replay. Each adjacent sample pair defines a constant transport speed."""
    z=complex(seed)
    for left,right,angle in increments(observed,mode):
        transport=1j*P.transport*angle/(3*((right-left)*.05))
        def derivative(x,k):
            return (growth[k]+transport-P.saturation*abs(x)**2)*x+P.anisotropy*x.conjugate()**2
        for j in range(round(left*.05/dt),round(right*.05/dt)):
            k=2*j
            a=derivative(z,k)
            b=derivative(z+a*dt/2,k+1)
            c=derivative(z+b*dt/2,k+1)
            d=derivative(z+c*dt,k+2)
            z+=dt*(a+2*b+2*c+d)/6
    return z

def experiment(seed,dt,positions):
    a,digest=source(seed,dt/2)
    last=a[-1]
    replay=continuation(last,dt)
    growth=[s.growth_rate(z,P) for z in a]
    tape=display(a[::round(.1/dt)])
    def receive(ids,mode):
        z=reconstruct(seed,dt,subset(tape,ids),growth,mode)
        return replay(z)[0],math.degrees(cmath.phase(z/last.z)),abs(z/last.z)-1
    full,err0,amp=receive(FULL,'short')
    ref=replay(last.z)[0]
    result=[]
    for i in positions:
        ids=gap(i)
        short,err,amp=receive(ids,'short')
        forward,e2,a2=receive(ids,'forward')
        result.append(dict(seed=seed,dt=dt,start=i/20,stop=(i+8)/20,
                           trace=digest,baseline=ref,full=full,branch=short,forward=forward,
                           full_deg=err0,short_deg=err,forward_deg=e2,
                           short_radius_ratio_minus_one=amp,forward_radius_ratio_minus_one=a2))
    print(seed,dt,len(result),'ref',ref,'full',full,'switch',
          sum(r['branch']!=ref for r in result),'forward',sum(r['forward']!=ref for r in result),
          'max forward error in deg',max(abs(r['forward_deg']) for r in result),flush=True)
    return result

if __name__=='__main__':
    rows=[]
    for dt,positions in ((.0025,range(93)),(.00125,[0,1,7,11,15,24,44,48,67,92])):
        for seed in (.0001,1e-7):
            rows.extend(experiment(seed,dt,positions))
    write('replay.csv',rows)
