"""Run python -I -B check.py. Exact integers and rational numbers."""
from itertools import product, combinations
from pathlib import Path
from functools import reduce
import sys, json, hashlib
if not __debug__: raise RuntimeError("Enable assertions")
root = Path(__file__).resolve().parent / "runtime"
for file, expected in json.loads((root/"runtime-blobs.json").read_bytes()).items():
    b = (root/"free_numbers"/file).read_bytes()
    assert hashlib.sha1(b"blob %d\0"%len(b)+b).hexdigest() == expected
sys.path.insert(0,str(root))
import free_numbers as fn
from free_numbers.checkpoint import dumps, loads

V = dict(a=(1,0), b=(0,1), c=(-1,-1))
O = (0,0,0)
def move(z,v):
    x,y,h=z
    a,b=v
    return x+a,y+b,h+x*b-y*a

def run(w,z=O):
    return reduce(move,map(V.get,w),z)

def see(z):
    x,y,h=z
    for _ in range(h%3):
        x,y=-y,x-y
    return x,y

def trace(w):
    return [see(run(w[:i])) for i in range(len(w)+1)]

def tensor(w):
    return reduce(fn.Tensor.then,[fn.block(1,[((i,),v) for i,v in enumerate((1,*V[ch]))]) for ch in w])

def read(t,gaps):
    obs=fn.Observation(t.grade,(fn.Channel(gaps),))
    r=fn.evaluate(fn.Query(fn.read(t,obs),fn.Scope("fixed","same","probe")),fn.Vault())
    assert r.status=="EXACT"
    return r.value

# Four linear functionals of a word tensor, in the order mass, x, y, area.
def contract(t):
    if t.kind=="block" and t.grade==1:
        d=dict(t.data)
        return (*[d.get((i,),0) for i in range(3)],0)
    left,right=map(contract,t.children)
    if t.kind=="sum": return tuple(a+b for a,b in zip(left,right))
    assert t.kind=="concat"
    m,x,y,h=left
    n,u,v,k=right
    return m*n,n*x+m*u,n*y+m*v,n*h+m*k+x*v-y*u

def words(n):
    return map("".join,product("abc",repeat=n))

def main():
    for n in (3,6):
        ts=[tensor(w*n) for w in ("abc","acb")]
        plain=[read(t,(None,)*(3*n-1)) for t in ts]
        assert (plain[0]==plain[1])==(n==6)
        gap=[read(t,(None,None,(1,0,0))+(None,)*(3*n-4)) for t in ts]
        print(n,"laps",[tuple(map(int,v)) for v in plain+gap])
        if n==6:
            inner=[read(t,(None,(1,0,0))+(None,)*15) for t in ts]
            assert gap[0]==gap[1] and inner[0]!=inner[1]
            print("gap 2",[tuple(map(int,v)) for v in inner])
    for w in ("","abc","acb","abc"*2,"abc"*3):
        print(w or "start",run(w),see(run(w)),see(run(w+"a")))
    assert [see(run(w+"a")) for w in ("","abc","acb")]==list(V.values())
    assert trace("abc")==trace("acb")==[(0,0),(1,0),(-1,0),(0,0)]
    for w in ("abc","acb","aabbcc","aabccb"):
        print(w,trace(w),"next to b",[s for s in V if see(run(w+s))==V["b"]])
    assert [s for s in V if see(run("abc"+s))==V["b"]]==["a"]
    assert [s for s in V if see(run("acb"+s))==V["b"]]==["c"]
    for ch in V:
        v=V[ch]
        assert move(move(O,v),tuple(-a for a in v))==O
    good=[w for w in words(4) if see(run(w))==V["b"]]
    assert len(good)==12 and len({tuple(trace(w)) for w in good})>1
    print("D",len(good),good)
    count=0
    for n in range(1,7):
        for w in words(n):
            z=run(w)
            assert contract(tensor(w))==(1,*z)
            assert z[2]==sum(V[i][0]*V[j][1]-V[i][1]*V[j][0] for i,j in combinations(w,2))
            assert run(w[::-1])==(*z[:2],-z[2])
            assert see(run(w,run("abc"*3)))==see(z)
            count+=1
    print("contraction, area, reversal and hidden period",count)
    assert contract(tensor("abc")+tensor("acb"))==(2,0,0,0)
    for n in range(2,7):
        seen={}
        for w in words(n):
            if run(w)[:2] != (0,0): continue
            t=tensor(w)
            k=(run(w)[:2],read(t,(None,)*(n-1)))
            if k in seen and run(seen[k])[2]%3!=run(w)[2]%3:
                pair=(seen[k],w)
                print("same endpoint and compression",pair,k[0],tuple(map(int,k[1])))
                for u in pair:
                    blob,d=dumps((fn.read(tensor(u)),),fn.Vault())
                    roots,_=loads(blob,d)
                    assert contract(roots[0].data[0])==(1,*run(u))
                    print(u,run(u),see(run(u+"a")))
                for i in range(n-1):
                    for p in ((1,0,0),(0,1,0),(0,0,1)):
                        g=(None,)*i+(p,)+(None,)*(n-i-2)
                        vals=[read(tensor(u),g) for u in pair]
                        if vals[0]!=vals[1]:
                            print("gap",i+1,p,[tuple(map(int,a)) for a in vals])
                            return
                raise AssertionError(pair)
            seen[k]=w
    raise AssertionError("expected a closed collision")

if __name__=="__main__": main()
