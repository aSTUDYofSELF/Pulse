import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="corrPanel"' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
CSS = r""".corr-legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:var(--mute);margin:0 0 10px;min-height:20px}
.corr-legend button{background:none;border:0;padding:2px 0;color:inherit;font:inherit;cursor:pointer;transition:opacity .2s ease}
.corr-legend button.off{opacity:.35}.corr-legend button:hover{color:var(--ink)}
.corr-legend b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums;margin-left:6px}
.corr-legend i{display:inline-block;width:12px;height:2px;vertical-align:middle;margin-right:7px}
.corr-chart{height:260px;border:0.5px solid var(--line)}
.corr-sub{margin-top:18px;padding-top:14px;border-top:0.5px solid var(--line)}
.corr-lead{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--mute)}.corr-lead input{width:120px;accent-color:var(--btc)}.corr-lead b{color:var(--ink);min-width:3.6em}
.corr-note{font-size:12px;color:var(--mute);margin:8px 0 0}
@media(max-width:600px){.corr-chart{height:220px}}
.gnav{display:none}
@media(max-width:820px){
html.phone .gnav{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom));z-index:8;display:flex;gap:2px;padding:6px;width:min(420px,calc(100vw - 24px));border-radius:28px!important;
 background:linear-gradient(180deg,rgba(255,255,255,.10),rgba(255,255,255,.025)),rgba(22,18,38,.42);-webkit-backdrop-filter:blur(22px) saturate(180%);backdrop-filter:blur(22px) saturate(180%);
 border:0.5px solid rgba(255,255,255,.16);box-shadow:inset 0 1px 0 rgba(255,255,255,.18),inset 0 -1px 0 rgba(255,255,255,.04),0 10px 30px rgba(0,0,0,.55)}
html.phone .gnav>*{flex:1;display:flex;flex-direction:column;align-items:center;gap:2px;padding:7px 4px 6px;border:0;background:transparent;color:var(--mute);font:600 11px/1.2 Archivo,sans-serif;text-decoration:none;border-radius:22px!important;transition:background-color .25s ease,color .25s ease;-webkit-tap-highlight-color:transparent;cursor:pointer}
html.phone .gnav svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
html.phone .gnav .on,html.phone .gnav [aria-pressed="true"]{color:var(--ink);background:rgba(169,139,255,.16);box-shadow:inset 0 .5px 0 rgba(255,255,255,.22)}
html.phone .gnav .on svg{color:var(--acc-lt)}
html.phone .gnav>*:active{background:rgba(255,255,255,.12)}
html.phone .views{display:none}
html.phone .wrap{padding-bottom:calc(96px + env(safe-area-inset-bottom))}
html.phone .toasts{bottom:calc(86px + env(safe-area-inset-bottom))}
}
"""
rep('.modal{position:fixed;inset:0;', CSS + '.modal{position:fixed;inset:0;')
rep('<meta name="viewport" content="width=device-width, initial-scale=1">', '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
HTML = """  <section class="panel corr" id="corrPanel">
    <div class="chart-head" style="margin-bottom:12px">
      <div><h2 style="margin:0">Correlations</h2><p class="hint" style="margin:2px 0 0">How closely BTC moves with other markets · rolling, daily returns</p></div>
      <div class="tabs" id="corrWin" role="group" aria-label="Window"><button data-w="21">1M</button><button data-w="63">3M</button><button data-w="126">6M</button></div>
    </div>
    <div class="corr-legend" id="corrLeg"><span class="hz-empty">Loading…</span></div>
    <div class="corr-chart" id="corrChart"></div>
    <p class="corr-note">+1 = moves together · 0 = no link · −1 = moves opposite. Tap a name to hide it. <span id="corrUpd"></span></p>
    <div class="corr-sub">
      <div class="chart-head" style="margin-bottom:10px">
        <div><h3 style="margin:0;font-size:16px">BTC vs money supply</h3><p class="hint" style="margin:2px 0 0"><span id="m2Lab">M2</span>, yearly change (purple) vs BTC price (white)</p></div>
        <label class="corr-lead">Lead <input type="range" id="m2Lead" min="0" max="16" step="1" value="10" aria-label="Shift money supply forward in weeks"><b id="m2LeadV">10 wk</b></label>
      </div>
      <div class="corr-chart" id="m2Chart"></div>
      <p class="corr-note">A popular theory says money supply leads BTC by about 10 weeks. It's debated — context, not a signal. M2 is monthly and published with a delay.</p>
    </div>
  </section>
"""
rep('  <section class="panel top" id="topPanel">', HTML + '  <section class="panel top" id="topPanel">')
NAV = """<nav class="gnav" id="gnav" aria-label="Pages">
  <a href="#pulse" data-v="pulse"><svg viewBox="0 0 24 24"><path d="M4 7h16v12H4zM4 7l2-3h12l2 3M15 13h2"/></svg><span>Portfolio</span></a>
  <a href="#horizon" data-v="horizon"><svg viewBox="0 0 24 24"><path d="M3 18h18M6.5 18a5.5 5.5 0 0 1 11 0M12 5v3M5.6 8.6l1.8 1.8M18.4 8.6l-1.8 1.8"/></svg><span>Horizon</span></a>
  <button type="button" data-act="log"><svg viewBox="0 0 24 24"><path d="M12 6v12M6 12h12"/></svg><span>Log</span></button>
  <button type="button" data-act="priv" aria-pressed="false"><svg viewBox="0 0 24 24"><path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/></svg><span>Privacy</span></button>
</nav>
"""
rep('<div class="toasts" id="toasts"', NAV + '<div class="toasts" id="toasts"')
JS = r"""/* --- phone bottom bar --- */
if (document.querySelector('link[rel="manifest"]')) document.documentElement.classList.add('phone');
const gnavPriv = () => { const b = document.querySelector('#gnav [data-act="priv"]'); if (b) b.setAttribute('aria-pressed', $('privBtn').getAttribute('aria-pressed') || 'false'); };
$('gnav').onclick = e => { const el = e.target.closest('a,button'); if (!el) return;
  if (el.dataset.v) { window.scrollTo(0, 0); return; }
  if (el.dataset.act === 'log') { if (location.hash === '#horizon') location.hash = '#pulse'; $('logBtn2').click(); }
  if (el.dataset.act === 'priv') { $('privBtn').click(); gnavPriv(); } };
$('privBtn').addEventListener('click', () => setTimeout(gnavPriv, 0)); gnavPriv();

/* --- correlations + money supply --- */
const MACRO_URL = 'https://astudyofself.github.io/Pulse/data/macro.json';
const CORR_S = [['qqq', 'Nasdaq (QQQ)', '#a98bff'], ['gold', 'Gold', '#d4b45a'], ['dxy', 'US dollar (DXY)', '#7fa7d9']];
const lsG = (k, d) => { try { const v = localStorage.getItem('btcTracker.v1.' + k); return v == null ? d : JSON.parse(v); } catch(e){ return d; } };
const lsS = (k, v) => { try { localStorage.setItem('btcTracker.v1.' + k, JSON.stringify(v)); } catch(e){} };
let corrD = null, corrBtc = null, corrChart = null, corrSer = {}, m2Chart = null, m2S = null, m2B = null, corrBusy = false, corrLast = 0;
let corrW = lsG('corrW', 63), m2Lead = lsG('m2Lead', 10); const corrOff = new Set(lsG('corrOff', []));
const chartOpts = () => ({ autoSize: true, handleScroll: false, handleScale: false,
  layout: {background: {type: 'solid', color: '#000000'}, textColor: '#8a8e99', fontFamily: 'Archivo, sans-serif', attributionLogo: false},
  grid: {vertLines: {color: '#11131a'}, horzLines: {color: '#11131a'}},
  rightPriceScale: {borderVisible: false}, leftPriceScale: {borderVisible: false}, timeScale: {borderVisible: false},
  crosshair: {vertLine: {color: '#3a3550', labelBackgroundColor: '#15112a'}, horzLine: {color: '#3a3550', labelBackgroundColor: '#15112a'}} });
function rollCorr(a, b, n){
  const ds = Object.keys(b).filter(d => a[d] != null).sort(), ra = [], rb = [], t = [];
  for (let i = 1; i < ds.length; i++){ ra.push(Math.log(a[ds[i]] / a[ds[i-1]])); rb.push(Math.log(b[ds[i]] / b[ds[i-1]])); t.push(ds[i]); }
  const out = [];
  for (let i = n - 1; i < ra.length; i++){ let sx = 0, sy = 0, sxx = 0, syy = 0, sxy = 0;
    for (let k = i - n + 1; k <= i; k++){ const x = ra[k], y = rb[k]; sx += x; sy += y; sxx += x*x; syy += y*y; sxy += x*y; }
    const c = (n*sxy - sx*sy) / Math.sqrt((n*sxx - sx*sx) * (n*syy - sy*sy)); if (isFinite(c)) out.push({time: t[i], value: +c.toFixed(3)}); }
  return out;
}
const corrWord = c => (Math.abs(c) < .2 ? 'weak' : Math.abs(c) < .5 ? 'moderate' : 'strong') + (c < -.2 ? ' inverse' : '');
function corrRender(){
  document.querySelectorAll('#corrWin button').forEach(b => b.classList.toggle('on', +b.dataset.w === corrW));
  if (!corrD || !corrBtc){ $('corrLeg').innerHTML = '<span class="hz-empty">Market data not available right now — it updates once a day.</span>'; return; }
  if (!corrChart){ corrChart = LW.createChart($('corrChart'), chartOpts()); corrChart.priceScale('right').applyOptions({scaleMargins: {top: .06, bottom: .06}});
    CORR_S.forEach(([k, , col]) => { corrSer[k] = corrChart.addSeries(LW.LineSeries, {color: col, lineWidth: 2, priceLineVisible: false, lastValueVisible: true,
      autoscaleInfoProvider: () => ({priceRange: {minValue: -1, maxValue: 1}}), priceFormat: {type: 'custom', formatter: v => v.toFixed(2)}}); });
    corrSer.qqq.createPriceLine({price: 0, color: '#2a2d38', lineWidth: 1, lineStyle: 2, axisLabelVisible: false}); }
  const from = new Date(Date.now() - 730*864e5).toISOString().slice(0, 10), leg = [];
  CORR_S.forEach(([k, name, col]) => { const m = {}; (corrD.series?.[k] || []).forEach(([d, v]) => m[d] = v);
    const pts = Object.keys(m).length > 50 ? rollCorr(m, corrBtc, corrW).filter(p => p.time >= from) : [];
    corrSer[k].setData(pts); corrSer[k].applyOptions({visible: !corrOff.has(k)}); const last = pts.at(-1)?.value;
    leg.push(`<button data-k="${k}" class="${corrOff.has(k) ? 'off' : ''}"><i style="background:${col}"></i>${esc(name)}${last != null ? `<b>${last.toFixed(2)}</b> <span>${corrWord(last)}</span>` : ' <span>no data</span>'}</button>`); });
  $('corrLeg').innerHTML = leg.join(''); corrChart.timeScale().fitContent();
  $('corrUpd').textContent = corrD.updated ? 'Data: Yahoo Finance / FRED / ECB, updated ' + corrD.updated.slice(0, 10) + '.' : '';
  m2Render();
}
function m2Render(){
  const pts = corrD?.m2?.pts || []; $('m2Lab').textContent = corrD?.m2?.label || 'M2';
  $('m2Lead').value = m2Lead; $('m2LeadV').textContent = m2Lead + ' wk';
  if (pts.length < 24 || !corrBtc) return;
  if (!m2Chart){ const o = chartOpts(); o.leftPriceScale.visible = true; o.rightPriceScale.mode = 1; m2Chart = LW.createChart($('m2Chart'), o);
    m2B = m2Chart.addSeries(LW.LineSeries, {color: '#e8e9ec', lineWidth: 1.5, priceLineVisible: false, priceFormat: {type: 'custom', formatter: v => '$' + Math.round(v/1000) + 'k'}});
    m2S = m2Chart.addSeries(LW.LineSeries, {color: '#a98bff', lineWidth: 2, priceScaleId: 'left', priceLineVisible: false, priceFormat: {type: 'custom', formatter: v => v.toFixed(1) + '%'}}); }
  const ds = Object.keys(corrBtc).sort(), start = ds[0];
  m2B.setData(ds.filter((d, i) => i % 3 === 0 || i === ds.length - 1).map(d => ({time: d, value: corrBtc[d]})));
  const yoy = []; for (let i = 12; i < pts.length; i++){ const t = new Date(pts[i][0] + '-01T00:00:00Z').getTime() + m2Lead*7*864e5, d = new Date(t).toISOString().slice(0, 10);
    if (d >= start) yoy.push({time: d, value: +((pts[i][1] / pts[i-12][1] - 1) * 100).toFixed(2)}); }
  m2S.setData(yoy); m2Chart.timeScale().fitContent();
}
async function corrLoad(force){
  if (corrBusy || (!force && Date.now() - corrLast < 30*60*1000 && corrD)) return; corrBusy = true;
  const [m, b] = await Promise.allSettled([getJSON(MACRO_URL + '?h=' + Math.floor(Date.now() / 36e5), 12000),
    getJSON('https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1d&limit=1000', 12000)]);
  if (m.status === 'fulfilled' && m.value?.series) corrD = m.value;
  if (b.status === 'fulfilled' && Array.isArray(b.value)){ const o = {}; b.value.forEach(k => o[new Date(k[0]).toISOString().slice(0, 10)] = +k[4]); corrBtc = o; }
  corrLast = Date.now(); corrBusy = false; corrRender();
}
$('corrWin').onclick = e => { const w = +e.target.closest('[data-w]')?.dataset.w; if (!w) return; corrW = w; lsS('corrW', w); corrRender(); };
$('corrLeg').onclick = e => { const k = e.target.closest('[data-k]')?.dataset.k; if (!k) return; corrOff.has(k) ? corrOff.delete(k) : corrOff.add(k); lsS('corrOff', [...corrOff]); corrRender(); };
$('m2Lead').oninput = e => { m2Lead = +e.target.value; lsS('m2Lead', m2Lead); m2Render(); };

/* --- routing --- */"""
rep('/* --- routing --- */', JS)
rep("document.querySelectorAll('.views a').forEach(a => a.classList.toggle('on', a.dataset.v", "document.querySelectorAll('.views a, .gnav a').forEach(a => a.classList.toggle('on', a.dataset.v")
rep("hzGauges(); netLoad(false); }", "hzGauges(); netLoad(false); corrLoad(false); }")
rep("netLoad(true); };", "netLoad(true); corrLoad(true); };")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
