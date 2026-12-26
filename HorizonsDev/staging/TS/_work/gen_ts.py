# -*- coding: ascii -*-
"""Generator for Horizons batch TS (round 7 "Tapestry"): the thread "the Song" - music and performance.

    python gen_ts.py

ONE table (TECHS, SPEC, REHOME, GP, HINTS below) holds every name, number and text of the batch. From it this script
writes, under staging\\TS:
    techs_TS.tsv, rehome_TS.tsv, gp_names_TS.tsv, hints_TS.json, art_TS.tsv,
    Modules\\Horizons\\Horizons_TS_CIV4BuildingInfos.xml,
    XML\\GameText\\Modules\\Horizons\\Horizons_TS_CIV4GameText.xml
Edit here and re-run; never hand-edit the generated files. notes_TS.md is written by hand.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TS = os.path.dirname(HERE)

EARTH = ['MAPCATEGORY_EARTH']

# cost columns of the thread's technologies (TECH_PLAN_R7.tsv / content\r7\cost_columns.tsv) and the house table
# (survey\house_cost_rule.txt): base cost of an ordinary building at that column; NW x2, WW x6.
COST_COL = {'TECH_HZ_POLYPHONY': 46, 'TECH_HZ_OPERA': 52, 'TECH_HZ_SOUND_RECORDING': 68, 'TECH_HZ_JAZZ': 72,
            'TECH_HZ_ROCK_AND_ROLL': 76, 'TECH_HZ_ELECTRONIC_MUSIC': 84, 'TECH_HZ_STREAMING_MEDIA': 92}
BASE = {46: 344, 52: 425, 68: 800, 72: 950, 76: 1130, 84: 1605, 92: 2305}
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def cost(tech, kind):
    return BASE[COST_COL[tech]] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (QF / FW pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def specs(pairs):                             # SpecialistCounts (slots)
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specs(pairs):                        # FreeSpecialistCounts
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iFreeSpecialistCount', n)])
                    for s, n in pairs])


def local_spec_commerce(pairs):               # extra commerce per specialist of a type, this city only
    return ('raw', [('LocalSpecialistCommerceChange', [('SpecialistType', 'SPECIALIST_' + s), ('CommerceChanges', commerce(*c))])
                    for s, c in pairs])


def bonus_happy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', 'BONUS_' + b), ('iHappinessChange', h)]) for b, h in pairs])


def bonus_commerce100(pairs):                 # flat commerce in hundredths per bonus the city has
    return ('raw', [('BonusCommercePercentChange', [('BonusType', 'BONUS_' + b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def gbec(pairs):                              # GlobalBuildingExtraCommerces: every building of a type the player owns
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):                            # BuildingHappinessChanges: player-wide (CvPlayer.cpp 7593-7596)
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def prereq_amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(n, double=True):
    out = [('CommerceChanges', commerce(0, 0, n))]
    if double:                                # culture doubles after 1000 years, as most core Earth wonders do
        out.append(('CommerceChangeDoubleTimes', commerce(0, 0, 1000)))
    return out


# ====================================================================================================== TECHNOLOGIES
# type: (advisor, flavours, effect, quote, quote_source, pedia, strategy, icon brief)
TECHS = [
    ('TECH_HZ_POLYPHONY', 'Polyphony', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:8;FLAVOR_RELIGION:4;FLAVOR_SCIENCE:2', '',
     '"Master Leoninus, as was said, was the best composer of organum, who made the great book of organum on the gradual '
     'and antiphoner to enlarge the divine service." - Anonymous IV',
     'Anonymous IV, De mensuris et discantu, about 1275; close translation of the Latin quoted in Wikipedia "Leonin" '
     '(magister Leoninus, secundum quod dicebatur, fuit optimus organista, qui fecit magnum librum organi de gradali et '
     'antifonario pro servitio divino multiplicando)',
     "Polyphony is music in which two or more independent voices sound at once. Singing in several parts is old and "
     "widespread - the villages of Georgia and many peoples of Africa have their own traditions - but the polyphony that "
     "could be written down grew up in the monasteries and cathedral schools of Latin Europe. The treatise Musica "
     "enchiriadis, written about 895, already gave rules for organum, in which a second voice moves alongside the "
     "plainchant. In Paris around 1200 the singers of the Notre-Dame school stretched the chant into long organa for two, "
     "three and four voices: an English writer of the thirteenth century names Leonin as their best composer of organum "
     "and Perotin as the master of four-voice works such as Viderunt and Sederunt. Voices that must meet in time forced "
     "musicians to write rhythm down, the beginning of measured notation. In the fourteenth century the Ars Nova of "
     "Philippe de Vitry and Guillaume de Machaut freed the parts further. The science of acoustics and the opera house "
     "both grew from this art of voices woven together.",
     "Opens the Choir School, cheap culture and learning for a growing city, and the Magnus Liber Organi; it leads on to "
     "Acoustics and Opera.",
     "An open medieval choirbook seen from above, with square black notes on red four-line staves and a large red initial "
     "letter. Colours: cream parchment, red, black."),
    ('TECH_HZ_OPERA', 'Opera', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:9;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', '',
     '"The Italian opera, an exotick and irrational entertainment, which has been always combated, and always has '
     'prevailed." - Samuel Johnson',
     'Samuel Johnson, Lives of the English Poets, "Hughes", 1779-1781 (Project Gutenberg ebook 9823: "...the Italian '
     'opera, an exotick and irrational entertainment, which has been always combated, and always has prevailed.")',
     "Opera is drama sung from beginning to end, with an orchestra, scenery and dance. It was born in Italy at the end of "
     "the sixteenth century, when a circle of Florentine scholars and musicians tried to recover the way the ancient "
     "Greeks had sung their tragedies. Jacopo Peri's Dafne, performed in Florence in 1598 and now mostly lost, is the "
     "first work counted as an opera; Claudio Monteverdi's L'Orfeo, written for the court of Mantua in 1607, is the "
     "oldest still regularly performed. At first opera was a court spectacle, but in 1637 the Teatro San Cassiano in "
     "Venice opened its doors to anyone who bought a ticket, and within a few years Venice had several public opera "
     "houses competing during carnival. Opera then spread across Europe: Lully made it French at the court of Louis XIV, "
     "and court ballet grew up beside it. It borrowed the painters' perspective for its scenery, and in turn gave the "
     "Romantic age its grandest stage.",
     "Brings the Court Theatre and the Ballet School, culture and artists for cities with a Theatre, and the Teatro San "
     "Cassiano, which turns a city's artists into ticket money.",
     "A Baroque proscenium arch of gilded wood with a red velvet curtain drawn half open, seen straight on. Colours: "
     "gold, deep red, black."),
    ('TECH_HZ_SOUND_RECORDING', 'Sound Recording', 'ADVISOR_SCIENCE', 'FLAVOR_CULTURE:7;FLAVOR_SCIENCE:4;FLAVOR_GOLD:2', '',
     '"Mr. Thomas A. Edison recently came into this office, placed a little machine on our desk, turned a crank, and the '
     'machine inquired as to our health..." - Scientific American, 1877',
     'Scientific American, "The Talking Phonograph", 22 December 1877, p. 384 (text: Phonozoic Text Archive, document '
     '027)',
     "Sound recording is the capture of sound in a lasting form from which it can be heard again. In 1857 the Parisian "
     "typesetter Edouard-Leon Scott de Martinville patented the phonautograph, which traced sound waves onto "
     "soot-blackened paper; it could record but not play back, and its tracings were first turned back into sound in "
     "2008. Thomas Edison found the way to play sound back in 1877, as a byproduct of his work on recording telegraph "
     "messages and telephone speech: a needle cut the vibrations of a diaphragm into tinfoil wrapped round a cylinder, "
     "and a second needle read them back. Bell's Volta Laboratory introduced wax cylinders in the 1880s, and Emile "
     "Berliner's gramophone began the change to flat discs that could be stamped by the thousand. Electrical recording "
     "with microphones came in the 1920s and practical magnetic tape in 1935. Recorded sound turned music into goods that "
     "could be bought, carried and kept, and it led directly to radio broadcasting and to films with sound.",
     "Opens the Sound Archive and the Musikverein, the National Wonder that crowns the music of your empire; it is the "
     "road to Radio and Motion Pictures.",
     "Edison's tinfoil phonograph: a grooved brass cylinder on a long screw shaft with a hand crank at one end and a small "
     "round mouthpiece above. Colours: brass, black iron, silver foil."),
    ('TECH_HZ_JAZZ', 'Jazz', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:8;FLAVOR_GOLD:3;FLAVOR_GROWTH:2', '',
     '"It is not music at all. It\'s merely an irritation of the nerves of hearing, a sensual teasing of the strings of '
     'physical passion." - Henry van Dyke',
     'Henry van Dyke (1852-1933), Princeton professor, on jazz in the 1920s; quoted in G. C. Ward and K. Burns, Jazz: A '
     'History of America\'s Music (2000), pp. 78-79 (via Wikipedia "Jazz")',
     "Jazz grew up in New Orleans around 1900, out of the blues, ragtime, brass-band marches and church music of the "
     "city's African American musicians, in a port where Caribbean, French and Spanish traditions met. Its heart is "
     "improvisation over a swinging rhythm: players invent their lines as they go and answer one another. The cornetist "
     "Buddy Bolden led one of the first bands that played it, around 1905. In 1917 the Original Dixieland Jass Band made "
     "the first jazz record, and from then on the record and the radio carried the music faster than any travelling band "
     "could. Musicians moving north in the Great Migration took it to Chicago and New York; Louis Armstrong's Hot Five "
     "recordings of the 1920s made the soloist its star, and the big bands of the swing era made it the dance music of "
     "the world. Critics called it noise and decadence; within a generation it was taught in music schools. Its rhythms, "
     "its electric guitars and its record business fed straight into rock and roll.",
     "Brings the Swing Ballroom, happiness and culture where people dance, and Preservation Hall, which keeps old "
     "masters playing for your culture.",
     "A brass cornet seen from the side, bell to the right, three valves and a small mouthpiece, on a round of night "
     "blue. Colours: gold brass, night blue."),
    ('TECH_HZ_ROCK_AND_ROLL', 'Rock and Roll', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:8;FLAVOR_GOLD:4;FLAVOR_GROWTH:2', '',
     '"If I ever got to the place where I could feel all old Arthur felt, I\'d be a music man like nobody ever saw." - '
     'Elvis Presley',
     'Elvis Presley recalling the bluesman Arthur Crudup, interview with The Charlotte Observer, 1956 (as reported by the Associated Press, 2024); quoted in Peter Guralnick, Last Train to '
     'Memphis (1994; Wikipedia "Elvis Presley" cites Guralnick 2004)',
     "Rock and roll took shape in the United States in the late 1940s and early 1950s out of African American rhythm "
     "and blues, with borrowings from country music and gospel. It was dance music with a heavy backbeat, led at first by "
     "piano or saxophone and soon by the electric guitar. The disc jockey Alan Freed spread its name on the radio in "
     "Cleveland in 1951. Rocket 88, cut in 1951 at a small studio in Memphis, and Bill Haley's Rock Around the Clock, "
     "recorded in 1954 and a hit the next year, made it a craze, and Elvis Presley, Chuck Berry, Little Richard and Fats "
     "Domino became the stars of a new market: teenagers with money of their own. They bought the cheap seven-inch "
     "single, introduced in 1949, and heard it on transistor radios and jukeboxes, while television carried it into "
     "living rooms. Crossing the Atlantic and coming back with British bands in the 1960s, rock fed the mass media and "
     "youth culture, and its amplifiers and multitrack studios opened the road to electronic music.",
     "Opens the Record Pressing Plant, which turns hit singles into gold, and Sun Studio, a fountain of great artists.",
     "A solid-body electric guitar with a red-to-orange sunburst body, white pickguard and black neck, tilted on the "
     "diagonal. Colours: red, orange, white, black."),
    ('TECH_HZ_ELECTRONIC_MUSIC', 'Electronic Music', 'ADVISOR_CULTURE', 'FLAVOR_CULTURE:7;FLAVOR_SCIENCE:3;FLAVOR_GOLD:3', '',
     '"To stubbornly conditioned ears, anything new in music has always been called noise." - Edgard Varese',
     'Edgard Varese, "The Liberation of Sound" (lectures 1936-1962, ed. Chou Wen-chung), Perspectives of New Music 5/1, '
     '1966, pp. 11-19 (via Wikipedia "Edgard Varese")',
     "Electronic music is made or shaped with electronic devices rather than with strings, reeds and drums alone. Leon "
     "Theremin built the first famous electronic instrument in 1920, played without being touched. After the Second World "
     "War two schools set out from the new tape recorder: in Paris in 1948 Pierre Schaeffer assembled musique concrete "
     "from recorded noises, and in Cologne from 1951 composers built pieces out of pure electronic tones. In 1964 Robert "
     "Moog demonstrated a modular synthesizer controlled by voltages, and smaller synthesizers and drum machines soon "
     "reached popular musicians. Microprocessors brought digital synthesizers, samplers that could store and replay any "
     "sound, and in 1983 MIDI, a common language that lets instruments and computers play together. From these tools "
     "came disco, hip hop built from turntables and samples, and the house and techno music of Chicago and Detroit in "
     "the 1980s. Electronic music made the studio itself an instrument, and sound a material to be cut, stretched and "
     "recombined.",
     "Brings the Discotheque, the Synthesizer Workshop and the Cologne Studio for Electronic Music, which raises research "
     "and culture in its city.",
     "A synthesizer seen from above: a short black and white keyboard below a panel of round knobs joined by curving "
     "orange patch cords. Colours: black, silver, orange."),
    ('TECH_HZ_STREAMING_MEDIA', 'Streaming Media', 'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_CULTURE:6;FLAVOR_GROWTH:2', '',
     '"If we could have devised an arrangement for providing everybody with music in their homes, perfect in quality, '
     'unlimited in quantity, suited to every mood, and beginning and ceasing at will..." - Edward Bellamy',
     'Edward Bellamy, Looking Backward: 2000-1887, 1888, chapter 11 (Project Gutenberg ebook 624)',
     "Streaming media is sound and video sent over a network and played as it arrives, instead of being bought on a disc "
     "or downloaded whole first. In 1888 Edward Bellamy's novel Looking Backward imagined music sent to every home by "
     "telephone; the real thing needed compression that squeezes music and film into a small stream of data, networks "
     "fast enough to carry it, and buffers that smooth over the network's hiccups. The first experiments came in the "
     "early 1990s: in 1993 a weekly talk show was distributed over the Internet and a band played live over it, and in "
     "1995 a baseball game was broadcast online. Content delivery networks of servers close to the listener, built from "
     "the late 1990s, and fast home connections made streaming practical, and in 2015 it became the largest single "
     "source of income of the American music industry. A listener now holds a whole library on demand, and the services "
     "study each taste, recommend the next song and sell straight to the viewer.",
     "Opens the Content Delivery Hub, gold and culture for networked cities, and is required for Direct Merchandising.",
     "A white play triangle inside a ring made of flowing sound waves. Colours: bright teal and white on dark blue."),
]

# ====================================================================================================== BUILDINGS
# key = Type without BUILDING_; kind REG / NW / WW. gates / eff = ordered (tag, value) lists.
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ ordinary buildings
B(key='HZ_CHOIR_SCHOOL', kind='REG', name='Choir School', tech='TECH_HZ_POLYPHONY', adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 1, 2)), ('SpecialistCounts', specs([('ARTIST', 1)]))],
  gp=None, props=[('EDUCATION', 4)], flav=[('CULTURE', 5), ('SCIENCE', 2)], conquest=70,
  effect='+2 culture, +1 research, an artist slot, +4 education',
  pedia="A choir school trains children to sing the daily services of a cathedral or a great church and teaches them "
        "their letters at the same time. Song schools are recorded in England from the early Middle Ages, and by the "
        "twelfth century most cathedrals of Latin Europe kept one: the choristers learned the chant by heart, then the "
        "new art of singing in several parts, and Latin grammar besides. Many later grammar schools grew out of them, "
        "and generations of musicians began as choirboys - Joseph Haydn at St. Stephen's in Vienna, Franz Schubert in "
        "the imperial court chapel. Several choir schools founded in the Middle Ages still teach and sing today, and the "
        "sound of trained young voices in a stone church has hardly changed in eight hundred years.",
  strategy="A cheap early source of culture and education with a little research; build it wherever a city should "
           "grow into a centre of learning.",
  icon="A boy chorister in a white surplice over a red cassock, singing from an open choirbook held in both hands, "
       "seen to the waist. Warm candle light, stone arch behind.")

B(key='HZ_COURT_THEATRE', kind='REG', name='Court Theatre', tech='TECH_HZ_OPERA', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('Bonus', 'BONUS_FURNITURE'), ('PrereqInCityBuildings', blist(['BUILDING_THEATRE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)), ('SpecialistCounts', specs([('ARTIST', 1)]))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 2)], flav=[('CULTURE', 6), ('GROWTH', 2)], conquest=65,
  effect='+3 culture, +1 happiness, an artist slot, +1 Great Artist point, +2 tourism; needs a Theatre and Furniture',
  pedia="Before opera had a public, it had princes. The courts of Baroque Europe built theatres inside their palaces, "
        "where painted scenery in perspective slid in grooves and machinery beneath the stage could change a forest "
        "into a palace while the audience watched. The Teatro Farnese in Parma, opened in 1628, was built for court "
        "spectacle; the theatre of Drottningholm Palace near Stockholm, finished in 1766, is one of the few in Europe "
        "that still plays with its original stage machinery. A court theatre was a display of power as much as of art: "
        "the ruler sat in the best place, and composers, singers, dancers and scene painters were kept on the court's "
        "payroll to fill it with wonders for every wedding, birthday and visiting prince.",
  strategy="Adds culture, happiness and an artist to a city that already has a Theatre; the Ballet School and the "
           "Musikverein build on it.",
  icon="The interior of a small gilded Baroque palace theatre seen from the stalls: painted wings in perspective "
       "receding towards a painted garden backdrop, candle footlights. Colours: gold, sky blue, cream.")

B(key='HZ_BALLET_SCHOOL', kind='REG', name='Ballet School', tech='TECH_HZ_OPERA', adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_COURT_THEATRE', 'BUILDING_OPERA_HOUSE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)), ('SpecialistCounts', specs([('ARTIST', 2)]))],
  gp=None, props=[('EDUCATION', 4)], flav=[('CULTURE', 5), ('GROWTH', 2)], conquest=65,
  effect='+2 culture, +1 happiness, two artist slots, +4 education; needs a Court Theatre or an Opera House',
  pedia="Ballet grew up in the courts of Italy and France as dancing for noble amateurs; the Ballet Comique de la Reine, "
        "staged in Paris in 1581, is often counted as the first ballet. Louis XIV, who danced in court ballets himself, "
        "founded a Royal Academy of Dance in 1661, and in 1713 the dancers of the Paris Opera were given a school of "
        "their own, one of the oldest ballet schools still at work. The imperial school of Saint Petersburg followed in "
        "1738. Such schools took children young and trained them for years in a strict daily discipline of positions "
        "and steps, so that professional dancers replaced courtiers on the stage. Ballet and opera shared houses, "
        "orchestras and audiences, and many operas still stop for a ballet.",
  strategy="Two artist slots, education and a little happiness for a city with a Court Theatre or an Opera House.",
  icon="A young dancer in a pale practice dress at a wooden barre in a tall bright rehearsal room, one leg raised in "
       "an arabesque. Colours: pale pink, honey wood, white light.")

B(key='HZ_SOUND_ARCHIVE', kind='REG', name='Sound Archive', tech='TECH_HZ_SOUND_RECORDING', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 3)), ('BonusCommercePercentChanges', bonus_commerce100([('PHONOGRAPHS', (0, 100, 100))]))],
  gp=None, props=[('EDUCATION', 6)], flav=[('CULTURE', 5), ('SCIENCE', 4)], conquest=70,
  effect='+3 culture, +2 research, +1 research and +1 culture with Phonographs, +6 education',
  pedia="Once sound could be recorded, it could be collected. In 1899 the Academy of Sciences in Vienna founded the "
        "Phonogrammarchiv, the first archive created to record and keep sound, and a Berlin archive followed in 1900; "
        "expeditions carried phonographs to record languages, songs and stories that had never been written down. "
        "National libraries and broadcasters later built sound archives of their own, keeping speeches, concerts, folk "
        "music and the voices of the dead. An archive has to fight decay: wax cylinders crack, tape sheds its coating, "
        "and every format needs a machine to play it, so archivists copy the old onto the new again and again. Their "
        "shelves hold the memory of the first century that could hear itself.",
  strategy="Research, culture and education from recorded sound, and more of both where the city has Phonographs.",
  icon="Tall grey steel shelves of labelled cylinder boxes and record sleeves, with an old phonograph horn on a reading "
       "table in front. Colours: grey steel, brown cardboard, brass.")

B(key='HZ_SWING_BALLROOM', kind='REG', name='Swing Ballroom', tech='TECH_HZ_JAZZ', adv='ADVISOR_CULTURE',
  sizes=(2, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_DANCE_HALL', 'BUILDING_NIGHT_CLUB']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(2, 0, 3)),
       ('BonusHappinessChanges', bonus_happy([('BRASS_INSTRUMENTS', 1), ('WOODWIND_INSTRUMENTS', 1)])),
       ('SpecialistCounts', specs([('ARTIST', 1)]))],
  gp=None, props=[], flav=[('CULTURE', 5), ('GROWTH', 4)], conquest=70,
  effect='+2 happiness (+1 each with Brass and Woodwind Instruments), +3 culture, +2 gold, an artist slot; needs a Dance Hall or Night Club',
  pedia="In the swing era of the 1930s and 1940s jazz was the dance music of America, and its temples were huge "
        "ballrooms where big bands played all night for thousands of dancers. The most famous, the Savoy Ballroom in "
        "Harlem, opened in 1926 and filled a whole block of Lenox Avenue; it had two bandstands so that the music never "
        "stopped and could hold up to four thousand people. There Chick Webb's house band, with the teenage Ella "
        "Fitzgerald as its singer, took on visiting orchestras in battles of the bands, and the Lindy Hop grew up on "
        "its sprung floor. Broadcasts from the ballrooms carried the bands across the country at night. The Savoy "
        "closed in 1958, when dancing had moved on to smaller clubs and to rock and roll.",
  strategy="Happiness and culture where people already dance, more with brass and woodwind instruments in the city.",
  icon="A big band on a raised bandstand of shining brass, with couples swinging on a polished floor below under a "
       "glittering chandelier. Colours: pink and gold, black and white.")

B(key='HZ_RECORD_PRESSING_PLANT', kind='REG', name='Record Pressing Plant', tech='TECH_HZ_ROCK_AND_ROLL',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_PLASTIC'),
         ('PrereqOrBuildings', blist(['BUILDING_FACTORY', 'BUILDING_MANUFACTURING_DISTRICT']))],
  eff=[('CommerceChanges', commerce(4, 0, 2)), ('BonusCommercePercentChanges', bonus_commerce100([('HIT_SINGLES', (200, 0, 200))]))],
  gp=None, props=[('AIR_POLLUTION', 3)], flav=[('GOLD', 5), ('CULTURE', 3)], conquest=70,
  effect='+4 gold, +2 culture, +2 gold and +2 culture with Hit Singles, +3 air pollution; needs power, Plastic and a Factory',
  pedia="A record is not recorded one at a time but stamped. From the master recording a metal negative is made, and "
        "in a pressing plant a hydraulic press squeezes a hot lump of record compound between two such stampers, one "
        "for each side, together with the paper labels; seconds later a finished disc comes out to be trimmed. Shellac "
        "was the material of the old 78s; vinyl, introduced in 1948, was lighter and quieter and made possible the "
        "long-playing album and, from 1949, the cheap seven-inch single. In the 1950s and 1960s pressing plants ran day "
        "and night to keep up with the hits of rock and roll, and sales of singles became the measure of a song's "
        "success in the charts.",
  strategy="An industrial money-maker for a factory city, worth more once your empire has Hit Singles.",
  icon="A hydraulic record press with a fresh black vinyl disc on its lower plate, its red paper label still steaming, "
       "a stack of finished records beside it. Colours: black vinyl, red label, steel grey.")

B(key='HZ_DISCOTHEQUE', kind='REG', name='Discotheque', tech='TECH_HZ_ELECTRONIC_MUSIC', adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1),
         ('PrereqOrBuildings', blist(['BUILDING_NIGHT_CLUB', 'BUILDING_CASINO', 'BUILDING_DIVE_BAR', 'BUILDING_GALACTIC_CANTINA']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(4, 0, 3)), ('BonusHappinessChanges', bonus_happy([('HIT_SINGLES', 1)])),
       ('SpecialistCounts', specs([('ARTIST', 1)]))],
  gp=None, props=[('CRIME', 3)], flav=[('GOLD', 4), ('CULTURE', 4), ('GROWTH', 3)], conquest=70,
  effect='+2 happiness (+1 with Hit Singles), +4 gold, +3 culture, an artist slot, +3 crime; needs power and a Night Club or similar',
  pedia="A discotheque - French for a record library - is a club where people dance to recorded music chosen and mixed "
        "by a disc jockey instead of to a live band. Such clubs were mostly a French invention of the 1940s and spread "
        "through Europe and America in the 1960s. In the 1970s they gave their name to disco, a dance music of steady, "
        "driving beats, lush strings and more and more synthesizers, and disc jockeys learned to blend one record into "
        "the next so that the dancing never stopped. In the 1980s house music in Chicago and techno in Detroit were "
        "made largely with drum machines and synthesizers for the dancers of such clubs. The light shows, the huge "
        "sound systems and the long extended mixes were all made for the discotheque.",
  strategy="Gold, culture and happiness for a lively city with a Night Club or similar venue, at the price of a little "
           "crime.",
  icon="A mirror ball above a lit dance floor of coloured squares, beams of light crossing the dark. Colours: magenta, "
       "violet, silver.")

B(key='HZ_SYNTHESIZER_WORKSHOP', kind='REG', name='Synthesizer Workshop', tech='TECH_HZ_ELECTRONIC_MUSIC',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_MICROCHIPS')],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 2, 3)),
       ('SpecialistCounts', specs([('ENGINEER', 1), ('ARTIST', 1)]))],
  gp=None, props=[], flav=[('SCIENCE', 4), ('CULTURE', 4), ('PRODUCTION', 2)], conquest=70,
  effect='+2 production, +2 research, +3 culture, an engineer and an artist slot; needs power and Microchips',
  pedia="The synthesizer builds sounds from electric oscillators, filters and amplifiers instead of from vibrating "
        "strings or air. Robert Moog in New York State and Don Buchla in California built the first modular "
        "synthesizers in the mid-1960s: cabinets of modules joined by patch cords and controlled by voltages from a "
        "keyboard or a sequencer. Smaller, cheaper instruments followed in the 1970s, and from the late 1970s "
        "microprocessors gave them memory for sounds, several voices at once and, in 1983, the MIDI standard that lets "
        "any instrument talk to any other or to a computer. Many of the makers began as small workshops of engineers "
        "who were also musicians, soldering circuits by hand and listening to every new design before it was sold.",
  strategy="Production, research and culture together, with room for an engineer and an artist; it needs Microchips "
           "and opens the Cologne studio.",
  icon="A workbench with an open synthesizer cabinet, its rows of knobs and tangled patch cords, a soldering iron and "
       "an oscilloscope showing a sine wave. Colours: walnut wood, black panel, green screen.")

B(key='HZ_CONTENT_DELIVERY_HUB', kind='REG', name='Content Delivery Hub', tech='TECH_HZ_STREAMING_MEDIA',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_COMPUTER_NETWORK', 'BUILDING_CLOUD_SERVER']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(5, 0, 4)),
       ('BonusHappinessChanges', bonus_happy([('HIT_SINGLES', 1), ('HIT_MOVIES', 1)]))],
  gp=None, props=[], flav=[('GOLD', 6), ('CULTURE', 4)], conquest=70,
  effect='+5 gold, +4 culture, +1 happiness (+1 each with Hit Singles and Hit Movies); needs power and a Computer Network or Cloud Server',
  pedia="When millions of people want the same song or film at once, sending every copy from one distant server would "
        "choke the network. From the late 1990s content delivery networks placed copies of popular material on servers "
        "close to the listeners, in data centres at the junctions of the Internet and inside the networks of the "
        "providers themselves. Each request goes to the nearest copy, so a film starts in seconds and a new hit can be "
        "played by a whole country on the evening it appears. These quiet halls of servers, cooling fans and fibre are "
        "where streaming media actually lives, and they carry a large share of all the traffic on the Internet.",
  strategy="Gold, culture and happiness for a networked city, more with hit records and films in the empire.",
  icon="A row of black server racks with blinking blue lights in a cool data hall, bright fibre cables running "
       "overhead in a yellow tray. Colours: black, electric blue, yellow.")

# ------------------------------------------------------------------ World Wonders
B(key='HZ_MAGNUS_LIBER_ORGANI', kind='WW', name='Magnus Liber Organi', tech='TECH_HZ_POLYPHONY', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CHOIR_SCHOOL']))],
  eff=culture(6) + [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_CHOIR_SCHOOL', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 4)], flav=[('CULTURE', 7), ('RELIGION', 2)], nuke=False,
  effect='+6 culture (doubles), +2 Great Artist points, +1 happiness from every Choir School of the owner, +10 education; needs a Choir School',
  pedia="The Magnus Liber Organi, the Great Book of Organum, was the repertory of polyphonic music sung at the cathedral "
        "of Notre-Dame in Paris around 1200. An English writer known as Anonymous IV, about 1275, says that Master "
        "Leonin made the great book of organum for the gradual and the antiphoner, to enlarge the divine service, and "
        "that Perotin later shortened it, wrote better sections for it, and added four-voice works such as Viderunt and "
        "Sederunt. The original book is lost; its music survives in later copies, the largest now in Florence and one "
        "from St Andrews in Scotland, and old catalogues name many more that once stood in churches across Europe. It "
        "is one of the earliest great collections of polyphony, and for a century it was the model of how to write "
        "music for several voices.",
  strategy="Culture and Great Artists early, and every Choir School you own makes its city a little happier.",
  icon="A huge open choirbook of the thirteenth century on a carved lectern, its pages full of square black notes on red "
       "staves and a gilded initial. Colours: parchment, red, gold.",
  splash="Inside the new Gothic choir of Notre-Dame de Paris around 1200: singers in white surplices gather round a giant "
         "choirbook on a lectern, one cantor pointing at the notes, while coloured light falls from tall windows on the "
         "stone columns.")

B(key='HZ_TEATRO_SAN_CASSIANO', kind='WW', name='Teatro San Cassiano', tech='TECH_HZ_OPERA', adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_THEATRE']))],
  eff=[('CommerceChanges', commerce(4, 0, 5)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('SpecialistCounts', specs([('ARTIST', 2)])),
                    ('LocalSpecialistCommerceChanges', local_spec_commerce([('ARTIST', (2,))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 8)], flav=[('CULTURE', 6), ('GOLD', 4)], nuke=False,
  effect='+5 culture (doubles), +4 gold, two artist slots, +2 gold per artist in the city, +2 Great Artist points, +8 tourism; needs a Theatre',
  pedia="Until 1637 opera was a private pleasure of princes. In that year the Teatro San Cassiano in Venice, a theatre "
        "of the Tron family near the Rialto, staged the opera Andromeda and sold its seats to anyone who could pay: it "
        "was the first public opera house in the world. The theatre already had tiers of boxes, which noble families "
        "rented by the season, while the paying crowd filled the floor below. The idea succeeded at once; within a few "
        "years Venice had several opera houses competing for singers and audiences during carnival, and Monteverdi "
        "wrote his last operas for that public. Opera had become a business and a city's pride. The theatre has long "
        "since vanished, but its model of boxes, tickets and seasons shaped opera houses everywhere.",
  strategy="Every artist working in its city also earns gold; build it in a culture city with many artists.",
  icon="The horseshoe of a small Venetian opera house: five tiers of candle-lit wooden boxes facing a lit stage with "
       "painted sea scenery. Colours: dark wood, gold candlelight, blue sea.",
  splash="Carnival night in Venice in 1637: masked crowds with lanterns cross a small bridge over a canal to the doors of "
         "the Teatro San Cassiano; through the open doors the candle-lit boxes and a stage with a painted sea and a "
         "chained Andromeda are glimpsed.")

B(key='HZ_PRESERVATION_HALL', kind='WW', name='Preservation Hall', tech='TECH_HZ_JAZZ', adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('iPrereqPopulation', 7), ('PrereqOrBuildings', blist(['BUILDING_HZ_SWING_BALLROOM', 'BUILDING_JAZZ_CLUB']))],
  eff=culture(8) + [('FreeSpecialistCounts', free_specs([('ARTIST', 2)])),
                    ('BonusHappinessChanges', bonus_happy([('BRASS_INSTRUMENTS', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 10)], flav=[('CULTURE', 7), ('GROWTH', 2)], nuke=False,
  effect='+8 culture (doubles), two free artists, +1 happiness with Brass Instruments, +2 Great Artist points, +10 education, +10 tourism; needs a Swing Ballroom or Jazz Club',
  pedia="Preservation Hall is a small, plain room on St. Peter Street in the French Quarter of New Orleans that became a "
        "music venue in 1961 to give the city's traditional jazz a home. By then the music New Orleans had given the "
        "world was out of fashion in its own birthplace, and many of the men and women who had played it in its first "
        "decades were old, poor and without work. The tuba player Allan Jaffe and his wife, who took the hall over in "
        "September 1961, hired musicians aged from their sixties to their nineties and paid them to play every night: "
        "no alcohol, no amplification, no advertising, only the music. From 1963 its bands toured the world. Its "
        "foundation still teaches young players, and the hall has become a pilgrimage for lovers of jazz.",
  strategy="Two free artists, lasting culture and education: a home for your old masters in a city that already swings.",
  icon="A weathered wooden door with a faded hand-painted sign, an old brass horn hanging on the wall beside it, in the "
       "warm light of a French Quarter street. Colours: faded brown, brass, lamp yellow.",
  splash="Inside a small bare room with peeling walls and wooden benches, a band of elderly musicians - trumpet, "
         "clarinet, trombone, banjo, piano and drums - plays for listeners crowded on the floor and standing at the "
         "back, under one hanging lamp.")

B(key='HZ_SUN_STUDIO', kind='WW', name='Sun Studio', tech='TECH_HZ_ROCK_AND_ROLL', adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('iPrereqPopulation', 7),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_RECORD_PRESSING_PLANT', 'BUILDING_RECORDING_STUDIO']))],
  eff=culture(6) + [('iGreatPeopleRateModifier', 25), ('FreeSpecialistCounts', free_specs([('CELEBRITY', 2)]))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 8)], flav=[('CULTURE', 7), ('GOLD', 2)], nuke=False,
  effect='+6 culture (doubles), +3 Great Artist points, +25 percent great people in the city, two free celebrities, +8 tourism; needs a Record Pressing Plant or Recording Studio',
  pedia="Sun Studio is a small recording studio at 706 Union Avenue in Memphis, Tennessee, opened by the radio engineer "
        "Sam Phillips on 3 January 1950 as the Memphis Recording Service. Phillips recorded anyone who would pay, and "
        "the blues musicians he admired - Howlin' Wolf and B.B. King among them - and in 1951 Jackie Brenston and his "
        "Delta Cats, with Ike Turner's band, cut Rocket 88 there, often called the first rock and roll record. In 1954 "
        "a young truck driver named Elvis Presley made his first records for Phillips's Sun label; Johnny Cash, Carl "
        "Perkins, Jerry Lee Lewis and Roy Orbison followed. Phillips moved to a larger studio in 1959, but the room on "
        "Union Avenue was reopened in 1987 and records and receives visitors again.",
  strategy="A talent factory: more Great Artists and great people of every kind from its city, and two celebrities "
           "to spend.",
  icon="A small brick corner building with a curved shop window and a bright yellow sun sign with rays, on a sunny "
       "Memphis street. Colours: red brick, yellow, sky blue.",
  splash="A cramped 1950s recording room with acoustic ceiling tiles: a young singer with an acoustic guitar, a guitarist "
         "and a bass player play into one microphone, while behind the control-room glass an engineer leans over a "
         "tape machine.")

B(key='HZ_COLOGNE_ELECTRONIC_STUDIO', kind='WW', name='Cologne Studio for Electronic Music', tech='TECH_HZ_ELECTRONIC_MUSIC',
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 3),
  gates=[('iPrereqPopulation', 7), ('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SYNTHESIZER_WORKSHOP']))],
  eff=culture(6) + [('CommerceModifiers', commerce(0, 10, 10)), ('SpecialistCounts', specs([('ARTIST', 1), ('SCIENTIST', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 6), ('SCIENCE', 5)], nuke=False,
  effect='+6 culture (doubles), +10 percent research and culture, an artist and a scientist slot, +2 Great Artist points, +6 tourism; needs power and a Synthesizer Workshop',
  pedia="The Studio for Electronic Music of the radio in Cologne, later the WDR, was the first studio of its kind in the "
        "world. It dates its founding to 18 October 1951, when the radio's director approved it after a meeting of the "
        "composer Herbert Eimert, the phonetician Werner Meyer-Eppler, Robert Beyer and the engineer Fritz Enkel. Its "
        "composers built music out of the purest electronic sounds - sine tones from laboratory generators - recorded "
        "and cut together on tape. Karlheinz Stockhausen made his two Electronic Studies there in 1953 and 1954 and "
        "then Gesang der Junglinge (1955-56), which blends a boy's singing voice with electronic sound. Composers from "
        "many countries came to work in it, and its methods passed into the synthesizer and the recording studio.",
  strategy="Raises both research and culture in its city: build it where scientists and artists already work.",
  icon="A wall of grey laboratory sine-wave generators with dials and switches, a tape recorder with spinning reels "
       "below. Colours: grey enamel, black dials, brown tape.",
  splash="A 1950s radio studio room lined with grey electronic generators and filters, reels of tape hanging from a "
         "rack; a composer in shirt sleeves splices tape at a table while a technician turns a dial and a loudspeaker "
         "stands on a tripod.")

# ------------------------------------------------------------------ National Wonder (capstone of the thread)
CROWNED = ['BUILDING_HZ_CHOIR_SCHOOL', 'BUILDING_HZ_COURT_THEATRE', 'BUILDING_HZ_BALLET_SCHOOL', 'BUILDING_HZ_SOUND_ARCHIVE',
           'BUILDING_HZ_SWING_BALLROOM', 'BUILDING_HZ_DISCOTHEQUE']
B(key='HZ_MUSIKVEREIN', kind='NW', name='Musikverein', tech='TECH_HZ_SOUND_RECORDING', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 0, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqAmountBuildings', prereq_amount([('BUILDING_HZ_CHOIR_SCHOOL', 3), ('BUILDING_HZ_COURT_THEATRE', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 8)), ('SpecialistCounts', specs([('ARTIST', 3)])),
       ('GlobalBuildingExtraCommerces', gbec([(b, (0, 0, 1)) for b in CROWNED]))],
  gp=('UNIT_ARTIST', 2), props=[('EDUCATION', 8), ('TOURISM', 6)], flav=[('CULTURE', 8)], nuke=False,
  effect='+8 culture, three artist slots, +2 Great Artist points, +8 education, +6 tourism; +1 culture on every Choir School, Court Theatre, Ballet School, Sound Archive, Swing Ballroom and Discotheque of the owner; needs three Choir Schools and two Court Theatres',
  pedia="The Musikverein in Vienna is the house of the Gesellschaft der Musikfreunde, the Society of Friends of Music, "
        "founded in 1812 to promote music in all its forms. The society gave concerts, founded the Vienna Conservatory, "
        "formed a great choir and gathered one of the leading music archives of the world; Brahms was among its "
        "directors. Its building, designed by Theophil Hansen on land the emperor granted beside the new Ringstrasse, "
        "opened on 6 January 1870. The Great Hall, called the Golden Hall, is a tall narrow box of plaster, wood and "
        "gilding whose warm sound is counted among the finest of any concert hall, though Hansen had no science of "
        "acoustics to guide him. The Vienna Philharmonic has played there since it opened, and its New Year's Concert is "
        "heard around the world.",
  strategy="The crown of the Song: once you own enough Choir Schools and Court Theatres, it adds culture to every music "
           "building of the thread across your empire.",
  icon="The Golden Hall of the Musikverein: a long gilded shoebox hall with rows of golden caryatids, crystal "
       "chandeliers and an organ behind the orchestra. Colours: gold, cream, red seats.",
  splash="The New Year's Concert in the Golden Hall in Vienna: an orchestra in tails beneath an organ front, the gilded "
         "caryatids and coffered ceiling glowing, flowers along the stage and a packed audience under crystal "
         "chandeliers.")

# ====================================================================================================== RE-HOMES
# (Type, kind, old tech, new tech, why + verdict of tools\rehome_check.py run on 2026-11-14)
REHOME = [
    ('BUILDING_OPERA_HOUSE', 'building', 'TECH_REALISM', 'TECH_HZ_OPERA',
     'an opera house IS the subject of Opera (Venice 1637); rehome_check: column 67 -> 52, EARLIER by 15, nothing stranded; '
     'iCost 770 was set for column 67 - SAFE-EARLIER'),
    ('BUILDING_JAZZ_CLUB', 'building', 'TECH_ELECTRONICS', 'TECH_HZ_JAZZ',
     'the jazz club is the working place of Jazz; rehome_check: column 75 -> 72, EARLIER by 3, nothing stranded - SAFE-EARLIER'),
    ('BUILDING_RECORDING_STUDIO', 'building', 'TECH_MASS_MEDIA', 'TECH_HZ_SOUND_RECORDING',
     'a recording studio is the workplace of Sound Recording; rehome_check: column 77 -> 68.5, EARLIER by 8.5, nothing '
     'stranded; it still waits for its Broadcast Tower (column 70) and Modern Offices - SAFE-EARLIER'),
    ('BUILDING_RECORD_STORE', 'building', 'TECH_ELECTRONICS', 'TECH_HZ_SOUND_RECORDING',
     'a shop that sells recordings exists because of Sound Recording; rehome_check: column 75 -> 68.5, EARLIER by 6.5, '
     'nothing stranded - SAFE-EARLIER'),
    ('BUILDING_FACTORY_PHONOGRAPHS', 'building', 'TECH_ASSEMBLY_LINE', 'TECH_HZ_SOUND_RECORDING',
     'the phonograph is the machine of Sound Recording; rehome_check: column 65 -> 68.5, LATER by 3.5, nothing stranded '
     '(Phonographs from 68.5 instead of 65) - SAFE-LATER'),
    ('BUILDING_ROCK_N_ROLL', 'building', 'TECH_ELECTRONICS', 'TECH_HZ_ROCK_AND_ROLL',
     'the live Rock N Roll wonder (source of Hit Singles) IS the subject of Rock and Roll; rehome_check: column 75 -> 76.5, '
     'LATER by 1.5, nothing stranded - SAFE-LATER'),
    ('BUILDING_INTERNET_RADIO_STATION', 'building', 'TECH_CLOUD_COMPUTING', 'TECH_HZ_STREAMING_MEDIA',
     'internet radio is streamed audio; rehome_check: column 89 -> 92.5, LATER by 3.5, nothing stranded - SAFE-LATER'),
    ('UNIT_HZ_TOURING_BAND', 'unit', 'TECH_ELECTRONICS', 'TECH_HZ_ROCK_AND_ROLL',
     'the round-4 Touring Band (batch QP) is the rock band on the road; rehome_check: column 75 -> 76.5, LATER by 1.5, '
     'nothing stranded (upgrade from Circus Caravan unaffected) - SAFE-LATER'),
]

# ====================================================================================================== GREAT PEOPLE
GP = [
    ('UNIT_ARTIST', 'Leonin', 'fl. about 1150-1201; Paris, named by Anonymous IV as the best composer of organum (Magnus Liber Organi)'),
    ('UNIT_ARTIST', 'Guillaume de Machaut', 'about 1300-1377; French poet-composer of the Ars Nova, Messe de Nostre Dame'),
    ('UNIT_ARTIST', 'Claudio Monteverdi', '1567-1643; L\'Orfeo (Mantua 1607), later operas for the public theatres of Venice'),
    ('UNIT_ARTIST', 'Barbara Strozzi', '1619-1677; Venetian singer and composer, published eight volumes of her own music'),
    ('UNIT_SCIENTIST', 'Edouard-Leon Scott de Martinville', '1817-1879; Paris typesetter, patented the phonautograph in 1857'),
    ('UNIT_GREAT_ENGINEER', 'Emile Berliner', '1851-1929; inventor of the gramophone and the flat disc record'),
    ('UNIT_ARTIST', 'Buddy Bolden', '1877-1931; New Orleans cornetist, leader of one of the first jazz bands'),
    ('UNIT_ARTIST', 'Bessie Smith', '1894-1937; the Empress of the Blues, best-selling blues singer of the 1920s'),
    ('UNIT_ARTIST', 'Sister Rosetta Tharpe', '1915-1973; gospel singer and electric guitarist, a forerunner of rock and roll'),
    ('UNIT_MERCHANT', 'Sam Phillips', '1923-2003; founder of the Memphis Recording Service and the Sun label (1950-1952)'),
    ('UNIT_GREAT_ENGINEER', 'Robert Moog', '1934-2005; builder of the Moog modular synthesizer (1964)'),
    ('UNIT_ARTIST', 'Delia Derbyshire', '1937-2001; electronic composer of the BBC Radiophonic Workshop'),
]

HINTS = [
    "The Musikverein crowns the Song: with three Choir Schools and two Court Theatres in your empire you may build it, "
    "and then every Choir School, Court Theatre, Ballet School, Sound Archive, Swing Ballroom and Discotheque you own "
    "gives one more culture.",
    "Polyphony grows out of Monasticism and opens the way to Acoustics; its Choir School is a cheap early source of "
    "culture, education and a little research.",
]


# ====================================================================================================== emit
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('Type', t)]
    if k == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif k == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k != 'REG':
        L += [('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1)]
    L.append(('PrereqTech', e['tech']))
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], k)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'REG': 3, 'NW': 6, 'WW': 10}[k]))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L.append(('iConquestProb', 100))
        if e.get('nuke'):
            L.append(('bNukeImmune', 1))
    elif k == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', e['conquest']))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def bad_chars(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n[]')


def check():
    problems = []
    keys = set()
    for t in TECHS:
        typ, name, adv, flav, eff, quote, qsrc, pedia, strat, icon = t
        for label, s in (('name', name), ('quote', quote), ('pedia', pedia), ('strategy', strat), ('icon', icon), ('qsrc', qsrc)):
            if bad_chars(s):
                problems.append('%s %s: bad character' % (typ, label))
        if not 120 <= words(pedia) <= 200:
            problems.append('%s pedia %d words' % (typ, words(pedia)))
        if len(quote) > 220 or not quote.startswith('"') or '" - ' not in quote:
            problems.append('%s quote shape/length %d' % (typ, len(quote)))
        if re.search(r'\d', strat):
            problems.append('%s strategy has a digit' % typ)
        if typ not in COST_COL:
            problems.append('%s not in COST_COL' % typ)
    for e in SPEC:
        k = e['key']
        if k in keys:
            problems.append('duplicate key ' + k)
        keys.add(k)
        for label in ('name', 'pedia', 'strategy', 'icon', 'effect'):
            if bad_chars(e[label]):
                problems.append('%s %s: bad character' % (k, label))
        if e['kind'] != 'REG' and bad_chars(e['splash']):
            problems.append('%s splash: bad character' % k)
        if not 90 <= words(e['pedia']) <= 160:
            problems.append('%s pedia %d words' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', e['strategy'])) > 2:
            problems.append('%s strategy has more than two sentences' % k)
    per_tech = dict((t[0], 0) for t in TECHS)
    for e in SPEC:
        if e['kind'] == 'REG':
            per_tech[e['tech']] += 1
    for t, n in per_tech.items():
        if n == 0:
            problems.append('%s unlocks no ordinary building' % t)
    return problems


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    problems = check()
    print('technologies %d; buildings %d (REG %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(e['kind'] == 'REG' for e in SPEC), sum(e['kind'] == 'WW' for e in SPEC),
        sum(e['kind'] == 'NW' for e in SPEC)))
    for e in SPEC:
        print('  %-3s %-26s %-34s %6d  pedia %3d w' % (e['kind'], e['tech'], e['key'], cost(e['tech'], e['kind']), words(e['pedia'])))
    for t in TECHS:
        print('  TECH %-26s pedia %3d w  quote %3d ch' % (t[0], words(t[7]), len(t[5])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # techs_TS.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join((t[0], t[2], t[3], t[4], t[6])))
    write(os.path.join(TS, 'techs_TS.tsv'), '\n'.join(rows) + '\n')

    # buildings
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TS (round 7 "Tapestry"): the Song - %d buildings, %d World Wonders and the '
           'capstone National Wonder of the music thread -->' % (sum(e['kind'] == 'REG' for e in SPEC), sum(e['kind'] == 'WW' for e in SPEC)),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TS, 'Modules', 'Horizons', 'Horizons_TS_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # game text: technologies first, then buildings
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def T(tag, s):
        return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(s), '\t</TEXT>']
    for t in TECHS:
        base = 'TXT_KEY_' + t[0]
        txt += T(base, t[1]) + T(base + '_PEDIA', t[7]) + T(base + '_QUOTE', t[5]) + T(base + '_STRATEGY', t[8])
    for e in SPEC:
        base = 'TXT_KEY_BUILDING_' + e['key']
        txt += T(base, e['name']) + T(base + '_PEDIA', e['pedia']) + T(base + '_STRATEGY', e['strategy'])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TS_CIV4GameText.xml'), '\n'.join(txt))

    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t[0][len('TECH_HZ_'):].lower(), 'icon', 'technology ' + t[1],
                               t[9] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        label = {'REG': 'building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]
        rows.append('\t'.join((i, 'icon', '%s %s' % (label, e['name']), e['icon'] + ' Button, readable at 64 pixels; no text.')))
        if e['kind'] != 'REG':
            rows.append('\t'.join((i, 'splash', '%s %s' % (label, e['name']),
                                   e['splash'] + ' Same painting as the icon, wide splash format; no text.')))
    write(os.path.join(TS, 'art_TS.tsv'), '\n'.join(rows) + '\n')

    # re-homes, great people, hints
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TS, 'rehome_TS.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TS, 'gp_names_TS.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TS, 'hints_TS.json'), json.dumps(HINTS, indent=2) + '\n')

    # effect table for the notes / hand-back
    rows = ['type\tclass\ttech\tcost\teffect'] + ['\t'.join(('BUILDING_' + e['key'], e['kind'], e['tech'], str(cost(e['tech'], e['kind'])), e['effect'])) for e in SPEC]
    write(os.path.join(HERE, 'effects_TS.tsv'), '\n'.join(rows) + '\n')
    print('written: techs_TS.tsv, building XML, game text, art_TS.tsv, rehome_TS.tsv, gp_names_TS.tsv, hints_TS.json')


if __name__ == '__main__':
    main()
