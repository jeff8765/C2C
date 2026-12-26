# -*- coding: utf-8 -*-
# subject search: for each key word, every existing building / project / unit / wonder name that contains it
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import read_tsv, R7, OUT
names = read_tsv(os.path.join(R7, 'names_existing_r7.tsv'))
KINDS = set(['building', 'project', 'unit', 'heritage', 'improvement'])
KEYS = '''dairy|creamery|cheese;oil mill|olive press;sugar;distill;chocolate;cold stor|refrigerat|frozen;abacus;lottery;
mansio|post station|relay station|waystation;hospice;chart|cartograph;water ?clock|clepsydra;clockmak|clock;canoe;sail;rope;
fisher;tide;container;infirmar;lazar|leper;isolation|quarantine;vaccin;operating|surgery|surgeon;radiolog|x-ray;transplant;
theatre|theater;ballet;ballroom|dance;disco|night club;archive;record;registry;assize|courthouse;coroner;consul|embass;prize court|admiralty;
caravanser|caravansar|caravan;money chang;hawala;counting;clearing;display|department store;lime;stepwell|baori|vav;qanat|karez;
grain elevator|grain silo|silo;drain|sewer|cloaca;farrier|blacksmith;qollqa|storehouse;tube well|well;ammonia|haber|fertiliz;
coppice|charcoal;faience;finery;coke;rubber;electroly;alumin;drum;parchment;bind;block print|printer;semaphore|telegraph;typing|typewrit;
stoa;kindergarten;normal school|teacher;science park|research park;hackerspace|makerspace;herbar;seed bank|seed vault;seismo;
wildlife|nature reserve;air capture|carbon capture;engine house|newcomen;dynamo;substation;battery;padua|botanical;greenwich|royal observatory;
strasbourg|orloj|astronomical clock;difference engine|analytical engine|babbage;pascal;fibonacci|liber abaci;arpanet|internet;
encyclop;humboldt;berkeley|los alamos|lawrence;pasteur;canal du midi|canal;home insurance|skyscraper;iron bridge|coalbrookdale;
tripitaka|haeinsa;peace palace;twelve tables;westminster|parliament;bank of england;medici;halles;rungis;testaccio;procope|cafe;
royal institution;linnean|linnaeus;geographical society;royal exchange|stock exchange;trinity house|lighthouse;rotterdam;oceanograph;
beagle;red list;lamont;rothamsted;rice research|c4 rice;holkham;ifugao|banaue|rice terrace;taputapuatea|marae;peutinger;contratacion;
struve;edwin smith|ebers;mansuri|bimaristan;groote schuur;radium|curie;ether dome;sun studio;preservation hall;musikverein;san cassiano;
magnus liber|notre;cologne;nalanda;jixia;edubba|nippur;catherine;eanna|uruk;chappe;selenopolis;universal constructor|von neumann;
sunshade;statite;biosphere;enceladus;whipple|comet;helium;ypres|cloth hall;croix|lyon;paracas;greenford|perkin|mauve;jacquard;
kolossi;napier;lunar and planetary;interplanetary society;institution of electrical;dinorwig|pumped;adams power|niagara;
dudley;bayan obo|rare earth;jingdezhen;iron lion;freiberg|mining academy;ecole des ponts;torre latino;medical imaging|mri;
inns of court;stationers;institut de france|academie;textile institute;clockmakers;royal college|surgeons;royal agricultural;
sultan han;palazzo san giorgio|bank of saint george;piccadilly|times square;berenike;ribeira;munster|westphalia;kadesh;
caviar;coral;oyster|pearl;mica;malachite;nitrary|saltpeter|saltpetre;guano;opal;ultramarine|lapis;betel;yerba|mate;cork;
celluloid;camphor;cinchona|quinine;attar|perfum;sandalwood;ginseng;alabaster'''
out = []
for grp in KEYS.replace('\n', '').split(';'):
    grp = grp.strip()
    if not grp:
        continue
    rx = re.compile(grp, re.I)
    hits = ['%s:%s "%s"%s' % (n['kind'][:4], n['type'], n['name'], (' [' + n['hz_batch'] + ']') if n['hz_batch'] else '')
            for n in names if n['kind'] in KINDS and rx.search(n['name'])]
    out.append('## %s (%d)' % (grp, len(hits)))
    for h in hits[:12]:
        out.append('    ' + h)
open(os.path.join(OUT, 'subjects.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
