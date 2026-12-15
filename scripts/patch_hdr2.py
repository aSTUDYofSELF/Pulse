"""Run after patch_hdr.py: phone header — BTC price on its own line under the logo, currency select right, centred."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert '/* hdr2 phone */' not in s, 'already patched'
CSS = """/* hdr2 phone */
@media(max-width:600px){
header{position:relative;flex-direction:column;align-items:flex-start!important;justify-content:center;gap:3px!important;padding-top:14px;padding-bottom:12px}
header .live{flex:none;padding-right:84px}
#ccy{position:absolute;right:max(2.5vw,16px);top:50%;transform:translateY(-50%);margin:0}
}
"""
assert s.count('</style>') == 1; s = s.replace('</style>', CSS + '</style>')
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
