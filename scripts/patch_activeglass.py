"""Run after patch_mayer.py: glassy resting state for the bottom bar's active item (matches the drag lens)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert '/* active glass */' not in s, 'already patched'
CSS = """/* active glass */
@media(max-width:820px){
html.phone .gnav-ind:not(.lift){background:linear-gradient(180deg,rgba(255,255,255,.15),rgba(255,255,255,.035) 55%,rgba(169,139,255,.07))!important;
 -webkit-backdrop-filter:blur(8px) saturate(190%) brightness(1.12);backdrop-filter:blur(8px) saturate(190%) brightness(1.12);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.42),inset 0 -.5px 0 rgba(255,255,255,.10),inset 0 0 12px rgba(169,139,255,.16),0 4px 14px rgba(0,0,0,.38),0 0 0 .5px rgba(255,255,255,.18)!important}
html.phone .gnav>a.on{color:#fff;font-weight:700;letter-spacing:.01em}
html.phone .gnav>a.on svg{color:#d9ccff!important;filter:drop-shadow(0 0 6px rgba(169,139,255,.6))}
html.phone .gnav>a:not(.on):not(.hot),html.phone .gnav>button:not([aria-pressed="true"]):not(.hot){color:rgba(232,233,236,.62)}
}
"""
assert s.count('</style>') == 1; s = s.replace('</style>', CSS + '</style>')
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
