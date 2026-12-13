"""Read saved results only, validate both receivers and every policy comparison."""
from pathlib import Path
import csv,math,collections
if not __debug__: raise RuntimeError('Enable assertions')
root=Path(__file__).resolve().parent
def data(name):
    with (root/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
primary=data('primary')
replay=data('replay')
budget=data('budget')
assert (len(primary),len(replay),len(budget))==(558,206,36)
a,b=[data('tape_'+name) for name in ('1e-07','0.0001')]
assert len(a)==len(b)==101 and all(x['real']==y['real'] and x['imag']==y['imag'] for x,y in zip(a,b))
for seed in ('0.0001','1e-07'):
    truth='1' if seed=='0.0001' else '2'
    for dt in ('0.005','0.0025','0.00125'):
        r=[z for z in primary if z['seed']==seed and z['dt']==dt]
        assert len({x['trace'] for x in r})==1
        assert len(set(x['start'] for x in r))==len(r)==93
        assert sum(x['read_index']!='5' for x in r)==22
        for x in r:
            assert x['uninterrupted']==x['full']==x['ignored']==x['mid']==x['smooth']==x['forward']==truth
            assert x['smooth_index']=='5'
            assert x['branch']==('1' if x['read_index']=='4' else truth)
            assert x['outside']==x['branch']
            assert abs(float(x['shift_deg'])-36*(int(x['read_index'])-5))<1e-9
        for x in replay:
            if x['seed']==seed and x['dt']==dt:
                y=next(z for z in r if z['start']==x['start'])
                assert x['branch']==y['branch'] and x['baseline']==x['full']==x['forward']==truth
        plans={p['policy']:p for p in budget if p['seed']==seed and p['dt']==dt}
        assert plans['stream']['branch']==plans['speed_bound']['branch']==truth
        assert plans['stream']['count']==plans['even']['count']=='12'
        assert plans['even']['branch']=='0'
counts=data('count')
assert all(int(r['passing'])==0 for r in counts if int(r['points'])<12)
assert counts[10]==dict(points='12',passing='1328',total='15579278510796')
print('Passed. 558 primary, 206 replay and 36 budget rows. Counts refer to correlated controls.')
