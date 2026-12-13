"""Only circular observations enter the storage policies. Always keep both endpoints."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from experiment import *

def compress(obs):
    # At integer i use only the record through i. Retain i-1 if a boundary would be crossed.
    kept=[0]
    angle=0.
    for i in range(1,len(obs)):
        v=cmath.phase(obs[i][1]*obs[i-1][1].conjugate())
        if abs(angle+v)>=math.pi:
            kept.append(i-1)
            angle=0.
        angle+=v
    return tuple(kept+[len(obs)-1])

def oracle(a):
    # Offline audit only. For the increasing path all alias errors have one sign.
    # The count DP enumerates the number of admissible subsequences by size.
    counts=[[0]*102 for _ in a]
    counts[0][1]=1
    for j in range(1,len(a)):
        for i in range(j):
            delta=3*(a[j].phi-a[i].phi)
            assert delta>0
            if delta<math.pi:
                for k in range(1,i+2):
                    counts[j][k+1]+=counts[i][k]
    return counts[-1]

def uniform(n):
    return tuple(round(i*100/(n-1)) for i in range(n))
def main():
    results=[]
    for seed in (1e-4,1e-7):
        for dt in (.0025,.005,.00125):
            trajectory,_=source(seed,dt)
            a=trajectory[::round(.05/dt)]
            obs=display(a)
            counts=oracle(a)
            min_n=next(i for i,c in enumerate(counts) if c)
            kept=compress(obs)
            assert len(kept)==min_n
            bound=3*math.sqrt(2*(.5*1.8**2/P.relative_inertia)/P.relative_inertia)
            assert bound*.25<math.pi and bound*.30>math.pi
            end=a[-1]
            run=continuation(end,dt)
            u=end.z*cmath.exp(-1j*P.transport*end.phi)
            def entry(kind,ids):
                n,z=recover(u,subset(obs,ids))
                branch,err=run(z)
                results.append(dict(seed=seed,dt=dt,policy=kind,count=len(ids),
                  sample_ids=' '.join(map(str,ids)),read_index=n,branch=branch,
                  max_true_span=max(3*(a[j].phi-a[i].phi) for i,j in zip(ids,ids[1:]))))
            entry('original',FULL)
            entry('stream',kept)
            entry('even',uniform(min_n))
            entry('speed_bound',uniform(21))
            entry('endpoints',(0,100))
            entry('dense_gap',gap(11))
            if dt==.0025:
                print('seed',seed,'minimum points',min_n,'indices',kept,'valid minimal sequences',counts[min_n],
                      'of',math.comb(99,min_n-2))
                print('read index and branch',[(r['policy'],r['read_index'],r['branch']) for r in results[-6:]])
                write('count.csv',[dict(points=k,passing=counts[k],total=math.comb(99,k-2)) for k in range(2,102)])
    write('budget.csv',results)
if __name__=='__main__': main()
