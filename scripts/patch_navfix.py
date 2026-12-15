"""Run after patch_tiles.py: keep the bar's highlight locked to the active item while the bar shrinks/grows."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'function gnMini' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
rep("let gnY = scrollY, gnTick = false;", """function gnMini(on){
  if (GN.classList.contains('mini') === on) return;
  GN.classList.toggle('mini', on); GN.classList.add('sync'); const t0 = performance.now();
  const step = () => { const cur = gnDrag ? gnDrag.cur : gnActive(); gnPlace(cur); if (performance.now() - t0 < 460) requestAnimationFrame(step); else GN.classList.remove('sync'); };
  requestAnimationFrame(step);
}
let gnY = scrollY, gnTick = false;""")
rep("if (y > gnY + 6 && y > 80) GN.classList.add('mini'); else if (y < gnY - 6 || y < 40) GN.classList.remove('mini');",
    "if (y > gnY + 6 && y > 80) gnMini(true); else if (y < gnY - 6 || y < 40) gnMini(false);")
rep("GN.classList.add('drag'); GN.classList.remove('mini'); gnPlace(it); });", "GN.classList.add('drag'); gnMini(false); gnPlace(it); });")
rep("</style>", "@media(max-width:820px){html.phone .gnav.sync .gnav-ind{transition:background-color .2s,top .4s,bottom .4s}}\n</style>")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
