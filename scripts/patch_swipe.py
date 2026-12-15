"""Run after patch_activeglass.py: swipe left/right anywhere on the page (phone) to move between Portfolio, Horizon and News."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert '/* --- page swipe --- */' not in s, 'already patched'
JS = r"""/* --- page swipe --- */
{ const ORDER = ['pulse', 'horizon', 'news'], VIEW = {pulse: 'viewPulse', horizon: 'viewHorizon', news: 'viewNews'};
  const SKIP = 'canvas,iframe,input,select,textarea,button,a,#gnav,.modal,.ncsheet,.tabs,.hz-chips,.corr-chart,.mm-chart,#lc,#tv,#pf,.tv-lightweight-charts,[data-noswipe]';
  const cur = () => { const h = location.hash.slice(1); return ORDER.includes(h) ? h : 'pulse'; };
  const hScroll = el => { for (; el && el !== document.body; el = el.parentElement){ const o = getComputedStyle(el).overflowX; if ((o === 'auto' || o === 'scroll') && el.scrollWidth > el.clientWidth + 2) return true; } return false; };
  let sw = null;
  const on = () => document.documentElement.classList.contains('phone') && innerWidth <= 820 && !document.querySelector('.modal.on, .ncsheet.on');
  addEventListener('touchstart', e => { sw = null; if (!on() || e.touches.length > 1) return; const t = e.touches[0], el = e.target;
    if (t.clientX < 16 || t.clientX > innerWidth - 16 || el.closest(SKIP) || hScroll(el)) return;
    sw = {x: t.clientX, y: t.clientY, t: performance.now(), lock: 0, v: $(VIEW[cur()])}; }, {passive: true});
  addEventListener('touchmove', e => { if (!sw) return; const t = e.touches[0], dx = t.clientX - sw.x, dy = t.clientY - sw.y;
    if (!sw.lock){ if (Math.abs(dx) < 10 && Math.abs(dy) < 10) return; sw.lock = Math.abs(dx) > Math.abs(dy) * 1.4 ? 1 : -1; if (sw.lock === 1){ sw.v.style.transition = 'none'; sw.v.style.willChange = 'transform'; } }
    if (sw.lock !== 1) return; e.preventDefault();
    const i = ORDER.indexOf(cur()), edge = (dx > 0 && i === 0) || (dx < 0 && i === ORDER.length - 1), d = edge ? dx * .15 : dx * .45;
    sw.dx = dx; sw.v.style.transform = `translateX(${d.toFixed(1)}px)`; sw.v.style.opacity = String(Math.max(.55, 1 - Math.abs(d) / 600)); }, {passive: false});
  const reset = (v, anim) => { v.style.transition = anim ? 'transform .3s cubic-bezier(.2,.8,.2,1), opacity .3s ease' : 'none'; v.style.transform = ''; v.style.opacity = '';
    setTimeout(() => { v.style.transition = ''; v.style.willChange = ''; }, 320); };
  addEventListener('touchend', e => { if (!sw) return; const S = sw; sw = null; if (S.lock !== 1) return;
    const dx = S.dx || 0, fast = Math.abs(dx) / Math.max(1, performance.now() - S.t) > .45, i = ORDER.indexOf(cur()), j = i + (dx < 0 ? 1 : -1);
    if ((Math.abs(dx) < 70 && !(fast && Math.abs(dx) > 30)) || j < 0 || j >= ORDER.length){ reset(S.v, true); return; }
    const dir = dx < 0 ? -1 : 1;
    S.v.style.transition = 'transform .16s ease-in, opacity .16s ease-in'; S.v.style.transform = `translateX(${dir * 70}px)`; S.v.style.opacity = '0';
    try { navigator.vibrate?.(8); } catch(_){}
    setTimeout(() => { reset(S.v, false); location.hash = ORDER[j]; window.scrollTo(0, 0);
      const nv = $(VIEW[ORDER[j]]); nv.style.transition = 'none'; nv.style.transform = `translateX(${-dir * 70}px)`; nv.style.opacity = '0';
      requestAnimationFrame(() => requestAnimationFrame(() => reset(nv, true))); }, 160); }, {passive: true});
  addEventListener('touchcancel', () => { if (sw && sw.lock === 1) reset(sw.v, true); sw = null; }, {passive: true});
}
/* --- phone bottom bar --- */"""
a = '/* --- phone bottom bar --- */'; assert s.count(a) == 1; s = s.replace(a, JS)
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
