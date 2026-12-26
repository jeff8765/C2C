// Runs the page script under node with a minimal DOM stub and reports what each view produced: once with everything
// shown, then with "only what round 2 added", "only what round 3 added", "only what round 4 added" and "only what round 5
// added". It also checks that every in-page jump (data-goto) points at an entry that exists (buildings, units, tile
// improvements, guide pages, events and, since round 5, world races, sagas and saga chapters), that every in-view scroll
// target (data-scroll) is an element of the same view, and that no element id is used twice inside a view.
const fs = require('fs'), path = require('path');
// round 9: node dryrun.js [data.json] [page.js] [files.json] [hashes-out.json] - any pair of data and page script (check_r9.py
// runs the published page's pair and the new pair, on the data without round 9, and compares the hash of every view)
const crypto = require('crypto');
const [DATA_P, PAGE_P, FILES_P, HASH_OUT] = [2, 3, 4, 5].map((i, k) => process.argv[i] || [path.join(__dirname, 'data.json'), path.join(__dirname, 'page.js'), path.join(__dirname, 'files.json'), ''][k]);
const HASHES = {};
const data = fs.readFileSync(DATA_P, 'utf8');
const D = JSON.parse(data);
const els = {};
function el(id) {
  if (!els[id]) els[id] = {
    id, hidden: false, innerHTML: '', textContent: id === 'hz-data' ? data : '', value: '', dataset: {}, children: [],
    attrs: {}, classList: { contains() { return false; } },
    setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; },
    addEventListener(t, f) { if (t === 'click') this._click = f; }, appendChild(c) { this.children.push(c); }, querySelectorAll() { return this.children; },
    querySelector() { return el(id + '>x'); }, scrollIntoView() {}, getContext() { return null; }, focus() {},
  };
  return els[id];
}
global.document = { getElementById: el, createElement: () => el('new' + Math.random()), addEventListener() {} };
global.window = { addEventListener() {}, scrollTo() {} };
const hashes = ['overview', 'buildings', 'legacy', 'goods', 'tiles', 'events', 'epics', 'atlas', 'tapestry', 'crescendo', 'destinies', 'units', 'promotions', 'society', 'world', 'leaders', 'projects', 'guide', 'art', 'perf', 'balance', 'notes', 'map'];
const F9 = D.firmament;
if (F9) hashes.splice(hashes.indexOf('destinies') + 1, 0, 'firmament');
const S10 = D.strata;   // round 10
if (S10) hashes.splice(hashes.indexOf(F9 ? 'firmament' : 'destinies') + 1, 0, 'strata');
let src = fs.readFileSync(PAGE_P, 'utf8');
// expose show() for the dry run
src = src.replace("show(location.hash.slice(1) || 'overview');", "global.__show = show; global.__goto = gotoItem; global.__f9 = typeof f9list === 'function' ? function(s){ f9 = Object.assign({q:'', cls:'all', era:'all', loc:'all', batch:'all'}, s); return f9list(); } : null; global.__s10 = typeof s10list === 'function' ? function(s){ s10 = Object.assign({q:'', dom:'all', kind:'all', home:'all'}, s); return s10list(); } : null; show('overview');");
global.location = { hash: '' };
try { eval(src); } catch (e) { console.log('LOAD ERROR', e.stack); process.exit(1); }
let totalBad = 0;
const epicIds = D.epics ? [].concat(D.epics.races.map(r => r.id), D.epics.races.map(r => r.done), D.epics.sagas.map(s => s.id),
  ...D.epics.sagas.map(s => s.chapters.map(c => c.id))) : [];
const C8 = D.crescendo;
// round 8: technologies and civics of rounds 7 and 8, promotions, religions, corporations, improvements, routes and projects
const known = new Set([].concat(D.buildings, D.units, D.improvements, D.pages, D.events, D.projects, D.tapestry ? D.tapestry.techs : [], D.tapestry ? D.tapestry.civics : [],
  C8 ? [].concat(C8.techs, C8.civics, C8.promos, C8.rels, C8.corps, C8.impr, C8.routes) : []).map(x => x.id).concat(epicIds));
// every picture must be a cell inside a sheet that exists, and every file the page names must be a published file
const files = new Set(JSON.parse(fs.readFileSync(FILES_P, 'utf8')));
for (const [k, p] of Object.entries(D.pics || {})) {
  const sh = D.sheets[p[0]];
  if (!sh || p[1] < 0 || p[2] < 0 || p[1] + p[3] > sh[1] || p[2] + p[4] > sh[2]) { console.log('PICTURE OUTSIDE ITS SHEET', k, JSON.stringify(p)); process.exitCode = 1; }
  if (sh && !files.has(sh[0])) { console.log('SHEET NOT PUBLISHED', sh[0]); process.exitCode = 1; }
}
const wantPics = [].concat(D.buildings.filter(b => b.sp).map(b => 'p:' + b.sp), D.projects.filter(p => p.sp).map(p => 'p:' + p.sp), D.fb.map(x => 'p:' + x.id),
  D.events.filter(e => e.art).map(e => 'e:' + e.art), D.leaders.filter(l => l.pt).map(l => 'pt:' + l.pt), D.civs.filter(c => c.fl).map(c => 'f:' + c.fl));
const noCell = [...new Set(wantPics.filter(k => !(k in (D.pics || {}))))];
if (noCell.length) { console.log('PICTURES WITHOUT A SHEET CELL', noCell.length, noCell.slice(0, 6).join(',')); process.exitCode = 1; }
console.log('pictures: ' + Object.keys(D.pics).length + ' cells on ' + Object.keys(D.sheets).length + ' sheets; ' + wantPics.length + ' pictures named by entries, ' + noCell.length + ' without a cell; icons ' + D.icons.n + ' in ' + D.icons.files.length + ' atlases');
for (const f of D.icons.files) if (!files.has(f)) { console.log('ICON ATLAS NOT PUBLISHED', f); process.exitCode = 1; }
function run(label) {
  console.log('--', label);
  for (const h of hashes) {
    try {
      if (h === 'map') { const cv = el('solmap'); cv.dataset = { done: '1' }; }
      global.__show(h);
      const html = h === 'buildings' ? el('b-intro').innerHTML + el('b-grid').innerHTML : el('v-' + h).innerHTML;
      HASHES[label + ' / ' + h] = crypto.createHash('sha1').update(html).digest('hex') + ' ' + html.length;
      // round 9: every building, resource, improvement and trade good of the round has its card on the Firmament tab; every
      // link to a building of the tab names a card there; the tab's filters give the counts of the data
      if (h === 'firmament' && F9 && (label === 'everything' || label === 'only round 9')) {
        const idsF = new Set([...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]));
        const b9 = D.buildings.filter(b => b.r === 9);
        const want = [].concat(b9.map(b => 'f9c-' + b.id), F9.res.map(x => 'f9r-' + x.id), F9.impr.map(x => 'f9i-' + x.id), F9.goods.map(x => 'f9g-' + x), F9.batches.map(x => 'f9-' + x.k),
          ['f9-game', 'f9-tested', 'f9-counts', 'f9-parity', 'f9-buildings', 'f9-charters', 'f9-res', 'f9-goods', 'f9-old', 'f9-q', 'f9-era', 'f9-list', 'f9-count', 'f9-chips']);
        const miss = want.filter(x => !idsF.has(x));
        if (miss.length) { totalBad++; console.log('   FIRMAMENT ITEMS WITHOUT A CARD', miss.length, miss.slice(0, 5).join(',')); }
        const go = [...new Set([...html.matchAll(/data-f9go="([^"]+)"/g)].map(m => m[1]))];
        const deadGo = go.filter(x => !idsF.has('f9c-' + x));
        if (deadGo.length) { totalBad++; console.log('   FIRMAMENT LINKS TO NO CARD', deadGo.slice(0, 5).join(',')); }
        const cards = (html.match(/<article class="card" id="f9c-/g) || []).length;
        if (cards !== b9.length) { totalBad++; console.log('   FIRMAMENT: ' + cards + ' building cards for ' + b9.length + ' buildings'); }
        const withGame = b9.filter(b => b.game).length, pics = (html.match(/class="spr /g) || []).length;
        const raw = (html.match(/TXT_KEY_[A-Z0-9_]+/g) || []);
        if (raw.length) { totalBad++; console.log('   FIRMAMENT: RAW TEXT KEYS', [...new Set(raw)].slice(0, 5).join(',')); }
        const tests = [];
        for (const c of ['B', 'NW', 'WW']) tests.push([{cls: c}, b9.filter(b => b.cls === c).length]);
        for (const e of [...new Set(b9.map(b => b.era))]) tests.push([{era: String(e)}, b9.filter(b => b.era === e).length]);
        for (const l of ['both', 'cis', 'deep']) tests.push([{loc: l}, b9.filter(b => F9.x[b.id].loc === l).length]);
        for (const x of F9.batches) tests.push([{batch: x.k}, b9.filter(b => b.batch === x.k).length]);
        tests.push([{q: 'zzzz-nothing'}, 0]);
        let badF = 0;
        for (const [s, n] of tests) {
          const r = global.__f9(s), shown = (r.html.match(/<article class="card" id="f9c-/g) || []).length;
          if (r.n !== n || shown !== n) { badF++; console.log('   FIRMAMENT FILTER', JSON.stringify(s), 'gives', r.n, '/', shown, 'cards, the data has', n); }
        }
        const one = b9[b9.length - 1], rq = global.__f9({q: one.n.toUpperCase()});
        if (!(rq.n >= 1 && rq.html.indexOf(' id="f9c-' + one.id + '"') >= 0)) { badF++; console.log('   FIRMAMENT SEARCH for', one.n, 'does not find its card'); }
        global.__f9({});
        totalBad += badF;
        console.log('   firmament: ' + cards + ' building cards (' + withGame + ' with the game\'s help text), ' + F9.res.length + ' resources, ' + F9.impr.length + ' improvements, ' + F9.goods.length + ' trade goods, ' +
          (html.match(/<table class="fit steps">/g) || []).length + ' charter tables, ' + pics + ' sheet pictures, ' + go.length + ' links to cards; ' + (tests.length + 1) + ' filter and search tests, ' + badF + ' failed');
      }
      // round 10: every complementary improvement has its row on the Strata tab, every link names a row, the filters give the
      // counts of the data, and the Tiles view has a box for each of the round's own improvements
      if (h === 'strata' && S10 && (label === 'everything' || label === 'only round 10')) {
        const idsS = new Set([...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]));
        const want = S10.rows.map(r => 's10-' + r.id).concat(['s10-share', 's10-game', 's10-table', 's10-solar', 's10-marks', 's10-measured', 's10-rules', 's10-gaps', 's10-remove', 's10-q', 's10-list', 's10-count', 's10-chips']);
        const miss = want.filter(x => !idsS.has(x));
        if (miss.length) { totalBad++; console.log('   STRATA ITEMS WITHOUT A ROW', miss.length, miss.slice(0, 5).join(',')); }
        const go = [...new Set([...html.matchAll(/data-s10go="([^"]+)"/g)].map(m => m[1]))];
        const dead = go.filter(x => !idsS.has('s10-' + x));
        if (dead.length) { totalBad++; console.log('   STRATA LINKS TO NO ROW', dead.slice(0, 5).join(',')); }
        const raw = (html.match(/TXT_KEY_[A-Z0-9_]+/g) || []);
        if (raw.length) { totalBad++; console.log('   STRATA: RAW TEXT KEYS', [...new Set(raw)].slice(0, 5).join(',')); }
        const tests = [];
        for (const d of ['land', 'water', 'colony', 'space']) tests.push([{dom: d}, S10.rows.filter(r => r.dom.indexOf(d) >= 0).length]);
        tests.push([{kind: 'new'}, S10.rows.filter(r => r.own).length]); tests.push([{kind: 'live'}, S10.rows.filter(r => !r.own).length]);
        for (const x of ['NW', 'CN', 'NE', 'CW', 'CE', 'BAND']) tests.push([{home: x}, S10.rows.filter(r => r.home === x).length]);
        tests.push([{q: 'zzzz-nothing'}, 0]);
        let badS = 0;
        for (const [s, n] of tests) {
          const r = global.__s10(s), shown = (r.html.match(/<tr id="s10-/g) || []).length;
          if (r.n !== n || shown !== n) { badS++; console.log('   STRATA FILTER', JSON.stringify(s), 'gives', r.n, '/', shown, 'rows, the data has', n); }
        }
        const one = S10.rows[S10.rows.length - 1], rq = global.__s10({q: one.n.toUpperCase()});
        if (!(rq.n >= 1 && rq.html.indexOf(' id="s10-' + one.id + '"') >= 0)) { badS++; console.log('   STRATA SEARCH for', one.n, 'does not find its row'); }
        global.__s10({});
        totalBad += badS;
        console.log('   strata: ' + (html.match(/<tr id="s10-/g) || []).length + ' improvement rows for ' + S10.rows.length + ', ' + S10.marks.length + ' marks, ' + S10.solar.ladder.length + ' energy layers, ' + (html.match(/class="spr /g) || []).length + ' sheet pictures, ' + go.length + ' links to rows; ' + (tests.length + 1) + ' filter and search tests, ' + badS + ' failed');
      }
      if (h === 'tiles' && S10 && (label === 'everything' || label === 'only round 10')) {
        const miss = S10.rows.filter(r => r.own && html.indexOf(' id="i10-' + r.id + '"') < 0).map(r => r.id);
        if (miss.length) { totalBad++; console.log('   ROUND-10 IMPROVEMENTS WITHOUT A BOX IN TILES', miss.slice(0, 5).join(',')); }
        else console.log('   tiles: all ' + S10.rows.filter(r => r.own).length + ' round-10 improvement boxes present');
      }
      const bad = (html.match(/undefined|NaN|\[object/g) || []).length;
      totalBad += bad;
      const unbal = ['article', 'details', 'ul', 'ol', 'dl', 'div', 'section', 'figure', 'table', 'tr', 'td', 'th', 'thead', 'tbody', 'tfoot', 'p', 'small', 'span', 'button', 'li'].filter(t => (html.match(new RegExp('<' + t + '[ >]', 'g')) || []).length !== (html.match(new RegExp('</' + t + '>', 'g')) || []).length);
      const jumps = [...html.matchAll(/data-goto="([^"]+)"/g)].map(m => m[1]);
      const lost = [...new Set(jumps.filter(j => !known.has(j)))];
      const ids = [...html.matchAll(/ id="([^"]+)"/g)].map(m => m[1]);
      const twice = [...new Set(ids.filter((x, i) => ids.indexOf(x) !== i))];
      // a data-scroll target must be an element of the same view (leader and civilization cards, races, sagas, chapters,
      // trophies, relics and crowns)
      const idset = new Set(ids);
      const scrolls = [...html.matchAll(/data-scroll="([^"]+)"/g)].map(m => m[1]);
      const noTarget = [...new Set(scrolls.filter(s => !idset.has(s)))];
      totalBad += unbal.length + lost.length + twice.length + noTarget.length;
      // with every filter cleared, each event card must carry the id that a jump to it looks for
      if (h === 'events' && label === 'everything') {
        const noid = D.events.filter(e => html.indexOf(' id="e-' + e.id + '"') < 0).map(e => e.id);
        if (noid.length) { totalBad++; console.log('   EVENT CARDS WITHOUT AN ID', noid.slice(0, 5).join(',')); }
      }
      // every race, saga and chapter card, and every trophy, relic and crown box, must be on the Epics tab
      if (h === 'epics' && D.epics && (label === 'everything' || label === 'only round 5')) {
        const want = [].concat(D.epics.races.map(r => 'ep-' + r.id), D.epics.sagas.map(s => 'ep-' + s.id), ...D.epics.sagas.map(s => s.chapters.map(c => 'ep-' + c.id)),
          D.epics.races.map(r => 't-' + r.trophy), ...D.epics.sagas.map(s => s.relics.concat([s.crown]).map(b => 't-' + b)));
        const miss = want.filter(x => !idset.has(x));
        if (miss.length) { totalBad++; console.log('   EPICS WITHOUT A CARD', miss.slice(0, 5).join(',')); }
        console.log('   epics: ' + want.length + ' cards and boxes found; races ' + (html.match(/class="card" id="ep-EVENTTRIGGER_HZ_SR_/g) || []).length +
          ', chapters ' + (html.match(/class="chapter"/g) || []).length + ', treasure boxes ' + (html.match(/class="treasure"/g) || []).length);
      }
      // round 6: every natural wonder has a card on the Atlas tab, every sheet cell named on any page exists, and every
      // sprite's sheet is known
      if (h === 'atlas' && D.atlas && (label === 'everything' || label === 'only round 6')) {
        const miss = D.atlas.nw.filter(x => !idset.has('nw-' + x.id)).map(x => x.id);
        if (miss.length) { totalBad++; console.log('   NATURAL WONDERS WITHOUT A CARD', miss.slice(0, 5).join(',')); }
        console.log('   atlas: ' + (D.atlas.nw.length - miss.length) + ' wonder cards, ' + (html.match(/class="spr /g) || []).length + ' sheet pictures, ' + (html.match(/class="mini"/g) || []).length + ' building boxes');
      }
      // round 7: every technology, civic and map resource has its card on the Tapestry tab, every thread its section, and
      // every building of the round is listed under its technology or resource
      if (h === 'tapestry' && D.tapestry && (label === 'everything' || label === 'only round 7')) {
        const T = D.tapestry;
        const want = [].concat(T.techs.map(t => 'tt-' + t.id), T.civics.map(c => 'tc-' + c.id), T.res.map(x => 'tr-' + x.id), T.threads.map(t => 'tp-' + t.id));
        const miss = want.filter(x => !idset.has(x));
        if (miss.length) { totalBad++; console.log('   TAPESTRY ITEMS WITHOUT A CARD', miss.slice(0, 5).join(',')); }
        const listed = new Set(jumps);
        const notListed = D.buildings.filter(b => b.r === 7 && !listed.has(b.id)).map(b => b.id);
        if (notListed.length) { totalBad++; console.log('   ROUND-7 BUILDINGS NOT LISTED', notListed.slice(0, 5).join(',')); }
        const noStory = D.events.filter(e => e.r === 7 && !listed.has(e.id)).map(e => e.id);
        if (noStory.length) { totalBad++; console.log('   ROUND-7 STORIES NOT LISTED', noStory.slice(0, 5).join(',')); }
        console.log('   tapestry: ' + T.techs.length + ' technology cards, ' + T.civics.length + ' civics, ' + T.res.length + ' resources, ' + (html.match(/class="urow"/g) || []).length + ' building rows, ' + (html.match(/class="spr /g) || []).length + ' sheet pictures');
      }
      // round 8: a view may name no file but the published ones (sheets, icon atlases)
      const srcs = [...html.matchAll(/(?:src|data-src)="([^"]+)"/g)].map(m => m[1]).concat([...html.matchAll(/background-image:url\(([^)]+)\)/g)].map(m => m[1]));
      const unpublished = [...new Set(srcs.filter(s => !files.has(s)))];
      if (unpublished.length) { totalBad++; console.log('   FILES THAT ARE NOT PUBLISHED', unpublished.slice(0, 5).join(',')); }
      // round 8: every item of the round has its card on its tab
      if (C8 && (label === 'everything' || label === 'only round 8')) {
        const want8 = {crescendo: [].concat(C8.techs.map(t => 'tt-' + t.id), C8.civics.map(c => 'tc-' + c.id), C8.groups.map(g => 'cg-' + g.id)),
          destinies: [].concat(C8.destinies.map(d => 'ds-' + d.id), C8.filters.list.map(f => 'gf-' + f.k)), promotions: C8.promos.map(p => 'pr-' + p.id),
          society: [].concat(C8.rels.map(x => x.id), C8.corps.map(x => x.id), C8.specs.map(x => x.id), C8.props.map(x => x.id)),
          tiles: C8.impr.concat(C8.routes).map(x => 'i-' + x.id)}[h];
        if (want8) {
          const miss = want8.filter(x => !idset.has(x));
          if (miss.length) { totalBad++; console.log('   ROUND-8 ITEMS WITHOUT A CARD ON ' + h, miss.length, miss.slice(0, 5).join(',')); }
          else console.log('   ' + h + ': all ' + want8.length + ' round-8 cards present');
        }
        if (h === 'crescendo') {
          const listed = new Set(jumps);
          const noStory = D.events.filter(e => e.r === 8 && e.kind === 'tale8' && !listed.has(e.id)).map(e => e.id);
          if (noStory.length) { totalBad++; console.log('   ROUND-8 STORIES NOT LISTED', noStory.slice(0, 5).join(',')); }
          const unl = D.buildings.filter(b => b.r === 8 && b.coll === 'crescendo' && !listed.has(b.id)).map(b => b.id);
          if (unl.length) { totalBad++; console.log('   THREAD BUILDINGS NOT UNDER THEIR TECHNOLOGY', unl.length, unl.slice(0, 5).join(',')); }
        }
        if (h === 'destinies') {
          const listed = new Set(jumps);
          const st = [].concat(...C8.destinies.map(d => d.stations.filter(s => s.own).map(s => s.id))).filter(x => !listed.has(x));
          if (st.length) { totalBad++; console.log('   STATIONS NOT LISTED', st.slice(0, 5).join(',')); }
        }
        if (h === 'units') {
          const noCard = D.units.filter(u => u.r === 8 && !idset.has('u-' + u.id)).map(u => u.id);
          if (noCard.length) { totalBad++; console.log('   ROUND-8 UNITS WITHOUT A CARD', noCard.slice(0, 5).join(',')); }
        }
      }
      const sprs = [...html.matchAll(/background-image:url\(([^)]+)\)/g)].map(m => m[1]);
      const sheetFiles = new Set(Object.values(D.sheets || {}).map(s => s[0]).concat(D.icons.files || []));
      const badSheet = [...new Set(sprs.filter(s => !sheetFiles.has(s)))];
      if (badSheet.length) { totalBad++; console.log('   SPRITES ON UNKNOWN SHEETS', badSheet.join(',')); }
      const r6files = [...html.matchAll(/src="img\/[a-z]\/(hz_[a-z0-9_]+)\./g)].map(m => m[1]).filter(id => Object.keys(D.pics || {}).some(k => k.endsWith(':' + id)));
      if (r6files.length) { totalBad++; console.log('   ROUND-6 PICTURES LINKED AS SINGLE FILES', [...new Set(r6files)].slice(0, 5).join(',')); }
      console.log(h.padEnd(10), 'chars', String(html.length).padStart(8), 'articles', String((html.match(/<article/g) || []).length).padStart(3), 'imgs', String((html.match(/<img/g) || []).length).padStart(3),
        'jumps', String(jumps.length).padStart(4), 'bad tokens', bad, unbal.length ? 'UNBALANCED ' + unbal.join(',') : '', lost.length ? 'JUMPS TO NOTHING ' + lost.join(',') : '',
        twice.length ? 'ID USED TWICE ' + twice.slice(0, 5).join(',') : '', noTarget.length ? 'SCROLLS TO NOTHING ' + noTarget.slice(0, 5).join(',') : '', h === 'buildings' ? el('b-count').textContent : '');
      if (bad) console.log('   ', html.match(/.{60}(undefined|NaN|\[object).{40}/)[0]);
    } catch (e) { totalBad++; console.log(h, 'ERROR', e.stack.split('\n').slice(0, 4).join(' | ')); }
  }
  console.log('tabs:', el('tabs').innerHTML.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim());
  HASHES[label + ' / (round note)'] = el('only-note').textContent;
  if (el('only-note').textContent) console.log('note:', el('only-note').textContent);
}
const SW = ['only2', 'only3', 'only4', 'only5', 'only6', 'only7', 'only8'].concat(F9 ? ['only9'] : [], S10 ? ['only10'] : []);
run('everything');
el('only2')._click();
run('only round 2');
el('only3')._click();
run('only round 3');
el('only4')._click();
run('only round 4');
if (el('only4').attrs['aria-pressed'] !== 'true' || el('only3').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-4 switch did not take over from the round-3 switch'); }
el('only5')._click();
run('only round 5');
if (el('only5').attrs['aria-pressed'] !== 'true' || el('only4').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-5 switch did not take over from the round-4 switch'); }
if (D.atlas) {
  el('only6')._click();
  run('only round 6');
  if (el('only6').attrs['aria-pressed'] !== 'true' || el('only5').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-6 switch did not take over from the round-5 switch'); }
}
if (D.tapestry) {
  el('only7')._click();
  run('only round 7');
  if (el('only7').attrs['aria-pressed'] !== 'true' || el('only6').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-7 switch did not take over from the round-6 switch'); }
}
if (C8) {
  el('only8')._click();
  run('only round 8');
  if (el('only8').attrs['aria-pressed'] !== 'true' || el('only7').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-8 switch did not take over from the round-7 switch'); }
}
if (F9) {
  el('only9')._click();
  run('only round 9');
  if (el('only9').attrs['aria-pressed'] !== 'true' || el('only8').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-9 switch did not take over from the round-8 switch'); }
}
if (S10) {
  el('only10')._click();
  run('only round 10');
  if (el('only10').attrs['aria-pressed'] !== 'true' || el('only9').attrs['aria-pressed'] !== 'false') { totalBad++; console.log('the round-10 switch did not take over from the round-9 switch'); }
}
el(S10 ? 'only10' : F9 ? 'only9' : C8 ? 'only8' : D.tapestry ? 'only7' : D.atlas ? 'only6' : 'only5')._click();
if (SW.some(s => el(s).attrs['aria-pressed'] !== 'false') || el('only-note').textContent) { totalBad++; console.log('the round switches did not return to "everything"'); }
// a jump from a memorial of round 4 to the event that grants it, with the round-2 switch on: the switch must be released
const memorial = D.buildings.find(b => b.grant && !b.grant.how);
if (memorial) {
  try {
    el('only2')._click(); global.__goto(memorial.grant.ev); global.__show('events');
    const ok = el('v-events').innerHTML.indexOf(' id="e-' + memorial.grant.ev + '"') >= 0 && el('only2').attrs['aria-pressed'] === 'false';
    console.log('jump from', memorial.id, 'to', memorial.grant.ev, ok ? 'ok' : 'FAILED');
    if (!ok) totalBad++;
  } catch (e) { totalBad++; console.log('jump ERROR', e.stack.split('\n').slice(0, 3).join(' | ')); }
}
// round 5: from a trophy, a relic and a crown to the race or chapter that grants it, with the round-3 switch on
for (const how of ['race', 'relic', 'crown']) {
  const b = D.buildings.find(x => x.grant && x.grant.how === how);
  if (!b) continue;
  try {
    el('only3')._click(); global.__goto(b.grant.ev); global.__show('epics');
    const target = how === 'race' ? 'ep-' + b.grant.ev : 'ep-' + b.grant.ev;
    const ok = el('v-epics').innerHTML.indexOf(' id="' + target + '"') >= 0 && el('only3').attrs['aria-pressed'] === 'false';
    console.log('jump from', b.id, '(' + how + ') to', b.grant.ev, ok ? 'ok' : 'FAILED');
    if (!ok) totalBad++;
  } catch (e) { totalBad++; console.log('jump ERROR', e.stack.split('\n').slice(0, 3).join(' | ')); }
}
// round 7: from a story of a thread (Tapestry tab) to its event card, with the round-2 switch on
if (D.tapestry) {
  const e7 = D.events.find(e => e.r === 7);
  try {
    el('only2')._click(); global.__goto(e7.id); global.__show('events');
    const ok = el('v-events').innerHTML.indexOf(' id="e-' + e7.id + '"') >= 0 && el('only2').attrs['aria-pressed'] === 'false';
    console.log('jump from the Tapestry tab to', e7.id, ok ? 'ok' : 'FAILED'); if (!ok) totalBad++;
    const b7 = D.buildings.find(b => b.r === 7 && b.cls === 'NW');
    el('only3')._click(); global.__goto(b7.id); global.__show('buildings');
    const ok2 = el('b-grid').innerHTML.indexOf(' id="c-' + b7.id + '"') >= 0;
    console.log('jump from the Tapestry tab to the card of', b7.id, ok2 ? 'ok' : 'FAILED'); if (!ok2) totalBad++;
  } catch (e) { totalBad++; console.log('jump ERROR', e.stack.split('\n').slice(0, 3).join(' | ')); }
}
// round 8: jumps to a round-8 technology and to a promotion from another tab, with the round-2 switch on
if (C8) {
  try {
    const t8 = C8.techs[0]; el('only2')._click(); global.__goto(t8.id); global.__show('crescendo');
    const ok = el('v-crescendo').innerHTML.indexOf(' id="tt-' + t8.id + '"') >= 0 && el('only2').attrs['aria-pressed'] === 'false';
    console.log('jump to the round-8 technology', t8.id, ok ? 'ok' : 'FAILED'); if (!ok) totalBad++;
    const p8 = C8.promos[0]; global.__goto(p8.id); global.__show('promotions');
    const ok2 = el('v-promotions').innerHTML.indexOf(' id="pr-' + p8.id + '"') >= 0;
    console.log('jump to the promotion', p8.id, ok2 ? 'ok' : 'FAILED'); if (!ok2) totalBad++;
  } catch (e) { totalBad++; console.log('jump ERROR', e.stack.split('\n').slice(0, 3).join(' | ')); }
}
if (process.exitCode) { totalBad++; console.log('picture checks FAILED (above)'); }
if (HASH_OUT) fs.writeFileSync(HASH_OUT, JSON.stringify(HASHES, null, 1));
console.log(totalBad ? 'FAILED: ' + totalBad + ' bad tokens, unbalanced tags, dead jumps or errors' : 'OK: no undefined / NaN / [object tokens, balanced tags and no dead jumps in any view');
process.exit(totalBad ? 1 : 0);
