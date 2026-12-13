"""Check stored numerical results and make an offline viewer."""
import csv, json, math
from pathlib import Path
base=Path(__file__).resolve().parent
def load(file):
    with (base/file).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
if not __debug__: raise RuntimeError('use assertions')
ref=load('refine.csv')
sweep=load('sweep.csv')
assert len(sweep)==72
assert {(r['gain'],r['j']) for r in sweep if r['branch']!=r['alt']}=={('0.35','0'),('0.35','12')}
ctrl=load('controls.csv')
assert len(ctrl)==96 and all(r['stable']=='True' and float(r['error'])<.001 for r in ctrl)
rows=[]
for gain in ['0.5','0.35','0.65']:
    g=[r for r in ref if r['dt']=='0.0025' and r['gain']==gain]
    assert [int(r['j']) for r in g]==list(range(24))
    assert all(r['native']==r['rotating'] and float(r['delta'])<1e-10 and float(r['error'])<.001 for r in g)
    seq=''.join(r['native'] for r in g)
    assert all(seq[j]!=seq[j+6] and seq[j]==seq[j+12] for j in range(12))
    rows.append([gain,'0.30','0°',seq])
for eta,angle in [('0.29',0),('0.31',0),('0.29',6),('0.31',-6)]:
    g=[r for r in ctrl if eta==r['eta'] and round(math.degrees(float(r['phase'])))==angle]
    seq=''.join(r['branch'] for r in g)
    assert seq==(rows[0][3] if angle else ('1' if eta=='0.29' else '2')*24)
    rows.append(['0.5',eta,f'{angle:+d}°' if angle else '0°',seq])
html="""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>同じ回転から、どちらの枝へ？</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:4vw;max-width:1150px;background:#fbfaf5;color:#1a3342;font:16px/1.75 system-ui,sans-serif}
h1{font-size:clamp(22px,4vw,36px);margin:0}small{color:#476269}section{overflow:auto;padding:10px 0}table{width:100%;min-width:760px;text-align:center;font:14px/2 monospace;border-spacing:3px}
tr:nth-child(5) td,tr:nth-child(7) td{border-top:12px solid #fbfaf5}
td{background:#ecefe9}td span{display:block;border-radius:3px;color:white;background:#007169}span.b2{background:#87432b}
.hot{outline:3px solid #172432;outline-offset:1px}input{width:100%;accent-color:#007169}article{background:#e6efeb;padding:15px;border-radius:6px}
p{max-width:54em}button{border:1px solid #789;background:white;padding:6px 12px;border-radius:5px;cursor:pointer}
</style>
<small>COMMON MOTION LAB　 /　 02　　3+1 縮約モデル　・　数値実験</small>
<h1>同じ回転から、どちらの枝へ？</h1>
<p>左から右へ、初期残差を小さくすると、成長する時刻が遅れる。各マスは時刻140で読んだ枝番号。緑の1は120度、茶の2は240度の枝。上から三行は成長係数を変え、中二行は輸送係数をずらし、下二行は初期角を補正した。</p>
<section><table id="matrix"></table></section>
<label for="j">起点を選ぶ　 <strong id="info"></strong></label>
<input id="j" type="range" min="0" max="11" value="0">
<article id="status"></article>
<p>枠は左から起点、半周期後、一周期後の成長を狙って選んだ初期値。列 j の振幅は exp[−2g(60+jT/12)]、T ≈ 1.48106。実際の発達時刻は運動に従う。各行を横に比較する。</p>
<small>g は成長係数、η は輸送係数、θ は残差の初期角。刻み幅 0.0025。refine.csv と controls.csv から作成。各行とも回転の初期条件は同一。</small>
<script>
const data=ROWS, table=document.getElementById('matrix'), slider=document.getElementById('j');
let head=table.insertRow(); for(let x of ['g','η','θ',...Array.from({length:24},(_,i)=>i)])head.insertCell().textContent=x;
for(const [g,e,p,s] of data){let r=table.insertRow();for(let x of [g,e,p])r.insertCell().textContent=x;
for(let x of s){const t=document.createElement('span');t.textContent=x;t.className='b'+x;r.insertCell().append(t)}}
function draw(){const j=+slider.value,cols=[j,j+6,j+12];document.querySelectorAll('.hot').forEach(t=>t.className='');
for(let k of cols)for(const r of table.rows)r.cells[k+3].className='hot';
document.getElementById('info').textContent='j = '+cols.join(' , ');
document.getElementById('status').textContent='基準条件の枝　'+cols.map(k=>data[0][3][k]).join(' → ')+'　　初期振幅　'+cols.map(k=>Math.exp(-60-k*2*Math.PI/Math.sqrt(17.9975)/12).toExponential(3)).join(' → ')}
slider.oninput=draw;draw()
</script></html>"""
(base/'view.html').write_text(html.replace('ROWS',json.dumps(rows)),encoding='utf8')
print(rows)
