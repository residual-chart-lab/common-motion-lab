"""Preserve the first run. Refine the full grid and the disagreements separately."""
import csv, sys, cmath, math
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from sweep import s, alternate
if not __debug__: raise RuntimeError('use assertions')
def pair(r,dt):
    seed,gain=map(float,(r['seed'],r['gain']))
    steps=round(140/dt)
    v=s.simulate_next_one(s.NextOneState(0.,1.8,seed,0.),s.NextOneParams(growth_gain=gain),
                          dt=dt,steps=steps,record_every=steps)[-1]
    u=alternate(seed,gain,dt)
    return dict(gain=gain,j=r['j'],dt=dt,native=s.selected_branch(v),
                rotating=round(cmath.phase(u)*3/(2*math.pi))%3,delta=abs(v.z-u),
                error=s.branch_lock_error(v))
with (base/'sweep.csv').open(encoding='utf8') as f:
    original=list(csv.DictReader(f))
out=[]
for r in original:
    a=pair(r,.0025)
    out.append(a)
    if r['branch']!=r['alt'] or a['native']!=a['rotating'] or a['native']!=int(r['branch']):
        for dt in (.01,.005,.00125,.000625):
            out.append(pair(r,dt))
        print(out[-5:],flush=True)
for gain in (.5,.35,.65):
    rows=[r for r in out if r['gain']==gain and r['dt']==.0025]
    seq=[r['native'] for r in rows]
    print(gain,''.join(map(str,seq)),sum({seq[j],seq[j+6]}=={1,2} for j in range(12)),
          sum(seq[j]==seq[j+12] for j in range(12)),max(r['delta'] for r in rows))
with (base/'refine.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(out)
