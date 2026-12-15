"""Run after patch_corr.py: Performance view (BTC + assets rebased to 0%), hide header privacy on phone."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="perfChart"' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
rep('.gnav{display:none}', '.corr-tools{display:flex;gap:8px;flex-wrap:wrap}\n@media(max-width:820px){html.phone #privBtn{display:none}}\n.gnav{display:none}')
rep('<div><h2 style="margin:0">Correlations</h2><p class="hint" style="margin:2px 0 0">How closely BTC moves with other markets · rolling, daily returns</p></div>',
    '<div><h2 style="margin:0">BTC vs markets</h2><p class="hint" style="margin:2px 0 0" id="corrHint"></p></div>')
rep('<div class="tabs" id="corrWin" role="group" aria-label="Window"><button data-w="21">1M</button><button data-w="63">3M</button><button data-w="126">6M</button></div>',
    '<div class="corr-tools"><div class="tabs" id="corrMode" role="tablist"><button data-m="perf">Performance</button><button data-m="corr">Correlation</button></div>'
    '<div class="tabs" id="corrWin" role="group" aria-label="Period"><button data-w="21">1M</button><button data-w="63">3M</button><button data-w="126">6M</button><button data-w="252">1Y</button></div></div>')
rep('<div class="corr-chart" id="corrChart"></div>', '<div class="corr-chart" id="corrChart"></div><div class="corr-chart" id="perfChart" hidden></div>')
rep('<p class="corr-note">+1 = moves together · 0 = no link · −1 = moves opposite. Tap a name to hide it. <span id="corrUpd"></span></p>',
    '<p class="corr-note"><span id="corrNote"></span> <span id="corrUpd"></span></p>')
rep("let corrW = lsG('corrW', 63)", "let corrMode = lsG('corrMode', 'perf'), perfChart = null, perfSer = {};\nlet corrW = lsG('corrW', 63)")
rep("""  if (!corrD || !corrBtc){ $('corrLeg').innerHTML = '<span class="hz-empty">Market data not available right now — it updates once a day.</span>'; return; }""",
"""  document.querySelectorAll('#corrMode button').forEach(b => b.classList.toggle('on', b.dataset.m === corrMode));
  const perf = corrMode === 'perf';
  $('corrHint').textContent = perf ? 'Price change over the period — everything starts at 0%' : 'How closely BTC moves with other markets · rolling, daily returns';
  $('corrNote').textContent = (perf ? '' : '+1 = moves together · 0 = no link · −1 = moves opposite. ') + 'Tap a name to hide it.';
  if (!corrD || !corrBtc){ $('corrLeg').innerHTML = '<span class="hz-empty">Market data not available right now — it updates once a day.</span>'; return; }
  $('corrChart').hidden = perf; $('perfChart').hidden = !perf;
  $('corrUpd').textContent = corrD.updated ? 'Data: Yahoo Finance / ECB / Binance, updated ' + corrD.updated.slice(0, 10) + '.' : '';
  if (perf){ perfRender(); m2Render(); return; }""")
rep("  $('corrUpd').textContent = corrD.updated ? 'Data: Yahoo Finance / FRED / ECB, updated ' + corrD.updated.slice(0, 10) + '.' : '';\n", "")
rep("function m2Render(){", r"""const PERF_S = [['btc', 'Bitcoin', '#e8e9ec'], ...CORR_S];
function perfRender(){
  if (!perfChart){ perfChart = LW.createChart($('perfChart'), chartOpts());
    PERF_S.forEach(([k, , col]) => { perfSer[k] = perfChart.addSeries(LW.LineSeries, {color: col, lineWidth: k === 'btc' ? 2.5 : 2, priceLineVisible: false,
      priceFormat: {type: 'custom', formatter: v => (v > 0 ? '+' : '') + v.toFixed(1) + '%'}}); });
    perfSer.btc.createPriceLine({price: 0, color: '#2a2d38', lineWidth: 1, lineStyle: 2, axisLabelVisible: false}); }
  const from = new Date(Date.now() - Math.round(corrW * 365 / 252) * 864e5).toISOString().slice(0, 10), leg = [];
  PERF_S.forEach(([k, name, col]) => {
    const pts = (k === 'btc' ? Object.entries(corrBtc) : (corrD.series?.[k] || [])).filter(([d]) => d >= from).sort((a, b) => a[0] < b[0] ? -1 : 1);
    const p0 = pts[0]?.[1], data = p0 ? pts.map(([d, v]) => ({time: d, value: +((v / p0 - 1) * 100).toFixed(2)})) : [];
    perfSer[k].setData(data); perfSer[k].applyOptions({visible: !corrOff.has(k)}); const last = data.at(-1)?.value;
    leg.push(`<button data-k="${k}" class="${corrOff.has(k) ? 'off' : ''}"><i style="background:${col}"></i>${esc(name)}${last != null ? `<b>${last > 0 ? '+' : ''}${last.toFixed(1)}%</b>` : ' <span>no data</span>'}</button>`); });
  $('corrLeg').innerHTML = leg.join(''); perfChart.timeScale().fitContent();
}
function m2Render(){""")
rep("/* --- phone bottom bar --- */", "/* --- logo refresh --- */\n{ const h = document.querySelector('.brand h1'); if (h){ h.title = 'Refresh'; h.setAttribute('role', 'button'); h.tabIndex = 0; h.style.cursor = 'pointer';\n  h.onclick = () => location.reload(); h.onkeydown = e => { if (e.key === 'Enter') location.reload(); }; } }\n/* --- phone bottom bar --- */")
rep("$('corrWin').onclick", "$('corrMode').onclick = e => { const m = e.target.closest('[data-m]')?.dataset.m; if (!m) return; corrMode = m; lsS('corrMode', m); corrRender(); };\n$('corrWin').onclick")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
