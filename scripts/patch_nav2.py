"""Run after patch_tidy.py: network card details in a bottom sheet; narrower, more transparent bottom bar that shrinks on scroll; slide between items."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="ncSheet"' not in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
CSS = """
/* bottom sheet for network card details */
.ncsheet{position:fixed;inset:0;z-index:12;pointer-events:none}
.ncs-bg{position:absolute;inset:0;background:rgba(0,0,0,.55);opacity:0;transition:opacity .3s ease}
.ncs-panel{position:absolute;left:0;right:0;bottom:0;max-height:82vh;overflow:auto;background:var(--panel);border-top:.5px solid var(--line);padding:10px 18px calc(26px + env(safe-area-inset-bottom));transform:translateY(100%);transition:transform .38s cubic-bezier(.2,.8,.2,1);overscroll-behavior:contain}
.ncsheet.on{pointer-events:auto}.ncsheet.on .ncs-bg{opacity:1}.ncsheet.on .ncs-panel{transform:none}
.ncs-grab{width:38px;height:4px;background:#2a2d38;margin:0 auto 14px;border-radius:2px!important}
.ncs-panel .ncard{min-height:0;padding:0;background:transparent;cursor:auto}.ncs-panel .ncard::after,.ncs-panel .ninfo{display:none}
.ncs-panel .ncard .nv{font-size:28px}
@media(max-width:820px){
html.phone .gnav{width:min(320px,calc(100vw - 48px));padding:5px;background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.012)),rgba(22,18,38,.21);
 touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;
 transition:width .4s cubic-bezier(.2,.8,.2,1),padding .4s cubic-bezier(.2,.8,.2,1),bottom .4s cubic-bezier(.2,.8,.2,1)}
html.phone .gnav>a,html.phone .gnav>button{position:relative;z-index:1;background:transparent!important;box-shadow:none!important;padding:6px 2px 5px;font-size:10.5px;gap:1px;transition:padding .4s cubic-bezier(.2,.8,.2,1),color .2s ease}
html.phone .gnav a,html.phone .gnav svg{-webkit-user-drag:none}
html.phone .gnav>a>span,html.phone .gnav>button>span{display:block;max-height:14px;overflow:hidden;transition:opacity .25s ease,max-height .4s cubic-bezier(.2,.8,.2,1)}
html.phone .gnav svg{transition:width .4s,height .4s}
html.phone .gnav [aria-pressed="true"]{color:var(--ink)}html.phone .gnav [aria-pressed="true"] svg{color:var(--acc-lt)}
html.phone .gnav-ind{position:absolute;z-index:0;top:5px;bottom:5px;left:0;width:0;border-radius:22px!important;background:rgba(169,139,255,.17);box-shadow:inset 0 .5px 0 rgba(255,255,255,.2);
 transition:transform .32s cubic-bezier(.2,.8,.2,1),width .32s cubic-bezier(.2,.8,.2,1),top .4s,bottom .4s,background-color .2s;pointer-events:none}
html.phone .gnav.drag .gnav-ind{transition-duration:.14s,.14s,.4s,.4s,.2s;background:rgba(169,139,255,.28)}
html.phone .gnav.mini{width:min(230px,calc(100vw - 96px));padding:4px;bottom:calc(6px + env(safe-area-inset-bottom))}
html.phone .gnav.mini .gnav-ind{top:4px;bottom:4px}
html.phone .gnav.mini>a>span,html.phone .gnav.mini>button>span{opacity:0;max-height:0}
html.phone .gnav.mini>a,html.phone .gnav.mini>button{padding:7px 2px}
html.phone .gnav.mini svg{width:20px;height:20px}
}
"""
rep('</style>', CSS + '</style>')
rep('<nav class="gnav" id="gnav" aria-label="Pages">', '<nav class="gnav" id="gnav" aria-label="Pages">\n  <span class="gnav-ind" aria-hidden="true"></span>')
rep('<div class="toasts" id="toasts"', '<div class="ncsheet" id="ncSheet" aria-hidden="true"><div class="ncs-bg"></div><div class="ncs-panel" role="dialog" aria-label="Details"><div class="ncs-grab"></div><div class="ncard open" id="ncsBody"></div></div></div>\n<div class="toasts" id="toasts"')
rep("const c = e.target.closest('.ncard'); if (c) c.classList.toggle('open'); });", "const c = e.target.closest('.ncard'); if (c) ncOpen(c); });")
a = s.index("$('gnav').onclick = e => {"); b = s.index("$('privBtn').addEventListener('click', () => setTimeout(gnavPriv, 0));")
s = s[:a] + r"""const GN = $('gnav'), GI = GN.querySelector('.gnav-ind');
const gnActive = () => GN.querySelector('a.on');
const gnPlace = el => { if (!el || !GN.offsetWidth) return; GI.style.width = el.offsetWidth + 'px'; GI.style.transform = `translateX(${el.offsetLeft}px)`; };
const gnHome = () => gnPlace(gnActive());
function gnavAct(el){
  if (el.dataset.v){ if (location.hash !== '#' + el.dataset.v) location.hash = el.dataset.v; window.scrollTo(0, 0); }
  if (el.dataset.act === 'log'){ if (location.hash === '#horizon' || location.hash === '#news') location.hash = '#pulse'; $('logBtn2').click(); }
  if (el.dataset.act === 'priv'){ $('privBtn').click(); gnavPriv(); }
  setTimeout(gnHome, 30);
}
GN.onclick = e => { if (GN._skip){ GN._skip = false; e.preventDefault(); return; } const el = e.target.closest('a,button'); if (!el || el === GN) return; e.preventDefault(); gnavAct(el); };
let gnDrag = null;
GN.addEventListener('dragstart', e => e.preventDefault()); GN.querySelectorAll('a').forEach(a => a.setAttribute('draggable', 'false'));
const gnAt = x => { const r = GN.getBoundingClientRect(); return document.elementFromPoint(Math.min(Math.max(x, r.left + 2), r.right - 2), r.top + r.height / 2)?.closest('#gnav a, #gnav button'); };
GN.addEventListener('pointerdown', e => { const it = e.target.closest('a,button'); if (!it) return;
  gnDrag = {id: e.pointerId, cur: it}; try { GN.setPointerCapture(e.pointerId); } catch(_){}
  GN.classList.add('drag'); GN.classList.remove('mini'); gnPlace(it); });
GN.addEventListener('pointermove', e => { if (!gnDrag) return; const el = gnAt(e.clientX);
  if (el && el !== gnDrag.cur){ gnDrag.cur = el; gnPlace(el); try { navigator.vibrate?.(6); } catch(_){} } });
GN.addEventListener('pointerup', e => { if (!gnDrag) return; const el = gnDrag.cur; gnDrag = null; GN.classList.remove('drag'); GN._skip = true; setTimeout(() => GN._skip = false, 400); gnavAct(el); });
GN.addEventListener('pointercancel', () => { gnDrag = null; GN.classList.remove('drag'); gnHome(); });
GN.addEventListener('transitionend', e => { if (e.target === GN && e.propertyName === 'width') gnHome(); });
let gnY = scrollY, gnTick = false;
addEventListener('scroll', () => { if (gnTick) return; gnTick = true; requestAnimationFrame(() => { gnTick = false; const y = scrollY;
  if (!gnDrag){ if (y > gnY + 6 && y > 80) GN.classList.add('mini'); else if (y < gnY - 6 || y < 40) GN.classList.remove('mini'); }
  gnY = y; }); }, {passive: true});
addEventListener('hashchange', () => setTimeout(gnHome, 30)); addEventListener('resize', gnHome); requestAnimationFrame(gnHome); setTimeout(gnHome, 300);
/* network card bottom sheet */
const NCS = $('ncSheet');
function ncOpen(c){ $('ncsBody').innerHTML = c.innerHTML; NCS.classList.add('on'); NCS.setAttribute('aria-hidden', 'false'); }
function ncClose(){ NCS.classList.remove('on'); NCS.setAttribute('aria-hidden', 'true'); NCS.querySelector('.ncs-panel').style.transform = ''; }
NCS.querySelector('.ncs-bg').onclick = ncClose;
addEventListener('keydown', e => { if (e.key === 'Escape' && NCS.classList.contains('on')) ncClose(); });
{ const pn = NCS.querySelector('.ncs-panel'); let y0 = null;
  pn.addEventListener('touchstart', e => { y0 = pn.scrollTop <= 0 ? e.touches[0].clientY : null; }, {passive: true});
  pn.addEventListener('touchmove', e => { if (y0 == null) return; const d = e.touches[0].clientY - y0; if (d > 0){ pn.style.transition = 'none'; pn.style.transform = `translateY(${d}px)`; } }, {passive: true});
  pn.addEventListener('touchend', e => { if (y0 == null) return; const d = e.changedTouches[0].clientY - y0; y0 = null; pn.style.transition = ''; if (d > 70) ncClose(); else pn.style.transform = ''; }); }
""" + s[b:]
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
