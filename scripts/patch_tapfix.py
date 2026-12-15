"""Run after patch_swipe.py: a plain tap on the bottom bar always opens the tapped item (drag only when the finger moves)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'tap: it, x0:' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70]); s = s.replace(old, new)
rep("gnDrag = {id: e.pointerId, cur: it};", "gnDrag = {id: e.pointerId, cur: it, tap: it, x0: e.clientX, moved: false};")
rep("GN.addEventListener('pointermove', e => { if (!gnDrag) return;", "GN.addEventListener('pointermove', e => { if (!gnDrag) return; if (!gnDrag.moved){ if (Math.abs(e.clientX - gnDrag.x0) < 8) return; gnDrag.moved = true; }")
rep("const h = gnDrag ? gnNearest(GS.x) : null;", "const h = gnDrag ? (gnDrag.moved ? gnNearest(GS.x) : gnDrag.tap) : null;")
rep("GN.addEventListener('pointerup', e => { if (!gnDrag) return; const el = gnDrag.cur;", "GN.addEventListener('pointerup', e => { if (!gnDrag) return; const el = gnDrag.moved ? gnDrag.cur : gnDrag.tap;")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
