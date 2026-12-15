"""Run after patch_nav2.py: market tiles on Horizon as a compact 2-column grid on narrow screens."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
assert '/* tiles 2x2 */' not in s, 'already patched'
CSS = """/* tiles 2x2 */
@media(max-width:600px){
.hz-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
.hz-tile{min-height:0;padding:10px 12px 11px}
.hz-tile span{font-size:12px;line-height:1.3}
.hz-tile b{font-size:19px;margin:1px 0}
.hz-tile small{display:block;font-size:11.5px;line-height:1.35}
.hz-tile:last-child:nth-child(odd){grid-column:1/-1}
}
"""
assert s.count('</style>') == 1; s = s.replace('</style>', CSS + '</style>')
open(p, 'w', encoding='utf-8').write(s); print('patched', p, len(s))
