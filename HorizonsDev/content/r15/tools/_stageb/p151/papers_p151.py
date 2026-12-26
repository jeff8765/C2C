"""Patch 15.1 papers: the guide's "Patch 15.1" paragraph (+ the Rivals section) and SMOKE_R15 X1-X7 (r14-tools)."""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R15 = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CONTENT = os.path.dirname(R15)


def rep(p, pairs):
    t = io.open(p, encoding='utf-8', newline='').read()
    for a, b in pairs:
        assert t.count(a) == 1, (p, a[:70])
        t = t.replace(a, b)
    assert all(ord(c) < 128 for c in t)
    io.open(p, 'w', encoding='utf-8', newline='').write(t)


rep(os.path.join(CONTENT, 'ROUND15_GUIDE.md'), [
    ('save). A rival\'s launch is world news to everyone who has met it, and its ship is in your Voyages tab.',
     'save). A rival\'s launch is news only to the players who have met it (or share its team; since patch 15.1 - before, the\n'
     'line went to every player and named the civilization); its ship is in your Voyages tab, as "an unknown power" if you\n'
     'have not met its owner.'),
    ('## Removing round 15\n',
     '## Patch 15.1 (installed 2026-12-06 23:06)\n\n'
     'Seven faults from the first look at the screens (decision 24 of `content\\r15\\DECISIONS_R15.md`), fixed in Python and\n'
     'pictures only: no Type added or removed, saves load as before.\n\n'
     '- **History screen:** the title no longer runs into the leftmost of the four tabs at 1024 x 768; it is centred when\n'
     '  there is room, else set at the left, else cut with "..." (round 12\'s `HzHistory.py`).\n'
     '- **World tab:** the "Real history: ..." line wraps inside the left column (round 13\'s `HzDeepTime.py`).\n'
     '- **Voyages tab:** with the Atlas, a star label with its planet count is only placed right beside its star (else the\n'
     '  plain name stays); table cells are cut only where the text really is too wide, at every screen size; a dark player\n'
     '  colour (Rome\'s purple) is lightened for the owner\'s name, and its line and dot take the nearest colour that shows on\n'
     '  the dark chart.\n'
     '- **Rival news:** a rival\'s departure line goes only to the players who have met it (see Rivals).\n'
     '- **Eight civic buttons** of the August civics round that showed magenta squares: Autonomous Swarms, Emulated Labor,\n'
     '  Habitat Autarky, Ecosynthetic Farming, Ascendancy, Adapted Lineages, Total Archive and Closed Loop. They are not part\n'
     '  of the Horizons pack (the civics are the mod\'s own) and stay when a round is removed; to take them out:\n'
     '  `python tools\\civic_buttons_p151.py --undo`.\n\n'
     'Not yet seen on the screen after the fix: a second short look at 1024 x 768 and 1920 x 1080 is owed\n'
     '(`content\\r15\\SMOKE_R15.md`, X1-X7).\n\n'
     '## Removing round 15\n'),
])

rep(os.path.join(R15, 'SMOKE_R15.md'), [
    ('## Round 13\'s patch 13.1 - six check pictures',
     '## Patch 15.1 - what the screen must show for the seven fixes (installed 2026-12-06 23:06)\n\n'
     'Decision 24 of `DECISIONS_R15.md`. Look at each at **1024 x 768** and at **1920 x 1080**. Report as `X<n> ok` or\n'
     '`X<n> <what you saw>`.\n\n'
     '- X1 (F1, V3) Alt+Ctrl+H with all four tabs (Ledger, Book, World, Voyages) -> the title ("A History of ...") does not\n'
     '  touch the leftmost tab: centred at 1920, at 1024 set at the left or cut with "..." - never under a tab.\n'
     '- X2 (F2, V12) Voyages tab after the Atlas -> every label that carries "(N planets)" sits right beside its own star\n'
     '  (Alpha Centauri, Wolf 1061 above all); a star with no free place beside it keeps its plain name. No two labels\n'
     '  overlap.\n'
     '- X3 (F3, V13) The table with twelve ships -> at 1920 x 1080 star names and "Colony gives" cells are whole; at 1024\n'
     '  a cell is cut only where its text is really too wide, and never ends in "of ." ("Daughter World of Alpha." was\n'
     '  the fault).\n'
     '- X4 (F4, V15) A dark player colour (Rome, purple 114 / 0 / 124) -> the owner\'s name in the table is readable (a\n'
     '  lighter purple), its line and dot on the chart clearly visible on the dark plate (a magenta-like colour).\n'
     '- X5 (F5, P5) History screen, World tab -> the "Real history: ..." line stays in the left column, wrapped over two\n'
     '  rows at 1024, and does not run into the right column.\n'
     '- X6 (F6, V16) A rival you have NOT met launches a ship -> no departure message reaches you; its row in the Voyages\n'
     '  tab says "an unknown power". A rival you HAVE met -> the line names it.\n'
     '- X7 (F7, Z11) Civics screen (F3) -> Autonomous Swarms (Military), Emulated Labor (Workforce), Habitat Autarky\n'
     '  (Economy), Ecosynthetic Farming (Agriculture), Ascendancy (Power), Adapted Lineages (Society), Total Archive\n'
     '  (Education) and Closed Loop (Garbage) show painted emblems in the style of their neighbours, no magenta square.\n\n'
     '## Round 13\'s patch 13.1 - six check pictures'),
])
print('ok')
