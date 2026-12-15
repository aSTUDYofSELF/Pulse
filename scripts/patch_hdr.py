"""Run after patch_ccy.py: phone header on one line — no wrapping, source label hidden, custom compact select, no iOS focus zoom."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert '/* hdr phone */' not in s, 'already patched'
CSS = """/* hdr phone */
@media(max-width:600px){
header{flex-wrap:nowrap!important;gap:10px!important}
header .brand{flex:none}
header .live{flex-wrap:nowrap!important;gap:7px!important;white-space:nowrap}
#srcLab{display:none!important}
header .live>span:not(.dot):not(.src){font-size:13px}
header .live b{font-size:18px;min-width:0}
#ccy{-webkit-appearance:none;appearance:none;flex:none;width:auto;border-radius:0;padding:0 24px 0 10px;background:var(--field) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%238a8e99' stroke-width='1.4'/%3E%3C/svg%3E") no-repeat right 8px center/9px 6px}
}
"""
assert s.count('</style>') == 1; s = s.replace('</style>', CSS + '</style>')
a = '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'; assert s.count(a) == 1
s = s.replace(a, '<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">')
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
