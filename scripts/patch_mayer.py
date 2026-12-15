"""Run after patch_glass.py: 'Explore chart' for the Mayer Multiple — full-history interactive chart with zones, BTC price pane and range chips."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="mmModal"' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70]); s = s.replace(old, new)
rep('<span class="nleg"><span>last 12 months</span><span><i style="background:#5f636c"></i>1.0</span><span><i style="background:#3f8f5a"></i>0.8</span></span>',
    '<span class="nleg"><span>last 12 months</span><span><i style="background:#5f636c"></i>1.0</span><span><i style="background:#3f8f5a"></i>0.8</span></span><button class="btn ghost small mm-open" type="button">Explore chart ↗</button>')
rep('</style>', """.mm-open{align-self:flex-start;margin-top:6px}
@media(max-width:600px){.net-grid .ncard .mm-open{display:none}}
#mmModal .mmp{width:min(1000px,100%);height:min(660px,92vh);display:flex;flex-direction:column;gap:10px;padding:18px}
.mm-top{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}
.mm-top h2{margin:0;font-size:20px}.mm-leg{font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums;min-height:20px}.mm-leg b{color:var(--ink)}
.mm-chart{flex:1;min-height:0;border:.5px solid var(--line)}
.mm-zones{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12px;color:var(--mute)}.mm-zones i{display:inline-block;width:12px;height:2px;vertical-align:middle;margin-right:6px}
.mm-x{background:none;border:0;color:var(--mute);font-size:22px;line-height:1;cursor:pointer;padding:2px 6px}.mm-x:hover{color:var(--ink)}
@media(max-width:600px){#mmModal{padding:0}#mmModal .mmp{width:100%;height:100vh;height:100dvh;max-height:none;padding:14px 14px calc(14px + env(safe-area-inset-bottom));border:0}}
</style>""")
rep('<div class="toasts" id="toasts"', """<div class="modal" id="mmModal" role="dialog" aria-modal="true" aria-label="Mayer Multiple chart"><div class="panel mmp">
  <div class="mm-top"><div><h2>Mayer Multiple</h2><div class="mm-leg" id="mmLeg">Loading full history…</div></div>
    <div style="display:flex;gap:8px;align-items:center"><div class="tabs" id="mmRange"><button data-y="1">1Y</button><button data-y="2">2Y</button><button data-y="4" class="on">4Y</button><button data-y="0">All</button></div><button class="mm-x" id="mmClose" aria-label="Close">×</button></div></div>
  <div class="mm-chart" id="mmChart"></div>
  <div class="mm-zones"><span><i style="background:#3f8f5a"></i>0.8 deep value</span><span><i style="background:#5f636c"></i>1.0 trend</span><span><i style="background:#8a8e99"></i>1.5</span><span><i style="background:#b5545b"></i>2.4 overheated</span><span>Bottom: BTC price (log). Drag to move, pinch or scroll to zoom.</span></div>
</div></div>
<div class="toasts" id="toasts\"""")
rep("/* --- phone bottom bar --- */", r"""/* --- Mayer Multiple explorer --- */
let mmFull = null, mmChart = null, mmS = null, mmP = null, mmYears = 4;
async function mmLoad(){
  if (mmFull) return mmFull; const out = []; let end = Date.now();
  try { for (let k = 0; k < 5; k++){ const j = await getJSON(`https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=1000&endTime=${end}`, 12000);
      if (!Array.isArray(j) || !j.length) break; out.unshift(...j.map(x => ({t: x[0], c: +x[4]}))); end = j[0][0] - 1; if (j.length < 1000) break; } } catch(e){}
  if (out.length < 260 && daily.length >= 260) return mmFull = daily.map(d => ({t: d.time * 1000, c: d.close}));
  return mmFull = out;
}
function mmRange(){
  document.querySelectorAll('#mmRange button').forEach(b => b.classList.toggle('on', +b.dataset.y === mmYears));
  if (!mmChart || !mmS) return; const ts = mmChart.timeScale();
  if (!mmYears) ts.fitContent(); else { const to = new Date().toISOString().slice(0, 10), from = new Date(Date.now() - mmYears * 365 * 864e5).toISOString().slice(0, 10); try { ts.setVisibleRange({from, to}); } catch(e){ ts.fitContent(); } }
}
async function mmOpen(){
  if (typeof ncClose === 'function') ncClose();
  $('mmModal').classList.add('on'); document.body.style.overflow = 'hidden';
  const d = await mmLoad();
  if (d.length < 260){ $('mmLeg').textContent = 'Couldn’t load enough price history right now.'; return; }
  const c = d.map(x => x.c), s2 = smaArr(c, 200), day = t => new Date(t).toISOString().slice(0, 10);
  const mm = [], px = [];
  d.forEach((x, i) => { const t = day(x.t); px.push({time: t, value: x.c}); if (s2[i]) mm.push({time: t, value: +(x.c / s2[i]).toFixed(3)}); });
  if (!mmChart){
    mmChart = LW.createChart($('mmChart'), {autoSize: true,
      layout: {background: {type: 'solid', color: '#000000'}, textColor: '#8a8e99', fontFamily: 'Archivo, sans-serif', attributionLogo: false, panes: {separatorColor: '#1c1f27', enableResize: false}},
      grid: {vertLines: {color: '#11131a'}, horzLines: {color: '#11131a'}}, rightPriceScale: {borderVisible: false}, timeScale: {borderVisible: false, minBarSpacing: 0.05},
      crosshair: {vertLine: {color: '#3a3550', labelBackgroundColor: '#15112a'}, horzLine: {color: '#3a3550', labelBackgroundColor: '#15112a'}}});
    mmS = mmChart.addSeries(LW.LineSeries, {color: '#e8e9ec', lineWidth: 1.5, priceLineVisible: false, priceFormat: {type: 'custom', formatter: v => v.toFixed(2) + '×'}});
    [[0.8, '#3f8f5a'], [1, '#5f636c'], [1.5, '#8a8e99'], [2.4, '#b5545b']].forEach(([price, color]) => mmS.createPriceLine({price, color, lineWidth: 1, lineStyle: 2, axisLabelVisible: true}));
    mmP = mmChart.addSeries(LW.LineSeries, {color: '#6f48cf', lineWidth: 1.5, priceLineVisible: false, lastValueVisible: true, priceFormat: {type: 'custom', formatter: v => '$' + (v >= 1000 ? Math.round(v / 1000) + 'k' : Math.round(v))}}, 1);
    try { mmChart.priceScale('right', 1).applyOptions({mode: 1}); } catch(e){}
    try { const pn = mmChart.panes(); pn[0].setStretchFactor(2.2); pn[1].setStretchFactor(1); } catch(e){}
    const legend = (t, m, v) => { $('mmLeg').innerHTML = `${esc(t)} · Mayer <b>${m != null ? m.toFixed(2) + '×' : '–'}</b> · BTC <b>${v != null ? '$' + Math.round(v).toLocaleString('en-US') : '–'}</b>`; };
    mmChart.subscribeCrosshairMove(prm => { if (!prm.time){ const a = mm.at(-1), b = px.at(-1); legend('Today', a?.value, b?.value); return; }
      legend(String(prm.time), prm.seriesData.get(mmS)?.value, prm.seriesData.get(mmP)?.value); });
  }
  mmS.setData(mm); mmP.setData(px);
  const a = mm.at(-1), b = px.at(-1); $('mmLeg').innerHTML = `Today · Mayer <b>${a.value.toFixed(2)}×</b> · BTC <b>$${Math.round(b.value).toLocaleString('en-US')}</b> · history since ${px[0].time.slice(0, 4)}`;
  requestAnimationFrame(mmRange);
}
function mmCloseFn(){ $('mmModal').classList.remove('on'); document.body.style.overflow = ''; }
document.addEventListener('click', e => { if (e.target.closest('.mm-open')){ e.preventDefault(); e.stopPropagation(); mmOpen(); } }, true);
$('mmClose').onclick = mmCloseFn; $('mmModal').addEventListener('click', e => { if (e.target.id === 'mmModal') mmCloseFn(); });
addEventListener('keydown', e => { if (e.key === 'Escape' && $('mmModal').classList.contains('on')) mmCloseFn(); });
$('mmRange').onclick = e => { const b = e.target.closest('[data-y]'); if (!b) return; mmYears = +b.dataset.y; mmRange(); };
/* --- phone bottom bar --- */""")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
