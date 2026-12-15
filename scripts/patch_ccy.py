"""Run after patch_tapfix.py: phone header — currency select smaller and pinned to the right."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert '/* ccy phone */' not in s, 'already patched'
CSS = """/* ccy phone */
@media(max-width:600px){
header .live{flex:1;min-width:0}
#ccy{margin-left:auto;min-height:28px!important;height:28px;padding:0 22px 0 9px;font-size:13px;background-position:right 7px center;background-size:10px}
}
"""
assert s.count('</style>') == 1; s = s.replace('</style>', CSS + '</style>')
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
