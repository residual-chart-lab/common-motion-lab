"""One fixed probe per gap. Use native Core response, then decode without the expression."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
from functools import reduce
import hashlib,sys,json,random
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'runtime'))
import free_numbers as fn
from free_numbers.algebra import qmul as mul
from free_numbers.checkpoint import dumps,loads
if not __debug__: raise RuntimeError('use assertions')
for file,h in json.loads((root/'runtime/runtime-blobs.json').read_bytes()).items():
    b=(root/'runtime/free_numbers'/file).read_bytes()
    assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==h

I=fn.BASIS[1]
V=dict(a=(1,0),b=(0,1),c=(-1,-1))
def inv(q):
    a,b,c,d=q
    n=sum(x*x for x in q)
    return tuple(Q(x)/n for x in (a,-b,-c,-d))

def encode(path):
    return reduce(fn.Tensor.then,[fn.block(1,[((0,),1),((1,),x),((2,),y)]) for x,y in path])

def read(t,g):
    obs=fn.Observation(t.grade,(fn.Channel(g),))
    result=fn.evaluate(fn.Query(fn.read(t,obs),fn.Scope('fixed','same','probe')),fn.Vault())
    assert result.status=='EXACT'
    return result.value

def measure(path):
    t=encode(path)
    data,h=dumps((fn.read(t),),fn.Vault())
    roots,_=loads(data,h)
    t=roots[0].data[0]
    return [read(t,tuple(I[1:] if j==k else None for j in range(1,t.grade)))
            for k in range(t.grade)]

def decode(data):
    C=data[0]
    left=inv(C)
    prefix=fn.ONE
    ans=[]
    for F in data[1:]+[mul(I,C)]:
        s,a,b,c=mul(mul(prefix,mul(left,F)),inv(prefix))
        assert s==0 and 1+a>0
        v=(b/(1+a),c/(1+a))
        ans.append(v)
        prefix=mul((0,1,*v),prefix)
    assert prefix==C
    return ans

def area(path):
    x=y=h=0
    for a,b in path:
        h+=x*b-y*a
        x+=a
        y+=b
    return h

def main():
    rng=random.Random(613)
    n=0
    for size in range(1,5):
        for w in product(V.values(),repeat=size):
            assert decode(measure(w))==list(w)
            n+=1
    for _ in range(25):
        w=[tuple(Q(rng.randint(-10,10),rng.randint(1,7)) for i in range(2))
           for j in range(rng.randint(1,7))]+[(0,0)]
        assert decode(measure(w))==w
    print('native exact recoveries',n,'ternary + 25 rational incl. zero')
    for w in ('abc','acb','aabbcc','aabccb','abc'*6,'acb'*6):
        path=list(map(V.get,w))
        data=measure(path)
        result=decode(data)
        assert result==path
        print(w,tuple(map(int,data[0])),int(area(result)))
    # Collision when one predetermined gap is omitted. All other responses coincide.
    for size in range(2,7):
        for k in range(1,size):
            w='a'*size
            u='a'*(k-1)+'bb'+'a'*(size-k-1)
            x,y=[measure(list(map(V.get,v))) for v in (w,u)]
            assert [i for i in range(size) if x[i]!=y[i]]==[k]
    print('all 15 gap omissions from lengths 2 to 6 give collisions')
if __name__=='__main__': main()
