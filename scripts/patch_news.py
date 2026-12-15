"""Run after patch_compact.py: separate News page (top stories, sources, columns) moved out of Horizon."""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="viewNews"' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
# cut news block out of Horizon
a = s.index('  <section class="panel top" id="topPanel">'); b = s.index('  <section class="panel whale" id="whalePanel">')
news = s[a:b]; s = s[:a] + s[b:]
f = s.index('<footer>News refreshes every 5 minutes'); g = s.index('</footer>', f) + len('</footer>')
foot = s[f:g]; s = s[:f] + s[g:]
rep("""    <div><h2 class="hz-title">Horizon</h2><p class="hint" style="margin:0">Control centre — market gauges and the news that moves bitcoin</p></div>
    <div class="hz-controls">
      <input id="hzSearch" type="search" placeholder="Filter headlines…" aria-label="Filter headlines">
      <button class="btn ghost small" id="hzRefresh">Refresh</button>
      <span class="src" id="hzUpdated"></span>
    </div>""", """    <div><h2 class="hz-title">Horizon</h2><p class="hint" style="margin:0">Control centre — market gauges, cycle and how BTC moves with other markets</p></div>
    <div class="hz-controls"><button class="btn ghost small" id="hzRefresh">Refresh</button></div>""")
NEWS = f"""<div id="viewNews" hidden>
  <section class="hz-head">
    <div><h2 class="hz-title">News</h2><p class="hint" style="margin:0">The headlines that move bitcoin</p></div>
    <div class="hz-controls">
      <input id="hzSearch" type="search" placeholder="Filter headlines…" aria-label="Filter headlines">
      <button class="btn ghost small" id="nwRefresh">Refresh</button>
      <span class="src" id="hzUpdated"></span>
    </div>
  </section>
{news}{foot}
</div>
"""
m = re.search(r'\n</div>\n</div>\n', s[s.index('id="viewHorizon"'):]); i = s.index('id="viewHorizon"') + m.start()
s = s[:i] + '\n</div>\n' + NEWS + '</div>\n' + s[i + len(m.group()):]
rep('.gnav{display:none}', '#viewNews>section,#viewNews>details{margin-bottom:20px}\n.gnav{display:none}')
rep('<a href="#horizon" data-v="horizon">Horizon</a>', '<a href="#horizon" data-v="horizon">Horizon</a><a href="#news" data-v="news">News</a>')
rep('<span>Horizon</span></a>', '<span>Horizon</span></a>\n  <a href="#news" data-v="news"><svg viewBox="0 0 24 24"><path d="M5 5h11v14H6a1 1 0 0 1-1-1zM16 9h3v9a1 1 0 0 1-1 1h-2M8 9h5M8 12h5M8 15h3"/></svg><span>News</span></a>')
a = s.index('function showView(v){'); b = s.index("window.addEventListener('hashchange'", a)
s = s[:a] + """function showView(v){
  v = v === 'horizon' || v === 'news' ? v : 'pulse';
  $('viewPulse').hidden = v !== 'pulse'; $('viewHorizon').hidden = v !== 'horizon'; $('viewNews').hidden = v !== 'news';
  document.querySelectorAll('.views a, .gnav a').forEach(a => a.classList.toggle('on', a.dataset.v === v));
  if (v === 'news'){ if (!hzStarted){ hzStarted = true; hzRender(); } hzLoadNews(false); }
  else if (v === 'horizon'){ hzGauges(); netLoad(false); corrLoad(false); }
  else requestAnimationFrame(() => { try { chart?.timeScale().applyOptions({}); } catch(e){} });
}
""" + s[b:]
rep("$('hzRefresh').onclick = () => { hzLoadNews(true); hzGauges(); netLoad(true); corrLoad(true); };",
    "$('hzRefresh').onclick = () => { hzGauges(); netLoad(true); corrLoad(true); };\n$('nwRefresh').onclick = () => hzLoadNews(true);")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
