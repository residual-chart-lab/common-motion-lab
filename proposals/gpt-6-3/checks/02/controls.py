"""Detuning and phase controls on the 24-point baseline follow-up grid."""
import math,sys,csv
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from sweep import s,T
def sample(eta,angle,j):
    rho=math.exp(-(60+j*T/12))
    state=s.NextOneState(0.,1.8,rho*math.cos(angle),rho*math.sin(angle))
    seq=s.simulate_next_one(state,s.NextOneParams(transport=eta),dt=.0025,steps=56000,record_every=400)
    z=seq[-1]
    return dict(eta=eta,phase=angle,j=j,branch=s.selected_branch(z),error=s.branch_lock_error(z),
                turns=z.phi*3/(2*math.pi),stable=len(set(map(s.selected_branch,seq[-11:])))==1)
with (base/'controls.csv').open('w',encoding='utf8',newline='') as f:
    w=None
    for eta,angle in ((.29,0),(.31,0),(.29,math.pi/30),(.31,-math.pi/30)):
        a=[sample(eta,angle,j) for j in range(24)]
        if w is None:
            w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n')
            w.writeheader()
        w.writerows(a)
        seq=[r['branch'] for r in a]
        print(eta,angle,''.join(map(str,seq)),sum({seq[j],seq[j+6]}=={1,2} for j in range(12)),
              sum(seq[j]==seq[j+12] for j in range(12)),sum(r['stable'] for r in a),flush=True)
