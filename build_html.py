# -*- coding: utf-8 -*-
"""Gera um dashboard HTML interativo (preview do BI) a partir dos CSVs tratados."""
import pandas as pd, json, os

BASE = r"C:\Users\Gestor Estoque\BI_Brasileirao"
DADOS = os.path.join(BASE, "dados")

fato = pd.read_csv(os.path.join(DADOS, "fato_jogos.csv"), encoding="utf-8-sig")
times = pd.read_csv(os.path.join(DADOS, "dim_times.csv"), encoding="utf-8-sig")

nome = dict(zip(times["IdTime"], times["Time"]))
uf = dict(zip(times["IdTime"], times["Estado"]))

times_list = [[r["Time"], r["Estado"]] for _, r in times.iterrows()]
idx = {r["Time"]: i for i, r in times.iterrows()}
rev_idx = {i: r["Time"] for i, r in times.iterrows()}

res_map = {"Vitória Mandante": 0, "Empate": 1, "Vitória Visitante": 2}
rows = []
for _, r in fato.iterrows():
    im, iv = int(r["IdMandante"]), int(r["IdVisitante"])
    # linha perspectiva mandante
    res_m = 0 if r["GolsMandante"] > r["GolsVisitante"] else (1 if r["GolsMandante"] == r["GolsVisitante"] else 2)
    rows.append([int(r["IdJogo"]), r["Data"], int(r["Rodada"]), int(r["Temporada"]),
                 idx[nome[im]], idx[nome[iv]], 0, int(r["GolsMandante"]), int(r["GolsVisitante"]), res_m])
    res_v = 0 if r["GolsVisitante"] > r["GolsMandante"] else (1 if r["GolsVisitante"] == r["GolsMandante"] else 2)
    rows.append([int(r["IdJogo"]), r["Data"], int(r["Rodada"]), int(r["Temporada"]),
                 idx[nome[iv]], idx[nome[im]], 1, int(r["GolsVisitante"]), int(r["GolsMandante"]), res_v])

payload = {
    "teams": times_list,
    "rows": rows,
    "anos": sorted(fato["Temporada"].unique().tolist()),
    "estados": sorted(times["Estado"].unique().tolist()),
}

html = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>BI Interativo - Brasileirao Serie A</title>
<style>
  :root{
    --verde:#0B3D2E; --verde2:#12805C; --dourado:#E8B04B;
    --grafite:#1F2937; --cinza:#E5E7EB; --fundo:#F4F7F5;
    --vermelho:#C0392B; --amarelo:#D68910;
  }
  *{box-sizing:border-box; margin:0; padding:0; font-family:'Segoe UI',Arial,sans-serif;}
  body{background:var(--fundo); color:var(--grafite); padding:18px;}
  header{background:linear-gradient(90deg,var(--verde),var(--verde2)); color:#fff;
         padding:18px 22px; border-radius:14px; display:flex; justify-content:space-between;
         align-items:center; flex-wrap:wrap; gap:8px;}
  header h1{font-size:22px; font-weight:600;}
  header .sub{font-size:12px; opacity:.85;}
  .filtros{display:flex; gap:12px; flex-wrap:wrap; align-items:end;
           background:#fff; padding:14px 16px; border-radius:12px; margin:14px 0;
           box-shadow:0 1px 3px rgba(0,0,0,.07);}
  .filtros label{display:flex; flex-direction:column; font-size:11px; font-weight:600;
                 color:#4B5563; gap:4px; text-transform:uppercase; letter-spacing:.4px;}
  .filtros select{padding:8px 10px; border:1px solid #CBD5E1; border-radius:8px;
                  font-size:13px; min-width:150px; background:#fff; cursor:pointer;}
  .btn{padding:8px 16px; border:none; border-radius:8px; background:var(--verde);
       color:#fff; font-size:13px; font-weight:600; cursor:pointer;}
  .btn:hover{background:var(--verde2);}
  .kpis{display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:14px;}
  .kpi{background:#fff; border-radius:12px; padding:14px 16px; box-shadow:0 1px 3px rgba(0,0,0,.07);
       border-left:4px solid var(--verde2);}
  .kpi .val{font-size:26px; font-weight:700; color:var(--verde);}
  .kpi .lbl{font-size:11px; color:#6B7280; text-transform:uppercase; letter-spacing:.4px; margin-top:2px;}
  .grid{display:grid; grid-template-columns:1fr 1fr; gap:14px;}
  @media(max-width:900px){.grid{grid-template-columns:1fr;}}
  .card{background:#fff; border-radius:12px; padding:14px 16px; box-shadow:0 1px 3px rgba(0,0,0,.07);}
  .card h2{font-size:14px; font-weight:600; color:var(--verde); margin-bottom:2px;}
  .card .hint{font-size:11px; color:#9CA3AF; margin-bottom:10px;}
  .wide{grid-column:1/-1;}
  table{width:100%; border-collapse:collapse; font-size:12px;}
  th{text-align:left; color:#6B7280; font-weight:600; padding:6px 8px; border-bottom:1px solid var(--cinza);}
  td{padding:6px 8px; border-bottom:1px solid #F3F4F6;}
  tr:hover td{background:#F0FDF4;}
  svg{display:block; width:100%;}
  .bar{cursor:pointer;}
  .bar:hover{opacity:.75;}
  .tag{display:inline-block; font-size:11px; padding:2px 8px; border-radius:999px; background:#E8F5EF; color:var(--verde2);}
  footer{text-align:center; font-size:11px; color:#9CA3AF; margin-top:16px;}
</style>
</head>
<body>
<header>
  <div>
    <h1>Desempenho dos Times &mdash; Brasileirão Série A</h1>
    <div class="sub">Painel de BI interativo &middot; 2003 a 2024 &middot; dados públicos (GitHub)</div>
  </div>
  <div class="tag" id="selInfo">Todos os filtros ativos</div>
</header>

<div class="filtros">
  <label>Temporada<select id="fAno"><option value="all">Todas</option></select></label>
  <label>Time<select id="fTime"><option value="all">Todos</option></select></label>
  <label>Estado<select id="fUf"><option value="all">Todos</option></select></label>
  <label>Mando<select id="fMando">
      <option value="all">Casa e Fora</option>
      <option value="0">Casa</option>
      <option value="1">Fora</option>
  </select></label>
  <button class="btn" id="limpar">Limpar filtros</button>
</div>

<div class="kpis">
  <div class="kpi"><div class="val" id="kPartidas">-</div><div class="lbl">Partidas</div></div>
  <div class="kpi"><div class="val" id="kGols">-</div><div class="lbl">Total de gols</div></div>
  <div class="kpi"><div class="val" id="kMedia">-</div><div class="lbl">Média gols/partida</div></div>
  <div class="kpi"><div class="val" id="kAprov">-</div><div class="lbl">Aproveitamento</div></div>
  <div class="kpi"><div class="val" id="kVit">-</div><div class="lbl">% Vitórias</div></div>
</div>

<div class="grid">
  <div class="card"><h2>Aproveitamento por time (%)</h2>
    <div class="hint">Clique numa barra para filtrar todo o painel</div><div id="cBarras"></div></div>

  <div class="card"><h2>Média de gols por temporada</h2>
    <div class="hint">Tendência ofensiva do campeonato</div><div id="cLinha"></div></div>

  <div class="card"><h2>Distribuição de resultados</h2>
    <div class="hint">Vitória / Empate / Derrota (perspectiva do time)</div><div id="cDonut"></div></div>

  <div class="card"><h2>Casa × Fora: maior diferença</h2>
    <div class="hint">Times com maior "gap" de aproveitamento (pontos percentuais)</div><div id="cGap"></div></div>

  <div class="card wide"><h2>Partidas com mais gols</h2>
    <div class="hint">Top 8 considerando os filtros ativos</div><div id="cTabela"></div></div>
</div>

<footer>Fonte: base pública de partidas do Campeonato Brasileiro Série A (2003-2024). Preview do painel Power BI.</footer>

<script>
const DATA = __DATA__;

const $ = id => document.getElementById(id);
const fmt = n => n.toLocaleString('pt-BR');
const fmt1 = n => n.toLocaleString('pt-BR',{minimumFractionDigits:1, maximumFractionDigits:1});
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

// popula selects
DATA.anos.forEach(a => $('fAno').add(new Option(a, a)));
DATA.teams.forEach((t,i) => $('fTime').add(new Option(t[0], i)));
DATA.estados.forEach(e => $('fUf').add(new Option(e, e)));

const state = {ano:'all', time:'all', uf:'all', mando:'all'};

function filtrados(){
  return DATA.rows.filter(r => {
    if(state.ano !== 'all' && r[3] != state.ano) return false;
    if(state.time !== 'all' && r[4] != state.time) return false;
    if(state.uf !== 'all' && DATA.teams[r[4]][1] !== state.uf) return false;
    if(state.mando !== 'all' && r[6] != state.mando) return false;
    return true;
  });
}

function agregar(rows){
  const porTime = new Map();
  const porAno = new Map();
  const partidas = new Map();
  const res = [0,0,0];
  let gols = 0, pontos = 0, jogos = 0;
  rows.forEach(r => {
    const [id,data,rod,temp,ti,ai,mando,gp,gc,rst] = r;
    gols += gp; pontos += (rst===0?3:rst===1?1:0); jogos++; res[rst]++;
    if(!porTime.has(ti)) porTime.set(ti,{p:0,j:0,cj:0,cp:0,fj:0,fp:0});
    const t = porTime.get(ti);
    t.p += (rst===0?3:rst===1?1:0); t.j++;
    if(mando===0){ t.cj++; t.cp += (rst===0?3:rst===1?1:0); }
    else { t.fj++; t.fp += (rst===0?3:rst===1?1:0); }
    if(!porAno.has(temp)) porAno.set(temp,{g:0,p:new Set()});
    const a = porAno.get(temp); a.g += gp; a.p.add(id);
    if(!partidas.has(id)) partidas.set(id,{gp:gp,gc:gc,ti:ti,ai:ai,data:data,temp:temp});
  });
  return {porTime, porAno, partidas, res, gols, pontos, jogos};
}

function svgEl(tag, attrs){
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for(const k in attrs) e.setAttribute(k, attrs[k]);
  return e;
}

function desenhaBarras(rows){
  const box = $('cBarras'); box.innerHTML = '';
  const arr = [...agg.porTime.entries()].map(([i,d]) => ({nome:DATA.teams[i][0], v: d.j? d.p/(d.j*3)*100 : 0}))
    .sort((a,b)=>b.v-a.v).slice(0,12);
  const W = 560, rowH = 24, H = arr.length*rowH + 10;
  const svg = svgEl('svg',{viewBox:`0 0 ${W} ${H}`});
  const max = Math.max(...arr.map(a=>a.v), 1);
  arr.forEach((a,i) => {
    const y = i*rowH + 4, bw = (a.v/max)*(W-150);
    const g = svgEl('g',{class:'bar'});
    g.addEventListener('click', ()=>{ state.time = (state.time == DATA.teams.findIndex(t=>t[0]===a.nome)) ? 'all' : DATA.teams.findIndex(t=>t[0]===a.nome); $('fTime').value = state.time; render(); });
    const bar = svgEl('rect',{x:140,y:y, width:bw, height:rowH-8, rx:4, fill:'#12805C'});
    const nome = svgEl('text',{x:135,y:y+12, 'text-anchor':'end', 'font-size':11, fill:'#374151'});
    nome.textContent = a.nome;
    const val = svgEl('text',{x:145+bw,y:y+12, 'font-size':10, fill:'#0B3D2E', 'font-weight':600});
    val.textContent = fmt1(a.v)+'%';
    g.appendChild(bar); g.appendChild(nome); g.appendChild(val); svg.appendChild(g);
  });
  box.appendChild(svg);
}

function desenhaLinha(){
  const box = $('cLinha'); box.innerHTML = '';
  const arr = [...agg.porAno.entries()].map(([ano,d]) => ({ano, v: d.p.size? d.g/d.p.size : 0})).sort((a,b)=>a.ano-b.ano);
  const W=560,H=240, pad={l:40,r:12,t:14,b:28};
  const svg = svgEl('svg',{viewBox:`0 0 ${W} ${H}`});
  if(!arr.length){ box.appendChild(svg); return; }
  const max = Math.max(...arr.map(a=>a.v))*1.1, min = Math.min(...arr.map(a=>a.v))*0.85;
  const x = i => pad.l + i*((W-pad.l-pad.r)/Math.max(arr.length-1,1));
  const y = v => pad.t + (1-(v-min)/(max-min||1))*(H-pad.t-pad.b);
  for(let k=0;k<=4;k++){
    const vy = pad.t + k*(H-pad.t-pad.b)/4;
    svg.appendChild(svgEl('line',{x1:pad.l,y1:vy,x2:W-pad.r,y2:vy,stroke:'#EEF2F0','stroke-width':1}));
    const t = svgEl('text',{x:pad.l-6,y:vy+3,'text-anchor':'end','font-size':9,fill:'#9CA3AF'});
    t.textContent = fmt1(max - k*(max-min)/4); svg.appendChild(t);
  }
  const pts = arr.map((a,i)=>`${x(i)},${y(a.v)}`).join(' ');
  const area = `${pad.l},${H-pad.b} ${pts} ${x(arr.length-1)},${H-pad.b}`;
  svg.appendChild(svgEl('polygon',{points:area, fill:'rgba(18,128,92,.12)'}));
  svg.appendChild(svgEl('polyline',{points:pts, fill:'none', stroke:'#12805C','stroke-width':2.5}));
  arr.forEach((a,i)=>{
    svg.appendChild(svgEl('circle',{cx:x(i),cy:y(a.v),r:3,fill:'#0B3D2E'}));
    if(arr.length<=14 || i%2===0){
      const t=svgEl('text',{x:x(i),y:H-10,'text-anchor':'middle','font-size':9,fill:'#6B7280'});
      t.textContent=a.ano; svg.appendChild(t);
    }
  });
  box.appendChild(svg);
}

function desenhaDonut(){
  const box=$('cDonut'); box.innerHTML='';
  const labels=['Vitória','Empate','Derrota'];
  const cores=['#12805C','#E8B04B','#C0392B'];
  const total = agg.res.reduce((a,b)=>a+b,0) || 1;
  const W=560,H=240,cx=150,cy=120,r=80,ir=46;
  const svg=svgEl('svg',{viewBox:`0 0 ${W} ${H}`});
  let ang=-Math.PI/2;
  agg.res.forEach((v,i)=>{
    const frac=v/total, a2=ang+frac*Math.PI*2;
    const p=(rad,an)=>[cx+rad*Math.cos(an),cy+rad*Math.sin(an)];
    if(v>0){
      const [x1,y1]=p(r,ang),[x2,y2]=p(r,a2),[x3,y3]=p(ir,a2),[x4,y4]=p(ir,ang);
      const large=frac>.5?1:0;
      const d=`M${x1},${y1} A${r},${r} 0 ${large} 1 ${x2},${y2} L${x3},${y3} A${ir},${ir} 0 ${large} 0 ${x4},${y4} Z`;
      svg.appendChild(svgEl('path',{d,fill:cores[i]}));
    }
    ang=a2;
  });
  const ct=svgEl('text',{x:cx,y:cy-4,'text-anchor':'middle','font-size':22,'font-weight':700,fill:'#0B3D2E'});
  ct.textContent=fmt(total); svg.appendChild(ct);
  const cl=svgEl('text',{x:cx,y:cy+14,'text-anchor':'middle','font-size':10,fill:'#6B7280'});
  cl.textContent='registros'; svg.appendChild(cl);
  labels.forEach((l,i)=>{
    const yy=70+i*34;
    svg.appendChild(svgEl('rect',{x:300,y:yy-10,width:12,height:12,rx:3,fill:cores[i]}));
    const t=svgEl('text',{x:320,y:yy,'font-size':12,fill:'#374151'});
    t.textContent=`${l} — ${fmt1(agg.res[i]/total*100)}%`; svg.appendChild(t);
  });
  box.appendChild(svg);
}

function desenhaGap(){
  const box=$('cGap'); box.innerHTML='';
  const arr=[...agg.porTime.entries()].filter(([i,d])=>d.cj>0&&d.fj>0)
    .map(([i,d])=>({nome:DATA.teams[i][0], casa:d.cp/(d.cj*3)*100, fora:d.fp/(d.fj*3)*100}))
    .map(d=>({...d, gap:d.casa-d.fora})).sort((a,b)=>b.gap-a.gap).slice(0,8);
  const W=560,rowH=26,H=arr.length*rowH+10;
  const svg=svgEl('svg',{viewBox:`0 0 ${W} ${H}`});
  const max=Math.max(...arr.map(a=>Math.abs(a.gap)),1);
  arr.forEach((a,i)=>{
    const y=i*rowH+4, meio=W/2, bw=(a.gap/max)*(meio-150);
    const nome=svgEl('text',{x:meio-6,y:y+13,'text-anchor':'end','font-size':11,fill:'#374151'});
    nome.textContent=a.nome;
    const bar=svgEl('rect',{x:meio,y:y,width:Math.abs(bw),height:rowH-8,rx:4,fill:a.gap>=0?'#12805C':'#C0392B'});
    const val=svgEl('text',{x:meio+Math.abs(bw)+6,y:y+13,'font-size':10,fill:'#374151','font-weight':600});
    val.textContent=fmt1(Math.abs(a.gap))+' p.p.';
    svg.appendChild(nome); svg.appendChild(bar); svg.appendChild(val);
  });
  box.appendChild(svg);
}

function desenhaTabela(){
  const box=$('cTabela'); box.innerHTML='';
  const arr=[...agg.partidas.entries()].map(([id,d])=>({id,...d, total:d.gp+d.gc}))
    .sort((a,b)=>b.total-a.total).slice(0,8);
  if(!arr.length){ box.innerHTML='<p style="font-size:12px;color:#9CA3AF">Sem dados para os filtros.</p>'; return; }
  let html='<table><thead><tr><th>Data</th><th>Mandante</th><th style="text-align:center">Placar</th><th>Visitante</th><th>Temporada</th><th style="text-align:right">Gols</th></tr></thead><tbody>';
  arr.forEach(m=>{
    const [a,b]=m.gp>=m.gc?[m.ti,m.ai]:[m.ai,m.ti];
    const g1=m.ti===a?m.gp:m.gc, g2=m.ti===a?m.gc:m.gp;
    const dd=m.data.split('-').reverse().join('/');
    html+=`<tr><td>${dd}</td><td>${esc(DATA.teams[a][0])}</td><td style="text-align:center;font-weight:700">${g1} x ${g2}</td><td>${esc(DATA.teams[b][0])}</td><td>${m.temp}</td><td style="text-align:right">${m.total}</td></tr>`;
  });
  box.innerHTML=html+'</tbody></table>';
}

let agg;
function render(){
  agg = agregar(filtrados());
  $('kPartidas').textContent = fmt(agg.partidas.size);
  $('kGols').textContent = fmt(agg.gols);
  $('kMedia').textContent = agg.partidas.size? fmt1(agg.gols/agg.partidas.size) : '-';
  $('kAprov').textContent = agg.jogos? fmt1(agg.pontos/(agg.jogos*3)*100)+'%' : '-';
  $('kVit').textContent = agg.jogos? fmt1(agg.res[0]/agg.jogos*100)+'%' : '-';
  const ativos=[];
  if(state.ano!=='all') ativos.push('Temporada '+state.ano);
  if(state.time!=='all') ativos.push(DATA.teams[state.time][0]);
  if(state.uf!=='all') ativos.push('UF '+state.uf);
  if(state.mando!=='all') ativos.push(state.mando==='0'?'Casa':'Fora');
  $('selInfo').textContent = ativos.length? ativos.join(' · ') : 'Todos os filtros ativos';
  desenhaBarras(); desenhaLinha(); desenhaDonut(); desenhaGap(); desenhaTabela();
}

$('fAno').addEventListener('change', e=>{ state.ano=e.target.value; render(); });
$('fTime').addEventListener('change', e=>{ state.time=e.target.value; render(); });
$('fUf').addEventListener('change', e=>{ state.uf=e.target.value; render(); });
$('fMando').addEventListener('change', e=>{ state.mando=e.target.value; render(); });
$('limpar').addEventListener('click', ()=>{
  state.ano='all'; state.time='all'; state.uf='all'; state.mando='all';
  $('fAno').value='all'; $('fTime').value='all'; $('fUf').value='all'; $('fMando').value='all';
  render();
});

render();
</script>
</body>
</html>
"""

html = html.replace("__DATA__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
out = os.path.join(BASE, "dashboard_preview.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("Gerado:", out, "| linhas:", len(rows), "| tamanho:", round(os.path.getsize(out)/1024, 1), "KB")
