import io
p = 'pd_build.py'
s = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
rep('" are trained here. Settlers and worker ships fly out from Earth by themselves: "',
    '" are trained here. Settlers and worker ships trained on Earth fly out by themselves: "')
rep('Scientific cannot be won in this "\n     "version: its "', 'Scientific cannot be won: "\n     "its "')
rep('''"Every world is on every map, in the same place. Only Earth's continents, the terrain pattern of the Moon, Venus and Mars, "
     "and the scatter of asteroids, craters and Kuiper belt objects vary.",''',
    '''"Every world is on every map, in the same place. What varies is Earth itself, the terrain pattern of the Moon, Venus and "
     "Mars, the scatter of asteroids, craters, sednoids and Kuiper belt objects, and the resources.",''')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
