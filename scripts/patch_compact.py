"""Run after patch_perf.py: Network & cycle cards as a compact 2x2 grid on narrow screens; tap a card for details."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'ncard.open' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
rep('.gnav{display:none}', """@media(max-width:600px){
.net-grid{grid-template-columns:repeat(2,minmax(0,1fr))!important;grid-auto-flow:dense}
.ncard{min-height:0;padding:10px 12px 12px;gap:3px;cursor:pointer;transition:background-color .2s ease}
.ncard .nl{font-size:12px;line-height:1.3}
.ncard .nv{font-size:20px}
.ncard .nstate{font-size:11px;padding:1px 6px}
.ncard:not(.open) .ns,.ncard:not(.open) .spark,.ncard:not(.open) .nleg,.ncard:not(.open) .nread{display:none}
.ncard.open{grid-column:1/-1;background:#0f1016}
.ncard::after{content:"";position:absolute;right:13px;bottom:12px;width:6px;height:6px;border-right:1.5px solid var(--mute);border-bottom:1.5px solid var(--mute);transform:rotate(45deg);transition:transform .2s ease}
.ncard.open::after{transform:rotate(225deg)}
.ninfo{top:9px;right:9px}
}
.gnav{display:none}""")
rep("/* --- phone bottom bar --- */", """/* --- compact network cards (narrow screens) --- */
$('netPanel').addEventListener('click', e => { if (!matchMedia('(max-width:600px)').matches || e.target.closest('.ninfo,a,button,input')) return;
  const c = e.target.closest('.ncard'); if (c) c.classList.toggle('open'); });
/* --- phone bottom bar --- */""")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
