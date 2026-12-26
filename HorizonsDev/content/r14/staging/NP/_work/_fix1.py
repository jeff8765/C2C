# one-off text corrections to gen_np.py after the fact check (r14-th6); kept for the record
import io, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_np.py')
t = io.open(F, encoding='ascii').read()
PAIRS = [
    ('November and the force reached 6,000 soldiers from ten countries by February 1957.',
     'November and the force reached 6,000 soldiers by February 1957.'),
    ('patrolled in clearly marked vehicles and wrote down', 'patrolled and wrote down'),
    ('likely. In the Sinai after 1967 the observers were moved to new posts on vantage points across the "\n'
     '        "peninsula, and most of the posts on the old lines still stand in the same places.',
     'likely. After the war of 1973 eight posts were abandoned, but most still stand where they were, "\n'
     '        "and in the Sinai the observers moved to new posts on vantage points across the peninsula.'),
    ('where a battalion is kept ready to go, trained in the rules of a mission: to act with the consent of the "\n'
     '        "parties, to stay impartial and to use force only in self-defence.',
     'where a battalion is kept ready to go, trained in the rules of a mission, above all that most "\n'
     '        "missions may act only with the consent of the parties and must leave if that consent is lost.'),
    ('on 30 December 1963 a British general drew the agreed ceasefire line',
     'on 30 December 1963 General Young drew the agreed ceasefire line'),
    ('on the line, mark its edges, settle quarrels over farm fields and keep watch over the walled-off streets "\n'
     '        "of the capital.',
     'on the line and keep watch over the walled-off streets of the capital, the last divided capital "\n'
     '        "in Europe.'),
    ('into the former residence of the British High Commissioner on a ridge "\n        "south of the Old City.',
     'into the former headquarters of the British High Commissioner in "\n        "Jerusalem.'),
    ('was charged with gathering the factions in cantonments and disarming them, which the Khmer Rouge refused.',
     'was charged with gathering the factions in cantonments and disarming them, but the forces of the Khmer "\n'
     '        "Rouge were never disarmed.'),
    ('independent state. Its civil servants "\n'
     '        "supervised the ministries of the factions, its police monitored the local police, and it ran its own "\n'
     '        "radio station and its own jail, repatriated refugees and promoted human rights.',
     'independent state. It ran its own radio "\n'
     '        "station and its own jail, was charged with keeping law and order, bringing refugees home and protecting "\n'
     '        "human rights, and organised the elections.'),
    ('radio logs of the parties and, in later missions, cameras, ground "\n'
     '        "sensors and satellite images come together on its maps',
     'radio logs of the parties and, in later missions, technical sensors "\n'
     '        "come together on its maps'),
    ('South West Africa, a German colony mandated to South Africa after the First World War, waited decades for "\n'
     '        "its independence.',
     'South West Africa, administered by South Africa under a mandate that the General Assembly revoked "\n'
     '        "in 1966, waited decades for its independence.'),
    ('on the grounds of a closed naval base at Cornwallis', 'on the grounds of a closed military base at Cornwallis'),
    ('pouched rat, long-lived, native to Africa and too light to set off a mine.',
     'pouched rat, long-lived, native to Africa and, like other small animals, able to cross a minefield safely.'),
    ('where the rats learn to scratch at the scent "\n        "of explosive for a reward of food; the same rats',
     'where the rats are bred and trained; the same rats'),
]
for a, b in PAIRS:
    if a not in t:
        print('MISSING:', a[:70])
    t = t.replace(a, b)
io.open(F, 'w', encoding='ascii', newline='\n').write(t)
print('done')
