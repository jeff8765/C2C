import os
import re

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cand_data.py')
s = open(p, encoding='utf-8').read()
rep = [
    ("('Huaca del Sol', r'HUACA_DEL_SOL|MOCHE'", "('Huaca del Sol', r'HUACA'"),
    ("('Cologne Cathedral', r'COLOGNE|KOLNER_DOM'", "('Cologne Cathedral', r'COLOGNE_CATHEDRAL|KOLNER'"),
    ("('Bagan temple plain', r'BAGAN|PAGAN_TEMPLE'", "('Bagan temple plain', r'\\bBAGAN\\b|_BAGAN\\b|BAGAN_|PAGAN_TEMPLE'"),
    ("('Vijayanagara (Hampi)', r'HAMPI|VIJAYANAGAR'", "('Vijayanagara (Hampi)', r'\\bHAMPI|_HAMPI|VIJAYANAGAR'"),
    ("(\"Doge's Palace\", r'DOGE'", "(\"Doge's Palace\", r'DOGE.?S_PALACE|PALAZZO_DUCALE'"),
    ("(\"St Peter's Basilica\", r'PETER.?S_BASILICA|SAINT_PETER|ST_PETER'", "(\"St Peter's Basilica\", r'PETER.?S_BASILICA'"),
    ("('Stone Town of Zanzibar', r'ZANZIBAR'", "('Stone Town of Zanzibar', r'STONE_TOWN'"),
    ("('Event Horizon Telescope', r'EVENT_HORIZON'", "('Event Horizon Telescope', r'EVENT_HORIZON_TELESCOPE'"),
    ("('DART planetary defence test', r'\\bDART\\b|_DART|DOUBLE_ASTEROID'", "('DART planetary defence test', r'DOUBLE_ASTEROID|DART_MISSION|DART_IMPACT'"),
    ("('Red Sea-Dead Sea Water Conveyance', r'DEAD_SEA|RED_SEA'", "('Red Sea-Dead Sea Water Conveyance', r'RED_SEA.?DEAD_SEA|TWO_SEAS_CANAL'"),
    ("('HAVOC Venus cloud outpost', r'HAVOC|CLOUD_CIT'", "('HAVOC Venus cloud outpost', r'HAVOC|VENUS_CLOUD|VENUSIAN_CLOUD'"),
    ("('Enceladus Orbilander', r'ORBILANDER|ENCELADUS'", "('Enceladus Orbilander', r'ORBILANDER'"),
    ("r'RHETORIC|ORATOR|DEBAT'", "r'RHETORIC|\\bORATOR|_ORATOR|DEBAT'"),
    ("('wonder', \"Lloyd's Coffee House\", r'LLOYD')", "('wonder', \"Edward Lloyd's Coffee House (1686)\", r'LLOYD')"),
    ("('wonder', 'House of Worth', r'WORTH|COUTURE')", "('wonder', 'Chambre Syndicale de la Haute Couture (1868)', r'COUTURE')"),
    ("('wonder', 'Bramah Lock Challenge', r'BRAMAH')", "('wonder', 'Great Exhibition lock-picking contest (Hobbs, 1851)', r'LOCK_PICK|LOCKPICK|HOBBS')"),
    ("('wonder', 'Oceanix-type floating city prototype', r'FLOATING_CIT')", "('wonder', 'Floating city prototype (Busan proposal)', r'FLOATING_CIT')"),
]
for a, b in rep:
    if a not in s:
        print('MISSING', a)
    s = s.replace(a, b)
for nm in ["('Chrysler Building'", "('Seagram Building'", "('Petronas Towers'", "('Taj Mahal Palace Hotel'",
           "('Lunar far-side radio array (FARSIDE)'", "('Mercury solar power station'", "('Shah Jahan\\'s Peacock Throne'"]:
    s = re.sub(r"\n    " + re.escape(nm) + r".*", "", s)
open(p, 'w', encoding='utf-8').write(s)
print('ok')
