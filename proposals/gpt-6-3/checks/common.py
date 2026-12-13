"""Six physical steps, ten schedules. Run with python -I -B checks/common.py."""
import itertools as it
import sys
from collections import Counter
from pathlib import Path
from math import pi
sys.path.insert(0,str(Path(__file__).resolve().parent/'02'))
from gaps import measure, decode, area
from lift import edges
from three.selection import selected_branch, NextOneState, cmath_exp
if not __debug__:
    raise RuntimeError("Enable assertions")

RAYS=((1,0),(0,1),(-1,-1))
START=(0,0,0,0)
def delta(k):
    return (k+1)%3-1

def act(z, op):
    q,h,x,y=z
    if op in ('+', '-'):
        q=(q+(1 if op=='+' else -1))%3
    elif op=='M':
        h+=delta(q-h)
    elif op=='P':
        dx,dy=RAYS[((h+1)//3)%3]
        x+=dx
        y+=dy
    else:
        raise ValueError(op)
    return q,h,x,y

def see(z):
    return z[0],z[2],z[3]

def run(word,z=START):
    for op in word:
        z=act(z,op)
    return z

def route(cuts):
    z=START
    states=[z]
    for i in range(1,7):
        z=act(z,'+')
        if i in cuts:
            z=act(z,'M')
        states.append(z)
    return states

def main():
    cases=[]
    for u,v in it.combinations(range(1,6),2):
        marks=(u,v,6)
        states=route(marks)
        intervals=(u,v-u,6-v)
        z=states[-1]
        h=z[1]
        assert h==sum(map(delta,intervals))
        assert [see(s) for s in states]==[(i%3,0,0) for i in range(7)]
        path=edges([0,*marks])
        back=decode(measure(path))
        assert back==path and 3*area(back)==h
        # Cross-check nearest direction only. No dynamics is integrated here.
        direction=cmath_exp(2*pi*h/9)
        index=selected_branch(NextOneState(0,0,direction.real,direction.imag))
        after=see(act(z,'P'))[1:]
        assert RAYS[index]==after
        cases.append((marks,tuple(states),index))
        print(''.join(map(str,marks)),intervals,h,'abc'[index])
    assert len({s for _,s,_ in cases})==10
    assert Counter(i for _,_,i in cases)=={0:6,1:3,2:1}
    assert {m for m,_,i in cases if i==1}=={(1,2,6),(1,5,6),(4,5,6)}
    a,b=route((1,2,6))[-1],route((2,4,6))[-1]
    assert a!=b and see(a)==see(b)
    assert see(act(a,'P'))!=see(act(b,'P'))
    full=run('+M'*6)
    assert (full[1],b[1])==(6,-3)
    assert see(run('P',full))==see(run('P',b))
    assert area(decode(measure(edges(range(7)))))==2
    loop='+M'*3
    assert see(run(loop))==see(START) and run(loop)!=START
    assert see(run(loop+'P'))!=see(run('P'))
    assert [run(loop*k)[1] for k in range(4)]==[0,3,6,9]
    # Pairwise suffix separation of all 27 control residues at fixed pointer.
    probes=['','P','MP','+MP','++MP']
    labels=set()
    for q,h in it.product(range(3),range(9)):
        z=(q,h,0,0)
        labels.add(tuple(see(run(w,z)) for w in probes))
        for op in '+-MP':
            q1,h1,x1,y1=act(z,op)
            assert act((q,h+9,0,0),op)==(q1,h1+9,x1,y1)
    assert len(labels)==27
    # Removing the mark or the dependence of P on h yields one outcome.
    assert {see(act((s[-1][0],0,*s[-1][2:]),'P')) for _,s,_ in cases}=={(0,1,0)}
    assert {see(s[-1]) for _,s,_ in cases}=={(0,0,0)}
    print('A-D OK. 10 distinct paths. 27 control classes per pointer.')
if __name__=='__main__':
    main()
