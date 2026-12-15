"""Run after patch_navfix.py: liquid-glass press & drag for the bottom bar (spring physics, lift, stretch, snap)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'function gnStep' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70]); s = s.replace(old, new)
rep("const gnPlace = el => { if (!el || !GN.offsetWidth) return; GI.style.width = el.offsetWidth + 'px'; GI.style.transform = `translateX(${el.offsetLeft}px)`; };",
r"""const GS = {x: 0, w: 0, vx: 0, vw: 0, tx: 0, tw: 0, s: 1, vs: 0, ts: 1, k: 420, z: .62, run: false, init: false, t: 0};
const gnItems = () => [...GN.querySelectorAll(':scope>a,:scope>button')];
function gnNearest(x){ let best = null, bd = 1e9; gnItems().forEach(el => { const d = Math.abs(el.offsetLeft + el.offsetWidth / 2 - x); if (d < bd){ bd = d; best = el; } }); return best; }
function gnRender(){ const st = Math.min(Math.abs(GS.vx) / 2600, .28), sx = GS.s * (1 + st), sy = GS.s * (1 - st * .35);
  GI.style.width = GS.w.toFixed(1) + 'px'; GI.style.transform = `translateX(${(GS.x - GS.w / 2).toFixed(1)}px) scale(${sx.toFixed(3)},${sy.toFixed(3)})`; }
function gnHot(){ const h = gnDrag ? gnNearest(GS.x) : null; gnItems().forEach(el => el.classList.toggle('hot', el === h));
  if (gnDrag && h && h !== gnDrag.cur){ gnDrag.cur = h; try { navigator.vibrate?.(6); } catch(_){} } }
function gnStep(t){ const dt = GS.t ? Math.min(.032, (t - GS.t) / 1000) : .016; GS.t = t;
  const k = GS.k, c = 2 * Math.sqrt(k) * GS.z, ks = 520, cs = 2 * Math.sqrt(ks) * .48;
  GS.vx += (k * (GS.tx - GS.x) - c * GS.vx) * dt; GS.x += GS.vx * dt;
  GS.vw += (k * (GS.tw - GS.w) - c * GS.vw) * dt; GS.w += GS.vw * dt;
  GS.vs += (ks * (GS.ts - GS.s) - cs * GS.vs) * dt; GS.s += GS.vs * dt;
  gnRender(); gnHot();
  const idle = Math.abs(GS.tx - GS.x) < .3 && Math.abs(GS.vx) < 4 && Math.abs(GS.tw - GS.w) < .3 && Math.abs(GS.vw) < 4 && Math.abs(GS.ts - GS.s) < .002 && Math.abs(GS.vs) < .01;
  if (idle && !gnDrag){ GS.run = false; GS.t = 0; GS.x = GS.tx; GS.w = GS.tw; GS.s = GS.ts; GS.vx = GS.vw = GS.vs = 0; gnRender(); } else requestAnimationFrame(gnStep); }
const gnGo = () => { if (!GS.run){ GS.run = true; GS.t = 0; requestAnimationFrame(gnStep); } };
const gnPlace = (el, instant) => { if (!el || !GN.offsetWidth) return; GS.tx = el.offsetLeft + el.offsetWidth / 2; GS.tw = el.offsetWidth;
  if (instant || !GS.init){ GS.x = GS.tx; GS.w = GS.tw; GS.vx = GS.vw = 0; GS.init = true; gnRender(); } else gnGo(); };""")
rep("""  gnDrag = {id: e.pointerId, cur: it}; try { GN.setPointerCapture(e.pointerId); } catch(_){}
  GN.classList.add('drag'); gnMini(false); gnPlace(it); });""",
"""  gnDrag = {id: e.pointerId, cur: it}; try { GN.setPointerCapture(e.pointerId); } catch(_){}
  GN.classList.add('drag'); GI.classList.add('lift'); GS.k = 760; GS.z = .82; GS.ts = 1.16; gnMini(false); gnPlace(it); });""")
rep("""GN.addEventListener('pointermove', e => { if (!gnDrag) return; const el = gnAt(e.clientX);
  if (el && el !== gnDrag.cur){ gnDrag.cur = el; gnPlace(el); try { navigator.vibrate?.(6); } catch(_){} } });""",
"""GN.addEventListener('pointermove', e => { if (!gnDrag) return; const r = GN.getBoundingClientRect(), half = GS.tw / 2;
  GS.tx = Math.min(Math.max(e.clientX - r.left, half + 2), r.width - half - 2); gnGo(); });""")
rep("GN.addEventListener('pointerup', e => { if (!gnDrag) return; const el = gnDrag.cur; gnDrag = null; GN.classList.remove('drag');",
    "GN.addEventListener('pointerup', e => { if (!gnDrag) return; const el = gnDrag.cur; gnDrag = null; GN.classList.remove('drag'); GI.classList.remove('lift'); GS.k = 420; GS.z = .6; GS.ts = 1; gnHot(); gnPlace(el); gnGo();")
rep("GN.addEventListener('pointercancel', () => { gnDrag = null; GN.classList.remove('drag'); gnHome(); });",
    "GN.addEventListener('pointercancel', () => { gnDrag = null; GN.classList.remove('drag'); GI.classList.remove('lift'); GS.ts = 1; gnHot(); gnHome(); });")
rep("const cur = gnDrag ? gnDrag.cur : gnActive(); gnPlace(cur);", "if (!gnDrag) gnPlace(gnActive(), true);")
rep("</style>", """@media(max-width:820px){
html.phone .gnav-ind,html.phone .gnav.drag .gnav-ind,html.phone .gnav.sync .gnav-ind{transition:background-color .28s ease,box-shadow .28s ease,top .4s,bottom .4s!important;will-change:transform,width;transform-origin:50% 50%}
html.phone .gnav-ind.lift{background:rgba(255,255,255,.07)!important;-webkit-backdrop-filter:blur(3px) saturate(220%) brightness(1.25);backdrop-filter:blur(3px) saturate(220%) brightness(1.25);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.55),inset 0 -1px 1px rgba(255,255,255,.14),inset 0 0 14px rgba(169,139,255,.28),0 10px 24px rgba(0,0,0,.45),0 0 0 .5px rgba(255,255,255,.3)!important}
html.phone .gnav>a svg,html.phone .gnav>button svg{transition:transform .32s cubic-bezier(.3,1.6,.5,1),color .2s,width .4s,height .4s}
html.phone .gnav>.hot{color:var(--ink)}html.phone .gnav>.hot svg{transform:scale(1.16);color:var(--acc-lt)}
}
</style>""")
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
