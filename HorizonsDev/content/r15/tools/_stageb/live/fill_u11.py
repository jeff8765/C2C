"""Decision 21: fill the guide's INSTALLED / U11 places and SMOKE_R15 V16 from BENCH_R15 U11 (r14-tools)."""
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
    return t


g = rep(os.path.join(CONTENT, 'ROUND15_GUIDE.md'), [
    ('(INSTALLED: <pending>)', '(INSTALLED 2026-12-06 20:43)'),
    ('stages U1-U10, verdict 2026-12-06 19:30; U11: <pending>). The design paper, version 0, is',
     'stages U1-U10, verdict 2026-12-06 19:30; U11, the rivals in a real run, PASS). The design\npaper, version 0, is'),
    ('that reaches column 178 by itself will have bigger cities and launch sooner. Real launches with these values in a\n'
     'running game: U11 <pending>.',
     'that reaches column 178 by itself will have bigger cities and launch sooner. In a real run from a copy of your save\n'
     '(U11: technologies to column 180 given to every team, no other help, only the 15-turn wait shortened for the test)\n'
     'two rivals launched by the rule: seedships from cities of 13 and 14 citizens, paying 7,920 and 9,240 gold. Both\n'
     'cities were left at 3 citizens, grew back to 7 and 5 within about ten Snail turns and then grew no further in the\n'
     '36-45 turns that were left (why was not found).'),
    ('- Not tested: Word of Landfall for a computer team by the new rule (its first landfall news lay 100+ turns ahead), the\n'
     '  four rival stories (Rival Sail, The Star Is Taken, The Orphan Ship, The Last Ship): U11 <pending>.',
     '- **The four rival stories** (A Rival Sail, The Star Is Taken, The Orphan Ship, The Last Ship) fired once for each\n'
     '  player their rules name and for nobody else (U11), with the first choice\'s gifts as written. The computer players\n'
     '  always took the first choice, so the SECOND choice of each is still to be clicked by a person.\n'
     '- Not tested: Word of Landfall for a computer team by the new rule (its first landfall news lay 100+ turns ahead in\n'
     '  every bench game).'),
])
assert '<pending>' not in g
rep(os.path.join(R15, 'SMOKE_R15.md'), [
    ('- V16 [bench: part, U6; U11 pending] A rival launches', '- V16 [bench: part, U6 U11] A rival launches'),
    ('  first constants no rival launched in 95 turns, hence decision 20.)',
     '  first constants no rival launched in 95 turns, hence decision 20. U11, with them and no boost: two rivals launched,\n'
     '  from cities of 13 and 14 citizens, left at 3, back to 7 and 5 within about ten Snail turns, then no further growth\n'
     '  in the rest of the run; the four rival stories fired once per eligible player with their first-choice gifts.)\n'
     '  -> Also, when one of the four rival stories comes to YOU (A Rival Sail, The Star Is Taken, The Orphan Ship, The Last\n'
     '  Ship): take the SECOND choice -> its gift arrives as the text says (owed: the AI always took the first). Word of\n'
     '  Landfall for a computer team by the new rule is still untested.'),
])
print('ok')
