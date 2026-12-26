# -*- coding: utf-8 -*-
"""Round 10: puts r10_views.js (the Strata tab and round 10's parts of the Overview, Tiles and Artwork views) into
template.html between the "strata (round 10)" and "end of round 10" markers, right after round 9's block. The first run
also makes the few hooks round 10 needs elsewhere in the page (each applied once, checked by its marker text): the tab
and its section, the switch "Show only what round 10 added", the status line, round 10 in the Overview, Tiles, Guide and
Artwork views, the header sentence and the CSS of the tile diagram. Run before assemble_page.py (as splice_r9.py).
template.html.before-r10.bak is the page before any of it."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
A = '/* ---------- strata (round 10) ---------- */'
B = '/* ---------- end of round 10 ---------- */'
END9 = '/* ---------- end of round 9 ---------- */'
P = os.path.join(HERE, 'template.html')
t = io.open(P, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
t = t.replace('\r\n', '\n')
v = io.open(os.path.join(HERE, 'r10_views.js'), encoding='utf-8').read().replace('\r\n', '\n').rstrip('\n')
assert v.startswith(A) and v.endswith(B), 'r10_views.js must start and end with its markers'
assert '</script' not in v.lower(), 'the view code must not close the script element'

# (marker that shows the hook is in, old text, new text)
HOOKS = [
    ('.s10dia{', '.lb p{color:#e7eaf0;font-size:.92rem;text-align:center}\n',
     '.lb p{color:#e7eaf0;font-size:.92rem;text-align:center}\n'
     '.s10dia{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:22px;align-items:start}\n'
     '.s10dia svg{display:block;width:100%;max-width:300px;height:auto}\n'
     '@media (max-width:640px){.s10dia{grid-template-columns:minmax(0,1fr)}}\n'),
    ('several improvements on one tile', 'cities in orbit that grow into megacities',
     'several improvements on one tile, ruled by land use, with solar panels that outshine the wind turbine, cities in orbit that grow into megacities'),
    ('id="only10"', '<button type="button" class="chip" id="only9" aria-pressed="false">Show only what round 9 added</button>',
     '<button type="button" class="chip" id="only9" aria-pressed="false">Show only what round 9 added</button><button type="button" class="chip" id="only10" aria-pressed="false">Show only what round 10 added</button>'),
    ('id="v-strata"', '  <section class="view" id="v-firmament" hidden></section>\n',
     '  <section class="view" id="v-firmament" hidden></section>\n  <section class="view" id="v-strata" hidden></section>\n'),
    ('2 to 10 only', 'var RF = 0;   /* round filter: 0 shows everything, 2 to 9 only what that round added */',
     'var RF = 0;   /* round filter: 0 shows everything, 2 to 10 only what that round added */'),
    ('overview10(C)', '    overview9(C, kindsOf)+\n', '    overview10(C)+\n    overview9(C, kindsOf)+\n'),
    ('(D.strata ? D.strata.counts.own : 0)', "[D.improvements.length + (D.firmament ? D.firmament.impr.length : 0),'tile improvements']",
     "[D.improvements.length + (D.firmament ? D.firmament.impr.length : 0) + (D.strata ? D.strata.counts.own : 0),'tile improvements']"),
    ('tiles9() + tiles10()', "if (!list.length) return (tiles8() + tiles9()) || noneR('The tile improvements');",
     "if (!list.length) return (tiles8() + tiles9() + tiles10()) || noneR('The tile improvements');"),
    ('tiles8()+tiles9()+tiles10()', "+tiles8()+tiles9();", "+tiles8()+tiles9()+tiles10();"),
    ('    art10()+', '    art9()+\n', '    art10()+\n    art9()+\n'),
    ("['GK','Strata", "['BK','Firmament: orbital cities, charters and the resources of open space'],",
     "['BK','Firmament: orbital cities, charters and the resources of open space'],['GK','Strata: several improvements per tile'],"),
    ("10:'of round 10", "9:'of round 9 about orbital cities, charters and the resources of open space'};",
     "9:'of round 9 about orbital cities, charters and the resources of open space', 10:'of round 10 about sharing a tile'};"),
    ("RF === 10 ? ' that explain", "RF === 9 ? ' that walk through the buildings of orbital cities, the charters and the resources of open space'",
     "RF === 9 ? ' that walk through the buildings of orbital cities, the charters and the resources of open space' : RF === 10 ? ' that explain how a tile is shared, who shares with whom, and the new improvements of field, road, water and space'"),
    ("[1,2,3,4,5,6,7,8,9,10].filter", "[1,2,3,4,5,6,7,8,9].filter(function(r){ return (!RF || RF === r) && inRound(D.hints, r).length; })",
     "[1,2,3,4,5,6,7,8,9,10].filter(function(r){ return (!RF || RF === r) && inRound(D.hints, r).length; })"),
    ("['strata','Strata'", "  ['firmament','Firmament',function(){ return RF && RF !== 9 ? 0 : F9B.length; }],\n",
     "  ['firmament','Firmament',function(){ return RF && RF !== 9 ? 0 : F9B.length; }],\n  ['strata','Strata',function(){ return RF && RF !== 10 ? 0 : S10.rows.length; }],\n"),
    ("(v[0] !== 'strata' || D.strata)", "].filter(function(v){ return (v[0] !== 'firmament' || D.firmament) &&",
     "].filter(function(v){ return (v[0] !== 'strata' || D.strata) && (v[0] !== 'firmament' || D.firmament) &&"),
    ("(D.strata && (!RF || RF === 10) ? D.strata.counts.own", "['tiles','Tile improvements',function(){ return R(D.improvements).length + (D.firmament && (!RF || RF === 9) ? D.firmament.impr.length : 0); }],",
     "['tiles','Tile improvements',function(){ return R(D.improvements).length + (D.firmament && (!RF || RF === 9) ? D.firmament.impr.length : 0) + (D.strata && (!RF || RF === 10) ? D.strata.counts.own : 0); }],"),
    ('strata:strataView', 'firmament:firmamentView,', 'firmament:firmamentView, strata:strataView,'),
    ("D.strata && !D.stage ? '<span><b>Round 10</b>", "document.getElementById('status').innerHTML = D.firmament && !D.stage ?",
     "document.getElementById('status').innerHTML = D.strata && !D.stage ? '<span><b>Round 10</b> '+(D.strata.installed ? 'installed '+esc(D.strata.installed) : '- written, reviewed and tested in the game; not yet installed')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+(D.strata.pending.length ? '; '+D.strata.pending.length+' of round 10 pending' : '; round 10 included')+'</span>'\n  : D.firmament && !D.stage ?"),
    ("getElementById('only10').hidden", "if (!D.firmament) document.getElementById('only9').hidden = true;\n",
     "if (!D.firmament) document.getElementById('only9').hidden = true;\nif (!D.strata) document.getElementById('only10').hidden = true;\n"),
    ("getElementById('only10').setAttribute", "  document.getElementById('only9').setAttribute('aria-pressed', String(n === 9));\n",
     "  document.getElementById('only9').setAttribute('aria-pressed', String(n === 9));\n  document.getElementById('only10').setAttribute('aria-pressed', String(n === 10));\n"),
    ("n === 10 && D.strata", "  document.getElementById('only-note').textContent = note;\n",
     "  if (n === 10 && D.strata) note = 'Showing round 10 only: '+plural(D.strata.counts.comp,'complementary improvement')+' ('+D.strata.counts.own+' new, '+D.strata.counts.live+' existing ones re-tagged), the solar ladder, the land-use marks, the guide pages and hints.';\n  document.getElementById('only-note').textContent = note;\n"),
    ("getElementById('only10').addEventListener", "document.getElementById('only9').addEventListener('click', function(){ setRF(RF === 9 ? 0 : 9); show(cur); });\n",
     "document.getElementById('only9').addEventListener('click', function(){ setRF(RF === 9 ? 0 : 9); show(cur); });\ndocument.getElementById('only10').addEventListener('click', function(){ setRF(RF === 10 ? 0 : 10); show(cur); });\n"),
]
done = 0
for mark, old, new in HOOKS:
    if mark in t: continue
    if t.count(old) != 1: raise SystemExit('hook %r: its anchor occurs %d times' % (mark, t.count(old)))
    t = t.replace(old, new); done += 1
    if mark not in t: raise SystemExit('hook %r: the marker is not in the new text' % mark)
# the view block
if A not in t:
    assert t.count(END9) == 1
    t = t.replace(END9, END9 + '\n' + A + '\n' + B)
assert t.count(A) == 1 and t.count(B) == 1
i, j = t.index(A), t.index(B) + len(B)
t = t[:i] + v + t[j:]
old = io.open(P, encoding='utf-8', newline='').read()
new = t.replace('\n', nl)
if new != old:
    io.open(P, 'w', encoding='utf-8', newline='').write(new)
    print('template.html: round-10 views spliced (%d characters), %d hooks applied now' % (len(v), done))
else:
    print('template.html: round 10 already up to date')
