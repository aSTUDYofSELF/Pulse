"""Run after patch_news.py: remove Horizon's Refresh button."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert 'id="hzRefresh"' in s, 'already patched'
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:60]); s = s.replace(old, new)
rep('\n    <div class="hz-controls"><button class="btn ghost small" id="hzRefresh">Refresh</button></div>', '')
rep("$('hzRefresh').onclick = () => { hzGauges(); netLoad(true); corrLoad(true); };\n", '')
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
