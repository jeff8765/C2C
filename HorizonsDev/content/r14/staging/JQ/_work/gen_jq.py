# -*- coding: ascii -*-
"""Generator for Horizons batch JQ (round 14 "Cavalcade", Part I thread "the Proof": pure mathematics as an institution).

    python gen_jq.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JQ_CIV4BuildingInfos.xml       10 ordinary buildings, 2 World Wonders, the capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JQ_CIV4GameText.xml  buildings + the four texts of the 4 technologies
  techs_JQ.tsv (batch root, as the model RK), _work\\art_JQ.tsv
Prices: content\\r14\\tools\\cost_r14.py (house rule at the plan's cost_col) at every run. Technology rows (Type, cell,
prerequisites, cost) are the plan's (content\\r14\\plan\\techs_r14.tsv) and are not written here. Edit here and re-run;
never hand-edit the generated files. notes_JQ.md is by hand. Pattern: HZ\\staging\\RK\\_work\\gen_rk.py.
"""
import io, os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14  # noqa: E402  (read-only: house prices)

BATCH, TITLE, WORD = 'JQ', 'the Proof', 'PROOF'
PLAN = os.path.join(R14, 'plan', 'techs_r14.tsv')


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN))
PLAN_MINE = [d['type'] for d in read_tsv(PLAN) if d['thread'] == BATCH]


def tech_name(t):
    return PLAN_ROWS[t]['name']


def cost(e):
    p = cost_r14.price({'REG': 'REG', 'NW': 'CAPSTONE' if e.get('capstone') else 'NW', 'WW': 'WW'}[e['kind']], e['tech'])
    if not p:
        raise SystemExit('no price for %s at %s' % (e['key'], e['tech']))
    return int(p)


# ------------------------------------------------------------------ XML value helpers (RK pattern)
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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def prodmods(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


SYM, NUM, SET, PRF, AUT = ('TECH_HZ_SYMBOLIC_ALGEBRA', 'TECH_HZ_NUMBER_THEORY', 'TECH_HZ_SET_THEORY',
                           'TECH_HZ_PROOF_ASSISTANTS', 'TECH_HZ_AUTOMATED_MATHEMATICS')
ORDER = [SYM, NUM, SET, PRF, AUT]
SCI = 'UNIT_SCIENTIST'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies (texts only; rows are the plan's)
TECHS = {}
TECHS[SYM] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_GOLD:2', effects='',
    qsrc='Francois Viete, In artem analyticem isagoge (Tours, 1591), the closing words "Quod est, Nullum non problema '
         'solvere"; checked by the reviewer in the 1591 printing, archive.org bub_gb_BWTyywN39KEC; gloss as Wikipedia '
         '"Francois Viete", read 2026-12-05',
    pedia="Medieval algebra was written in words. Following Arabic writers who called the unknown shai, the thing, "
          "Italian reckoners called it cosa, and algebra became the arte della cosa in Italy, the rule of coss in "
          "England and die Coss in Germany, where Christoph Rudolff wrote the first German algebra textbook in 1525. In "
          "the sixteenth century the Italians solved the cubic equation in secret and fought over it in public "
          "challenges: Niccolo Tartaglia, challenged by a pupil of Scipione del Ferro, found the rule, revealed it in "
          "verse to Gerolamo Cardano, and lost a famous contest to Cardano's pupil Lodovico Ferrari. The decisive step "
          "came from the French lawyer Francois Viete, who also deciphered the secret letters of the Catholic League for the king. "
          "In his New Algebra of 1591 he used letters for the known quantities as well as the unknown ones, vowels for "
          "unknowns and consonants for parameters, so that a whole class of problems could be solved at once. Algebra "
          "became a calculus of symbols, and a formula became something a machine could one day be built to work.",
    quote='"Nullum non problema solvere." (To leave no problem unsolved.) - Francois Viete, In artem analyticem isagoge, '
          '1591',
    strategy="Symbolic Algebra brings the reckoning school, the cossist's study and the problem challenge board.",
    icon='An old parchment page with a neat line of letters and an equals bar, a quill lying across it. Parchment '
         'cream, brown ink and red.')
TECHS[NUM] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:6;FLAVOR_CULTURE:2', effects='',
    qsrc='Wolfgang Sartorius von Waltershausen, Gauss zum Gedaechtniss (Leipzig, 1856), p. 79: "Die Mathematik hielt '
         'Gauss, um seine eigenen Worte zu gebrauchen, fuer die Koenigin der Wissenschaften und die Arithmetik fuer die '
         'Koenigin der Mathematik" - checked by the reviewer in archive.org bub_gb_h_Q5AAAAcAAJ; reported speech, '
         'literal translation by the reviewer (wikiquote\'s "number theory" for Arithmetik corrected), 2026-12-05',
    pedia="The theory of numbers asks about the whole numbers themselves: which are prime, which are sums of two "
          "squares, which equations have whole-number solutions. Pierre de Fermat, a lawyer at the parlement of "
          "Toulouse, found his little theorem while studying perfect numbers, made the proof by infinite descent "
          "popular, and wrote in the margin of his copy of Diophantus' Arithmetica the note that his son printed in "
          "1670 and the world came to call his Last Theorem. Euler, Lagrange and Legendre built on him, and in 1801 Carl "
          "Friedrich Gauss gathered their results and his own into the Disquisitiones Arithmeticae. Dirichlet's "
          "lectures, published by Richard Dedekind in 1863, made the subject a school. For two centuries number theory "
          "was held to be the purest of mathematics, without use outside it, until the 1970s, when the difficulty of "
          "factoring large numbers into primes became the basis of public-key cryptography, which now guards messages "
          "and payments.",
    quote='"Mathematics is the queen of the sciences, and arithmetic the queen of mathematics." - Carl Friedrich '
          'Gauss, in his own words as reported by Sartorius von Waltershausen, 1856',
    strategy="Number Theory brings the Mathematical Tripos Hall, the Academy Prize Committee and the Disquisitiones "
             "Arithmeticae.",
    icon='A column of glowing prime numbers rising like a ladder against a dark blue background. Deep blue, white and '
         'gold.')
TECHS[SET] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_CULTURE:2', effects='',
    qsrc='Richard Dedekind, Was sind und was sollen die Zahlen? (Braunschweig, 1888), preface; English by Wooster '
         'Woodruff Beman, Essays on the Theory of Numbers (Chicago, Open Court, 1901), checked by the reviewer in '
         'archive.org essaysontheoryof00dedeuoft (replaces a Hilbert line whose English has no named translator; '
         'the draft also gave Hilbert a second quote, decision 24), 2026-12-05',
    pedia="Set theory is generally held to begin with a single paper of 1874 by Georg Cantor, on the collection of all "
          "real algebraic numbers. Cantor showed that infinite collections can be compared by size: the algebraic "
          "numbers can be counted, the transcendental numbers cannot, so that one infinity is larger than another. His "
          "former teacher Leopold Kronecker opposed the work bitterly, but Richard Dedekind, who had defined the real "
          "numbers by his cuts, was a pioneer of the same ideas. Cantor helped found the German Mathematical Society in "
          "1889 and at its first meeting in 1891 presented his diagonal argument. Around the turn of the century "
          "paradoxes appeared, the best known found by Bertrand Russell in the set of all sets, and in the early "
          "twentieth century mathematicians answered with axiomatic systems; Zermelo-Fraenkel set theory with the "
          "axiom of choice became the common foundation on which the abstract mathematics of the following century "
          "was built.",
    quote='"...numbers are free creations of the human mind..." - Richard Dedekind, The Nature and Meaning of Numbers, '
          '1888, translated by W. W. Beman',
    strategy="Set Theory brings the Mathematical Seminar, the Mathematical Society, the Foundations Seminar, the "
             "Institute for Advanced Study and the Mathematical Research Institute, the thread's crowning institution.",
    icon='Two nested rings of small bright dots, one ring visibly denser than the other, on black. White, silver and '
         'violet.')
TECHS[PRF] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:2', effects='',
    qsrc='Gottfried Wilhelm Leibniz, De arte characteristica ad perficiendas scientias ratione nitentes, in C. I. '
         'Gerhardt (ed.), Die philosophischen Schriften von G. W. Leibniz, vol. VII, p. 200; English as Wikiquote '
         '"Gottfried Wilhelm Leibniz", read 2026-12-05. Reviewer: the Latin checked in Gerhardt VII (Berlin, 1890), '
         'p. 200, archive.org diephilosophisch0007leib ("Sufficiet enim calamos in manus sumere sedereque ad abacos, '
         'et sibi mutuo (accito si placet amico) dicere: calculemus"); wikiquote names no translator, so the line is '
         'now the reviewer\'s literal translation',
    pedia="A proof assistant is a program in which a mathematician states definitions and theorems in a formal "
          "language and builds proofs that a small, trusted core checks to the last step. Nicolaas de Bruijn began "
          "Automath in 1967 to express complete mathematical theories so that a machine could verify them; the "
          "Edinburgh LCF system of the 1970s introduced a programming language as the language of the prover and led "
          "to the HOL family; the Mizar project began in 1973 and by 2009 its library was the largest body of strictly "
          "formalised mathematics; Coq, now Rocq, was first released in 1989. The need was real. In 1976 the four "
          "colour theorem was proved with a computer by Kenneth Appel and Wolfgang Haken, through a case analysis far "
          "too long to check by hand, and in 2005 it was verified in a general-purpose prover. Computer-assisted proofs "
          "settled the Feigenbaum conjectures in 1982 and Smale's question on the Lorenz attractor in 2002, and in 2014 "
          "a formal proof of the Kepler conjecture on packing spheres was completed.",
    quote='"For it will suffice to take pens in hand, to sit down at the abacus, and to say to one another: Let us '
          'calculate." - Gottfried Wilhelm Leibniz, on the universal characteristic, printed 1890',
    strategy="Proof Assistants bring the Formal Proof Library, where theorems are checked line by line.",
    icon='A glowing screen of indented formal text ending in a large green check mark. Dark slate, green and white.')
TECHS[AUT] = dict(
    adv='ADVISOR_SCIENCE', flav='FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2', effects='',
    qsrc='Ada Lovelace (signed A. A. L.), Note G to her translation of L. F. Menabrea, "Sketch of the Analytical '
         'Engine", in Richard Taylor (ed.), Scientific Memoirs vol. III (London, 1843); checked by the reviewer in '
         'archive.org india.history.resource.53369 (replaces a Hilbert 1930 line known only from wikiquote), 2026-12-05',
    pedia="Machines have searched for proofs since the first computers. In 1956 the Logic Theorist, running on the "
          "JOHNNIAC, proved 38 of the first 52 theorems of Russell and Whitehead's Principia Mathematica by heuristic "
          "search, and later fully automatic provers settled problems that had defeated people, among them the Robbins "
          "conjecture in algebra. Interactive proof assistants made large bodies of mathematics checkable by machine. "
          "Automated mathematics joins the two: programs that read mathematics written for people, translate it into "
          "formal statements, propose conjectures, search for proofs and have every step checked by a trusted core. "
          "The aim is not to replace mathematicians but to change what is certain. Where a design for a "
          "self-replicating machine or a control program must never fail, its safeguards could be proved rather than "
          "merely tested, and the proof checked by anyone. This technology is a sober extrapolation of a research "
          "programme, not a promise of when it will arrive.",
    quote='"The Analytical Engine has no pretensions whatever to originate any thing. It can do whatever we know how '
          'to order it to perform." - Ada Lovelace, Notes on the Analytical Engine, 1843',
    strategy="Automated Mathematics brings the Theorem Foundry, which takes over from the Formal Proof Library.",
    icon='A small robotic hand placing the last block onto a neat pyramid of glowing logic symbols. Silver, cyan and '
         'deep blue.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('obs', None)
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


RECKON, COSS, BOARD, TRIPOS, PRIZE, SEMINAR, SOCIETY, FOUND, LIBRARY, THEOREM = (
    'BUILDING_HZ_RECKONING_SCHOOL', 'BUILDING_HZ_COSSISTS_STUDY', 'BUILDING_HZ_PROBLEM_CHALLENGE_BOARD',
    'BUILDING_HZ_MATHEMATICAL_TRIPOS_HALL', 'BUILDING_HZ_ACADEMY_PRIZE_COMMITTEE', 'BUILDING_HZ_MATHEMATICAL_SEMINAR',
    'BUILDING_HZ_MATHEMATICAL_SOCIETY', 'BUILDING_HZ_FOUNDATIONS_SEMINAR', 'BUILDING_HZ_FORMAL_PROOF_LIBRARY',
    'BUILDING_HZ_THEOREM_FOUNDRY')

# ------------------------------------------------------------------ Symbolic Algebra (Renaissance)
B(key='HZ_RECKONING_SCHOOL', kind='REG', name='Reckoning School', tech=SYM, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  obs=(SET, SEMINAR),
  eff=[('CommerceChanges', commerce(2, 2))], props=[('EDUCATION', 5)], flav=[('SCIENCE', 3), ('GOLD', 3)],
  summary='+2 gold, +2 research, education 5; obsolete with Set Theory -> Mathematical Seminar',
  pedia="A reckoning school taught the arithmetic that trade and mining needed: writing numbers in the Arabic manner, "
        "adding, subtracting, multiplying and dividing, and the rules by which goods, coins and shares were reckoned. "
        "Its master, in German lands the Rechenmeister, often wrote the textbooks he taught from. The best known, Adam "
        "Ries, ran a mathematics school in Erfurt from 1518, published two of his books there, and in 1522 or 1523 "
        "moved to the new mining town of Annaberg, where he lived for the rest of his life. He is remembered as the "
        "father of modern calculating, for his books did much to make people give up Roman numerals for the far more "
        "practical Arabic ones.",
  strategy="A school of commercial arithmetic adds gold, research and learning. It gives way to the Mathematical "
           "Seminar when Set Theory is known.",
  icon='A slanted wooden school desk with a slate covered in Arabic numerals and a counting board with tokens. Dark '
       'wood, slate grey and brass.',
  splash=None)

B(key='HZ_COSSISTS_STUDY', kind='REG', name="Cossist's Study", tech=SYM, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 3))], gp=(SCI, 1), flav=[('SCIENCE', 5)],
  summary='+3 research, Great Scientist points; never obsolete (counts for the Mathematical Research Institute)',
  pedia="The cossists were the algebraists of the German-speaking world, named after die Coss, the art of the thing: "
        "the Italian cosa, the unknown quantity of the Arabic writers. In a cossist's study a reckoner went beyond "
        "commercial arithmetic to equations, rules for square and cube roots and the strange new symbols that "
        "shortened the old wordy rules. Christoph Rudolff, who studied in Vienna, published the first German algebra "
        "textbook in 1525 under a title that promised nimble and beautiful calculation by the artful rules of algebra, "
        "and his sign for the square root, perhaps a small r for radix, is the ancestor of the one still used.",
  strategy="A study of the art of the unknown thing adds research and Great Scientists. Two of them are needed for "
           "the Mathematical Research Institute.",
  icon='A candlelit desk with an open book showing curious algebra signs and a root sign drawn large. Candle gold, '
       'brown leather and black ink.',
  splash=None)

B(key='HZ_PROBLEM_CHALLENGE_BOARD', kind='REG', name='Problem Challenge Board', tech=SYM, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(0, 2, 2))], props=[('TOURISM', 1)], flav=[('CULTURE', 3), ('SCIENCE', 3)],
  summary='+2 research, +2 culture, tourism 1',
  pedia="In Renaissance Italy mathematicians made their names in public contests, sending a rival a list of problems "
        "and daring him to solve them. Antonio Maria Fiore, a pupil of Scipione del Ferro, knew his master's secret "
        "rule for one kind of cubic equation and challenged Niccolo Tartaglia with thirty questions, all of which came "
        "down to it; the challenge told Tartaglia that a solution existed, and he found it. When Gerolamo Cardano later "
        "printed the rule, a famous public challenge match followed between Tartaglia and Cardano's pupil Lodovico "
        "Ferrari. Ferrari did better, and Tartaglia lost both his prestige and his income. Such contests made "
        "mathematics a public spectacle and a road to a paid post.",
  strategy="Public mathematical contests add research, culture and a few visitors to the city.",
  icon='A wooden board nailed to a church door with a sheet of numbered problems and a crowd shadow before it. Pale '
       'wood, parchment and dark red.',
  splash=None)

# ------------------------------------------------------------------ Number Theory (Renaissance)
B(key='HZ_MATHEMATICAL_TRIPOS_HALL', kind='REG', name='Mathematical Tripos Hall', tech=NUM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), obs=(SET, SEMINAR),
  eff=[('CommerceChanges', commerce(0, 1)), ('CommerceModifiers', commerce(0, 10))], props=[('EDUCATION', 8)],
  flav=[('SCIENCE', 5)],
  summary='+1 research, +10 percent research, education 8; obsolete with Set Theory -> Mathematical Seminar',
  pedia="At Cambridge the Mathematical Tripos grew in the eighteenth century, as written papers slowly replaced Latin "
        "disputation, and it was called the Senate House Examination until 1824. From about 1780 to 1909 the results "
        "were published as an order of merit: the first class were the wranglers, and the top man, the senior "
        "wrangler, drew great public attention. One examination of the old kind set 211 questions over several days, "
        "and candidates with their coaches studied hard to work routine problems at speed. Critics said that skill in solving problems "
        "is not mathematical insight, and the senior wrangler did not always become the most distinguished "
        "mathematician, but the examination trained generations of scientists.",
  strategy="A great examination hall adds a share of research and much learning. It gives way to the Mathematical "
           "Seminar when Set Theory is known.",
  icon='A long hall of examination desks under tall gothic windows, one gown hung on a chair. Stone grey, black gown '
       'and pale light.',
  splash=None)

B(key='HZ_ACADEMY_PRIZE_COMMITTEE', kind='REG', name='Academy Prize Committee', tech=NUM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(1, 1))], gp=(SCI, 2), flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+1 gold, +1 research, Great Scientist points; never obsolete (needed for the Disquisitiones Arithmeticae)',
  pedia="The learned academies set prize questions and named committees of members to judge the memoirs sent in. In "
        "1835 the Paris notary Charles-Laurent Bordin left money to the Institut de France for an annual prize in each of its academies, and "
        "the Academy of Sciences linked its prize to a contest. In 1888 it went to Sofia Kovalevskaya for her memoir on "
        "the rotation of a rigid body about a fixed point, and in 1896 to Jacques Hadamard for his work on geodesics. "
        "Prize questions pointed talent at the problems an age thought most worth solving.",
  strategy="A committee setting prize questions brings Great Scientists and a little gold and research. It is needed "
           "for the Disquisitiones Arithmeticae.",
  icon='A heavy gold medal on a ribbon lying on a sealed envelope with a red wax seal. Gold, red wax and cream.',
  splash=None)

B(key='HZ_DISQUISITIONES_ARITHMETICAE', kind='WW', name='Disquisitiones Arithmeticae', tech=NUM, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([PRIZE]))],
  eff=[('CommerceChanges', commerce(0, 8)), ('CommerceModifiers', commerce(0, 10))],
  gp=(SCI, 2), props=[('EDUCATION', 8)], flav=[('SCIENCE', 7)], nuke=True,
  summary='+8 research, +10 percent research, Great Scientist points, education 8; needs pop 6 and an Academy Prize '
          'Committee',
  pedia="Carl Friedrich Gauss wrote the Disquisitiones Arithmeticae, Arithmetical Investigations, in 1798 at the age of "
        "21, and it was published at Leipzig in 1801, when he was 24. In it he brought together and reconciled the "
        "results of Fermat, Euler, Lagrange and Legendre and added profound results of his own. Its fourth section "
        "gives a proof of the law of quadratic reciprocity, the fifth, more than half the book, analyses quadratic "
        "forms, the sixth gives two tests for primes, and the seventh, on the division of the circle, ends by stating "
        "which regular polygons can be constructed with compass and straightedge. An eighth section was left "
        "unfinished and was published only after his death. It was one of the last mathematical works written in "
        "scholarly Latin.",
  strategy="Gauss's great book brings research, a research bonus, learning and Great Scientists. It needs an Academy "
           "Prize Committee in the city.",
  icon='A leather-bound Latin volume lying open with a compass-drawn many-sided polygon on the right page. Brown '
       'leather, cream paper and black ink.',
  splash='A plain study in Brunswick in the late 1790s: a young man in a dark coat writes by a window at a desk heaped '
         'with papers of numbers, while a compass and a drawing of a many-sided polygon inscribed in a circle lie '
         'beside an inkwell and a printed title page in Latin. Warm wood, cream paper, black ink and grey daylight.')

# ------------------------------------------------------------------ Set Theory (Industrial)
B(key='HZ_MATHEMATICAL_SEMINAR', kind='REG', name='Mathematical Seminar', tech=SET, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 3)), ('CommerceModifiers', commerce(0, 10))], props=[('EDUCATION', 10)],
  flav=[('SCIENCE', 6)],
  summary='+3 research, +10 percent research, education 10; replaces the Reckoning School and the Mathematical Tripos '
          'Hall; never obsolete (counts for the Mathematical Research Institute)',
  pedia="The word seminar came into English from German, from the Latin seminarium, a seed plot. In the research "
        "university a seminar is a small meeting in which everyone present is expected to take part: one member "
        "presents new research or a difficult paper, and the others ask questions and argue, in the manner of a "
        "Socratic dialogue. Unlike the lecture, the seminar makes students familiar with the methods of their subject "
        "and with the practical problems of research. In mathematics the research seminar, meeting each week around a "
        "blackboard, became the workshop where new results are first tested and where young mathematicians learn the "
        "trade.",
  strategy="A research seminar adds research, a research bonus and much learning. It takes over from the Reckoning "
           "School and the Tripos Hall; two of them are needed for the Mathematical Research Institute.",
  icon='A round seminar table with a few chairs facing a blackboard covered in chalk formulas. Dark green, chalk '
       'white and wood brown.',
  splash=None)

B(key='HZ_MATHEMATICAL_SOCIETY', kind='REG', name='Mathematical Society', tech=SET, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(1, 3)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('GOLD', 1)],
  summary='+1 gold, +3 research, 1 Scientist slot, education 5',
  pedia="A mathematical society brings the mathematicians of a country together outside any one university. The "
        "London Mathematical Society was founded on 16 January 1865 with Augustus De Morgan as its first president; it "
        "met first at University College and soon in Burlington House, and from the start it held talks and "
        "published a journal; it received a royal charter in 1965, a century after its foundation. Georg Cantor was "
        "instrumental in founding the German Mathematical Society in 1889 and was elected its first president. Such "
        "societies print journals, hold meetings and prizes, and give a young researcher an audience beyond the "
        "lecture room.",
  strategy="A learned society of mathematicians adds research, a little gold, a place for a scientist and learning.",
  icon='A lectern before rows of seats, a printed journal with a plain cover resting on it. Burgundy, cream and '
       'brass.',
  splash=None)

B(key='HZ_FOUNDATIONS_SEMINAR', kind='REG', name='Foundations Seminar', tech=SET, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 2, 3))], props=[('EDUCATION', 5)], flav=[('SCIENCE', 4), ('CULTURE', 3)],
  summary='+2 research, +3 culture, education 5',
  pedia="When the paradoxes of set theory appeared, mathematics had to ask what it stood on. In the 1870s Charles "
        "Sanders Peirce and Gottlob Frege had extended logic with quantifiers, Bertrand Russell found the paradox of "
        "the set of all sets, and he and Alfred North Whitehead wrote the Principia Mathematica, a landmark of "
        "mathematical logic. One school, the intuitionists and constructivists, restricted the rules of logic; "
        "another, the formalists, sought to prove mathematics consistent. Kurt Goedel's incompleteness theorems then "
        "showed that a theory containing ordinary arithmetic cannot prove its own consistency. A foundations seminar "
        "is where logicians and philosophers argue such questions.",
  strategy="A seminar on logic and the axioms adds research, culture and learning.",
  icon='A single stone pillar holding up a floating cube of chalk symbols. Pale stone, chalk white and deep blue.',
  splash=None)

B(key='HZ_INSTITUTE_FOR_ADVANCED_STUDY', kind='WW', name='Institute for Advanced Study', tech=SET,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([SEMINAR]))],
  eff=[('CommerceChanges', commerce(0, 12)), ('CommerceModifiers', commerce(0, 15)), ('iGreatPeopleRateModifier', 25)],
  gp=(SCI, 3), props=[('EDUCATION', 12)], flav=[('SCIENCE', 8)], nuke=True,
  summary='+12 research, +15 percent research, +25 percent Great People, Great Scientist points, education 12; needs '
          'pop 8 and a Mathematical Seminar',
  pedia="The Institute for Advanced Study in Princeton was founded in 1930 by the educator Abraham Flexner with the "
        "philanthropists Louis Bamberger and Caroline Bamberger Fuld, who had sold their department store in Newark "
        "and first wished to fund a dental school. Flexner persuaded them to serve knowledge for its own sake: the "
        "institute has no students, no classes, no degree programmes and no laboratories, and research is never "
        "contracted or directed. The topologist Oswald Veblen urged a site near Princeton University, and the School "
        "of Mathematics opened in 1933 in the university's Fine Hall until Fuld Hall was finished in 1939. Its members "
        "included Albert Einstein, Hermann Weyl, John von Neumann, Kurt Goedel and Emmy Noether.",
  strategy="The house of pure research brings much research, Great Scientists and faster great people of every kind. "
           "It needs a Mathematical Seminar in the city.",
  icon='A red-brick Georgian hall with a white cupola tower among tall trees. Red brick, white and green.',
  splash='Princeton in the early 1940s: a red-brick Georgian hall with a white cupola stands among autumn trees and '
         'lawns, while two scholars in overcoats walk slowly along a path deep in '
         'conversation. Red brick, white, autumn gold and green.')

B(key='HZ_CAPSTONE_PROOF', kind='NW', name='Mathematical Research Institute', tech=SET, adv='ADVISOR_SCIENCE',
  capstone=WORD, sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(COSS, 2), (SEMINAR, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(COSS, (0, 2)), (SEMINAR, (0, 3)), (BOARD, (0, 0, 1)),
                                              (SOCIETY, (0, 1))]))],
  props=[], flav=[('SCIENCE', 6)],
  summary='capstone: every Cossist\'s Study +2 research, every Mathematical Seminar +3 research, every Mathematical '
          'Society +1 research, every Problem Challenge Board +1 culture; +2 research; needs 2 Cossist\'s Studies and 2 Mathematical Seminars (not scaled by map size)',
  pedia="A mathematical research institute is a house where mathematicians do nothing but mathematics, for a week or "
        "a year, away from teaching. Gosta Mittag-Leffler announced on his seventieth birthday in 1916 that he and his "
        "wife would give their fortune to found one; it works in his former villa at Djursholm near Stockholm, with "
        "his rare mathematical library. At Oberwolfach in the Black Forest an institute founded in 1944 in a remote "
        "hunting lodge became, after the war, a meeting place where mathematicians from all over the world gather "
        "for weekly workshops. In 1958 Leon Motchane founded the Institut des hautes etudes scientifiques near Paris "
        "on the model of the institute at Princeton.",
  strategy="A national house of pure mathematics strengthens every cossist's study, mathematical seminar and challenge "
           "board you own. It needs two Cossist's Studies and two Mathematical Seminars in your empire.",
  icon='A dark timber hunting lodge in a forest clearing with a blackboard glimpsed in a lit window. Dark timber, '
       'forest green and warm light.',
  splash='A wooded valley in the Black Forest: a large timbered lodge with lit windows, a long table inside crowded '
         'with mathematicians in sweaters arguing over a blackboard dense with chalk, a pot of coffee and books '
         'between them. Dark timber, forest green, chalk white and lamp gold.')

# ------------------------------------------------------------------ Proof Assistants (Information)
B(key='HZ_FORMAL_PROOF_LIBRARY', kind='REG', name='Formal Proof Library', tech=PRF, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), obs=(AUT, THEOREM),
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 6))], props=[('EDUCATION', 8)],
  flav=[('SCIENCE', 6), ('PRODUCTION', 2)],
  summary='+2 production, +6 research, education 8; obsolete with Automated Mathematics -> Theorem Foundry',
  pedia="A formal proof library is a body of mathematics written out for a machine: definitions, theorems and proofs "
        "in the language of a proof assistant, every step checked by its trusted core. The Mizar Mathematical Library "
        "was by 2009 the largest coherent body of strictly formalised mathematics in existence; others grew around "
        "HOL, Isabelle and Rocq. Such libraries carry formal proofs of the four colour theorem and of the Kepler "
        "conjecture, and engineers use the same tools to prove that processors, compilers and control programs do "
        "what they are meant to, so that fewer faults reach the field.",
  strategy="A library of machine-checked mathematics adds research, production and learning. It gives way to the "
           "Theorem Foundry.",
  icon='Tall shelves of glowing data cartridges, each stamped with a small green check mark. Dark blue, green and '
       'silver.',
  splash=None)

# ------------------------------------------------------------------ Automated Mathematics (Transhuman)
B(key='HZ_THEOREM_FOUNDRY', kind='REG', name='Theorem Foundry', tech=AUT, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  eff=[('CommerceChanges', commerce(0, 12)), ('CommerceModifiers', commerce(0, 10))], gp=(SCI, 2),
  props=[('EDUCATION', 15)], flav=[('SCIENCE', 7)],
  summary='+12 research, +10 percent research, Great Scientist points, education 15; replaces the Formal Proof Library',
  pedia="A theorem foundry is an extrapolation of the research of the early twenty-first century: a centre where "
        "programs read the mathematical literature, turn it into formal statements, propose conjectures, search for "
        "proofs and submit every step to a small checker that people can audit. Mathematicians there choose the "
        "questions and judge which results matter, while machines do the bulk of the searching and checking. Its "
        "output would be more than new theorems: proofs that a control program, a treaty's verification scheme or a "
        "self-repairing machine keeps to its rules, published so that anyone can check them again.",
  strategy="A centre where machines conjecture and prove adds much research, a research bonus, learning and Great "
           "Scientists. It takes over from the Formal Proof Library.",
  icon='A sleek white machine block with a slot from which a long ribbon of glowing symbols flows into a neat stack. '
       'White, cyan and charcoal.',
  splash=None)



def is_space(e):
    return False


# ====================================================================================== WRITE
def main():
    import emit_jq as X
    if sorted(TECHS) != sorted(PLAN_MINE):
        sys.exit('techs not matching the plan: %s / %s' % (sorted(TECHS), sorted(PLAN_MINE)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-36s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jq', sys.modules[__name__])
    main()
