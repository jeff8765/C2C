# copies = floor((const + R + E*1000/(T*(ws+7)))/100), R in 0..96 (4 x rand 25), min 1   (CvMapGenerator.cpp 1003-1037)
Z = {'ORB': (420, 200, 216), 'CIS': (4299, 1571, 776), 'INN': (7450, 2844, 835), 'OUT': (3245, 1104, 1622), 'TNO': (649, 206, 828)}
WS = (3, 0, 4)   # Standard, Duel, the player's Large WB map
P = [('Geostationary Arc', 'ORB', 280), ('Lagrange Point', 'CIS', 1400), ('Minimoon', 'CIS', 1400), ('Graveyard Orbit', 'CIS', 2100),
     ('Low-Energy Corridor', 'INN+OUT', 3500), ('Extinct Comet', 'INN', 2500), ('Carbonaceous Asteroid', 'INN', 2500),
     ('Earth Trojan', 'INN', 7400), ('Trojan Swarm', 'OUT', 1100), ('Centaur Planetoid', 'OUT', 1100), ('Jupiter-Family Comet', 'OUT', 1100),
     ('Scattered-Disc Object', 'TNO', 220), ('Gravitational Focus', 'TNO', 650), ('Heliopause', 'TNO', 260)]
print('%-24s %-8s %5s | %-14s %-14s %-14s' % ('resource', 'zone', 'T', 'Std E/min-max', 'Duel', 'player WB'))
for n, z, T in P:
    out = []
    for k in range(3):
        E = sum(Z[q][k] for q in z.split('+'))
        lo = max(1, (100 + E * 1000 // (T * (WS[k] + 7))) // 100)
        hi = max(1, (196 + E * 1000 // (T * (WS[k] + 7))) // 100)
        out.append('%5d %d-%d' % (E, lo, hi))
    print('%-24s %-8s %5d | %-14s %-14s %-14s' % (n, z, T, out[0], out[1], out[2]))
