"""Build a local, offline view from the measured outcomes."""
import csv,json,cmath,math
from pathlib import Path
base=Path(__file__).resolve().parent
def load(n):
    with (base/n).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
tape=load('tape_1e-07.csv')
q=[complex(float(r['real']),float(r['imag'])) for r in tape]
phase=[0.]
for u,v in zip(q,q[1:]):
    phase.append(phase[-1]+cmath.phase(v*u.conjugate())/math.tau)
data=[]
for seed in ('1e-07','0.0001'):
    pri=[r for r in load('primary.csv') if r['dt']=='0.0025' and r['seed']==seed]
    plans=[r for r in load('budget.csv') if r['dt']=='0.0025' and r['seed']==seed]
    choices={int(p['read_index']):int(p['branch']) for p in plans}
    for r in pri:
        assert int(r['branch'])==choices[int(r['read_index'])]
    assert len(pri)==93 and len(plans)==6
    data.append(choices)
ids={r['policy']:list(map(int,r['sample_ids'].split())) for r in plans}
page="""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>12点で戻る道</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:3vw;max-width:970px;background:#f7f6f0;color:#19394a;font:16px/1.65 system-ui,sans-serif}h1{font-size:clamp(23px,4vw,38px);margin:.1em 0}small{color:#475e65}article{background:white;padding:16px;border-radius:9px}svg{width:100%;display:block}button,select{border:1px solid #819296;background:#fff;border-radius:7px;color:inherit;font:inherit;padding:.25em .65em;margin:.15em;cursor:pointer}button[aria-pressed=true]{background:#19394a;color:white}input{width:100%;accent-color:#19394a}b{color:#027568}em{color:#ac4520;font-style:normal}#score{font-size:1.16em;font-weight:bold}fieldset{border:none;padding:0;margin:.6em 0}p{margin:.65em 0}text{font:15px system-ui,sans-serif;fill:#455a63}
</style>
<small>COMMON MOTION LAB　／　03　　記録と再開</small>
<h1>94点で見失う一周を、12点で拾う</h1>
<p>時刻0から5までの同じ回転を、どこで記録するか。点のあいだは円周上の短い方を進んだと読んで、時刻5から再開する。</p>
<fieldset id="tabs"><button value="gap">7点抜く</button><button value="stream">12点・運動に合わせる</button><button value="even">12点・ほぼ等間隔</button><button value="speed_bound">21点・等間隔</button><button value="original">全101点</button></fieldset>
<article>
<div id="score"></div>
<svg viewBox="0 0 780 311" id="graph" role="img" aria-label="時刻ごとの回転数と復元値"></svg>
<small><b>緑の線　元の回転</b>　<em>橙の破線　記録から復元</em>　黒点は記録位置。横軸は模型の時刻、縦軸は累積回転数。</small>
<div id="gap">
<label for="cut" id="label"></label><input type="range" min="0" max="92" value="11" id="cut">
<label>一点戻す位置 <select id="back"><option value="0">なし</option><option value="1">左端寄り</option><option value="4">中央</option><option value="7">右端寄り</option></select></label>
</div>
</article>
<p>初期残差 <select id="seed"><option value="0">10⁻⁷</option><option value="1">10⁻⁴</option></select>　<span id="out"></span></p>
<p id="comment"></p>
<small>時刻120の枝は3+1縮約モデルの実測表から表示。回転の巻き数指数は終点で最も近い整数。両端と共回転座標を別途保持する方式。初期残差の変更は別の対照試験になる。</small>
<script>
const [p,policies,results]=DATA;
const el=id=>document.getElementById(id);
let mode='gap';
function draw(){
 const k=+el('cut').value,back=+el('back').value;
 const ids=mode==='gap'?policies.original.filter(i=>i<=k||i>=k+8||i===k+back):policies[mode];
 let y=0,rec=[0];
 for(let j=1;j<ids.length;j++){let d=p[ids[j]]-p[ids[j-1]];y+=d-Math.round(d);rec.push(y)}
 const x=i=>51+7*i,h=v=>269-45*v;
 let s='';
 for(let j=0;j<=5;j++) s+='<path stroke="#e4e8e7" d="M51 '+h(j)+'H751"/><text x="23" y="'+(h(j)+5)+'">'+j+'</text><text x="'+(x(j*20)-4)+'" y="298">'+j+'</text>';
 if(mode==='gap')s+='<rect fill="#f5dabb" fill-opacity=".6" x="'+x(k)+'" y="26" width="56" height="246"/>';
 const line=(is,vs)=>is.map((i,j)=>x(i)+','+h(vs[j])).join(' ');
 s+='<polyline fill="none" stroke="#027568" stroke-width="4" points="'+line(policies.original,p)+'"/><polyline fill="none" stroke="#c95521" stroke-width="2.5" stroke-dasharray="6 4" points="'+line(ids,rec)+'"/>';
 for(const i of ids)s+='<circle fill="#172d3b" cx="'+x(i)+'" cy="'+h(p[i])+'" r="2.9"/>';
 el('graph').innerHTML=s;
 const row=results[+el('seed').value],num=Math.round(y),br=row[num];
 el('score').textContent=ids.length+'点を保存　 復元 '+y.toFixed(3)+' 周　 元の回転 '+p[100].toFixed(3)+' 周';
 el('gap').hidden=mode!=='gap';
 el('label').textContent='記録を間引く区間　'+(k/20).toFixed(2)+' 〜 '+((k+8)/20).toFixed(2)+'　 元の進み '+((p[k+8]-p[k])*360).toFixed(1)+'°';
 el('out').textContent='継続時の枝 '+row[5]+'　→　再開時の枝 '+br;
 el('comment').textContent=num===5?'途中の回転を正しく復元した。':br===row[5]?'巻き数は変わったが、枝は変わらなかった。':'巻き数の読み違いが、再開後に選ばれる枝まで届いた。';
 for(const t of el('tabs').children)t.setAttribute('aria-pressed',String(t.value===mode));
}
for(const t of el('tabs').children)t.onclick=()=>{mode=t.value;draw()};
for(const name of ['cut','back','seed'])el(name).oninput=draw;
draw()
</script></html>"""
(base/'view.html').write_text(page.replace('DATA',json.dumps([phase,ids,data])),encoding='utf8')
