
(function(){
'use strict';
var D = JSON.parse(document.getElementById('hz-data').textContent);
var HUE = [22,38,54,88,132,162,186,206,226,252,282];
var CLS = {WW:'World Wonder', NW:'National Wonder', B:'Building'};
var COLL = {history:'Wonders of the ages', future:'Future wonders of Earth', legacy:'Legacy sets', ice:'Uranus and Neptune', trade:'Trade goods', habitat:'Orbital habitats', owonder:'Orbital wonders', power:'Power beaming and trade', folly:'Follies', curio:'Cabinets of curiosity', memorial:'Animal memorials', trophy:'Race trophies', relic:'Saga relics', crown:'Saga crowns', nature:'Wonders of Nature', landmark:'Landmarks', spirit:'Spirits of the Age', outbound:'Outbound wonders', worldship:'Worldship Yard and halls', thread:'Tapestry threads', reswork:'Map resource works', crescendo:'Crescendo threads', destiny:'Destinies', filter:'Great Filters', faith:'Religions', firm:'Corporations', prepared:'Preparedness', animal:'Animals', culture:'Native cultures', living:'Living worlds', almanac:'The Almanac', firmament:'Firmament: orbital buildings', charter:'Habitat charters', lodework:'Space resource works', fwonder:'Wonders of the Firmament'};
var RF = 0;   /* round filter: 0 shows everything, 2 to 10 only what that round added */
/* round 6: pictures cut from the sheets img/r6/*.webp. D.pics['kind:id'] = [sheet, x, y, w, h] in sheet pixels; kinds:
   p painting, g in-game screenshot, e event picture, pt portrait, f flag. The rectangle is shown as a CSS background scaled to the box. */
var PICS = D.pics || {}, SHEETS = D.sheets || {};
function spr(key, cap, alt, cls){
  var p = PICS[key]; if (!p) return '';
  var s = SHEETS[p[0]], W = s[1], H = s[2], w = p[3], h = p[4];
  var px = W === w ? 0 : p[1] / (W - w) * 100, py = H === h ? 0 : p[2] / (H - h) * 100;
  return '<span class="spr zoom'+(cls ? ' '+cls : '')+'" role="img" aria-label="'+esc(alt)+'" data-cap="'+esc(cap)+'" data-ar="'+(w/h).toFixed(4)+'" data-w="'+w+'" style="background-image:url('+s[0]+');background-size:'+(W/w*100).toFixed(3)+'% '+(H/h*100).toFixed(3)+'%;background-position:'+px.toFixed(4)+'% '+py.toFixed(4)+'%;aspect-ratio:'+w+'/'+h+'"></span>';
}
/* a picture of rounds 1-5 is a file of its own; a round-6 picture is a cell of a sheet. kind: s painting, e event, p portrait, f flag */
function pic(kind, id, cap, alt, w, h){
  var key = {s:'p', e:'e', p:'pt', f:'f'}[kind]+':'+id;
  return PICS[key] ? spr(key, cap, alt) : '';
}
function tagless(h){ return String(h || '').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>'); }
var BIX = {}; D.buildings.forEach(function(b, i){ BIX[b.id] = b; b._o = i; b._s = (b.n+' '+(b.tech || (b.grant ? 'event '+b.grant.title : ''))+' '+b.strat+' '+tagless((b.base||[]).join(' '))+' '+tagless(b.game)+' '+b.eff.join(' ')+' '+b.req.join(' ')+' '+b.where.join(' ')).toLowerCase(); });
var EVX = {}; D.events.forEach(function(e){ EVX[e.id] = e; });
var LIX = {}; D.leaders.forEach(function(l){ LIX[l.id] = l; });
var UIX = {}; D.units.forEach(function(u){ UIX[u.id] = u; });
var IIX = {}; D.improvements.forEach(function(i){ IIX[i.id] = i; });
var PGX = {}; D.pages.forEach(function(p){ PGX[p.id] = p; });
/* round 5: races, sagas and chapters -> the id of their element in the Epics view (a race's done trigger points at its card) */
var EPX = {};
if (D.epics){
  D.epics.races.forEach(function(r){ EPX[r.id] = 'ep-'+r.id; EPX[r.done] = 'ep-'+r.id; });
  D.epics.sagas.forEach(function(s){ EPX[s.id] = 'ep-'+s.id; s.chapters.forEach(function(c){ EPX[c.id] = 'ep-'+c.id; }); });
}
function esc(s){ return String(s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }
function fmt(n){ return Number(n).toLocaleString('en-US'); }
function R(list){ return RF ? list.filter(function(x){ return x.r === RF; }) : list; }
function inRound(list, r){ return list.filter(function(x){ return x.r === r; }); }
function sum(list, f){ return list.reduce(function(a, x){ return a + f(x); }, 0); }
function signed(n){ return (n > 0 ? '+' : '−') + fmt(Math.abs(n)); }
function listAnd(a){ return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length-1]; }
function icon(ix, size){
  if (ix < 0) return '<span class="ic ic-none" style="width:'+size+'px;height:'+size+'px"></span>';
  /* round 8: the icons are in atlases of D.icons.per icons (16 columns each) */
  var c = D.icons.cols, per = D.icons.per || 1e9, a = Math.floor(ix / per), k = ix % per;
  return '<span class="ic" aria-hidden="true" style="width:'+size+'px;height:'+size+'px;background-image:url('+(D.icons.files ? D.icons.files[a] : 'img/icons.webp')+');background-size:'+(c*size)+'px auto;background-position:-'+((k%c)*size)+'px -'+(Math.floor(k/c)*size)+'px"></span>';
}
function era(i){ return (i === null || i === undefined) ? '' : '<span class="era" style="--h:'+HUE[i]+'"><i></i>'+D.eras[i]+'</span>'; }
function li(a){ return a.map(function(x){ return '<li>'+esc(x)+'</li>'; }).join(''); }
function count(f){ return D.buildings.filter(f).length; }
function newtag(x){ return x.r > 1 ? '<span class="tag tag-new">Round '+x.r+'</span>' : ''; }
function plural(n, one, many){ return n + ' ' + (n === 1 ? one : (many || one + 's')); }
function noneR(what){ return '<div class="empty"><p>'+what+' did not change in round '+RF+'.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>'; }
var artFound = D.art.icon.found + D.art.splash.found + D.art.event.found + D.art.portrait.found + D.art.flag.found;
var artMissing = D.art.icon.missing + D.art.splash.missing + D.art.event.missing + D.art.portrait.missing + D.art.flag.missing;

/* ---------- building card ---------- */
function gameBlock(b){
  if (!b.game) return b.eff.length ? '<span class="src">From the game files</span><ul class="eff">'+li(b.eff)+'</ul>' : '';
  var base = b.base && b.base.length ? '<p class="base"><span class="label">Stats</span>'+b.base.map(function(x){ return '<span>'+x+'</span>'; }).join('')+'</p>' : '';
  /* an effect the game's help text does not mention at all (round 3: buildings that new cities receive free) */
  var extra = b.extra && b.extra.length ? '<span class="src">Also, from the game files</span><ul class="eff">'+li(b.extra)+'</ul>' : '';
  return base+'<span class="src">In the game</span>'+b.game+extra;
}
/* round 4: a memorial no city can build; one choice of one event puts it into the city (b.grant).
   Round 5 (b.grant.how): a trophy goes to the winner of a world race who takes its choice; a relic comes with one choice of
   a saga chapter; a crown with every choice of the saga's last chapter. */
function stop(t){ return /[.!?]$/.test(tagless(t).trim()) ? '' : '.'; }
function sagaOf(name){ return 'the '+esc(name.replace(/^The /, ''))+' saga'; }   /* "The Silk Road" -> "the Silk Road saga" */
function grantLine(b){
  var g = b.grant;
  if (g.how === 'race') return '<p class="grant">Won only in the world race '+ilink(g.ev, tagless(g.title))+': the winner may take it, with the choice “'+g.c+'”'+stop(g.c)+' No city can build it, and no more than one can exist in the world.</p>';
  if (g.how === 'relic') return '<p class="grant">Granted only by chapter '+g.k+' of '+g.n+' of '+sagaOf(g.saga)+', '+ilink(g.ev, tagless(g.title))+', with the choice “'+g.c+'”'+stop(g.c)+' No city can build it.</p>';
  /* round 6: a spirit is chosen in the capital on entering an era; a Departure Hall is raised by its worldship's departure */
  if (g.how === 'spirit') return '<p class="grant">Chosen only in '+ilink(g.ev, g.title)+', the Spirit of the Age (choice '+g.k+' of 3): “'+g.c+'”'+stop(g.c)+' It stands in the capital. No city can build it.</p>';
  if (g.how === 'depart') return '<p class="grant">Raised only when the '+ilink(g.unit, g.un)+' departs from the city for '+esc(g.star)+', taking '+g.pop+' citizens with it. No city can build it, and the ship can be built only once in the world.</p>';
  /* round 8: markers of the destinies, buildings a great person or a unit founds, the levels of Preparedness, lessons of the
     Great Filters, Epilogue rewards and the offer's two answers */
  if (g.how === 'marker') return '<p class="grant">No city builds it: the game grants it when this holds: '+esc(g.rule)+' ('+esc(g.when)+')'+(g.gate && BIX[g.gate] ? ', once you own '+blink(g.gate) : '')+'.</p>';
  if (g.how === 'gp') return '<p class="grant">No city builds it: a '+esc(listOr(g.by))+' founds it'+(g.holy ? ' in the holy city of '+esc(g.holy) : '')+'.</p>';
  if (g.how === 'unit') return '<p class="grant">No city builds it: '+esc(listOr(g.by))+' can found it in a city.</p>';
  if (g.how === 'level') return '<p class="grant">No city builds it: the city has it while its '+esc(g.prop)+' lies between '+(g.min <= -1000000 ? 'the lowest value' : fmt(g.min))+' and '+(g.max >= 1000000 ? 'the highest' : fmt(g.max))+'.</p>';
  if (g.how === 'events') return '<p class="grant">Granted only by events: '+g.evs.map(function(x){ return ilink(x.ev, x.title)+', with the choice “'+x.c+'”'; }).join('; ')+'. No city can build it.</p>';
  if (g.how === 'lesson' || g.how === 'epilogue' || g.how === 'offer' || g.how === 'event8') return '<p class="grant">Granted only by '+(g.how === 'lesson' ? 'the trial of a Great Filter, ' : g.how === 'epilogue' ? 'the Epilogue ' : g.how === 'offer' ? 'the offer of the Great Filters, ' : 'the event ')+ilink(g.ev, g.title)+', with the choice “'+g.c+'”'+stop(g.c)+' No city can build it.</p>';
  if (g.how === 'crown') return '<p class="grant">The crown of '+sagaOf(g.saga)+': every choice of its last chapter, '+ilink(g.ev, tagless(g.title))+', puts it into the city that finished the chapter. No city can build it.</p>';
  return '<p class="grant">Granted only by the event '+ilink(g.ev, g.title)+', with the choice “'+g.c+'”'+stop(g.c)+' No city can build it.</p>';
}
var KIND5 = {race:['Trophy','WW'], relic:['Relic','NW'], crown:['Crown','WW'], spirit:['Spirit','NW'], depart:['Departure hall','NW']};
var GOT = {race:'won in a world race', relic:'granted by a saga', crown:'granted by a saga', spirit:'chosen on entering an era', depart:'raised by a departure',
  marker:'granted on a destiny\'s road', gp:'founded by a great person', unit:'founded by a unit', level:'given by its Preparedness', events:'granted by events', lesson:'learnt in a Great Filter', epilogue:'granted by an Epilogue', offer:'the answer to the Great Filters', event8:'granted by an event'};
function kindTag(b){ var k = b.grant && KIND5[b.grant.how]; return k ? '<span class="tag tag-'+k[1]+'">'+k[0]+'</span>' : '<span class="tag tag-'+b.cls+'">'+CLS[b.cls]+'</span>'; }
function card(b){
  var kv = '<dt>'+(b.grant ? 'Stands on' : 'Built on')+'</dt><dd>'+esc(b.where.join(', '))+'</dd>';
  if (b.req.length) kv += '<dt>'+(b.game ? 'Also requires' : 'Requires')+'</dt><dd><ul>'+li(b.req)+'</ul></dd>';
  kv += '<dt>Obsolete</dt><dd>'+(b.obs ? 'with '+esc(b.obs) : 'never')+'</dd>';
  if (b.notes.length) kv += '<dt>Notes</dt><dd><ul>'+li(b.notes)+'</ul></dd>';
  if (b.game && b.eff.length) kv += '<dt>From the files</dt><dd><ul>'+li(b.eff)+'</ul></dd>';
  var sp = b.sp && PICS['p:'+b.sp] ? '<figure class="splash">'+spr('p:'+b.sp, b.n, 'Painting shown when '+b.n+' is completed')+'<figcaption>Painting shown when the wonder is completed</figcaption></figure>' : '';
  var body = gameBlock(b);
  return '<article class="card" id="c-'+b.id+'"><div class="card-h">'+icon(b.ic,56)+
    '<div class="card-t"><h3>'+esc(b.n)+'</h3><div class="meta">'+kindTag(b)+newtag(b)+era(b.era)+'<span>'+(b.tech ? esc(b.tech) : b.via ? esc(b.via) : !b.grant || !b.grant.how ? 'granted by an event' : GOT[b.grant.how])+'</span></div></div>'+
    (b.cost < 0 ? '<div class="cost"><b>–</b><span>'+(b.grant && (b.grant.how === 'gp' || b.grant.how === 'unit') ? 'not built by cities' : b.grant && (b.grant.how === 'marker' || b.grant.how === 'level') ? 'granted' : 'event only')+'</span></div>' : '<div class="cost"><b>'+fmt(b.cost)+'</b><span>cost</span></div>')+'</div>'+
    '<p class="strat">'+b.strat+'</p>'+(b.help ? '<p class="strat">'+b.help+'</p>' : '')+(b.grant ? grantLine(b) : '')+body+
    '<details><summary>Requirements and history</summary><dl class="kv">'+kv+'</dl>'+sp+'<div class="pedia">'+b.pedia+'</div></details></article>';
}

/* ---------- buildings view ---------- */
var st = {q:'', cls:'all', coll:'all', era:'all', sort:'era'};
function chips(host, key, opts){
  var h = document.getElementById(host);
  opts.forEach(function(o){
    var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.id = host+'-'+o[0];
    b.innerHTML = esc(o[1])+'<span>'+o[2]+'</span>'; b.dataset.v = o[0];
    b.addEventListener('click', function(){ st[key] = o[0]; renderBuildings(); });
    h.appendChild(b);
  });
}
function syncControls(){
  ['f-cls','f-coll'].forEach(function(host){
    var key = host === 'f-cls' ? 'cls' : 'coll';
    Array.prototype.forEach.call(document.getElementById(host).querySelectorAll('.chip'), function(b){ b.setAttribute('aria-pressed', String(b.dataset.v === st[key])); });
  });
  document.getElementById('q').value = st.q; document.getElementById('f-era').value = st.era; document.getElementById('f-sort').value = st.sort;
}
function filtered(){
  var q = st.q.trim().toLowerCase();
  var r = R(D.buildings).filter(function(b){
    return (st.cls === 'all' || b.cls === st.cls) && (st.coll === 'all' || b.coll === st.coll) && (st.era === 'all' || b.era === +st.era) && (!q || b._s.indexOf(q) >= 0);
  });
  if (st.sort === 'name') r.sort(function(a,b){ return a.n.localeCompare(b.n); });
  else if (st.sort === 'cost') r.sort(function(a,b){ return a.cost - b.cost || a._o - b._o; });
  else if (st.sort === 'costd') r.sort(function(a,b){ return b.cost - a.cost || a._o - b._o; });
  return r;
}
function paintBuildings(){
  var r = filtered();
  document.getElementById('b-count').textContent = r.length + ' of ' + R(D.buildings).length + ' entries' + (RF ? ' added in round ' + RF : '');
  document.getElementById('b-grid').innerHTML = r.length ? r.map(card).join('') : '<div class="empty"><p>Nothing matches these filters. Clear the search box or pick another era or collection.</p></div>';
  /* the habitat collection comes with the summary of how its chains fit together, folded so that the cards stay in view */
  var intro = document.getElementById('b-intro'), on = st.coll === 'habitat' && !!D.orbital && (!RF || RF === 3);
  if (on !== (intro.dataset.on === '1')){
    intro.innerHTML = on ? '<details class="page"><summary>Orbital megacities: how these buildings fit together</summary><div class="sec">'+megacities(true)+'</div></details>' : '';
    intro.dataset.on = on ? '1' : '';
  }
  intro.hidden = !on;
}
function renderBuildings(){ syncControls(); paintBuildings(); }
function setupBuildings(){
  chips('f-cls', 'cls', [['all','All',D.buildings.length],['WW','World Wonders',count(function(b){return b.cls==='WW';})],['NW','National Wonders',count(function(b){return b.cls==='NW';})],['B','Buildings',count(function(b){return b.cls==='B';})]]);
  chips('f-coll', 'coll', [['all','All',D.buildings.length]].concat(Object.keys(COLL).map(function(k){ return [k, COLL[k], count(function(b){return b.coll===k;})]; })));
  var sel = document.getElementById('f-era');
  sel.innerHTML = '<option value="all">All eras</option>' + D.eras.map(function(e,i){ return '<option value="'+i+'">'+e+' ('+count(function(b){return b.era===i;})+')</option>'; }).join('');
  sel.addEventListener('change', function(){ st.era = sel.value; renderBuildings(); });
  document.getElementById('f-sort').addEventListener('change', function(e){ st.sort = e.target.value; renderBuildings(); });
  var t; document.getElementById('q').addEventListener('input', function(e){ clearTimeout(t); var v = e.target.value; t = setTimeout(function(){ st.q = v; paintBuildings(); }, 120); });
  renderBuildings();
}
var pending = null;
function gotoBuilding(id){
  var b = BIX[id]; if (!b) return;
  st = {q:b.n, cls:'all', coll:'all', era:'all', sort:'era'}; pending = 'c-'+id;
  if (RF && b.r !== RF) setRF(0);
  if (location.hash === '#buildings') show('buildings'); else location.hash = 'buildings';
}
/* jump to the card of a building, unit, tile improvement, event or guide page */
function gotoItem(id){
  if (BIX[id]){ gotoBuilding(id); return; }
  if (EVX[id]){   /* an event card: clear the event filters so that the card is shown */
    evf = 'all'; eve = 'all'; built.events = 0; pending = 'e-'+id;
    if (RF && EVX[id].r !== RF) setRF(0);
    if (location.hash === '#events') show('events'); else location.hash = 'events';
    return;
  }
  if (EPX[id]){   /* round 5: a race, saga or chapter on the Epics tab */
    pending = EPX[id];
    if (RF && RF !== 5) setRF(0);
    if (location.hash === '#epics') show('epics'); else location.hash = 'epics';
    return;
  }
  var v8 = TPX[id] ? techView(id) : TCX[id] ? (TCX[id].r === 8 ? 'crescendo' : 'tapestry') : PR8[id] ? 'promotions' : (REL8[id] || CORP8[id]) ? 'society' : IM8[id] ? 'tiles' : null;
  if (v8){
    pending = (TPX[id] ? 'tt-' : TCX[id] ? 'tc-' : PR8[id] ? 'pr-' : IM8[id] ? 'i-' : '') + id;
    var r8 = (TPX[id] || TCX[id] || {}).r || 8; if (RF && r8 !== RF) setRF(0);
    if (location.hash === '#'+v8) show(v8); else location.hash = v8;
    return;
  }
  var pj = D.projects.filter(function(p){ return p.id === id; })[0];
  if (pj){ pending = 'p-'+id; if (RF && pj.r !== RF) setRF(0); if (location.hash === '#projects') show('projects'); else location.hash = 'projects'; return; }
  var x = UIX[id] || IIX[id] || PGX[id]; if (!x) return;
  var view = UIX[id] ? 'units' : IIX[id] ? 'tiles' : 'guide';
  pending = (UIX[id] ? 'u-' : IIX[id] ? 'i-' : 'pg-') + id;
  if (RF && x.r !== RF) setRF(0);
  if (location.hash === '#'+view) show(view); else location.hash = view;
}
function blink(id){ return '<button type="button" class="linkbtn" data-goto="'+id+'">'+esc(BIX[id].n)+'</button>'; }
function ilink(id, text){ return '<button type="button" class="linkbtn" data-goto="'+id+'">'+esc(text)+'</button>'; }

/* ---------- overview ---------- */
function eraSpan(list){
  if (!list.length) return '';
  var lo = Math.min.apply(null, list.map(function(x){ return x.era; })), hi = Math.max.apply(null, list.map(function(x){ return x.era; }));
  return lo === hi ? ' of the '+D.eras[lo]+' era' : ' from the '+D.eras[lo]+' to the '+D.eras[hi]+' era';
}
function overview(){
  var ww = count(function(b){return b.cls==='WW';}), nw = count(function(b){return b.cls==='NW';}), bb = count(function(b){return b.cls==='B';});
  var choices = sum(D.events, function(e){ return e.choices.length; });
  var names = sum(D.people, function(p){ return p.names.length; });
  function namesOf(r){ return sum(D.people, function(p){ return p.names.filter(function(x){ return x.r===r; }).length; }); }
  var E5 = D.epics, chap5 = E5 ? sum(E5.sagas, function(s){ return s.chapters.length; }) : 0;
  var T7 = D.tapestry;
  var C8o = D.crescendo;
  var tiles = (T7 ? [[T7.techs.length + (C8o ? C8o.techs.length : 0),'technologies woven into the tree'],[T7.civics.length + (C8o ? C8o.civics.length : 0),'civics'],[T7.res.length + (D.firmament ? D.firmament.res.length : 0),'map resources']] : []).concat(C8o ? [[C8o.destinies.length,'destinies, four of them new victories'],[C8o.promos.length,'promotions'],[C8o.rels.length + C8o.corps.length,'religions and corporations']] : []).concat(D.atlas ? [[D.atlas.nw.length,'natural wonders']] : []).concat([[ww,'World Wonders'],[nw,'National Wonders'],[bb,'ordinary buildings'],[D.bonuses.length,'trade goods'],[D.improvements.length + (D.firmament ? D.firmament.impr.length : 0) + (D.strata ? D.strata.counts.own : 0),'tile improvements'],[D.events.length,'events']])
    .concat(E5 ? [[E5.races.length,'world races'],[chap5,'saga chapters']] : [])
    .concat([[D.units.length,'units'],[D.projects.length,'projects'],[D.leaders.length,'leaders'],[D.civs.length,'new civilizations'],[names,'great-people names'],[D.pages.length,'Civilopedia pages and '+D.hints.length+' loading-screen hints'],[artFound,'painted pictures']]);
  var picks = ['BUILDING_HZ_LAETOLI_FOOTPRINTS','BUILDING_HZ_DUNMORE_PINEAPPLE','BUILDING_HZ_BROOKLYN_BRIDGE','BUILDING_HZ_CHAIN_HOME'].filter(function(x){ return BIX[x] && BIX[x].sp; }).map(function(x){ return BIX[x]; });
  var fut = D.buildings.filter(function(b){ return b.coll==='future' && b.sp; }); if (fut.length) picks.push(fut[fut.length-1]);
  var orb = D.buildings.filter(function(b){ return b.coll==='owonder' && b.sp; }); if (orb.length) picks.push(orb[orb.length-1]);
  var ice = D.buildings.filter(function(b){ return b.coll==='ice' && b.sp; })[0]; if (ice && picks.length < 6) picks.push(ice);
  picks = picks.slice(0,6);
  var skip = picks.length === 6 ? {1:1, 3:1} : picks.length === 5 ? {4:1} : {};
  var strip = picks.map(function(b, i){ return '<figure'+(skip[i] ? ' class="opt"' : '')+'>'+pic('s', b.sp, b.n, b.n, 720, 480)+'<figcaption>'+esc(b.n)+'<br>'+D.eras[b.era]+'</figcaption></figure>'; }).join('');
  /* a card: view, collection, title, figure, text, round whose filter the card switches on (0 = show everything) */
  function C(c){ return '<a class="coll" href="#'+c[0]+'"'+(c[1]?' data-coll="'+c[1]+'"':'')+(c[5]?' data-r="'+c[5]+'"':'')+'><h3>'+c[2]+'<span>'+c[3]+'</span></h3><p>'+c[4]+'</p></a>'; }
  function nch(list){ return sum(list, function(e){ return e.choices.length; }); }
  function inColl(k){ return D.buildings.filter(function(b){ return b.coll===k; }); }
  function wwnw(list){ return list.filter(function(b){return b.cls==='WW';}).length+' World Wonders and '+list.filter(function(b){return b.cls==='NW';}).length+' National Wonders'; }
  var ev1 = inRound(D.events, 1), ev2 = inRound(D.events, 2), ev3 = inRound(D.events, 3);
  var un1 = inRound(D.units, 1), un2 = inRound(D.units, 2), un3 = inRound(D.units, 3);
  var fw = inColl('future'), hab = inColl('habitat'), ow = inColl('owonder'), pw = inColl('power');
  var newciv = D.leaders.filter(function(l){ return l.newciv; }).length;
  var h1 = inRound(D.hints, 1).length, h2 = inRound(D.hints, 2).length, h3 = inRound(D.hints, 3).length;
  var p1 = inRound(D.pages, 1).length, p2 = inRound(D.pages, 2).length, p3 = inRound(D.pages, 3).length;
  var g1 = inRound(D.bonuses, 1), g3 = inRound(D.bonuses, 3), im3 = inRound(D.improvements, 3);
  var O = D.orbital;
  var seeds = un3.filter(function(u){ return u.mission && u.mission.kind==='found'; }), liners = un3.filter(function(u){ return u.mission && u.mission.kind==='join'; });
  var kinds3 = D.people.filter(function(p){ return p.names.some(function(x){ return x.r===3; }); }).length;
  var round3 = [
    ['buildings','habitat','Orbital habitats', hab.length+' entries', (O ? plural(O.hulls.length,'habitat hull')+', '+plural(O.life.length,'life-support building')+' and '+plural(O.lines.length,'district line')+' whose yields grow with the city\'s population' : 'Buildings of orbital cities')+', plus the buildings tied to the new tile improvements.', 3],
    ['buildings','owonder','Orbital wonders', ow.length+' entries', wwnw(ow)+' of the orbital age'+eraSpan(ow)+'.', 3],
    ['buildings','power','Power beaming and trade', pw.length+' entries', 'Transmitters in orbital cities, receivers on Earth and in the colonies, and the buildings that use what orbit exports.', 3],
    ['goods',null,'Goods made in orbit', plural(g3.length,'good'), esc(listAnd(g3.map(function(g){ return g.n; })))+': made in orbital cities and received on the worlds.', 3],
    ['tiles',null,'Open-space improvements', plural(im3.length,'improvement'), 'Habitats that grow while a city works them, and a mirror swarm for production. '+plural(D.workers.length,'space worker')+' already in the mod can build them.', 3],
    ['units',null,'Seed ships and liners', plural(un3.length,'unit'), plural(seeds.length,'seed ship')+' that found a city in open space with citizens and buildings already in place, and '+plural(liners.length,'liner')+' that carry citizens to an orbital city.', 3],
    ['events',null,'Events of orbital cities', plural(ev3.length,'event'), nch(ev3)+' choices about life in a spinning city, including '+plural(ev3.filter(function(e){ return e.kind==='chronicle'; }).length,'milestone')+'.', 3],
    ['guide',null,'Guide pages and hints', p3+' pages, '+h3+' hints', 'Civilopedia pages that explain orbital megacities step by step, and new loading-screen hints.', 3],
    ['projects',null,'Great people', plural(namesOf(3),'name'), 'Pioneers of spaceflight and space settlement join the names of '+plural(kinds3,'kind')+' of great people.', 3]
  ].map(C).join('');
  /* round 4: every number below is counted from D */
  var ev4 = inRound(D.events, 4), un4 = inRound(D.units, 4), set4 = inRound(D.sets, 4);
  var fo = inColl('folly'), cu = inColl('curio'), me = inColl('memorial');
  var h4 = inRound(D.hints, 4).length, p4 = inRound(D.pages, 4).length;
  var kinds4 = D.people.filter(function(p){ return p.names.some(function(x){ return x.r===4; }); }).length;
  function ofBatch(list, b){ return list.filter(function(x){ return x.batch === b; }).length; }
  /* "10 World Wonders and 2 National Wonders", "8 World Wonders, 1 National Wonder and 3 ordinary buildings" */
  function kindsOf(list){ return listAnd([['WW','World Wonder'],['NW','National Wonder'],['B','ordinary building']].map(function(k){ var n = list.filter(function(b){ return b.cls===k[0]; }).length; return n ? plural(n, k[1]) : ''; }).filter(Boolean)); }
  var stay4 = un4.filter(function(u){ return u.mission && u.mission.kind === 'perform' && u.mission.home.spec; }).length;
  var once4 = ev4.every(function(e){ return !e.recurring && e.weight !== -1; });
  var round4 = [
    ['buildings','folly','Follies', fo.length+' entries', kindsOf(fo)+' built mainly for delight'+eraSpan(fo)+', each with one modest effect that fits its story.', 4],
    ['buildings','curio','Cabinets of curiosity', cu.length+' entries', kindsOf(cu)+': collections, puzzles and hoax machines'+eraSpan(cu)+'.', 4],
    ['legacy',null,'A set for the collector', plural(set4.length,'set'), set4.map(function(s){ return esc(BIX[s.id].n)+', a '+CLS[BIX[s.id].cls]+' for a civilization that owns '+esc(listAnd(s.members.map(function(m){ return m.n; }))); }).join('; ')+'.', 4],
    ['units',null,'Travelling players', plural(un4.length,'troupe'), 'Touring troupes'+eraSpan(un4)+' with a new action, Perform: culture and a festival at home, ticket money and goodwill abroad.'+(stay4 ? (stay4 === 1 ? ' The latest troupe also stays' : ' The '+stay4+' later troupes also stay')+' on in your city as resident performers.' : ''), 4],
    ['events',null,'Happy accidents, hoaxes and animals', plural(ev4.length,'event'), ofBatch(ev4,'QA')+' happy accidents, '+ofBatch(ev4,'QH')+' hoaxes, manias and bloodless wars, and '+ofBatch(ev4,'QZ')+' famous animals: '+nch(ev4)+' choices'+(once4 ? ', each story at most once a game' : '')+'.', 4],
    ['buildings','memorial','Animal memorials', me.length+' entries', 'Buildings no city can build: only the story of a famous animal can leave one in your city.', 4],
    ['guide',null,'Guide pages and hints', p4+' pages, '+h4+' hints', 'Civilopedia pages that introduce the curiosities, and new loading-screen hints.', 4],
    ['projects',null,'Great people', plural(namesOf(4),'name'), 'Performers, showmen, accidental discoverers and builders of follies join the names of '+plural(kinds4,'kind')+' of great people.', 4]
  ].map(C).join('');
  /* round 5: every number below is counted from D.epics and the round-5 entries of D */
  var round5 = '';
  if (E5){
    var tr5 = inColl('trophy'), re5 = inColl('relic'), cr5 = inColl('crown');
    var h5 = inRound(D.hints, 5).length, p5 = inRound(D.pages, 5).length;
    var kinds5 = D.people.filter(function(p){ return p.names.some(function(x){ return x.r===5; }); }).length;
    var future5 = E5.races.filter(function(r){ return r.join.length; }).length;
    round5 = [
      ['epics',null,'World races', plural(E5.races.length,'race'), 'Famous firsts'+eraSpan(E5.races)+(future5 ? ', the last '+plural(future5,'race')+' in the Sol age' : '')+'. Every civilization can join; the first to reach the goal wins, and no more than one of each trophy can exist in the world.', 5],
      ['epics',null,'Sagas', plural(E5.sagas.length,'saga')+', '+chap5+' chapters', esc(listAnd(E5.sagas.map(function(s){ return s.name; })))+': chains of quests from the first ages to the Sol age, each chapter with a goal and a choice of rewards.', 5],
      ['buildings','trophy','Race trophies', tr5.length+' entries', 'One for each race. No city can build them; the winner of the race may take its trophy.', 5],
      ['buildings','relic','Saga relics', re5.length+' entries', 'Rewards of saga chapters that no city can build. They change hands with their city.', 5],
      ['buildings','crown','Saga crowns', cr5.length+' entries', 'One for each saga, the reward of its last chapter. A crown is never captured: it is lost with its city.', 5],
      ['guide',null,'Guide pages and hints', p5+' pages, '+h5+' hints', 'Civilopedia pages that explain the races and list every saga chapter, and new loading-screen hints.', 5],
      ['projects',null,'Great people', plural(namesOf(5),'name'), 'Explorers, scholars, travellers, mapmakers, aviators and healers join the names of '+plural(kinds5,'kind')+' of great people.', 5]
    ].map(C).join('');
  }
  /* round 6: every number below is counted from D.atlas and the round-6 entries of D */
  var round6 = '';
  if (D.atlas){
    var A6 = D.atlas, ev6 = inRound(D.events, 6), e6 = A6.nw.filter(function(x){ return x.where === 'earth'; }).length;
    function evk(k){ return ev6.filter(function(e){ return e.kind === k; }); }
    var h6 = inRound(D.hints, 6).length, p6 = inRound(D.pages, 6).length;
    var kinds6 = D.people.filter(function(p){ return p.names.some(function(x){ return x.r===6; }); }).length;
    round6 = [
      ['atlas',null,'Natural wonders', plural(A6.nw.length,'wonder'), e6+' on the Earth and '+(A6.nw.length-e6)+' in the Solar System, each a place on the map with new 3D models, a painting and a true story.', 6],
      ['buildings','nature','Wonders of Nature', inColl('nature').length+' entries', 'A building for each new natural wonder, for a city that has the wonder in its work radius.', 6],
      ['buildings','landmark','Landmarks', inColl('landmark').length+' entries', 'A line of buildings any city near a natural wonder can build, from pilgrims\' lodgings to planetary parks.', 6],
      ['atlas',null,'The Great Survey', '1 question', 'Puts the new wonders into a game whose map has none: a running game, a scenario or a hand-made map.', 6],
      ['atlas',null,'Spirit of the Age', plural(A6.ages.length,'era')+', '+inColl('spirit').length+' spirits', 'On entering each era every civilization chooses one of three spirits for its whole empire.', 6],
      ['leaders',null,'Peoples', plural(inRound(D.civs, 6).length,'civilization')+', '+plural(inRound(D.leaders, 6).length,'leader'), esc(listAnd(inRound(D.civs, 6).map(function(c){ return c.short; })))+'.', 6],
      ['atlas',null,'Outbound', plural(A6.outbound.wonders.length,'wonder')+', '+plural(A6.outbound.ships.length,'worldship'), 'Telescopes and probes with '+plural(evk('report').length,'report')+' that come back; worldships that leave for good, their halls and '+plural(evk('letter').length,'letter')+'.', 6],
      ['events',null,'Stories, reports and letters', plural(ev6.length,'event'), sum(ev6, function(e){ return e.choices.length; })+' choices; each comes once and is paced over the turns, not drawn at random.', 6],
      ['guide',null,'Guide pages and hints', p6+' pages, '+h6+' hints', 'Civilopedia pages that list every wonder, landmark, story, spirit, people and worldship, and new loading-screen hints.', 6],
      ['projects',null,'Great people', plural(namesOf(6),'name'), 'New names for '+plural(kinds6,'kind')+' of great people.', 6]
    ].map(C).join('');
  }
  /* round 7: every number below is counted from D.tapestry and the round-7 entries of D */
  var round7 = '';
  if (T7){
    var th7 = inColl('thread'), rw7 = inColl('reswork'), ev7 = inRound(D.events, 7);
    var h7 = inRound(D.hints, 7).length, p7 = inRound(D.pages, 7).length, nc7 = T7.cats.filter(function(c){ return c.new; });
    round7 = [
      ['tapestry',null,'Technologies', plural(T7.techs.length,'technology','technologies'), 'In '+T7.threads.length+' threads, from '+esc(T7.threads[0].n.toLowerCase())+' to '+esc(T7.threads[T7.threads.length-1].n.toLowerCase())+', each woven into the tree: '+T7.weave.changed+' existing technologies now require one of them.', 7],
      ['buildings','thread','Buildings and wonders of the threads', th7.length+' entries', kindsOf(th7)+'; each thread is crowned by a National Wonder.', 7],
      ['tapestry',null,'Civics', plural(T7.civics.length,'civic'), 'Choices beside the old civics of their era, and two new categories: '+esc(listAnd(nc7.map(function(c){ return c.n; })))+'.', 7],
      ['tapestry',null,'Map resources', plural(T7.res.length,'resource'), 'New resources of the Earth, each with its map symbol, the improvements that work it and '+plural(rw7.length,'building')+' that use it.', 7],
      ['tapestry',null,'Re-homes', plural(T7.weave.rehomes,'move'), T7.weave.movedB+' buildings, '+T7.weave.movedU+' units and '+T7.weave.movedR+' resources that existed before now come with the new technology they belong to.', 7],
      ['events',null,'Stories', plural(ev7.length,'story','stories'), sum(ev7, function(e){ return e.choices.length; })+' choices: three true stories for each thread, paced over the turns.', 7],
      ['guide',null,'Guide pages and hints', p7+' pages, '+h7+' hints', 'Civilopedia pages that walk through the woven tree thread by thread, and new loading-screen hints.', 7]
    ].map(C).join('');
  }
  /* round 8: every number below is counted from D.crescendo and the round-8 entries of D */
  var round8 = '';
  if (D.crescendo){
    var CC = D.crescendo, b8 = inRound(D.buildings, 8), u8 = inRound(D.units, 8), e8 = inRound(D.events, 8);
    function c8(k){ return b8.filter(function(b){ return b.coll === k; }); }
    round8 = [
      ['crescendo',null,'Technologies', plural(CC.techs.length,'technology','technologies'), 'In '+plural(CC.groups.filter(function(g){ return g.kind === 'thread'; }).length,'thread')+', the roads of the destinies and the Filters, and six founding technologies; '+CC.weave.changed+' existing technologies now require one of them.', 8],
      ['buildings','crescendo','Buildings and wonders of the threads', c8('crescendo').length+' entries', kindsOf(c8('crescendo'))+'; each thread is crowned by a capstone.', 8],
      ['destinies',null,'Five destinies', plural(CC.destinies.length,'road'), 'The Swarm, the Voyage, the Garden, the Concord and the Chronicle, with stations, finales and Epilogues; four of them are new victories.', 8],
      ['destinies',null,'The Great Filters', plural(CC.filters.list.length,'crisis','crises'), 'Late crises a civilization must survive: a warning, a trial and what being prepared changes.', 8],
      ['crescendo',null,'Civics', plural(CC.civics.length,'civic'), 'Choices beside the old civics, and a new category: '+esc(listAnd(CC.cats.filter(function(c){ return c.new; }).map(function(c){ return c.n; })))+'.', 8],
      ['units',null,'Units', plural(u8.length,'unit'), 'Units for every age, the Fleet of Sol, missionaries, executives, seedships, culture units and animals, with their upgrade lines.', 8],
      ['promotions',null,'Promotions', plural(CC.promos.length,'promotion'), plural(CC.plines.length,'line')+', the traditions of the capstones, and unit combats for the Fleet of Sol.', 8],
      ['society',null,'Faith and society', plural(CC.rels.length,'religion')+', '+plural(CC.corps.length,'corporation'), 'Preparedness, a new property of every city, '+plural(CC.specs.length,'specialist')+' and '+plural(CC.esp.length,'espionage mission')+'.', 8],
      ['world',null,'Animals and native cultures', plural(CC.animals.length,'animal')+', '+plural(CC.cultures.length,'culture'), 'Wild animals with their subdued forms, and the world-unique wonders, resources and units of native cultures.', 8],
      ['tiles',null,'Improvements and routes', plural(CC.impr.length,'improvement')+', '+plural(CC.routes.length,'route'), 'For the sea, the tundra and the ice, late Earth and the living worlds.', 8],
      ['projects',null,'Projects', plural(inRound(D.projects, 8).length,'project'), 'Great undertakings of all ages, and the projects of the destinies.', 8],
      ['buildings','almanac','The Almanac', c8('almanac').length+' entries', kindsOf(c8('almanac'))+' for themes no thread owns.', 8],
      ['events',null,'Stories and events', plural(e8.length,'event'), sum(e8, function(e){ return e.choices.length; })+' choices: true stories of the threads, the events of the destinies and of the Great Filters.', 8],
      ['guide',null,'Guide pages and hints', inRound(D.pages, 8).length+' pages, '+inRound(D.hints, 8).length+' hints', 'Civilopedia pages that walk through the round, and new loading-screen hints.', 8]
    ].map(C).join('');
  }
  var eras2 = [], seen = {}; ev2.forEach(function(e){ if (e.era !== null && !seen[e.era]){ seen[e.era] = 1; eras2.push(e.era); } }); eras2.sort(function(a,b){ return a-b; });
  var round2 = [
    ['buildings','future','Future wonders of Earth', fw.length+' entries', wwnw(fw)+' for Earth in the Nanotech, Transhuman and Stellar eras.', 2],
    ['events',null,'Events of the Earth eras', ev2.length+' events', nch(ev2)+' choices'+(eras2.length ? ' from the '+D.eras[eras2[0]]+' to the '+D.eras[eras2[eras2.length-1]]+' era' : '')+', including '+plural(ev2.filter(function(e){ return e.kind==='chronicle'; }).length,'milestone')+'.', 2],
    ['units',null,'Units for the Earth eras', un2.length+' units', 'Units that fill gaps in the upgrade lines'+(un2.length ? ', from the '+D.eras[Math.min.apply(null, un2.map(function(u){ return u.era; }))]+' to the '+D.eras[Math.max.apply(null, un2.map(function(u){ return u.era; }))]+' era' : '')+'.', 2],
    ['projects',null,'Projects and great people', D.projects.length+' projects, '+namesOf(2)+' names', 'World and team projects'+(D.projects.length ? ' from the '+D.eras[D.projects[0].era]+' era on' : '')+', and new names for '+D.people.length+' kinds of great people.', 2],
    ['leaders',null,'Leaders and civilizations', D.leaders.length+' leaders, '+D.civs.length+' civilizations', newciv+' leaders head new civilizations; '+(D.leaders.length-newciv)+' join civilizations that are already in the mod.', 0],
    ['guide',null,'Civilopedia pages and hints', p2+' pages, '+h2+' hints', 'Civilopedia pages that list what round 2 adds, and new loading-screen hints about how Caveman2Cosmos plays.', 2],
    ['perf',null,'Faster turns', ((PERF.B.own.orig[0]+PERF.B.own.orig[1])/2).toFixed(1)+' s → '+((PERF.B.own.r2[0]+PERF.B.own.r2[1])/2).toFixed(1)+' s', 'Your empire\'s part of a turn in your late game, measured before and after. The game engine was rebuilt with speed fixes and checked to play exactly the same game.', 0]
  ].map(C).join('');
  var colls = [
    ['buildings','history','Wonders of the ages', count(function(b){return b.coll==='history';})+' entries', count(function(b){return b.coll==='history'&&b.cls==='WW';})+' World Wonders and '+count(function(b){return b.coll==='history'&&b.cls==='B';})+' ordinary buildings from the Prehistoric era to the Information era, most on a technology that had no wonder of its own.'],
    ['legacy',null,'Legacy sets', D.sets.length+' sets', 'National Wonders that can only be built by a civilization that owns a particular group of World Wonders.'],
    ['buildings','ice','Uranus and Neptune', count(function(b){return b.coll==='ice';})+' entries', 'Buildings for cities at the two ice giants and their moons Umbriel and Triton, including two World Wonders and two National Wonders.'],
    ['goods',null,'Trade goods of the Solar System', g1.length+' goods', 'Manufactured resources made in space or on Earth, with '+count(function(b){return b.coll==='trade';})+' buildings that produce them, ship them home and use them.'],
    ['events',null,'Events of the Solar System', ev1.length+' events', nch(ev1)+' choices: milestones of settling the Solar System, hazards and windfalls of space cities, and events tied to wonders.'],
    ['units',null,'Ships and defenders', un1.length+' units', 'Freighters that carry production and food between space cities, and units that defend colonies.'],
    ['map',null,'Sol map, revision 2', '152 × 152 on Standard', 'The Sol map script was rebuilt: it generates without crashing, places all four giant planets with their moons, and keeps rivers on Earth.'],
    ['guide',null,'Guide and hints', p1+' pages, '+h1+' hints', 'Twelve Civilopedia pages explain the Sol endgame step by step; seven more list the contents of the pack.'],
    ['art',null,'Artwork', artFound+' pictures', 'A unique icon for every building, trade good, unit, tile improvement and project, a painting for every wonder and project, a picture for most events, and portraits and flags for the new leaders and civilizations. The count covers every round.']
  ].map(C).join('');
  /* round 5: races counted by the era a civilization joins them, saga chapters by their own era */
  function epicsIn(i){ return E5 ? E5.races.filter(function(r){ return r.era===i; }).length + sum(E5.sagas, function(s){ return s.chapters.filter(function(c){ return c.era===i; }).length; }) : 0; }
  var rows = D.eras.map(function(e,i){
    var a = count(function(b){return b.era===i&&b.cls==='WW';}), n = count(function(b){return b.era===i&&b.cls==='NW';}), o = count(function(b){return b.era===i&&b.cls==='B';});
    var ne = D.events.filter(function(x){ return x.era===i; }).length;
    return '<tr><td>'+era(i)+'</td><td>'+a+'</td><td>'+n+'</td><td>'+o+'</td><td>'+(a+n+o)+'</td><td>'+ne+'</td>'+(E5 ? '<td>'+epicsIn(i)+'</td>' : '')+'</tr>';
  }).join('');
  return '<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+t[0]+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="strip" style="--n:'+picks.length+'">'+strip+'</div>'+
    overview10(C)+
    overview9(C, kindsOf)+
    (round8 ? '<div class="sec"><h2>New in round 8: Crescendo</h2><p class="lead">The eighth round makes every part of the game louder and ends it in several finales: twenty more threads of technology woven into the tree, five destinies with four new victories, the Great Filters, and the first units, promotions, religions, corporations, specialists, animals, native cultures and city property of the pack. Every entry it added carries a Round 8 label; the seventh switch at the top of the page hides everything else.</p><div class="colls">'+round8+'</div></div>' : '')+
    (round7 ? '<div class="sec"><h2>New in round 7: Tapestry</h2><p class="lead">The seventh round weaves new technologies into the tech tree, in threads that run through the ages: '+esc(listAnd(T7.threads.slice(0, 4).map(function(t){ return t.n.toLowerCase(); }).concat([(T7.threads.length - 4)+' more'])))+', each with its buildings, wonders and a capstone, and with civics, map resources and true stories of its own. Every entry it added carries a Round 7 label; the sixth switch at the top of the page hides everything else.</p><div class="colls">'+round7+'</div></div>' : '')+
    (round6 ? '<div class="sec"><h2>New in round 6: Atlas</h2><p class="lead">The sixth round widens the world itself: new places on the map, new peoples, a choice that marks each age, and a slow road out of the Solar System, travelled no faster than light. Every entry it added carries a Round 6 label; the fifth switch at the top of the page hides everything else.</p><div class="colls">'+round6+'</div></div>' : '')+
    (round5 ? '<div class="sec"><h2>New in round 5: Epics</h2><p class="lead">The fifth round adds quests that run through history: world races that every civilization can join and only one can win, and sagas whose chapters lead from the first ages to the Sol age. Everything in them is real history, or legend told as legend, until the Sol age, whose races and last chapters look ahead. Every entry it added carries a Round 5 label; the fourth switch at the top of the page hides everything else.</p><div class="colls">'+round5+'</div></div>' : '')+
    '<div class="sec"><h2>New in round 4: Curiosities</h2><p class="lead">The fourth round is about the strange, funny and wonderful side of real history: follies, cabinets of curiosity, touring troupes and true stories that may happen to your civilization. Everything in it is real history, or a famous legend told as one; if something sounds too silly to be true, read its history. Every entry it added carries a Round 4 label; the third switch at the top of the page hides everything else.</p><div class="colls">'+round4+'</div></div>'+
    '<div class="sec"><h2>New in round 3: Orbitals</h2><p class="lead">The third round is about cities in orbit. Every entry it added carries a Round 3 label; the second switch at the top of the page hides everything else.</p><div class="colls">'+round3+'</div></div>'+
    (O ? '<div class="sec">'+megacities()+'</div>' : '')+
    '<div class="sec"><h2>New in round 2</h2><p class="lead">The second round of the pack. Every entry it added carries a Round 2 label; the first switch at the top of the page hides everything else.</p><div class="colls">'+round2+'</div></div>'+
    '<div class="sec"><h2>From the first round</h2><div class="colls">'+colls+'</div></div>'+
    '<div class="sec"><h2>New buildings and events by era</h2><p class="lead">The era is that of the technology that unlocks each entry; for an event, the era of the latest thing it needs. The Stellar era is the last era of this build of the mod.'+
    (E5 ? ' A trophy, relic or crown counts in the era of the race or chapter that grants it; races count in the era of the technology with which a civilization joins them, saga chapters in the era of the latest technology the saga has needed so far.' : '')+'</p>'+
    '<div class="tablebox"><table><thead><tr><th>Era</th><th>World Wonders</th><th>National Wonders</th><th>Buildings</th><th>All buildings</th><th>Events</th>'+(E5 ? '<th>Races and saga chapters</th>' : '')+'</tr></thead><tbody>'+rows+'</tbody><tfoot><tr><td>All eras</td><td>'+ww+'</td><td>'+nw+'</td><td>'+bb+'</td><td>'+D.buildings.length+'</td><td>'+D.events.length+'</td>'+(E5 ? '<td>'+(E5.races.length+chap5)+'</td>' : '')+'</tr></tfoot></table></div></div>';
}

/* ---------- orbital megacities (round 3) ---------- */
/* Every number in this block comes from D.orbital, which the builder derives from the installed files of batch OH. */
var LINE = {production:'Production', research:'Research', gold:'Gold', culture:'Culture', civic:'Crime', citizens:'Specialists'};
/* a table cell that names its column: on a narrow screen the rows of a "fit" table are stacked and each value shows that name */
function tc(label, html, cls){ var c = [cls, html === '–' ? 'nil' : ''].filter(Boolean).join(' '); return '<td'+(c ? ' class="'+c+'"' : '')+' data-th="'+label+'"><div>'+html+'</div></td>'; }
function megacities(bare){   /* bare: without the heading, for the fold in the Buildings view */
  var O = D.orbital;
  function nameCell(id){ var b = BIX[id]; return '<td class="wrap-cell">'+blink(id)+'<small>'+era(b.era)+' · '+esc(b.tech)+'</small></td>'; }
  function per100(n){ return n ? signed(n) : '–'; }
  function yl(ys){ return ys.map(function(y){ return signed(y[1])+' '+y[0]; }).join(', '); }
  var gates = O.hulls.filter(function(h){ return h.gate; });
  var where = BIX[O.hulls[0].id].where.map(function(w){ return w.toLowerCase(); }).join(' or ');
  var H = ['Cost', 'Food', 'Happiness per 100 citizens', 'Happiness, flat', 'City size needed to build it'];
  var hullRows = O.hulls.map(function(h){
    return '<tr>'+nameCell(h.id)+tc(H[0], fmt(BIX[h.id].cost))+
      tc(H[1], signed(h.food)+h.more.map(function(m){ return '<small>'+signed(m[1])+' with '+esc(m[0])+'</small>'; }).join(''))+
      tc(H[2], per100(h.hap))+tc(H[3], per100(h.happy))+
      tc(H[4], h.gate ? 'more than '+fmt(h.gate)+' citizens' : '–', 'l')+'</tr>';
  }).join('');
  var S = O.hullSum;
  var hullFoot = '<tr><td>All '+O.hulls.length+' hulls</td>'+tc(H[0], fmt(sum(O.hulls, function(h){ return BIX[h.id].cost; })))+
    tc(H[1], signed(S.food)+(S.foodAll !== S.food ? '<small>'+signed(S.foodAll)+' with every technology</small>' : ''))+tc(H[2], per100(S.hap))+tc(H[3], per100(S.happy))+'<td></td></tr>';
  var F = ['Cost', 'Health per 100 citizens', 'Health, flat', 'Each turn, per citizen'];
  var lifeRows = O.life.map(function(l){
    return '<tr>'+nameCell(l.id)+tc(F[0], fmt(BIX[l.id].cost))+tc(F[1], per100(l.hea))+tc(F[2], per100(l.health))+
      tc(F[3], (l.per.length ? l.per.map(function(p){ return signed(p[1])+' '+esc(p[0]); }).join(', ') : '–')+
      l.flat.map(function(p){ return '<small>'+signed(p[1])+' '+esc(p[0])+' a turn, whatever the size of the city</small>'; }).join(''), 'wrap-cell')+'</tr>';
  }).join('');
  var L = O.lifeSum;
  var lifeFoot = '<tr><td>All '+O.life.length+' buildings</td>'+tc(F[0], fmt(sum(O.life, function(l){ return BIX[l.id].cost; })))+tc(F[1], per100(L.hea))+tc(F[2], per100(L.health))+
    tc(F[3], L.per.map(function(p){ return signed(p[1])+' '+esc(p[0]); }).join(', '), 'wrap-cell')+'</tr>';
  var width = Math.max.apply(null, O.lines.map(function(l){ return l.steps.length; }));
  /* what a building pays per citizen besides the figure of its line: [name, amount, '' or 'turn' (each turn)] */
  function also(list){
    if (!list || !list.length) return '';
    function part(per, tail){
      var xs = list.filter(function(a){ return a[2] === per; });
      return xs.length ? '<small>also '+xs.map(function(a){ return signed(a[1])+' '+esc(a[0]); }).join(', ')+' per citizen'+tail+'</small>' : '';
    }
    return part('', '')+part('turn', ' each turn');
  }
  var lineRows = O.lines.map(function(l){
    var cells = l.steps.map(function(s){
      var v = l.k === 'citizens' ? s.v.map(function(x){ return '<small>'+esc(x[0])+': '+yl(x[1])+'</small>'; }).join('')
        : '<small>'+signed(s.v)+' '+esc(l.unit)+'</small>';
      return '<td class="wrap-cell">'+blink(s.id)+v+also(s.also)+'</td>';
    });
    while (cells.length < width) cells.push('<td></td>');
    var all = l.k === 'citizens' ? l.sum.map(function(x){ return '<small>'+esc(x[0])+': '+yl(x[1])+'</small>'; }).join('')
      : '<b>'+signed(l.sum)+' '+esc(l.unit)+'</b><small>'+(l.k === 'civic' ? 'per citizen, each turn' : 'per citizen')+'</small>';
    return '<tr><td>'+(LINE[l.k] || esc(l.k))+'</td>'+cells.join('')+tc('Whole line', all+also(l.also), 'wrap-cell')+'</tr>';
  }).join('');
  var free = O.free.map(function(f){ return listAnd(f.ids.map(blink))+' once '+esc(f.tech)+' is known'; });
  var guide = O.guide && PGX[O.guide] ? ' The Civilopedia pages that come with the round explain the reasoning: start with '+ilink(O.guide, PGX[O.guide].t)+'.' : '';
  function th(list){ return list.map(function(x, i){ return '<th'+(i === list.length-1 ? ' class="l"' : '')+'>'+x+'</th>'; }).join(''); }
  return (bare ? '' : '<h2>Orbital megacities</h2>')+
    '<p class="lead">A city founded in '+where+' is an orbital city. Round 3 ties what such a city yields to the number of people living in it. The hull chain feeds and houses them, the life-support chain keeps them healthy, and the districts pay for every citizen. In both chains each building needs the one before it in the same city.'+
    (gates.length ? ' The '+plural(gates.length,'largest hull')+' can only be built in a city with more than '+listAnd(gates.map(function(h){ return fmt(h.gate); }))+' citizens. The city has to stay above that size until the hull is finished; a finished hull keeps working if the city shrinks.' : '')+guide+'</p>'+
    '<h3>The hull chain: food and happiness</h3>'+
    '<div class="tablebox"><table class="fit"><thead><tr><th>Hull</th>'+th(H)+'</tr></thead><tbody>'+hullRows+'</tbody><tfoot>'+hullFoot+'</tfoot></table></div>'+
    '<h3>The life-support chain: health, disease and pollution</h3>'+
    '<div class="tablebox"><table class="fit"><thead><tr><th>Building</th>'+th(F)+'</tr></thead><tbody>'+lifeRows+'</tbody><tfoot>'+lifeFoot+'</tfoot></table></div>'+
    '<h3>The district lines: yields per citizen</h3>'+
    '<div class="tablebox"><table class="fit steps"><thead><tr><th>Line</th><th class="l" colspan="'+width+'">Buildings, in the order their technologies arrive</th><th class="l">Whole line</th></tr></thead><tbody>'+lineRows+'</tbody></table></div>'+
    '<p class="muted" style="font-size:.88rem;max-width:75ch">Per 100 citizens means a share of the city\'s population, so the amount grows with the city; the flat amounts do not. The Specialists line pays for every working specialist of the kind named, in that city only.'+
    (free.length ? ' A newly founded orbital city starts with '+free.join('; with ')+'.' : '')+'</p>';
}

/* ---------- legacy sets ---------- */
function legacy(){
  var list = R(D.sets);
  if (!list.length) return noneR('The legacy sets');
  var rows = list.map(function(s){
    var b = BIX[s.id];
    var mem = s.members.map(function(m){
      var note = !m.own ? 'Wonder that was already in the mod' : (m.obs ? D.eras[m.era]+' era · obsolete with '+esc(m.obs) : '<span class="anchor">'+D.eras[m.era]+' era · never obsolete</span>');
      return '<div class="member">'+icon(m.ic,40)+'<div>'+(m.own ? blink(m.id) : '<b>'+esc(m.n)+'</b>')+'<small>'+note+'</small></div></div>';
    }).join('');
    return '<article class="rowcard"><div><div class="card-h">'+icon(b.ic,56)+'<div class="card-t"><h3>'+esc(b.n)+'</h3><div class="meta"><span class="tag tag-NW">National Wonder</span>'+newtag(b)+era(b.era)+'<span>'+esc(b.tech)+'</span></div></div><div class="cost"><b>'+fmt(b.cost)+'</b><span>cost</span></div></div>'+
      '<p class="strat">'+b.strat+'</p>'+gameBlock(b)+'</div>'+
      '<div><span class="label">World Wonders you must own</span><div class="members">'+mem+'</div></div></article>';
  }).join('');
  var r4 = list.filter(function(s){ return s.r === 4; }).map(function(s){ return esc(BIX[s.id].n); });
  return '<p class="lead">A legacy set rewards a civilization for collecting related World Wonders. A member that has gone obsolete for you is no longer required, so every set keeps one member that never goes obsolete; without it the reward would become free for everyone.'+
    (r4.length ? ' Round 4 adds '+listAnd(r4)+', the set of a collector of curiosities.' : '')+'</p><div class="rows">'+rows+'</div>';
}

/* ---------- trade goods ---------- */
function goods(){
  var list = R(D.bonuses);
  if (!list.length) return noneR('The trade goods');
  var rows = list.map(function(g){
    var fx = [];
    if (g.health) fx.push((g.health>0?'+':'−')+Math.abs(g.health)+' health in every city connected to it');
    if (g.happy) fx.push((g.happy>0?'+':'−')+Math.abs(g.happy)+' happiness in every city connected to it');
    function bl(ids){ return ids.map(function(id){ var b = BIX[id]; return '<span>'+blink(id)+' <span class="muted">· '+esc(b.where.join(', '))+' · '+esc(b.tech)+'</span></span>'; }).join(''); }
    return '<article class="rowcard"><div><div class="card-h">'+icon(g.ic,56)+'<div class="card-t"><h3>'+esc(g.n)+'</h3><div class="meta"><span class="tag tag-B">Manufactured good</span>'+newtag(g)+era(g.era)+'<span>revealed by '+esc(g.reveal)+(g.trade ? ', traded with '+esc(g.trade) : '')+'</span></div></div></div>'+
      (fx.length ? '<ul class="eff">'+li(fx)+'</ul>' : '')+(g.game ? '<span class="src">In the game</span>'+g.game : '')+
      '<details><summary>Background</summary><div class="pedia">'+g.pedia+'</div></details></div>'+
      '<div><dl class="chain"><dt>Made by</dt><dd>'+bl(g.makers)+'</dd><dt>Used by</dt><dd>'+bl(g.users)+'</dd></dl></div></article>';
  }).join('');
  var n3 = inRound(D.bonuses, 3).length;
  return '<p class="lead">None of these goods appear on the map. Each is produced by a building, becomes available to every connected city, and unlocks or strengthens other buildings. Whether a good made in a space city reaches Earth cities without a terminal building has not been tested in the game.'+
    (n3 && !RF ? ' The '+plural(n3,'good')+' of round 3 '+(n3 === 1 ? 'is' : 'are')+' made in orbital cities.' : '')+'</p><div class="rows">'+rows+'</div>';
}

/* ---------- tile improvements (round 3) ---------- */
var YNAME = ['food', 'production', 'commerce'];
function ywords(y){ var out = []; y.forEach(function(v, i){ if (v) out.push(signed(v)+' '+YNAME[i]); }); return out.join(', '); }
function tilesView(){
  var list = R(D.improvements);
  if (!list.length) return (tiles8() + tiles9() + tiles10()) || noneR('The tile improvements');
  var BX = {}; D.builds.forEach(function(b){ BX[b.id] = b; });
  var cards = list.map(function(i){
    var stats = YNAME.map(function(n, k){ return '<div><b>'+i.y[k]+(i.full[k] !== i.y[k] ? ' → '+i.full[k] : '')+'</b><span>'+n+'</span></div>'; }).join('');
    var rungs = i.rungs.map(function(r){ return '<li>'+ywords(r.y)+' with '+esc(r.tech)+' <span class="muted">· '+D.eras[r.era]+' era</span></li>'; }).join('');
    var by = [], seen = {};
    i.builds.forEach(function(id){ BX[id].by.forEach(function(u){ if (!seen[u.id]){ seen[u.id] = 1; by.push(u.n); } }); });
    var kv = '<dt>Where</dt><dd>'+esc(i.terr.join(', '))+'</dd>'+
      (i.under ? '<dt>Tile itself</dt><dd>'+(ywords(i.under) ? 'The terrain under it yields '+ywords(i.under).replace(/\+/g, '')+' of its own, on top of the figures above' : 'The terrain under it yields nothing of its own')+'</dd>' : '')+
      '<dt>Territory</dt><dd>'+(i.out ? 'Inside your borders, or on tiles that nobody owns' : 'Inside your own borders only')+'</dd>'+
      (i.up ? '<dt>Grows into</dt><dd>'+ilink(i.up.id, i.up.n)+' after '+plural(i.up.turns,'turn')+' of being worked by a city, once '+esc(i.up.tech)+' is known</dd>' : '')+
      (i.from.length ? '<dt>Grows from</dt><dd>'+i.from.map(function(f){ return ilink(f.id, f.n); }).join(', ')+'</dd>' : '')+
      '<dt>If pillaged</dt><dd>'+(i.down ? 'Turns back into '+ilink(i.down.id, i.down.n) : 'Destroyed')+(i.pgold ? '; the pillager gets about '+fmt(i.pgold)+' gold' : '')+'</dd>'+
      '<dt>Built with</dt><dd><ul>'+i.builds.map(function(id){ var b = BX[id]; return '<li>'+esc(b.n)+': '+fmt(b.work)+' work and '+fmt(b.gold)+' gold, with '+esc(b.tech)+'</li>'; }).join('')+'</ul></dd>'+
      '<dt>Built by</dt><dd>'+esc(by.join(', '))+'</dd>'+
      (i.users.length ? '<dt>Buildings</dt><dd><ul>'+i.users.map(function(u){ return '<li>'+blink(u.id)+': '+[u.need ? 'can only be built with one on a tile of yours within the city\'s reach' : '', u.free ? plural(u.free,'free specialist')+' for each one on the city\'s tiles' : ''].filter(Boolean).join('; ')+'</li>'; }).join('')+'</ul></dd>' : '');
    return '<article class="card" id="i-'+i.id+'"><div class="card-h">'+icon(i.ic,56)+'<div class="card-t"><h3>'+esc(i.n)+'</h3><div class="meta"><span class="tag tag-B">Tile improvement</span>'+newtag(i)+era(i.era)+'<span>'+esc(i.tech)+'</span></div></div></div>'+
      '<div class="stats">'+stats+'</div>'+(i.game ? '<span class="src">In the game</span>'+i.game : '')+
      (rungs ? '<span class="src">From the game files</span><ul class="eff">'+rungs+'</ul>' : '')+
      '<dl class="kv">'+kv+'</dl>'+
      '<details><summary>Background</summary><div class="pedia">'+i.pedia+'</div></details></article>';
  }).join('');
  /* growth chains: every improvement nothing grows into, followed along what it grows into */
  var chains = list.filter(function(i){ return i.up && !i.from.length; }).map(function(i){
    var out = [ilink(i.id, i.n)], x = i, guard = 0;
    while (x.up && IIX[x.up.id] && guard++ < 20){ out.push('<i>→ '+plural(x.up.turns,'turn')+' →</i>'); out.push(ilink(x.up.id, x.up.n)); x = IIX[x.up.id]; }
    return '<div class="flow">'+out.join('')+'</div>';
  }).join('');
  var W = D.workers;
  /* the game multiplies the work of every build by a percentage that depends on the era the game started in */
  var pct = D.startBuild ? D.startBuild.pct : 100;
  var shown = {}; list.forEach(function(i){ shown[i.id] = 1; });
  var bRows = D.builds.filter(function(b){ return shown[b.imp]; }).map(function(b){
    return '<tr><td>'+esc(b.n)+'</td>'+tc('Technology', era(b.era)+' · '+esc(b.tech), 'l')+tc('Work', fmt(b.work))+tc('Gold', fmt(b.gold))+
      W.map(function(w){ return tc('Turns, '+esc(w.n), b.by.some(function(u){ return u.id === w.id; }) ? Math.ceil(b.work * pct / 100 / w.rate) : '–'); }).join('')+'</tr>';
  }).join('');
  var wRows = W.map(function(w){
    return '<tr><td>'+esc(w.n)+'</td>'+tc('Technology', era(w.era)+' · '+esc(w.tech), 'l')+tc('Work per turn', fmt(w.rate))+
      tc('Builds it gains', esc(w.gains.map(function(id){ return BX[id] ? BX[id].n : id; }).join(', ')), 'wrap-cell')+tc('Builds it already had', w.had)+tc('Limit', w.limit ? w.limit+' per civilization' : 'no limit')+'</tr>';
  }).join('');
  return '<p class="lead">Round 3 adds '+plural(D.improvements.length,'improvement')+' that space workers can build on open-space tiles. Each card shows the game\'s own help text where the test run wrote it; everything else in this section is read from the game files. Each yield is shown as it is when the improvement is built and, after the arrow, with every technology that raises it.</p>'+
    (chains ? '<div class="sec"><h2>Growth</h2><p class="lead">A tile grows by itself while a city works it. It does not start to grow before the technology of the next stage is known, and an unworked tile does not grow. Turns are for Normal game speed.</p>'+chains+'</div>' : '')+
    '<div class="grid wide">'+cards+'</div>'+
    '<div class="sec"><h2>Building them</h2><p class="lead">Every stage can also be built directly, at a price in work and gold. Both are the figures in the game files, for Normal game speed.'+
    (pct !== 100 ? ' In a game that started in the '+D.startBuild.era+' era the game raises the work of every build to '+pct+' percent of the figure in the files. The last columns count the turns one worker needs in such a game, before any bonus to worker speed.' : ' The last columns give the turns one worker needs, before any bonus to worker speed.')+'</p>'+
    '<div class="tablebox"><table class="fit"><thead><tr><th>Build</th><th class="l">Technology</th><th>Work</th><th>Gold</th>'+W.map(function(w){ return '<th>Turns, '+esc(w.n)+'</th>'; }).join('')+'</tr></thead><tbody>'+bRows+'</tbody></table></div></div>'+
    (W.length ? '<div class="sec"><h2>Workers that gain these builds</h2><p class="lead">The pack adds no worker of its own. The '+plural(W.length,'space worker')+' below, already in the mod, '+(W.length === 1 ? 'gains' : 'gain')+' the new builds; everything else about '+(W.length === 1 ? 'it' : 'them')+' stays as it was.</p>'+
    '<div class="tablebox"><table class="fit"><thead><tr><th>Worker</th><th class="l">Technology</th><th>Work per turn</th><th class="l">Builds it gains</th><th>Builds it already had</th><th>Limit</th></tr></thead><tbody>'+wRows+'</tbody></table></div></div>' : '')+tiles8()+tiles9()+tiles10();
}

/* ---------- events ---------- */
var EK = {chronicle:'Milestone', hazard:'Random event', wonder:'Wonder event', story:'Wonder story', age:'Spirit of the Age', report:'Report from afar', letter:'Worldship letter', tale:'Tapestry story', tale8:'Crescendo story', destiny:'Destiny', filter:'Great Filter', core:'Old Books'};
var EKP = {story:'Wonder stories', age:'Spirit of the Age', report:'Reports from afar', letter:'Worldship letters', tale:'Tapestry stories', tale8:'Crescendo stories', destiny:'Destinies', filter:'Great Filters', core:'Old Books'};   /* chip labels */
var EKC = {chronicle:'NW', wonder:'WW', story:'WW', age:'NW', report:'NW', letter:'NW', tale:'WW', tale8:'WW', destiny:'NW', filter:'B', core:'B'};
var evf = 'all', eve = 'all';
function events(){
  /* round 5 adds no event of the kinds below: its events are the world races and sagas of the Epics tab */
  if (RF === 5 && D.epics) return '<div class="empty"><p>The events of round 5 are its world races and sagas. They are on the Epics tab, race by race and chapter by chapter.</p><a class="chip" href="#epics">Open Epics</a></div>';
  var pool = R(D.events);
  var chipsH = [['all','All',pool.length]].concat(Object.keys(EK).map(function(k){ return [k, EKP[k] || EK[k]+'s', pool.filter(function(e){return e.kind===k;}).length]; }))
    .filter(function(o){ return o[0]==='all' || o[2] > 0; })
    .map(function(o){ return '<button type="button" class="chip" id="ev-'+o[0]+'" data-ev="'+o[0]+'" aria-pressed="'+(evf===o[0])+'">'+o[1]+'<span>'+o[2]+'</span></button>'; }).join('');
  var eraSel = '<select id="ev-era" aria-label="Era of the event" data-evera="1"><option value="all">All eras</option>'+D.eras.map(function(e,i){ var n = pool.filter(function(x){ return x.era===i; }).length; return n ? '<option value="'+i+'"'+(String(eve)===String(i)?' selected':'')+'>'+e+' ('+n+')</option>' : ''; }).join('')+'</select>';
  var list = pool.filter(function(e){ return (evf==='all' || e.kind===evf) && (eve==='all' || e.era===+eve); });
  list = list.slice().sort(function(a,b){ return (a.era===null?99:a.era) - (b.era===null?99:b.era); });
  var cards = list.map(function(e){
    var when = e.weight === -1 ? 'Fires once, as soon as the conditions are met' : 'Random, weight '+e.weight+(e.recurring ? ', can repeat' : ', happens once');
    var kv = '<dt>Needs</dt><dd><ul>'+li(e.cond)+'</ul></dd><dt>Timing</dt><dd>'+when+(e.obs.length?'; stops with '+esc(e.obs.join(', ')):'')+'</dd>';
    if (e.share.length) kv += '<dt>Picture</dt><dd>shared with '+esc(e.share.map(function(id){ return EVX[id].title; }).join(', '))+'</dd>';
    else if (!e.art) kv += '<dt>Picture</dt><dd>none; the popup shows text only</dd>';
    var ch = e.choices.map(function(c){
      /* grant: a building the choice puts into the city (round 4: the animal memorials); fu: the message a follow-up shows */
      var fx = li(c.eff)+(c.grant || []).map(function(id){ return '<li>The city receives '+blink(id)+(BIX[id].cost < 0 ? ', which no city can build' : '')+'</li>'; }).join('');
      var fu = (c.fu || []).map(function(f){ return '<li class="other">If the follow-up happens ('+f.p+'%), the game reports: '+f.msg+'</li>'; }).join('');
      return '<li><b>'+c.t+'</b>'+(fx?'<ul>'+fx+'</ul>':'<ul><li>No effect</li></ul>')+(fu?'<ul>'+fu+'</ul>':'')+(c.other?'<ul><li class="other">The other civilization is told: '+c.other+'</li></ul>':'')+'</li>';
    }).join('');
    var img = e.art ? pic('e', e.art, e.title, 'Picture for the event '+e.title, 256, 256) : '';
    return '<article class="card" id="e-'+e.id+'"><div class="ev'+(e.art?'':' noimg')+'">'+img+
      '<div class="ev-body"><h3>'+esc(e.title)+'</h3>'+(e.sub ? '<p class="strat">'+esc(e.sub)+'</p>' : '')+'<div class="meta"><span class="tag tag-'+(EKC[e.kind] || 'B')+'">'+EK[e.kind]+'</span>'+newtag(e)+era(e.era)+'</div>'+
      '<dl class="kv">'+kv+'</dl></div></div><p class="quote">'+e.text+'</p><ol class="choices">'+ch+'</ol></article>';
  }).join('');
  var ev4 = inRound(D.events, 4), once4 = ev4.length && ev4.every(function(e){ return !e.recurring && e.weight !== -1; });
  return '<p class="lead">Events appear unless the game is set up without random events. Milestones fire the first time a civilization reaches a stage; the others are drawn at random among cities that meet the conditions. The era is that of the latest thing an event needs; each event stops once its civilization moves on. Round 1 added the events of the Solar System, round 2 those of the Earth eras, '+(ev4.length ? '' : 'and ')+'round 3 those of orbital cities, each of which also asks for a city of a minimum size'+
    (ev4.length ? ', and round 4 true stories: happy accidents, hoaxes, manias and bloodless wars, and famous animals'+(once4 ? ', each of which can happen to a civilization at most once' : '') : '')+'.'+
    (D.epics && !RF ? ' The world races and sagas of round 5 are events too; they are shown on the Epics tab.' : '')+
    (function(){ var e6 = inRound(D.events, 6); if (!e6.length || (RF && RF !== 6)) return '';
      function k(x){ return e6.filter(function(e){ return e.kind === x; }).length; }
      return ' Round 6 adds '+listAnd([[k('story'),'wonder story','wonder stories'],[k('age'),'Spirit of the Age choice'],[k('report'),'report from afar','reports from afar'],[k('letter'),'worldship letter']].filter(function(x){ return x[0]; }).map(function(x){ return plural(x[0], x[1], x[2]); }))+
        '. Each comes at most once to a civilization and is not drawn at random: it fires when its conditions are met, and most are spread out over the turns by a pacing rule shown on the card. The Atlas tab explains them.'; })()+
    (function(){ var e8 = inRound(D.events, 8); if (!e8.length || (RF && RF !== 8)) return '';
      function k(x){ return e8.filter(function(e){ return e.kind === x; }).length; }
      return ' Round 8 adds '+listAnd([[k('tale8'),'Crescendo story','Crescendo stories'],[k('destiny'),'event of the destinies','events of the destinies'],[k('filter'),'event of the Great Filters','events of the Great Filters'],[k('core'),'question of the Old Books']].filter(function(x){ return x[0]; }).map(function(x){ return plural(x[0], x[1], x[2]); }))+
        '; the Destinies tab tells their roads and crises.'; })()+'</p>'+
    '<div class="controls"><div class="row">'+chipsH+'</div><div class="row"><span class="label">Era</span>'+eraSel+'<span class="count">'+plural(list.length,'event')+'</span></div></div>'+
    (cards ? '<div class="grid wide">'+cards+'</div>' : '<div class="empty"><p>No event matches. Pick another era or kind.</p></div>');
}

/* ---------- atlas (round 6) ---------- */
/* Natural wonders, landmarks, the Great Survey, the Spirit of the Age, the peoples and the road outward. Everything comes from
   D.atlas (the builder reads the FeatureInfos, the art defines, the survey's trigger, events and texts and HzAtlas.py) and
   from the buildings, events, units, leaders and civilizations of round 6 in D. */
function listOr(a){ return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' or ' + a[a.length-1]; }
function yieldChips(y){ return '<span class="yield">'+YNAME.map(function(n, i){ return '<span'+(y[i] ? '' : ' class="z"')+'>'+(y[i] ? signed(y[i]) : '0')+' '+n+'</span>'; }).join('')+'</span>'; }
function bmini(b, extra){
  var head = '<div class="card-h">'+icon(b.ic,40)+'<div class="card-t"><b>'+blink(b.id)+'</b><div class="meta">'+kindTag(b)+era(b.era)+
    '<span>'+(b.tech ? esc(b.tech) : GOT[(b.grant || {}).how] || 'granted by an event')+'</span>'+(b.cost > 0 ? '<span class="num">'+fmt(b.cost)+' hammers</span>' : '')+'</div></div></div>';
  return '<div class="mini">'+head+gameBlock(b)+(extra || '')+'</div>';
}
function choicesHtml(list){
  return '<ol class="choices">'+list.map(function(c){
    var fx = li(c.eff)+(c.grant || []).map(function(id){ return '<li>The city receives '+blink(id)+'</li>'; }).join('');
    return '<li><b>'+c.t+'</b><ul>'+(fx || '<li>No effect</li>')+'</ul></li>';
  }).join('')+'</ol>';
}
function storyBlock(e){
  if (!e) return '';
  return '<details><summary>Its story: '+esc(e.sub || e.title)+' ('+D.eras[e.era]+' era)</summary><div class="story"><p class="quote">'+e.text+'</p>'+choicesHtml(e.choices)+
    (e.news ? '<p><b>World news:</b> '+e.news+'</p>' : '')+'<span class="src">What the game checks</span><ul class="eff">'+li(e.cond)+'</ul>'+
    (e.obs.length ? '<p class="muted">Not offered once you know '+esc(listOr(e.obs))+'.</p>' : '')+'<p>'+ilink(e.id, 'Open its event card')+'</p></div></details>';
}
/* when and where the in-game screenshot was taken (the day comes from the frame file) */
function shotWhen(x){ return 'taken on the Sol map on '+x.shotDay+' with the interface hidden'; }
function nwCard(x){
  var b = BIX[x.won];
  var figs = '<div class="nwfig"><figure>'+spr('p:'+x.paint, x.n, 'Painting of '+x.n)+'<figcaption>Painting shown when it is discovered</figcaption></figure>'+
    '<figure>'+spr('g:'+x.shot, x.n+' in the game ('+shotWhen(x)+')', 'Screenshot of '+x.n+' in the game')+'<figcaption>Screenshot from the game, '+esc(shotWhen(x))+'</figcaption></figure></div>';
  var kv = '<dt>Terrain</dt><dd>'+esc(listOr(x.terr))+(x.water ? ' (water)' : '')+'</dd>'+
    '<dt>Plot yield</dt><dd>'+yieldChips(x.y)+' <span class="muted">on top of the terrain\'s own</span></dd>'+
    '<dt>Rules</dt><dd><ul>'+li(x.rules)+'</ul></dd>'+
    '<dt>Model</dt><dd>'+(x.model === 'own' ? 'A new model made for the pack' : 'A model that was already in the mod')+'</dd>';
  return '<article class="card" id="nw-'+x.id+'"><div class="card-h">'+icon(x.ic,56)+'<div class="card-t"><h3>'+esc(x.n)+'</h3><div class="meta"><span class="tag tag-'+(x.where === 'earth' ? 'WW' : 'NW')+'">Natural wonder</span>'+newtag(x)+'<span>'+(x.where === 'earth' ? 'Earth' : 'Solar System')+'</span></div></div></div>'+
    figs+'<dl class="kv">'+kv+'</dl>'+(x.game ? '<span class="src">In the game</span>'+x.game : '')+'<span class="src">Its Wonder of Nature</span>'+bmini(b, b.req.length ? '<span class="src">Requires</span><ul class="eff">'+li(b.req)+'</ul>' : '')+
    storyBlock(EVX[x.story])+'<details><summary>What the discovery popup says</summary><div class="pedia">'+x.pedia+'</div></details></article>';
}
function atlasView(){
  var A = D.atlas;
  if (!A) return '';
  if (RF && RF !== 6) return '<div class="empty"><p>The Atlas is new in round 6.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var earth = A.nw.filter(function(x){ return x.where === 'earth'; }), space = A.nw.filter(function(x){ return x.where === 'space'; });
  var S = A.survey, O = A.outbound;
  var shotDays = []; A.nw.forEach(function(x){ if (shotDays.indexOf(x.shotDay) < 0) shotDays.push(x.shotDay); });
  var civ6 = inRound(D.civs, 6), lead6 = inRound(D.leaders, 6);
  var stories = A.nw.length, spirits = sum(A.ages, function(a){ return a.choices.length; });
  /* eight tiles, so that the strip fills its rows at every width (8, 4 or 2 per row) */
  var tiles = [[A.nw.length,'natural wonders: '+earth.length+' of the Earth, '+space.length+' of the Solar System'],[A.landmarks.length,'landmarks'],[stories,'wonder stories'],
    [spirits,'spirits in '+A.ages.length+' eras'],[civ6.length,'civilizations with '+plural(lead6.length,'leader')],[O.wonders.length,'outbound wonders'],[O.reports.length,'reports from afar'],[O.ships.length,'worldships and '+plural(O.letters.length,'letter')]];
  var toc = [['at-earth','Wonders of the Earth'],['at-space','Wonders of the Solar System'],['at-land','Landmarks'],['at-survey','The Great Survey'],['at-age','Spirit of the Age'],['at-people','Peoples'],['at-out','Outbound']]
    .map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var pace = S.pace.filter(function(p){ return p[0].indexOf('_AV_') >= 0; })[0], paceAO = S.pace.filter(function(p){ return p[0].indexOf('_AO_') >= 0; })[0];
  var perSlot = {}; D.events.forEach(function(e){ if (e.kind === 'story' && e.pace && e.pace.k === 'cycle') perSlot[e.pace.slot] = (perSlot[e.pace.slot] || 0) + 1; });
  var maxPerTurn = Math.max.apply(null, [0].concat(Object.keys(perSlot).map(function(k){ return perSlot[k]; })));
  /* landmarks */
  var lms = A.landmarks.map(function(l){
    var b = BIX[l.id], what;
    if (l.space){ var miss = space.filter(function(x){ return l.nw.indexOf(x.id) < 0; }).map(function(x){ return x.n; });
      what = 'Needs one of '+(miss.length ? l.space+' of the '+space.length+' natural wonders of the Solar System (all but '+esc(listAnd(miss))+')' : 'the '+space.length+' natural wonders of the Solar System'); }
    else what = 'Needs one of the '+l.earth+' new and '+l.old+' older natural wonders of the Earth';
    return bmini(b, '<p class="muted" style="font-size:.88rem">'+what+' in the city\'s work radius, on its own or unclaimed land, when it is begun.</p>');
  }).join('');
  var oldNames = (A.landmarks.filter(function(l){ return l.old; })[0] || {oldn: []}).oldn;
  /* the survey */
  var qrows = S.quota.map(function(q){ return '<tr><td>'+esc(q[0])+'</td><td>'+q[1]+'</td></tr>'; }).join('') + '<tr><td>'+esc(listAnd(S.all))+'</td><td>all '+S.earth+'</td></tr>';
  var sch = S.choices.map(function(c){ return '<li><b>'+c.t+'</b>'+(c.help ? '<ul><li>The game adds: '+c.help+' <span class="muted">(N is counted on the current map.)</span></li></ul>' : '<ul><li>Nothing happens.</li></ul>')+'</li>'; }).join('');
  /* spirit of the age */
  var arows = A.ages.map(function(a){
    var cells = a.choices.map(function(c, i){ var b = BIX[c.b];
      return tc('Choice '+(i+1), icon(b.ic,28)+' '+blink(b.id)+'<small>'+esc(b.eff.join('; '))+'</small><small>'+(b.obs ? 'ends with '+esc(b.obs) : 'never ends')+'</small>', 'wrap-cell'); }).join('');
    return '<tr><td class="wrap-cell">'+era(a.era)+'<small>'+ilink(a.ev, 'the popup')+'</small></td>'+tc('Asked once you know', esc(listOr(a.gate))+(a.obs.length ? '<small>not after '+esc(listOr(a.obs))+'</small>' : ''), 'wrap-cell')+cells+'</tr>';
  }).join('');
  /* peoples */
  var peoples = civ6.map(function(c){
    var ls = c.leaders.map(function(id){ return LIX[id]; }).filter(Boolean);
    var flag = '<div class="flag" style="background:'+esc(c.c1||'var(--line)')+';border-color:'+esc(c.c2||'var(--line)')+'" role="img" aria-label="Flag of '+esc(c.n)+'">'+(c.fl && PICS['f:'+c.fl] ? spr('f:'+c.fl, c.n, 'Emblem of '+c.n) : '')+'</div>';
    return '<div class="mini"><div class="card-h">'+flag+'<div class="card-t"><b>'+esc(c.n)+'</b><div class="meta"><span>'+esc(c.adj)+'</span>'+(c.geo ? '<span>'+geoText(c.geo)+'</span>' : '')+'<span>'+plural(c.cities.length,'city name')+'</span></div></div></div>'+
      '<div class="pfaces">'+ls.map(function(l){ return l.pt ? spr('pt:'+l.pt, l.n, 'Portrait of '+l.n) : ''; }).join('')+'</div>'+
      '<ul class="eff">'+ls.map(function(l){ return '<li><b>'+esc(l.n)+'</b>: '+esc(listAnd(l.traits.map(function(t){ return t.n+(t.neg ? ' (negative)' : ''); })))+(l.civic ? '; favours '+esc(l.civic) : '')+'</li>'; }).join('')+'</ul>'+
      '<p class="muted" style="font-size:.86rem">Starts with '+esc(listAnd(c.free))+'. No unique unit or building and no starting technologies of its own. <a href="#leaders">Full cards on the Leaders tab</a></p></div>';
  }).join('');
  /* outbound */
  var repOf = {}; O.reports.forEach(function(r){ r.b.forEach(function(id){ (repOf[id] = repOf[id] || []).push(r.ev); }); });
  var ow = O.wonders.map(function(id){ var b = BIX[id];
    return bmini(b, '<span class="src">Requires</span><ul class="eff">'+li(['Built on: '+b.where.join(', ')].concat(b.req))+'</ul>'+
      (repOf[id] ? '<p style="font-size:.9rem">Reports it makes possible: '+repOf[id].map(function(ev){ return ilink(ev, EVX[ev].title); }).join(', ')+'</p>' : '')); }).join('');
  var rrows = O.reports.map(function(r){ var e = EVX[r.ev];
    return '<tr><td class="wrap-cell">'+ilink(r.ev, e.title)+'</td>'+tc('Needs a city with', r.b.map(function(id, i){ return BIX[id] ? blink(id) : esc(r.bn[i]); }).join(', '), 'wrap-cell')+
      tc('Era', era(e.era))+tc('Comes on turns', e.pace ? 'turn ÷ '+e.pace.period+' leaves '+e.pace.slot : 'any')+tc('Choices', e.choices.length)+'</tr>'; }).join('');
  var srows = O.ships.map(function(id){ var u = UIX[id], m = u.mission;
    return '<tr><td class="wrap-cell">'+ilink(id, u.n)+'<small>'+esc(u.tech)+'</small></td>'+tc('Star', esc(m.star)+'<small>'+esc(m.ly)+' light-years, about '+fmt(m.years)+' years</small>', 'wrap-cell')+
      tc('Cost', fmt(+u.stats.filter(function(s){ return s[0] === 'Cost'; })[0][1].replace(/,/g, '')))+tc('Citizens taken', m.pop)+tc('City keeps', fmt(m.stay))+tc('Culture', fmt(m.culture))+tc('Leaves behind', blink(m.hall), 'wrap-cell')+'</tr>'; }).join('');
  var lrows = O.letters.map(function(id){ var e = EVX[id];
    return '<tr><td>'+e.pace.rank+'</td>'+tc('Letter', ilink(id, e.title), 'wrap-cell')+tc('No sooner than', e.pace.after+' turns after the first departure')+tc('Choices', e.choices.length)+'</tr>'; }).join('');
  return '<p class="lead">Round 6 widens the world itself: new places on the map, new peoples, a choice that marks each age, and a slow road out of the Solar System, travelled no faster than light. Every number on this tab is read from the round\'s files.</p>'+
    '<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+t[0]+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    (A.guide && PGX[A.guide] ? '<p class="muted">The game explains the round in its own Civilopedia pages, starting with '+ilink(A.guide, PGX[A.guide].t)+'.</p>' : '')+
    '<div class="sec" id="at-earth"><h2>Natural wonders of the Earth</h2><p class="lead">A natural wonder is a place on the map, not a building. Each new map gets one copy of each, on a random wild plot that suits it; of the '+earth.length+' new wonders of the Earth a map gets a share by its size (see the Great Survey below). No city can stand on one, but a city can work it: the plot keeps its terrain\'s yield and adds the wonder\'s. A city with the wonder in its work radius can build its Wonder of Nature, and the wonder\'s story comes only to a city that has built it.</p>'+
    '<p class="notice"><b>About the pictures.</b> The painting is the picture the game shows when the wonder is discovered. The second picture is a screenshot from the game, taken on the Sol map with the interface hidden ('+esc(listAnd(shotDays))+'): the wonder\'s 3D model on its map plot'+(A.nw.every(function(x){ return x.model === 'own'; }) ? ', a new model made for the pack' : '')+'.</p>'+
    '<div class="nwgrid">'+earth.map(nwCard).join('')+'</div></div>'+
    '<div class="sec" id="at-space"><h2>Natural wonders of the Solar System</h2><p class="lead">Every Sol map gets all '+space.length+' of them, one copy each, on a wild plot of the right body; the share by map size applies only to the Earth. Their Wonders of Nature are buildings of the space age with a technology and a colony core of their own.</p>'+
    '<div class="nwgrid">'+space.map(nwCard).join('')+'</div></div>'+
    '<div class="sec" id="at-land"><h2>Landmarks</h2><p class="lead">A line of '+plural(A.landmarks.length,'building')+' that any city near a natural wonder can build. Like a Wonder of Nature, the wonder must lie in the city\'s work radius when the building is begun; it is not asked again afterwards.'+(oldNames.length ? ' The older natural wonders of the Earth that count: '+esc(listAnd(oldNames))+'.' : '')+'</p><div class="minis">'+lms+'</div></div>'+
    '<div class="sec" id="at-survey"><h2>The Great Survey</h2>'+
      '<div class="card"><div class="ev'+(S.art && PICS['e:'+S.art] ? '' : ' noimg')+'">'+(S.art ? spr('e:'+S.art, 'The Great Survey', 'Picture for the Great Survey') : '')+'<div class="ev-body"><h3>A map without the new wonders</h3>'+
      '<p style="font-size:.92rem">'+(S.mapPatch ? 'Maps made after round 6 is installed get the new wonders when they are generated. ' : '')+'A map that has none of them, such as the map of a game started earlier, a scenario or a hand-made map, gets one question instead. It comes once in the whole game, at the start of a turn, to a human player, while no new natural wonder is on the map and at least one could be placed; computer players are never asked, and in WorldBuilder it never comes. The answer holds for the whole world.</p></div></div>'+
      '<p class="quote">'+S.text+'</p><ol class="choices">'+sch+'</ol>'+
      /* every rule is a sentence the builder makes from HzAtlas.py (D.atlas.survey.rules, HTML), pinned to the code */
      '<span class="src">How the wonders are placed</span><ul class="eff">'+S.rules.map(function(r){ return '<li>'+r+'</li>'; }).join('')+'</ul>'+
      '<div class="tablebox" style="width:fit-content;max-width:100%"><table><thead><tr><th>Map size</th><th>Wonders of the Earth</th></tr></thead><tbody>'+qrows+'</tbody></table></div>'+
      '<span class="src">Afterwards the game says</span><ul class="eff">'+S.msgs.map(function(m){ return '<li>'+m+'</li>'; }).join('')+'</ul>'+
      '<p class="muted" style="font-size:.86rem">Wonders placed in lands you have not explored show themselves, with the usual discovery reward, to whoever finds them.</p></div></div>'+
    '<div class="sec" id="at-stories"><h2>When the stories come</h2><p class="lead">The '+stories+' wonder stories, the '+O.reports.length+' reports and the '+O.letters.length+' letters are not drawn at random. The game tests them every turn, and each comes once to a civilization when its conditions hold'+
      (pace ? ': a wonder story only on every '+pace[1]+'th turn, each story on its own turn of the cycle (at most '+maxPerTurn+' stories share one)' : '')+
      (paceAO ? '; a report only on every '+paceAO[1]+'th turn' : '')+
      '; the letters of a worldship come no sooner than '+S.axSpacing+', '+(2*S.axSpacing)+', '+(3*S.axSpacing)+' … turns after your first departure. The game option No Events switches them all off, and the Great Survey too.</p></div>'+
    '<div class="sec" id="at-age"><h2>Spirit of the Age</h2><p class="lead">On entering each of '+A.ages.length+' eras every civilization is asked, in its capital, which of three spirits shall guide it. The question comes once, on the turn you first know the era\'s gateway technology, and no longer once you know the next era\'s. The spirit is a building in the capital that acts for the whole empire; no city can build it, and it ends with the technology named below.</p>'+
      '<div class="tablebox"><table class="fit steps"><thead><tr><th>Era</th><th class="l">Asked once you know</th><th class="l">Choice 1</th><th class="l">Choice 2</th><th class="l">Choice 3</th></tr></thead><tbody>'+arows+'</tbody></table></div></div>'+
    '<div class="sec" id="at-people"><h2>Peoples</h2><p class="lead">'+plural(civ6.length,'new civilization')+' with '+plural(lead6.length,'leader')+'. Each leader has a portrait in the art of their own culture and each civilization a white emblem on its colours. The coordinates are the place Culturally Linked Starts uses for the civilization.</p><div class="peoples">'+peoples+'</div></div>'+
    '<div class="sec" id="at-out"><h2>Outbound</h2><p class="lead">The mod has no faster-than-light travel. Beyond the Solar System the cosmos is reached by looking, by probes that take decades, and by people who leave and never come back.</p>'+
      '<h3>Wonders that look and listen</h3><div class="minis">'+ow+'</div>'+
      '<h3>Reports from afar</h3><p class="muted" style="font-size:.9rem">Each report comes to a civilization whose city has the wonder that makes it possible, '+(paceAO ? 'on its own turn of a '+paceAO[1]+'-turn cycle' : 'once')+'.</p>'+
      '<div class="tablebox"><table class="fit"><thead><tr><th>Report</th><th class="l">Needs a city with</th><th>Era</th><th>Comes on turns</th><th>Choices</th></tr></thead><tbody>'+rrows+'</tbody></table></div>'+
      '<h3>The Worldship Yard</h3><div class="minis">'+bmini(BIX[O.yard], '<span class="src">Requires</span><ul class="eff">'+li(['Built on: '+BIX[O.yard].where.join(', ')].concat(BIX[O.yard].req))+'</ul>')+'</div>'+
      '<h3>Worldships</h3><p class="muted" style="font-size:.9rem">Each can be built once in the whole world, by whoever finishes it first, in a city with the Worldship Yard. Its one action, Depart, takes citizens away for good and leaves a hall behind. Culture is for Normal speed and scales with it.</p>'+
      '<div class="tablebox"><table class="fit"><thead><tr><th>Worldship</th><th class="l">Bound for</th><th>Cost</th><th>Citizens taken</th><th>City keeps</th><th>Culture</th><th class="l">Leaves behind</th></tr></thead><tbody>'+srows+'</tbody></table></div>'+
      '<h3>Departure halls</h3><div class="minis">'+O.halls.map(function(id){ return bmini(BIX[id]); }).join('')+'</div>'+
      '<h3>Letters from the ships</h3><p class="muted" style="font-size:.9rem">Letters come to the city of a Departure Hall, in this order, timed from your first departure; each comes once.</p>'+
      '<div class="tablebox"><table class="fit"><thead><tr><th>#</th><th class="l">Letter</th><th>No sooner than</th><th>Choices</th></tr></thead><tbody>'+lrows+'</tbody></table></div></div>';
}

/* ---------- tapestry (round 7) ---------- */
/* The woven tech tree thread by thread, then the civics, the map resources and the stories. Everything comes from D.tapestry
   (build_r7.py: the installed technologies, civics, resources, re-home entries and the in-game guide's tables, each checked
   against the installed XML) and from the round-7 buildings and events in D. Technologies, civics and map resources show the
   game's own help text (help_dump_techs_civics.tsv, help_dump.tsv); what the builder worded from the files is beside it. */
var TPX = {}, TCX = {}, TRX = {};
if (D.tapestry){
  D.tapestry.techs.forEach(function(t){ TPX[t.id] = t; });
  D.tapestry.civics.forEach(function(c){ TCX[c.id] = c; });
  D.tapestry.res.forEach(function(x){ TRX[x.id] = x; });
}
function tpRes(id){ return '<button type="button" class="linkbtn" data-scroll="tr-'+id+'">'+esc(TRX[id].n)+'</button>'; }
function tpGlyph(x){ return PICS['gl:'+x.gl] ? spr('gl:'+x.gl, x.n+' (map symbol)', 'Map symbol of '+x.n, 'glyph') : ''; }
/* one row per building or wonder a technology unlocks: icon, link to its card, kind, cost, strategy; its effects folded */
function tpUnlock(id){
  var b = BIX[id];
  return '<div class="urow">'+icon(b.ic,32)+'<div><b>'+blink(id)+'</b><div class="meta">'+kindTag(b)+(b.id === TP_CAP[b.batch] ? '<span class="tag tag-NW">Capstone</span>' : '')+'<span class="num">'+fmt(b.cost)+' hammers</span>'+(b.sp ? '<span>painting</span>' : '')+'</div><p>'+b.strat+'</p></div>'+
    '<details><summary>Effects and requirements</summary>'+gameBlock(b)+(b.req.length ? '<span class="src">'+(b.game ? 'Also requires' : 'Requires')+'</span><ul class="eff">'+li(b.req)+'</ul>' : '')+'</details></div>';
}
var TP_CAP = {};
if (D.tapestry) D.tapestry.threads.forEach(function(th){ TP_CAP[th.id] = th.cap; });
var MOVEDK = {building:'existing building', unit:'existing unit', resource:'existing resource'};
function tpMoved(m){
  var what = m.k === 'resource' ? 'now '+listAnd(m.how)+' with it (was '+esc(m.old)+')' : 'now needs it (was '+esc(m.old)+')';
  var nm = m.own && (BIX[m.id] || UIX[m.id]) ? ilink(m.id, m.n) : esc(m.n);
  return '<li>'+nm+' <small>'+(m.own ? 'Horizons '+(m.k === 'unit' ? 'unit' : 'building')+' of an earlier round' : MOVEDK[m.k])+'</small>: '+what+'</li>';
}
function techCard(t){
  var needs = (t.or.length ? (t.or.length > 1 ? 'one of '+listOr(t.or.map(function(p){ return tpTech(p.id, p.n); })) : tpTech(t.or[0].id, t.or[0].n)) : '');
  needs = [needs].concat(t.and.map(function(p){ return tpTech(p.id, p.n); })).filter(Boolean);
  var oldBy = t.by.filter(function(p){ return !TPX[p.id]; }), newBy = t.by.filter(function(p){ return TPX[p.id]; });
  var kv = '<dt>Needs</dt><dd>'+(needs.length ? listAnd(needs) : 'nothing')+'</dd>'+
    (oldBy.length ? '<dt>Now required by</dt><dd>'+listAnd(oldBy.map(function(p){ return esc(p.n)+(p.k === 'or' ? ' <small class="muted">(or another)</small>' : ''); }))+'</dd>' : '')+
    (newBy.length ? '<dt>Leads on to</dt><dd>'+listAnd(newBy.map(function(p){ return tpTech(p.id, p.n); }))+'</dd>' : '')+
    (t.eff.length ? '<dt>'+(t.game ? 'From the files' : 'Effect')+'</dt><dd>'+esc(t.eff.join('; '))+'</dd>' : '')+
    (t.civ.length ? '<dt>Opens the civic'+(t.civ.length > 1 ? 's' : '')+'</dt><dd>'+listAnd(t.civ.map(tpCivic))+'</dd>' : '')+
    (t.res.length ? '<dt>Map resources</dt><dd>'+listAnd(t.res.map(function(r){ return tpRes(r.id)+' <small class="muted">('+(r.how === 'both' ? 'seen and traded' : r.how === 'reveal' ? 'seen' : 'traded')+')</small>'; }))+'</dd>' : '')+
    (t.st.length ? '<dt>Stor'+(t.st.length > 1 ? 'ies' : 'y')+'</dt><dd>'+listAnd(t.st.map(function(id){ return ilink(id, EVX[id].title); }))+'</dd>' : '')+
    (t.r === 8 ? tech8Unlocks(t) : '');
  var unl = t.b.map(tpUnlock).join('');
  return '<article class="tech" id="tt-'+t.id+'" style="--h:'+HUE[t.era]+'"><div class="card-h">'+icon(t.ic,56)+'<div class="card-t"><h3>'+esc(t.n)+'</h3><div class="meta"><span class="tag tag-B">Technology</span>'+newtag(t)+era(t.era)+'<span class="num">column '+t.col+'</span><span class="num">'+fmt(t.cost)+' research</span></div></div></div>'+
    '<p class="quote">'+t.quote+'</p><p class="strat">'+t.strat+'</p>'+(t.game ? '<span class="src">In the game</span>'+t.game : '')+
    '<div class="tech-grid"><dl class="kv">'+kv+'</dl><div>'+(t.moved.length ? '<span class="src">Existing things moved onto it</span><ul class="moved">'+t.moved.map(tpMoved).join('')+'</ul>' : '<span class="muted" style="font-size:.86rem">Nothing that existed before moved onto it.</span>')+'</div></div>'+
    (unl ? '<span class="src">Unlocks</span><div class="unl">'+unl+'</div>' : '')+
    '<details><summary>Civilopedia</summary><div class="pedia">'+t.pedia+'</div></details></article>';
}
function _cap(s){ return s.charAt(0).toUpperCase() + s.slice(1); }
function civicCard(c){
  var cost = (c.up ? esc(c.up) : 'no upkeep')+', '+(c.anarchy ? plural(c.anarchy,'turn')+' of anarchy' : 'no anarchy');
  return '<div class="mini" id="tc-'+c.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(c.ic,40)+'<div class="card-t"><b>'+esc(c.n)+'</b><div class="meta">'+newtag(c)+(c.era !== null ? era(c.era) : '')+'<span>'+(c.tech ? (TPX[c.tech] ? tpTech(c.tech, c.techN) : esc(c.techN)) : 'no technology: the default')+'</span></div></div></div>'+
    '<p class="strat">'+c.strat+'</p>'+(c.game ? '<span class="src">In the game</span>'+c.game : c.game === '' ? '<span class="src">In the game</span><p class="muted" style="font-size:.88rem">No effect.</p>' : '')+
    '<p class="muted" style="font-size:.86rem">'+_cap(cost)+'.</p>'+
    (typeof c.game === 'string' ? '<details><summary>From the files</summary><ul class="eff">'+(c.eff.length ? li(c.eff) : '<li>No effect</li>')+'</ul></details>' : '<span class="src">From the game files</span><ul class="eff">'+(c.eff.length ? li(c.eff) : '<li>No effect</li>')+'</ul>')+
    '<details><summary>Civilopedia</summary><div class="pedia">'+c.pedia+'</div></details></div>';
}
function resCard(x){
  var works = x.works.map(function(w){ return '<li>'+esc(w.n)+': '+(w.y.some(Boolean) ? ywords(w.y) : 'no extra yield')+(w.trade ? '' : ' (does not connect it for trade)')+'</li>'; }).join('');
  var kv = '<dt>Where</dt><dd>'+esc(x.where)+(x.sea ? ' (a sea resource)' : '')+'</dd>'+
    '<dt>Seen</dt><dd>with '+tpTech(x.reveal, x.revealN)+'</dd><dt>Traded</dt><dd>with '+tpTech(x.trade, x.tradeN)+'</dd>'+
    '<dt>Plot yield</dt><dd>'+yieldChips(x.y)+'</dd>'+
    ((x.health || x.happy) ? '<dt>For cities it supplies</dt><dd>'+[x.health ? signed(x.health)+' health' : '', x.happy ? signed(x.happy)+' happiness' : ''].filter(Boolean).join(', ')+'</dd>' : '')+
    (works ? '<dt>Worked by</dt><dd><ul>'+works+'</ul></dd>' : '');
  return '<article class="card" id="tr-'+x.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(x.ic,56)+'<div class="card-t"><h3>'+esc(x.n)+'</h3><div class="meta"><span class="tag tag-B">Map resource</span>'+newtag(x)+era(x.era)+'</div></div>'+tpGlyph(x)+'</div>'+
    '<dl class="kv">'+kv+'</dl>'+(x.game ? '<span class="src">In the game</span>'+x.game : '')+
    '<span class="src">Its buildings</span><div class="unl">'+x.b.map(tpUnlock).join('')+'</div>'+
    (x.users.length ? '<p style="font-size:.9rem">Also used by '+listAnd(x.users.map(function(id){ return blink(id); }))+'.</p>' : '')+
    '<details><summary>Civilopedia</summary><div class="pedia">'+x.pedia+'</div></details></article>';
}
function tapestryView(){
  var T = D.tapestry;
  if (!T) return '';
  if (RF && RF !== 7) return '<div class="empty"><p>The Tapestry is new in round 7.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var W = T.weave, b7 = inRound(D.buildings, 7), th7 = b7.filter(function(b){ return b.coll === 'thread'; });
  function n(list, k){ return list.filter(function(b){ return b.cls === k; }).length; }
  var ncat = T.cats.filter(function(c){ return c.new; });
  var nst = sum(T.stories, function(s){ return s.ids.length; });
  var tiles = [[W.n,'technologies in '+T.threads.length+' threads'],[W.changed,'existing technologies with a new prerequisite'],[th7.length,'buildings and wonders of the threads: '+n(th7,'B')+' buildings, '+n(th7,'WW')+' World Wonders, '+n(th7,'NW')+' National Wonders'],
    [T.civics.length,'civics, two new categories'],[T.res.length,'map resources with '+plural(b7.length - th7.length,'building')],[nst,'true stories'],[W.rehomes,'re-homes: '+W.movedB+' buildings, '+W.movedU+' units, '+W.movedR+' resources moved onto new technologies'],[W.cols,'columns added to the tree']];
  var toc = T.threads.map(function(th){ return '<button type="button" class="chip" data-scroll="tp-'+th.id+'">'+esc(th.n)+'</button>'; }).join('')+
    [['tp-civics','Civics'],['tp-res','Map resources'],['tp-stories','Stories'],['tp-old','Older games']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var pend = T.pending.length ? '<p class="pend"><b>Game help text pending</b> for '+plural(T.pending.length,'item')+' of this round: the test run that writes it had not covered them when this page was built, so their effects are shown from the files.</p>' : '';
  var threads = T.threads.map(function(th){
    var mv = Object.keys(th.moved).map(function(k){ return plural(th.moved[k], k); });
    return '<div class="sec thread" id="tp-'+th.id+'"><div class="thread-h"><h2>'+esc(th.n)+'</h2><span class="muted">'+esc(th.scope)+'</span></div>'+
      '<p class="lead">'+plural(th.techs.length,'technology','technologies')+' from the '+D.eras[th.era0]+' to the '+D.eras[th.era1]+' era; '+plural(th.nB,'building')+', '+plural(th.nWW,'World Wonder')+' and the National Wonder '+blink(th.cap)+', which crowns the thread.'+
      (mv.length ? ' Moved onto its technologies: '+listAnd(mv)+' that existed before.' : '')+(th.guide && PGX[th.guide] ? ' In the game: '+ilink(th.guide, PGX[th.guide].t)+'.' : '')+'</p>'+
      '<div class="techs">'+th.techs.map(function(id){ return techCard(TPX[id]); }).join('')+'</div></div>';
  }).join('');
  var cats = T.cats.map(function(c){
    return '<div class="civcat"><h3>'+esc(c.n)+(c.new ? ' <span class="tag tag-new">New category</span>' : '')+'</h3>'+
      (c.new && c.def ? '<p class="muted" style="font-size:.9rem">Every civilization starts with '+esc(TCX[c.def].n)+': no technology, no upkeep, no effect. A game begun before this round receives it on loading.</p>' : '')+
      '<div class="minis">'+c.civics.map(function(id){ return civicCard(TCX[id]); }).join('')+'</div></div>';
  }).join('');
  var O = T.old;
  var stories = T.stories.map(function(s){
    var list = s.ids.map(function(id){ var e = EVX[id], t = TPX[e.pace.tech];
      return '<li>'+ilink(id, e.title)+' <small class="muted">'+esc(t.n)+', '+esc(T.threads.filter(function(th){ return th.id === e.pace.thread; })[0].n)+'</small></li>'; }).join('');
    var e0 = EVX[s.ids[0]];
    return '<div class="mini"><b>'+(e0.era !== null ? era(e0.era) : '')+'</b><p class="muted" style="font-size:.86rem">'+plural(s.ids.length,'story','stories')+', at most one every '+e0.pace.spacing+' turns; a full round every '+e0.pace.period+' turns.</p><ul class="moved">'+list+'</ul></div>';
  }).join('');
  return '<p class="lead">Round 7 adds technologies, and they are not a side branch: each of the '+W.n+' is woven into the tech tree, with older technologies before it and older technologies that now require it. They fall into '+T.threads.length+' threads, each a craft or a line of thought that runs through the ages; together they are the Tapestry. Each technology below is shown in the order of the tree, with what it needs, what now needs it, its quotation and what it unlocks. Every number on this tab is read from the installed files.</p>'+
    '<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+pend+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    '<div class="sec" id="tp-weave"><h2>The weave</h2><p class="lead">The tree is '+W.cols+' columns wider: new columns were put between old ones, and '+W.shifted+' later technologies moved to the right. '+
      (W.costRule ? 'A new technology costs what the old technologies of its column cost, or, in an inserted column, something between the columns on either side. ' : '')+
      'The old technologies keep their costs; the road through an era is a little longer, and the new buildings, wonders, civics and resources are the payment for it. Costs on this tab are base costs, before game speed and map size scale them.</p>'+
      (T.guide && PGX[T.guide] ? '<p class="muted">The game explains the round in its own Civilopedia pages, starting with '+ilink(T.guide, PGX[T.guide].t)+'.</p>' : '')+'</div>'+
    threads+
    '<div class="sec" id="tp-civics"><h2>Civics</h2><p class="lead">'+T.civics.length+' civics: '+T.civics.filter(function(c){ return !ncat.some(function(k){ return k.id === c.cat; }); }).length+' in the existing categories and '+sum(ncat, function(c){ return c.civics.length; })+' in two new ones, '+esc(listAnd(ncat.map(function(c){ return c.n; })))+'. Each new civic is a choice beside the old ones of its era, not a step above them. Each card shows the game\'s own help text; the wording from the files is folded under it (percentages change the city\'s yield and commerce modifiers, "a turn" values its crime, education and the like). Values for the Revolution game option are left out.</p>'+cats+'</div>'+
    '<div class="sec" id="tp-res"><h2>Map resources</h2><p class="lead">'+T.res.length+' new resources on the Earth, each with its own symbol on the map. A new map places them like any other resource; a map made before this round gets them through the Prospectors (below). Each has buildings of its own that need it on a plot of your own in the city\'s radius, with no improvement and no trade connection.</p><div class="grid wide">'+T.res.map(resCard).join('')+'</div></div>'+
    '<div class="sec" id="tp-stories"><h2>Stories</h2><p class="lead">'+nst+' true stories, three for each thread: the moment a new technology changed somebody\'s life, told as if it happened to your people. A story comes once to each civilization, after it learns the story\'s technology, in one of its cities; the stories of one era take turns. Each has its own card on the Events tab.</p><div class="minis">'+stories+'</div></div>'+
    '<div class="sec" id="tp-old"><h2>Older games</h2><p class="lead">A game begun before this round loads as usual. The new technologies appear as unresearched prerequisites behind you; nothing you own is taken away. To build more of an existing building that moved onto a new technology, you need that technology.</p>'+
      '<h3>The Old Books</h3><p style="max-width:80ch">Once per player, at the start of a turn, the game checks which new technologies your team lacks although it owns a technology that requires them. With '+O.minGaps+' or more of them it asks:</p><ol class="choices"><li><b>'+O.ob1+'</b><ul><li>All of them are entered at once, prerequisites first, without research, splash screens or first-discovery bonuses. '+O.obTime+'</li></ul></li><li><b>'+O.ob2+'</b><ul><li>Nothing is entered now; research them like any other technology.</li></ul></li></ol>'+
      '<p class="muted" style="font-size:.9rem;max-width:80ch">The question comes once. Human players are asked first; computer players always enter their gaps. A game begun with this round never has such gaps.</p>'+
      '<h3>The Prospectors</h3><p style="max-width:80ch">A map made before this round has none of the '+O.nMap+' new resources. Once per game a human player is asked, while at least '+O.share+' of them have no copy on the map:</p><ol class="choices"><li><b>'+O.pr1+'</b><ul><li>Each new resource is brought up to the number of copies a new map of this size would have, on plots that can bear it, never under a city.</li></ul></li><li><b>'+O.pr2+'</b><ul><li>Nothing changes.</li></ul></li></ol>'+
      '<p class="muted" style="font-size:.9rem;max-width:80ch">The answer holds for the whole world. With the game option No Events there are no stories, no Old Books and no Prospectors. A game saved after any civilization has learnt or queued one of the new technologies cannot be loaded once the pack is removed.</p></div>';
}

/* ---------- crescendo (round 8) ---------- */
/* Round 8 "Crescendo": D.crescendo, read by the builder (build_r8.py and its two parts) from the installed files. Its views:
   Crescendo (the 175 technologies by thread and road, civics, re-homes, stories), Destinies (the five roads, the four new
   victories and the Great Filters), Promotions, Faith and society (religions, corporations, Preparedness, specialists,
   espionage), Animals and cultures; its units, buildings, improvements, projects, events and guide pages join the shared
   views. Spliced into template.html by splice_r8.py (between this marker and the end marker). */
var C8 = D.crescendo || null;
var T8X = {}, PR8 = {}, PL8 = {}, REL8 = {}, CORP8 = {}, IM8 = {}, G8 = {};
if (C8){
  C8.techs.forEach(function(t){ T8X[t.id] = t; TPX[t.id] = t; });
  C8.civics.forEach(function(c){ TCX[c.id] = c; });
  C8.promos.forEach(function(p){ PR8[p.id] = p; });
  C8.plines.forEach(function(l){ PL8[l.id] = l; });
  C8.rels.forEach(function(x){ REL8[x.id] = x; });
  C8.corps.forEach(function(x){ CORP8[x.id] = x; });
  C8.impr.concat(C8.routes).forEach(function(x){ IM8[x.id] = x; });
  C8.groups.forEach(function(g){ G8[g.id] = g; });
}
/* a technology or civic of rounds 7 and 8: a jump within the view it is on, else a link that opens that view */
function techView(id){ return T8X[id] ? 'crescendo' : (TPX[id] ? 'tapestry' : null); }
function tpTech(id, n){ var v = techView(id); if (!v) return esc(n); return '<button type="button" class="linkbtn" '+(v === cur ? 'data-scroll="tt-'+id+'"' : 'data-goto="'+id+'"')+'>'+esc(n || TPX[id].n)+'</button>'; }
function tpCivic(id){ var v = TCX[id].r === 8 ? 'crescendo' : 'tapestry'; return '<button type="button" class="linkbtn" '+(v === cur ? 'data-scroll="tc-'+id+'"' : 'data-goto="'+id+'"')+'>'+esc(TCX[id].n)+'</button>'; }
function ulink(id, n){ return UIX[id] ? ilink(id, UIX[id].n) : esc(n || id); }
function plink(id){ var p = D.projects.filter(function(x){ return x.id === id; })[0]; return p ? '<button type="button" class="linkbtn" data-goto="'+id+'">'+esc(p.n)+'</button>' : esc(id); }
function chipsOf(list, f){ return list.length ? '<span class="flow">'+list.map(f).join('<i>·</i>')+'</span>' : ''; }
function c8Glyph(x){ return x.gl && PICS['gl:'+x.gl] ? spr('gl:'+x.gl, x.n+' (font sign)', 'Sign of '+x.n, 'glyph') : ''; }
var DESTINY_WORD = {built:'built', marker:'granted when its condition holds', finale:'built: the finale'};

/* the round-8 parts of a technology card (round 7's cards have none of these lists) */
function tech8Unlocks(t){
  var rows = [];
  if (t.u && t.u.length) rows.push('<dt>Units</dt><dd>'+listAnd(t.u.map(function(id){ return ulink(id); }))+'</dd>');
  if (t.pj && t.pj.length) rows.push('<dt>Projects</dt><dd>'+listAnd(t.pj.map(plink))+'</dd>');
  if (t.promo && t.promo.length) rows.push('<dt>Promotions</dt><dd>'+listAnd(t.promo.map(function(id){ return '<button type="button" class="linkbtn" data-goto="'+id+'">'+esc(PR8[id].n)+'</button>'; }))+'</dd>');
  if (t.rel && t.rel.length) rows.push('<dt>Founds</dt><dd>'+listAnd(t.rel.map(function(id){ return '<button type="button" class="linkbtn" data-goto="'+id+'">'+esc(REL8[id].n)+'</button>'; }))+'</dd>');
  if (t.corp && t.corp.length) rows.push('<dt>Corporations</dt><dd>'+listAnd(t.corp.map(function(id){ return esc(CORP8[id].n); }))+'</dd>');
  if (t.esp && t.esp.length) rows.push('<dt>Espionage</dt><dd>'+listAnd(t.esp.map(function(id){ return esc(C8.esp.filter(function(m){ return m.id === id; })[0].n); }))+'</dd>');
  if (t.tiles && t.tiles.length) rows.push('<dt>Improvements</dt><dd>'+listAnd(t.tiles.map(function(id){ return ilink(id, IM8[id].n); }))+'</dd>');
  return rows.join('');
}

function crescendoView(){
  if (!C8) return '';
  if (RF && RF !== 8) return '<div class="empty"><p>The Crescendo is new in round 8.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var W = C8.weave, b8 = inRound(D.buildings, 8), th8 = b8.filter(function(b){ return b.coll === 'crescendo'; });
  function n(list, k){ return list.filter(function(b){ return b.cls === k; }).length; }
  var threads = C8.groups.filter(function(g){ return g.kind === 'thread'; }), roads = C8.groups.filter(function(g){ return g.kind === 'road'; });
  var ncat = C8.cats.filter(function(c){ return c.new; });
  var nst = sum(C8.stories, function(s){ return s.ids.length; });
  var tiles = [[W.n,'technologies: '+threads.length+' threads, '+roads.length+' roads of the destinies and the Filters, and six founding technologies'],[W.changed,'existing technologies with a new prerequisite'],
    [th8.length,'buildings and wonders of the threads: '+n(th8,'B')+' buildings, '+n(th8,'WW')+' World Wonders, '+n(th8,'NW')+' National Wonders'],[C8.civics.length,'civics, one new category'],
    [W.rehomes,'existing buildings and units moved onto the new technologies'],[nst,'true stories']];
  var toc = C8.groups.map(function(g){ return '<button type="button" class="chip" data-scroll="cg-'+g.id+'">'+esc(g.n)+'</button>'; }).join('')+
    [['c8-civics','Civics'],['c8-moved','Re-homes'],['c8-stories','Stories'],['c8-old','Older games']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var pend = C8.pending.length ? '<p class="pend"><b>Game help text pending</b> for '+plural(C8.pending.length,'item')+' of this round: the test run that writes it had not covered them when this page was built, so their effects are shown from the files.</p>' : '';
  var groups = C8.groups.map(function(g){
    var mv = Object.keys(g.moved).map(function(k){ return plural(g.moved[k], k); });
    var what = g.kind === 'thread' ? plural(g.nB,'building')+', '+plural(g.nWW,'World Wonder')+' and '+(g.nNW > 1 ? plural(g.nNW,'National Wonder')+', among them '+blink(g.cap) : 'the National Wonder '+blink(g.cap))+', which crowns the thread'+(g.feeds ? '; it feeds the '+esc(g.feeds)+' destiny' : '')+'.'
      : g.kind === 'road' ? 'The technologies of a destiny\'s road or of the Great Filters; their stations and crises are on the Destinies tab.' : 'Each founds one of the six new religions; they are on the Faith and society tab.';
    return '<div class="sec thread" id="cg-'+g.id+'"><div class="thread-h"><h2>'+esc(g.n)+'</h2><span class="muted">'+esc(g.scope)+'</span></div>'+
      '<p class="lead">'+plural(g.techs.length,'technology','technologies')+' from the '+D.eras[g.era0]+' to the '+D.eras[g.era1]+' era. '+what+
      (mv.length ? ' Moved onto its technologies: '+listAnd(mv)+' that existed before.' : '')+(g.guide && PGX[g.guide] ? ' In the game: '+ilink(g.guide, PGX[g.guide].t)+'.' : '')+'</p>'+
      '<div class="techs">'+g.techs.map(function(id){ return techCard(T8X[id]); }).join('')+'</div></div>';
  }).join('');
  var cats = C8.cats.map(function(c){
    return '<div class="civcat"><h3>'+esc(c.n)+(c.new ? ' <span class="tag tag-new">New category</span>' : '')+'</h3>'+
      (c.new && c.def ? '<p class="muted" style="font-size:.9rem">Every civilization starts with '+esc(TCX[c.def].n)+', which needs no technology. A game begun before this round receives it on loading.</p>' : '')+
      '<div class="minis">'+c.civics.map(function(id){ return civicCard(TCX[id]); }).join('')+'</div></div>';
  }).join('');
  var byNew = {}, order = [];
  C8.rehomes.forEach(function(m){ if (!byNew[m.new]){ byNew[m.new] = []; order.push(m.new); } byNew[m.new].push(m); });
  var moved = order.map(function(t){ return '<li>'+tpTech(t, byNew[t][0].newN)+': '+listAnd(byNew[t].map(function(m){ return (m.own && BIX[m.id] ? blink(m.id) : esc(m.n))+' <small class="muted">(was '+esc(m.old)+')</small>'; }))+'</li>'; }).join('');
  var refused = C8.refused.length ? '<p class="muted" style="font-size:.9rem;max-width:80ch">Proposed but not moved, by the round\'s rule (an ordinary building may arrive at most nine columns later or fifteen earlier; a World Wonder may arrive any number of columns later): '+esc(listAnd(C8.refused.map(function(r){ return r.n; })))+'.</p>' : '';
  var sup = C8.superseded.length ? '<p class="muted" style="font-size:.9rem;max-width:80ch">'+C8.superseded.map(function(s){ return esc(s.n)+' had moved onto '+esc(s.r7)+' in round 7; round 8 moves it onto '+esc(s.r8)+' instead.'; }).join(' ')+'</p>' : '';
  var stories = C8.stories.map(function(s){
    var list = s.ids.map(function(id){ var e = EVX[id]; return '<li>'+ilink(id, e.title)+' <small class="muted">'+esc(TPX[e.pace.tech] ? TPX[e.pace.tech].n : '')+', '+esc((G8[e.pace.thread] || {}).n || '')+'</small></li>'; }).join('');
    var e0 = EVX[s.ids[0]];
    return '<div class="mini"><b>'+(e0.era !== null ? era(e0.era) : '')+'</b><p class="muted" style="font-size:.86rem">'+plural(s.ids.length,'story','stories')+', at most one every '+e0.pace.spacing+' turns; a full round every '+e0.pace.period+' turns.</p><ul class="moved">'+list+'</ul></div>';
  }).join('');
  var books = C8.books ? '<h3>The Old Books, second volume</h3><p style="max-width:80ch">As in round 7: once per player, a civilization that already owns technologies which require new round-8 technologies it lacks ('+C8.books.gaps+' or more of them) is asked whether to enter them at once. Its card: '+ilink(C8.books.id, EVX[C8.books.id].title)+'.</p>' : '';
  return '<p class="lead">Round 8 weaves '+W.n+' more technologies into the tech tree, again as part of it: older technologies lead to each, and '+W.changed+' existing technologies now require one of them. They fall into '+threads.length+' threads for the parts of life round 7 left out, each with its buildings, wonders and a capstone; into the roads of the five destinies and of the Great Filters; and the founding technologies of six religions. Every number on this tab is read from the installed files.</p>'+
    '<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+pend+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    (C8.guide && PGX[C8.guide] ? '<p class="muted">The game explains the round in its own Civilopedia pages, starting with '+ilink(C8.guide, PGX[C8.guide].t)+'.</p>' : '')+
    groups+
    '<div class="sec" id="c8-civics"><h2>Civics</h2><p class="lead">'+C8.civics.length+' civics: '+C8.civics.filter(function(c){ return !ncat.some(function(k){ return k.id === c.cat; }); }).length+' in existing categories and '+sum(ncat, function(c){ return c.civics.length; })+' in the new category '+esc(listAnd(ncat.map(function(c){ return c.n; })))+'. Each card shows the game\'s own help text where the test run wrote it; the wording from the files is folded under it. Values for the Revolution game option are left out.</p>'+cats+'</div>'+
    '<div class="sec" id="c8-moved"><h2>Re-homes</h2><p class="lead">'+plural(C8.rehomes.length,'building or unit','buildings and units')+' that existed before now come with the round-8 technology they belong to. Nothing is taken away: each keeps its cost and all it does.</p><ul class="moved">'+moved+'</ul>'+sup+refused+'</div>'+
    '<div class="sec" id="c8-stories"><h2>Stories</h2><p class="lead">'+nst+' true stories, three for each thread: a moment a new technology changed somebody\'s life. A story comes once to each civilization, after it learns the story\'s technology, in one of its cities; the stories of one era take turns, on turns that round 7\'s stories never use. Each has its own card on the Events tab.</p><div class="minis">'+stories+'</div></div>'+
    '<div class="sec" id="c8-old"><h2>Older games</h2><p class="lead">A game begun before this round loads as usual: the new technologies appear as unresearched prerequisites behind you, nothing you own is taken away, and every civilization holds the default civic of the new category.</p>'+books+'</div>';
}

/* ---------- destinies and the Great Filters (round 8) ---------- */
function stationRow(s){
  var b = BIX[s.id];
  var need = (s.need || []).map(function(x){ return (x.k > 1 ? x.k+' × ' : '')+(BIX[x.id] ? blink(x.id) : esc(x.n)); });
  return '<li><b>'+s.no+'. '+(b ? blink(s.id) : esc(s.n))+'</b> <span class="tag tag-'+(s.kind === 'finale' ? 'WW' : s.kind === 'marker' ? 'B' : 'NW')+'">'+DESTINY_WORD[s.kind]+'</span>'+
    (b && b.tech ? ' <small class="muted">'+esc(b.tech)+(b.era !== null ? ', '+D.eras[b.era]+' era' : '')+'</small>' : '')+
    '<ul>'+(s.rule ? '<li>Granted when: '+esc(s.rule)+' ('+esc(s.when)+').</li>' : '')+(need.length ? '<li>Needs in your empire: '+listAnd(need)+'.</li>' : '')+
    (b && b.req.length ? '<li>'+esc(b.req.join('; '))+'</li>' : '')+(b && b.help ? '<li>'+b.help+'</li>' : '')+(!b ? '<li>An entry of the mod itself; the pack adds the road to it.</li>' : '')+'</ul></li>';
}
function destiniesView(){
  if (!C8) return '';
  if (RF && RF !== 8) return '<div class="empty"><p>The destinies are new in round 8.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var F = C8.filters;
  var ds = C8.destinies.map(function(d){
    var v = d.victory, ep = EVX[d.epilogue];
    var vic = '<div class="mini"><div class="card-h"><div class="card-t"><b>'+esc(v.n)+'</b><div class="meta"><span class="tag tag-'+(v.own ? 'new' : 'B')+'">'+(v.own ? 'New victory' : 'Victory of the mod')+'</span></div></div></div>'+
      (v.th.length ? '<p style="font-size:.92rem">A team wins it when it owns '+listAnd(v.th.map(function(x){ return (x.k > 1 ? x.k+' × ' : '')+blink(x.id); }))+(v.culture ? ', and '+v.culture.cities+' of its cities have reached the culture level '+esc(v.culture.level) : '')+'.</p>' : '')+
      (v.pedia ? '<details><summary>Civilopedia</summary><div class="pedia">'+v.pedia+'</div></details>' : '')+'</div>';
    var more = [].concat(d.b.map(blink), d.pj.map(plink), d.u.map(function(id){ return ulink(id); }), d.ev.map(function(id){ return ilink(id, EVX[id].title); }));
    return '<div class="sec thread" id="ds-'+d.id+'"><div class="thread-h"><h2>'+esc(d.n)+'</h2><span class="muted">'+(d.key === 'SWARM' ? 'the road to the Dyson Swarm, the mod\'s own finale' : 'one of the four new victories')+'</span></div>'+
      '<div class="tech-grid"><div><span class="src">The road, station by station</span><ol class="choices" style="list-style:none;padding-left:0">'+d.stations.map(stationRow).join('')+'</ol></div>'+vic+'</div>'+
      (ep ? '<span class="src">The Epilogue</span><p style="font-size:.92rem;max-width:80ch">'+ilink(ep.id, ep.title)+' — '+esc(listAnd(ep.cond))+'.</p>'+choicesHtml(ep.choices) : '')+
      (d.techs.length ? '<span class="src">Technologies of the road</span>'+chipsOf(d.techs, function(id){ return tpTech(id); }) : '')+
      (more.length ? '<span class="src">Also of this road</span>'+chipsOf(more, function(x){ return x; }) : '')+
      (d.assembly ? d.assembly.map(function(a){ return '<span class="src">The '+esc(a.n)+'</span><p style="font-size:.92rem;max-width:80ch">'+(a.building && BIX[a.building] ? 'Founded with '+blink(a.building)+'; ' : '')+'it votes every '+plural(a.every,'turn')+'. Its resolutions:</p><ul class="eff">'+
        a.votes.map(function(v){ return '<li><b>'+esc(v.n)+'</b>'+(v.charter ? ' <small class="muted">(a Charter resolution)</small>' : '')+': '+esc(v.what.join('; '))+'. Passes with '+v.pct+' percent of the votes, with at least '+v.min+' voters.</li>'; }).join('')+'</ul>'; }).join('') : '')+
      (d.pages.length ? '<p class="muted" style="font-size:.9rem">In the game: '+listAnd(d.pages.filter(function(id){ return PGX[id]; }).map(function(id){ return ilink(id, PGX[id].t); }))+'.</p>' : '')+'</div>';
  }).join('');
  var fl = F.list.map(function(f){
    var w = EVX[f.warn], t = EVX[f.trial];
    return '<article class="card" id="gf-'+f.k+'"><div class="card-h"><div class="card-t"><h3>'+f.k+'. '+esc(f.n)+'</h3><div class="meta"><span class="tag tag-B">Great Filter</span><span class="tag tag-new">Round 8</span>'+era(f.era)+'<span>after '+esc(f.gate)+'</span></div></div></div>'+
      '<span class="src">The warning</span><p class="quote">'+w.text+'</p><p style="font-size:.88rem">'+ilink(w.id, 'Open its event card')+'</p>'+
      '<span class="src">The trial, '+plural(F.delay,'turn')+' later</span><p class="quote">'+t.text+'</p>'+choicesHtml(t.choices)+
      '<span class="src">Ready means</span><ul class="eff">'+li(f.alts.map(function(a){ return _cap(a); }))+'</ul>'+
      (f.lessons.length ? '<span class="src">What is learnt</span><p style="font-size:.9rem">'+listAnd(f.lessons.map(blink))+'</p>' : '')+'</article>';
  }).join('');
  var offer = EVX[F.offer];
  return '<p class="lead">Round 8 gives a civilization five ways to end its story. The Swarm keeps the mod\'s Dyson Swarm victory and adds a road to it; the Voyage, the Garden, the Concord and the Chronicle are new victories. Each road has visible stations: some are built, some are granted when their condition holds; the last is the finale, and some years later an Epilogue tells how it ended. The Great Filters are the crises on the way.</p>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+C8.destinies.map(function(d){ return '<button type="button" class="chip" data-scroll="ds-'+d.id+'">'+esc(d.n)+'</button>'; }).join('')+'<button type="button" class="chip" data-scroll="gf-top">The Great Filters</button></div></div></div>'+ds+
    '<div class="sec" id="gf-top"><h2>The Great Filters</h2><p class="lead">'+plural(F.list.length,'crisis','crises')+' from the '+D.eras[F.list[0].era]+' era on. Once your team knows the gateway of the '+esc(F.era)+' era, you are asked once whether to face them: '+ilink(offer.id, offer.title)+'. A computer player always accepts.</p>'+
      choicesHtml(offer.choices)+
      '<ul class="eff"><li>A warning comes when your team knows the gateway technology of the filter\'s era but not the one two eras later, every earlier filter has had its trial or lies two eras behind, and '+plural(F.gap,'turn')+' have passed since the latest trial (or since you accepted).</li><li>The trial follows its warning after '+plural(F.delay,'turn')+'. Its first choice is offered only if you were ready: any one of the alternatives on the card is enough.</li><li>Preparedness counts as the mean of your five most populous cities.</li></ul>'+
      (F.vigil ? '<p>'+blink(F.vigil)+' stands for a civilization that has kept watch.</p>' : '')+
      (F.techs.length ? '<span class="src">Technologies of the Filters</span>'+chipsOf(F.techs, function(id){ return tpTech(id); }) : '')+
      '<div class="grid wide">'+fl+'</div></div>';
}

/* ---------- promotions (round 8) ---------- */
function promoMini(p){
  var body = p.game ? '<span class="src">In the game</span>'+p.game : (p.eff.length ? '<ul class="eff">'+li(p.eff)+'</ul>' : '')+(p.help ? '<div class="pedia" style="margin:0">'+p.help+'</div>' : '');
  var how = p.by.length ? 'given by '+listAnd(p.by.map(blink)) : p.tech ? esc(p.tech) : 'no technology';
  return '<div class="mini" id="pr-'+p.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(p.ic,40)+'<div class="card-t"><b>'+esc(p.n)+'</b><div class="meta">'+(p.era !== null ? era(p.era) : '')+'<span>'+how+'</span></div></div></div>'+
    (p.pre.length ? '<p class="muted" style="font-size:.86rem">Needs '+esc(listOr(p.pre))+'</p>' : '')+body+
    (p.combats.length ? '<p class="muted" style="font-size:.84rem">For '+esc(listAnd(p.combats))+(p.notOn.length ? '; never for '+esc(listAnd(p.notOn)) : '')+'</p>' : '')+
    (p.game && p.eff.length ? '<details><summary>From the files</summary><ul class="eff">'+li(p.eff)+'</ul></details>' : '')+'</div>';
}
function promotionsView(){
  if (!C8) return '';
  if (RF && RF !== 8) return '<div class="empty"><p>The promotions are new in round 8.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var inLine = {};
  var lines = C8.plines.map(function(l){
    l.promos.forEach(function(id){ inLine[id] = 1; });
    return '<div class="sec thread" id="pl-'+l.id+'"><div class="thread-h"><h2>'+esc(l.n)+'</h2><span class="muted">'+(l.combats.length ? 'for '+esc(listAnd(l.combats)) : '')+'</span></div>'+
      '<p class="lead">'+plural(l.promos.length,'step')+', each needing the one before.</p><div class="minis">'+l.promos.map(function(id){ return promoMini(PR8[id]); }).join('')+'</div></div>';
  }).join('');
  var loose = C8.promos.filter(function(p){ return !inLine[p.id]; });
  var combats = C8.combats.filter(function(c){ return !c.culture; }).map(function(c){
    return '<div class="mini"><div class="card-h">'+icon(c.ic,40)+'<div class="card-t"><b>'+esc(c.n)+'</b><div class="meta"><span class="tag tag-B">Unit combat</span></div></div></div>'+
      (c.game ? c.game : '')+(c.own.length ? '<p style="font-size:.9rem">Units of the pack: '+listAnd(c.own.map(function(id){ return ulink(id); }))+'</p>' : '')+
      (c.live.length ? '<p class="muted" style="font-size:.86rem">Units of the mod that join it: '+esc(listAnd(c.live))+'</p>' : '')+'</div>';
  }).join('');
  return '<p class="lead">Round 8 adds the pack\'s first promotions: '+plural(C8.promos.length,'promotion')+' in '+plural(C8.plines.length,'line')+', and '+plural(C8.combats.filter(function(c){ return !c.culture; }).length,'unit combat')+' for the ships of the Fleet of Sol. The twenty traditions are not learnt: the capstone of each thread gives its tradition to the units trained in its city. Each card shows the game\'s help text where the test run wrote it, else the effects from the files and the author\'s note.</p>'+
    lines+(loose.length ? '<div class="sec"><h2>Other promotions</h2><div class="minis">'+loose.map(promoMini).join('')+'</div></div>' : '')+
    (combats ? '<div class="sec"><h2>Unit combats</h2><div class="minis">'+combats+'</div></div>' : '');
}

/* ---------- faith and society (round 8) ---------- */
function c3(v){ return listAnd(['gold','research','culture','espionage'].map(function(w, i){ return v[i] ? signed(v[i])+' '+w : ''; }).filter(Boolean)) || 'nothing'; }
function societyView(){
  if (!C8) return '';
  if (RF && RF !== 8) return '<div class="empty"><p>Faith and society are new in round 8.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var rel = C8.rels.map(function(r){
    var kv = '<dt>Founded with</dt><dd>'+tpTech(r.tech, r.techN)+'</dd>'+(r.free ? '<dt>The founder receives</dt><dd>'+r.free.k+' × '+ulink(r.free.id, r.free.n)+'</dd>' : '')+
      '<dt>Each city with it</dt><dd>'+c3(r.state)+', while it is your state religion or you have none</dd><dt>The holy city</dt><dd>'+c3(r.holy)+' more</dd><dt>The shrine</dt><dd>'+c3(r.glob)+' for every city in the world that has it</dd>'+
      (r.shrine.length ? '<dt>Shrine</dt><dd>'+listAnd(r.shrine.map(blink))+'</dd>' : '')+(r.b.length ? '<dt>Buildings</dt><dd>'+listAnd(r.b.map(blink))+'</dd>' : '')+
      (r.u.length ? '<dt>Units</dt><dd>'+listAnd(r.u.map(function(id){ return ulink(id); }))+'</dd>' : '')+(r.spreaders.length ? '<dt>Also spread by</dt><dd>'+esc(listAnd(r.spreaders))+'</dd>' : '');
    return '<article class="card" id="'+r.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(r.ic,56)+'<div class="card-t"><h3>'+esc(r.n)+'</h3><div class="meta"><span class="tag tag-WW">Religion</span><span class="tag tag-new">Round 8</span>'+era(r.era)+'</div></div>'+c8Glyph(r)+'</div>'+
      (r.game ? '<span class="src">In the game</span>'+r.game : '')+'<dl class="kv">'+kv+'</dl><details><summary>Civilopedia</summary><div class="pedia">'+r.pedia+'</div></details></article>';
  }).join('');
  var corp = C8.corps.map(function(c){
    var y = ywords(c.yld);
    var kv = '<dt>Technology</dt><dd>'+(c.tech ? tpTech(c.tech, c.techN) : 'none')+'</dd><dt>Headquarters</dt><dd>'+listAnd(c.hq.map(blink))+(c.founders.length ? ', founded by a '+esc(listOr(c.founders)) : '')+'</dd>'+
      '<dt>Consumes</dt><dd>'+esc(listOr(c.needs))+'</dd><dt>Each resource consumed</dt><dd>'+c3(c.com.map(function(v){ return v / 100; }))+(y ? ', '+y : '')+'</dd>'+
      (c.makes ? '<dt>Produces</dt><dd>'+esc(c.makes)+'</dd>' : '')+'<dt>Headquarters earns</dt><dd>'+c3(c.hqc)+' for every city with it</dd>'+
      ((c.happy || c.health) ? '<dt>In its cities</dt><dd>'+[c.happy ? signed(c.happy)+' happiness' : '', c.health ? signed(c.health)+' health' : ''].filter(Boolean).join(', ')+'</dd>' : '')+
      '<dt>Maintenance</dt><dd>'+fmt(c.maint)+'</dd>'+(c.b.length ? '<dt>Buildings</dt><dd>'+listAnd(c.b.map(blink))+'</dd>' : '')+(c.u.length ? '<dt>Units</dt><dd>'+listAnd(c.u.map(function(id){ return ulink(id); }))+'</dd>' : '');
    return '<article class="card" id="'+c.id+'"><div class="card-h">'+icon(c.ic,56)+'<div class="card-t"><h3>'+esc(c.n)+'</h3><div class="meta"><span class="tag tag-NW">Corporation</span><span class="tag tag-new">Round 8</span>'+(c.era !== null ? era(c.era) : '')+'</div></div>'+c8Glyph(c)+'</div>'+
      (c.game ? '<span class="src">In the game</span>'+c.game : '')+'<dl class="kv">'+kv+'</dl><details><summary>Civilopedia</summary><div class="pedia">'+c.pedia+'</div></details></article>';
  }).join('');
  var props = C8.props.map(function(p){
    var lv = p.levels.map(function(l){ return '<tr><td>'+blink(l.id)+'</td>'+tc('From', l.min <= -1000000 ? 'below' : fmt(l.min))+tc('To', l.max >= 1000000 ? 'and above' : fmt(l.max))+'</tr>'; }).join('');
    var src = Object.keys(p.src).map(function(b){ return plural(p.src[b].length,'building')+' of '+esc((G8[b] || {}).n || b); });
    return '<div class="sec" id="'+p.id+'"><div class="thread-h"><h2>'+esc(p.n)+'</h2>'+c8Glyph(p)+'</div><p class="lead">A new property of every city: how ready it is for disaster. Buildings, civics, specialists and units raise it; the size of a city wears it down. Its level puts one of the level buildings below into the city; the Great Filters and some stories ask for it.</p>'+
      '<ul class="eff">'+li(p.decay)+'<li>It moves between '+fmt(p.range[0])+' and '+fmt(p.range[1])+' at the most.</li></ul>'+
      '<div class="tablebox"><table class="fit"><thead><tr><th>Level</th><th>From</th><th>To</th></tr></thead><tbody>'+lv+'</tbody></table></div>'+
      '<p style="font-size:.92rem;max-width:80ch">Raised by '+esc(listAnd(src))+(p.civ.length ? '; by the civics '+listAnd(p.civ.map(tpCivic)) : '')+(p.units.length ? '; and by '+listAnd(p.units.map(function(id){ return ulink(id); })) : '')+'.</p></div>';
  }).join('');
  var spec = C8.specs.map(function(s){
    var kv = '<dt>Yields</dt><dd>'+esc(s.eff.join('; '))+'</dd>'+(s.gp ? '<dt>Great people</dt><dd>'+s.gpr+' '+esc(s.gp)+' points per turn</dd>' : '')+(s.xp.length ? '<dt>Experience</dt><dd>'+esc(s.xp.join('; '))+'</dd>' : '')+
      (s.slots.length ? '<dt>Slots in</dt><dd>'+listAnd(s.slots.map(function(x){ return blink(x.id)+(x.k > 1 ? ' ('+x.k+')' : ''); }))+'</dd>' : '')+
      (s.frees.length ? '<dt>Free in</dt><dd>'+listAnd(s.frees.map(function(x){ return blink(x.id); }))+'</dd>' : '')+(s.civ.length ? '<dt>Civics</dt><dd>'+listAnd(s.civ.map(tpCivic))+'</dd>' : '');
    return '<article class="card" id="'+s.id+'"><div class="card-h">'+icon(s.ic,56)+'<div class="card-t"><h3>'+esc(s.n)+'</h3><div class="meta"><span class="tag tag-B">Specialist</span><span class="tag tag-new">Round 8</span></div></div></div>'+
      (s.game ? '<span class="src">In the game</span>'+s.game : (s.help ? '<div class="pedia" style="margin:0">'+s.help+'</div>' : ''))+'<dl class="kv">'+kv+'</dl><details><summary>Civilopedia</summary><div class="pedia">'+s.pedia+'</div></details></article>';
  }).join('');
  var esp = C8.esp.map(function(m){
    return '<div class="mini"><b>'+esc(m.n)+'</b><div class="meta">'+(m.era !== null ? era(m.era) : '')+'<span>'+(m.tech ? tpTech(m.tech, m.techN) : 'no technology')+'</span><span class="num">'+fmt(m.cost)+' espionage points</span></div>'+
      '<ul class="eff">'+li(m.does)+'</ul><p class="muted" style="font-size:.84rem">'+[m.passive ? 'passive' : 'active', m.city ? 'aimed at a city' : '', m.plot ? 'aimed at a plot' : '', m.two ? 'in two phases' : '', m.diff ? 'difficulty '+m.diff : '', m.option ? 'only with the game option '+esc(m.option) : ''].filter(Boolean).join(', ')+'</p></div>';
  }).join('');
  return '<p class="lead">Round 8 adds six religions, eight corporations, a new city property, three specialists and new espionage missions. The game writes no help text for properties and espionage missions; those sections read the files.</p>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+[['so-rel','Religions'],['so-corp','Corporations'],[C8.props.length ? C8.props[0].id : '','Preparedness'],['so-spec','Specialists'],['so-esp','Espionage']].filter(function(t){ return t[0]; }).map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('')+'</div></div></div>'+
    '<div class="sec" id="so-rel"><h2>Religions</h2><div class="grid wide">'+rel+'</div></div>'+
    '<div class="sec" id="so-corp"><h2>Corporations</h2><div class="grid wide">'+corp+'</div></div>'+props+
    '<div class="sec" id="so-spec"><h2>Specialists</h2><div class="grid wide">'+spec+'</div></div>'+
    '<div class="sec" id="so-esp"><h2>Espionage missions</h2><p class="lead">From the files: what each mission does and what it costs.</p><div class="minis">'+esp+'</div></div>';
}

/* ---------- animals and native cultures (round 8) ---------- */
function worldView(){
  if (!C8) return '';
  if (RF && RF !== 8) return '<div class="empty"><p>The animals and native cultures are new in round 8.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var HX = {}; C8.heritage.forEach(function(h){ HX[h.id] = h; });
  var an = C8.animals.map(function(a){
    var kv = '<dt>Where</dt><dd>'+esc(listAnd(a.where.concat([a.lat]).concat(a.lon ? [a.lon] : [])))+'</dd>'+(a.owner ? '<dt>Belongs to</dt><dd>the '+esc(a.owner)+'</dd>' : '')+
      '<dt>Spawning</dt><dd><ul>'+li(a.rules)+'</ul></dd>'+(a.sub ? '<dt>Subdued</dt><dd>'+ulink(a.sub)+(a.subBuilds.length ? ', which can found '+esc(listAnd(a.subBuilds)) : '')+'</dd>' : '')+
      (a.tales ? '<dt>Tales</dt><dd>'+ulink(a.tales)+'</dd>' : '')+(a.folk ? '<dt>Folklore</dt><dd>'+blink(a.folk)+'</dd>' : '')+(a.remains ? '<dt>Remains</dt><dd>'+blink(a.remains)+'</dd>' : '')+
      (a.heritage && HX[a.heritage] ? '<dt>Heritage</dt><dd>'+esc(HX[a.heritage].n)+'</dd>' : '');
    return '<article class="card"><div class="card-h">'+icon(a.ic,56)+'<div class="card-t"><h3>'+ulink(a.id, a.n)+'</h3><div class="meta"><span class="tag tag-B">Animal</span><span class="tag tag-new">Round 8</span></div></div></div><dl class="kv">'+kv+'</dl></article>';
  }).join('');
  var her = C8.heritage.filter(function(h){ return !h.live; }).map(function(h){
    var eras = h.era.map(function(x){ return esc(x.era)+': '+c3(x.v); }).join('; ');
    return '<div class="mini"><div class="card-h">'+icon(h.ic,40)+'<div class="card-t"><b>'+esc(h.n)+'</b></div></div>'+(h.game ? h.game : '<p style="font-size:.88rem">'+eras+'</p>')+
      (h.units.length ? '<p class="muted" style="font-size:.84rem">Carried by '+listAnd(h.units.map(function(id){ return ulink(id); }))+(h.lang ? '; needs a language' : '')+'</p>' : '')+'</div>';
  }).join('');
  var cu = C8.cultures.map(function(c){
    return '<div class="mini"><div class="card-h">'+icon(c.ic,40)+'<div class="card-t"><b>'+esc(c.n)+'</b><div class="meta">'+(c.era !== null ? era(c.era) : '')+'</div></div></div>'+
      '<p style="font-size:.9rem">Its wonder '+blink(c.b)+' gives the culture; '+(c.u.length ? 'its unit'+(c.u.length > 1 ? 's' : '')+': '+listAnd(c.u.map(function(id){ return ulink(id); })) : 'no unit of its own')+'.</p></div>';
  }).join('');
  return '<p class="lead">Round 8 brings sixteen animals the mod lacked, each wild with its own spawning rules and a subdued form, and twenty-four native cultures, each with its world-unique wonder, its culture resource and its unit, built as the mod\'s own cultures are.</p>'+
    '<div class="sec"><h2>Animals</h2><div class="grid wide">'+an+'</div></div>'+(her ? '<div class="sec"><h2>Heritage</h2><div class="minis">'+her+'</div></div>' : '')+
    '<div class="sec"><h2>Native cultures</h2><div class="minis">'+cu+'</div></div>';
}

/* ---------- improvements and routes of round 8, below the Tiles view ---------- */
function tiles8(){
  if (!C8 || (RF && RF !== 8)) return '';
  var BX = {}; C8.builds.forEach(function(b){ BX[b.id] = b; });
  function built(x){ return '<ul>'+x.builds.map(function(id){ var b = BX[id]; return '<li>'+esc(b.n)+': '+fmt(b.work)+' work and '+fmt(b.gold)+' gold, with '+esc(b.tech)+'; by '+esc(listAnd(b.by))+'</li>'; }).join('')+'</ul>'; }
  var im = C8.impr.map(function(i){
    var kv = '<dt>Where</dt><dd>'+esc(i.terr.join(', '))+(i.water ? ' (water)' : '')+(i.flat ? ', flat land only' : '')+'</dd>'+
      '<dt>Yield</dt><dd>'+yieldChips(i.y)+'</dd>'+(i.rungs.length ? '<dt>Later</dt><dd><ul>'+i.rungs.map(function(r){ return '<li>'+ywords(r.y)+' with '+esc(r.tech)+'</li>'; }).join('')+'</ul></dd>' : '')+
      (i.up ? '<dt>Grows into</dt><dd>'+ilink(i.up.id, i.up.n)+' after '+plural(i.up.turns,'turn')+' of being worked</dd>' : '')+(i.from.length ? '<dt>Grows from</dt><dd>'+i.from.map(function(f){ return ilink(f.id, f.n); }).join(', ')+'</dd>' : '')+
      (i.health ? '<dt>Health</dt><dd>'+signed(i.health)+' per 100 tiles, for the city that works it</dd>' : '')+(i.props.length ? '<dt>Property</dt><dd>'+esc(i.props.join('; '))+'</dd>' : '')+
      (i.airdef ? '<dt>Air defence</dt><dd>'+signed(i.airdef)+'%</dd>' : '')+'<dt>If pillaged</dt><dd>'+(i.down ? 'Turns back into '+esc(i.down.n) : 'Destroyed')+(i.pgold ? '; about '+fmt(i.pgold)+' gold for the pillager' : '')+'</dd>'+
      '<dt>Built with</dt><dd>'+built(i)+'</dd>';
    return '<article class="card" id="i-'+i.id+'"><div class="card-h">'+icon(i.ic,56)+'<div class="card-t"><h3>'+esc(i.n)+'</h3><div class="meta"><span class="tag tag-B">Tile improvement</span><span class="tag tag-new">Round 8</span>'+era(i.era)+'<span>'+esc(i.tech)+'</span></div></div></div>'+
      (i.game ? '<span class="src">In the game</span>'+i.game : '')+'<dl class="kv">'+kv+'</dl><details><summary>Background</summary><div class="pedia">'+i.pedia+'</div></details></article>';
  }).join('');
  var rt = C8.routes.map(function(r){
    var kv = '<dt>Movement</dt><dd>cost '+r.move+' (flat '+r.flat+')</dd><dt>Yield</dt><dd>'+yieldChips(r.y)+'</dd>'+(r.needs.length ? '<dt>Needs</dt><dd>'+esc(listOr(r.needs))+'</dd>' : '')+'<dt>Built with</dt><dd>'+built(r)+'</dd>';
    return '<article class="card" id="i-'+r.id+'"><div class="card-h">'+icon(r.ic,56)+'<div class="card-t"><h3>'+esc(r.n)+'</h3><div class="meta"><span class="tag tag-B">Route</span><span class="tag tag-new">Round 8</span></div></div></div>'+
      (r.game ? '<span class="src">In the game</span>'+r.game : '')+'<dl class="kv">'+kv+'</dl></article>';
  }).join('');
  return '<div class="sec"><h2>Round 8: improvements and routes</h2><p class="lead">'+plural(C8.impr.length,'improvement')+' for the sea, the tundra and the ice, late Earth and the living worlds, and '+plural(C8.routes.length,'route')+'. Workers of the mod and of the pack gain their builds.</p><div class="grid wide">'+im+rt+'</div></div>';
}

/* ---------- upgrade lines of round 8, below the Units view ---------- */
function units8(){
  if (!C8 || (RF && RF !== 8) || !C8.ulines.length) return '';
  var rows = C8.ulines.map(function(l){
    return '<div class="flow">'+l.edges.map(function(e){ return (UIX[e[0]] ? ilink(e[0], l.names[e[0]]) : esc(l.names[e[0]]))+'<i>→</i>'+(UIX[e[1]] ? ilink(e[1], l.names[e[1]]) : esc(l.names[e[1]])); }).join('<i>·</i>')+'</div>';
  }).join('');
  return '<div class="sec"><h2>Round 8: upgrade lines</h2><p class="lead">Where the round\'s units fit into the upgrade lines: each arrow is an upgrade a unit may take, of the pack\'s units or of the mod\'s that now lead to one of them. A target always comes later in the tree than its source.</p>'+rows+'</div>';
}
/* ---------- end of round 8 ---------- */

/* ---------- firmament (round 9) ---------- */
/* Round 9 "Firmament": D.firmament, read by build_r9.py (with build_data.py) from the round's files and the game's help text.
   Its buildings are cards of D.buildings (round 9), its trade goods of D.bonuses, its guide pages of D.pages; this tab shows
   them by batch with their own search and filters, and adds the charters, the map resources of open space with their
   improvements, the trade goods, the Lodes survey, the parity table, the megacity test and real game pictures. The Tiles
   view lists the round's improvements too (tiles9). Spliced into template.html by splice_r9.py. */
var F9 = D.firmament || null;
var F9B = [], F9R = {}, F9I = {}, F9CHARTER = {};
var F9LOC = {both:'Both orbital kinds', cis:'Near-Earth only', deep:'Deep space only'};
if (F9){
  F9B = inRound(D.buildings, 9);
  F9.charters.forEach(function(c){ c.line.forEach(function(id, i){ F9CHARTER[id] = [c.id, i]; }); });
  F9.res.forEach(function(x){ F9R[x.id] = x; });
  F9.impr.forEach(function(x){ F9I[x.id] = x; });
}
var f9 = {q:'', cls:'all', era:'all', loc:'all', batch:'all'}, f9t = null;
function f9n(id){ return BIX[id] ? BIX[id].n : id; }
function f9link(id){ return '<button type="button" class="linkbtn" data-f9go="'+id+'">'+esc(f9n(id))+'</button>'; }
function f9parts(c){ return [c.B ? plural(c.B,'ordinary building') : '', c.NW ? plural(c.NW,'National Wonder') : '', c.WW ? plural(c.WW,'World Wonder') : ''].filter(Boolean).join(', '); }
/* the card of the Buildings view, with ids of its own on this tab; a charter step says which line it belongs to */
function f9card(b){
  var ch = F9CHARTER[b.id], x = {};
  for (var k in b) x[k] = b[k];
  if (ch) x.help = (b.help ? b.help+' ' : '')+(ch[1] ? 'Step '+ch[1]+' of 4 of the '+f9link(ch[0])+' line: it needs the step before it in the city.' : 'A charter: it opens a line of four buildings, and a city may hold every charter.');
  return card(x).replace(' id="c-'+b.id+'"', ' id="f9c-'+b.id+'"');
}
function f9filtered(){
  var q = f9.q.trim().toLowerCase();
  return F9B.filter(function(b){
    return (f9.cls === 'all' || b.cls === f9.cls) && (f9.era === 'all' || b.era === +f9.era) && (f9.loc === 'all' || F9.x[b.id].loc === f9.loc) &&
      (f9.batch === 'all' || b.batch === f9.batch) && (!q || b._s.indexOf(q) >= 0);
  });
}
function f9list(){
  var r = f9filtered();
  var html = F9.batches.map(function(x){
    var bs = r.filter(function(b){ return b.batch === x.k; });
    if (!bs.length) return '';
    var all = F9.counts.batch[x.k];
    return '<div class="sec thread" id="f9-'+x.k+'"><div class="thread-h"><h2>'+esc(x.n)+'</h2><span class="muted">'+esc(x.theme)+'</span></div>'+
      '<p class="count">'+(bs.length === all.all ? '' : bs.length+' shown of ')+f9parts(all)+'</p><div class="grid">'+bs.map(f9card).join('')+'</div></div>';
  }).join('');
  return {n: r.length, html: html || '<div class="empty"><p>Nothing matches these filters. Clear the search box or pick another era, kind, place or batch.</p></div>'};
}
function f9chips(key, opts){
  return opts.map(function(o){ return '<button type="button" class="chip" data-f9k="'+key+'" data-f9v="'+o[0]+'" aria-pressed="'+String(f9[key] === o[0])+'">'+esc(o[1])+'<span>'+o[2]+'</span></button>'; }).join('');
}
function f9controls(){
  var A = F9.counts.all, L = F9.counts.loc;
  return '<div class="row"><span class="label">Kind</span>'+f9chips('cls', [['all','All',A.all],['WW','World Wonders',A.WW],['NW','National Wonders',A.NW],['B','Buildings',A.B]])+'</div>'+
    '<div class="row"><span class="label">Place</span>'+f9chips('loc', [['all','All',A.all]].concat(['both','cis','deep'].map(function(k){ return [k, F9LOC[k], L[k] || 0]; })))+'</div>'+
    '<div class="row"><span class="label">Batch</span>'+f9chips('batch', [['all','All',A.all]].concat(F9.batches.map(function(x){ return [x.k, x.n, F9.counts.batch[x.k].all]; })))+'</div>';
}
function f9count(n){ return n+' of '+F9.counts.all.all+' buildings'; }
function f9paint(chipsToo){
  var L = f9list(), el = document.getElementById('f9-list'), c = document.getElementById('f9-count');
  if (el) el.innerHTML = L.html;
  if (c) c.textContent = f9count(L.n);
  if (chipsToo){ var ch = document.getElementById('f9-chips'); if (ch) ch.innerHTML = f9controls(); }
}
document.addEventListener('input', function(e){
  if (!e.target || e.target.id !== 'f9-q') return;
  clearTimeout(f9t); var v = e.target.value; f9t = setTimeout(function(){ f9.q = v; f9paint(false); }, 120);
});
document.addEventListener('change', function(e){ if (e.target && e.target.id === 'f9-era'){ f9.era = e.target.value; f9paint(false); } });
document.addEventListener('click', function(e){
  var t = e.target, k = t.closest && t.closest('[data-f9k]');
  if (k){ f9[k.dataset.f9k] = k.dataset.f9v; f9paint(true); return; }
  var g = t.closest && t.closest('[data-f9go]');
  if (g){   /* a link to a building of this tab: clear the filters so that its card is shown, then go to it */
    f9 = {q:'', cls:'all', era:'all', loc:'all', batch:'all'};
    var q = document.getElementById('f9-q'), s = document.getElementById('f9-era');
    if (q) q.value = ''; if (s) s.value = 'all';
    f9paint(true);
    var c = document.getElementById('f9c-'+g.dataset.f9go); if (c) c.scrollIntoView({block:'start'});
  }
});
function f9table(head, rows, cls){
  return '<div class="tablebox"><table class="fit'+(cls ? ' '+cls : '')+'"><thead><tr>'+head.map(function(h, i){ return '<th'+(i ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>';
}
function f9glyph(x){ return x.gl && PICS['gl:'+x.gl] ? spr('gl:'+x.gl, x.n+' (map sign)', 'Map sign of '+x.n, 'glyph') : ''; }
function f9resCard(x){
  var users = x.users.map(function(id){ return '<li>'+f9link(id)+'</li>'; }).join('');
  var kv = '<dt>Lies on</dt><dd>'+esc(listOr(x.terr.concat(x.feat)))+' ('+esc(x.cats.join(', ').toLowerCase())+')</dd>'+
    '<dt>Revealed by</dt><dd>'+esc(x.reveal)+(x.trade !== x.reveal ? '; traded with '+esc(x.trade) : '')+'</dd>'+
    '<dt>Plot yield</dt><dd>'+yieldChips(x.y)+'</dd>'+
    ((x.health || x.happy) ? '<dt>For cities it supplies</dt><dd>'+[x.health ? signed(x.health)+' health' : '', x.happy ? signed(x.happy)+' happiness' : ''].filter(Boolean).join(', ')+'</dd>' : '')+
    '<dt>Improvement</dt><dd>'+(x.impr.length ? listOr(x.impr.map(function(id){ return '<button type="button" class="linkbtn" data-scroll="f9i-'+id+'">'+esc(F9I[id].n)+'</button>'; })) : 'none')+'</dd>'+
    (users ? '<dt>Building</dt><dd><ul>'+users+'</ul></dd>' : '');
  return '<article class="card" id="f9r-'+x.id+'"><div class="card-h">'+icon(x.ic,56)+'<div class="card-t"><h3>'+esc(x.n)+'</h3><div class="meta"><span class="tag tag-B">Map resource</span>'+newtag({r:9})+era(x.era)+'</div></div>'+f9glyph(x)+'</div>'+
    (x.game ? '<span class="src">In the game</span>'+x.game : '')+'<dl class="kv">'+kv+'</dl><details><summary>Civilopedia</summary><div class="pedia">'+x.pedia+'</div></details></article>';
}
function f9imprCard(m, pre){
  var works = m.works.map(function(r){ return (F9R[r.id] ? '<button type="button" class="linkbtn" data-scroll="f9r-'+r.id+'">'+esc(F9R[r.id].n)+'</button>' : esc(r.id))+(r.trade ? '' : ' (does not connect it for trade)'); });
  if (pre !== 'f9i-') works = m.works.map(function(r){ return esc(F9R[r.id] ? F9R[r.id].n : r.id); });
  var later = m.techy.map(function(t){ return '<li>'+esc(ywords(t.y))+' more once '+esc(t.tech)+' is known</li>'; }).join('');
  return '<div class="mini" id="'+pre+m.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(m.ic,40)+'<div class="card-t"><b>'+esc(m.n)+'</b><div class="meta"><span class="tag tag-B">Tile improvement</span>'+newtag({r:9})+era(m.era)+'<span>'+esc(m.tech)+'</span></div></div></div>'+
    (m.game ? '<span class="src">In the game</span>'+m.game : '')+
    '<dl class="kv"><dt>Works</dt><dd>'+listOr(works)+'</dd><dt>Its yield</dt><dd>'+yieldChips(m.y)+'</dd>'+(later ? '<dt>Later</dt><dd><ul>'+later+'</ul></dd>' : '')+
    '<dt>Built by</dt><dd>'+esc(listOr(m.build.by))+', from '+esc(m.build.tech)+' ('+fmt(m.build.work)+' work)</dd>'+(m.pillage ? '<dt>Pillage</dt><dd>'+fmt(m.pillage)+' gold</dd>' : '')+'</dl>'+
    '<details><summary>Civilopedia</summary><div class="pedia">'+m.pedia+'</div></details></div>';
}
function f9goodCard(id){
  var g = D.bonuses.filter(function(x){ return x.id === id; })[0];
  var made = g.makers.map(function(b){ return BIX[b] && BIX[b].r === 9 ? f9link(b) : blink(b); });
  var uses = g.users.map(function(b){ return '<li>'+(BIX[b] && BIX[b].r === 9 ? f9link(b) : blink(b))+'</li>'; }).join('');
  return '<article class="card" id="f9g-'+g.id+'"><div class="card-h">'+icon(g.ic,56)+'<div class="card-t"><h3>'+esc(g.n)+'</h3><div class="meta"><span class="tag tag-B">Trade good</span>'+newtag(g)+era(g.era)+'<span>'+esc(g.reveal)+'</span></div></div></div>'+
    (g.game ? '<span class="src">In the game</span>'+g.game : '')+
    '<dl class="kv"><dt>Made by</dt><dd>'+(made.length ? listAnd(made) : 'nothing')+'</dd><dt>Used by</dt><dd>'+(uses ? '<ul>'+uses+'</ul>' : 'nothing')+'</dd></dl>'+
    '<details><summary>Civilopedia</summary><div class="pedia">'+g.pedia+'</div></details></article>';
}
function f9shots(){
  var five = F9.shots.map(function(s){ return '<figure>'+spr('g:'+s.id, s.cap, s.cap)+'<figcaption>'+esc(s.cap)+'</figcaption></figure>'; }).join('');
  var models = F9.res.filter(function(x){ return x.shot && PICS['g:'+x.shot]; }).map(function(x){ return '<figure>'+spr('g:'+x.shot, x.n+': the bare body, and the plot worked by its improvement', 'The '+x.n+' on the map')+'<figcaption>'+esc(x.n)+'</figcaption></figure>'; }).join('');
  return '<div class="sec" id="f9-game"><h2>In the game</h2><p class="lead">Taken by the test bench in the game with round 9 as a test stage, on 16 November 2026: a habitat\'s city screen, the survey question, a resource on the map, a wonder\'s painting and the round\'s guide.</p><div class="gal">'+five+'</div>'+
    (models ? '<h3>The resources of open space on the map</h3><p class="muted" style="font-size:.9rem;max-width:80ch">Each resource\'s own model, bare on the left and worked by its improvement on the right.</p><div class="gal">'+models+'</div>' : '')+'</div>';
}
function f9tested(){
  var T = F9.tested, W = {research:'Research', gold:'Gold', production:'Production', culture:'Culture', espionage:'Espionage', happiness:'Happiness', health:'Health', food:'Food', buildings:'Buildings'};
  var rows = T.rows.map(function(r){ return '<tr>'+tc('', W[r.k] || esc(r.k))+tc('Before', fmt(r.before))+tc('After', fmt(r.after))+tc('Change', (r.after >= r.before ? '+' : '')+(r.before ? Math.round((r.after - r.before) / r.before * 100) : 0)+' percent')+'</tr>'; });
  var g = T.growth.map(function(s){ return esc(s.stage)+': food ceiling '+s.food[0]+' → '+s.food[1]+' citizens, happiness ceiling '+esc(s.happy[0])+' → '+esc(s.happy[1])+' ('+esc(s.binds.replace(' / ', ' binds before, ')+' after')+')'; });
  return '<div class="sec" id="f9-tested"><h2>Tested</h2><p class="lead">Round 9 was tested in the game as a test stage before it was installed. The deciding test: a cislunar megacity of 340 citizens with every live building built, measured before and after every round-9 building it can hold. Round 9 adds breadth rather than food: the food ceiling with the last technology moves from '+T.ceiling[0]+' to '+T.ceiling[1]+' citizens.</p>'+
    f9table(['Per turn', 'Before', 'After', 'Change'], rows)+
    (g.length ? '<p class="muted" style="font-size:.9rem;max-width:80ch">In a young habitat (round 3\'s setup): '+g.join('; ')+'.</p>' : '')+'</div>';
}
function f9survey(){
  var S = F9.survey;
  return '<div class="sec" id="f9-old"><h2>Older games: the Lodes survey</h2>'+
    '<div class="ev'+(S.art && PICS['e:'+S.art] ? '' : ' noimg')+'">'+(S.art ? pic('e', S.art, 'The Lodes survey', 'Picture of the Lodes survey', 256, 256) : '')+'<div class="ev-body">'+
    '<p style="max-width:80ch">A new map places the resources of open space by itself. A game begun before this round has none of them; once, while '+esc(S.share)+' of them have no copy on the map, a human player is asked:</p><p class="quote">'+S.q+'</p>'+
    '<ol class="choices">'+S.c.map(function(c){ return '<li><b>'+c.t+'</b><ul><li>'+c.h+'</li></ul></li>'; }).join('')+'</ol>'+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">The first copy of each missing resource goes, where the terrain allows, into the work radius of an existing orbital city; the rest are placed as a new map of that size would have them. If this map has no place for any of them, the first choice says so: “'+S.none+'”</p></div></div></div>';
}
function firmamentView(){
  if (!F9) return '';
  if (RF && RF !== 9) return '<div class="empty"><p>The Firmament is new in round 9.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = F9.counts, A = C.all, P = F9.parity;
  var gates = [0, 1, 2, 3, 4].map(function(i){ var g = []; F9.charters.forEach(function(c){ var x = F9.x[c.line[i]]; if (x && x.gate !== null && g.indexOf(x.gate) < 0) g.push(x.gate); }); return g.sort(function(a, b){ return a - b; }); });
  var tiles = [[A.all,'buildings for orbital cities: '+A.B+' ordinary, '+A.NW+' National Wonders, '+A.WW+' World Wonders'],[F9.charters.length,'habitat charters, each with a line of four buildings'],
    [F9.res.length,'map resources of open space'],[F9.impr.length,'tile improvements for them'],[F9.goods.length,'new trade goods made in orbit'],[inRound(D.pages, 9).length,'guide pages']];
  var toc = [['f9-game','In the game'],['f9-tested','Tested'],['f9-counts','Counts'],['f9-parity','Parity'],['f9-buildings','Buildings'],['f9-charters','Charters'],['f9-res','Space resources'],['f9-goods','Trade goods'],['f9-old','Older games']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var eras = Object.keys(C.era);
  var crow = eras.map(function(e){ var c = C.era[e]; return '<tr>'+tc('Era', esc(e))+tc('Buildings', fmt(c.B))+tc('National Wonders', fmt(c.NW))+tc('World Wonders', fmt(c.WW))+tc('All', '<b>'+fmt(c.all)+'</b>')+'</tr>'; });
  crow.push('<tr>'+tc('Era', '<b>All three</b>')+tc('Buildings', '<b>'+fmt(A.B)+'</b>')+tc('National Wonders', '<b>'+fmt(A.NW)+'</b>')+tc('World Wonders', '<b>'+fmt(A.WW)+'</b>')+tc('All', '<b>'+fmt(A.all)+'</b>')+'</tr>');
  var brow = F9.batches.map(function(x){ var c = C.batch[x.k]; return '<tr>'+tc('Batch', '<button type="button" class="linkbtn" data-scroll="f9-'+x.k+'">'+esc(x.n)+'</button><small>'+esc(x.theme)+'</small>', 'wrap-cell')+tc('Buildings', c.B ? fmt(c.B) : '–')+tc('National Wonders', c.NW ? fmt(c.NW) : '–')+tc('World Wonders', c.WW ? fmt(c.WW) : '–')+tc('All', fmt(c.all))+'</tr>'; });
  var prow = P.rows.map(function(r){ return '<tr>'+tc('Era', r.era === 'all three' ? '<b>All three</b>' : esc(r.era))+r.c.map(function(c, i){ return tc(P.cols[i], (r.era === 'all three' ? '<b>'+fmt(c[2])+'</b>' : fmt(c[2]))+'<small>'+fmt(c[0])+' before, '+signed(c[1]).replace('−0','+0')+' in round 9</small>'); }).join('')+'</tr>'; });
  var won = P.wonders.map(function(w){ return esc(w.city)+': National Wonders '+w.nw[0]+' → '+w.nw[1]+', World Wonders '+w.ww[0]+' → '+w.ww[1]; });
  var ch = F9.charters.map(function(c){
    var rows = c.line.map(function(id, i){ var b = BIX[id], x = F9.x[id];
      return '<tr>'+tc('Step', i ? 'Step '+i : 'Charter')+tc('Building', icon(b.ic, 24)+' '+f9link(id), 'wrap-cell')+tc('Technology', esc(b.tech)+'<small>'+D.eras[b.era]+'</small>', 'wrap-cell')+tc('Citizens', x.gate !== null ? 'more than '+x.gate : '–')+tc('What it gives', (b.base && b.base.length ? b.base.join(', ')+(b.eff.length ? '; ' : '') : '')+esc(b.eff.join('; ')) || '–', 'wrap-cell')+'</tr>'; });
    return '<div class="civcat"><h3>'+esc(BIX[c.id].n)+'</h3>'+f9table(['Step','Building','Technology','Citizens','What it gives'], rows, 'steps')+'</div>';
  }).join('');
  var L = f9list();
  var live = F9.biLive.length ? '<p class="muted" style="font-size:.9rem;max-width:80ch">The Foundries also make '+plural(F9.biLive.length,'resource')+' the game already has: '+listAnd(F9.biLive.map(function(r){ return esc(r.n)+' ('+listAnd(r.by.map(f9link))+')'; }))+'.</p>' : '';
  var pend = F9.pending.length ? '<p class="pend"><b>Game help text pending</b> for '+plural(F9.pending.length,'item')+' of this round: their effects are shown from the files.</p>' : '';
  return '<p class="lead">Round 3 made orbital cities big: a free-flying habitat grows to about 340 citizens late in the Stellar era. Yet a count of the game showed that an orbital city had only about half as much to build as an Earth city in the last three eras: fewer science and defence buildings, few that make trade goods, few National Wonders, and no map resources in open space at all. Round 9 closes that gap with '+fmt(A.all)+' buildings for orbital cities, the first map resources of open space with their tile improvements, new trade goods made in orbit, and one new idea: habitats take charters, more of them as they grow. It adds no technologies, units or civics.</p>'+
    '<p class="pend"><b>'+(F9.installed ? 'Round 9 installed '+esc(F9.installed) : 'Round 9 - written, reviewed and tested in the game; not yet installed')+'.</b> Every card shows the game\'s own help text, written by the game with the round in it, beside the numbers of the files.'+(F9.guide && PGX[F9.guide] ? ' The game explains the round in its own Civilopedia pages, starting with '+ilink(F9.guide, PGX[F9.guide].t)+'.' : '')+'</p>'+pend+
    '<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    f9shots()+f9tested()+
    '<div class="sec" id="f9-counts"><h2>Counts</h2><p class="lead">The buildings of the round by era and kind, and by batch. Every one stands on a technology of the Nanotech, Transhuman or Stellar era.</p>'+
      f9table(['Era','Buildings','National Wonders','World Wonders','All'], crow)+f9table(['Batch','Buildings','National Wonders','World Wonders','All'], brow)+'</div>'+
    '<div class="sec" id="f9-parity"><h2>Parity</h2><p class="lead">What a city can build, per era: the player-built buildings unlocked in that era, before round 9 and with it, for an Earth city, a cislunar orbital city and a deep-space orbital city in open space. Counted by the round\'s own model of the engine rules (map categories, terrain, feature and resource gates, buildings needed in the city).</p>'+
      f9table(['Era'].concat(P.cols), prow)+'<p class="muted" style="font-size:.9rem;max-width:80ch">Of the three eras, '+won.join('; ')+'.</p></div>'+
    '<div class="sec" id="f9-buildings"><h2>Buildings by batch</h2><p class="lead">Each batch is one theme. Search and filter the '+fmt(A.all)+' buildings; a card shows the game\'s own help text, the kind, technology, era and cost, where it can be built and what it needs, its painting for a wonder, and its Civilopedia text. The same cards are in the Buildings view.</p>'+
      '<div class="controls"><div class="row"><input type="search" id="f9-q" placeholder="Search name, technology or effect" aria-label="Search round-9 buildings">'+
        '<select id="f9-era" aria-label="Era"><option value="all">All eras</option>'+eras.map(function(e){ var i = D.eras.indexOf(e); return '<option value="'+i+'"'+(f9.era === String(i) ? ' selected' : '')+'>'+e+' ('+C.era[e].all+')</option>'; }).join('')+'</select></div>'+
        '<div id="f9-chips">'+f9controls()+'</div></div>'+
      '<div class="count" id="f9-count">'+f9count(L.n)+'</div><div id="f9-list" style="display:flex;flex-direction:column;gap:22px">'+L.html+'</div></div>'+
    '<div class="sec" id="f9-charters"><h2>Charters</h2><p class="lead">A charter says what a part of the hull is for. There are '+F9.charters.length+', each with a line of four buildings, and they are not exclusive: a city may hold all of them. What paces them is size: a charter needs more than '+listOr(gates[0].map(String))+' citizens while it is being built, and the steps of its line more than '+[1, 2, 3, 4].map(function(i){ return listOr(gates[i].map(String)); }).join(', ')+'. Each step needs the step before it, and every charter needs the city\'s first hull, the Bernal Sphere.</p>'+ch+'</div>'+
    '<div class="sec" id="f9-res"><h2>Space resources</h2><p class="lead">The first map resources of open space and cislunar space: places and small bodies worth working, each with its own sign in the game\'s font. Each has one building that needs it on a plot of your own in the city\'s radius, and an improvement that works it; '+esc(listAnd(F9.workers))+' can build those.</p>'+
      '<div class="grid wide">'+F9.res.map(f9resCard).join('')+'</div>'+
      '<h3>Tile improvements</h3><div class="minis">'+F9.impr.map(function(m){ return f9imprCard(m, 'f9i-'); }).join('')+'</div></div>'+
    '<div class="sec" id="f9-goods"><h2>Trade goods</h2><p class="lead">'+plural(F9.goods.length,'new manufactured resource')+' made in orbital cities and never placed on the map: each is made by a building of the Foundries and used by others. Their cards are in the Trade goods view too.</p><div class="grid wide">'+F9.goods.map(f9goodCard).join('')+'</div>'+live+'</div>'+
    f9survey();
}
/* the round's improvements below the Tiles view (as round 8's) */
function tiles9(){
  if (!F9 || (RF && RF !== 9)) return '';
  return '<div class="sec"><h2>Round 9: improvements of the resources of open space</h2><p class="lead">'+plural(F9.impr.length,'improvement')+' that work the map resources of open space and connect them for trade; '+esc(listAnd(F9.workers))+' gain their builds. Each resource and its building are on the Firmament tab.</p><div class="minis">'+F9.impr.map(function(m){ return f9imprCard(m, 'i9-'); }).join('')+'</div></div>';
}
/* the round's part of the Overview */
function overview9(C, kindsOf){
  if (!F9) return '';
  function c9(k){ return F9B.filter(function(b){ return b.coll === k; }); }
  var g9 = inRound(D.bonuses, 9);
  var cards = [
    ['firmament',null,'Buildings for orbital cities', plural(F9B.length,'building'), 'By batch, with the charters, the space resources, the parity table and the test in the game.', 9],
    ['buildings','firmament','Orbital buildings', c9('firmament').length+' entries', kindsOf(c9('firmament'))+': science, defence, industry, trade, daily life, culture and the place-bound lines.', 9],
    ['buildings','charter','Habitat charters', c9('charter').length+' entries', plural(F9.charters.length,'charter')+', each with a line of four; a city may hold all of them, as it grows.', 9],
    ['buildings','fwonder','Wonders of the Firmament', c9('fwonder').length+' entries', kindsOf(c9('fwonder'))+': megastructures, missions and institutions of a spacefaring people.', 9],
    ['firmament',null,'Map resources of open space', plural(F9.res.length,'resource')+', '+plural(F9.impr.length,'improvement'), 'Places and small bodies worth working, with their signs, improvements and '+plural(c9('lodework').length,'building')+'.', 9],
    ['goods',null,'Goods made in orbit', plural(g9.length,'good'), esc(listAnd(g9.map(function(g){ return g.n; })))+'.', 9],
    ['guide',null,'Guide pages and hints', inRound(D.pages, 9).length+' pages, '+inRound(D.hints, 9).length+' hints', 'Civilopedia pages that walk through the round, and new loading-screen hints.', 9]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 9: Firmament</h2><p class="lead">The ninth round gives orbital cities as much to build as cities on Earth: buildings for every late technology, habitat charters, the first map resources of open space, trade goods made in orbit and new wonders. Every entry it added carries a Round 9 label; the eighth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* the round's pictures in the Artwork view */
function art9(){
  if (!F9 || (RF && RF !== 9)) return '';
  var gl = F9.res.filter(function(x){ return x.gl && PICS['gl:'+x.gl]; }).map(function(x){ return '<figure>'+f9glyph(x)+'<figcaption>'+esc(x.n)+'</figcaption></figure>'; }).join('');
  var S = F9.survey;
  return (gl ? '<div class="sec"><h2>Map signs of round 9</h2><p class="muted">The signs of the '+plural(F9.res.length,'resource')+' of open space, drawn into the game\'s font. Enlarged here from 20 × 20 pixels.</p><div class="flags">'+gl+'</div></div>' : '')+
    (S.art && PICS['e:'+S.art] ? '<div class="sec"><h2>The Lodes survey</h2><div class="gal sq"><figure>'+pic('e', S.art, 'The Lodes survey', 'Picture of the Lodes survey', 256, 256)+'<figcaption>The Lodes survey</figcaption></figure></div></div>' : '');
}
/* ---------- end of round 9 ---------- */
/* ---------- strata (round 10) ---------- */
/* Round 10 "Strata": D.strata, read by build_r10.py (with build_data.py) from the round's files and papers. Its guide pages
   and hints are entries of D.pages and D.hints (round 10). This tab explains how a tile is shared, lists every
   complementary improvement with its own search and filters, sets the solar ladder against the wind turbine, and gives the
   land-use marks, the measured results, the pillage rule, the game option, the engine, the known gaps and the remove
   command. The Tiles view lists the round's own improvements too (tiles10). Spliced into template.html by splice_r10.py. */
var S10 = D.strata || null;
var S10X = {}, S10F = {}, S10M = {};
var S10DOM = {land:'Land', water:'Water', colony:'Moon, Mars, Venus', space:'Open space'};
var S10HOME = ['NW','CN','NE','CW','CE','BAND'];
if (S10){
  S10.rows.forEach(function(r){ S10X[r.id] = r; r._s = (r.n+' '+(r.tech ? r.tech.n : '')+' '+r.carries.concat(r.refuses).join(' ')+' '+r.fx.join(' ')+' '+r.terr.join(' ')).toLowerCase(); });
  S10.fams.forEach(function(f){ S10F[f.i] = f.m; });
  S10.marks.forEach(function(m){ S10M[m.k] = m; });
}
var s10 = {q:'', dom:'all', kind:'all', home:'all'}, s10t = null;
function s10cap(s){ return s.charAt(0).toUpperCase() + s.slice(1); }
function s10mark(k){ return S10M[k] ? s10cap(S10M[k].n) : k; }
/* a button of round 10: a 64 x 64 cell of img/bt/0.webp, drawn at size px */
function s10ic(r, size){
  var p = r.bt && PICS['bt:'+r.bt];
  if (!p) return '<span class="ic ic-none" style="width:'+size+'px;height:'+size+'px"></span>';
  var s = SHEETS[p[0]], k = size / p[3];
  return '<span class="ic" aria-hidden="true" style="width:'+size+'px;height:'+size+'px;background-image:url('+s[0]+');background-size:'+(s[1]*k)+'px '+(s[2]*k)+'px;background-position:-'+(p[1]*k)+'px -'+(p[2]*k)+'px"></span>';
}
function s10y(y){ return y.join(' / '); }
/* the first cell of a row: no label, so that on a phone it heads the stacked row over its full width */
function s10first(h){ return '<td class="wrap-cell l"><div>'+h+'</div></td>'; }
function s10x(v){ return v.toFixed(1)+' ×'; }
function s10link(id){ return '<button type="button" class="linkbtn" data-s10go="'+id+'">'+esc(S10X[id].n)+'</button>'; }
function s10fam(r){
  var m = S10F[r.fam];
  return m.length < 2 ? '<span class="muted">own family</span>' : m.map(function(id){ return id === r.id ? '<b>'+esc(S10X[id].n)+'</b>' : s10link(id); }).join(' → ');
}
function s10marks(list){ return list.length ? list.map(s10mark).join(', ') : '–'; }
function s10detail(r){
  var b = r.build[0], kv = '';
  if (r.fx.length && !r.game) kv += '<dt>Also</dt><dd><ul>'+r.fx.map(function(x){ return '<li>'+esc(x)+'</li>'; }).join('')+'</ul></dd>';
  if (r.route.length){
    var g = {}; r.route.forEach(function(x){ var k = s10y(x.y); (g[k] = g[k] || []).push(x.route); });
    kv += '<dt>On a route</dt><dd><ul>'+Object.keys(g).map(function(k){ return '<li>'+esc(listOr(g[k]))+': +'+k.replace(/ \/ /g, ' / +')+'</li>'; }).join('')+'</ul></dd>';
  }
  var bon = r.bonus.filter(function(x){ return x.find; });
  if (bon.length) kv += '<dt>Can find</dt><dd>'+esc(listOr(bon.map(function(x){ return x.n; })))+' (a chance of 1 in '+fmt(bon[0].find)+' per turn while worked'+(bon.some(function(x){ return x.find !== bon[0].find; }) ? ', or as listed in the game' : '')+')</dd>';
  var con = r.bonus.filter(function(x){ return x.trade; });
  if (con.length) kv += '<dt>Connects</dt><dd>'+esc(listAnd(con.map(function(x){ return x.n+(x.y.some(Boolean) ? ' (+'+s10y(x.y).replace(/ \/ /g, ' / +')+')' : ''); })))+'</dd>';
  kv += '<dt>Where</dt><dd>'+esc([r.terr.length ? plural(r.terr.length, 'terrain')+': '+listAnd(r.terr) : 'any '+(r.dom.indexOf('water') >= 0 ? 'water' : 'land')+' tile its rules allow'].concat(r.feat.length ? ['also in '+listAnd(r.feat)] : [], r.where).join('; '))+'</dd>';
  if (b) kv += '<dt>Built by</dt><dd>'+(b.by.length ? plural(b.by.length, 'kind of worker')+' ('+esc(listAnd(b.by))+')' : 'the workers that built it before this round')+'; '+fmt(b.work)+' work, '+fmt(b.gold)+' gold'+(b.tech && (!r.tech || b.tech.id !== r.tech.id) ? '; the build needs '+esc(b.tech.n) : '')+'</dd>';
  if (r.up) kv += '<dt>Grows into</dt><dd>'+s10link(r.up.id)+(r.game ? ' (the game\'s text above gives the time)' : ' after '+r.up.turns+' turns of being worked (at Normal speed)')+', once that one\'s technology is known</dd>';
  if (r.down) kv += '<dt>Pillaged</dt><dd>becomes '+(S10X[r.down] ? s10link(r.down) : esc(r.down))+'</dd>';
  if (r.pgold && !r.game) kv += '<dt>Pillage gold</dt><dd>'+fmt(r.pgold)+'</dd>';
  kv += '<dt>On the map</dt><dd>'+esc(S10.homes[r.home])+'; '+(r.model === 'new' ? 'its own new model' : r.model === 'live' ? 'the game\'s own model' : 'a stand-in model until its own is made')+'</dd>';
  var sh = r['with'].map(function(id){ return esc(S10X[id].n); }), no = r['not'].map(function(id){ return esc(S10X[id].n); });
  kv += '<dt>Beside</dt><dd>'+(sh.length ? esc(listAnd(r['with'].map(function(id){ return S10X[id].n; }))) : 'no other complementary improvement on its kind of ground')+'</dd>';
  if (no.length) kv += '<dt>Never beside</dt><dd>'+esc(listAnd(r['not'].map(function(id){ return S10X[id].n; })))+'</dd>';
  var g = r.game ? '<span class="src">In the game</span>'+r.game+(r.gameBuild ? '<span class="src">Its build</span>'+r.gameBuild : '') : '';
  return '<details><summary>More</summary>'+g+'<dl class="kv">'+kv+'</dl>'+(r.pedia ? '<div class="pedia">'+r.pedia+'</div>' : '')+'</details>';
}
function s10row(r){
  var main = r.refuses.filter(function(k){ return S10M[k] && S10M[k].carriers.length; }), seen = {};
  main.forEach(function(k){ S10M[k].carriers.forEach(function(x){ seen[x.id] = 1; }); });
  var mainTxt = main.length ? 'any main improvement except the '+Object.keys(seen).length+' marked '+esc(listOr(main.map(s10mark)).toLowerCase()) : 'any main improvement';
  if (r.refByPrim.length) mainTxt += '; not the '+esc(listAnd(r.refByPrim));
  return '<tr id="s10-'+r.id+'">'+
    s10first('<div class="card-h" style="gap:8px;align-items:center">'+s10ic(r, 32)+'<div class="card-t"><b>'+esc(r.n)+'</b><div class="meta">'+(r.own ? newtag({r:10}) : '<span class="tag">Existing, re-tagged</span>')+'</div></div></div>')+
    tc('Family', s10fam(r), 'wrap-cell')+
    tc('Technology', r.tech ? esc(r.tech.n)+'<small>'+D.eras[r.tech.era]+'</small>' : '–', 'wrap-cell')+
    tc('Yield', s10y(r.y)+(r.full.join() !== r.y.join() ? '<small>→ <b>'+s10y(r.full)+'</b></small>' : ''))+
    tc('Land use', (r.carries.length ? 'carries '+esc(s10marks(r.carries).toLowerCase()) : 'carries no mark')+'<small>'+(r.refuses.length ? 'refuses '+esc(s10marks(r.refuses).toLowerCase()) : 'refuses nothing')+'</small>', 'wrap-cell')+
    tc('Shares a tile with', mainTxt+'<small>'+plural(r['with'].length, 'other complementary', 'other complementaries')+'</small>', 'wrap-cell')+
    tc('Details', s10detail(r), 'wrap-cell')+'</tr>';
}
function s10filtered(){
  var q = s10.q.trim().toLowerCase();
  return S10.rows.filter(function(r){
    return (s10.dom === 'all' || r.dom.indexOf(s10.dom) >= 0) && (s10.kind === 'all' || (s10.kind === 'new') === r.own) && (s10.home === 'all' || r.home === s10.home) && (!q || r._s.indexOf(q) >= 0);
  });
}
function s10list(){
  var r = s10filtered();
  var html = r.length ? '<div class="tablebox"><table class="fit"><thead><tr><th class="l">Improvement</th><th class="l">Family</th><th class="l">Technology</th><th>Yield<br><small>built → every technology</small></th><th class="l">Land use</th><th class="l">Shares a tile with</th><th class="l">Details</th></tr></thead><tbody>'+r.map(s10row).join('')+'</tbody></table></div>'
    : '<div class="empty"><p>Nothing matches these filters. Clear the search box or pick another ground, kind or place.</p></div>';
  return {n: r.length, html: html};
}
function s10chips(key, opts){
  return opts.map(function(o){ return '<button type="button" class="chip" data-s10k="'+key+'" data-s10v="'+o[0]+'" aria-pressed="'+String(s10[key] === o[0])+'">'+esc(o[1])+'<span>'+o[2]+'</span></button>'; }).join('');
}
function s10controls(){
  var R = S10.rows, n = function(f){ return R.filter(f).length; };
  return '<div class="row"><span class="label">Ground</span>'+s10chips('dom', [['all','All',R.length]].concat(['land','water','colony','space'].map(function(k){ return [k, S10DOM[k], n(function(r){ return r.dom.indexOf(k) >= 0; })]; })))+'</div>'+
    '<div class="row"><span class="label">Kind</span>'+s10chips('kind', [['all','All',R.length],['new','New in round 10',S10.counts.own],['live','Existing, re-tagged',S10.counts.live]])+'</div>'+
    '<div class="row"><span class="label">Place</span>'+s10chips('home', [['all','All',R.length]].concat(S10HOME.map(function(h){ return [h, s10cap(S10.homes[h]), S10.counts.home[h] || 0]; })))+'</div>';
}
function s10count(n){ return n+' of '+S10.rows.length+' complementary improvements'; }
function s10paint(chipsToo){
  var L = s10list(), el = document.getElementById('s10-list'), c = document.getElementById('s10-count');
  if (el) el.innerHTML = L.html;
  if (c) c.textContent = s10count(L.n);
  if (chipsToo){ var ch = document.getElementById('s10-chips'); if (ch) ch.innerHTML = s10controls(); }
}
document.addEventListener('input', function(e){
  if (!e.target || e.target.id !== 's10-q') return;
  clearTimeout(s10t); var v = e.target.value; s10t = setTimeout(function(){ s10.q = v; s10paint(false); }, 120);
});
document.addEventListener('click', function(e){
  var t = e.target, k = t.closest && t.closest('[data-s10k]');
  if (k){ s10[k.dataset.s10k] = k.dataset.s10v; s10paint(true); return; }
  var g = t.closest && t.closest('[data-s10go]');
  if (g){   /* a link to another improvement of the table: clear the filters so that its row is shown, then go to it */
    s10 = {q:'', dom:'all', kind:'all', home:'all'};
    var q = document.getElementById('s10-q'); if (q) q.value = '';
    s10paint(true);
    var row = document.getElementById('s10-'+g.dataset.s10go); if (row) row.scrollIntoView({block:'start'});
  }
});
/* the tile seen from above, back at the top: the main improvement in the middle, the homes of the complementaries around it */
function s10diagram(){
  var C = S10.counts.home, P = {NW:[62,58], CN:[150,46], NE:[238,58], CW:[50,150], CE:[250,150]};
  var dots = Object.keys(P).map(function(h){ var p = P[h];
    return '<circle cx="'+p[0]+'" cy="'+p[1]+'" r="20" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2"/><text x="'+p[0]+'" y="'+(p[1]+5)+'" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)">'+(C[h] || 0)+'</text>'; }).join('');
  var labs = [['NW',62,24,'back left'],['CN',150,14,'back middle'],['NE',238,24,'back right'],['CW',50,190,'left'],['CE',250,190,'right']].map(function(l){
    return '<text x="'+l[1]+'" y="'+l[2]+'" text-anchor="middle" font-size="11" fill="var(--muted)">'+l[3]+'</text>'; }).join('');
  return '<svg viewBox="0 0 300 300" role="img" aria-label="A tile seen from above: the main improvement in the middle, places for complementary improvements in the back corners, at the back, left and right of the centre, and a band across the front">'+
    '<rect x="6" y="6" width="288" height="288" rx="10" fill="var(--surface)" stroke="var(--line)" stroke-width="2"/>'+labs+dots+
    '<rect x="105" y="105" width="90" height="90" rx="8" fill="var(--nw-bg)" stroke="var(--nw)" stroke-width="2"/><text x="150" y="146" text-anchor="middle" font-size="13" font-weight="700" fill="var(--nw)">main</text><text x="150" y="163" text-anchor="middle" font-size="11" fill="var(--nw)">improvement</text>'+
    '<rect x="20" y="222" width="260" height="50" rx="6" fill="var(--ww-bg)" stroke="var(--ww)" stroke-width="2"/><text x="150" y="245" text-anchor="middle" font-size="13" font-weight="700" fill="var(--ww)">band across the front: '+(C.BAND || 0)+'</text><text x="150" y="262" text-anchor="middle" font-size="11" fill="var(--ww)">solar, rectenna, terraces, hedges</text>'+
    '<text x="150" y="290" text-anchor="middle" font-size="10" fill="var(--muted)">front of the tile</text></svg>';
}
function s10homes(){
  return '<dl class="kv">'+S10HOME.map(function(h){
    var rs = S10.rows.filter(function(r){ return r.home === h; });
    return '<dt>'+esc(s10cap(S10.homes[h]))+'</dt><dd>'+rs.map(function(r){ return s10link(r.id); }).join(', ')+'</dd>';
  }).join('')+'</dl>';
}
function s10shots(){
  return '<div class="sec" id="s10-game"><h2>In the game</h2><p class="lead">Taken by the test bench in the game with round 10 as a test stage, on 17 November 2026. The camera looks at one tile with its neighbours; the front of the tile is towards the bottom.</p><div class="gal">'+
    S10.shots.map(function(s){ return '<figure>'+spr('g:'+s.id, s.cap, s.cap)+'<figcaption>'+esc(s.cap)+'</figcaption></figure>'; }).join('')+'</div></div>';
}
function s10solar(){
  var L = S10.solar, T = L.turbine, tn = S10X[T.id].n;
  var rows = L.ladder.map(function(x){ var r = S10X[x.id];
    return '<tr>'+s10first('<div class="card-h" style="gap:8px;align-items:center">'+s10ic(r, 28)+'<b>'+(x.rung ? 'Rung '+x.rung+': ' : '')+esc(r.n)+'</b></div>')+
      tc('Technology', esc(r.tech.n)+'<small>column '+x.col+', '+D.eras[r.tech.era]+'</small>', 'wrap-cell')+
      tc('Built', s10y(x.y))+tc('With every technology', '<b>'+s10y(x.full)+'</b>')+
      tc('Against the turbine when it arrives', s10x(x.ratioAt)+'<small>turbine then '+s10y(x.turbAt)+'</small>')+
      tc('At the end', s10x(x.ratioAll))+tc('Ground', esc(r.dom.map(function(d){ return S10DOM[d]; }).join(', ')), 'l')+'</tr>'; });
  var top = L.ladder.filter(function(x){ return x.rung; }).slice(-1)[0], one = L.ladder[0];
  var E = L.example;
  return '<div class="sec" id="s10-solar"><h2>Solar against wind</h2><p class="lead">A tile covered in panels gives far more energy than a few turbines, but the ground under the panels is lost: solar refuses '+esc(listAnd(L.refuses.map(s10mark)).toLowerCase())+'. A turbine refuses nothing and stands in a field of wheat. Solar stacks with mines, quarries, towns, workshops, forts and the Vertical Farm, and with a turbine on the same tile. A worker upgrades a rung in place, as a windmill grows into a turbine.</p>'+
    '<div class="tablebox"><table class="fit"><thead><tr><th class="l">Energy layer</th><th class="l">Technology</th><th>Built<br><small>food / prod. / comm.</small></th><th>With every technology</th><th>Production + commerce against the turbine when it arrives</th><th>At the end</th><th class="l">Ground</th></tr></thead><tbody>'+rows.join('')+'</tbody></table></div>'+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">The '+esc(tn)+' gives '+s10y(T.y)+' when built and '+s10y(T.full)+' with every technology. Rung 1 arrives with the turbine at column '+one.col+' and gives '+one.ratioAt.toFixed(1)+' times its energy; the top rung gives '+top.ratioAt.toFixed(1)+' times when it arrives (column '+top.col+') and '+top.ratioAll.toFixed(1)+' times with every technology. A late '+esc(E.mine)+' ('+s10y(E.mineY)+') with a turbine and the top rung on its tile makes '+s10y(E.tile)+'. '+
    (L.sfa ? 'The '+esc(L.sfa.n)+' of round 8 stays a main improvement of the desert, retuned to '+s10y(L.sfa.y)+' when built; it carries and refuses solar cover, so no rung joins it.' : '')+'</p></div>';
}
function s10marksView(){
  var rows = S10.marks.map(function(m){
    var car = m.carriers.length ? '<details><summary>'+plural(m.carriers.length, 'main improvement')+'</summary><p style="font-size:.9rem">'+esc(listAnd(m.carriers.map(function(x){ return x.n; })))+'</p></details>' : '–';
    return '<tr>'+s10first('<b>'+esc(s10cap(m.n))+'</b>')+tc('Carried by main improvements', car, 'wrap-cell l')+
      tc('Carried by complementary ones', m.comp.length ? m.comp.map(s10link).join(', ') : '–', 'wrap-cell l')+
      tc('Refused by', m.refusedBy.length ? m.refusedBy.map(s10link).join(', ') : '–', 'wrap-cell l')+'</tr>'; });
  return '<div class="sec" id="s10-marks"><h2>Land-use marks</h2><p class="lead">What an improvement does to the ground is written as marks; an improvement may also list marks it will not share a tile with. Two improvements clash when one carries a mark the other refuses. A complementary build that clashes with anything on the tile is refused. A main improvement built over a complementary one that clashes with it is allowed and destroys it, and its build button says so in red: that is the player\'s way to clear a tile. The AI never does it, and automated workers told to leave old improvements do not either. The engine knows '+S10.marks.length+' marks; '+S10.marks.filter(function(m){ return m.refusedBy.length; }).length+' of them are refused by something today.</p>'+
    '<div class="tablebox"><table class="fit"><thead><tr><th class="l">Mark</th><th class="l">Carried by main improvements</th><th class="l">Carried by complementary ones</th><th class="l">Refused by</th></tr></thead><tbody>'+rows.join('')+'</tbody></table></div></div>';
}
function s10measured(){
  var P = S10.papers, M = P.m1, K = P.soak, T = P.turn;
  var pct = function(a, b){ return '+'+Math.round((b - a) / a * 1000) / 10+' %'; };
  return '<div class="sec" id="s10-measured"><h2>Measured</h2><p class="lead">Two tests in the game with the round as a test stage: one late city given every technology, and a long game played by the AI alone.</p>'+
    '<div class="tiles">'+[[pct(M.prod[0], M.prod[1]),'production of a late city (population '+M.pop+', '+M.tiles+' worked land tiles) with a turbine on every worked tile and the top solar rung wherever it was allowed'],
      ['about +'+M.after+' %','the same after the top rung was trimmed (the figure that holds now)'],[pct(M.comm[0], M.comm[1]),'commerce of that city; food unchanged'],
      [fmt(K.impr),'stacked improvements the AI built by itself in '+K.turns+' turns']].map(function(t){ return '<div class="tile"><b>'+t[0]+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">The city: production '+fmt(M.prod[0])+' → '+fmt(M.prod[1])+' per turn, commerce '+fmt(M.comm[0])+' → '+fmt(M.comm[1])+'. The turbine went on all '+M.turbine+' tiles, the top rung on '+M.park+'; it was refused on '+M.forests+' Hybrid Forests (woodland) and '+M.sanct+' Wildlife Sanctuaries (nature preserve), and the '+M.vfarms+' Vertical Farms took it. '+
      'The AI game ran '+K.turns+' turns (turn '+K.from+' to '+K.to+') without a crash; its count of stacked improvements every 50 turns: '+K.curve.map(fmt).join(', ')+'. With the option on, a turn took about '+T.pct+' % longer than with it off at the same size of game ('+T.on+' s against '+T.off+' s over turns '+T.from+' to '+T.to+', one comparison, timed under a debugger). More improvements are more work for the engine.</p></div>';
}
function s10rules(){
  var P = S10.papers, O = S10.option;
  var chains = S10.rows.filter(function(r){ return r.down && S10X[r.down]; }).map(function(r){ return s10link(r.id)+' → '+s10link(r.down); });
  return '<div class="sec" id="s10-rules"><h2>Pillage, the game option and the engine</h2>'+
    '<h3>Pillage</h3><p style="max-width:80ch">A raider takes the newest complementary improvement first and pulls it down one step along its usual pillage chain, as pillage treats any improvement; only the last step removes it. Then the other complementary one, then the main improvement, then the road. Chains among the complementary improvements: '+listAnd(chains)+'.</p>'+
    '<h3>The game option</h3><p style="max-width:80ch"><b>'+esc(O.n)+'</b>, last in the list of game options, is on by default in this mod. A game saved before this round goes on with it off, and nothing in it changes.</p><div class="pedia">'+O.help+'</div>'+
    '<h3>The engine</h3><p style="max-width:80ch">A tile with several improvements needs a new game engine (DLL), <code>rebuilt8</code>, built from the mod\'s own source with the rules, the AI, the drawing and the screens of this round (final build sha1 <code>'+esc(P.engine.sha1)+'</code>). The AI\'s workers and the player\'s automated workers build complementary improvements over an existing main one without replacing it. When the game loads it reports '+P.engine.types+' improvement types, '+P.engine.compl+' of them complementary in '+P.engine.families+' families, and '+P.engine.marks+' land-use marks; this page counts the same from the files: '+S10.counts.comp+' in '+S10.counts.families+' families. Yields, culture and defence of everything on a tile add up; sight takes the best of them; a resource is connected once.</p></div>';
}
function s10gaps(){
  var S = S10, P = S.papers;
  var g = ['<b>Hedgerows</b> uses a stand-in model that shows only a few dark specks on the tile.',
    'The <b>Archaeological Site</b> is hidden behind the farmhouse when it stands on a farm.',
    'The blades of the new <b>wind turbine</b> models (land and offshore) do not turn.',
    plural(S.standins.length, 'improvement')+' still use a stand-in model until their own is made: '+esc(listAnd(S.standins))+'.',
    'No build button was painted for this round: the '+S.buttonsLive+' improvements show existing buttons of the game (as on this page).',
    'Not yet tested in the game: the mouse hover text and clicks on a stacked tile, and the AI pillaging a stacked tile.',
    'Turns run about '+P.turn.pct+' % longer with the option on in one comparison (see Measured).',
    'From the Atomic era the stone windmill is drawn at the centre of its tile instead of its corner; the base mod does the same.',
    'The game\'s help text of an improvement does not list its yields; the yields on this page are read from the files.'];
  return '<div class="sec" id="s10-gaps"><h2>Known gaps</h2><ul class="eff">'+g.map(function(x){ return '<li>'+x+'</li>'; }).join('')+'</ul></div>';
}
function strataView(){
  if (!S10) return '';
  if (RF && RF !== 10) return '<div class="empty"><p>Strata is new in round 10.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = S10.counts, P = S10.papers;
  var tiles = [[C.comp,'complementary improvement types: '+C.own+' new, '+C.live+' existing ones re-tagged'],[C.families,'families (upgrade and pillage chains)'],[C.marks,'land-use marks'],
    [S10.solar.ladder.filter(function(x){ return x.rung; }).length,'rungs of the solar ladder'],[inRound(D.pages, 10).length,'guide pages'],[fmt(P.soak.impr),'stacked improvements the AI built in a '+P.soak.turns+'-turn test game']];
  var toc = [['s10-share','How a tile is shared'],['s10-game','In the game'],['s10-table','Improvements'],['s10-solar','Solar against wind'],['s10-marks','Land-use marks'],['s10-measured','Measured'],['s10-rules','Pillage, option, engine'],['s10-gaps','Known gaps'],['s10-remove','Removing it']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var L = s10list();
  return '<p class="lead">Until now a tile held one improvement: a wind turbine drove out the wheat field it stood in, and a watchtower replaced the mine it guarded. Round 10 lets a tile carry one main improvement and up to two complementary ones beside it: a farm with a wind turbine, a fort with a watchtower, a mine with a turbine and a solar park. What may share a tile is ruled by land use: solar panels cover the ground, so they never share a tile with a farm. The round adds '+C.own+' new complementary improvements, re-tags '+C.live+' existing ones, and gives solar a ladder of three rungs that ends at about three times a wind turbine.</p>'+
    '<p class="pend"><b>'+(S10.installed ? 'Round 10 installed '+esc(S10.installed) : 'Round 10 - written, reviewed and tested in the game; not yet installed')+'.</b> The numbers are read from the round\'s files; each improvement shows the game\'s own help text under More, written by the game with the round installed.'+(S10.guide && PGX[S10.guide] ? ' The game explains the round in its own Civilopedia pages, starting with '+ilink(S10.guide, PGX[S10.guide].t)+'.' : '')+'</p>'+
    '<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+t[0]+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    '<div class="sec" id="s10-share"><h2>How a tile is shared</h2><div class="s10dia"><div>'+s10diagram()+'</div><div style="min-width:0"><p style="max-width:70ch">The main improvement keeps the middle of the tile. Each complementary improvement has its own place around it: tall things stand in the back corners (power at the right, lookouts and signals at the left), compact works sit at the back or beside the centre, and ground covers such as solar panels lie in a band across the front. The numbers say how many complementary improvement types stand in each place.</p>'+
      '<ul class="eff"><li>A tile holds one main improvement and up to two complementary ones, of two different families.</li><li>A complementary improvement keeps its own rules of terrain, feature, river and technology, and can stand on a tile with no main improvement at all.</li><li>Everything on the tile adds up: yields, culture, defence, health.</li><li>An upgrade replaces the older member of a family in its place.</li></ul>'+
      '<details><summary>Which improvement stands where</summary>'+s10homes()+'</details></div></div></div>'+
    s10shots()+
    '<div class="sec" id="s10-table"><h2>Every complementary improvement</h2><p class="lead">Search and filter the '+C.comp+' complementary improvement types. Yields are food / production / commerce, when built and with every technology. “Shares a tile with” counts the main improvements that carry none of the marks it refuses, and the other complementary improvements of its kind of ground that it does not clash with; terrain, feature and technology rules still apply.</p>'+
      '<div class="controls"><div class="row"><input type="search" id="s10-q" placeholder="Search name, technology or mark" aria-label="Search complementary improvements"></div><div id="s10-chips">'+s10controls()+'</div></div>'+
      '<div class="count" id="s10-count">'+s10count(L.n)+'</div><div id="s10-list">'+L.html+'</div></div>'+
    s10solar()+s10marksView()+s10measured()+s10rules()+s10gaps()+
    '<div class="sec" id="s10-remove"><h2>Removing it</h2><p style="max-width:80ch">One command in the mod\'s <code>HorizonsDev</code> folder takes the round out again and puts the game back to its round-9 state, files and engine included (proved on copies of the game):</p><p><code>'+esc(P.remove)+'</code></p><p class="muted" style="font-size:.9rem;max-width:80ch">A game saved with round 10 will probably not load after that (not tested).</p></div>';
}
/* the round's own improvements in the Tiles view */
function s10mini(r){
  return '<div class="mini" id="i10-'+r.id+'"><div class="card-h">'+s10ic(r, 40)+'<div class="card-t"><b>'+esc(r.n)+'</b><div class="meta"><span class="tag tag-B">Complementary</span>'+newtag({r:10})+(r.tech ? era(r.tech.era)+'<span>'+esc(r.tech.n)+'</span>' : '')+'</div></div></div>'+
    (r.game ? '<span class="src">In the game</span>'+r.game : '')+'<dl class="kv"><dt>Yield</dt><dd>'+yieldChips(r.y)+'</dd>'+(r.full.join() !== r.y.join() ? '<dt>With every technology</dt><dd>'+yieldChips(r.full)+'</dd>' : '')+
    '<dt>Carries</dt><dd>'+esc(s10marks(r.carries))+'</dd><dt>Refuses</dt><dd>'+esc(s10marks(r.refuses))+'</dd><dt>Stands</dt><dd>'+esc(S10.homes[r.home])+'</dd></dl>'+
    (r.pedia ? '<details><summary>Civilopedia</summary><div class="pedia">'+r.pedia+'</div></details>' : '')+'</div>';
}
function tiles10(){
  if (!S10 || (RF && RF !== 10)) return '';
  var own = S10.rows.filter(function(r){ return r.own; });
  return '<div class="sec"><h2>Round 10: complementary improvements</h2><p class="lead">'+plural(own.length,'new improvement')+' that stand beside a tile\'s main improvement instead of replacing it. The Strata tab lists them with the '+S10.counts.live+' existing improvements the round re-tags, and explains who shares a tile with whom.</p><div class="minis">'+own.map(s10mini).join('')+'</div></div>';
}
/* the round's part of the Overview */
function overview10(C){
  if (!S10) return '';
  var cards = [
    ['strata',null,'Several improvements per tile', plural(S10.counts.comp,'complementary improvement'), 'One main improvement and up to two beside it, ruled by land-use marks; the full table, the pictures from the game and the measured results.', 10],
    ['strata',null,'Solar against wind', S10.solar.ladder.filter(function(x){ return x.rung; }).length+' solar rungs', 'Panels that cover the ground and refuse farms, against turbines that stand in a field: up to about three times the energy.', 10],
    ['tiles',null,'New tile improvements', plural(S10.counts.own,'improvement'), 'Bee yards, terraces, qanats, hedgerows, inns, pumpjacks, rectennas, offshore wind, floating solar, depots in orbit and more.', 10],
    ['guide',null,'Guide pages and hints', inRound(D.pages, 10).length+' pages, '+inRound(D.hints, 10).length+' hints', 'Civilopedia pages on sharing a tile, who shares with whom, energy, and the works of field, road, water and space.', 10]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 10: Strata</h2><p class="lead">The tenth round lets a tile carry several improvements: one main improvement and up to two complementary ones, with land-use rules for who may share, a new solar ladder, and a new game engine. Every entry it added carries a Round 10 label; the ninth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* the round's pictures in the Artwork view */
function art10(){
  if (!S10 || (RF && RF !== 10)) return '';
  var bt = []; S10.rows.forEach(function(r){ if (r.bt && bt.indexOf(r.bt) < 0) bt.push(r.bt); });
  return '<div class="sec"><h2>Round 10 in the game</h2><p class="muted">Pictures of stacked tiles taken by the test bench in the game; the Strata tab shows them with captions.</p><div class="gal">'+S10.shots.map(function(s){ return '<figure>'+spr('g:'+s.id, s.cap, s.cap)+'<figcaption>'+esc(s.cap)+'</figcaption></figure>'; }).join('')+'</div></div>'+
    '<div class="sec"><h2>Buttons of round 10</h2><p class="muted">No button was painted for this round yet. These are the '+bt.length+' existing buttons of the game that its '+S10.rows.length+' complementary improvements show.</p><div class="flags">'+S10.rows.filter(function(r, i){ return r.bt && S10.rows.findIndex(function(o){ return o.bt === r.bt; }) === i; }).map(function(r){ return '<figure>'+s10ic(r, 64)+'<figcaption>'+esc(r.n)+'</figcaption></figure>'; }).join('')+'</div></div>';
}
/* ---------- end of round 10 ---------- */

/* ---------- epics (round 5) ---------- */
/* World races and sagas, read by the builder from the installed triggers and events of batches SR, SA and SB (D.epics). A
   goal is the quest line exactly as the game's quest log shows it; "What the game checks" is worded by the builder from the
   trigger's own conditions, and every reward from the event that applies it. */
function epicPic(a, cap){ return a ? pic('e', a, cap, 'Picture: '+cap, 256, 256) : ''; }
function tlink(id){ return '<button type="button" class="linkbtn" data-scroll="t-'+id+'">'+esc(BIX[id].n)+'</button>'; }
/* a trophy, relic or crown: its icon, its name (a jump to its card), what it does in the game's words */
function treasure(id){
  var b = BIX[id], k = KIND5[b.grant.how];
  return '<div class="treasure" id="t-'+id+'">'+icon(b.ic,56)+'<div class="treasure-b"><div><span class="tag tag-'+k[1]+'">'+k[0]+'</span>'+blink(id)+era(b.era)+'</div>'+
    (b.notes.length ? '<small class="muted">'+esc(b.notes.join('. '))+'.</small>' : '')+gameBlock(b)+'</div></div>';
}
function epicChoices(list){
  return '<ol class="choices">'+list.map(function(c){
    var fx = li(c.eff)+(c.grant || []).map(function(id){ return '<li>The city receives '+tlink(id)+(c.via ? '; the game reports: “'+c.via+'”' : '')+'</li>'; }).join('');
    return '<li><b>'+c.t+'</b><ul>'+(fx || '<li>No effect</li>')+'</ul></li>';
  }).join('')+'</ol>';
}
function raceCard(r){
  var t = tagless(r.title).trim();
  var kv = '<dt>Joins</dt><dd><ul>'+li(['You know '+r.tech].concat(r.join))+'</ul></dd>'+
    '<dt>Won</dt><dd>by the first civilization in the race to reach the goal'+(r.wtech.length ? '; the goal also needs '+esc(listAnd(r.wtech)) : '')+'</dd>'+
    '<dt>The city</dt><dd>'+(r.city === 'nearest' ? 'A reward for a city goes to the winner\'s city nearest to the plot where the goal was met' : 'A reward for a city goes to the city that met the goal')+'</dd>';
  return '<article class="card" id="ep-'+r.id+'"><div class="ev'+(r.art ? '' : ' noimg')+'">'+epicPic(r.art, t+': the race begins')+
    '<div class="ev-body"><h3>'+r.title+'</h3><div class="meta"><span class="tag tag-WW">World race</span>'+newtag(r)+era(r.era)+'<span>joins with '+esc(r.tech)+'</span>'+(r.won !== r.era ? '<span>won from the '+D.eras[r.won]+' era</span>' : '')+'</div>'+
    '<dl class="kv">'+kv+'</dl></div></div>'+
    '<div class="goal"><span class="label">Goal, as the quest log states it</span><p>'+r.goal+'</p></div>'+
    '<details><summary>What the game checks</summary><ul class="eff">'+li(r.cond)+'</ul>'+(r.units.length ? '<p class="muted" style="font-size:.86rem;margin-top:6px">Units that count: '+esc(r.units.join(', '))+'.</p>' : '')+'</details>'+
    '<span class="src">The winner chooses</span>'+epicChoices(r.choices)+treasure(r.trophy)+
    '<details><summary>The story, the news and the losers</summary><div class="story">'+
    '<span class="src">When a civilization joins</span><p class="quote">'+r.story+'</p><p class="muted">Its only button: “'+r.open+'”</p>'+
    '<div class="ev'+(r.artDone ? '' : ' noimg')+'">'+epicPic(r.artDone, t+': the race is won')+'<div class="ev-body"><span class="src">When the race is won</span><p class="quote">'+r.doneText+'</p></div></div>'+
    '<p><b>World news:</b> '+r.news+'</p><p><b>Every other civilization in the race is told:</b> '+r.fail+'</p></div></details></article>';
}
function sagaBlock(s){
  var n = s.chapters.length, last = s.chapters[n-1];
  var chapters = s.chapters.map(function(c){
    var cap = s.name+', chapter '+c.k+': '+tagless(c.title).trim();
    var head = '<div class="chapter-h'+(c.art ? '' : ' noimg')+'">'+epicPic(c.art, cap)+'<div><span class="label">Chapter '+c.k+' of '+n+'</span><h4>'+c.title+'</h4>'+
      '<div class="meta">'+era(c.era)+'<span>'+esc(listAnd(c.techs))+'</span><span>'+(c.city ? 'a goal for one city' : 'a goal for the whole empire')+'</span></div></div></div>';
    var after = (c.city ? 'A reward for a city goes to the city that met the goal'+(c.opens ? ', and the next chapter is bound to it' : '')+'.' : 'No city is picked: the rewards act on your whole civilization.')+
      (c.opens ? ' Every choice opens chapter '+(c.k+1)+', '+c.opens+'.' : ' Every choice brings the crown.');
    return '<li class="chapter" id="ep-'+c.id+'">'+head+
      '<div class="goal"><span class="label">Goal, as the quest log states it</span><p>'+c.goal+'</p></div>'+
      epicChoices(c.choices)+'<p class="muted" style="font-size:.88rem">'+after+'</p>'+
      '<details><summary>Story and conditions</summary><div class="story"><p class="quote">'+c.text+'</p>'+(c.news ? '<p><b>World news:</b> '+c.news+'</p>' : '')+
      '<span class="src">What the game checks</span><ul class="eff">'+li(c.cond)+'</ul>'+
      (c.canFail ? '<p class="muted">The quest of this chapter is bound to the city that finished chapter '+(c.k-1)+'. If that city is lost before this chapter is done, the saga ends: “'+c.fail+'”</p>' : '')+'</div></details></li>';
  }).join('');
  var all = s.relics.concat([s.crown]);
  return '<article class="card" id="ep-'+s.id+'"><div class="ev'+(s.art ? '' : ' noimg')+'">'+epicPic(s.art, s.name+': the saga begins')+'<div class="ev-body"><h3>'+esc(s.name)+'</h3>'+
    '<div class="meta"><span class="tag tag-NW">Saga</span>'+newtag(s)+era(s.era)+'<span>opens with '+esc(s.tech)+'</span></div>'+
    '<p class="muted" style="font-size:.9rem">'+n+' chapters, from the '+D.eras[s.chapters[0].era]+' to the '+D.eras[last.era]+' era. '+(s.relics.length ? 'Relics: '+listAnd(s.relics.map(tlink))+'. ' : '')+'Crown: '+tlink(s.crown)+'.</p>'+
    '<details><summary>How the saga begins</summary><p class="quote">'+s.story+'</p></details></div></div>'+
    '<ol class="chapters">'+chapters+'</ol>'+
    '<span class="src">Its '+(s.relics.length ? 'relics and its ' : '')+'crown</span><div class="treasures">'+all.map(treasure).join('')+'</div></article>';
}
function epicsView(){
  var E = D.epics;
  if (!E) return '';
  if (RF && RF !== 5) return '<div class="empty"><p>World races and sagas are new in round 5.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var nch = sum(E.sagas, function(s){ return s.chapters.length; });
  var space = E.races.filter(function(r){ return r.join.length; }).length;
  var idx = '<div class="controls"><div class="row"><span class="label">Races</span>'+E.races.map(function(r){ return '<button type="button" class="chip" data-scroll="ep-'+r.id+'">'+esc(tagless(r.title).trim())+'</button>'; }).join('')+'</div>'+
    '<div class="row"><span class="label">Sagas</span>'+E.sagas.map(function(s){ return '<button type="button" class="chip" data-scroll="ep-'+s.id+'">'+esc(s.name)+'</button>'; }).join('')+'</div></div>';
  var guideLink = E.guide && PGX[E.guide] ? ' The Civilopedia pages that come with the round tell the same in the game: start with '+ilink(E.guide, PGX[E.guide].t)+'.' : '';
  return '<p class="lead">Round 5 adds quests that run through history: '+plural(E.races.length,'world race')+' and '+plural(E.sagas.length,'saga')+' of '+nch+' chapters in all. Each goal below is the quest line exactly as the game\'s quest log, the Turn Log, shows it; under <i>What the game checks</i> are the conditions the game really tests, read from the files.'+guideLink+'</p>'+idx+
    '<div class="sec" id="ep-races"><h2>World races</h2><p class="lead">A race opens for each civilization on its own, when it knows the technology named on the card'+(space ? ' (the '+plural(space,'race')+' of the Sol age also need a colony in space, so they open only on maps with space)' : '')+': its story is told and the goal goes into its quest log. The first civilization in the race to reach the goal chooses one of three rewards. One of them is the trophy, which no other choice and no city can create, so no more than one of each can exist. The race then closes for everybody, and every other civilization in it is told it has lost. No race has a time limit.</p>'+
    '<div class="grid wide">'+E.races.map(raceCard).join('')+'</div></div>'+
    '<div class="sec" id="ep-sagas"><h2>Sagas</h2><p class="lead">Each civilization runs each saga once, from the moment it knows the saga\'s first technology. A chapter is a quest with a goal; as soon as the goal is met, the civilization chooses one of three rewards, and the next chapter\'s quest appears at once, often waiting for a technology of a later age. Some chapters offer a relic among their rewards; every choice of the last chapter brings the saga\'s crown. Relics change hands with their city; a crown never does and is lost with it. A chapter whose goal is met in one city binds the next chapter to that city: if the city is lost first, the saga ends there.</p>'+
    '<div class="rows">'+E.sagas.map(sagaBlock).join('')+'</div></div>';
}

/* ---------- units ---------- */
/* Round 4: what a touring troupe's Perform action does, read by the builder from the unit's two outcomes in the game files:
   the outcomes' own amounts (culture at home, gold on tour) and their embedded Python (everything else). */
function performBlock(u){
  var m = u.mission, h = m.home, t = m.tour;
  function lasting(x){ return plural(x.turns,'turn')+' at Normal speed (scaled by game speed, at least '+x.min+')'; }
  function pl(s){ return /[^aeiou]y$/.test(s) ? s.slice(0, -1)+'ies' : s+'s'; }
  var lines = [];
  lines.push('Its action, '+esc(m.n)+', stages a show in the city the troupe stands in'+(m.terr.length ? ', on one of these terrains: '+esc(listAnd(m.terr)) : '')+'.');
  lines.push('<b>'+esc(h.n)+'</b>, in one of your own cities: '+signed(h.amount)+' culture at once and '+signed(m.temp)+' happiness for '+lasting(h)+'. '+
    (h.spec ? 'The players then stay on as a free resident '+esc(h.spec)+', unless '+h.cap+' troupes already live in the city (resident '+esc(listAnd(h.counted.map(pl)))+' count together).' : 'The players then move on and leave no resident.'));
  lines.push('<b>'+esc(t.n)+'</b>, in a city of another civilization you are not at war with (never a barbarian city): '+signed(t.amount)+' gold in ticket money for you; the host city gains '+fmt(t.host)+' culture for its owner and '+signed(m.temp)+' happiness for '+lasting(t)+
    '; and its ruler thinks better of you: '+signed(t.att)+' attitude, as long as that ruler\'s extra goodwill towards you is below '+signed(t.attcap)+'.');
  lines.push('Not possible in a city in disorder or under occupation, or in one already enjoying temporary happiness from any source, so a city hosts one show at a time.');
  lines.push('The unit is used up.');
  lines.push('Culture at home and ticket money on tour are the outcomes\' own amounts in the files, scaled by game speed; the festival, the resident, the host\'s culture and the goodwill come from the Python in the outcomes. Afterwards the game reports “'+h.msg+'” or “'+t.msg+'”. Its button says: '+m.help);
  if (m.auto) lines.push('A second button, '+esc(m.auto.n)+', sends the troupe on tour by itself (added with the rebuilt game engine): '+m.auto.help);
  return '<span class="src">Its mission, from the game files</span><ul class="eff">'+lines.map(function(x){ return '<li>'+x+'</li>'; }).join('')+'</ul>';
}
/* What a seed ship or a liner does when it acts, read by the builder from the unit's entry in the game files. */
function missionBlock(u){
  var m = u.mission; if (!m) return '';
  if (m.kind === 'perform') return performBlock(u);
  if (m.kind === 'depart'){   /* round 6: a worldship's Depart action, read from its outcome and the Python in it */
    var dl = [];
    dl.push('Its action, '+esc(m.n)+', is possible only in one of your own cities that has the '+blink(D.atlas ? D.atlas.outbound.yard : '')+', is not in disorder or occupied, and keeps at least '+fmt(m.stay)+' citizens after '+fmt(m.pop)+' have left.');
    dl.push(fmt(m.pop)+' citizens leave for '+esc(m.star)+', '+esc(m.ly)+' light-years away, for good; the voyage takes about '+fmt(m.years)+' years. The city\'s food store is cut to half of what it needs to grow.');
    dl.push('The city gains '+blink(m.hall)+', '+fmt(m.culture)+' culture at once (scaled by game speed) and '+signed(m.temp)+' happiness for '+plural(m.feast[0],'turn')+' at Normal speed (scaled by game speed, at least '+m.feast[1]+').');
    dl.push('Every other civilization is told: “'+m.news+'” You are told: “'+m.msg+'”');
    dl.push('The ship is used up, and no ship of this name can ever be built again in this game.');
    dl.push('In the game the action is described as: '+esc(m.display)+'. Its button says: '+m.help);
    return '<span class="src">Its mission, from the game files</span><ul class="eff">'+dl.map(function(x){ return '<li>'+x+'</li>'; }).join('')+'</ul>';
  }
  var places = m.terr.map(function(t){ return esc(t.n)+(t.tech ? ' (only once '+esc(t.tech)+' is known)' : ''); }).join(', ');
  var lines = [];
  if (m.kind === 'found'){
    lines.push('Its action, '+esc(m.n)+', founds a city on the tile the unit stands on, wherever you could found a city on one of these terrains: '+places+'.');
    lines.push('The new city starts with '+plural(m.pop,'citizen')+'; a city that would start larger keeps its size.');
    lines.push('The city also gets these '+m.free.length+' buildings, unless it already has them: '+m.free.map(blink).join(', ')+'.');
  } else {
    lines.push('Its action, '+esc(m.n)+', adds '+plural(m.pop,'citizen')+' to the city the unit stands in. It must be one of your own cities, on one of these terrains: '+places+'.');
    lines.push('Not possible while that city is in disorder or occupied.');
    if (m.fed) lines.push('Not possible if the city could not feed the newcomers: its food income must cover what it would eat with them.');
  }
  if (m.never.length) lines.push('The unit can never enter '+esc(listAnd(m.never))+'.');
  if (m.nothere && m.nothere.length) lines.push('It can cross '+esc(listAnd(m.nothere))+' but cannot found a city there.');
  if (m.tech) lines.push('The action itself also needs '+esc(m.tech)+'.');
  lines.push('The unit is used up.');
  lines.push('In the game the action is described as: '+esc(m.display)+(m.help ? '. Its button says: '+m.help : '.'));
  return '<span class="src">Its mission, from the game files</span><ul class="eff">'+lines.map(function(x){ return '<li>'+x+'</li>'; }).join('')+'</ul>';
}
function units(){
  var list = R(D.units);
  if (!list.length) return noneR('The units');
  var cards = list.map(function(u){
    var stats = u.stats.map(function(s){ return '<div><b>'+esc(s[1])+'</b><span>'+esc(s[0])+'</span></div>'; }).join('');
    var kv = '<dt>Technology</dt><dd>'+esc(u.tech)+'</dd><dt>Where</dt><dd>'+esc(u.where.join(', '))+'</dd>'+
      (u.built.length ? '<dt>Built in</dt><dd>A city with '+esc(u.built.join('; '))+'</dd>' : '<dt>Built in</dt><dd>Any city on those bodies</dd>')+
      (u.res.length ? '<dt>Resources</dt><dd>'+esc(u.res.join('; '))+'</dd>' : '')+
      (u.food ? '<dt>While building</dt><dd>The city\'s food surplus is added to its production, and the city does not grow</dd>' : '')+
      (u.max ? '<dt>Limit</dt><dd>'+u.max+' per civilization</dd>' : '')+
      (u.gmax ? '<dt>Limit</dt><dd>'+(u.gmax === 1 ? 'one' : u.gmax)+' in the whole world, ever: the game counts every one built, so a ship that is lost or has departed cannot be built again</dd>' : '')+
      (u.from && u.from.length ? '<dt>Upgrades from</dt><dd>'+esc(u.from.join(', '))+'</dd>' : '')+
      (u.up.length ? '<dt>Upgrades to</dt><dd>'+esc(u.up.join(', '))+'</dd>' : '')+
      (u.obs ? '<dt>Obsolete</dt><dd>with '+esc(u.obs)+'</dd>' : '')+
      (!u.game && u.flags.length ? '<dt>Abilities</dt><dd>'+esc(u.flags.join(', '))+'</dd>' : '');
    var text = u.game ? '<span class="src">In the game</span>'+u.game : (u.help ? '<div class="pedia" style="margin:0;color:inherit">'+u.help+'</div>' : '');
    return '<article class="card" id="u-'+u.id+'"><div class="card-h">'+icon(u.ic,56)+'<div class="card-t"><h3>'+esc(u.n)+'</h3><div class="meta"><span class="tag tag-B">'+esc(u.kind)+' unit</span>'+newtag(u)+era(u.era)+'</div></div></div>'+
      '<div class="stats">'+stats+'</div>'+missionBlock(u)+(u.lines ? '<ul class="eff">'+li(u.lines)+'</ul>' : '')+text+'<dl class="kv">'+kv+'</dl>'+
      '<details><summary>Background</summary><div class="pedia">'+u.pedia+'</div></details></article>';
  }).join('');
  var n1 = inRound(D.units, 1).length, n2 = inRound(D.units, 2).length, u3 = inRound(D.units, 3), u4 = inRound(D.units, 4);
  var seeds = u3.filter(function(u){ return u.mission && u.mission.kind === 'found'; }).length, liners = u3.filter(function(u){ return u.mission && u.mission.kind === 'join'; }).length;
  function on(r){ return !RF || RF === r; }
  return '<p class="lead">'+(RF ? '' : 'The first '+n1+' units are built in space cities. ')+
    (on(2) ? 'The '+n2+' units of round 2 fill gaps in the upgrade lines of the Earth eras. ' : '')+
    (on(3) && u3.length ? 'Round 3 adds '+plural(seeds,'seed ship')+', which found a city in open space with citizens and buildings already in place, and '+plural(liners,'liner')+', which carry citizens to an orbital city. ' : '')+
    (on(4) && u4.length ? 'Round 4 adds '+plural(u4.length,'touring troupe')+eraSpan(u4)+' with a new action, Perform: a show at home or in a neighbour\'s city. ' : '')+
    (on(6) && inRound(D.units, 6).length ? 'Round 6 adds '+plural(inRound(D.units, 6).length,'worldship')+eraSpan(inRound(D.units, 6))+', each bound for a real nearby star and each one of a kind in the world, with a one-way action, Depart. ' : '')+
    (on(8) && inRound(D.units, 8).length ? 'Round 8 adds '+plural(inRound(D.units, 8).length,'unit')+': units for every age, the Fleet of Sol, missionaries and executives, seedships, the culture units of the native cultures, and sixteen animals with their subdued forms. ' : '')+
    'The icons are new; the 3D models are reused from units that already ship with the game and the mod.</p><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr))">'+cards+'</div>'+units8();
}

/* ---------- leaders and civilizations ---------- */
function leaderCard(l){
  var img = l.pt ? pic('p', l.pt, l.n, 'Portrait of '+l.n, 352, 452) : '';
  var tr = l.traits.map(function(t){
    return '<details><summary>'+esc(t.n)+(t.neg ? ' <span class="tag tag-B">negative trait</span>' : '')+'</summary>'+
      (t.pedia.length ? '<p>'+t.pedia.join(' ')+'</p>' : '')+(t.game ? '<span class="src">In the game</span>'+t.game : '')+'</details>';
  }).join('');
  var civ = l.civn ? (l.newciv ? '<button type="button" class="linkbtn" data-scroll="cv-'+l.civ+'">'+esc(l.civn)+'</button> (new)' : esc(l.civn)+' (already in the mod)') : 'none';
  return '<article class="card" id="l-'+l.id+'"><div class="leader'+(l.pt?'':' noimg')+'">'+img+'<div class="ev-body"><h3>'+esc(l.n)+'</h3>'+
    '<div class="meta">'+(l.newciv ? '<span class="tag tag-NW">Leads a new civilization</span>' : '<span class="tag tag-WW">Joins an existing civilization</span>')+'</div>'+
    '<dl class="kv"><dt>Civilization</dt><dd>'+civ+'</dd><dt>Favourite civic</dt><dd>'+esc(l.civic || 'none')+'</dd><dt>Favourite religion</dt><dd>'+esc(l.rel || 'none')+'</dd></dl>'+
    '<span class="label">Traits</span><div class="traits">'+tr+'</div></div></div>'+
    '<details><summary>Biography</summary><div class="pedia">'+l.pedia+'</div></details></article>';
}
function geoText(g){ return Math.abs(g[0]).toFixed(2)+'° '+(g[0] < 0 ? 'S' : 'N')+', '+Math.abs(g[1]).toFixed(2)+'° '+(g[1] < 0 ? 'W' : 'E'); }
function civCard(c){
  var flagBox = '<div class="flag" style="background:'+esc(c.c1||'var(--line)')+';border-color:'+esc(c.c2||'var(--line)')+'" role="img" aria-label="Flag of '+esc(c.n)+(c.fl?': white emblem':'')+' on its colours">'+(c.fl ? pic('f', c.fl, c.n, 'Emblem of '+c.n, 128, 128) : '')+'</div>';
  var lead = c.leaders.map(function(id){ var l = LIX[id]; return l ? '<button type="button" class="linkbtn" data-scroll="l-'+id+'">'+esc(l.n)+'</button>' : esc(id); }).join(', ');
  var sample = c.cities.slice(0, 10);
  var kv = '<dt>Leader</dt><dd>'+lead+'</dd>'+
    '<dt>Colours</dt><dd>'+(c.c1 ? '<span class="swatch" style="background:'+esc(c.c1)+'"></span>primary '+esc(c.c1)+' · <span class="swatch" style="background:'+esc(c.c2)+'"></span>secondary '+esc(c.c2) : 'not set')+'</dd>'+
    '<dt>Starts with</dt><dd>'+esc(c.free.join(', '))+'</dd>'+
    (c.r === 6 ? '<dt>Unique</dt><dd>No unique unit or building, and no starting technologies of its own in its entry</dd>' : '')+
    (c.geo ? '<dt>Culture link</dt><dd>Placed by Culturally Linked Starts as if it stood at '+geoText(c.geo)+'</dd>' : '')+
    '<dt>Cities</dt><dd class="cities">'+esc(sample.join(', '))+(c.cities.length > sample.length ? ' and '+(c.cities.length-sample.length)+' more' : '')+'</dd>';
  return '<article class="card" id="cv-'+c.id+'"><div class="card-h">'+flagBox+'<div class="card-t"><h3>'+esc(c.n)+'</h3><div class="meta">'+icon(c.ic,28)+'<span>'+esc(c.short)+' · '+esc(c.adj)+'</span></div></div></div>'+
    '<dl class="kv">'+kv+'</dl>'+(c.game ? '<span class="src">In the game</span>'+c.game : '')+
    '<details><summary>History and all '+c.cities.length+' city names</summary><div class="pedia">'+c.pedia+'<p><b>City names, in the order the game uses them:</b> '+esc(c.cities.join(', '))+'</p></div></details></article>';
}
function leadersView(){
  if (!R(D.leaders).length) return noneR('The leaders and civilizations');
  var mine = D.leaders.filter(function(l){ return l.newciv; }), joins = D.leaders.filter(function(l){ return !l.newciv; });
  var mrows = D.merges.map(function(m){ return '<tr><td>'+esc(m.n)+'</td><td class="wrap-cell">'+m.leaders.map(function(id){ return LIX[id] ? '<button type="button" class="linkbtn" data-scroll="l-'+id+'">'+esc(LIX[id].n)+'</button>' : esc(id); }).join(', ')+'</td></tr>'; }).join('');
  var pmiss = D.leaders.filter(function(l){ return !l.pt; }).length, fmiss = D.civs.filter(function(c){ return !c.fl; }).length;
  return '<p class="lead">'+plural(D.leaders.length,'new leader')+': '+mine.length+' lead the '+plural(D.civs.length,'new civilization')+', and '+joins.length+' join civilizations that are already in the mod, next to their old leaders. Each leader has two positive traits and one negative trait; open a trait to see what it does in the game.'+
    ((pmiss || fmiss) ? ' Pictures still being painted are left out: '+(pmiss ? plural(pmiss,'portrait') : '')+(pmiss && fmiss ? ' and ' : '')+(fmiss ? plural(fmiss,'flag') : '')+'.' : '')+'</p>'+
    '<div class="sec"><h2>New civilizations</h2><div class="grid wide">'+D.civs.map(civCard).join('')+'</div></div>'+
    '<div class="sec"><h2>Leaders of the new civilizations</h2><div class="grid wide">'+mine.map(leaderCard).join('')+'</div></div>'+
    '<div class="sec"><h2>Leaders who join existing civilizations</h2><p class="lead">These civilizations keep their name, colours, cities and old leaders; the new leader is added to the list you choose from.</p>'+
    '<div class="tablebox"><table><thead><tr><th>Civilization</th><th style="text-align:left">New leader</th></tr></thead><tbody>'+mrows+'</tbody></table></div>'+
    '<div class="grid wide">'+joins.map(leaderCard).join('')+'</div></div>';
}

/* ---------- projects and people ---------- */
var SCOPE = {world:['World project','WW','Only one civilization in the world can complete it.'], team:['Team project','NW','Every team can complete it once.'], any:['Project','B','']};
function projectCard(p){
  var s = SCOPE[p.scope] || SCOPE.any;
  var kv = '<dt>Built on</dt><dd>'+esc(p.where.join(', ') || 'anywhere')+'</dd><dt>Who</dt><dd>'+s[2]+'</dd>'+(p.notes.length ? '<dt>Notes</dt><dd><ul>'+li(p.notes)+'</ul></dd>' : '')+
    (p.game && p.eff.length ? '<dt>From the files</dt><dd><ul>'+li(p.eff)+'</ul></dd>' : '');
  var sp = p.sp && PICS['p:'+p.sp] ? '<figure class="splash">'+spr('p:'+p.sp, p.n, 'Painting shown when '+p.n+' is completed')+'<figcaption>Painting shown when the project is completed</figcaption></figure>' : '';
  var body = p.game ? '<span class="src">In the game</span>'+p.game : '<span class="src">From the game files</span><ul class="eff">'+li(p.eff)+'</ul>';
  return '<article class="card" id="p-'+p.id+'"><div class="card-h">'+icon(p.ic,56)+'<div class="card-t"><h3>'+esc(p.n)+'</h3><div class="meta"><span class="tag tag-'+s[1]+'">'+s[0]+'</span>'+newtag(p)+era(p.era)+'<span>'+esc(p.tech)+'</span></div></div>'+
    '<div class="cost"><b>'+fmt(p.cost)+'</b><span>cost</span></div></div>'+(p.strat ? '<p class="strat">'+p.strat+'</p>' : '')+
    (p.pre ? '<p class="grant">Needs '+listAnd(p.pre.map(function(x){ return (x.k > 1 ? x.k+' × ' : '')+plink(x.id); }))+' completed first.</p>' : '')+body+
    '<details><summary>Painting and history</summary><dl class="kv">'+kv+'</dl>'+sp+'<div class="pedia">'+p.pedia+'</div></details></article>';
}
function projectsView(){
  var pj = R(D.projects), names = 0, names3 = 0, names4 = 0, names5 = 0;
  /* a name carries the round that added it: round 2 the first lists, round 3 the pioneers of spaceflight, round 4 the
     performers, showmen, accidental discoverers and builders of follies, round 5 the explorers, scholars, travellers,
     mapmakers, aviators and healers of the races and sagas */
  var groups = D.people.map(function(g){
    var ns = RF ? g.names.filter(function(x){ return x.r === RF; }) : g.names;
    if (!ns.length) return '';
    names += ns.length; names3 += ns.filter(function(x){ return x.r === 3; }).length; names4 += ns.filter(function(x){ return x.r === 4; }).length; names5 += ns.filter(function(x){ return x.r === 5; }).length;
    return '<section class="pgroup"><h3>'+esc(g.t)+'<span>'+plural(ns.length,'name')+'</span></h3><ul>'+ns.map(function(x){
      return '<li><b>'+esc(x.n)+'</b>'+(x.y ? ' <small>'+esc(x.y)+'</small>' : '')+(x.r > 2 && !RF ? ' <span class="tag tag-new">Round '+x.r+'</span>' : '')+(x.w ? '<br><span class="muted">'+esc(x.w)+'</span>' : '')+'</li>'; }).join('')+'</ul></section>';
  }).join('');
  if (!pj.length && !names) return noneR('The projects and the great-people names');
  return (pj.length ? '<p class="lead">Projects are built once, like wonders, but they belong to a civilization or a team rather than to a city. A world project can be finished by only one civilization; a team project by every team once.</p>'+
    '<div class="sec"><h2>Projects</h2><div class="grid">'+pj.map(projectCard).join('')+'</div></div>' : '')+
    (names ? '<div class="sec"><h2>Great people</h2><p class="lead">'+names+' new names are added to the lists the game draws from when a great person is born. They join the names that were already there; years and a short description come from the authors\' list.'+
    (names3 ? ' The '+plural(names3,'name')+' of round 3 are pioneers of spaceflight and space settlement.' : '')+
    (names4 ? ' The '+plural(names4,'name')+' of round 4 are performers, showmen, accidental discoverers and builders of follies.' : '')+
    (names5 ? ' The '+plural(names5,'name')+' of round 5 are explorers, scholars, travellers, mapmakers, aviators and healers.' : '')+'</p><div class="people">'+groups+'</div></div>' : '');
}

/* ---------- Sol map ---------- */
var PAL = [
  [' ','#1b4f8c','Ocean'],['#','#5b9b49','Land'],['r','#4fae86','Land beside a river'],['h','#8d9150','Hills'],['^','#b9b4a8','Peak'],['L','#4d8fe0','Lake'],
  ['o','#6d60b8','Orbit ring'],[',','#1b2346','Cislunar space'],['.','#131730','Inner system'],[':','#0d1020','Outer system'],[';','#090a12','Beyond Neptune'],['%','#2b3558','Oort cloud'],
  ['*','#ffcb33','Sun'],['m','#a49c94','Mercury'],['V','#e2b265','Venus'],['M','#c9ccd2','Moon'],['R','#c5563b','Mars'],['I','#f2f6fa','Martian polar ice'],
  ['J','#d9a066','Jupiter'],['S','#e3cf8f','Saturn'],['U','#8fd6d9','Uranus'],['N','#4072e2','Neptune'],
  ['i','#e6d94a','Io'],['e','#d9cfc0','Europa'],['g','#a08f7a','Ganymede'],['c','#70675d','Callisto'],['T','#d98e2b','Titan'],['~','#5b3e1f','Methane sea'],['n','#eff6ff','Enceladus'],['u','#7b808a','Umbriel'],['t','#d9b8c4','Triton'],
  ['a','#77726c','Asteroids'],['A','#9b9081','Asteroid surface'],['K','#8fb0c0','Kuiper belt object'],['=','#b8a98a','Planetary ring'],['@','#d0d0d0','Small moon'],['x','#8c9099','Crater'],['X','#8c9099',null],['s','#b46c6c','Sednoid'],['$','#ffffff','Capital']
];
function drawMap(){
  var cv = document.getElementById('solmap'); if (!cv || cv.dataset.done) return; cv.dataset.done = '1';
  var rows = D.map, n = rows.length, c = 5; cv.width = n*c; cv.height = n*c;
  var g = cv.getContext('2d'), col = {}, sum = {};
  PAL.forEach(function(p){ col[p[0]] = p[1]; });
  for (var y=0; y<n; y++) for (var x=0; x<n; x++){
    var ch = rows[y].charAt(x);
    if (ch === 'a' || ch === '@' || ch === 's'){ g.fillStyle = '#10142a'; g.fillRect(x*c,y*c,c,c); g.fillStyle = col[ch]; g.fillRect(x*c+1,y*c+1,c-2,c-2); }
    else { g.fillStyle = col[ch] || '#ff00ff'; g.fillRect(x*c,y*c,c,c); }
    var k = (ch==='h'||ch==='r'||ch==='^') ? '#' : ch;
    if (!sum[k]) sum[k] = [0,0,0]; sum[k][0] += x; sum[k][1] += y; sum[k][2]++;
  }
  var names = {'*':'Sun','m':'Mercury','V':'Venus','#':'Earth','M':'Moon','R':'Mars','J':'Jupiter','S':'Saturn','U':'Uranus','N':'Neptune','T':'Titan'};
  g.font = '600 13px "Instrument Sans","Segoe UI",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  Object.keys(names).forEach(function(k){ var s = sum[k]; if (!s) return; var px = (s[0]/s[2]+.5)*c, py = (s[1]/s[2]+.5)*c;
    g.lineWidth = 3.5; g.strokeStyle = 'rgba(5,7,12,.85)'; g.strokeText(names[k],px,py); g.fillStyle = '#ffffff'; g.fillText(names[k],px,py); });
}
function mapView(){
  if (RF) return noneR('The Sol map');
  var legend = PAL.filter(function(p){ return p[2]; }).map(function(p){ return '<span><i style="background:'+p[1]+'"></i>'+p[2]+'</span>'; }).join('');
  var sizes = [['Duel','88 × 88','7,744','1,508'],['Tiny','120 × 120','14,400','3,436'],['Small','136 × 136','18,496','4,716'],['Standard','152 × 152','23,104','6,172'],['Large','168 × 168','28,224','7,788'],['Huge','184 × 184','33,856','9,572'],['Giant','200 × 200','40,000','11,572'],['Gigantic','216 × 216','46,656','13,740']]
    .map(function(r){ return '<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+r[2]+'</td><td>'+r[3]+'</td></tr>'; }).join('');
  return '<p class="lead">The map script <code>PrivateMaps/C2C_Sol.py</code> was replaced by revision 2. The picture is a real map from the new script: Standard size, seed 1, generated inside the game\'s own Python 2.4 interpreter against a port of the game\'s map code. In the test run the game generated a Sol map itself and the AI played several turns on it.</p>'+
    (D.mapv3 ? '<p class="lead">Round 6 installs revision 3. It adds two guarded calls that let the natural wonders of the Earth be placed after the script\'s climate fix, so that each water wonder lands on water of a zone it lists. In an offline test over '+D.mapv3.jobs+' maps of every size and option, revision 3 generated terrain identical to revision 2, so the picture still shows what the script makes, without the natural wonders.</p>' : '')+
    '<div class="mapgrid"><div class="sec"><canvas id="solmap" role="img" aria-label="Generated Sol map: Earth in the centre inside an orbit ring, the Moon to the north-east, the Sun to the west, and one giant planet in each corner"></canvas><div class="legend">'+legend+'</div></div>'+
    '<div class="sec"><h3>Size by world size</h3><div class="tablebox"><table><thead><tr><th>World size</th><th>Grid</th><th>Plots</th><th>Earth disc</th></tr></thead><tbody>'+sizes+'</tbody></table></div>'+
    '<p class="muted" style="font-size:.88rem">Earth\'s disc has as many plots as a normal map of the same world size, within 2%. The whole map is 37 to 51% of the size the old script asked for.</p>'+
    '<h3>What revision 2 fixes</h3><ul class="plain">'+
    '<li>Map generation crashed at plot generation, because one fractal was never initialised.</li>'+
    '<li>Uranus and Neptune had no plots at any size, and Saturn was cut off by the map edge. Each giant now sits whole in its own corner.</li>'+
    '<li>Rivers and lakes appeared in space. Rivers are now kept on Earth, and lakes are made on Earth only.</li>'+
    '<li>Mars had no polar ice. It now has a cap at each pole.</li>'+
    '<li>Moons were single random plots and were often missing. Each moon is now its own small disc beside its planet.</li>'+
    '<li>Placing starting positions could loop forever. The script now makes one pass with a fallback.</li>'+
    '<li>Latitude was 0 on every plot, which broke resource placement by latitude.</li></ul>'+
    '<h3>New in space</h3><ul class="plain">'+
    '<li>An orbit ring between the ocean rim and cislunar space, impassable to ordinary units.</li>'+
    '<li>Titan is large enough for a city and has methane seas.</li>'+
    '<li>Asteroids, planetary rings around Saturn and Uranus, small moons, lunar craters, sednoids and the Oort cloud are placed as features.</li>'+
    '<li>A setup option, Earth size, trades room between Earth and the inner system.</li></ul></div></div>';
}

/* ---------- guide ---------- */
var PGROUP = [['PD','The Sol endgame guide'],['OG','Orbital megacities'],['QG','Curiosities'],['SG','Epics: world races and sagas'],['AG','Atlas: natural wonders, peoples, ages and the road outward'],['TY','Tapestry: the woven tech tree, its threads, civics, resources and stories'],['KY','Crescendo: the round, its threads, destinies and new areas'],['DA','The five destinies'],['BK','Firmament: orbital cities, charters and the resources of open space'],['GK','Strata: several improvements per tile'],['XX','Contents of the pack']];
var HINTS_OF = {1:'about the pack itself and the Sol endgame', 2:'of round 2 about how Caveman2Cosmos plays', 3:'of round 3 about orbital cities', 4:'of round 4 about the curiosities of history', 5:'of round 5 about the world races and sagas', 6:'of round 6 about the natural wonders, the peoples, the ages and the worldships', 7:'of round 7 about the new technologies, civics and resources', 8:'of round 8 about its threads, destinies and new areas', 9:'of round 9 about orbital cities, charters and the resources of open space', 10:'of round 10 about sharing a tile'};
function guide(){
  function tag(x){ return x.r > 1 && !RF ? ' <span class="tag tag-new">Round '+x.r+'</span>' : ''; }
  function pg(grp){ return R(D.pages).filter(function(p){ return p.grp===grp; }).map(function(p){ return '<details class="page" id="pg-'+p.id+'"><summary>'+esc(p.t)+tag(p)+'</summary><div class="pedia">'+p.h+'</div></details>'; }).join(''); }
  var hl = R(D.hints), hints = hl.map(function(h){ return '<li>'+h.t+tag(h)+'</li>'; }).join('');
  var parts = [1,2,3,4,5,6,7,8,9,10].filter(function(r){ return (!RF || RF === r) && inRound(D.hints, r).length; }).map(function(r){ return plural(inRound(D.hints, r).length,'hint')+' '+HINTS_OF[r]; });
  var hs = hl.length ? '<div class="sec"><h2>Loading-screen hints</h2><p class="muted">'+listAnd(parts)+'.</p><ol class="hints">'+hints+'</ol></div>' : '';
  var secs = PGROUP.map(function(g){ var h = pg(g[0]); return h ? '<div class="sec"><h2>'+(g[0]==='XX' && RF ? 'Contents of round '+RF : g[1])+'</h2><div class="pages">'+h+'</div></div>' : ''; }).join('');
  if (!secs && !hs) return noneR('The guide');
  var lead = RF ? 'Round '+RF+' added '+plural(R(D.pages).length,'Civilopedia page')+(RF === 3 ? ' that explain orbital megacities' : RF === 4 ? ' that introduce the curiosities' : RF === 5 ? ' that explain the world races and list every chapter of the sagas' : RF === 6 ? ' that list every natural wonder, landmark, story, spirit, people and worldship' : RF === 7 ? ' that walk through the woven tree thread by thread and list its civics, resources and stories' : RF === 8 ? ' that walk through its threads, destinies and new areas, and the destinies\' own pages' : RF === 9 ? ' that walk through the buildings of orbital cities, the charters and the resources of open space' : RF === 10 ? ' that explain how a tile is shared, who shares with whom, and the new improvements of field, road, water and space' : ' about its own contents')+', under Civilopedia, Concepts, and new loading-screen hints.'
    : 'These pages are in the game under Civilopedia, Concepts. Open one to read it as the game shows it.';
  return '<p class="lead">'+lead+'</p>'+secs+hs;
}

/* ---------- artwork ---------- */
function art(){
  function fig(src, name, sub){ return '<figure><img class="zoom" loading="lazy" src="'+src+'" data-cap="'+esc(name)+'" alt="'+esc(name)+'" width="720" height="480"><figcaption>'+esc(name)+(sub?'<small>'+sub+'</small>':'')+'</figcaption></figure>'; }
  function figp(kind, id, name, sub, w, h){ return '<figure>'+pic(kind, id, name, name, w, h)+'<figcaption>'+esc(name)+(sub?'<small>'+sub+'</small>':'')+'</figcaption></figure>'; }
  var own = R(D.buildings).filter(function(b){ return b.sp; });
  var a = own.map(function(b){ return figp('s', b.sp, b.n, CLS[b.cls]+' · '+D.eras[b.era], 720, 480); }).join('');
  /* round 6: the discovery paintings of the natural wonders and in-game screenshots of their models */
  var A6 = D.atlas && (!RF || RF === 6) ? D.atlas.nw : [];
  var nwp = A6.filter(function(x){ return x.paint; }).map(function(x){ return '<figure>'+spr('p:'+x.paint, x.n, 'Painting of '+x.n)+'<figcaption>'+esc(x.n)+'<small>'+(x.where === 'earth' ? 'Earth' : 'Solar System')+'</small></figcaption></figure>'; }).join('');
  var nwr = A6.filter(function(x){ return x.shot; }).map(function(x){ return '<figure>'+spr('g:'+x.shot, x.n+' in the game ('+shotWhen(x)+')', 'Screenshot of '+x.n+' in the game')+'<figcaption>'+esc(x.n)+'<small>'+esc(x.shotDay)+'</small></figcaption></figure>'; }).join('');
  var nwDays = []; A6.forEach(function(x){ if (nwDays.indexOf(x.shotDay) < 0) nwDays.push(x.shotDay); });
  var pj = R(D.projects).filter(function(p){ return p.sp; }).map(function(p){ return figp('s', p.sp, p.n, (SCOPE[p.scope]||SCOPE.any)[0]+' · '+D.eras[p.era], 720, 480); }).join('');
  var f = D.fb.map(function(x){ return figp('s', x.id, x.n, x.cls==='WW'?'World Wonder':'National Wonder', 720, 480); }).join('');
  var byArt = {}, order = [];
  R(D.events).forEach(function(x){ if (!x.art) return; if (!byArt[x.art]){ byArt[x.art] = []; order.push(x.art); } byArt[x.art].push(x.title); });
  var shared = order.some(function(k){ return byArt[k].length > 1; });
  /* round 5: the pictures of the world races (start and finish) and of the sagas (start and every chapter) */
  var epicN = 0;
  if (D.epics && (!RF || RF === 5)){
    var addArt = function(a, t){ if (!a) return; if (!byArt[a]){ byArt[a] = []; order.push(a); epicN++; } byArt[a].push(t); };
    D.epics.races.forEach(function(r){ var t = tagless(r.title).trim(); addArt(r.art, t+', the race begins'); addArt(r.artDone, t+', the race is won'); });
    D.epics.sagas.forEach(function(s){ addArt(s.art, s.name+', the saga begins'); s.chapters.forEach(function(c){ addArt(c.art, s.name+', chapter '+c.k+': '+tagless(c.title).trim()); }); });
  }
  /* the stories of the round-6 wonders show the centre of the wonder's painting: they are in the paintings above */
  var e = order.filter(function(k){ return !(PICS['e:'+k] && D.atlas && D.atlas.nw.some(function(x){ return 'hz_av_'+x.art.slice(6) === k; })); }).map(function(k){ var t = byArt[k]; return '<figure>'+pic('e', k, t.join(', '), t[0], 256, 256)+'<figcaption>'+esc(t[0])+(t.length>1?'<small>also used by '+esc(t.slice(1).join(', '))+'</small>':'')+'</figcaption></figure>'; }).join('');
  var pts = R(D.leaders).filter(function(l){ return l.pt; }).map(function(l){ return '<figure>'+pic('p', l.pt, l.n, 'Portrait of '+l.n, 352, 452)+'<figcaption>'+esc(l.n)+'<small>'+esc(l.civn||'')+'</small></figcaption></figure>'; }).join('');
  var fls = R(D.civs).filter(function(c){ return c.fl; }).map(function(c){ return '<figure><div class="flag" style="background:'+esc(c.c1)+';border-color:'+esc(c.c2)+'" role="img" aria-label="Flag of '+esc(c.n)+'">'+pic('f', c.fl, c.n, 'Emblem of '+c.n, 128, 128)+'</div><figcaption>'+esc(c.short)+'</figcaption></figure>'; }).join('');
  var rows = Math.max(1, Math.ceil(D.icons.n / D.icons.cols));
  var miss = [['icon','icons'],['splash','paintings'],['event','event pictures'],['portrait','portraits'],['flag','flags']].filter(function(k){ return D.art[k[0]].missing; }).map(function(k){ return D.art[k[0]].missing+' '+k[1]; });
  return '<p class="lead">All artwork was painted by a procedural painter written for this pack, one scene per picture. In the game the paintings are 720 × 480, the event pictures 256 × 256, the leader portraits 352 × 452, the flags 128 × 128 and the icons 64 × 64. Select a picture to enlarge it.'+(miss.length ? ' Still being painted, and left out below: '+miss.join(', ')+'.' : '')+'</p>'+
    (nwp ? '<div class="sec"><h2>Natural wonders</h2><p class="muted">'+plural(A6.filter(function(x){ return x.paint; }).length,'painting')+' of round 6, shown when a natural wonder is discovered. The square picture of each wonder\'s story is cut from the centre of its painting.</p><div class="gal">'+nwp+'</div></div>' : '')+
    (D.tapestry && (!RF || RF === 7) ? '<div class="sec"><h2>Map symbols</h2><p class="muted">The '+D.tapestry.res.length+' symbols of round 7\'s map resources, drawn into the game\'s font: the game shows them on the map and in its texts. Enlarged here from 20 × 20 pixels.</p><div class="flags">'+D.tapestry.res.map(function(x){ return '<figure>'+tpGlyph(x)+'<figcaption>'+esc(x.n)+'</figcaption></figure>'; }).join('')+'</div></div>' : '')+
    art10()+
    art9()+
    (D.crescendo && (!RF || RF === 8) ? '<div class="sec"><h2>Font signs of round 8</h2><p class="muted">The signs of the six religions, the eight corporations and Preparedness, drawn into the game\'s font. Enlarged here from 20 × 20 pixels.</p><div class="flags">'+D.crescendo.rels.concat(D.crescendo.corps, D.crescendo.props).filter(function(x){ return x.gl; }).map(function(x){ return '<figure>'+c8Glyph(x)+'<figcaption>'+esc(x.n)+'</figcaption></figure>'; }).join('')+'</div></div>' : '')+
    (nwr ? '<div class="sec"><h2>Natural wonder models</h2><p class="muted">Screenshots from the game, taken on the Sol map with the interface hidden ('+esc(listAnd(nwDays))+'): each wonder\'s 3D model on its map plot.</p><div class="gal">'+nwr+'</div></div>' : '')+
    (a ? '<div class="sec"><h2>Wonder paintings</h2><p class="muted">'+plural(own.length,'painting')+', shown when a wonder is completed.</p><div class="gal">'+a+'</div></div>' : '')+
    (pj ? '<div class="sec"><h2>Project paintings</h2><div class="gal">'+pj+'</div></div>' : '')+
    (RF ? '' : '<div class="sec"><h2>Paintings for older wonders</h2><p class="muted">'+D.fb.length+' wonders from the earlier FutureBuildings module had no completion picture. Each now has one.</p><div class="gal">'+f+'</div></div>')+
    (pts ? '<div class="sec"><h2>Leader portraits</h2><div class="gal pt">'+pts+'</div></div>' : '')+
    (fls ? '<div class="sec"><h2>Flags</h2><p class="muted">The game tints the white emblem with the civilization\'s colours; here it is shown on the primary colour with the secondary colour as a border.</p><div class="flags">'+fls+'</div></div>' : '')+
    (e ? '<div class="sec"><h2>Event pictures</h2><p class="muted">'+plural(order.length,'picture')+(order.length === epicN ? '.' : shared ? '; several events share one.' : ', one for each event.')+
      (epicN ? ' The '+plural(epicN,'picture')+' of round 5 show how each world race begins and ends, and how each saga begins and each of its chapters.' : '')+'</p><div class="gal sq">'+e+'</div></div>' : '')+
    (RF ? '' : '<div class="sec"><h2>Icons</h2><p class="muted">'+D.icons.n+' icons: every building, trade good, unit, tile improvement and project has its own, every new civilization a button'+(D.tapestry ? ', every new technology, civic and map resource of round 7 its emblem' : '')+(D.crescendo ? ', and every technology, civic, promotion, religion, corporation, specialist and improvement of round 8 its own' : '')+(D.firmament ? '; round 9 adds one for every building, map resource, improvement and trade good' : '')+'. They are kept in '+plural(D.icons.files.length,'sheet')+' of '+fmt(D.icons.per)+'.</p>'+D.icons.files.map(function(f, i){ var n = Math.min(D.icons.per, D.icons.n - i * D.icons.per); return '<img class="sheet" loading="lazy" src="'+f+'" alt="Icon sheet '+(i+1)+' of '+D.icons.files.length+': '+n+' icons" width="1024" height="'+(Math.ceil(n / D.icons.cols) * 64)+'">'; }).join('')+'</div>');
}

/* ---------- performance ---------- */
/* Spliced into template.html by splice_perf.py. All numbers are measurements; edit them here only. */
var PERF = {
  /* Seconds for the same turn of the same save. In each series every engine file was run twice, in mirrored order
     (original ... original), so that slow drift of the PC cancels out in the averages. */
  A: {  /* 11 Nov 2026, 15:50 to 16:01, nothing else running */
    own: { orig: [18.05, 18.29], one: [12.94, 12.94], r1: [3.52, 3.61] },
    ai:  { orig: [3.48, 3.33],  one: [3.34, 3.17],  r1: [2.42, 2.33] }
  },
  B: {  /* 11 Nov 2026, 17:47 to 17:59, other programs busy on the PC */
    own: { orig: [25.94, 29.40], r1: [5.18, 5.83], r2: [2.91, 3.45] },
    ai:  { orig: [4.62, 5.06],  r1: [3.12, 3.37], r2: [1.79, 1.90] }
  },
  /* 11 Nov 2026, 18:25 to 18:37, busy PC again: the whole wait after End Turn, from the first AI player's turn start
     until the game's main loop runs again (bench\cycle.py). ai = AI players, animals and barbarians: turn processing
     and unit moves; aiDo = the turn-processing part of that; before / empire / after = the three parts of the one
     stall that holds the human player's turn; tail = further stalls in the next 15 seconds. */
  W: {
    orig: { ai: [10.76, 13.04], aiDo: [4.77, 5.91], before: [2.06, 2.10], empire: [26.16, 29.98], after: [11.49, 10.60], tail: [7.54, 7.02] },
    r2:   { ai: [9.11, 8.32],   aiDo: [2.25, 1.96], before: [1.54, 1.38], empire: [3.83, 3.55],   after: [3.28, 3.08],   tail: [8.50, 8.66] }
  },
  /* 11 Nov 2026, 19:35 to 19:45: the same wait with the player's 102 automated workers left in (ctl:killhuman=auto),
     nine fixes against ten; mirrored order. after = the work that follows the empire's turn processing, which is
     where the automated units move; wait = the whole wait. */
  K: { r2: { after: [18.08, 15.64], wait: [28.95, 24.65] }, r3: { after: [7.32, 6.80], wait: [15.76, 15.36] } },
  save: [4.18, 4.28],
  /* whole AI-played games with fixed random seeds: description, seconds on the original engine, with the first four fixes */
  games: [
    ['60 turns from turn 380: 14 civilizations, 8 cities and 275 units at the end', 79.7, 60.1],
    ['50 turns from turn 740: 14 civilizations, 26 cities and 512 units at the end', 211.3, 174.5]
  ],
  turnsCompared: 110
};
function perf(){
  function avg(a){ return (a[0] + a[1]) / 2; }
  function s1(v){ return v.toFixed(1) + ' s'; }
  function pctLess(a, b){ return Math.round((1 - b / a) * 100); }
  var A = PERF.A, B = PERF.B, sv = avg(PERF.save);
  var ownO = avg(B.own.orig), ownF = avg(B.own.r2), aiO = avg(B.ai.orig), aiF = avg(B.ai.r2);
  var max = Math.ceil(ownO) + 1;
  function bar(label, value, text, cls){
    var w = Math.min(100, value / max * 100);
    return '<div class="bar"><span>'+label+'</span><span class="track" aria-hidden="true"><span class="fill'+(cls?' '+cls:'')+'" style="width:'+w.toFixed(1)+'%"></span></span><span class="val">'+text+'</span></div>';
  }
  function share(label, pct, text){ return '<div class="bar"><span>'+label+'</span><span class="track" aria-hidden="true"><span class="fill" style="width:'+pct+'%"></span></span><span class="val">'+text+'</span></div>'; }
  function pair(a){ return a ? a[0].toFixed(2)+' / '+a[1].toFixed(2) : '–'; }
  var times = (ownO / ownF).toFixed(1).replace(/\.0$/, '');
  var timesA = (avg(A.own.orig) / avg(A.own.r1)).toFixed(1), timesB1 = (ownO / avg(B.own.r1)).toFixed(1);
  var slower = Math.round((ownO / avg(A.own.orig) - 1) * 100);
  var W = PERF.W;
  function wsum(o){ return avg(o.ai) + avg(o.before) + avg(o.empire) + avg(o.after); }
  var waitO = wsum(W.orig), waitF = wsum(W.r2), wmax = Math.ceil(waitO) + 1;
  function wbar(label, value, text, cls){
    var w = Math.min(100, value / wmax * 100);
    return '<div class="bar"><span>'+label+'</span><span class="track" aria-hidden="true"><span class="fill'+(cls?' '+cls:'')+'" style="width:'+w.toFixed(1)+'%"></span></span><span class="val">'+text+'</span></div>';
  }
  var wrows = [
    ['AI civilizations, animals and barbarians: turn processing and unit moves', avg(W.orig.ai), avg(W.r2.ai)],
    ['&nbsp;&nbsp;of which turn processing', avg(W.orig.aiDo), avg(W.r2.aiDo)],
    ['The game\'s own new-turn work', avg(W.orig.before), avg(W.r2.before)],
    ['Your empire\'s turn processing', avg(W.orig.empire), avg(W.r2.empire)],
    ['More work before the game responds again', avg(W.orig.after), avg(W.r2.after)],
    ['<b>Whole wait</b>', waitO, waitF]
  ].map(function(r){ return '<tr><td>'+r[0]+'</td><td>'+r[1].toFixed(1)+'</td><td>'+r[2].toFixed(1)+'</td></tr>'; }).join('');
  var fixes = [
    '<b>Resource checks.</b> To decide which resources a city has "in its vicinity", every city went through all 5,710 building types for each of 895 resources, every turn. The engine now keeps a short list of the buildings that can provide each resource, and looks at a city\'s plots once for all resources.',
    '<b>Resource consumption.</b> Every turn the engine recalculated how much of each resource your empire consumes (every resource × every city × every building). Only the Resource Depletion option reads that number, so it is now recalculated only when that option is on. You have it off.',
    '<b>Settings looked up by name.</b> Inside the citizen-assignment loop the engine looked two global settings up by their names, thousands of times a turn. They are now remembered.',
    '<b>Specialist bonuses.</b> On every change of a specialist the engine re-added bonuses for all 39 specialist types × 944 technologies. Types the city does not employ are now skipped.',
    '<b>Building commerce.</b> Whenever a resource count changed, each city added up the commerce of all 5,710 building types, four times over. It now adds up the buildings the city has; the others always counted as zero.',
    '<b>Specialist bonuses, second part.</b> For a specialist type in use, the engine asked for the bonus of every technology, each a search through a short list. It now reads that short list directly.',
    '<b>Choosing what to build.</b> A membership test went through a whole sorted set from end to end, for every building type. It now uses the set\'s own search.',
    '<b>Minted commerce and civic anger.</b> Two sums over all 895 resources and over every civic now skip the entries that are always zero.',
    '<b>More settings looked up by name</b> (city growth, unit supply, tile yields, production cost and others): now remembered, like the first two.',
    '<b>Automated workers.</b> A worker looking for a road to build goes through every plot you own and, for each, asked a Python script whether each kind of road may be built there. That script only has a say on builds that place a resource, and answers "no opinion" for everything else, millions of times a turn. The engine now gives that answer itself and asks the script only about resource-placing builds.',
    '<b>Units on border patrol.</b> A patrol unit that strayed more than two plots outside your borders searched a route to every plot you own to find its way home. It now tries the nearest plots first and stops after a handful. This is the one fix that changes behaviour slightly.'
  ];
  var games = PERF.games.map(function(g){ return '<li>'+g[0]+': '+g[1].toFixed(0)+' s on the original engine, '+g[2].toFixed(0)+' s with the first four fixes ('+pctLess(g[1], g[2])+' % less).</li>'; }).join('');
  var rows = [['Original engine', A.own.orig, B.own.orig, A.ai.orig, B.ai.orig], ['Original with the one-byte quick fix', A.own.one, null, A.ai.one, null], ['Rebuilt, first four fixes', A.own.r1, B.own.r1, A.ai.r1, B.ai.r1], ['Rebuilt, nine fixes', null, B.own.r2, null, B.ai.r2]]
    .map(function(r){ return '<tr><td>'+r[0]+'</td><td>'+pair(r[1])+'</td><td>'+pair(r[2])+'</td><td>'+pair(r[3])+'</td><td>'+pair(r[4])+'</td></tr>'; }).join('');
  return '<div class="result"><span class="label">Result</span><b class="big">'+times+' times as fast</b>'+
    '<p>Your own empire\'s part of a turn in your late game took '+s1(ownF)+' with the rebuilt engine and '+s1(ownO)+' with the original, measured one after the other. The AI civilizations\' part went from '+s1(aiO)+' to '+s1(aiF)+'. The whole wait after End Turn, with the AI\'s unit moves and the work around your turn, went from '+waitO.toFixed(0)+' s to '+waitF.toFixed(0)+' s. The game\'s engine file was rebuilt from the mod\'s own source code with eleven fixes. Ten of them were checked to play exactly the same game as the original, city by city; the eleventh deliberately changes how stray units on border patrol find their way home. None of your settings were touched.</p></div>'+
    '<p class="lead">All numbers were measured on this PC on 11 November 2026, with the game running unattended in a small window on a copy of your own late game: the space map with 108 × 200 = 21,600 plots, Snail speed, turn 3,310, 12 players alive. Nothing here is an estimate. The turn-processing times come from two series. In each, every engine file ran the same turn twice, in mirrored order, and a bar shows the average of the two runs. Compare times within one series only: the afternoon series ran on a quiet PC, and during the evening series other programs were busy, which made everything about '+slower+' % slower.</p>'+
    '<div class="sec"><h2>The game that was measured</h2><ul class="plain">'+
    '<li>189 cities and 1,630 units in the world.</li>'+
    '<li><b>You own 161 of the 189 cities and 684 of the units.</b> The five AI civilizations together hold 28 cities and 614 units; wild animals 314; barbarians 18.</li></ul></div>'+
    '<div class="sec"><h2>Before and after</h2>'+
    '<h3>Evening series: nine fixes</h3><div class="bars">'+
    bar('Your empire, original engine', ownO, s1(ownO))+
    bar('Your empire, first four fixes', avg(B.own.r1), s1(avg(B.own.r1)), 'after')+
    bar('Your empire, all nine fixes', ownF, s1(ownF), 'after')+
    bar('AI civilizations, original engine', aiO, s1(aiO))+
    bar('AI civilizations, first four fixes', avg(B.ai.r1), s1(avg(B.ai.r1)), 'after')+
    bar('AI civilizations, all nine fixes', aiF, s1(aiF), 'after')+
    '<p class="scale">Other programs were busy on the PC during this series. With the first four fixes your empire is '+timesB1+' times as fast as on the original engine here, and '+timesA+' times in the quiet series below, so the ratios hold while the absolute times move.</p></div>'+
    '<h3>Afternoon series: quiet PC, before the last five fixes existed</h3><div class="bars">'+
    bar('Your empire, original engine', avg(A.own.orig), s1(avg(A.own.orig)))+
    bar('Your empire, first four fixes', avg(A.own.r1), s1(avg(A.own.r1)), 'after')+
    bar('AI civilizations, original engine', avg(A.ai.orig), s1(avg(A.ai.orig)))+
    bar('AI civilizations, first four fixes', avg(A.ai.r1), s1(avg(A.ai.r1)), 'after')+
    bar('Writing one save (unchanged)', sv, s1(sv))+
    '<p class="scale">All bars on this page share one scale, 0 to '+max+' seconds. "Your empire" is the turn processing of your 161 cities and your finances; "AI civilizations" is the same for the five AI civilizations. Not included: the time the AI takes to move its units, and the autosaves.</p></div>'+
    '<div class="tablebox"><table><thead><tr><th>Every run, in seconds</th><th>Your empire, afternoon</th><th>Your empire, evening</th><th>AI civilizations, afternoon</th><th>AI civilizations, evening</th></tr></thead><tbody>'+rows+'</tbody></table></div>'+
    '<ul class="plain"><li>The one-byte quick fix changed a single byte of the original engine file. It was in use for a few hours before the rebuild replaced it.</li>'+
    '<li>Whole games played by the AI, same random seeds on both engines:<ul class="plain">'+games+'</ul></li></ul></div>'+
    '<div class="sec"><h2>The whole wait after End Turn</h2><p class="lead">A third series, on the same busy PC as the evening series: the game\'s main loop was watched from the moment the first AI civilization starts its turn until the game responds again. Averages of two runs per engine, in mirrored order.</p><div class="bars">'+
    wbar('Original engine', waitO, s1(waitO))+
    wbar('Rebuilt engine, nine fixes', waitF, s1(waitF), 'after')+
    '<p class="scale">Scale 0 to '+wmax+' seconds. The wait is '+(waitO / waitF).toFixed(1)+' times shorter. It shrinks less than your empire\'s part alone because the AI\'s unit moves are untouched.</p></div>'+
    '<div class="tablebox"><table><thead><tr><th>Part of the wait, in seconds</th><th>Original</th><th>Nine fixes</th></tr></thead><tbody>'+wrows+'</tbody></table></div>'+
    '<ul class="plain"><li>The work that follows your empire\'s processing was not profiled on its own. The earlier profile shows a second round of citizen assignment for all cities at that point. The fixes shortened this part too.</li>'+
    '<li><b>What the fixes do not touch:</b> the AI\'s unit moves, about '+(avg(W.r2.ai) - avg(W.r2.aiDo)).toFixed(1)+' of the '+avg(W.r2.ai).toFixed(1)+' seconds of the AI part. After the wait the game also runs jerkily for a few seconds on both engines: stalls of 0.3 to 1 s that add up to '+avg(W.orig.tail).toFixed(1)+' s (original) and '+avg(W.r2.tail).toFixed(1)+' s (rebuilt) within the next 15 seconds.</li>'+
    '<li><b>Not in these numbers:</b> the autosaves, and the automation of your own units. Your units were removed in memory for the test, because an AI that takes over 684 units needs minutes.</li></ul></div>'+
    '<div class="sec"><h2>Automated workers</h2><p class="lead">All the series above removed your own units, so they say nothing about automation. This one leaves your 102 automated workers in (101 Clones and one Cislunar Worker) and compares the engine with nine fixes against the one with a tenth fix for exactly this. Two runs each, in mirrored order.</p><div class="bars">'+
    wbar('Whole wait, nine fixes', avg(PERF.K.r2.wait), s1(avg(PERF.K.r2.wait)))+
    wbar('Whole wait, ten fixes', avg(PERF.K.r3.wait), s1(avg(PERF.K.r3.wait)), 'after')+
    wbar('Of which after your turn processing, nine fixes', avg(PERF.K.r2.after), s1(avg(PERF.K.r2.after)))+
    wbar('Of which after your turn processing, ten fixes', avg(PERF.K.r3.after), s1(avg(PERF.K.r3.after)), 'after')+
    '<p class="scale">Scale 0 to '+wmax+' seconds, as in the section above. The part after your turn processing is where automated units move. Without any automated units it took about 3 s in the series above, so the 102 workers cost roughly '+(avg(PERF.K.r2.after) - 3).toFixed(0)+' s a turn before the fix and roughly '+(avg(PERF.K.r3.after) - 3).toFixed(0)+' s after it.</p></div>'+
    '<ul class="plain"><li>A profile after the fix shows the remaining worker time is mostly path finding, which is real work.</li>'+
    '<li><b>Checked directly:</b> on both engines all 105 automated units end the turn on the same plots, and the route and improvement on each of your 5,313 plots is the same.</li>'+
    '<li><b>One condition.</b> The fix relies on what the mod\'s script <code>Assets\\Python\\CvGameUtils.py</code> (function <code>canBuild</code>) says today. If that function is ever changed to rule on other builds, this fix must be removed or the mod\'s own engine file put back.</li>'+
    '<li><b>Police units.</b> None of yours is on automation in this save; border patrol has its own section below.</li></ul></div>'+
    '<div class="sec"><h2>Units on border patrol</h2><p class="lead">None of your units is on border patrol in this save, so for the test 318 of them were switched to it in memory: your police dogs and SWAT teams and most of your land army. 30 of those stand outside your borders. The engine with ten fixes is compared with the installed one, which has an eleventh fix for this. Two runs each, in mirrored order.</p><div class="bars">'+
    wbar('Patrol turn, ten fixes', 33.0, '32.1 / 34.0 s')+
    wbar('Patrol turn, eleven fixes (installed)', 2.0, '1.95 / 2.00 s', 'after')+
    '<p class="scale">Scale 0 to '+wmax+' seconds. This is the turn in which the 318 units carry out their patrol orders, right after the save is loaded.</p></div>'+
    '<ul class="plain"><li><b>What was slow.</b> Patrol units inside your borders cost almost nothing. A unit more than two plots outside them searched a route to every plot you own, 5,313 here, to find the quickest way home. That took about a second per stray unit per turn.</li>'+
    '<li><b>The fix.</b> A stray unit now tries your plots nearest first and stops once six routes have been found and one is acceptable, after at most sixty tries. The rule for choosing among them is unchanged: fewest turns, and not ending the turn somewhere dangerous.</li>'+
    '<li><b>This fix changes behaviour, with your agreement.</b> A stray unit may walk home to a different nearby plot than before. If none of the sixty nearest plots is acceptable, it now carries on with its other patrol duties for that turn where the old code would have set off for a far one.</li>'+
    '<li><b>Same spirit, checked.</b> On both engines the stray units close in on your borders by about the same amount in one turn: the summed distance of the 30 units to your territory falls from 141 plots to 85 with the old code and to 82 with the new. No unit was lost on either engine. The number of animals captured by the patrols differed in one test (4 against 1) and was the same in a second test with other units (3 and 3); combat luck shifts once any unit moves differently.</li>'+
    '<li><b>Nothing else changed.</b> The routine is only used by units you put on border patrol or city defence automation. The full set of checks below still passes: AI players and all other units play exactly as on the original engine.</li>'+
    '<li><b>Not measured:</b> later patrol turns (the test setup only shows the first one), and the option "Can Leave Borders" under "Automate Patrol Options" in the BUG options, which is on in your settings. With the fix there is less reason to switch it off.</li></ul></div>'+
    '<div class="sec"><h2>Where the time went</h2><p class="lead">Shares of your empire\'s part of the turn on the original engine, from a sampling profiler; call stacks were rebuilt for 97 % of the samples.</p><div class="bars">'+
    share('"Is this resource near the city?"', 21, 'about 21 %')+
    share('Recalculating resource consumption', 19, '19 %')+
    share('Automatic citizen assignment', 21, '21 %')+
    share('Choosing what to build', 4, '4 %')+
    share('Everything else', 35, 'the rest')+
    '<p class="scale">Bars are shares of the whole. Citizen assignment includes 6 % spent looking two settings up by name and 7 % re-adding specialist bonuses. The game\'s Python scripts take only about 2.5 %. Graphics are not the limit: the game runs on the NVIDIA graphics card, and the heavy work is game logic on a single processor core.</p></div></div>'+
    '<div class="sec"><h2>What was changed</h2><p class="lead">One file: <code>Assets\\CvGameCoreDLL.dll</code>, the game engine of the mod. It was compiled from the mod\'s own source code for exactly your build (v44.BETA.8419) with the mod\'s own build tools, plus these fixes. The first ten fixes only skip work that cannot change the result; the eleventh is the exception described under "Units on border patrol". The first four came from the profile above, the next five from a second profile taken after the first rebuild, the tenth from a profile of a turn with your automated workers, and the eleventh from a profile of units on border patrol.</p><ol class="plain">'+
    fixes.map(function(x){ return '<li>'+x+'</li>'; }).join('')+'</ol></div>'+
    '<div class="sec"><h2>How it was checked</h2><p class="lead">The engine was rebuilt five times: four times for speed, with four, nine, ten and eleven fixes, and once more for round 3, with corrections for very large cities and no change in speed. Each of the five files passed every check below. The fifth file, the eleven speed fixes plus those corrections, is the one installed. The eleventh speed fix only acts on units you put on border patrol or city defence automation, which these checks do not contain; it was checked separately, as described under "Units on border patrol".</p><ul class="plain">'+
    '<li><b>Same interface.</b> The rebuilt file offers the game the same 1,302 functions under the same names and numbers as the original, and needs the same system files.</li>'+
    '<li><b>Your save, one full turn.</b> Your game was loaded and every player\'s turn processed once, on the original engine and on the rebuilt one. A fingerprint was taken right after loading and after each player\'s turn: for each of the 189 cities its population, stored food and production, culture, yields, commerce, happiness, health, connected resources and current build, and for every one of the 5,710 building types whether the city has it, whether it is active and whether it could be built; for each player gold, research and upkeep. All fingerprints are identical.</li>'+
    '<li><b>The check itself was checked.</b> Two runs on the original engine give the same fingerprints, so a difference would have shown.</li>'+
    '<li><b>Saves work in both directions.</b> A save written by the rebuilt engine was loaded by the original engine and gave the same fingerprints. Your 2024 save loads on the rebuilt engine.</li>'+
    '<li><b>'+PERF.turnsCompared+' turns of AI play.</b> The two games listed above were played on both engines with the same random seeds. The fingerprint of all cities and players is identical on every turn.</li></ul></div>'+
    '<div class="sec"><h2>Undoing it</h2><ul class="plain">'+
    '<li><code>python HorizonsDev\\engine\\dllswap.py use original</code> puts the mod\'s own engine file back. It is kept beside the new one as <code>CvGameCoreDLL.dll.pre-horizons-perf.bak</code>.</li>'+
    '<li><code>python HorizonsDev\\engine\\dllswap.py status</code> shows which engine file is in use. Saves do not depend on it.</li></ul></div>'+
    '<div class="sec"><h2>What is left (your call; not applied)</h2><ul class="plain">'+
    '<li><b>Autosaves now cost more than the turn processing itself.</b> One save of this game takes '+s1(sv)+' on a quiet PC, and your settings write two every turn: the game\'s own autosave and the mod\'s "[Late]" autosave. That is '+s1(2 * sv)+' per turn. Your empire and the AI civilizations together now take '+s1(ownF + aiF)+', even in the slower evening series. Switching the mod\'s own autosave off (BUG options, "AutoSave": Create Late Save) still keeps a save every turn and saves about '+sv.toFixed(0)+' s per turn. It also stops the "[Late]" saves from piling up: there are 3,651 of them, 16 GB, inside OneDrive.</li>'+
    '<li><b>New big games.</b> The time a turn takes grows with the number of cities and buildings much more than with map size: a new Large-map game runs at about 2 s per turn in the first turns, with 16 players.</li></ul></div>'+
    '<div class="sec"><h2>Tools left in place</h2><ul class="plain">'+
    '<li><code>HorizonsDev\\bench\\bench.py</code> starts the game unattended with temporary settings, then restores your settings and checks the save folder. <code>HorizonsDev\\bench\\sampler.ps1</code> is the profiler.</li>'+
    '<li><code>HorizonsDev\\engine\\verify_dll.py</code> repeats all the checks above for an engine file. <code>HorizonsDev\\engine\\c2c</code> holds the engine source with the fixes; <code>git diff</code> there shows every changed line.</li>'+
    '<li><code>Assets\\Python\\Contrib\\HorizonsBench.py</code> is the in-game half of the test tools. It does nothing unless a test run asks for it.</li></ul></div>';
}

/* ---------- notes ---------- */
function notes(){
  return '<div class="cols">'+
  '<div class="sec"><h2>How to read the entries</h2><ul class="plain">'+
    '<li>The list marked <b>In the game</b> under each building, unit, project, leader trait and civilization is the game\'s own help text, written out by the game during a test run. Colours are reduced to bold; symbols become small labels such as <span class="gl">research</span>; links to Horizons buildings, units and tile improvements jump to their card. The names of the symbols are the game\'s own, written out in the same test run.</li>'+
    '<li>The game\'s help text leaves out a building\'s own yields, commerce, happiness, health and great-person points; the Civilopedia shows those in a separate panel. The <b>Stats</b> row above the list gives them, read from the files.</li>'+
    '<li>Lines in bold that start with <b>Requires</b> were shown in red or yellow by the game only because the test civilization did not have the building yet.</li>'+
    '<li>Counts such as "Weather Station (5 in total)" are the game\'s numbers for the map size of the test game: the game scales them with the size of the map. The number in the files is listed under <b>Also requires</b>.</li>'+
    '<li>Where the game produced no text, the list is marked <b>From the game files</b>: it is translated from the tags in the files. The same translation is under <b>From the files</b> in each card\'s details, for comparison.</li>'+
    '<li>A list marked <b>Also, from the game files</b> under a building holds an effect that the game\'s help text does not mention at all. In round 3 these are the buildings that newly founded cities receive free.</li>'+
    '<li>The game writes the per-citizen effects of round 3 in its own way. <span class="gl">citizen</span> * -1 <span class="gl">crime</span> / Turn means 1 crime removed per citizen each turn; +0.08 <span class="gl">happiness</span> Per Citizen is 8 happiness per 100 citizens; Requires <span class="gl">citizen</span> &gt; +100 means the city needs more than 100 citizens for as long as the building is under construction; once finished it keeps working in a smaller city. The plain wording is under <b>From the files</b> and <b>Also requires</b> in the card\'s details.</li>'+
    '<li>Production and food per citizen are added as they stand. Research, gold, culture and espionage per citizen are raised by the city\'s percentage bonuses, like any other commerce from buildings.</li>'+
    '<li>The game writes no help text for tile improvements and worker builds, and none for what a seed ship, a liner or a touring troupe does when it acts. Those parts are read from the game files and marked so. For the troupes of round 4 that means the two outcomes of their Perform action: the amounts the outcomes carry, and the Python embedded in them.</li>'+
    '<li>The animal memorials of round 4 cannot be built. Each card names the event choice that puts the memorial into a city, and the event links back to it.</li>'+
    (D.epics ? '<li>On the Epics tab, each goal is the quest line exactly as the game\'s quest log shows it. <i>What the game checks</i> gives the conditions of the trigger that ends the race or chapter, read from the files; every reward is worded by where the game applies it: in one city, or across your civilization.</li>'+
    '<li>The trophies, relics and crowns of round 5 cannot be built either. Each card names the race or saga chapter that grants it, and links to it.</li>' : '')+
    (D.tapestry ? '<li>On the Tapestry tab, technologies, civics and map resources show the game\'s own help text, written out by the same test run as every other card (the technologies and civics into a file of their own). For a technology the game lists only what it does beyond the buildings it unlocks, and for many it lists nothing; the card then gives what the files say. The wording from the files is under <i>From the files</i>.</li>'+
    '<li>A technology\'s column is its column in the woven tree (the game\'s grid); its cost is the base research cost in the files. <i>Now required by</i> lists the older technologies that need it, read from the installed tree; <i>(or another)</i> marks one that needs any one of several.</li>'+
    '<li>The re-homes of round 7 are read from the merge entries that move each existing building, unit or resource onto its new technology, and checked against the accepted list.</li>' : '')+
    '<li>Under an event choice, a line that starts <i>If the follow-up happens</i> quotes the message the game shows when that follow-up event fires.</li>'+
    '<li>Cost, technology, era, the strategy sentence, the Civilopedia text, the requirements the game text leaves out, and everything about events are read from the files.</li>'+
    '<li>Cost is the base production cost in the game files, before game speed and difficulty scale it.</li>'+
    '<li>A World Wonder can be built once in the world, a National Wonder once per civilization.</li></ul></div>'+
  '<div class="sec"><h2>Status</h2><ul class="plain">'+
    '<li>Installed as the module <code>Assets/Modules/Horizons</code>, with '+fmt(D.textKeys)+' text entries.</li>'+
    '<li><b>Run in the game</b>, unattended, with the AI playing every seat: the mod loads without XML or Python errors; new games on Standard, Large and Huge maps and on the Sol map; one game of 120 turns and games of 60, 60 and 50 turns that start in later eras; the new leaders and one of the new civilizations took part as AI players; the game wrote its help text for all '+D.dump.items+' Horizons items without errors.</li>'+
    '<li><b>Round 3 in the game.</b> With round 3 installed the game loads without XML or Python errors. A scripted test game on the Sol map gave one civilization every technology but the last and checked the new mechanics in orbital cities: the buildings a new city receives free, the population needed to start the largest hulls, the tile improvements and their builds, and the missions of the seed ships and liners.</li>'+
    '<li><b>Round 4 in the game.</b> With round 4 installed the game loads without XML or Python errors and wrote the help text shown on this page. A scripted test game went through the eras one by one: it built every new building that a city can build where it belongs, fired each of the '+inRound(D.events, 4).length+' new events after setting up its conditions, and let every troupe perform at home and the '+inRound(D.units, 4).filter(function(u){ return u.mission && !u.mission.terr.length; }).length+' troupes of Earth also abroad; a second show in the same city was refused, as it should be. The space troupe\'s show abroad was not tried: no other civilization had an orbital city.</li>'+
    (D.epics ? '<li><b>Round 5 in the game.</b> With round 5 installed the game loads and wrote the help text shown on this page without errors. A scripted test game opened every world race and saga, let each race be won and each saga run through all '+D.epics.sagas[0].chapters.length+' chapters, and the game applied the choices; your saved game loads and plays a turn with round 5 installed.</li>' : '')+
    '<li><b>Your saved game from 2024 loads and plays</b> with everything installed.</li>'+
    '<li>Not seen by a person yet: the completion paintings, the leader portraits in the diplomacy screen, the Civilopedia layout, most event popups and the unit models. Nobody has played the late eras with the pack either; the test games end in the early eras.</li>'+
    (artMissing ? '<li>'+artMissing+' pictures are still being painted; the page leaves them out until they exist.</li>' : '')+
    '<li>A new game is the way to see the pack whole: in a running game, wonders and events of eras that are already past do not come back. Saves made before the pack still load. A save made with the pack has not been tried without it.</li></ul></div>'+
  '<div class="sec"><h2>Files outside the pack\'s own folders</h2><p class="muted">From round 1. Each has a backup beside it ending in <code>.pre-horizons.bak</code>.</p><ul class="plain">'+
    '<li><code>Assets/Modules/MLF_CIV4ModularLoadingControls.xml</code> registers the module.</li>'+
    '<li><code>Assets/Modules/Pepper2000/P2K_CIV4BuildingInfos.xml</code>: the Solar Dyson Sphere now needs three McKendree Cylinders and the Dyson Swarm Coordinator five at every world size. Before, the numbers grew with world size.</li>'+
    '<li>Three FutureBuildings building files: 26 older wonders gained a completion painting.</li>'+
    '<li><code>PrivateMaps/C2C_Sol.py</code> was replaced by revision 2.</li></ul>'+
    '<p class="muted">From round 2.</p><ul class="plain">'+
    '<li><code>Assets/Python/EntryPoints/CvCultureLinkInterface.py</code>: four lines of real-world start coordinates for the new civilizations, needed by the Culturally Linked Starts option. Backup <code>.pre-horizons.bak</code>.</li>'+
    '<li><code>Assets/Python/Contrib/DynamicCivNames.py</code>: the new queens are added to the list that turns a Kingdom into a Queendom. Backup <code>.pre-horizons.bak</code>.</li>'+
    '<li><code>Assets/Config/init.xml</code>: one line that loads the test hook. Backup <code>init.xml.pre-horizons2.bak</code>.</li>'+
    '<li><code>Assets/Python/Contrib/HorizonsBench.py</code>: new; the test and benchmark hook. It does nothing unless a benchmark run asks for it.</li>'+
    '<li><code>Assets/CvGameCoreDLL.dll</code> and its symbol file <code>CvGameCoreDLL.pdb</code>: the game engine, rebuilt with the speed fixes described under Performance. The mod\'s own files are kept beside them as <code>CvGameCoreDLL.dll.pre-horizons-perf.bak</code> and <code>CvGameCoreDLL.pdb.pre-horizons-perf.bak</code>.</li></ul>'+
    '<p class="muted">From round 3.</p><ul class="plain">'+
    '<li><code>Assets/CvGameCoreDLL.dll</code> and <code>CvGameCoreDLL.pdb</code> were built once more, with three corrections that cities of several hundred citizens need: the "real population" figure no longer turns negative above about 300 citizens, an event that grants a share of the last technology can no longer take research away, and the help line of the per-citizen yields no longer starts with a comma.</li>'+
    '<li><code>Assets/Python/Contrib/HorizonsBench.py</code>, the test hook, was updated. It still does nothing unless a test run asks for it.</li>'+
    '<li>Nothing else outside the pack\'s folders. From inside its own folder the pack gives '+plural(D.workers.length,'unit')+' of the mod new builds: '+esc(listAnd(D.workers.map(function(w){ return w.n; })))+' can build the new tile improvements. Removing the pack takes the builds away again.</li></ul>'+
    '<p class="muted">From round 4.</p><ul class="plain">'+
    '<li>Nothing outside the pack\'s folders. Its troupes, events and memorials live entirely in the module and its text, picture and button folders.</li></ul>'+
    (D.epics ? '<p class="muted">From round 5.</p><ul class="plain">'+
    '<li>Nothing outside the pack\'s folders. The races, sagas, trophies, relics and crowns are events and buildings of the module, with their text, pictures and buttons in its own folders.</li></ul>' : '')+
    (D.tapestry ? '<p class="muted">From round 7.</p><ul class="plain">'+
    '<li><code>Assets/XML/Technologies/CIV4TechInfos.xml</code>: '+D.tapestry.weave.changed+' existing technologies require new ones, and '+D.tapestry.weave.shifted+' moved to the right to make room for '+D.tapestry.weave.cols+' new columns.</li>'+
    '<li><code>Assets/Python/Contrib/HzTapestry.py</code>: new; the Old Books, the Prospectors and the pacing of the stories.</li>'+
    '<li><code>Assets/res/Fonts/GameFont.tga</code> and <code>GameFont_75.tga</code>: the symbols of the new map resources.</li>'+
    '<li>From inside its own folder the round moves '+D.tapestry.weave.movedB+' existing buildings, '+D.tapestry.weave.movedU+' units and '+D.tapestry.weave.movedR+' resources onto new technologies, and existing improvements learn to work the new resources.</li>'+
    '<li>A game saved after any civilization has learnt or queued one of the new technologies cannot be loaded once the pack is removed.</li></ul>' : '')+
    '<h3>Undoing it</h3><ol class="plain">'+
    '<li><code>python HorizonsDev\\tools\\integrate.py uninstall</code>, run from the mod folder, restores every file with a <code>.pre-horizons.bak</code> backup (the four round-1 files, the three FutureBuildings files and the two Python files) and deletes the pack\'s folders.</li>'+
    '<li>Copy <code>Assets\\Config\\init.xml.pre-horizons2.bak</code> back over <code>init.xml</code>, then delete <code>Assets\\Python\\Contrib\\HorizonsBench.py</code>. The uninstall command does not cover these two.</li>'+
    '<li><code>python HorizonsDev\\engine\\dllswap.py use original</code> puts the mod\'s own engine file back. This step is independent of the others.</li>'+
    '<li>Start a new game.</li></ol>'+
    '<p class="muted">To take out round 4 alone and keep the rest of the pack: <code>python HorizonsDev\\tools\\integrate.py remove QF QC QP QA QH QZ QG</code>. Its pictures stay behind and do no harm.</p>'+
    (D.epics ? '<p class="muted">To take out round 5 alone: <code>python HorizonsDev\\tools\\integrate.py remove SR SA SB SG</code>. Its pictures stay behind as well.</p>' : '')+'</div>'+
  '<div class="sec"><h2>Open design questions</h2><p class="muted">Found while building the pack and left unchanged.</p><ul class="plain">'+
    '<li>Kardashev Ascension, the last technology, costs 180 million research at Normal speed. That is 32 times the technology before it and about as much as the whole Stellar era. A base cost of 750,000 to 1,000,000 instead of 6,000,000 would match the earlier intent of about 20 turns.</li>'+
    '<li>The Space Race victory is still enabled and can be won an era before the Dyson Swarm. The Scientific victory can no longer be won, because its gate needs buildings on disabled technologies. The Mastery victory overrides the swarm.</li>'+
    '<li>Titan cities cannot host a Swarm Collector, and on Luna only a wonder qualifies.</li>'+
    '<li>Percentage bonuses to food and production do not multiply the flat yields of buildings.</li></ul></div>'+
  '</div>';
}

/* ---------- balance update (18 November 2026; data from build_balance.py) ---------- */
function balanceView(){
  var B = D.balance;
  function nm(r){ return r.card && BIX[r.id] ? blink(r.id) : esc(r.n); }
  /* like f9table, with the text columns (L: their indexes) aligned left */
  function btable(head, L, rows){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h, i){ return '<th'+(!i || L.indexOf(i) >= 0 ? ' class="l"' : '')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>'; }
  function w1(v){ return (Math.round(v * 10) / 10).toFixed(1); }
  function chg(ch){ return '<ul class="plain bal-ch">'+ch.map(function(c){ return '<li>'+esc(c[0])+' <b>'+(c[1] ? esc(c[1]) : '0')+' → '+(c[2] ? esc(c[2]) : '0')+'</b></li>'; }).join('')+'</ul>'; }
  var LAB = ['happiness','health','food','production','commerce','gold','research','culture','espionage'];
  function sdiff(t){ var o = []; LAB.forEach(function(l, i){ if (t.before[i] !== t.after[i]) o.push([l, t.before[i] ? signed(t.before[i]) : '', t.after[i] ? signed(t.after[i]) : '']); }); return o.length ? chg(o) : '<span class="muted">effects other than yields, commerce, happiness and health</span>'; }
  var W = B.wonders, C = B.caps, T = B.chains.targets, nOurs = sum(T, function(t){ return t.ours.length; });
  var tiles = [[W.length,'World Wonders raised'],[C.length,'capstones raised'],[nOurs,'buildings now obsolete into a replacement'],[T.length,'replacement buildings strengthened'],['None','national wonder limit per city']];
  var head = '<div class="sec"><h2>Balance update, '+esc(B.date)+'</h2><p class="lead">Four changes after the ten rounds, all installed and read back from the game engine on a copy of a running game. Costs are unchanged; effects were raised. The cards in <b>Buildings and wonders</b> show the new numbers.</p>'+
    '<div class="stats">'+tiles.map(function(t){ return '<div><b>'+(typeof t[0] === 'number' ? fmt(t[0]) : t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<p class="muted" style="max-width:80ch">"Worth" below is the yield a building is worth per turn in the balance model: flat yields and commerce weighted by kind, percentages against a typical city of the era, empire-wide effects over ten cities, plus happiness, health, great-person points, trade routes and the like. It is a screening measure; scripted and unit effects count as nothing on both sides.</p></div>';
  /* capstones */
  var VK = B.coreCaps;
  var crow = C.map(function(c){
    return '<tr><td class="wrap-cell">'+nm(c)+'<small>'+esc(c.era)+'</small></td>'+
      tc('Unlocked by', c.req.map(function(r){ return nm(r)+(r.x > 1 ? ' ×'+r.x : ''); }).join(', '), 'wrap-cell l')+
      tc('Hammers invested', fmt(c.inv))+tc('Worth per turn', w1(c.v0)+' → <b>'+w1(c.v1)+'</b><small>line '+w1(c.target)+'</small>')+tc('Changes', chg(c.ch), 'l')+'</tr>';
  });
  var caps = '<div class="sec" id="bal-caps"><h2>Capstone wonders</h2><p class="lead">A capstone is a wonder that needs at least two other wonders first, such as the Cradle of Humankind. Each one is now worth at least '+B.capFactor+' times the era\'s usual return on everything spent to unlock it: its own cost plus the wonders it requires. For comparison, '+VK.map(function(v){ return esc(v.n)+' ('+esc(v.era)+') returns '+w1(v.per)+' per 1,000 hammers invested'; }).join(' and ')+'. '+B.capsAbove+' of our capstones were already above the line and were left alone.</p>'+
    '<p class="muted" style="max-width:80ch">Each capstone\'s own effects were multiplied together (at most six times). Whatever was still missing was spread over its main yield plus research, culture and gold, so that no single number runs away.</p>'+
    btable(['Capstone','Unlocked by','Hammers invested','Worth per turn','Changes'], [1, 4], crow)+'</div>';
  /* wonders by era */
  var eras = []; W.forEach(function(w){ if (eras.indexOf(w.era) < 0) eras.push(w.era); });
  var tgt = {}; B.eraTargets.forEach(function(e){ tgt[e[0]] = e[1]; });
  var wons = '<div class="sec" id="bal-wonders"><h2>World Wonders raised to their era</h2><p class="lead">Every World Wonder of the pack that returned less per hammer than the middle core C2C World Wonder of its era was raised to that middle value. Wonders already at or above it were left alone. Olduvai Gorge, for example, now gives 6 production instead of 2, and makes workers 40% faster instead of 15%.</p>'+
    '<p class="muted" style="max-width:80ch">Limits: percentages at most three times their old value, at most +3 happiness or health in the city (+1 in all cities), at most +2 trade routes. Per-citizen effects were never raised. Wonders that can only be built in space keep their round-9 rules: no food, at most 15% in the city and 3% across the empire.</p>'+
    eras.map(function(e){
      var L = W.filter(function(w){ return w.era === e; });
      var rows = L.map(function(w){ return '<tr><td class="wrap-cell">'+nm(w)+'</td>'+tc('Cost', fmt(w.cost))+tc('Worth per turn', w1(w.v0)+' → <b>'+w1(w.v1)+'</b>')+tc('Changes', chg(w.ch), 'l')+'</tr>'; });
      return '<details><summary>'+esc(e)+': '+plural(L.length,'wonder')+(tgt[e] !== undefined ? ' <span class="muted">(era middle: '+w1(tgt[e])+' per 1,000 hammers)</span>' : '')+'</summary>'+btable(['Wonder','Cost','Worth per turn','Changes'], [3], rows)+'</details>';
    }).join('')+'</div>';
  /* replacement buildings */
  var trow = T.map(function(t){
    var o = t.ours.map(function(x){ return nm(x)+(x.tech ? ' <small class="inl">at '+esc(x.tech)+'</small>' : ''); });
    return '<tr><td class="wrap-cell">'+esc(t.n)+'</td>'+tc('Takes over', o.length ? (o.length > 8 ? o.slice(0, 8).join(', ')+'<details><summary>and '+(o.length - 8)+' more</summary>'+o.slice(8).join(', ')+'</details>' : o.join(', ')) : '<span class="muted">none directly; a later step of a chain</span>', 'wrap-cell l')+tc('Before → now', sdiff(t), 'l')+'</tr>';
  });
  var chains = '<div class="sec" id="bal-chains"><h2>Replacement buildings</h2><p class="lead">C2C retires old buildings into replacement buildings such as Ancient Customs: when a later technology arrives, the old building disappears from every city and the replacement is given free. '+fmt(nOurs)+' of the pack\'s ordinary buildings now retire the same way. '+T.length+' replacement buildings carry their benefits, but not their drawbacks, so nothing is lost when they go. Where a replacement is later replaced itself, the benefits travel down the chain.</p>'+
    '<p class="muted" style="max-width:80ch">'+B.chains.keep+' buildings stay for the whole game: ones that arrive too late for any replacement, buildings given by events, unique buildings, those that make one of the pack\'s resources, and science, space, military and religious buildings with no fitting replacement. '+B.chains.existing+' already retired this way. The table lists the changes to happiness, health, yields and commerce. Other effects that were folded in, such as bonuses, specialists and properties, appear in the game\'s Civilopedia.</p>'+
    btable(['Replacement building','Takes over','Before → now'], [1, 2], trow)+'</div>';
  var nwc = '<div class="sec" id="bal-nw"><h2>National wonders</h2><p class="lead">The limit on National Wonders per city is gone: all '+B.nwcap+' limits of the culture levels are now "no limit". The city screen shows only the count. Games played with the No Wonder Limit option already had no limit.</p></div>';
  return head + caps + wons + chains + nwc;
}

/* ---------- routing ---------- */
var VIEWS = [
  ['overview','Overview',function(){ return ''; }],
  ['buildings','Buildings and wonders',function(){ return R(D.buildings).length; }],
  ['legacy','Legacy sets',function(){ return R(D.sets).length; }],
  ['goods','Trade goods',function(){ return R(D.bonuses).length; }],
  ['tiles','Tile improvements',function(){ return R(D.improvements).length + (D.firmament && (!RF || RF === 9) ? D.firmament.impr.length : 0) + (D.strata && (!RF || RF === 10) ? D.strata.counts.own : 0); }],
  ['events','Events',function(){ return R(D.events).length; }],
  ['epics','Epics',function(){ return RF && RF !== 5 ? 0 : D.epics.races.length + D.epics.sagas.length; }],
  ['atlas','Atlas',function(){ return RF && RF !== 6 ? 0 : D.atlas.nw.length; }],
  ['tapestry','Tapestry',function(){ return RF && RF !== 7 ? 0 : D.tapestry.techs.length; }],
  ['crescendo','Crescendo',function(){ return RF && RF !== 8 ? 0 : D.crescendo.techs.length; }],
  ['destinies','Destinies',function(){ return RF && RF !== 8 ? 0 : D.crescendo.destinies.length + D.crescendo.filters.list.length; }],
  ['firmament','Firmament',function(){ return RF && RF !== 9 ? 0 : F9B.length; }],
  ['strata','Strata',function(){ return RF && RF !== 10 ? 0 : S10.rows.length; }],
  ['units','Units',function(){ return R(D.units).length; }],
  ['promotions','Promotions',function(){ return RF && RF !== 8 ? 0 : D.crescendo.promos.length; }],
  ['society','Faith and society',function(){ return RF && RF !== 8 ? 0 : D.crescendo.rels.length + D.crescendo.corps.length + D.crescendo.specs.length + D.crescendo.esp.length + D.crescendo.props.length; }],
  ['world','Animals and cultures',function(){ return RF && RF !== 8 ? 0 : D.crescendo.animals.length + D.crescendo.cultures.length; }],
  ['leaders','Leaders',function(){ return R(D.leaders).length; }],
  ['projects','Projects and people',function(){ var n = R(D.projects).length; return n || (RF ? '' : 0); }],
  ['map','Sol map',function(){ return ''; }],
  ['guide','Guide',function(){ return R(D.pages).length; }],
  ['art','Artwork',function(){ return ''; }],
  ['perf','Performance',function(){ return ''; }],
  ['balance','Balance',function(){ return ''; }],
  ['notes','Notes',function(){ return ''; }]
].filter(function(v){ return (v[0] !== 'balance' || D.balance) && (v[0] !== 'strata' || D.strata) && (v[0] !== 'firmament' || D.firmament) && (v[0] !== 'epics' || D.epics) && (v[0] !== 'atlas' || D.atlas) && (v[0] !== 'tapestry' || D.tapestry) && (['crescendo','destinies','promotions','society','world'].indexOf(v[0]) < 0 || D.crescendo); });   /* the Epics tab exists once round 5 is installed, the Atlas tab once round 6 is, the Tapestry tab once round 7 is */
var BUILD = {overview:overview, legacy:legacy, goods:goods, tiles:tilesView, events:events, epics:epicsView, atlas:atlasView, tapestry:tapestryView, crescendo:crescendoView, destinies:destiniesView, firmament:firmamentView, strata:strataView, promotions:promotionsView, society:societyView, world:worldView, units:units, leaders:leadersView, projects:projectsView, map:mapView, guide:guide, art:art, perf:perf, balance:balanceView, notes:notes};
var built = {}, cur = 'overview';
function paintTabs(){
  document.getElementById('tabs').innerHTML = VIEWS.map(function(v){ var n = v[2](); return '<a href="#'+v[0]+'" id="tab-'+v[0]+'"'+(v[0]===cur?' aria-current="page"':'')+'>'+v[1]+(n!==''?'<span>'+n+'</span>':'')+'</a>'; }).join('');
}
/* D.stage: the builder's description of the files it read (installed, or staged round-6 batches before an install) */
document.getElementById('status').innerHTML = D.strata && !D.stage ? '<span><b>Round 10</b> '+(D.strata.installed ? 'installed '+esc(D.strata.installed) : '- written, reviewed and tested in the game; not yet installed')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+(D.strata.pending.length ? '; '+D.strata.pending.length+' of round 10 pending' : '; round 10 included')+'</span>'
  : D.firmament && !D.stage ? '<span><b>Round 9</b> '+(D.firmament.installed ? 'installed '+esc(D.firmament.installed) : '- written, reviewed and tested in the game; not yet installed')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+(D.firmament.pending.length ? '; '+D.firmament.pending.length+' of round 9 pending' : '')+'</span>'
  : D.crescendo && !D.stage ? '<span><b>Round 8</b> installed '+esc(D.installed || '')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+(D.crescendo.pending.length ? '; '+D.crescendo.pending.length+' of round 8 pending' : '')+'</span>'
  : D.tapestry && !D.stage ? '<span><b>Round 7</b> installed '+esc(D.installed || '')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+(D.tapestry.pending.length ? '; '+D.tapestry.pending.length+' of round 7 pending' : '')+'</span>'
  : D.stage ? '<span><b>Round 6</b> '+esc(D.stage)+'</span><span><b>Game help text</b> for '+D.dump.items+' items; '+D.dump.missing+' items of round 6 shown from the files</span>'
  : D.atlas ? '<span><b>Round 6</b> installed '+esc(D.installed || '')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+'</span>'
  : '<span><b>Round '+(D.epics ? 5 : 4)+'</b> installed 12 November 2026</span><span><b>Run in the game</b> loads without errors; help text for all '+D.dump.items+' items</span>';
if (D.balance) document.getElementById('status').innerHTML += '<span><b>Balance update</b> '+esc(D.balance.date)+', installed: <a href="#balance">wonders, capstones, replacement buildings</a></span>';
if (!D.epics) document.getElementById('only5').hidden = true;
if (!D.atlas) document.getElementById('only6').hidden = true;
if (!D.tapestry) document.getElementById('only7').hidden = true;
if (!D.crescendo) document.getElementById('only8').hidden = true;
if (!D.firmament) document.getElementById('only9').hidden = true;
if (!D.strata) document.getElementById('only10').hidden = true;
function setRF(n){
  RF = n; built = {}; evf = 'all'; eve = 'all';
  document.getElementById('only2').setAttribute('aria-pressed', String(n === 2));
  document.getElementById('only3').setAttribute('aria-pressed', String(n === 3));
  document.getElementById('only4').setAttribute('aria-pressed', String(n === 4));
  document.getElementById('only5').setAttribute('aria-pressed', String(n === 5));
  document.getElementById('only6').setAttribute('aria-pressed', String(n === 6));
  document.getElementById('only7').setAttribute('aria-pressed', String(n === 7));
  document.getElementById('only8').setAttribute('aria-pressed', String(n === 8));
  document.getElementById('only9').setAttribute('aria-pressed', String(n === 9));
  document.getElementById('only10').setAttribute('aria-pressed', String(n === 10));
  var note = '';
  if (n === 2) note = 'Showing round 2 only: '+inRound(D.buildings, 2).length+' wonders, '+inRound(D.events, 2).length+' events, '+inRound(D.units, 2).length+' units, the leaders, projects and hints.';
  if (n === 3) note = 'Showing round 3 only: '+inRound(D.buildings, 3).length+' buildings and wonders, '+plural(inRound(D.bonuses, 3).length,'trade good')+', '+plural(inRound(D.improvements, 3).length,'tile improvement')+', '+inRound(D.events, 3).length+' events, '+inRound(D.units, 3).length+' units, the guide pages, hints and great-people names.';
  if (n === 4) note = 'Showing round 4 only: '+inRound(D.buildings, 4).length+' buildings, wonders and memorials, '+plural(inRound(D.sets, 4).length,'set')+', '+inRound(D.events, 4).length+' events, '+plural(inRound(D.units, 4).length,'troupe')+', the guide pages, hints and great-people names.';
  if (n === 5 && D.epics) note = 'Showing round 5 only: '+plural(D.epics.races.length,'world race')+', '+plural(D.epics.sagas.length,'saga')+' of '+sum(D.epics.sagas, function(s){ return s.chapters.length; })+' chapters, '+inRound(D.buildings, 5).length+' trophies, relics and crowns, the guide pages, hints and great-people names.';
  if (n === 6 && D.atlas) note = 'Showing round 6 only: '+plural(D.atlas.nw.length,'natural wonder')+', '+inRound(D.buildings, 6).length+' buildings, wonders, spirits and halls, '+inRound(D.events, 6).length+' events, '+plural(inRound(D.units, 6).length,'worldship')+', '+plural(inRound(D.civs, 6).length,'civilization')+' with '+plural(inRound(D.leaders, 6).length,'leader')+', the guide pages, hints and great-people names.';
  if (n === 7 && D.tapestry) note = 'Showing round 7 only: '+plural(D.tapestry.techs.length,'technology','technologies')+' in '+D.tapestry.threads.length+' threads, '+inRound(D.buildings, 7).length+' buildings and wonders, '+D.tapestry.civics.length+' civics, '+D.tapestry.res.length+' map resources, '+inRound(D.events, 7).length+' stories, the guide pages and hints.';
  if (n === 8 && D.crescendo) note = 'Showing round 8 only: '+plural(D.crescendo.techs.length,'technology','technologies')+', '+inRound(D.buildings, 8).length+' buildings and wonders, the five destinies and the Great Filters, '+D.crescendo.civics.length+' civics, '+plural(inRound(D.units, 8).length,'unit')+', '+plural(D.crescendo.promos.length,'promotion')+', religions, corporations, '+plural(inRound(D.projects, 8).length,'project')+', '+inRound(D.events, 8).length+' events, the guide pages and hints.';
  if (n === 9 && D.firmament) note = 'Showing round 9 only: '+inRound(D.buildings, 9).length+' buildings and wonders for orbital cities, '+plural(D.firmament.charters.length,'charter')+', '+plural(D.firmament.res.length,'map resource')+' of open space with '+plural(D.firmament.impr.length,'improvement')+', '+plural(inRound(D.bonuses, 9).length,'trade good')+', the guide pages and hints.';
  if (n === 10 && D.strata) note = 'Showing round 10 only: '+plural(D.strata.counts.comp,'complementary improvement')+' ('+D.strata.counts.own+' new, '+D.strata.counts.live+' existing ones re-tagged), the solar ladder, the land-use marks, the guide pages and hints.';
  document.getElementById('only-note').textContent = note;
  paintTabs();
}
function show(name){
  if (!VIEWS.some(function(v){ return v[0]===name; })) name = 'overview';
  cur = name;
  VIEWS.forEach(function(v){
    document.getElementById('v-'+v[0]).hidden = v[0] !== name;
    var t = document.getElementById('tab-'+v[0]);
    if (v[0]===name) t.setAttribute('aria-current','page'); else t.removeAttribute('aria-current');
  });
  if (name === 'buildings'){ if (!built.buildings){ built.buildings = 1; if (!document.getElementById('f-cls').querySelectorAll('.chip').length) setupBuildings(); else renderBuildings(); } else renderBuildings(); }
  else if (!built[name]){ built[name] = 1; document.getElementById('v-'+name).innerHTML = BUILD[name](); }
  if (name === 'map') drawMap();
  var tab = document.getElementById('tab-'+name); if (tab.scrollIntoView) tab.scrollIntoView({block:'nearest', inline:'nearest'});
  if (pending){
    var el = document.getElementById(pending); pending = null;
    if (el){ var d = el.tagName === 'DETAILS' ? el : el.querySelector('details'); if (d) d.open = true; el.scrollIntoView({block:'start'}); return true; }
  }
}
paintTabs();
window.addEventListener('hashchange', function(){ var had = show(location.hash.slice(1)); if (!had) window.scrollTo(0, 0); });
document.getElementById('only2').addEventListener('click', function(){ setRF(RF === 2 ? 0 : 2); show(cur); });
document.getElementById('only3').addEventListener('click', function(){ setRF(RF === 3 ? 0 : 3); show(cur); });
document.getElementById('only4').addEventListener('click', function(){ setRF(RF === 4 ? 0 : 4); show(cur); });
document.getElementById('only5').addEventListener('click', function(){ setRF(RF === 5 ? 0 : 5); show(cur); });
document.getElementById('only6').addEventListener('click', function(){ setRF(RF === 6 ? 0 : 6); show(cur); });
document.getElementById('only7').addEventListener('click', function(){ setRF(RF === 7 ? 0 : 7); show(cur); });
document.getElementById('only8').addEventListener('click', function(){ setRF(RF === 8 ? 0 : 8); show(cur); });
document.getElementById('only9').addEventListener('click', function(){ setRF(RF === 9 ? 0 : 9); show(cur); });
document.getElementById('only10').addEventListener('click', function(){ setRF(RF === 10 ? 0 : 10); show(cur); });
document.addEventListener('click', function(e){
  var t = e.target;
  var go = t.closest && t.closest('[data-goto]'); if (go){ gotoItem(go.dataset.goto); return; }
  var sc = t.closest && t.closest('[data-scroll]'); if (sc){ var el = document.getElementById(sc.dataset.scroll); if (el) el.scrollIntoView({block:'start'}); return; }
  var off = t.closest && t.closest('[data-r2off]'); if (off){ setRF(0); show(cur); return; }
  var co = t.closest && t.closest('a.coll'); if (co){ var want = +co.dataset.r || 0; if (want !== RF) setRF(want); if (co.dataset.coll) st = {q:'', cls:'all', coll:co.dataset.coll, era:'all', sort:'era'}; if (co.getAttribute('href') === '#'+cur){ e.preventDefault(); show(cur); } return; }
  var ev = t.closest && t.closest('[data-ev]'); if (ev){ evf = ev.dataset.ev; document.getElementById('v-events').innerHTML = events(); return; }
  var lb = document.getElementById('lb');
  if (!lb.hidden){ lb.hidden = true; return; }
  if (t.tagName === 'IMG' && (t.classList.contains('zoom') || (t.parentNode && t.parentNode.classList.contains('splash')))){
    lb.querySelector('img').hidden = false; document.getElementById('lb-spr').hidden = true;
    lb.querySelector('img').src = t.currentSrc || t.src; lb.querySelector('img').alt = t.alt; lb.querySelector('p').textContent = t.dataset.cap || ''; lb.hidden = false;
  }
  /* round 6: a cell of a sheet, shown large with the same background placement */
  if (t.classList && t.classList.contains('spr') && t.classList.contains('zoom')){
    var ls = document.getElementById('lb-spr'), ar = +t.dataset.ar || 1.5;
    ls.setAttribute('style', t.getAttribute('style'));
    ls.style.width = Math.max(120, Math.min(window.innerWidth - 32, (window.innerHeight - 110) * ar, (+t.dataset.w || 720) * 1.25)) + 'px';
    ls.setAttribute('aria-label', t.getAttribute('aria-label') || '');
    ls.hidden = false; lb.querySelector('img').hidden = true; lb.querySelector('p').textContent = t.dataset.cap || ''; lb.hidden = false;
  }
});
document.addEventListener('change', function(e){
  var t = e.target;
  if (t && t.dataset && t.dataset.evera){ eve = t.value; document.getElementById('v-events').innerHTML = events(); var s = document.getElementById('ev-era'); if (s && s.focus) s.focus(); }
});
document.addEventListener('keydown', function(e){ if (e.key === 'Escape') document.getElementById('lb').hidden = true; });
document.addEventListener('toggle', function(e){
  var d = e.target; if (!d.open || !d.querySelectorAll) return;
  Array.prototype.forEach.call(d.querySelectorAll('img[data-src]'), function(im){ im.src = im.dataset.src; im.removeAttribute('data-src'); });
}, true);
show(location.hash.slice(1) || 'overview');
})();
