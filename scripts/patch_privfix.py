"""Run after patch_hdr2.py: bar Privacy toggles exactly once per tap (iOS double-fire guard) and shows its state (eye / eye-off, 'Hidden')."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'gnavAct._t' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70]); s = s.replace(old, new)
rep("function gnavAct(el){", "function gnavAct(el){\n  const now = performance.now(); if (gnavAct._el === el && now - (gnavAct._t || 0) < 450) return; gnavAct._el = el; gnavAct._t = now;")
rep("const gnavPriv = () => { const b = document.querySelector('#gnav [data-act=\"priv\"]'); if (b) b.setAttribute('aria-pressed', $('privBtn').getAttribute('aria-pressed') || 'false'); };",
"""const gnavPriv = () => { const b = document.querySelector('#gnav [data-act="priv"]'); if (!b) return; const on = $('privBtn').getAttribute('aria-pressed') === 'true';
  b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.querySelector('span').textContent = on ? 'Hidden' : 'Privacy';
  b.querySelector('svg').innerHTML = on ? '<path d="M3 3l18 18M10.6 6.1A10 10 0 0 1 12 6c6.4 0 10 6 10 6a17 17 0 0 1-3.2 3.8M6.5 7.6A17 17 0 0 0 2 12s3.6 6 10 6a9.6 9.6 0 0 0 4.2-.9M9.9 10a2.6 2.6 0 0 0 3.6 3.7"/>' : '<path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/>'; };""")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
