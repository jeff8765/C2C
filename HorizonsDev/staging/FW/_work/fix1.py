import io
p = 'gen.py'
s = io.open(p, encoding='ascii').read()
R = [
 ("roughly a hundred thousand times what Orca handles.", "the output of hundreds of thousands of plants like Orca."),
 ("In 2021 the Coalition for Epidemic Preparedness Innovations, an international vaccine fund founded after the West African Ebola epidemic, proposed the 100 Days Mission: to have safe and effective vaccines, tests and treatments ready within a hundred days of any new pandemic threat being identified. The Group of Seven leading economies endorsed the goal at its Carbis Bay summit that year.",
  "In June 2021 the Group of Seven leading economies, meeting at Carbis Bay, adopted the 100 Days Mission, championed by the Coalition for Epidemic Preparedness Innovations, an international vaccine fund founded after the West African Ebola epidemic: to have safe and effective vaccines, tests and treatments ready within a hundred days of any new pandemic threat being identified."),
 ("gathered scientists from a dozen countries into the C4 Rice Consortium", "gathered scientists from several countries into the C4 Rice Consortium"),
 ("A model about six metres high was shown in Petrograd in 1920", "A large model was shown in Petrograd in 1920"),
 ("a national fund from which every person would receive a lump sum on coming of age, paid for by a tax on land.", "a national fund, paid for out of the value of land, from which every person would receive a lump sum on coming of age."),
 ("the more than thousand kilometres of empty land", "more than a thousand kilometres of empty land"),
 ("eff=[('YieldChanges', yields(10)), ('CommerceChanges', commerce(0, 5)),\n       ('PropertiesAllCities'", "eff=[('YieldChanges', yields(10)),\n       ('PropertiesAllCities'"),
 ("raises happiness in every one of your cities and draws visitors from across the system.", "raises happiness in every one of your cities, yields research and culture and draws visitors from across the system."),
 ("A system-wide watch on the sky that strengthens the defences of every one of your cities.", "A watch on the sky that strengthens the defences of every one of your cities, and its survey yields research."),
 ("and the register draws visitors and gold to its home city.", "and the register draws visitors, gold and culture to its home city."),
 ("A coastal city with modern floodwalls can build it; afterwards every floodwall and ocean administration in your empire makes its city happier, safe behind the dam.",
  "Every floodwall and ocean administration in your empire makes its city happier, safe behind the dam, and the dam's works add production to their home city. It needs a coastal city with modern floodwalls."),
]
for a, b in R:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
io.open(p, 'w', encoding='ascii', newline='\n').write(s)
print('ok')
