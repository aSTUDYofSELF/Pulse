"""Run after patch_tidy.py: light theme (#D8F2CF) with a header toggle. Generates light overrides for every hard-coded colour."""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="themeBtn"' not in s, 'already patched'
INK, MUTE, BG, PANEL = '#1F2E22', '#5E7363', '#D8F2CF', '#E6F7DF'
HEX = {'#fff': INK, '#ffffff': INK, '#000': BG, '#000000': BG, '#0b0c10': PANEL, '#15112a': '#EEF8E9', '#1a1435': '#E3F3DB',
  '#2d2350': '#B9D9AE', '#2c2448': '#B9D9AE', '#3a2b6b': '#B9D9AE', '#3a3550': '#A9CC9E', '#1c1f27': '#B9D9AE', '#1c1f26': '#CBE6C1',
  '#e3b341': '#A87B12', '#b08a3a': '#A87B12', '#f5d04c': '#A87B12', '#d4b45a': '#A87B12',
  '#5f636c': '#9FB7A2', '#4b4f5c': '#9FB7A2', '#4a4a5a': '#9FB7A2', '#2a2a33': '#A9C9A0', '#22232b': '#C3DDB9', '#2a2d38': '#A9C9A0',
  '#16171d': '#E1F2D9', '#111219': '#E1F2D9', '#17151f': '#E1F2D9', '#0f1016': '#E1F2D9', '#12141a': '#F1FBEC', '#11131a': '#CBE6C1',
  '#e8e9ec': INK, '#8a8e99': MUTE, '#c9ccd1': '#33473A', '#b7bac0': '#4C6152', '#b2b5be': '#8FA594',
  '#81c784': '#2F8A4E', '#3f8f5a': '#2F8A4E', '#e5737a': '#C2414C', '#b5545b': '#C2414C', '#9e3d3d': '#C2414C', '#e5606a': '#C2414C',
  '#a98bff': '#5A3BB0', '#b39cf0': '#5A3BB0', '#b39ddb': '#5A3BB0', '#9b74e6': '#5A3BB0', '#6f5fb0': '#5A3BB0', '#7fa7d9': '#3D6FA8'}
RGB = {(255,255,255): (31,46,34), (169,139,255): (90,59,176), (129,199,132): (47,138,78), (229,115,122): (194,65,76), (229,115,115): (194,65,76),
  (229,72,77): (194,65,76), (229,96,106): (194,65,76), (227,179,65): (168,123,18), (138,142,153): (94,115,99), (232,233,236): (31,46,34),
  (178,181,190): (94,115,99), (140,155,210): (61,111,168), (38,50,105): (90,59,176)}
def mrgba(m):
    r, g, b, a = int(m[1]), int(m[2]), int(m[3]), m[4]
    if (r, g, b) == (0, 0, 0): return m[0] if float(a) == 0 else f'rgba(40,70,45,{round(float(a)*0.45, 3)})'
    if (r, g, b) == (22, 18, 38): return 'rgba(240,250,236,.6)'
    if (r, g, b) in RGB: x = RGB[(r, g, b)]; return f'rgba({x[0]},{x[1]},{x[2]},{a})'
    return m[0]
RE_RGBA = re.compile(r'rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)')
RE_HEX = re.compile(r'#[0-9a-fA-F]{3,6}\b')
def light(v): return RE_HEX.sub(lambda m: HEX.get(m[0].lower(), m[0]), RE_RGBA.sub(mrgba, v))
# ---------- CSS overrides ----------
ce = s.index('</style>'); cs = s.index('<style>') + 7; css = re.sub(r'/\*.*?\*/', '', s[cs:ce], flags=re.S)
def parse(t, i=0):
    out, buf = [], ''
    while i < len(t):
        c = t[i]
        if c == '{':
            pre = buf.strip(); buf = ''
            if pre.startswith(('@media', '@supports')): kids, i = parse(t, i + 1); out.append(('g', pre, kids)); continue
            if pre.startswith(('@keyframes', '@font-face', '@-webkit-keyframes')):
                d = 1; i += 1
                while d: d += {'{': 1, '}': -1}.get(t[i], 0); i += 1
                continue
            j = t.index('}', i); out.append(('r', pre, t[i + 1:j])); i = j + 1; continue
        if c == '}': return out, i + 1
        buf += c; i += 1
    return out, i
ACCENT_BG = re.compile(r'background(-color)?:\s*(var\(--btc\)|var\(--down\)|#6f48cf)')
def emit(items):
    o = []
    for it in items:
        if it[0] == 'g':
            inner = emit(it[2]);
            if inner: o.append(it[1] + '{' + inner + '}')
            continue
        _, pre, body = it
        if ':root' in pre or not pre: continue
        keep_white = bool(ACCENT_BG.search(body)); decls = []
        for d in body.split(';'):
            if ':' not in d or 'url(' in d: continue
            if keep_white and re.match(r'\s*color:\s*#fff', d): continue
            n = light(d)
            if n != d: decls.append(n.strip())
        if not decls: continue
        sels = []
        for sel in pre.split(','):
            sel = sel.strip()
            sels.append(('html.light' + sel[4:]) if sel.startswith('html') else ('html.light ' + sel) if not sel.startswith('body') else 'html.light ' + sel)
        o.append(','.join(sels) + '{' + ';'.join(decls) + '}')
    return '\n'.join(o)
gen = emit(parse(css)[0])
for name, body in re.findall(r'@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)\s*\}', css):
    lb = light(body)
    if lb == body: continue
    gen += f'\n@keyframes {name}L{{{lb}}}'
    for pre, rb in re.findall(r'([^{}]+)\{([^{}]*animation[^{}]*\b' + name + r'\b[^{}]*)\}', css):
        sels = ','.join('html.light ' + x.strip() for x in pre.split(',') if x.strip() and not x.strip().startswith('@'))
        if sels and not re.match(r'\s*(\d+%|from|to)', pre): gen += f'\n{sels}{{animation-name:{name}L}}'
VARS = f"""html.light{{--bg:{BG};--panel:{PANEL};--line:#B9D9AE;--ink:{INK};--mute:{MUTE};--btc:#6F48CF;--acc-lt:#5A3BB0;--navy:rgba(90,59,176,.10);--up:#2F8A4E;--down:#C2414C;--field:#F1FBEC;color-scheme:light}}
html.light .views a.on::before{{background:#5A3BB0}}
#themeBtn{{min-width:30px;min-height:30px;padding:0;border-color:transparent!important;background:none!important;font-size:16px;line-height:1;color:var(--mute)}}#themeBtn:hover{{color:var(--ink)}}
@media(max-width:600px){{.live{{gap:6px}}#srcLab{{display:none}}}}
"""
s = s[:ce] + '\n/* ---- light theme (generated) ---- */\n' + VARS + gen + '\n' + s[ce:]
t = ', yearly change (purple) vs BTC price (white)'; assert s.count(t) == 1; s = s.replace(t, ', yearly change (purple) vs BTC price')
# ---------- early theme switch (no flash) ----------
s = s.replace('<meta charset="utf-8">', """<meta charset="utf-8">
<script>try{if(localStorage.getItem('btcTracker.v1.theme')==='light'){document.documentElement.classList.add('light');document.addEventListener('DOMContentLoaded',function(){var m=document.querySelector('meta[name=theme-color]');if(m)m.content='#D8F2CF';});}}catch(e){}</script>""", 1)
# ---------- JS chart colours ----------
a = s.rfind('<script>', 0, s.index('function showView')) + len('<script>'); app = s[a:]
def q(m):
    lit = m[0][1:-1]; l = light(lit)
    return m[0] if l == lit else f"TH({m[0]},'{l}')"
app = re.sub(r"'(#[0-9a-fA-F]{6}|rgba\([^)']*\))'", q, app)
app = re.sub(r'style="background:(#[0-9a-fA-F]{6})"', lambda m: m[0] if light(m[1]) == m[1] else f'style="background:${{TH(\'{m[1]}\',\'{light(m[1])}\')}}"', app)
app = app.replace("theme:'dark'", "theme:TH('dark','light')", 1)
app = "\nconst LIGHT = document.documentElement.classList.contains('light'), TH = (d, l) => LIGHT ? l : d;\n" + app
s = s[:a] + app
# ---------- toggle button ----------
b = '<button class="btn ghost small" id="privBtn"'; assert s.count(b) == 1
s = s.replace(b, '<button class="btn ghost small" id="themeBtn" title="Switch light / dark" aria-label="Switch light or dark theme"></button>\n      ' + b)
r = '/* --- phone bottom bar --- */'; assert s.count(r) == 1
s = s.replace(r, """/* --- theme toggle --- */
$('themeBtn').textContent = LIGHT ? '☾' : '☀';
$('themeBtn').onclick = () => { try { localStorage.setItem('btcTracker.v1.theme', LIGHT ? 'dark' : 'light'); } catch(e){} location.reload(); };
""" + r)
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s), 'generated rules:', gen.count('{'))
