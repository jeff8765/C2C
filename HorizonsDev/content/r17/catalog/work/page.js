
(function(){
'use strict';
var D = JSON.parse(document.getElementById('hz-data').textContent);
if (D.cavalcade && typeof window.HZ_R14_INSTALLED === 'string') D.cavalcade.installed = window.HZ_R14_INSTALLED;
if (D.voyages && typeof window.HZ_R15_INSTALLED === 'string') D.voyages.installed = window.HZ_R15_INSTALLED;
if (D.sunward && typeof window.HZ_R16_INSTALLED === 'string') D.sunward.installed = window.HZ_R16_INSTALLED;
if (D.mosaic && typeof window.HZ_R17_INSTALLED === 'string') D.mosaic.installed = window.HZ_R17_INSTALLED;
var HUE = [22,38,54,88,132,162,186,206,226,252,282];
var CLS = {WW:'World Wonder', NW:'National Wonder', B:'Building'};
var COLL = {history:'Wonders of the ages', future:'Future wonders of Earth', legacy:'Legacy sets', ice:'Uranus and Neptune', trade:'Trade goods', habitat:'Orbital habitats', owonder:'Orbital wonders', power:'Power beaming and trade', folly:'Follies', curio:'Cabinets of curiosity', memorial:'Animal memorials', trophy:'Race trophies', relic:'Saga relics', crown:'Saga crowns', nature:'Wonders of Nature', landmark:'Landmarks', spirit:'Spirits of the Age', outbound:'Outbound wonders', worldship:'Worldship Yard and halls', thread:'Tapestry threads', reswork:'Map resource works', crescendo:'Crescendo threads', destiny:'Destinies', filter:'Great Filters', faith:'Religions', firm:'Corporations', prepared:'Preparedness', animal:'Animals', culture:'Native cultures', living:'Living worlds', almanac:'The Almanac', firmament:'Firmament: orbital buildings', charter:'Habitat charters', lodework:'Space resource works', fwonder:'Wonders of the Firmament', grandeur:'Grandeur threads', gwonder:'Wonders of every land', gfirm:'Great companies', gres:'Map resource works (round 11)', works:'Great works of the land', iceage:'Wonders of the Ice Age', epoch:'Builds of the epochs', cthread:'Cavalcade threads', cwonder:'Wonders with a date', cinfill:'Infill buildings', voyages:'The Long Voyages', sunward:'The swarm around the Sun', mosaic:'Mosaic: buildings for thin technologies'};
var RF = 0;   /* round filter: 0 shows everything, 2 to 17 only what that round added */
/* round 6: pictures cut from the sheets img/r6/*.webp. D.pics['kind:id'] = [sheet, x, y, w, h] in sheet pixels; kinds:
   p painting, g in-game screenshot, e event picture, pt portrait, f flag. The rectangle is shown as a CSS background scaled to the box. */
var PICS = D.pics || {}, SHEETS = D.sheets || {};
function IMV(f){ return (typeof HZ_IMVAR !== 'undefined' && HZ_IMVAR[f]) ? 'var('+HZ_IMVAR[f]+')' : 'url('+f+')'; }
function spr(key, cap, alt, cls){
  var p = PICS[key]; if (!p) return '';
  var s = SHEETS[p[0]], W = s[1], H = s[2], w = p[3], h = p[4];
  var px = W === w ? 0 : p[1] / (W - w) * 100, py = H === h ? 0 : p[2] / (H - h) * 100;
  return '<span class="spr zoom'+(cls ? ' '+cls : '')+'" role="img" aria-label="'+esc(alt)+'" data-cap="'+esc(cap)+'" data-ar="'+(w/h).toFixed(4)+'" data-w="'+w+'" style="background-image:'+IMV(s[0])+';background-size:'+(W/w*100).toFixed(3)+'% '+(H/h*100).toFixed(3)+'%;background-position:'+px.toFixed(4)+'% '+py.toFixed(4)+'%;aspect-ratio:'+w+'/'+h+'"></span>';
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
  return '<span class="ic" aria-hidden="true" style="width:'+size+'px;height:'+size+'px;background-image:'+IMV(D.icons.files ? D.icons.files[a] : 'img/icons.webp')+';background-size:'+(c*size)+'px auto;background-position:-'+((k%c)*size)+'px -'+(Math.floor(k/c)*size)+'px"></span>';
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
  if (g.how === 'sunward') return '<p class="grant">No city builds it: '+esc(g.rule)+' ('+esc(g.when)+').</p>';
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
  marker:'granted on a destiny\'s road', gp:'founded by a great person', unit:'founded by a unit', level:'given by its Preparedness', events:'granted by events', lesson:'learnt in a Great Filter', epilogue:'granted by an Epilogue', offer:'the answer to the Great Filters', event8:'granted by an event', sunward:'granted by the swarm around the Sun'};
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
    (b.cost < 0 ? '<div class="cost"><b>–</b><span>'+(b.grant && (b.grant.how === 'gp' || b.grant.how === 'unit') ? 'not built by cities' : b.grant && (b.grant.how === 'marker' || b.grant.how === 'level' || b.grant.how === 'sunward') ? 'granted' : 'event only')+'</span></div>' : '<div class="cost"><b>'+fmt(b.cost)+'</b><span>cost</span></div>')+'</div>'+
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
  var v8 = TPX[id] ? techView(id) : TCX[id] ? (TCX[id].r === 14 ? 'cavalcade' : TCX[id].r === 11 ? 'grandeur' : TCX[id].r === 8 ? 'crescendo' : 'tapestry') : PR8[id] ? 'promotions' : (REL8[id] || CORP8[id]) ? 'society' : IM8[id] ? 'tiles' : null;
  if (v8){
    pending = (TPX[id] ? 'tt-' : TCX[id] ? 'tc-' : PR8[id] ? 'pr-' : IM8[id] ? 'i-' : '') + id;
    var r8 = (TPX[id] || TCX[id] || PR8[id] || CORP8[id] || IM8[id] || {}).r || 8; if (RF && r8 !== RF) setRF(0);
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
  var tiles = (T7 ? [[T7.techs.length + (C8o ? C8o.techs.length : 0) + (D.grandeur ? D.grandeur.techs.length : 0) + (D.worldwright ? D.worldwright.techs.length : 0) + (D.cavalcade ? D.cavalcade.techs.length : 0) + (D.voyages ? D.voyages.techs.length : 0),'technologies woven into the tree'],[T7.civics.length + (C8o ? C8o.civics.length : 0) + (D.grandeur ? D.grandeur.civics.length : 0) + (D.cavalcade ? D.cavalcade.civics.length : 0),'civics'],[T7.res.length + (D.firmament ? D.firmament.res.length : 0) + (D.grandeur ? D.grandeur.res.length : 0),'map resources']] : []).concat(C8o ? [[C8o.destinies.length,'destinies, four of them new victories'],[C8o.promos.length + (D.grandeur ? D.grandeur.promos.length : 0),'promotions'],[C8o.rels.length + C8o.corps.length + (D.grandeur ? D.grandeur.corps.length : 0),'religions and corporations']] : []).concat(D.atlas ? [[D.atlas.nw.length,'natural wonders']] : []).concat([[ww,'World Wonders'],[nw,'National Wonders'],[bb,'ordinary buildings'],[D.bonuses.length,'trade goods'],[D.improvements.length + (D.firmament ? D.firmament.impr.length : 0) + (D.strata ? D.strata.counts.own : 0) + (D.grandeur ? D.grandeur.impr.length : 0) + (D.worldwright ? D.worldwright.canals.length : 0),'tile improvements'],[D.events.length,'events']])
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
    overview17(C)+
    overview16(C)+
    overview15(C)+
    overview14(C)+
    overview13(C)+
    overview12(C)+
    overview11(C)+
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
  if (!list.length) return (tiles8() + tiles9() + tiles10() + tiles11() + tiles12()) || noneR('The tile improvements');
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
    '<div class="tablebox"><table class="fit"><thead><tr><th>Worker</th><th class="l">Technology</th><th>Work per turn</th><th class="l">Builds it gains</th><th>Builds it already had</th><th>Limit</th></tr></thead><tbody>'+wRows+'</tbody></table></div></div>' : '')+tiles8()+tiles9()+tiles10()+tiles11()+tiles12();
}

/* ---------- events ---------- */
var EK = {chronicle:'Milestone', hazard:'Random event', wonder:'Wonder event', story:'Wonder story', age:'Spirit of the Age', report:'Report from afar', letter:'Worldship letter', tale:'Tapestry story', tale8:'Crescendo story', tale11:'Grandeur story', tale12:'Worldwright story', tale13:'Deep Time story', destiny:'Destiny', filter:'Great Filter', core:'Old Books'};
var EKP = {story:'Wonder stories', age:'Spirit of the Age', report:'Reports from afar', letter:'Worldship letters', tale:'Tapestry stories', tale8:'Crescendo stories', tale11:'Grandeur stories', tale12:'Worldwright stories', tale13:'Deep Time stories', destiny:'Destinies', filter:'Great Filters', core:'Old Books'};   /* chip labels */
var EKC = {chronicle:'NW', wonder:'WW', story:'WW', age:'NW', report:'NW', letter:'NW', tale:'WW', tale8:'WW', tale11:'WW', tale12:'WW', tale13:'WW', destiny:'NW', filter:'B', core:'B'};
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
    (t.r >= 8 ? tech8Unlocks(t) : '');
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
function techView(id){ return (typeof V15X !== 'undefined' && V15X[id]) ? 'voyages' : (typeof C14X !== 'undefined' && C14X[id]) ? 'cavalcade' : (typeof W12X !== 'undefined' && W12X[id]) ? 'worldwright' : (typeof G11X !== 'undefined' && G11X[id]) ? 'grandeur' : T8X[id] ? 'crescendo' : (TPX[id] ? 'tapestry' : null); }
function tpTech(id, n){ var v = techView(id); if (!v) return esc(n); return '<button type="button" class="linkbtn" '+(v === cur ? 'data-scroll="tt-'+id+'"' : 'data-goto="'+id+'"')+'>'+esc(n || TPX[id].n)+'</button>'; }
function tpCivic(id){ var v = TCX[id].r === 14 ? 'cavalcade' : TCX[id].r === 11 ? 'grandeur' : TCX[id].r === 8 ? 'crescendo' : 'tapestry'; return '<button type="button" class="linkbtn" '+(v === cur ? 'data-scroll="tc-'+id+'"' : 'data-goto="'+id+'"')+'>'+esc(TCX[id].n)+'</button>'; }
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
function promotionsView(){ if (RF === 11) return promotions11() || noneR('The promotions'); return promotions8() + (RF ? '' : promotions11()); }
function promotions8(){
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
function societyView(){ if (RF === 11) return society11() || noneR('Faith and society'); return society8() + (RF ? '' : society11()); }
function society8(){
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
  return '<span class="ic" aria-hidden="true" style="width:'+size+'px;height:'+size+'px;background-image:'+IMV(s[0])+';background-size:'+(s[1]*k)+'px '+(s[2]*k)+'px;background-position:-'+(p[1]*k)+'px -'+(p[2]*k)+'px"></span>';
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
/* ---------- grandeur (round 11) ---------- */
/* Round 11 "Grandeur": D.grandeur, read by build_r11.py (with build_data.py) from the round's files. Its buildings are cards
   of D.buildings (round 11), its units cards of D.units, its projects cards of D.projects, its stories cards of D.events,
   its guide pages pages of D.pages; its technologies and civics use the cards of rounds 7 and 8 (techCard, civicCard), its
   promotions join the Promotions view, its corporations Faith and society, its improvements the Tiles view. This tab shows
   the round as a whole: the threads, the regional wonders, units, civics and ladders, projects, firms, resources, stories,
   re-homes, Ages of Glory and the surveyors, the counts and what the bench saw. Spliced into template.html by splice_r11.py. */
var G11 = D.grandeur || null;
var G11X = {}, G11T = {}, G11R = {}, G11I = {};
if (G11){
  G11.techs.forEach(function(t){ G11X[t.id] = t; TPX[t.id] = t; });
  G11.civics.forEach(function(c){ TCX[c.id] = c; });
  G11.promos.forEach(function(p){ PR8[p.id] = p; });
  G11.plines.forEach(function(l){ PL8[l.id] = l; });
  G11.corps.forEach(function(x){ CORP8[x.id] = x; });
  G11.impr.forEach(function(x){ IM8[x.id] = x; G11I[x.id] = x; });
  G11.threads.forEach(function(th){ G11T[th.id] = th; TP_CAP[th.id] = th.cap; });
  G11.res.forEach(function(x){ G11R[x.id] = x; });
}
function g11yr(v){ return v[0]+' / '+v[1]; }
function g11cm(v){ return c3(v); }
var G11NUM = {'Strength':1,'Moves':1,'Cost':1,'Investment':1,'Value / target':1,'Gold':1,'Research':1,'Culture':1,'Espionage':1,'Technologies':1,'On this page':1,'Decision 28':1,'Buildings':1,'of them WW':1,'NW':1,'Units':1,'Rung':0};
function g11table(head, rows){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h){ return '<th'+(G11NUM[h] ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>'; }
function g11pct(v){ return v ? signed(v)+'%' : '0'; }
function g11b(id){ return BIX[id] ? blink(id) : esc(id); }
function g11sp(x){ return x.gl && PICS['gl:'+x.gl] ? spr('gl:'+x.gl, x.n+' (map sign)', 'Map sign of '+x.n, 'glyph') : ''; }
function g11upkeep(c){ return (c.up ? esc(c.up) : 'no upkeep')+', '+(c.anarchy ? plural(c.anarchy,'turn')+' of anarchy' : 'no anarchy'); }
function g11sec(id, title, lead, body){ return '<div class="sec" id="'+id+'"><h2>'+title+'</h2>'+(lead ? '<p class="lead">'+lead+'</p>' : '')+body+'</div>'; }
/* one row per unit: icon, link to its card, kind, technology, strength / moves / cost, upgrades */
function g11unitRow(id){
  var u = UIX[id]; if (!u) return '';
  var st = {}; u.stats.forEach(function(s){ st[s[0]] = s[1]; });
  return '<tr>'+tc('Unit', icon(u.ic,24)+' '+ilink(id, u.n), 'wrap-cell')+tc('Kind', esc(u.kind), 'wrap-cell')+tc('Technology', esc(u.tech || '–')+(u.era !== null ? '<small>'+D.eras[u.era]+'</small>' : ''), 'wrap-cell')+
    tc('Strength', st.Strength || (st['Air strength'] ? st['Air strength']+' (air)' : '–'))+tc('Moves', st.Moves || '–')+tc('Cost', st.Cost || '–')+
    tc('Upgrades', (u.from && u.from.length ? 'from '+esc(u.from.join(', ')) : '')+(u.from && u.from.length && u.up.length ? '; ' : '')+(u.up.length ? 'to '+esc(u.up.join(', ')) : (u.from && u.from.length ? '' : '–')), 'wrap-cell')+'</tr>';
}
function g11unitTable(ids){ return ids.length ? g11table(['Unit','Kind','Technology','Strength','Moves','Cost','Upgrades'], ids.map(g11unitRow)) : ''; }
function g11wonderRow(id){
  var b = BIX[id]; if (!b) return '';
  var what = esc(b.eff.join('; '));
  return '<tr>'+tc('Wonder', icon(b.ic,24)+' '+blink(id)+(b.cls === 'NW' ? ' <span class="tag tag-NW">National</span>' : ''), 'wrap-cell')+tc('Technology', esc(b.tech || '–')+(b.era !== null ? '<small>'+D.eras[b.era]+'</small>' : ''), 'wrap-cell')+
    tc('Cost', fmt(b.cost))+tc('What it gives', what || '–', 'wrap-cell')+'</tr>';
}
function g11civRow(c, i){
  return '<tr id="tc-'+c.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))">'+tc('Rung', String(i))+tc('Civic', icon(c.ic,24)+' '+esc(c.n), 'wrap-cell')+tc('Technology', (c.tech ? tpTech(c.tech, c.techN) : 'none')+(c.col !== null ? '<small>column '+c.col+'</small>' : ''), 'wrap-cell')+
    tc('Cost to run', g11upkeep(c), 'wrap-cell')+tc('Effects', esc(c.eff.join('; ')) || 'No effect', 'wrap-cell')+'</tr>';
}
function g11ladder(cat){
  var cs = cat.civics.map(function(id){ return TCX[id]; });
  return '<div class="civcat"><h3>'+esc(cat.n)+' <span class="tag tag-new">New category</span></h3>'+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">'+plural(cs.length,'civic')+' in the order of their technologies'+(cat.def ? ': every civilization starts with '+esc(TCX[cat.def].n)+', which needs no technology (a game begun before the round receives it on loading); the last rung comes with '+esc(cs[cs.length-1].techN || '')+' (column '+cs[cs.length-1].col+')' : '')+'.</p>'+
    g11table(['Rung','Civic','Technology','Cost to run','Effects'], cs.map(function(c, i){ return g11civRow(c, i + 1); }))+'</div>';
}
function g11language(){
  var L = G11.ladder, n = 0;
  var rows = L.map(function(x){
    var rung = x.tech ? String(++n) : '–';
    var c = TCX[x.id];
    var what = x.state === 'new' ? '<span class="tag tag-new">New in round 11</span>' : x.state === 'v2 at the install' ? 'the install raises it (the files still say '+g11yr(x.now)+')' : x.state === 'v2' ? 'raised with the round (gold / research were '+g11yr(x.was)+')' : 'unchanged';
    var own = c && c.r === 11;
    return '<tr'+(own ? ' id="tc-'+x.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"' : '')+'>'+tc('Rung', rung)+tc('Civic', (c && !own ? tpCivic(x.id) : esc(x.n)), 'wrap-cell')+tc('Technology', (x.tech ? tpTech(x.tech, x.techN) : 'none')+(x.tech ? '<small>column '+x.col+'</small>' : ''), 'wrap-cell')+
      tc('Gold', g11pct(x.cm[0]))+tc('Research', g11pct(x.cm[1]))+tc('Culture', g11pct(x.cm[2]))+tc('Espionage', g11pct(x.cm[3]))+tc('', what, 'wrap-cell')+'</tr>';
  });
  return '<div class="civcat"><h3>Language</h3><p class="muted" style="font-size:.9rem;max-width:80ch">The ladder as the round leaves it: every rung, the old ones and the new, gives more gold and research than the one before it, so that a later language is always a win. The numbers are the percent the civic adds to gold, research, culture and espionage in every city. '+G11.ladder.filter(function(x){ return x.state === 'v2'; }).length+' older rungs were raised with the round; "were" gives their gold and research under the ladder\'s first version (installed 28 November 2026). The rungs are ordered by the column of their technology; all numbers are read from the installed files.</p>'+
    g11table(['Rung','Civic','Technology','Gold','Research','Culture','Espionage',''], rows)+'</div>';
}
function g11thread(th){
  var cap = BIX[th.cap], C = G11.caps.filter(function(c){ return c.id === th.cap; })[0], tr = PR8[th.trad];
  var us = th.units.length ? '<span class="src">Units of the thread</span>'+g11unitTable(th.units) : '';
  var mv = Object.keys(th.moved).map(function(k){ return plural(th.moved[k], k); });
  return '<div class="sec thread" id="g11-'+th.id+'"><div class="thread-h"><h2>'+esc(th.n)+'</h2><span class="muted">'+esc(th.scope)+'</span></div>'+
    '<p class="lead">'+plural(th.techs.length,'technology','technologies')+' from column '+th.col0+' ('+D.eras[th.era0]+') to column '+th.col1+' ('+D.eras[th.era1]+'); '+plural(th.nB,'building')+(th.space.length ? ' ('+th.space.length+' of them for orbital cities)' : '')+', '+plural(th.nWW,'World Wonder')+(th.nNW ? ', '+plural(th.nNW,'other National Wonder') : '')+' and the capstone '+blink(th.cap)+
      (th.units.length ? '; '+plural(th.units.length,'unit') : '')+'.'+(mv.length ? ' Moved onto its technologies: '+listAnd(mv)+' that existed before.' : '')+'</p>'+
    '<div class="mini" style="max-width:80ch"><b>The capstone and its tradition</b><p style="font-size:.9rem">'+blink(th.cap)+' ('+fmt(cap.cost)+' hammers, on '+tpTech(C.tech, TPX[C.tech] ? TPX[C.tech].n : '')+')'+(C.need.length ? ' needs '+listAnd(C.need.map(function(x){ return x.k+' × '+g11b(x.id); }))+' in the empire' : '')+'. Built, it proclaims the Age of '+esc(th.n.replace(/^The /, 'the '))+' (a golden age; see Ages of Glory under The round) and gives its city\'s new units the tradition <button type="button" class="linkbtn" data-goto="'+th.trad+'">'+esc(tr ? tr.n : th.trad)+'</button>'+(tr && tr.eff.length ? ': '+esc(tr.eff.join(', ')) : '')+'.</p></div>'+
    '<div class="techs">'+th.techs.map(function(id){ return techCard(G11X[id]); }).join('')+'</div>'+us+'</div>';
}
function g11resCard(x){
  var w = x.works.map(function(m){ return '<li>'+(G11I[m.id] ? ilink(m.id, m.n) : esc(m.n))+': '+(m.y.some(Boolean) ? ywords(m.y) : 'no extra yield')+(m.trade ? '' : ' (does not connect it for trade)')+'</li>'; }).join('');
  var where = x.terr.slice(); if (x.feat.length) where.push(listOr(x.feat)+(x.ft.length ? ' on '+listOr(x.ft) : ''));
  var relief = [x.hills ? 'hills' : '', x.flat ? 'flat land' : ''].filter(Boolean);
  var kv = '<dt>Lies on</dt><dd>'+esc(where.join('; ') || 'any land')+(relief.length ? '; '+esc(listOr(relief)) : '')+(x.coast ? '; by the coast only' : '')+(x.lat ? '; latitude '+x.lat[0]+' to '+x.lat[1] : '')+'</dd>'+
    '<dt>Seen</dt><dd>with '+tpTech(x.reveal, x.revealN)+'</dd><dt>Traded</dt><dd>with '+tpTech(x.trade, x.tradeN)+'</dd><dt>Plot yield</dt><dd>'+yieldChips(x.y)+'</dd>'+
    ((x.health || x.happy) ? '<dt>For cities it supplies</dt><dd>'+[x.health ? signed(x.health)+' health' : '', x.happy ? signed(x.happy)+' happiness' : ''].filter(Boolean).join(', ')+'</dd>' : '')+
    (w ? '<dt>Worked by</dt><dd><ul>'+w+'</ul></dd>' : '')+(x.b.length ? '<dt>Buildings</dt><dd>'+listAnd(x.b.map(g11b))+'</dd>' : '')+
    (x.corp.length ? '<dt>Consumed by</dt><dd>'+listAnd(x.corp.map(function(id){ return ilink(id, CORP8[id].n); }))+'</dd>' : '');
  return '<article class="card" id="g11r-'+x.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(x.ic,56)+'<div class="card-t"><h3>'+esc(x.n)+'</h3><div class="meta"><span class="tag tag-B">Map resource</span>'+newtag(x)+era(x.era)+'</div></div>'+g11sp(x)+'</div>'+
    (x.game ? '<span class="src">In the game</span>'+x.game : '')+'<dl class="kv">'+kv+'</dl><details><summary>Civilopedia</summary><div class="pedia">'+x.pedia+'</div></details></article>';
}
function g11imprCard(m, pre){
  var BX = {}; G11.builds.forEach(function(b){ BX[b.id] = b; });
  var later = m.techy.map(function(t){ return '<li>'+esc(ywords(t.y))+' more once '+esc(t.tech)+' is known</li>'; }).join('');
  var b = m.builds.map(function(id){ var x = BX[id]; return esc(x.n)+': '+fmt(x.work)+' work'+(x.gold ? ' and '+fmt(x.gold)+' gold' : '')+', from '+esc(x.tech)+(x.obs ? ' until '+esc(x.obs) : ''); });
  return '<div class="mini" id="'+pre+m.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(m.ic,40)+'<div class="card-t"><b>'+esc(m.n)+'</b><div class="meta"><span class="tag tag-B">Tile improvement</span>'+newtag(m)+era(m.era)+'<span>'+esc(m.tech)+' (column '+m.col+')</span></div></div></div>'+
    (m.game ? '<span class="src">In the game</span>'+m.game : '')+
    '<dl class="kv"><dt>Where</dt><dd>'+esc(listOr(m.where) || 'see the rules')+(m.rules.length ? '; '+esc(m.rules.join('; ')) : '')+'</dd><dt>Its yield</dt><dd>'+yieldChips(m.y)+'</dd>'+(later ? '<dt>Later</dt><dd><ul>'+later+'</ul></dd>' : '')+
    (m.works.length ? '<dt>Works</dt><dd>'+listAnd(m.works.map(function(r){ return G11R[r.id] ? '<button type="button" class="linkbtn" data-goto="'+r.id+'">'+esc(r.n)+'</button>' : esc(r.n); }))+'</dd>' : '')+
    (m.marks.length ? '<dt>Land use</dt><dd>'+esc(m.marks.join(', '))+'</dd>' : '')+(m.health ? '<dt>Health</dt><dd>'+signed(m.health)+' per 100 tiles, for the city that works it</dd>' : '')+
    (m.defence ? '<dt>Defence</dt><dd>'+signed(m.defence)+'%</dd>' : '')+(m.airdef ? '<dt>Air defence</dt><dd>'+signed(m.airdef)+'%</dd>' : '')+
    '<dt>Built with</dt><dd>'+esc(b.join('; '))+'; by '+esc(listAnd(m.by))+'</dd>'+(m.pillage ? '<dt>Pillage</dt><dd>'+fmt(m.pillage)+' gold</dd>' : '')+'</dl>'+
    '<details><summary>Civilopedia</summary><div class="pedia">'+m.pedia+'</div></details></div>';
}
function g11corpCard(c){
  var y = ywords(c.yld);
  var kv = '<dt>Technology</dt><dd>'+(c.tech ? tpTech(c.tech, c.techN) : 'none')+'</dd><dt>Headquarters</dt><dd>'+listAnd(c.hq.map(blink))+(c.founders.length ? ', founded by '+esc(listOr(c.founders)) : '')+'</dd>'+
    '<dt>Consumes</dt><dd>'+esc(listOr(c.needs))+'</dd><dt>Each resource consumed</dt><dd>'+c3(c.com.map(function(v){ return v / 100; }))+(y ? ', '+y : '')+'</dd>'+
    (c.makes ? '<dt>Produces</dt><dd>'+esc(c.makes)+'</dd>' : '')+'<dt>Headquarters earns</dt><dd>'+c3(c.hqc)+' for every city with it</dd>'+
    ((c.happy || c.health) ? '<dt>In its cities</dt><dd>'+[c.happy ? signed(c.happy)+' happiness' : '', c.health ? signed(c.health)+' health' : ''].filter(Boolean).join(', ')+'</dd>' : '')+
    (c.mil ? '<dt>Military production</dt><dd>'+signed(c.mil)+'% in its cities</dd>' : '')+
    '<dt>Maintenance</dt><dd>'+fmt(c.maint)+'</dd>'+(c.b.length ? '<dt>Buildings</dt><dd>'+listAnd(c.b.map(blink))+'</dd>' : '')+(c.u.length ? '<dt>Units</dt><dd>'+listAnd(c.u.map(function(id){ return ulink(id); }))+'</dd>' : '');
  return '<article class="card" id="'+c.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(c.ic,56)+'<div class="card-t"><h3>'+esc(c.n)+'</h3><div class="meta"><span class="tag tag-NW">Corporation</span>'+newtag(c)+(c.era !== null ? era(c.era) : '')+'</div></div>'+c8Glyph(c)+'</div>'+
    (c.game ? '<span class="src">In the game</span>'+c.game : '')+'<dl class="kv">'+kv+'</dl><details><summary>Civilopedia</summary><div class="pedia">'+c.pedia+'</div></details></article>';
}
function g11shots(){
  return G11.shots.filter(function(s){ return PICS['g:'+s.id]; }).map(function(s){ return '<figure>'+spr('g:'+s.id, s.cap, s.cap)+'<figcaption>'+esc(s.cap)+'</figcaption></figure>'; }).join('');
}
function grandeurView(){
  if (!G11) return '';
  if (RF && RF !== 11) return '<div class="empty"><p>The Grandeur is new in round 11.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = G11.counts, W = G11.weave, B = G11.bench, A = G11.ages, S = G11.survey;
  var tiles = [[W.n,'technologies in '+G11.threads.length+' threads'],[C.buildings,'buildings: '+C.WW+' World Wonders, '+C.caps+' capstones, '+C.NW+' other National Wonders, '+C.B+' ordinary, '+C.hq+' headquarters'],
    [C.units,'units of every age'],[C.civics,'civics, '+C.cats+' new categories'],[C.promos,'promotions, '+C.caps+' of them traditions'],[C.projects,'projects and '+plural(C.corps,'corporation')],[C.res,'map resources and '+plural(C.impr,'improvement')],[C.stories,'true stories; '+C.rehomes+' re-homes']];
  var toc = [['g11-round','The round'],['g11-game','In the game'],['g11-threads','Threads'],['g11-caps','Capstones'],['g11-wonders','Regional wonders'],['g11-units','Units'],['g11-promos','Promotions'],['g11-civics','Civics'],
    ['g11-projects','Projects'],['g11-corps','Corporations'],['g11-res','Resources'],['g11-stories','Stories'],['g11-moved','Re-homes'],['g11-old','A running game'],['g11-counts','Counts']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var thToc = G11.threads.map(function(th){ return '<button type="button" class="chip" data-scroll="g11-'+th.id+'">'+esc(th.n)+'</button>'; }).join('');
  var first = W.firstTechs.map(function(id){ return tpTech(id, G11X[id].n); });
  var eraRows = Object.keys(W.eras).map(function(e){ return '<tr>'+tc('Era', esc(e))+tc('Technologies', fmt(W.eras[e]))+'</tr>'; });
  var status = '<p class="pend"><b>'+(G11.installed ? 'Round 11 installed '+esc(G11.installed) : 'Round 11 - written, reviewed and tested in the game; not yet installed')+'.</b> No help text of the game was written for this round yet: every effect on this tab and on the round\'s cards is worded from the files (help text from the files, not from the game).'+
    (G11.source === 'staged' ? ' Read from the round\'s staged files, as the install puts them in.' : '')+(G11.guide && PGX[G11.guide] ? ' The game explains the round in its own Civilopedia pages, starting with '+ilink(G11.guide, PGX[G11.guide].t)+'.' : '')+'</p>';
  // the round
  var round = g11sec('g11-round', 'The round',
    'The eleventh round is the biggest yet: a third weave of technologies, larger than rounds 7 and 8, and for the first time whole armies of units, a wonder for every land and age, and three new fields of civics. It starts where the player\'s game stood when it was written: nothing of the round sits at a technology of column '+W.cutoff+' or earlier, and the first round-11 technologies stand in column '+W.first+' ('+listAnd(first)+').',
    '<div class="tech-grid"><div><span class="src">The weave</span><p style="font-size:.92rem;max-width:80ch">'+fmt(W.n)+' technologies, each woven into the tree with older technologies before it; '+fmt(W.changed)+' existing technologies now need one of them, and the tree grows by '+W.newCols+' columns to '+W.cols+'. A round-11 technology costs what the technologies of its column cost (the bench found exactly that in the player\'s game: '+esc(B.col33)+' research for each of column 33\'s). Columns on this tab are those of the round-11 tree.</p></div>'+
      '<div>'+g11table(['Era','Technologies'], eraRows)+'</div></div>'+
    '<div class="tech-grid"><div><span class="src">Ages of Glory</span><p style="font-size:.92rem;max-width:80ch">Every thread capstone of rounds 7, 8 and 11 ('+A.n+' of them: '+listAnd(Object.keys(A.by).map(function(r){ return A.by[r]+' of round '+r; }))+') proclaims an Age when it is built: a golden age for its builder of a '+(A.divisor === 3 ? 'third' : '1/'+A.divisor)+' of the builder\'s own golden-age length, at least '+plural(A.min,'turn')+' (a running golden age is lengthened by as much), and a message to every civilization that has met the builder. One Age per turn at most; no popup. A capstone built before the round was installed is proclaimed once, on its own turn.</p></div>'+
      '<div><span class="src">The surveyors\' question</span><p style="font-size:.92rem;max-width:80ch">A map made before this round has none of the '+S.n+' new map resources. Once per game, while at least '+plural(S.ask,'of them')+' has no copy, a human player is asked whether surveyors may look for them; computer players get theirs without a question. See <button type="button" class="linkbtn" data-scroll="g11-old">A running game</button>.</p></div></div>');
  // in the game
  var game = g11sec('g11-game', 'In the game', 'The bench played the round as a test stage before the install, in '+B.runs+' runs without a Python error: all '+fmt(B.types)+' round-11 Types exist in the game, the tree in the game is the weave\'s, last column '+B.lastCol+'; '+B.trad[0]+' of '+B.trad[1]+' capstones give their tradition; the '+B.stories[0]+' story checks passed. The player\'s save took about '+fmt(B.saveMB - B.saveMB0)+' MB more memory ('+fmt(B.saveMB)+' MB), leaving a margin of about '+fmt(B.margin)+' MB. In a late-start game the computer players climbed the new ladders: Language to rung '+B.ai.lang[0]+'-'+B.ai.lang[1]+', Family to '+B.ai.family+', Urbanism to '+B.ai.urb[0]+'-'+B.ai.urb[1]+', Doctrine to '+B.ai.doctrine+'.',
    '<div class="gal">'+g11shots()+'</div><p class="muted" style="font-size:.9rem;max-width:80ch">Taken by the test bench on 28-29 November 2026 with round 11 as a test stage. Still owed by hand: '+esc(B.owed)+'.</p>');
  // threads
  var threads = '<div class="sec" id="g11-threads"><h2>The thirty threads</h2><p class="lead">Each thread follows one part of life from history to a city in space: its technologies in the order of the tree (each with what it needs, what now needs it, its quotation and what it unlocks), its buildings, World Wonders, the capstone that crowns it, and the units its technologies produced.</p>'+
    '<div class="controls"><div class="row"><span class="label">Thread</span><div class="toc">'+thToc+'</div></div></div></div>'+G11.threads.map(g11thread).join('');
  // capstones
  var crow = G11.caps.map(function(c){ var th = G11T[c.th];
    return '<tr>'+tc('Thread', '<button type="button" class="linkbtn" data-scroll="g11-'+c.th+'">'+esc(th.n)+'</button>', 'wrap-cell')+tc('Capstone', icon(BIX[c.id].ic,24)+' '+blink(c.id), 'wrap-cell')+tc('Technology', tpTech(c.tech, TPX[c.tech].n)+'<small>column '+c.col+'</small>', 'wrap-cell')+
      tc('Cost', fmt(c.cost))+tc('Needs', c.need.length ? listAnd(c.need.map(function(x){ return x.k+' × '+g11b(x.id); })) : '–', 'wrap-cell')+tc('Investment', fmt(c.inv))+tc('Value / target', c.value.toFixed(1)+' / '+c.target.toFixed(1)+'<small>'+c.ratio.toFixed(2)+'</small>')+
      tc('Tradition', '<button type="button" class="linkbtn" data-goto="'+c.trad+'">'+esc(PR8[c.trad].n)+'</button>', 'wrap-cell')+'</tr>'; });
  var caps = g11sec('g11-caps', 'Capstones and traditions', 'One rule for all thirty: a capstone is worth 1.5 times its unlock investment (its own cost plus the buildings it needs in the empire) in the value of World Wonders of its era. "Value / target" is that measure as the round\'s review computed it; every capstone is within 5 percent. Each never goes obsolete, proclaims an Age, and gives its tradition to every unit trained in its city.', g11table(['Thread','Capstone','Technology','Cost','Needs','Investment','Value / target','Tradition'], crow));
  // regional wonders
  var regions = G11.regions.map(function(r){
    var ids = r.ids.slice().sort(function(a, b){ return (BIX[a].tx || 0) - (BIX[b].tx || 0); });
    var ww = ids.filter(function(id){ return BIX[id].cls === 'WW'; }), nw = ids.filter(function(id){ return BIX[id].cls !== 'WW'; });
    return '<div class="civcat"><h3>'+esc(_cap(r.n))+'</h3><p class="muted" style="font-size:.9rem">'+plural(ww.length,'World Wonder')+', '+plural(nw.length,'National Wonder')+'. Every card is in the Buildings view (collection "Wonders of every land").</p>'+g11table(['Wonder','Technology','Cost','What it gives'], ww.concat(nw).map(g11wonderRow))+'</div>';
  }).join('');
  var wonders = g11sec('g11-wonders', 'Wonders of every land', 'Real works, region by region, for the ages and fields where the game had few wonders. Space wonders are megastructures from real proposals.', regions);
  // units
  var ugs = G11.ugroups.map(function(g){ return '<div class="civcat"><h3>'+esc(_cap(g.n))+'</h3>'+g11unitTable(g.ids.slice().sort(function(a, b){ return (UIX[a].tx || 0) - (UIX[b].tx || 0); }))+'</div>'; }).join('');
  var lines = G11.ulines.map(function(l){ return '<div class="flow">'+l.edges.map(function(e){ return (UIX[e[0]] ? ilink(e[0], l.names[e[0]]) : esc(l.names[e[0]]))+'<i>→</i>'+(UIX[e[1]] ? ilink(e[1], l.names[e[1]]) : esc(l.names[e[1]])); }).join('<i>·</i>')+'</div>'; }).join('');
  var nThreadUnits = sum(G11.threads, function(t){ return t.units.length; });
  var units = g11sec('g11-units', 'Units', plural(C.units,'unit')+': lines by age, famous regiments and mercenary companies (each one of a kind in the world), ships and aircraft of every age, and '+nThreadUnits+' units of the threads (listed with their thread above). A round-11 unit never hides an older one before its time: a unit leaves the build list only once all its upgrade targets can be built, and the bench swept every column for that.', ugs+'<h3>Upgrade lines</h3><p class="muted" style="font-size:.9rem;max-width:80ch">Each arrow is an upgrade a unit may take: the round\'s own, and those that lead units of the mod or of earlier rounds to a round-11 unit.</p>'+lines);
  // promotions
  var trads = G11.promos.filter(function(p){ return p.by.length; }), rest = G11.promos.filter(function(p){ return !p.by.length; });
  var promos = g11sec('g11-promos', 'Promotions', plural(trads.length,'tradition')+', one for each thread, given by its capstone to the units trained in its city, and '+plural(rest.length,'promotion')+' in '+plural(G11.plines.length,'new line')+' and on their own. They are on the Promotions tab too.',
    ('<h3>Traditions</h3><div class="minis">'+trads.map(promoMini).join('')+'</div><h3>Lines and other promotions</h3><div class="minis">'+rest.map(promoMini).join('')+'</div>').replace(/ id="pr-/g, ' id="g11pr-'));
  // civics
  var newCats = G11.cats.filter(function(c){ return c.new; });
  var others = G11.civics.filter(function(c){ return !newCats.some(function(k){ return k.id === c.cat; }) && c.cat !== 'CIVICOPTION_LANGUAGE'; });
  var lang = G11.civics.filter(function(c){ return c.cat === 'CIVICOPTION_LANGUAGE'; });
  var civics = g11sec('g11-civics', 'Civics', plural(C.civics,'civic')+': three new categories with eleven rungs each, Family, Urbanism and Doctrine; '+plural(lang.length,'new rung')+' on the language ladder, which the round also re-spaces; and '+plural(others.length,'civic')+' in categories that existed. In the new categories a later rung is always a win over an earlier one, for a small empire and for a large one.',
    g11language()+newCats.map(g11ladder).join('')+'<div class="civcat"><h3>New civics in existing categories</h3><div class="minis">'+others.map(civicCard).join('')+'</div></div>');
  // projects
  var pj = inRound(D.projects, 11);
  var prow = pj.map(function(p){ return '<tr>'+tc('Project', icon(p.ic,24)+' '+plink(p.id), 'wrap-cell')+tc('Technology', esc(p.tech)+'<small>'+D.eras[p.era]+'</small>', 'wrap-cell')+tc('Cost', fmt(p.cost))+tc('Who', p.scope === 'world' ? 'one in the world' : p.scope === 'team' ? 'each team once' : 'any')+tc('What it gives', esc(p.eff.concat(p.notes).join('; ')), 'wrap-cell')+'</tr>'; });
  var projects = g11sec('g11-projects', 'Projects', plural(pj.length,'project')+' of all ages. Three are second stages that open once anyone in the world has completed the first. Their cards are in the Projects view.', g11table(['Project','Technology','Cost','Who','What it gives'], prow));
  var corps = g11sec('g11-corps', 'Corporations', plural(G11.corps.length,'great company','great companies')+' of history, each founded by a great person who builds its headquarters, spread by its executives, and consuming resources of the map. They are on the Faith and society tab too.', '<div class="grid wide">'+G11.corps.map(function(c){ return g11corpCard(c).replace(' id="'+c.id+'"', ' id="g11c-'+c.id+'"'); }).join('')+'</div>');
  var res = g11sec('g11-res', 'Map resources and improvements', plural(G11.res.length,'map resource')+' with their own signs in the game\'s font, worked by improvements of the mod (whose entries the round extends) and by its own; and '+plural(G11.impr.length,'new improvement')+', each the main improvement of its tile. Workers of the mod and of the round gain their builds.',
    '<div class="grid wide">'+G11.res.map(g11resCard).join('')+'</div><h3>Improvements</h3><div class="minis">'+G11.impr.map(function(m){ return g11imprCard(m, 'g11i-'); }).join('')+'</div>'+
    (G11.impLive.length ? '<p class="muted" style="font-size:.9rem;max-width:80ch">Improvements of the mod that now also work the new resources: '+esc(listAnd(G11.impLive.map(function(x){ return x.n; })))+'.</p>' : ''));
  var st = G11.stories.map(function(s){
    var list = s.ids.map(function(id){ var e = EVX[id]; return '<li>'+ilink(id, e.title)+' <small class="muted">'+esc(TPX[e.pace.tech] ? TPX[e.pace.tech].n : '')+', '+esc((G11T[e.pace.thread] || {}).n || '')+'</small></li>'; }).join('');
    var e0 = EVX[s.ids[0]];
    return '<div class="mini"><b>'+(e0.era !== null ? era(e0.era) : 'Era '+s.era)+'</b><p class="muted" style="font-size:.86rem">'+plural(s.ids.length,'story','stories')+', at most one every '+e0.pace.spacing+' turns; a full round every '+e0.pace.period+' turns.</p><ul class="moved">'+list+'</ul></div>';
  }).join('');
  var stories = g11sec('g11-stories', 'Stories', plural(C.stories,'true story','true stories')+', two for each thread: a moment a new technology changed somebody\'s life. A story comes once to each civilization, after it learns the story\'s technology, in one of its cities; the six stories of an era take turns, on turns that the stories of rounds 7 and 8 never use. Each has its card on the Events tab.', '<div class="minis">'+st+'</div>');
  var byNew = {}, order = [];
  G11.rehomes.forEach(function(m){ if (!byNew[m.new]){ byNew[m.new] = []; order.push(m.new); } byNew[m.new].push(m); });
  var moved = order.map(function(t){ return '<li>'+tpTech(t, byNew[t][0].newN)+' <small class="muted">column '+byNew[t][0].newCol+'</small>: '+listAnd(byNew[t].map(function(m){ return (m.own && (BIX[m.id] || UIX[m.id]) ? ilink(m.id, m.n) : esc(m.n))+' <small class="muted">(was '+esc(m.old)+(m.oldCol ? ', column '+m.oldCol : '')+(m.own ? '; Horizons, round '+m.r : '')+')</small>'; }))+'</li>'; }).join('');
  var rehomes = g11sec('g11-moved', 'Re-homes', plural(G11.rehomes.length,'building or unit','buildings and units')+' that existed before now come with the round-11 technology they belong to. Only things the player\'s game could not yet build were moved (their technology lies after column '+W.cutoff+'); nothing is taken away.', '<ul class="moved">'+moved+'</ul>');
  var old = g11sec('g11-old', 'A running game', 'The round was made for a game in progress. Loaded with the round, a saved game asks once whether the modifiers should be recalculated; the answer is yes (in the bench\'s copy of the player\'s game research went from +'+B.recalc[0]+' to +'+B.recalc[2]+' and gold from +'+B.recalc[1]+' to +'+B.recalc[3]+' a turn). The new technologies wait in columns the game has not reached; every civilization starts on the first rung of each new civic category.',
    '<div class="ev'+(S.art && PICS['e:'+S.art] ? '' : ' noimg')+'">'+(S.art ? pic('e', S.art, 'The surveyors', 'Picture of the surveyors\' question', 256, 256) : '')+'<div class="ev-body"><h3>The surveyors</h3>'+
      '<p style="max-width:80ch">A new map places the '+S.n+' resources by itself. A game begun before the round has none: once its civilization knows a technology of column 25 or later, the map is read a slice of '+fmt(S.chunk)+' plots a turn, and then, once per game, a human player is asked:</p><p class="quote">'+S.q+'</p>'+
      '<ol class="choices">'+S.c.map(function(c){ return '<li><b>'+c.t+'</b></li>'; }).join('')+'</ol>'+
      '<p class="muted" style="font-size:.9rem;max-width:80ch">After a yes, one deposit a turn in the whole game: first, for each human player, one copy of each resource in the work radius of their cities on the turn their team can see it (if they have none and there is ground); then one copy on each land mass or body of water of at least '+S.area+' plots; then copies up to the count a new map of this size would have. Never under a resource, an improvement or a city. "Not now" places nothing, ever. A game without a human seat places without asking.</p></div></div>');
  // counts
  var ck = [['techs','Technologies'],['buildings','Buildings'],['WW','World Wonders'],['caps','Capstones'],['NW','Other National Wonders'],['B','Ordinary buildings'],['hq','Headquarters'],['units','Units'],['promos','Promotions'],['civics','Civics'],['stories','Stories'],['projects','Projects'],['corps','Corporations'],['res','Map resources'],['impr','Improvements'],['rehomes','Re-homes']];
  var krow = ck.map(function(k){ return '<tr>'+tc('', k[1])+tc('On this page', fmt(C[k[0]]))+tc('Decision 28', fmt(C.d28[k[0]]))+tc('', C[k[0]] === C.d28[k[0]] ? 'same' : '<b>differs</b>')+'</tr>'; });
  var brow = G11.batches.map(function(b){ var c = C.batch[b.k];
    return '<tr>'+tc('Batch', esc(b.k), '')+tc('What', esc(_cap(b.n)), 'wrap-cell')+tc('Buildings', c.b ? fmt(c.b) : '–')+tc('of them WW', c.WW ? fmt(c.WW) : '–')+tc('NW', c.NW ? fmt(c.NW) : '–')+tc('Units', c.u ? fmt(c.u) : '–')+'</tr>'; });
  var counts = g11sec('g11-counts', 'Counts', 'Every number counted from the files by the page\'s builder, against the round as staged (decision 28 of the round\'s papers). The round also adds '+plural(C.pages,'guide page')+' and '+plural(C.hints,'hint')+'.',
    g11table(['','On this page','Decision 28',''], krow)+g11table(['Batch','What','Buildings','of them WW','NW','Units'], brow));
  return '<p class="lead">Round 11 answers the player\'s brief: "Let\'s build an update greater than any so far!" It weaves '+W.n+' technologies in thirty threads into the tree, each thread with buildings, wonders, a capstone that proclaims an Age of Glory, and units; adds units for every age, a wonder for every land and age, three new fields of civics and a language ladder where every rung is a win, projects, great companies, map resources, improvements and stories. Nothing of it lies behind the player\'s game.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+game+threads+caps+wonders+units+promos+civics+projects+corps+res+stories+rehomes+old+counts;
}
/* the round's promotions below the Promotions view, its corporations below Faith and society */
function promotions11(){
  if (!G11 || (RF && RF !== 11)) return '';
  var trads = G11.promos.filter(function(p){ return p.by.length; }), inLine = {};
  var lines = G11.plines.map(function(l){ l.promos.forEach(function(id){ inLine[id] = 1; });
    return '<div class="sec thread" id="pl-'+l.id+'"><div class="thread-h"><h2>'+esc(l.n)+'</h2><span class="muted">'+(l.combats.length ? 'for '+esc(listAnd(l.combats)) : '')+'</span></div><p class="lead">'+plural(l.promos.length,'step')+', each needing the one before.</p><div class="minis">'+l.promos.map(function(id){ return promoMini(PR8[id]); }).join('')+'</div></div>'; }).join('');
  var loose = G11.promos.filter(function(p){ return !p.by.length && !inLine[p.id]; });
  return '<div class="sec"><h2>Round 11: traditions</h2><p class="lead">'+plural(trads.length,'tradition')+', one for each thread of round 11: the capstone of the thread gives it to the units trained in its city. Effects from the files.</p><div class="minis">'+trads.map(promoMini).join('')+'</div></div>'+lines+
    (loose.length ? '<div class="sec"><h2>Round 11: other promotions</h2><div class="minis">'+loose.map(promoMini).join('')+'</div></div>' : '');
}
function society11(){
  if (!G11 || (RF && RF !== 11)) return '';
  return '<div class="sec" id="so-corp11"><h2>Round 11: great companies</h2><p class="lead">'+plural(G11.corps.length,'corporation')+' of history. Effects from the files.</p><div class="grid wide">'+G11.corps.map(g11corpCard).join('')+'</div></div>';
}
function tiles11(){
  if (!G11 || (RF && RF !== 11)) return '';
  return '<div class="sec"><h2>Round 11: improvements</h2><p class="lead">'+plural(G11.impr.length,'improvement')+' of field, pasture and sea; each is the main improvement of its tile. The map resources they work are on the Grandeur tab.</p><div class="minis">'+G11.impr.map(function(m){ return g11imprCard(m, 'i-'); }).join('')+'</div></div>';
}
function units11(){
  if (!G11 || (RF && RF !== 11) || !G11.ulines.length) return '';
  return '<div class="sec"><h2>Round 11: upgrade lines</h2><p class="lead">Where the round\'s units fit into the upgrade lines; the Grandeur tab lists them by age and kind.</p>'+G11.ulines.map(function(l){ return '<div class="flow">'+l.edges.map(function(e){ return (UIX[e[0]] ? ilink(e[0], l.names[e[0]]) : esc(l.names[e[0]]))+'<i>→</i>'+(UIX[e[1]] ? ilink(e[1], l.names[e[1]]) : esc(l.names[e[1]])); }).join('<i>·</i>')+'</div>'; }).join('')+'</div>';
}
/* the round's part of the Overview */
function overview11(C){
  if (!G11) return '';
  var b11 = inRound(D.buildings, 11);
  function c11(k){ return b11.filter(function(b){ return b.coll === k; }); }
  var cards = [
    ['grandeur',null,'The third weave', plural(G11.techs.length,'technology','technologies'), 'Thirty threads, each with buildings, wonders, a capstone that proclaims an Age of Glory, and units.', 11],
    ['buildings','grandeur','Buildings of the threads', c11('grandeur').length+' entries', 'Buildings, World Wonders and capstones from the first walled towns to cities in space.', 11],
    ['buildings','gwonder','Wonders of every land', c11('gwonder').length+' entries', 'World and National Wonders of Africa and the Near East, Asia, Europe, the Americas and Oceania, and the Solar System.', 11],
    ['units',null,'Units of every age', plural(inRound(D.units, 11).length,'unit'), 'Lines by age, famous regiments and mercenary companies, ships and aircraft.', 11],
    ['grandeur',null,'New fields of choice', plural(G11.civics.length,'civic'), 'Family, Urbanism and Doctrine, and a language ladder where every rung is a win.', 11],
    ['promotions',null,'Traditions and promotions', plural(G11.promos.length,'promotion'), 'A tradition for each thread and new lines for the units.', 11],
    ['projects',null,'Projects', plural(inRound(D.projects, 11).length,'project'), 'Great undertakings of every age, three of them in two stages.', 11],
    ['society',null,'Great companies', plural(G11.corps.length,'corporation'), 'Firms of history, from the Peruzzi to the cycler lines of the Solar System.', 11],
    ['grandeur',null,'Map resources and improvements', plural(G11.res.length,'resource')+', '+plural(G11.impr.length,'improvement'), 'Cedar, bitumen, cardamom, herring, monazite and more, each with its sign.', 11],
    ['events',null,'Stories', plural(inRound(D.events, 11).length,'story','stories'), 'Two true stories for each thread, paced over the turns.', 11],
    ['guide',null,'Guide pages and hints', inRound(D.pages, 11).length+' pages, '+inRound(D.hints, 11).length+' hints', 'Civilopedia pages that walk through the round.', 11]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 11: Grandeur</h2><p class="lead">The eleventh round is the biggest yet: a third weave of technologies, units of every age, a wonder for every land, three new fields of civics, Ages of Glory and more. Every entry it added carries a Round 11 label; the tenth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* the round's pictures in the Artwork view */
function art11(){
  if (!G11 || (RF && RF !== 11)) return '';
  var gl = G11.res.concat(G11.corps).filter(function(x){ return x.gl && PICS['gl:'+x.gl]; }).map(function(x){ return '<figure>'+g11sp(x)+'<figcaption>'+esc(x.n)+'</figcaption></figure>'; }).join('');
  return '<div class="sec"><h2>Round 11 in the game</h2><p class="muted">Pictures taken by the test bench in the game; the Grandeur tab shows them with captions.</p><div class="gal">'+g11shots()+'</div></div>'+
    (gl ? '<div class="sec"><h2>Signs of round 11</h2><p class="muted">The signs of the '+plural(G11.res.length,'map resource')+' and '+plural(G11.corps.length,'corporation')+', drawn into the game\'s font. Enlarged here from 20 × 20 pixels.</p><div class="flags">'+gl+'</div></div>' : '');
}
/* ---------- end of round 11 ---------- */
/* ---------- worldwright (round 12) ---------- */
/* Round 12 "Worldwright": D.worldwright, read by build_r12.py (with build_data.py) from the installed files. Its wonders are
   cards of D.buildings (round 12, collection "works"), its two units cards of D.units, its world projects cards of
   D.projects, its stories cards of D.events (kind tale12), its guide pages pages of D.pages; its technologies use the cards of
   rounds 7, 8 and 11 (techCard), its canals join the Tiles view. This tab shows the round as a whole: the three acts, the works
   of the land, the technologies, the great works and their markers, the new worlds, the stories, Skylines, History, the
   engine and what the bench saw. Spliced into template.html by splice_r12.py. */
var W12 = D.worldwright || null;
var W12X = {}, W12M = {};
if (W12){
  W12.techs.forEach(function(t){ W12X[t.id] = t; TPX[t.id] = t; });
  W12.canals.forEach(function(x){ IM8[x.id] = x; });
  W12.markers.forEach(function(m){ W12M[m.id] = m; });
  MOVEDK.improvement = 'improvement of round 11'; MOVEDK.build = 'the build of that improvement';
}
var W12NUM = {'Time':1,'Gold':1,'Cost':1,'Turns at Snail':1,'Threshold':1,'Wonders':1,'On this page':1,'The plan':1,'Food':1,'Production':1,'Commerce':1,'Column':1};
function w12table(head, rows){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h){ return '<th'+(W12NUM[h] ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>'; }
function w12sec(id, title, lead, body){ return '<div class="sec" id="'+id+'"><h2>'+title+'</h2>'+(lead ? '<p class="lead">'+lead+'</p>' : '')+body+'</div>'; }
function w12p(t){ return '<p style="font-size:.92rem;max-width:80ch">'+t+'</p>'; }
function w12tech(x){ return x ? tpTech(x.id, x.n)+'<small>column '+x.col+'</small>' : 'none'; }
function w12mark(id){ var m = W12M[id]; return '<button type="button" class="linkbtn" data-scroll="w12m-'+id+'">'+esc(m.n)+'</button>'; }
function w12req(w){
  var other = BIX[w.id].req.filter(function(r){ return r.indexOf('In the city') !== 0; });   /* a river, the coast, a terrain */
  return (w.and.length ? 'Requires '+listAnd(w.and.map(w12mark)) : 'Requires '+listOr(w.or.map(w12mark)))+(other.length ? '<small>'+esc(other.join('; '))+'</small>' : '');
}
function w12chg(w){ var c = w.change, k = W12.canals.filter(function(x){ return x.id === w.imp; })[0]; if (k) return 'a '+k.n+' on the tile: ships can enter it'; return c.map(function(x){ return x === 'river' ? 'a new river edge' : x === 'to water' ? 'the plot becomes water' : x === 'to flat land' ? 'the plot becomes flat land' : x.replace(/^terrain /, 'terrain ').replace(/^feature /, 'feature '); }).join(', ') || 'a tile improvement'; }
/* what the computer players do with the works under the installed engine (BENCH_R12.md Stages G2 and G4) */
function w12ai(E){
  var a = E.ai;
  return 'With engine '+esc(E.name)+' an AI city may choose a work where it really raises a plot (a new river that gives a farm fresh water, for example), one work per city at a time, and sends a worker to it only while the city keeps another worker for its ordinary improvements (or has no ordinary work for it) - so the works come mostly from cities with two or more workers. In the bench\'s new '+a.turns+'-turn game, every computer player with every technology and four extra workers, '+a.cities+' cities built '+plural(a.works,'work')+': a Dig Channel, chosen and a worker sent on turn '+a.chosen+', finished on turn '+a.done+'. Computer players never cut canals (a census of every plot at the end: '+a.canals+' canal tiles) and never level hills; with the player\'s seat on autoplay they changed nothing on the player\'s land in '+a.auto+' turns.';
}
function w12shots(){
  return W12.shots.filter(function(s){ return PICS['g:'+s.id]; }).map(function(s){ return '<figure>'+spr('g:'+s.id, s.cap, s.cap)+'<figcaption>'+esc(s.cap)+'</figcaption></figure>'; }).join('');
}
function w12canalCard(c, pre){
  var later = c.techy.map(function(t){ return '<li>'+esc(ywords(t.y))+' more once '+tpTech(t.tech.id, t.tech.n)+' is known <small class="muted">(column '+t.tech.col+')</small></li>'; }).join('');
  return '<div class="mini" id="'+pre+c.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))"><div class="card-h">'+icon(c.ic,40)+'<div class="card-t"><b>'+esc(c.n)+'</b><div class="meta"><span class="tag tag-B">Tile improvement</span>'+newtag(c)+(c.tech ? era(c.tech.era)+'<span>'+esc(c.tech.n)+' (column '+c.tech.col+')</span>' : '')+'</div></div></div>'+
    '<dl class="kv"><dt>Where</dt><dd>'+esc(_cap(c.rules.join('; ')))+'</dd><dt>Its yield</dt><dd>'+yieldChips(c.y)+'</dd>'+(later ? '<dt>Later</dt><dd><ul>'+later+'</ul></dd>' : '')+
    (c.up ? '<dt>Grows into</dt><dd>'+esc(c.up)+' after '+plural(c.upT,'turn')+', but only while a city works the tile</dd>' : '')+
    '<dt>Land use</dt><dd>'+esc(listAnd(c.marks))+'; refuses '+esc(listOr(c.refused))+'</dd><dt>Pillage</dt><dd>'+fmt(c.pillage)+' gold</dd>'+
    '<dt>Looks</dt><dd>three models chosen by the game from the neighbours: a straight piece north-south or east-west where the chain runs on, a cross at bends, junctions and ends</dd></dl>'+
    '<details><summary>Civilopedia</summary><div class="pedia">'+c.pedia+'</div></details></div>';
}
function worldwrightView(){
  if (!W12) return '';
  if (RF && RF !== 12) return '<div class="empty"><p>The Worldwright is new in round 12.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = W12.counts, E = W12.engine;
  var b12 = inRound(D.buildings, 12);
  var tiles = [[C.works,'works of the land that change the map, and '+C.hand+' hand builds on Mars and the Moon'],[C.techs,'technologies of the Earthworks thread, '+C.nowNeed+' older ones now need one'],
    [C.WW + C.NW,'great works of the land: '+C.WW+' World Wonders, '+C.NW+' National Wonders'],[C.markers,'markers that record the works'],
    [C.projects,'world projects and '+C.stages+' stages on Mars, the Moon and Venus'],[C.stories,'true stories of the land'],[C.models,'World Wonders with a model in the city'],[E.pct,'percent less time per turn: engine rebuilt15 against rebuilt14']];
  var toc = [['w12-round','The round'],['w12-game','In the game'],['w12-works','Earthworks'],['w12-rules','Rules and caps'],['w12-canals','Canals and units'],['w12-techs','Technologies'],['w12-wonders','Great works'],['w12-markers','Markers'],
    ['w12-worlds','New worlds'],['w12-stories','Stories'],['w12-sky','Skylines'],['w12-history','History'],['w12-engine','Engine'],['w12-moved','Re-homes'],['w12-counts','Counts']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var status = '<p class="pend"><b>'+(W12.installed ? 'Round 12 installed '+esc(W12.installed)+(W12.updated ? ', updated '+esc(W12.updated) : '') : 'Round 12 - not yet installed')+'.</b>'+(W12.updated ? ' The update brought engine '+esc(E.name)+' (computer players now use the works, rarely), the eighteenth wonder model (Lalibela), the corrected Flood Reservoir help text and Venus stage features that show on every Venus terrain.' : '')+' No help text of the game was written for this round: every effect on this tab and on the round\'s cards is worded from the files (help text from the files, not from the game).'+
    (W12.guide && PGX[W12.guide] ? ' The game explains the round in its own Civilopedia pages, starting with '+ilink(W12.guide, PGX[W12.guide].t)+'.' : '')+'</p>';
  // the round
  var arow = W12.acts.map(function(a){ return '<tr>'+tc('Act', 'Act '+a.act+': '+esc(a.n), 'wrap-cell')+tc('Batches', esc(a.batches), 'wrap-cell')+tc('Installed', esc(a.at)+(a.upd ? '<small>updated '+esc(a.upd)+'</small>' : ''), 'wrap-cell')+tc('To remove it (game closed, in the mod\'s HorizonsDev folder)', '<code>'+esc(a.remove)+'</code>', 'wrap-cell')+'</tr>'; });
  var round = w12sec('w12-round', 'The round',
    'Round 12 is new in kind rather than in count. For the first time the player changes the map itself: workers dig rivers, flood reservoirs, cut canals that ships sail through, win land from the sea, level hills and green the desert. Far later, Mars and the Moon turn green in stages and Venus is cooled, each stage started by a world project and then spreading by itself. '+plural(W12.sky.length,'World Wonder')+' now stand as models in the cities that build them, and a History screen tells the story of the player\'s civilization. Nothing of the round lies at a technology of column '+W12.cutoff+' or earlier: the player\'s game stood at column '+E.frontier+' when Act I was installed, and the first work opens at column '+E.first+' (Irrigation).',
    w12table(['Act','Batches','Installed','To remove it (game closed, in the mod\'s HorizonsDev folder)'], arow)+
    '<p class="pend"><b>A save made with Act I cannot go back.</b> '+esc(_cap(W12.warn))+' Removing Act I also puts the engine back to rebuilt14 (from '+esc(E.name)+') and the round-11 technology tree back; the wonder models and the History screen stay. Removing Act II changes no save.</p>'+
    w12p('A saved game loaded for the first time with the round asks once whether the modifiers should be recalculated: answer yes. On its first turn the round also refreshes irrigation, river trade and fresh-water health once for the whole map (the bench timed it at under half a second on the player\'s Giant map).'));
  var game = w12sec('w12-game', 'In the game', 'Real frames of the game, taken by the test bench in its own game window on 2 and 3 December 2026: the works done by real units, Skylines in a copy of the player\'s own game and Lalibela in a test city, the technology screen after the install, a stage of Venus and the History screen. A click shows a frame larger.',
    '<div class="gal">'+w12shots()+'</div>');
  // works
  var wrow = W12.works.map(function(w){ return '<tr id="w12w-'+w.id+'">'+tc('Work', icon(w.ic,24)+' '+esc(w.n), 'wrap-cell')+tc('Technology', w12tech(w.tech)+'<small>'+D.eras[w.tech.era]+'</small>', 'wrap-cell')+tc('Time', fmt(w.time))+tc('Gold', fmt(w.gold))+
    tc('What it does to the plot', esc(_cap(w12chg(w))), 'wrap-cell')+tc('Done by', w.by.length > 4 ? plural(w.by.length,'kind of unit','kinds of unit')+'<small>'+esc(w.by.slice(0, 3).map(function(u){ return u.n; }).join(', '))+' …</small>' : listAnd(w.by.map(function(u){ return u.own ? ulink(u.id, u.n) : esc(u.n); })), 'wrap-cell')+'</tr>'; });
  var whelp = W12.works.map(function(w){ return '<div class="mini"><div class="card-h">'+icon(w.ic,40)+'<div class="card-t"><b>'+esc(w.n)+'</b><div class="meta">'+newtag({r:12})+era(w.tech.era)+'<span>'+esc(w.tech.n)+' (column '+w.tech.col+')</span><span class="num">'+fmt(w.time)+' work, '+fmt(w.gold)+' gold</span></div></div></div>'+
    '<p style="font-size:.9rem">'+w.help+'</p><details><summary>Which units can do it ('+w.by.length+')</summary><p style="font-size:.88rem">'+listAnd(w.by.map(function(u){ return u.own ? ulink(u.id, u.n) : esc(u.n); }))+'</p></details></div>'; }).join('');
  var works = w12sec('w12-works', 'Earthworks: the works of the land',
    'Eight new builds for the workers and the sea workers that change the map itself: the first at Irrigation, the last at Desert Reclamation. A work time is a number of work points that the units on the plot put in together (Dig Channel\'s 1,200, for example, take one Worker about 67 turns at Snail speed and four Workers about 17, decision 11 of the round), and a work costs gold. Each line below gives the help text of the game\'s own files.',
    w12table(['Work','Technology','Time','Gold','What it does to the plot','Done by'], wrow)+'<div class="minis">'+whelp+'</div>');
  // rules and caps
  var rules = w12sec('w12-rules', 'Rules, caps and automation', '',
    '<ul class="eff">'+
    '<li><b>Channels.</b> A channel starts from fresh water only and is one river edge on a side of the worker\'s plot; the engine picks the side and the flow. Dig Channel is refused once the 5 × 5 square around the nearest city of your own holds '+W12.caps.HZ_CHANNEL_EDGES_PER_CITY+' river edges, natural or dug (the define <code>HZ_CHANNEL_EDGES_PER_CITY</code> = '+W12.caps.HZ_CHANNEL_EDGES_PER_CITY+').</li>'+
    '<li><b>Reservoirs.</b> A reservoir makes or grows a freshwater lake of at most '+W12.caps.HZ_RESERVOIR_MAX_LAKE+' plots (<code>HZ_RESERVOIR_MAX_LAKE</code> = '+W12.caps.HZ_RESERVOIR_MAX_LAKE+'). It is refused only where a neighbouring city plot, or a neighbouring improvement that needs a river side (a watermill, a hydro dam ...), would be left with no river side at all; a lake beside a city that keeps another river edge is allowed, and the city counts as coastal from then on.'+(W12.resHelpExact ? ' (The game\'s help text says it the same way since 3 December.)' : ' (This is the engine\'s rule of decision 18; the game\'s help text still words an older, stricter rule.)')+'</li>'+
    '<li><b>Land from water.</b> Empolder and Hydraulic Fill work on shallow coast or lake-shore water; they are refused where the new land would join two land masses or close a strait (that would force a rebuild of the whole map\'s areas). The boats are moved to the next water plot, never lost.</li>'+
    '<li><b>Everywhere:</b> no work on a city plot, none outside your borders. Cut and Fill removes improvements that need a hill. A finished work counts for the markers at the next recount: the next turn, or at the latest every '+W12.recount+' turns.</li>'+
    '<li><b>Your automated workers</b> leave all new works alone: they are switched off for the player when a game first meets them. Switch any of them on in the Automations tab of the BUG options; your choice is kept.</li>'+
    '<li><b>The two caps</b> are module defines in <code>Assets\\Modules\\Horizons\\Horizons_KA_GlobalDefines.xml</code>: change the number, or take a define out for no cap at all.</li>'+
    '<li><b>Computer players use the works, but rarely.</b> '+w12ai(E)+'</li></ul>');
  // canals and units
  var urow = W12.units.map(function(id){ var u = UIX[id]; var st = {}; u.stats.forEach(function(s){ st[s[0]] = s[1]; });
    return '<tr>'+tc('Unit', icon(u.ic,24)+' '+ilink(id, u.n), 'wrap-cell')+tc('Technology', esc(u.tech)+'<small>'+D.eras[u.era]+'</small>', 'wrap-cell')+tc('Cost', st.Cost)+tc('Moves', st.Moves)+tc('Work rate', st['Work rate'])+tc('Upgrades to', esc(u.up.join(', ') || '–'), 'wrap-cell')+tc('', esc(u.lines[0]), 'wrap-cell')+'</tr>'; });
  W12NUM['Moves'] = 1; W12NUM['Work rate'] = 1;
  var canals = w12sec('w12-canals', 'Canals and the new units',
    'The canals are the only new improvements that stay on the map; ships of your team, of open-border partners and of vassals sail through them. A canal tile must touch water or another canal tile, so a chain can reach inland. Two new sea workers carry the works on water; both are cards on the Units tab.',
    '<div class="minis">'+W12.canals.map(function(c){ return w12canalCard(c, 'w12i-'); }).join('')+'</div>'+
    w12table(['Unit','Technology','Cost','Moves','Work rate','Upgrades to',''], urow)+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">The other works leave no improvement on the plot: their placeholder improvements ('+esc(listAnd(W12.placeholders.map(function(p){ return p.n; })))+') are only the build\'s internal target and have no Civilopedia page of their own; the guide pages carry their texts.</p>');
  // technologies
  var need = W12.nowNeed.map(function(x){ return (TPX[x.id] ? tpTech(x.id, x.n) : esc(x.n))+' <small class="muted">('+x.col+(x.r ? ', round '+x.r : '')+')</small>'; });
  var techs = '<div class="sec" id="w12-techs"><h2>The Earthworks thread: '+W12.techs.length+' technologies</h2><p class="lead">The new technologies stand in the main tree, not in a side branch: each needs older technologies, and '+C.nowNeed+' older technologies now need one of them ('+C.nowNeedPack+' of earlier rounds of the pack). The tree keeps its columns; '+W12.techs.length+' cells were filled between column '+Math.min.apply(null, W12.techs.map(function(t){ return t.col; }))+' and column '+Math.max.apply(null, W12.techs.map(function(t){ return t.col; }))+'. In the order of the tree, each with what it needs, what now needs it, its quotation and what it brings.</p>'+
    '<p style="font-size:.9rem;max-width:80ch"><b>Now need a technology of the thread:</b> '+listAnd(need)+'.</p>'+
    '<div class="techs">'+W12.techs.map(techCard).join('')+'</div></div>';
  // great works
  var won = W12.wonders.map(function(w){ var b = BIX[w.id];
    return '<tr>'+tc('Wonder', icon(b.ic,24)+' '+blink(w.id)+(b.cls === 'NW' ? ' <span class="tag tag-NW">National</span>' : ''), 'wrap-cell')+tc('Technology', w12tech(w.tech)+'<small>'+D.eras[w.tech.era]+'</small>', 'wrap-cell')+tc('Cost', fmt(b.cost))+
      tc('In the city', w12req(w), 'wrap-cell')+tc('What it gives', esc(b.eff.join('; ')) || '–', 'wrap-cell')+'</tr>'; });
  var feeds = W12.feeds.map(function(f){ return (f.own && BIX[f.id] ? blink(f.id) : esc(f.n))+' <small class="muted">('+esc(f.c.join(', '))+(f.scope === 'e' ? ', for the empire only' : '')+')</small>'; });
  var wonders = w12sec('w12-wonders', 'Great works of the land',
    C.WW+' World Wonders and '+C.NW+' National Wonders of real works - dams, canals, polders, barriers - that need works of the land around them. The game says it the way this table does: "Requires <i>marker</i>", where a marker is a hidden building the works earn for the city or for the whole empire (next section). Every card is in the Buildings view, collection "Great works of the land".',
    w12table(['Wonder','Technology','Cost','In the city','What it gives'], won)+
    '<h3>Wonders of earlier rounds count too</h3><p style="font-size:.9rem;max-width:80ch">'+plural(W12.feeds.length,'wonder')+' that already stood in the game count as works of the land for their city and their owner\'s empire, as if dug, flooded or reclaimed there: '+listAnd(feeds)+'.</p>');
  var mrow = W12.markers.map(function(m){ return '<tr id="w12m-'+m.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))">'+tc('Marker (as the game names it)', icon(m.ic,24)+' '+esc(m.n), 'wrap-cell')+tc('Counts', m.scope === 'city' ? 'the city\'s radius' : 'the whole empire', 'wrap-cell')+tc('Threshold', fmt(m.thr))+
    tc('Wonders', fmt(m.w.length))+tc('Needed by', m.w.length ? listAnd(m.w.map(blink)) : '–', 'wrap-cell')+'</tr>'; });
  var markers = w12sec('w12-markers', 'Markers',
    'A marker is granted while its count holds and taken away when the count falls below: a city marker to the city whose radius holds the works, an empire marker to every city of the empire. Markers stay visible in the Civilopedia lists, as round 8\'s do; their names are their requirements.',
    w12table(['Marker (as the game names it)','Counts','Threshold','Wonders','Needed by'], mrow));
  // new worlds
  var bodies = [];
  W12.stages.forEach(function(s){ if (bodies.indexOf(s.body) < 0) bodies.push(s.body); });
  function atomH(a){ return a.k === 'project' ? plink(a.id) : (a.k === 'wonder' || a.k === 'building') && BIX[a.id] ? blink(a.id) : a.k === 'technology' && TPX[a.id] ? tpTech(a.id, a.n) : esc(a.n); }
  var worldsBody = bodies.map(function(bn){
    var rows = W12.stages.filter(function(s){ return s.body === bn; }).map(function(s){
      return '<tr>'+tc('Stage', esc(s.id))+tc('Spreads', esc(s.toN)+(s.from ? '<small>over '+esc(s.from)+'</small>' : '<small>over bare ground</small>'), 'wrap-cell')+
        tc('Begins once', listAnd(s.needs.map(function(n){ return n.length > 1 ? listOr(n.map(atomH)) : atomH(n[0]); })), 'wrap-cell')+tc('Turns at Snail', 'about '+fmt(s.turns))+
        tc('Faster with', s.bonus.length ? listAnd(s.bonus.map(function(b){ return listOr(b.any.map(atomH))+' <span class="muted">(+'+b.pct+'%)</span>'; })) : '–', 'wrap-cell')+tc('Message', '<i>'+esc(s.text)+'</i>', 'wrap-cell')+'</tr>'; });
    return '<div class="civcat"><h3>'+esc(_cap(bn))+'</h3>'+w12table(['Stage','Spreads','Begins once','Turns at Snail','Faster with','Message'], rows)+'</div>';
  }).join('');
  var feats = W12.features.map(function(f){ return '<div class="mini"><div class="card-h">'+icon(f.ic,40)+'<div class="card-t"><b>'+esc(f.n)+'</b><div class="meta">'+newtag({r:12})+'<span>stage feature</span></div></div></div>'+
    '<dl class="kv"><dt>Yield</dt><dd>'+yieldChips(f.y)+'</dd>'+(f.health ? '<dt>Health</dt><dd>'+signed(f.health / 100)+' health (in hundredths: '+f.health+') for cities within two plots</dd>' : '')+'<dt>On</dt><dd>'+esc(listOr(f.terr))+'</dd></dl>'+
    '<details><summary>Civilopedia</summary><div class="pedia">'+f.pedia+'</div></details></div>'; }).join('');
  var prow = W12.projects.map(function(p){ var x = D.projects.filter(function(q){ return q.id === p.id; })[0];
    return '<tr>'+tc('World project', icon(x.ic,24)+' '+plink(p.id), 'wrap-cell')+tc('Technology', w12tech(p.tech), 'wrap-cell')+tc('Cost', fmt(p.cost))+tc('After', p.after ? plink(p.afterId) : '–', 'wrap-cell')+
      tc('Starts', p.stages.length ? esc(p.stages.join(', ')) : 'no stage', 'wrap-cell')+tc('What it gives', esc(x.eff.concat(x.notes).join('; ')) || '–', 'wrap-cell')+'</tr>'; });
  var hand = W12.hand.map(function(w){ return '<li>'+icon(w.ic,24)+' <b>'+esc(w.n)+'</b> <small class="muted">('+esc(w.tech.n)+', column '+w.tech.col+'; '+fmt(w.time)+' work; by '+esc(listAnd(w.by.map(function(u){ return u.n; })))+')</small>: '+w.help+'</li>'; }).join('');
  var worlds = w12sec('w12-worlds', 'New worlds: Mars, the Moon, Venus',
    'Mars and the Moon turn green in three stages each, Venus is cooled and given basins. A stage begins once its conditions hold anywhere in the world and then spreads by itself, plot by plot, at the pace of the table (Snail speed, the player\'s; faster with the wonders and buildings named; their bonuses add up to at most '+W12.sol.cap+' percent of the base pace). No stage starts before someone has completed the Life Detection Survey. The last stage of Mars and of the Moon turns the ground into the green terrains that the living-world improvements, buildings and the Garden victory of round 8 already know; the Moon\'s third stage leaves rille and mare plots alone. Each stage feature comes in '+W12.varieties+' layouts so that large fields do not repeat.',
    worldsBody+'<h3>The stage features</h3><div class="minis">'+feats+'</div>'+
    '<h3>The world projects</h3>'+w12table(['World project','Technology','Cost','After','Starts','What it gives'], prow)+
    '<h3>By hand</h3><ul class="eff">'+hand+'</ul>'+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">The art of the stage features is a first version. On 3 December the three Venus features were remade so that they show on all three Venus terrains (before, they did not draw on plain Venus ground; see the Venus frame under "In the game"). The bench\'s other remarks stand (Roofed Vales read as flat panels, Carbon Snowfields as flat flakes); a rework is open. It is far-future content.</p>');
  // stories
  var st = W12.stories.map(function(s){
    var list = s.ids.map(function(id){ var e = EVX[id]; return '<li>'+ilink(id, e.title)+' <small class="muted">'+esc(e.when)+'; '+esc(e.pace.techN)+(e.pace.col ? ' (column '+e.pace.col+')' : '')+'</small></li>'; }).join('');
    var e0 = EVX[s.ids[0]];
    return '<div class="mini"><b>'+(e0.era !== null ? era(e0.era) : 'Era '+s.era)+'</b><p class="muted" style="font-size:.86rem">'+plural(s.ids.length,'story','stories')+', at most one every '+e0.pace.spacing+' turns; a full round every '+e0.pace.period+' turns.</p><ul class="moved">'+list+'</ul></div>';
  }).join('');
  var stories = w12sec('w12-stories', 'Stories of the land',
    plural(C.stories,'true story','true stories')+' of dams, canals, dikes, floods and reclaimed land, from an Egyptian dam of the third millennium BC to the room the Netherlands gave its rivers from 1993 to 2015. A story comes once to each civilization, in one of its cities, after it knows the story\'s technology; the stories of an era take turns, at most one a turn, never on a turn of the stories of rounds 7, 8 and 11 and never in the '+W12.storyPace.look+' turns after a round-11 story. Each has its card with the story, both choices and their effects on the Events tab.',
    '<div class="minis">'+st+'</div>');
  // skylines
  var srow = W12.sky.map(function(x){ var b = BIX[x.id];
    return '<tr>'+tc('World Wonder', icon(b.ic,24)+' '+blink(x.id), 'wrap-cell')+tc('Technology', esc(x.tech || '–')+(x.era !== null ? '<small>'+D.eras[x.era]+'</small>' : ''), 'wrap-cell')+tc('Lot', esc(x.lot), 'wrap-cell')+tc('Batch', esc(x.batch), 'wrap-cell')+'</tr>'; });
  var sky = w12sec('w12-sky', 'Skylines: wonder models in the city',
    plural(W12.sky.length,'World Wonder')+' of earlier rounds now stand as their own model among a city\'s buildings, the earliest wonders first, those the player\'s game already owns among them. Each model is the building itself on the city\'s ground, on a lot of 2 × 2 or 3 × 3 (a city has few larger lots), without platforms. A model changes no rule: it shows on a wonder already built, after a restart of the game, and needs no new save.'+(W12.held.length ? ' Held back: '+esc(listAnd(W12.held))+'.' : ' The Rock-Hewn Churches of Lalibela, held back at the first install, came with the update of 3 December: on flat ground the cross church stands in a low rock rim, on a hill on a rounded rock outcrop.'),
    w12table(['World Wonder','Technology','Lot','Batch'], srow)+'<p class="muted" style="font-size:.9rem">Two of the frames under "In the game" show them: Washington D.C. in the player\'s own game with two models, and Lalibela in a test city.</p>');
  // history
  var hist = w12sec('w12-history', 'History',
    'A new screen, "A History of" your civilization, in two parts. Open it with <b>Alt+Ctrl+H</b> (again to close it, or Esc) or with the book button in the row of buttons at the top left of the main screen.',
    '<div class="tech-grid"><div><span class="src">The Book</span>'+w12p('The story told age by age: cities founded, wonders built, discoveries, wars and faiths, golden ages, and the stories the realm lived through. Its prologue counts the realm\'s cities and wonders and names one chapter for each age the realm has passed through. It reads the game\'s replay, the cities\' and buildings\' dates, the pack\'s own records and, with the round\'s engine, the event history back to the first turn.')+'</div>'+
    '<div><span class="src">The Ledger</span>'+w12p('Where the realm stands in the pack\'s systems, one part each: threads and capstones, destinies, Great Filters, world races, sagas, Spirit of the Age, legacy sets, habitat charters, the pack\'s civic categories and the works of the land. It shows what has begun, with one summary line per part ("69 capstones, none built yet"); the toggle "Show what lies ahead" lists every row.')+'</div></div>'+
    '<p class="muted" style="font-size:.9rem;max-width:80ch">Act III adds three Python files, the book button and marked blocks in the main interface; it changes no rule of play. Still to be seen by a person: the hover text of the button ("History (Alt+Ctrl+H)").'+(PGX[W12.history.page] ? ' Guide page: '+ilink(W12.history.page, PGX[W12.history.page].t)+'.' : '')+'</p>');
  // engine
  var engine = w12sec('w12-engine', 'Engine '+esc(E.name),
    'Act I brings a new build of the game engine. It was installed on 2 December as rebuilt15; since the update of '+esc(E.updated)+' the game runs '+esc(E.name)+' (DLL sha1 '+esc(E.sha)+' ...), which is rebuilt15 plus three items for the computer players: their valuation of the works (A4), a "works slot" that sends one worker of a city to a chosen work (A5), and a filter that keeps every other worker routine away from the works and the canals (A6). The engine carries the works of the land (river channels, plots turned to water or land, canal chains, the caps, and an event for Python when a channel, a reservoir or a reclaimed or levelled plot is finished), the History screen\'s binding, and faster turns. No save-format change: older saves load.',
    '<div class="tiles"><div class="tile"><b>'+E.before.toFixed(1)+' s</b><span>per turn on the player\'s Giant Sol save with rebuilt14</span></div><div class="tile"><b>'+E.after.toFixed(1)+' s</b><span>with rebuilt15, at the same load of the PC (−'+E.pct+'%)</span></div>'+
    '<div class="tile"><b>'+E.pred[0]+' → '+E.pred[1]+' s</b><span>the predator animals\' share of a turn</span></div><div class="tile"><b>'+esc(E.giant[0])+' MB</b><span>for a new Giant Sol game in the installed game (round 11: '+esc(E.giant[1])+' MB)</span></div></div>'+
    w12p('The bench ran the same twelve turns of a copy of the player\'s save back to back with both engines (the player\'s seat on autoplay); most of the time saved is a route lookup that the path searches of animals and units repeated at every step. With the whole of Act I as a test stage the turn took '+E.stageD.toFixed(2)+' s: the round costs nothing measurable.')+
    w12p('The AI items were timed before the final build: the candidate rc4 (A4 and A5) against rebuilt15, four runs in turn on the same save, took '+E.rc4.rc4.toFixed(2)+' s against '+E.rc4.r15.toFixed(2)+' s per turn - equal within the noise (other programs held '+E.rc4.load[0]+'-'+E.rc4.load[1]+' percent of the PC in all four, alike). '+esc(E.name)+' adds only the canal filter (A6) to rc4; it was not timed cleanly, because other programs held the PC at '+Math.min(E.rc4.g4load[0], E.rc4.g4load[1])+'-'+Math.max(E.rc4.g4load[0], E.rc4.g4load[1])+' percent during those runs.')+
    '<p class="pend"><b>Known limit:</b> computer players use the works of the land rarely. '+w12ai(E)+'</p>');
  // re-homes
  var mv = W12.rehomes.map(function(r){ return '<li>'+(BIX[r.id] ? blink(r.id) : esc(r.n))+' <small class="muted">('+(r.k === 'BuildingInfo' ? 'a round-11 wonder' : r.k === 'ImprovementInfo' ? 'a round-11 improvement' : 'its build')+')</small>: now with '+tpTech(r.tech.id, r.tech.n)+' <small class="muted">(column '+r.tech.col+'; was '+esc(r.old)+')</small></li>'; }).join('');
  var moved = w12sec('w12-moved', 'Re-homes and what changed for earlier rounds',
    'Round 12 moved three things of round 11 onto its technologies and gave '+C.nowNeedPack+' technologies of rounds 7, 8 and 11 one of its technologies as a new prerequisite. Their cards on the earlier tabs show the new state.',
    '<ul class="moved">'+mv+'</ul>');
  // counts
  var ck = [['works','Works of the land',8],['hand','Hand builds (Sol)',3],['techs','Technologies',22],['WW','World Wonders',24],['NW','National Wonders',6],['markers','Markers',17],['feedRows','Earlier wonders that count (rows)',40],['units','Units',2],
    ['features','Stage features',7],['stages','Stages',9],['projects','World projects',8],['stories','Stories',30],['models','Wonder models',18]];
  var krow = ck.map(function(k){ return '<tr>'+tc('', k[1])+tc('On this page', fmt(C[k[0]]))+tc('The plan', fmt(k[2]))+tc('', C[k[0]] === k[2] ? 'same' : '<b>differs</b>')+'</tr>'; });
  var counts = w12sec('w12-counts', 'Counts', 'Every number counted from the installed files by the page\'s builder, against the round\'s plan (content plan, decisions 11, 17, 22 and 24: all 18 models once Lalibela was accepted). The plan\'s text speaks of six world projects; its table has seven, and decision 17 added Darkening the Polar Caps. The round also adds '+plural(C.pages,'guide page')+' and '+plural(C.hints,'hint')+'.',
    w12table(['','On this page','The plan',''], krow));
  return '<p class="lead">Round 12, "Worldwright", lets the player reshape the land: dig rivers, flood reservoirs, cut canals, win land from the sea, level hills and green the desert, and build the great works of the land that need such works around them. In space, Mars and the Moon turn green and Venus is cooled. Wonders of earlier rounds now stand as models in their cities, and a History screen tells the story of the player\'s civilization. A new engine comes with it ('+esc(E.name)+' since the update of '+esc(E.updated)+') and makes the player\'s turns faster.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+game+works+rules+canals+techs+wonders+markers+worlds+stories+sky+hist+engine+moved+counts;
}
/* the round's canals in the Tiles view */
function tiles12(){
  if (!W12 || (RF && RF !== 12)) return '';
  return '<div class="sec" id="tl12"><h2>Round 12: canals</h2><p class="lead">'+plural(W12.canals.length,'canal')+' that ships sail through, cut by workers; the other works of round 12 change the map itself and are on the Worldwright tab.</p><div class="minis">'+W12.canals.map(function(c){ return w12canalCard(c, 'i-'); }).join('')+'</div></div>';
}
/* the round's part of the Overview */
function overview12(C){
  if (!W12) return '';
  var cards = [
    ['worldwright',null,'Earthworks', plural(W12.works.length,'work'), 'Dig rivers, flood reservoirs, cut canals, win land from the sea, level hills, green the desert.', 12],
    ['buildings','works','Great works of the land', inRound(D.buildings, 12).length+' entries', 'World and National Wonders that need works of the land around them.', 12],
    ['worldwright',null,'The Earthworks thread', plural(W12.techs.length,'technology','technologies'), 'Woven into the main tree from Earthen Dams to Atmospheric Freeze-Out.', 12],
    ['worldwright',null,'New worlds', plural(W12.stages.length,'stage'), 'Mars and the Moon turn green, Venus is cooled: started by world projects.', 12],
    ['projects',null,'World projects', plural(inRound(D.projects, 12).length,'project'), 'From the Life Detection Survey to the Great Freeze-Out.', 12],
    ['units',null,'Sea workers', plural(inRound(D.units, 12).length,'unit'), 'The Mud Mill and the Suction Dredger.', 12],
    ['events',null,'Stories of the land', plural(inRound(D.events, 12).length,'story','stories'), 'True stories of dams, canals, dikes and floods.', 12],
    ['worldwright',null,'Skylines and History', plural(W12.sky.length,'model'), 'Wonder models in the cities, and the History screen.', 12],
    ['guide',null,'Guide pages and hints', inRound(D.pages, 12).length+' pages, '+inRound(D.hints, 12).length+' hints', 'Civilopedia pages that walk through the round.', 12]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 12: Worldwright</h2><p class="lead">The twelfth round lets the player change the map itself, adds the great works of the land, staged terraforming of Mars, the Moon and Venus, wonder models in the cities and the History screen. Every entry it added carries a Round 12 label; the eleventh switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* the round's pictures in the Artwork view */
function art12(){
  if (!W12 || (RF && RF !== 12)) return '';
  return '<div class="sec"><h2>Round 12 in the game</h2><p class="muted">Pictures taken by the test bench in the game; the Worldwright tab shows them with captions.</p><div class="gal">'+w12shots()+'</div></div>';
}
/* ---------- end of round 12 ---------- */
/* ---------- deeptime (round 13) ---------- */
/* Round 13 "Deep Time": D.deeptime, read by build_r13.py (with build_data.py --r13-staged) from the STAGED files before the
   round's install. Its wonders and builds are cards of D.buildings (round 13, collections "iceage" and "epoch"), its stories
   cards of D.events (kind tale13), its guide pages pages of D.pages. This tab shows the round as a whole: the acts, the
   world age option, Shelf Plain and the guarantees, the states with their real dates and dials, the pace and the forecast,
   the question, the markers, the builds, the stories, the megafauna repair, the rivals engine and what the bench saw.
   Spliced into template.html by splice_r13.py. */
var DT13 = D.deeptime || null;
var DT13S = {}, DT13M = {};
if (DT13){
  DT13.states.forEach(function(s){ DT13S[s.id] = s; });
  DT13.markers.forEach(function(m){ DT13M[m.id] = m; });
}
function d13sec(id, title, lead, body){ return w12sec(id, title, lead, body); }
function d13state(id){ var s = DT13S[id]; return s ? '<button type="button" class="linkbtn" data-scroll="d13s-'+id+'">'+esc(s.n)+'</button>' : esc(id); }
function d13mark(id){ var m = DT13M[id]; return m ? '<button type="button" class="linkbtn" data-scroll="d13m-'+id+'">'+esc(m.n)+'</button>' : esc(id); }
function d13pct(v){ return Math.round(v * 100)+'%'; }
function d13dials(s){
  if (s.act === 1) return 'cold '+d13pct(s.cold)+', sea '+d13pct(s.sea)+' of the shelf still dry'+(s.green ? ', the deserts green' : '');
  var a = [];
  if (s.rows) a.push((s.rows > 0 ? '+' : '−')+Math.abs(s.rows)+' row'+(Math.abs(s.rows) > 1 ? 's' : '')+' of cold '+(s.rows > 0 ? '(ice, tundra and tree line toward the equator)' : '(the cold margins draw back)'));
  if (s.dry) a.push('+'+s.dry+' desert step'+(s.dry > 1 ? 's' : ''));
  if (!a.length) a.push('the baseline (no offset)');
  return a.join(', ');
}
function deeptimeView(){
  if (!DT13) return '';
  if (RF && RF !== 13) return '<div class="empty"><p>Deep Time is new in round 13.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var B = DT13.bench, P = DT13.pace, M = DT13.map, E = DT13.engine;
  var b13 = inRound(D.buildings, 13), e13 = inRound(D.events, 13);
  var fd = b13.filter(function(b){ return b.batch === 'FD'; }), ya = b13.filter(function(b){ return b.batch === 'YA'; });
  var nAct1 = DT13.states.filter(function(s){ return s.act === 1; }).length, nAct2 = DT13.states.filter(function(s){ return s.act === 2 && s.kind !== 'phase'; }).length;
  var tiles = [[nAct1,'states of the thaw, from the Glacial Maximum to the Climatic Optimum'],[nAct2,'epochs and volcanic winters of the long seasons, in every game'],
    [1,'new terrain: Shelf Plain, the dry continental shelf'],[fd.length,'wonders of the Ice Age world'],[ya.length,'builds of the epochs'],
    [e13.length,'true stories of the ice and the seasons'],[DT13.markers.length,'hidden markers that gate them'],[DT13.spawns.length,'megafauna spawn rules repaired']];
  var toc = [['d13-round','The round'],['d13-map','The map option'],['d13-shelf','Shelf Plain'],['d13-guard','No city cut off'],['d13-states','States and epochs'],['d13-pace','Pace and forecast'],
    ['d13-question','The question'],['d13-builds','Wonders and builds'],['d13-markers','Markers'],['d13-stories','Stories'],['d13-fauna','Megafauna'],['d13-engine','Rivals'],['d13-bench','What the bench saw'],['d13-limits','Limits']]
    .map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var guide = inRound(D.pages, 13)[0];
  var status = '<p class="pend"><b>'+(DT13.installed ? 'Round 13 installed '+esc(DT13.installed) : 'Round 13 - written, reviewed and tested by the bench; not yet installed')+'.</b> '+
    (DT13.installed ? 'This page reads the round from the installed game. ' : 'This page reads the round from its staged files of '+esc(DT13.staged)+'; the game shows the same once it is installed. ')+
    (guide ? 'The game explains the round in its own Civilopedia pages, starting with '+ilink(guide.id, guide.t)+'.' : '')+'</p>';
  // the round
  var arow = DT13.acts.map(function(a){ return '<tr>'+tc('Act', 'Act '+esc(a.act)+': '+esc(a.n), 'wrap-cell')+tc('Batches', esc(a.batches), 'wrap-cell')+tc('Status', esc(a.status), 'wrap-cell')+'</tr>'; });
  var round = d13sec('d13-round', 'The round',
    'Round 13 makes the world itself a character with a history. Caveman2Cosmos begins in the Pleistocene, so a new game on the Sol map can begin in an Ice Age - ice over the north, the seas low, the continental shelf dry land - and thaw into today\'s world as the civilizations advance. Afterwards the climate keeps moving through the real epochs of history, from the drying of the green Sahara to the Little Ice Age. The map changes only on plots the player can see, every change is forecast, city plots never change, and no city is ever cut off by the sea. No technology is added and the tree is unchanged.',
    w12table(['Act','Batches','Status'], arow)+
    w12p('To take the round out again (game closed, in the mod\'s HorizonsDev folder): <code>'+esc(DT13.remove.all)+'</code>; Act II alone: <code>'+esc(DT13.remove.II)+'</code>'+(DT13.remove.map ? '; the map alone: <code>'+esc(DT13.remove.map)+'</code>; the guide alone: <code>'+esc(DT13.remove.guide)+'</code>' : '')+'. A save made with the round cannot be loaded after DT, FD or YA is removed; saves from before and new games are fine.'+(DT13.remove.engine ? ' The rivals engine is a separate step: back to the engine before it with <code>'+esc(DT13.remove.engine)+'</code>.' : '')+' The repairs stay: the megafauna latitudes of Act 0 and the 120 names of earlier rounds that lost their colon (the game showed only the words before it).'));
  // the map option
  var map = d13sec('d13-map', 'The map option: World age',
    'The Sol map script (revision 4) has a second custom option, "'+esc(M.option)+'". It is set on the custom-game setup screen only; a running game cannot switch.',
    '<ul class="eff"><li><b>'+esc(M.ice)+'</b> - the default. The script makes today\'s Earth first, then lays the glacial world over it and keeps every changed plot\'s present-day state for the thaw.</li>'+
    '<li><b>'+esc(M.holo)+'</b> - the map exactly as before. The long seasons of Act II still come.</li>'+
    '<li>Starts are chosen as if the sea had already risen: the start\'s land area of today must hold at least '+M.minArea+' plots, and shelf counts as water.</li>'+
    '<li>On an Ice Age map a start also needs warm land: at least '+M.warmRing+' of the 24 plots of its first two rings must be land that is not ice, permafrost, tundra, jagged, shelf or a peak (with a counted fallback when no plot has that many).</li>'+
    '<li>Other map scripts start in today\'s world; Act II works on any map.</li></ul>');
  // Shelf Plain
  var S = DT13.shelf;
  var shelf = d13sec('d13-shelf', 'Shelf Plain',
    'The only new terrain: the exposed continental shelf of the Ice Age - Beringia, Doggerland, Sunda, Sahul. Its name is the warning: the sea will take it back.',
    '<div class="minis"><div class="mini"><div class="card-h">'+icon(S.ic,40)+'<div class="card-t"><b>'+esc(S.n)+'</b><div class="meta">'+newtag({r:13})+'<span>terrain</span></div></div></div>'+
    '<dl class="kv"><dt>Yield</dt><dd>'+yieldChips(S.y)+'</dd><dt>Movement</dt><dd>'+S.move+'</dd><dt>Cities</dt><dd>none can be founded on it</dd>'+
    '<dt>Improvements</dt><dd>farms and cottages only with fresh water (a river mouth, a lake edge); lost when the plot drowns, and the forecast counts them</dd></dl>'+
    '<details><summary>Civilopedia</summary><div style="font-size:.9rem">'+S.pedia+'</div></details></div></div>'+
    w12p('Always flat, without a resource or a feature. When the thaw is over, every Shelf Plain still dry becomes Plains for good. Its yields are 1 food and 1 commerce on purpose: the game\'s start normaliser, which improves poor land around the capitals, picks any terrain with more food and production, and laid Shelf Plain beside capitals before (decision 27); a Shelf Plain without a stored history becomes Plains when the game starts or loads.'));
  // guarantees
  var guard = d13sec('d13-guard', 'No city is ever cut off by the sea',
    'The player\'s own condition for the round (decision 21): cities cannot move, so the map must never strand one.',
    '<ol class="eff"><li><b>Starts as if the sea were high.</b> A start is judged with shelf as water, on a land area of today of at least '+M.minArea+' plots, with at least '+M.warmRing+' warm land plots in its first two rings.</li>'+
    '<li><b>No city on Shelf Plain</b> - neither for people nor for the computer players.</li>'+
    '<li><b>A city holds its doorstep.</b> The eight plots around any city never drown and never turn to water; a razed city releases them.</li>'+
    '<li><b>A city keeps its land road.</b> At the end of the thaw every city stands on a land area of at least 40 plots, or on the one it was founded on: where the sea would make a small island of it, a causeway of shelf plots to the mainland is kept (decision 30).</li></ol>'+
    w12p('A city may still lose Shelf Plain in its outer rings, which becomes workable coast, often with fish.')+
    w12p('Units never hold land (decision 31): a unit on a plot that is about to drown is moved to the nearest plot it may enter anywhere on the map, else to its owner\'s nearest city; only an animal or barbarian with neither is removed. Its owner is told when it went far.'));
  // states
  var srow = DT13.states.map(function(s){
    return '<tr id="d13s-'+s.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))">'+tc('State', '<b>'+esc(s.n)+'</b><small>'+esc(s.id)+(s.of ? ', part of '+esc(DT13S[s.of].n) : '')+'</small>', 'wrap-cell')+
      tc('Kind', esc(s.act === 1 ? 'Act I state' : s.kindN), 'wrap-cell')+tc('Column', s.col ? fmt(s.col) : 'start')+tc('Era', D.eras[s.era])+
      tc('Dials', esc(d13dials(s))+(s.rest ? '<small>after its short span: '+esc(DT13S[s.rest].n)+'\'s dials</small>' : ''), 'wrap-cell')+tc('Real model', esc(_cap(s.model)), 'wrap-cell')+'</tr>'; });
  W12NUM['Column'] = 1;
  var states = d13sec('d13-states', 'States and epochs, with their real dates',
    'A state is scheduled the first time any civilization learns a technology of its column (or later). Act I runs only in an Ice Age game and always thaws; Act II runs in every game, also in a running one from the column it has reached (epochs already past are marked as past without a change). A winter adds a row of cold for '+P.WINTER+' turns at Normal speed and stays partial: it bites part of the margin and eases.',
    w12table(['State','Kind','Column','Era','Dials','Real model'], srow));
  // pace
  var orow = DT13.overlay.map(function(o){ return '<li><b>'+esc(o.c)+'</b>: '+esc(listAnd(o.k.map(function(k){ return {drown:'drowns', lakefill:'a lake fills', dry:'dries', emerge:'land emerges', green:'greens', lakedry:'a lake falls dry', 'seaice-':'sea ice melts', thaw:'thaws', veg:'the vegetation moves', freeze:'freezes', 'seaice+':'sea ice forms'}[k] || k; })))+'</li>'; }).join('');
  var pace = d13sec('d13-pace', 'Pace and forecast',
    'Every change is announced '+P.FORECAST+' turns ahead at Normal speed (scaled by the game speed, at most '+P.FORECAST_MAX+'); the forecast before a drowning counts the plots within reach of your cities and their improvements and routes.',
    '<ul class="eff"><li><b>A time budget, not a span.</b> A state changes at most '+P.budget+' units of map work a turn: a terrain change with its redraw costs '+P.costs.terrain+', a drowning '+P.costs.drown+', a feature change '+P.costs.feature+'. On the player\'s computer that is about 1.6 s a turn. A state takes at least '+P.SPAN+' turns at Normal speed (at most '+P.SPAN_MAX+' scaled).</li>'+
    '<li><b>Land bridges</b> are cut on the last turn of a state, with one rebuild of the map\'s areas.</li>'+
    '<li><b>Worked land holds.</b> In Act II a plot with an improvement never changes: the climate never removes an improvement.</li>'+
    '<li><b>Drowned shelf</b> gets back the sea resource it had, or, by chance ('+(P.FISH_PERMILLE / 10)+'%), fish, clams or crabs.</li>'+
    '<li><b>The forecast overlay</b> (Alt+Ctrl+F, also on the World page of the History screen) colours the plots of the coming change:<ul>'+orow+'</ul></li>'+
    '<li><b>The World page</b> of the History screen: the climate now and its real model, the forecast, the running change, the answer, a cold curve and the past states with their years.</li></ul>');
  // question
  var Q = DT13.question;
  var qrow = Q.answers.map(function(a){ return '<li><b>'+esc(a.t)+'</b><br><span style="font-size:.9rem">'+esc(a.help)+'</span></li>'; }).join('');
  var question = d13sec('d13-question', 'The question: Living, Gentle or Still',
    'Asked once to a human player, '+Q.after+' turns after the round begins in a game. Until it is answered, and in a game without a human player, the answer is Living.',
    (Q.art && PICS['e:'+Q.art] ? '<div class="gal"><figure>'+spr('e:'+Q.art, 'The question', 'The question')+'<figcaption>The question\'s painting</figcaption></figure></div>' : '')+
    '<div style="font-size:.92rem;max-width:80ch">'+Q.text+'</div><ul class="eff">'+qrow+'</ul>'+
    w12p('The core game\'s unannounced global-warming event is held back under Living and Gentle and comes as the core wrote it under Still.'));
  // builds
  function brow(b){ var x = DT13.buildings.filter(function(y){ return y.id === b.id; })[0];
    return '<tr>'+tc('Building', icon(b.ic,24)+' '+blink(b.id)+(b.cls === 'NW' ? ' <span class="tag tag-NW">National</span>' : b.cls === 'B' ? ' <span class="tag">building</span>' : ''), 'wrap-cell')+
      tc('Technology', esc(b.tech || '–')+(b.era !== null ? '<small>'+D.eras[b.era]+'</small>' : ''), 'wrap-cell')+tc('Cost', fmt(b.cost))+tc('Needs', listAnd(x.gate.map(d13mark)), 'wrap-cell')+tc('What it gives', esc(b.eff.join('; ')) || '–', 'wrap-cell')+'</tr>'; }
  W12NUM['Cost'] = 1;
  var builds = d13sec('d13-builds', 'Wonders and builds',
    'Every card is in the Buildings view: collection "Wonders of the Ice Age" and "Builds of the epochs".',
    '<h3>Act I: the Ice Age world ('+fd.length+')</h3>'+w12p('Wonders of real Ice Age places, buildable only in a game that began in the Ice Age (and Cantre\'r Gwaelod only for a player who lost land to the sea).')+
    w12table(['Building','Technology','Cost','Needs','What it gives'], fd.map(brow))+
    '<h3>Act II: the epochs ('+ya.length+')</h3>'+w12p('A wonder of an epoch becomes buildable once its epoch has begun and stays so ("because it happened"); the two ordinary buildings only while their epoch lasts - unfinished work stops when it ends. Under the answer Still no new epoch begins.')+
    w12table(['Building','Technology','Cost','Needs','What it gives'], ya.map(brow)));
  // markers
  var mrow = DT13.markers.map(function(m){ var by = b13.filter(function(b){ return DT13.buildings.filter(function(y){ return y.id === b.id && y.gate.indexOf(m.id) >= 0; }).length; });
    return '<tr id="d13m-'+m.id+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))">'+tc('Marker (as the game names it)', esc(m.n), 'wrap-cell')+tc('Granted to', esc(m.rule), 'wrap-cell')+tc('Needed by', by.length ? listAnd(by.map(function(b){ return blink(b.id); })) : '–', 'wrap-cell')+'</tr>'; });
  var markers = d13sec('d13-markers', 'Markers', 'Hidden buildings the round grants in the cities; their names are the requirements the game shows.',
    w12table(['Marker (as the game names it)','Granted to','Needed by'], mrow));
  // stories
  var st = DT13.stories.map(function(s){ var S_ = DT13S[s.state];
    var list = s.ids.map(function(id){ var e = EVX[id]; return '<li>'+ilink(id, e.title)+' <small class="muted">'+esc(e.when)+(e.pace.phase === 'after' ? '; also after the state' : '')+'</small></li>'; }).join('');
    var mp = s.minPop && s.minPop.length ? (s.minPop.join(' / ') === '1' ? '; any city' : '; a city of '+s.minPop.join(' / ')+' or more') : '';
    return '<div class="mini"><b>'+esc(S_.n)+'</b><p class="muted" style="font-size:.86rem">'+esc(S_.act === 1 ? 'Act I, Ice Age games only' : S_.kindN)+'; column '+(S_.col || 'start')+mp+'</p><ul class="moved">'+list+'</ul></div>'; }).join('');
  var stories = d13sec('d13-stories', 'Stories of the ice and the seasons',
    plural(e13.length,'true story','true stories')+', by state: the first footprints by an Ice Age lake, the drowned land of Doggerland, the frost fairs on the Thames. A story comes to a civilization in one of its cities while its state lasts (some also later), on every '+P.STORY_SPACING+'th turn, at most one a turn. The Ice Age stories come to any city, even one of a single citizen; the later ones need a town of the size each state names. Each has its card with the story, the choices and their effects on the Events tab.',
    '<div class="minis">'+st+'</div>');
  // megafauna
  var frow = DT13.spawns.map(function(x){ return '<tr>'+tc('Animal', esc(x.n), 'wrap-cell')+tc('Latitudes before', x.before ? x.before[0]+' to '+x.before[1] : '–')+tc('Latitudes now', x.after ? x.after[0]+' to '+x.after[1] : '–')+tc('Also on Shelf Plain', x.shelf ? 'yes' : '')+'</tr>'; });
  var fauna = d13sec('d13-fauna', 'Act 0: megafauna in the right latitudes',
    'The animals of round 8 were given latitudes in real degrees, but the game\'s latitude runs to its own pole at 14 on the Sol map, so most of them never appeared. All '+DT13.spawns.length+' rules are rescaled; the Woolly Rhinoceros and the Irish Elk also roam Shelf Plain. The repair stays even if round 13 is removed.',
    w12table(['Animal','Latitudes before','Latitudes now','Also on Shelf Plain'], frow));
  // engine
  var engine = d13sec('d13-engine', 'Rivals: engine '+esc(E.name),
    'The test bench found that in a new game no computer player ever founded a second city. A rebuilt engine changes three things for computer players with one to three cities in the early eras - never for a human player, and saves stay compatible.',
    '<ul class="eff">'+E.items.map(function(t){ return '<li>'+esc(t)+'</li>'; }).join('')+'</ul>'+
    (E.stageR ? w12p('Tested in the game on the player\'s save, '+E.stageR.turns+' turns against the engine in use: '+E.stageR.cities+' new cities of computer players (without it '+E.stageR.cities15b+'), '+E.stageR.grew+' of '+E.stageR.ais+' computer players grew (without it '+E.stageR.grew15b+'); turns were not slower; saves load both ways.') : '')+
    w12p('Status: '+esc(E.name)+' built (DLL sha1 '+esc(E.sha1)+'), '+(E.installed ? 'installed' : 'not installed')+'; its test in the game '+(E.test === 'passed' ? 'passed' : 'is '+esc(E.test))+(E.final ? '; the final engine is '+esc(E.final) : '')+'. It is a separate step of the install'+(DT13.remove.engine ? ' and can be taken back on its own' : '')+'.'));
  // bench
  var trow = B.thaw.map(function(x){ return '<tr>'+tc('State', d13state(x.state))+tc('Begins', 'turn '+fmt(x.begins))+tc('Plot changes', fmt(x.changes))+tc('Turns that change plots', fmt(x.pulse))+tc('Seconds a changing turn', String(x.mean))+tc('Its last turn', String(x.held)+' s')+'</tr>'; });
  ['Begins','Plot changes','Turns that change plots','Seconds a changing turn','Its last turn'].forEach(function(k){ W12NUM[k] = 1; });
  var bench = d13sec('d13-bench', 'What the test bench saw',
    'Measured in the game on a Giant Sol map at Snail speed with 18 civilizations (content\\r13\\BENCH_R13.md), before the round\'s last fixes.',
    '<ul class="eff"><li><b>Cost.</b> A terrain change costs '+esc(B.terrainMs)+' ms with its redraw; a drowning '+esc(B.drownS)+' s. These numbers set the time budget.</li>'+
    '<li><b>An Ice Age world</b> as generated: ice on '+B.icePct+'% of the land (measured before decision 29 made the sheet deeper; with the deeper sheet the game\'s own map has ice on 22.8% and the cold zone on 33.2% of the land, and the bench is measuring it again), '+fmt(B.dryShelf)+' plots of dry shelf ('+fmt(B.shelfPlain)+' of them Shelf Plain), '+fmt(B.seaIce)+' plots of sea ice; memory peak '+fmt(B.memMB)+' MB.</li>'+
    '<li><b>The whole thaw</b> with every key column given at once: turns '+B.thawFrom+' to '+B.thawTo+' ('+fmt(B.thawTurns)+' turns, '+fmt(B.pulseTurns)+' of them changing plots); no plot next to a city drowned; of '+fmt(B.stored)+' stored plots '+fmt(B.atTarget)+' ended at their target, '+B.held+' held, '+B.others+' changed by other parts of the game, '+B.unexplained+' unexplained.</li></ul>'+
    w12table(['State','Begins','Plot changes','Turns that change plots','Seconds a changing turn','Its last turn'], trow));
  var limits = d13sec('d13-limits', 'Known limits', '',
    '<ul class="eff"><li>The look of Shelf Plain, the ice margin and the sea ice in the game has not been photographed yet.</li>'+
    '<li>Rivers still show on the ice; a bay closed off by shelf reads as a lake until the sea returns.</li>'+
    '<li>World age can only be chosen when a game is set up.</li><li>A volcanic winter stays partial.</li>'+
    '<li>Act III, the Anthropocene, is left to a later round; the modern warming (the last epoch) is in.</li></ul>');
  return '<p class="lead">Round 13, "Deep Time", gives the world a history: a new game on the Sol map can begin in an Ice Age with a dry continental shelf and thaw in six states as the civilizations advance, and in every game the climate moves through the real epochs of history, with three volcanic winters. Wonders of the Ice Age world and of the epochs, and true stories, come with it. Every change of the map is forecast, and no city is ever cut off by the sea.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+esc(t[1])+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+map+shelf+guard+states+pace+question+builds+markers+stories+fauna+engine+bench+limits;
}
/* the round's part of the Overview */
function overview13(C){
  if (!DT13) return '';
  var cards = [
    ['deeptime',null,'The Thaw', plural(DT13.states.filter(function(s){ return s.act === 1; }).length,'state'), 'An Ice Age start on the Sol map that thaws as the civilizations advance.', 13],
    ['deeptime',null,'The Long Seasons', plural(DT13.states.filter(function(s){ return s.act === 2 && s.kind !== 'phase'; }).length,'epoch'), 'The real climate epochs of history, in every game.', 13],
    ['buildings','iceage','Wonders of the Ice Age', inRound(D.buildings, 13).filter(function(b){ return b.coll === 'iceage'; }).length+' entries', 'Only in a game that began in the Ice Age.', 13],
    ['buildings','epoch','Builds of the epochs', inRound(D.buildings, 13).filter(function(b){ return b.coll === 'epoch'; }).length+' entries', 'Wonders that come with their epoch, and two that last only while it lasts.', 13],
    ['events',null,'Stories of the ice and the seasons', plural(inRound(D.events, 13).length,'story','stories'), 'True stories from the Ice Age lakes to the frost fairs.', 13],
    ['guide',null,'Guide pages and hints', inRound(D.pages, 13).length+' pages, '+inRound(D.hints, 13).length+' hints', 'Civilopedia pages for the round.', 13]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 13: Deep Time'+(DT13.installed ? '' : ' (not yet installed)')+'</h2><p class="lead">The thirteenth round gives the world a history: an Ice Age start with a dry continental shelf that thaws in six states, the climate epochs of history with volcanic winters, and the wonders and true stories that go with them. Every entry it added carries a Round 13 label; the twelfth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* ---------- end of round 13 ---------- */
/* ---------- cavalcade (round 14) ---------- */
/* Round 14 "Cavalcade": D.cavalcade, read by build_r14.py from HZ\final. Its buildings are cards of D.buildings (round 14,
   collections cthread / cwonder / cinfill); its technologies and civics use the cards of rounds 7 and 8 (techCard,
   civicCard). This tab shows the round as a whole: the weave, the 26 threads with their technologies, buildings, two World
   Wonders and capstone, the dated wonders, the infill buildings, the civics by category and the counts. Effects are worded
   from the files. Spliced into the round-13 template by build_r14.py. */
var C14 = D.cavalcade || null;
var C14X = {}, C14T = {};
if (C14){
  C14.techs.forEach(function(t){ C14X[t.id] = t; TPX[t.id] = t; });
  C14.civics.forEach(function(c){ TCX[c.id] = c; });
  C14.threads.forEach(function(th){ C14T[th.id] = th; if (th.cap) TP_CAP[th.id] = th.cap; });
}
var C14NUM = {'Technologies':1,'Buildings':1,'World Wonders':1,'National Wonders':1,'WW':1,'NW':1,'B':1,'Civics':1,'Cost':1,'Columns':1,'Capstone':0,'Other NW':1,'Ordinary':1,'Capstones':1};
function c14table(head, rows, foot){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h){ return '<th'+(C14NUM[h] ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody>'+(foot ? '<tfoot>'+foot+'</tfoot>' : '')+'</table></div>'; }
function c14sec(id, title, lead, body){ return '<div class="sec" id="'+id+'"><h2>'+title+'</h2>'+(lead ? '<p class="lead">'+lead+'</p>' : '')+body+'</div>'; }
function c14b(id){ return BIX[id] ? blink(id) : esc(id); }
function c14row(id, extra){
  var b = BIX[id]; if (!b) return '';
  return '<tr>'+(extra || '')+tc('Building', icon(b.ic,24)+' '+blink(id)+(b.cls !== 'B' ? ' <span class="tag tag-'+b.cls+'">'+(b.cls === 'WW' ? 'World' : 'National')+'</span>' : ''), 'wrap-cell')+
    tc('Technology', esc(b.tech || '–')+(b.era !== null ? '<small>'+D.eras[b.era]+'</small>' : ''), 'wrap-cell')+tc('Cost', fmt(b.cost))+tc('What it gives', esc(b.eff.join('; ')) || '–', 'wrap-cell')+'</tr>';
}
function c14thread(th){
  var cap = th.cap ? BIX[th.cap] : null, C = C14.caps.filter(function(c){ return c.id === th.cap; })[0];
  var ww = th.ww.concat(th.cap ? [th.cap] : []).map(function(id){ var b = BIX[id];
    return '<figure class="c14w">'+(b.sp && PICS['p:'+b.sp] ? spr('p:'+b.sp, b.n, 'Painting shown when '+b.n+' is completed') : '')+'<figcaption>'+blink(id)+' <small class="muted">'+esc(b.tech || '')+'</small></figcaption></figure>'; }).join('');
  return '<div class="sec thread" id="c14-'+th.id+'"><div class="thread-h"><h2>'+esc(th.n)+'</h2><span class="muted">'+esc(th.scope)+'</span></div>'+
    '<p class="lead">'+plural(th.techs.length,'technology','technologies')+' from column '+th.col0+' ('+D.eras[th.era0]+') to column '+th.col1+' ('+D.eras[th.era1]+'); '+plural(th.nB,'building')+', '+plural(th.nWW,'World Wonder')+(th.nNW ? ', '+plural(th.nNW,'other National Wonder') : '')+(cap ? ' and the capstone '+blink(th.cap) : '')+'.</p>'+
    (cap && C ? '<div class="mini" style="max-width:80ch"><b>The capstone</b><p style="font-size:.9rem">'+blink(th.cap)+' ('+fmt(cap.cost)+' hammers, on '+tpTech(C.tech, TPX[C.tech] ? TPX[C.tech].n : cap.tech)+')'+(C.need.length ? ' needs '+listAnd(C.need.map(function(x){ return x.k+' × '+c14b(x.id); }))+' in the empire' : '')+'. '+esc(cap.eff.join('; '))+'.</p></div>' : '')+
    (ww ? '<span class="src">The two World Wonders and the capstone of the thread</span><div class="gal">'+ww+'</div>' : '')+
    '<div class="techs">'+th.techs.map(function(id){ return techCard(C14X[id]); }).join('')+'</div></div>';
}
function cavalcadeView(){
  if (!C14) return '';
  if (RF && RF !== 14) return '<div class="empty"><p>The Cavalcade is new in round 14.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = C14.counts, W = C14.weave;
  var tiles = [[W.n,'technologies in '+C14.threads.length+' threads'],[C.buildings,'buildings: '+C.WW+' World Wonders, '+C.caps+' capstones, '+(C.NW ? C.NW+' other National Wonders, ' : '')+C.B+' ordinary'],
    [C.wonders,'World Wonders with a date'],[C.infill,'infill buildings'],[C.civics,'civics in '+C.cats+' categories']];
  var toc = [['c14-round','The round'],['c14-threads','Threads'],['c14-caps','Capstones'],['c14-wonders','Wonders with a date'],['c14-infill','Infill'],['c14-civics','Civics'],['c14-counts','Counts']].map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var thToc = C14.threads.map(function(th){ return '<button type="button" class="chip" data-scroll="c14-'+th.id+'">'+esc(th.n)+'</button>'; }).join('');
  var first = W.firstTechs.map(function(id){ return tpTech(id, C14X[id].n); });
  var status = '<p class="pend"><b>'+(C14.installed ? 'Round 14 installed '+esc(C14.installed) : 'Round 14 - not yet installed')+'.</b> No help text of the game was written for this round yet: every effect on this tab and on the round\'s cards is worded from the files (help text from the files, not from the game). Read from the assembled files an install copies. Engine rebuilt18 was installed on 6 December 2026: after a recalculation of the modifiers the game no longer counts a "+N from every X in your empire" bonus twice, and the computer players now value those bonuses, the capstones\' among them.</p>';
  var eraRows = Object.keys(W.eras).map(function(e){ return '<tr>'+tc('Era', esc(e), 'wrap-cell')+tc('Technologies', fmt(W.eras[e]))+'</tr>'; });
  var round = c14sec('c14-round', 'The round',
    'The fourteenth round is a fourth weave: '+W.n+' technologies in '+C14.threads.length+' new threads of everyday history, each with its buildings, two World Wonders and a capstone; '+C.wonders+' more World Wonders with a date, from the Mouseion of Alexandria on; '+C.infill+' buildings that fill the gaps between the threads of earlier rounds; and '+C.civics+' civics on the existing ladders. Nothing of it sits before live column '+W.firstLive+' (the player\'s game stands in column 32); the first round-14 technologies stand in column '+W.first+' of the round-14 tree ('+listAnd(first)+').',
    '<div class="tech-grid"><div><span class="src">The weave</span><p style="font-size:.92rem;max-width:80ch">Each technology is woven into the tree with older technologies before it; '+fmt(W.rel)+' installed technologies now need one of them ('+W.relAnd+' by a new prerequisite, '+W.relOr+' by an alternative path; '+W.relCore+' of the core game, '+W.relPack+' of earlier rounds), and the pack\'s part of the tree grows to '+fmt(W.pack)+' technologies. Rounds 7 to 12 keep their technologies and prerequisites; only the weave edges of the plan were added. Columns on this tab are those of the round-14 tree.</p></div>'+
    '<div>'+c14table(['Era','Technologies'], eraRows)+'</div></div>');
  var threads = '<div class="sec" id="c14-threads"><h2>The twenty-six threads</h2><p class="lead">Each thread follows one part of everyday life through history: its technologies in the order of the tree (each with what it needs, what now needs it, its quotation and what it unlocks), its two World Wonders and the capstone that crowns it.</p>'+
    '<div class="controls"><div class="row"><span class="label">Thread</span><div class="toc">'+thToc+'</div></div></div></div>'+C14.threads.map(c14thread).join('');
  var crow = C14.caps.map(function(c){ var th = C14T[c.th], b = BIX[c.id];
    return '<tr>'+tc('Thread', '<button type="button" class="linkbtn" data-scroll="c14-'+c.th+'">'+esc(th.n)+'</button>', 'wrap-cell')+tc('Capstone', icon(b.ic,24)+' '+blink(c.id), 'wrap-cell')+
      tc('Technology', (TPX[c.tech] ? tpTech(c.tech, TPX[c.tech].n) : esc(b.tech))+(c.col !== null ? '<small>column '+c.col+'</small>' : ''), 'wrap-cell')+tc('Cost', fmt(c.cost))+
      tc('Needs', c.need.length ? listAnd(c.need.map(function(x){ return x.k+' × '+c14b(x.id); })) : '–', 'wrap-cell')+'</tr>'; });
  var caps = c14sec('c14-caps', 'Capstones', 'Each thread is crowned by a National Wonder that needs the thread\'s ordinary buildings in the empire. Every capstone has its painting.', c14table(['Thread','Capstone','Technology','Cost','Needs'], crow));
  var byG = {}; C14.groups.forEach(function(g){ byG[g.k] = g; });
  var wrows = C14.wonders.map(function(w){ var b = BIX[w.id];
    return '<tr>'+tc('Date', esc(w.date || '–'), 'wrap-cell')+tc('Wonder', icon(b.ic,24)+' '+blink(w.id), 'wrap-cell')+tc('Place', esc(w.place || '–')+(w.region ? '<small>'+esc(w.region)+'</small>' : ''), 'wrap-cell')+
      tc('Technology', esc(b.tech || '–')+(b.era !== null ? '<small>'+D.eras[b.era]+'</small>' : ''), 'wrap-cell')+tc('Cost', fmt(b.cost))+tc('What it gives', esc(b.eff.join('; ')) || '–', 'wrap-cell')+'</tr>'; });
  var gal = C14.wonders.filter(function(w){ return BIX[w.id].sp && PICS['p:'+BIX[w.id].sp]; }).map(function(w){ var b = BIX[w.id];
    return '<figure>'+spr('p:'+b.sp, b.n+(w.date ? ' ('+w.date+')' : ''), 'Painting of '+b.n)+'<figcaption>'+esc(b.n)+(w.date ? ' <small class="muted">'+esc(w.date)+'</small>' : '')+'</figcaption></figure>'; }).join('');
  var wonders = c14sec('c14-wonders', 'Wonders with a date', plural(C.wonders,'World Wonder')+' of real places, each at the technology of its date, in the order of their dates. Their cards are in the Buildings view (collection "Wonders with a date"); click a painting to enlarge it.',
    c14table(['Date','Wonder','Place','Technology','Cost','What it gives'], wrows)+'<div class="gal">'+gal+'</div>');
  var infill = c14sec('c14-infill', 'Infill', plural(C.infill,'building')+' that fill the gaps the earlier threads left: offices, works and institutions at technologies that unlocked little. Their cards are in the Buildings view (collection "Infill buildings").',
    C14.groups.filter(function(g){ return g.g === 'infill'; }).map(function(g){
      var ids = g.ids.slice().sort(function(a, b){ return (BIX[a].tx || 0) - (BIX[b].tx || 0) || BIX[a].n.localeCompare(BIX[b].n); });
      return '<div class="civcat"><h3>'+esc(_cap(g.n))+' <small class="muted">('+g.k+', '+plural(ids.length,'building')+')</small></h3>'+c14table(['Building','Technology','Cost','What it gives'], ids.map(function(id){ return c14row(id); }))+'</div>';
    }).join(''));
  var civics = c14sec('c14-civics', 'Civics', plural(C.civics,'civic')+' on the ladders of '+plural(C.cats,'category','categories')+' that exist already: each new rung sits between two older ones and is a win over the rung before it.',
    C14.cats.map(function(cat){ return '<div class="civcat"><h3>'+esc(cat.n)+' <small class="muted">('+plural(cat.civics.length,'civic')+')</small></h3><div class="minis">'+cat.civics.map(function(id){ return civicCard(TCX[id]); }).join('')+'</div></div>'; }).join(''));
  var erow = C.byEra.filter(function(r){ return r.techs || r.WW || r.NW || r.B || r.civics; }).map(function(r){ return '<tr>'+tc('Era', esc(r.era), 'wrap-cell')+tc('Technologies', fmt(r.techs))+tc('World Wonders', fmt(r.WW))+tc('National Wonders', fmt(r.NW))+tc('Buildings', fmt(r.B))+tc('Civics', fmt(r.civics))+'</tr>'; });
  var trow = C14.threads.map(function(th){ return '<tr>'+tc('Thread', '<button type="button" class="linkbtn" data-scroll="c14-'+th.id+'">'+esc(th.n)+'</button>', 'wrap-cell')+tc('Technologies', fmt(th.techs.length))+tc('Columns', th.col0+'–'+th.col1)+tc('B', fmt(th.nB))+tc('WW', fmt(th.nWW))+tc('Capstone', th.cap ? c14b(th.cap) : '–', 'wrap-cell')+tc('Other NW', fmt(th.nNW))+'</tr>'; });
  var brow = C14.batches.map(function(b){ var c = C.batch[b.k];
    return '<tr>'+tc('Batch', esc(b.k))+tc('What', esc(_cap(b.n))+'<small>'+esc(b.g)+'</small>', 'wrap-cell')+tc('Technologies', c.t ? fmt(c.t) : '–')+tc('Buildings', c.b ? fmt(c.b) : '–')+tc('WW', c.WW ? fmt(c.WW) : '–')+tc('NW', c.NW ? fmt(c.NW) : '–')+tc('B', c.B ? fmt(c.B) : '–')+tc('Civics', c.c ? fmt(c.c) : '–')+'</tr>'; });
  var counts = c14sec('c14-counts', 'Counts', 'Every number counted from the assembled files by the page\'s builder.',
    c14table(['Era','Technologies','World Wonders','National Wonders','Buildings','Civics'], erow)+c14table(['Thread','Technologies','Columns','B','WW','Capstone','Other NW'], trow)+c14table(['Batch','What','Technologies','Buildings','WW','NW','B','Civics'], brow));
  return '<p class="lead">Round 14 is a cavalcade of everyday history: the deed and the measure, the vote and the post, the bell, the clock and the archive, each a thread of technologies with its buildings and wonders, and wonders with a date for the ages the earlier rounds left thin.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+threads+caps+wonders+infill+civics+counts;
}
/* the round's part of the Overview */
function overview14(C){
  if (!C14) return '';
  var b14 = inRound(D.buildings, 14);
  function c14(k){ return b14.filter(function(b){ return b.coll === k; }); }
  var cards = [
    ['cavalcade',null,'The fourth weave', plural(C14.techs.length,'technology','technologies'), 'Twenty-six threads of everyday history, each with buildings, two World Wonders and a capstone.', 14],
    ['buildings','cthread','Buildings of the threads', c14('cthread').length+' entries', 'Ordinary buildings, World Wonders and capstones of the threads.', 14],
    ['buildings','cwonder','Wonders with a date', c14('cwonder').length+' entries', 'World Wonders of real places, each at the technology of its date.', 14],
    ['buildings','cinfill','Infill buildings', c14('cinfill').length+' entries', 'Buildings for the technologies that unlocked little.', 14],
    ['cavalcade',null,'New rungs on the ladders', plural(C14.civics.length,'civic'), 'Civics between the older rungs of existing categories.', 14]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 14: Cavalcade'+(C14.installed ? '' : ' (not yet installed)')+'</h2><p class="lead">The fourteenth round weaves a fourth set of technologies into the tree, in twenty-six threads of everyday history, with their buildings, wonders and civics. Every entry it added carries a Round 14 label; the thirteenth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* ---------- end of round 14 ---------- */
/* ---------- voyages (round 15) ---------- */
/* Round 15 "The Long Voyages": D.voyages, read by build_r15.py from HZ\final. Its buildings are cards of D.buildings (round
   15, collection voyages), its team project a card of D.projects; its technologies use the cards of rounds 7 and 8
   (techCard). This tab shows the round as a whole: the nine technologies and the older technologies that now need them,
   the buildings, wonders and the project, the twelve stars (distance, flight, arrival and the word of each stage at Normal
   speed, what each stage gives, the planets as the Voyages tab of the History screen lists them), the 54 stories by
   group, the stage buttons and the event pictures. Effects are worded from the files. Spliced into the round-14 template
   by build_r15.py. */
var V15 = D.voyages || null;
var V15X = {}, V15S = {};
if (V15){
  V15.techs.forEach(function(t){ V15X[t.id] = t; TPX[t.id] = t; });
  V15.stars.forEach(function(s){ V15S[s.key] = s; });
}
var V15NUM = {'Distance':1,'Flight':1,'Arrival':1,'Column':1,'Cost':1,'Colony years':1,'Turns after arrival':1,'Research burst':1,'Technologies':1,'World Wonders':1,'National Wonders':1,'Buildings':1,'Projects':1,'Stories':1,'Word home':1};
function v15table(head, rows){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h){ return '<th'+(V15NUM[h] ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>'; }
function v15sec(id, title, lead, body){ return '<div class="sec" id="'+id+'"><h2>'+title+'</h2>'+(lead ? '<p class="lead">'+lead+'</p>' : '')+body+'</div>'; }
function v15b(id){ return BIX[id] ? blink(id) : esc(id); }
function v15turn(n){ return 'turn +'+n; }
function v15star(key){ var s = V15S[key]; return s ? '<button type="button" class="linkbtn" data-scroll="v15r-'+key+'">'+esc(s.n)+'</button>' : esc(key); }
function v15row(id){
  var b = BIX[id]; if (!b) return '';
  return '<tr>'+tc('Building', icon(b.ic,24)+' '+blink(id)+(b.cls !== 'B' ? ' <span class="tag tag-'+b.cls+'">'+(b.cls === 'WW' ? 'World' : 'National')+'</span>' : ''), 'wrap-cell')+
    tc('Technology', esc(b.tech || '–')+(b.era !== null ? '<small>'+D.eras[b.era]+'</small>' : ''), 'wrap-cell')+tc('Cost', fmt(b.cost))+
    tc('What it gives', esc(b.eff.join('; ')) || '–', 'wrap-cell')+tc('Requires', b.req.length ? esc(b.req.join('; ')) : '–', 'wrap-cell')+'</tr>';
}
function v15planets(s){
  if (!s.planets.length) return '<small class="muted">'+esc(s.pnote || '–')+'</small>';
  return '<ul class="moved">'+s.planets.map(function(p){
    return '<li'+(p.conf ? '' : ' class="muted"')+'>'+esc(p.n)+' - '+esc(p.kind)+' - '+esc(p.conf ? V15.atlas.conf : V15.atlas.cand)+'</li>'; }).join('')+'</ul>';
}
function v15stages(s){
  return '<ul class="moved">'+s.stages.map(function(g){
    return '<li>'+icon(g.ic,20)+' <b>'+esc(_cap(g.n))+'</b> <small class="muted">word home '+v15turn(g.news)+'</small><br><small>'+esc(g.eff.join('; ') || '–')+'</small></li>'; }).join('')+'</ul>';
}
function v15chart(){
  var K = V15.chart, S = K.S, c = S / 2, R = K.R;
  var rings = K.rings.concat([K.rim]).map(function(ly){ var r = ly * R / K.rim;
    return '<circle cx="'+c+'" cy="'+c+'" r="'+r.toFixed(1)+'" fill="none" stroke="'+(ly === K.rim ? '#8a8f99' : '#4a505c')+'" stroke-width="1"/>'+
      (ly === K.rim ? '' : '<text x="'+(c + 3)+'" y="'+(c - r - 3).toFixed(1)+'" fill="#8a8f99" font-size="10">'+ly+' ly</text>'); }).join('');
  var hours = [[0,'0h'],[6,'6h'],[12,'12h'],[18,'18h']].map(function(h){ var a = h[0] * 15 * Math.PI / 180;
    return '<text x="'+(c - (R + 12) * Math.sin(a)).toFixed(1)+'" y="'+(c - (R + 12) * Math.cos(a) + 4).toFixed(1)+'" fill="#8a8f99" font-size="10" text-anchor="middle">'+h[1]+'</text>'; }).join('');
  var stars = K.stars.map(function(p){
    return '<line x1="'+c+'" y1="'+c+'" x2="'+p.x+'" y2="'+p.y+'" stroke="#2e3440" stroke-width="1"/><circle cx="'+p.x+'" cy="'+p.y+'" r="3.5" fill="'+(V15S[p.key].kind === 'worldship' ? '#ffcf70' : '#8fd0ff')+'"/>'+
      '<text x="'+p.lx+'" y="'+p.ly+'" fill="#e6e6e6" font-size="11">'+esc(p.lab)+'</text>'; }).join('');
  var svg = '<svg viewBox="0 0 '+S+' '+S+'" role="img" aria-label="Chart of the twelve target stars" style="position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none">'+
    rings+hours+'<circle cx="'+c+'" cy="'+c+'" r="4" fill="#ffd84a"/><text x="'+(c + 6)+'" y="'+(c + 14)+'" fill="#ffd84a" font-size="10">Sun</text>'+stars+'</svg>';
  var plate = V15.plate && PICS[V15.plate] ? spr(V15.plate, 'The plate of the sky chart', 'The background plate of the Voyages chart') : '<span style="display:block;aspect-ratio:1/1;background:#05070c"></span>';
  return '<figure style="max-width:520px;margin:0"><div style="position:relative">'+plate+svg+'</div><figcaption class="muted" style="font-size:.86rem">'+esc(V15.atlas.caption)+' Gold: worldships; blue: seedships. Drawn here from the same star places and distances as the tab, over its painted plate.</figcaption></figure>';
}
function v15story(s){
  var meta = [];
  if (s.star) meta.push('Star: '+v15star(s.star));
  if (s.techs.length) meta.push('Needs '+listAnd(s.techs.map(function(t){ return tpTech(t.id, t.n); })));
  if (s.gate) meta.push('In a city with '+esc(s.gate));
  if (s.rule) meta.push('When '+esc(s.rule));
  var img = s.art && PICS['e:'+s.art] ? spr('e:'+s.art, s.n, 'Picture for the story '+s.n) : '';
  var ch = s.choices.map(function(c){ return '<li><b>'+c.t+'</b><ul><li>'+esc(c.eff.join('; '))+'</li></ul></li>'; }).join('');
  return '<article class="card" id="v15s-'+s.id+'"><div class="ev'+(img ? '' : ' noimg')+'">'+img+'<div class="ev-body"><h3>'+esc(s.n)+'</h3><div class="meta"><span class="tag tag-B">Story</span>'+newtag({r:15})+'<span>batch '+esc(s.b)+'</span></div>'+
    '<p class="muted" style="font-size:.86rem">'+meta.join('. ')+'.</p>'+(s.news ? '<p class="muted" style="font-size:.86rem"><i>News:</i> '+s.news+'</p>' : '')+'</div></div>'+
    '<p class="quote">'+s.text+'</p><ol class="choices">'+ch+'</ol></article>';
}
function voyagesView(){
  if (!V15) return '';
  if (RF && RF !== 15) return '<div class="empty"><p>The Long Voyages are new in round 15.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = V15.counts, Ru = V15.rules;
  var b15 = V15.b.map(function(id){ return BIX[id]; }).filter(Boolean);
  var tiles = [[C.stars,'stars with a ship of the Voyage'],[C.techs,'technologies, '+C.older+' older ones now need them'],[C.buildings,'buildings: '+C.WW+' World Wonders, '+C.NW+' National Wonders, '+C.B+' ordinary'],
    [C.projects,'team project'],[C.markers,'stage markers of the colonies'],[C.stories,'stories'],[C.planets,'planets in the Atlas: '+C.confirmed+' confirmed, '+C.candidates+' candidates']];
  var toc = [['v15-round','The round'],['v15-techs','Technologies'],['v15-older','Older technologies'],['v15-items','Buildings and wonders'],['v15-stars','The twelve stars'],['v15-stages','The four stages'],['v15-stories','Stories'],['v15-pictures','Pictures'],['v15-counts','Counts']]
    .map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var status = '<p class="pend"><b>'+(V15.installed ? 'Round 15 installed '+esc(V15.installed) : 'Round 15 - DESIGN - not installed')+'.</b> '+
    (V15.installed ? 'Read from the assembled files the install copied. ' : 'Read from the assembled files an install copies (HorizonsDev\\final), not from the game. ')+
    'No help text of the game was written for this round yet: every effect on this tab and on the round\'s cards is worded from the files.'+
    (V15.missing.length ? ' Missing from the files: '+esc(V15.missing.join('; '))+'.' : '')+'</p>';
  // the round
  var round = v15sec('v15-round', 'The round',
    'The twelve ships of the Voyage now really travel. A ledger knows where each ship is; it arrives after its real flight years, scaled to turns, and its colony grows through four stages. What comes home is information only - research and culture from a marker building per colony in the capital, a burst of research with each message, and the stories - and every message takes the light time of its star to reach home. Rivals launch by a rule of their own. A Voyages tab in the History screen shows the ships, the stars and the colonies.',
    '<ul class="eff"><li>One turn is '+Ru.yearsPerTurn+' years of flight or colony life at '+Ru.speedN+' speed (speed percent '+Ru.speedPct+'), scaled by the game speed: a flight takes its years / '+Ru.yearsPerTurn+' turns (rounded up, at least '+Ru.travelMin+'), a message its light years / '+Ru.yearsPerTurn+' turns (rounded up, at least '+Ru.delayMin+').</li>'+
    '<li>The stages come '+listAnd(V15.stages.map(function(g){ return g.years+' colony years ('+v15turn(g.off)+')'; }))+' after arrival: '+listAnd(V15.stages.map(function(g){ return esc(g.n); }))+', at least '+Ru.stageGap+' turns apart at any speed.</li>'+
    '<li>With the word of each stage comes research worth '+listAnd(V15.stages.map(function(g){ return (g.burst / 10)+'%'; }))+' of the cost of the technology being researched ('+Ru.receiverPct+'% of that with the '+v15b(Ru.receiver)+'), and the word of landfall brings a feast of '+Ru.feast+' turns in the capital.</li>'+
    '<li>Rivals launch too. Every '+Ru.aiPeriod+' turns a computer player looks at the ships whose technology its team has held for '+Ru.aiLag+' turns, that nobody has built and that no human team is building, and launches the cheapest one from its largest city that is neither in disorder nor occupied, if that city keeps '+Ru.aiPop+' citizens after the ship\'s citizens leave and it can pay '+Ru.aiGold+'% of the ship\'s production cost in gold; '+Ru.aiGap+' turns between two launches of one player, at most '+Ru.aiMax+' ships per computer team'+(Ru.aiReserve ? ', and never a star a human team would then lack to reach the '+Ru.fleet+' Departure Halls of '+esc(Ru.fleetN) : '')+'. These turns are those of '+Ru.speedN+' speed.</li></ul>');
  // technologies
  var techs = v15sec('v15-techs', 'The nine technologies', 'Woven into the late tree: each has older technologies before it, and older technologies now need it. Columns are those of the live tree.',
    '<div class="techs">'+V15.techs.map(techCard).join('')+'</div>');
  var orow = V15.older.map(function(o){ return '<tr>'+tc('Technology', TPX[o.id] && !V15X[o.id] ? tpTech(o.id, o.n) : esc(o.n), 'wrap-cell')+tc('Round', o.round === 'core' ? 'core game' : o.round === 'pack' ? 'Horizons' : 'round '+o.round)+
    tc('Column', o.col === null ? '–' : fmt(o.col))+tc('Now also needs', listAnd(o.gains.map(function(g){ return tpTech(g.id, g.n)+(g.k === 'or' ? ' <small class="muted">(or)</small>' : ''); })), 'wrap-cell')+'</tr>'; });
  var older = v15sec('v15-older', 'Older technologies that now need round 15', plural(V15.older.length,'older technology','older technologies')+' gain a round-15 prerequisite; nothing else of the older tree moves.',
    v15table(['Technology','Round','Column','Now also needs'], orow));
  // buildings, wonders, the project
  var ww = b15.filter(function(b){ return b.cls === 'WW'; });
  var gal = ww.filter(function(b){ return b.sp && PICS['p:'+b.sp]; }).map(function(b){ return '<figure>'+spr('p:'+b.sp, b.n, 'Painting shown when '+b.n+' is completed')+'<figcaption>'+blink(b.id)+' <small class="muted">'+esc(b.tech || '')+'</small></figcaption></figure>'; }).join('');
  var prow = V15.pj.map(function(id){ var p = D.projects.filter(function(x){ return x.id === id; })[0]; if (!p) return '';
    return '<tr>'+tc('Building', icon(p.ic,24)+' '+plink(id)+' <span class="tag tag-NW">Team project</span>', 'wrap-cell')+tc('Technology', esc(p.tech)+(p.era !== null ? '<small>'+D.eras[p.era]+'</small>' : ''), 'wrap-cell')+tc('Cost', fmt(p.cost))+tc('What it gives', esc(p.eff.join('; ')), 'wrap-cell')+tc('Requires', '–')+'</tr>'; });
  var sorted = b15.slice().sort(function(a, b){ return ({WW:0, NW:1, B:2}[a.cls] - {WW:0, NW:1, B:2}[b.cls]) || (a.tx || 0) - (b.tx || 0) || a.n.localeCompare(b.n); });
  var items = v15sec('v15-items', 'Buildings, wonders and the project', plural(C.WW,'World Wonder')+' of real studies and missions, '+plural(C.NW,'National Wonder')+', '+plural(C.B,'building')+' and '+plural(C.projects,'team project')+'. Their cards are in the Buildings view (collection "The Long Voyages") and the Projects view; click a painting to enlarge it.',
    v15table(['Building','Technology','Cost','What it gives','Requires'], sorted.map(function(b){ return v15row(b.id); }).concat(prow))+(gal ? '<span class="src">Paintings shown when a World Wonder is completed</span><div class="gal">'+gal+'</div>' : ''));
  // the stars
  var srow = V15.stars.map(function(s){
    return '<tr id="v15r-'+s.key+'" style="scroll-margin-top:calc(58px + env(safe-area-inset-top,0px))">'+
      tc('Star', '<b>'+esc(s.n)+'</b><small>'+esc(s.fact)+'</small><small>Ship: '+esc(s.unitN)+' ('+s.cit+' citizens), from '+(s.hallIn ? v15b(s.hall) : esc(s.hallN))+'; '+tpTech(s.tech, s.techN)+(s.techCol !== null ? ', column '+s.techCol : '')+'</small>', 'wrap-cell')+
      tc('Kind', esc(s.kindN))+tc('Distance', esc(s.ly)+' ly')+tc('Flight', fmt(s.years)+' years')+
      tc('Arrival', v15turn(s.travel)+'<small>word '+plural(s.delay,'turn')+' later</small>')+
      tc('The four stages and what each gives', v15stages(s), 'wrap-cell')+tc('Planets (the Atlas)', v15planets(s), 'wrap-cell')+'</tr>'; });
  var stars = v15sec('v15-stars', 'The twelve stars',
    'Every star of the Voyage with its ship. Turns are counted from the launch at '+Ru.speedN+' speed: the arrival, and for each stage the turn its word reaches home (the stage itself plus the light time). The planets are those the Voyages tab lists once a team has completed '+(V15.pj.length ? plink(V15.pj[0]) : 'the Atlas')+': '+esc(V15.atlas.head)+'; candidates in grey.',
    '<div class="tech-grid" style="grid-template-columns:minmax(0,1fr)">'+v15chart()+'</div>'+v15table(['Star','Kind','Distance','Flight','Arrival','The four stages and what each gives','Planets (the Atlas)'], srow));
  // the stages by kind
  var grow = V15.stages.map(function(g, k){
    return '<tr>'+tc('Stage', '<b>'+esc(_cap(g.n))+'</b>')+tc('Colony years', fmt(g.years))+tc('Turns after arrival', fmt(g.off))+tc('Research burst', (g.burst / 10)+'%')+
      V15.kinds.map(function(kd){ var x = kd.stages[k]; return tc(_cap(kd.n), icon(x.ic,32)+' <small>'+esc(x.eff.join('; '))+'</small>', 'wrap-cell'); }).join('')+'</tr>'; });
  var stages = v15sec('v15-stages', 'The four stages', 'Each stage puts its marker in the capital in place of the stage before (never built, it moves with the capital). A worldship colony sends culture first, a seedship colony research first; the markers of one kind give the same at every star. Research burst: per message, of the cost of the technology being researched.',
    v15table(['Stage','Colony years','Turns after arrival','Research burst'].concat(V15.kinds.map(function(kd){ return _cap(kd.n)+' ('+kd.stars+' stars)'; })), grow));
  // the stories
  var SX = {}; V15.stories.forEach(function(s){ SX[s.id] = s; });
  var gtoc = V15.groups.map(function(g){ return '<button type="button" class="chip" data-scroll="v15g-'+g.k+'">'+esc(g.n)+' <span>'+g.ids.length+'</span></button>'; }).join('');
  var stories = '<div class="sec" id="v15-stories"><h2>Stories</h2><p class="lead">'+plural(C.stories,'story','stories')+' of the voyages: for each star its First Light (the ship nears its star and that news has reached home), its Word from (word of landfall) and its Voice from (the daughter world writes home); then stage stories and stories of the programme. None of them recurs.</p>'+
    '<div class="controls"><div class="row"><span class="label">Group</span><div class="toc">'+gtoc+'</div></div></div></div>'+
    V15.groups.map(function(g){ return '<div class="sec" id="v15g-'+g.k+'"><h3>'+esc(g.n)+' <small class="muted">('+plural(g.ids.length,'story','stories')+')</small></h3><div class="techs">'+g.ids.map(function(id){ return v15story(SX[id]); }).join('')+'</div></div>'; }).join('');
  // pictures
  var byArt = {}; V15.stories.forEach(function(s){ if (s.art) (byArt[s.art] = byArt[s.art] || []).push(s.n); });
  var evg = Object.keys(byArt).filter(function(a){ return PICS['e:'+a]; }).map(function(a){ return '<figure>'+spr('e:'+a, byArt[a].join(', '), 'Picture for '+byArt[a].join(', '))+'<figcaption><small>'+esc(byArt[a].join('; '))+'</small></figcaption></figure>'; }).join('');
  var btn = V15.kinds.map(function(kd){ return kd.stages.map(function(x){ return '<figure style="display:flex;flex-direction:column;align-items:center;gap:4px;margin:0">'+icon(x.ic,64)+'<figcaption><small>'+esc(_cap(kd.n))+': '+esc(x.n)+'</small></figcaption></figure>'; }).join(''); }).join('');
  var pics = v15sec('v15-pictures', 'Stage buttons and event pictures', 'The eight buttons of the stage markers (one per kind and stage, shared by the stars of that kind) and the '+plural(Object.keys(byArt).length,'event picture')+' of the stories (one per star, shared by its three stories, and six of the programme).',
    '<span class="src">Stage buttons</span><div class="flags">'+btn+'</div><span class="src">Event pictures</span><div class="gal">'+evg+'</div>');
  // counts
  var erow = C.byEra.filter(function(r){ return r.techs || r.WW || r.NW || r.B || r.pj; }).map(function(r){ return '<tr>'+tc('Era', esc(r.era), 'wrap-cell')+tc('Technologies', fmt(r.techs))+tc('World Wonders', fmt(r.WW))+tc('National Wonders', fmt(r.NW))+tc('Buildings', fmt(r.B))+tc('Projects', fmt(r.pj))+'</tr>'; });
  var brow = V15.batches.map(function(b){ return '<tr>'+tc('Batch', esc(b.k))+tc('What', esc(_cap(b.n))+'<small>'+esc(b.g)+'</small>', 'wrap-cell')+'</tr>'; });
  var counts = v15sec('v15-counts', 'Counts', 'Every number counted from the assembled files by the page\'s builder.',
    v15table(['Era','Technologies','World Wonders','National Wonders','Buildings','Projects'], erow)+v15table(['Batch','What'], brow));
  return '<p class="lead">Round 15 sends the twelve ships of the Voyage on their way for real: each crosses its true distance in its real flight years, lands, and grows into a daughter world whose word comes home at the speed of light.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+techs+older+items+stars+stages+stories+pics+counts;
}
/* the round's part of the Overview */
function overview15(C){
  if (!V15) return '';
  var b15 = inRound(D.buildings, 15);
  var cards = [
    ['voyages',null,'The long voyages', plural(V15.stars.length,'star'), 'Ships that really travel, colonies that grow in four stages, and word that comes home at the speed of light.', 15],
    ['voyages',null,'Nine technologies', plural(V15.techs.length,'technology','technologies'), 'Woven into the late tree, on the subjects of the voyages.', 15],
    ['buildings','voyages','Buildings of the voyages', b15.length+' entries', 'Buildings, National Wonders and World Wonders of the programme at home.', 15],
    ['voyages',null,'Stories', plural(V15.stories.length,'story','stories'), 'Three for each star and eighteen of the programme.', 15]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 15: The Long Voyages'+(V15.installed ? '' : ' (design, not installed)')+'</h2><p class="lead">The fifteenth round lets the twelve ships of the Voyage arrive: a ledger of every ship, four stages of each colony and their word at light speed, rivals that launch too, nine technologies, buildings, wonders, a project and stories. Every entry it added carries a Round 15 label; the fifteenth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* ---------- end of round 15 ---------- */
/* ---------- sunward (round 16) ---------- */
/* Round 16 "Sunward": D.sunward, read by build_r16.py from HZ\final. Eight of its marker buildings are cards of D.buildings
   (round 16, collection sunward): the First Collector Field, the five stages, Collector Feedstock and the Swarm Keystone.
   The 26 dial markers and Feedstock on Hand are shown on this tab only, as round 15's stage markers were. The Collector
   Cohort is a card of D.units. This tab shows the round as a whole: the rules (from HzSunwardData.py), the five stages, the
   beam and its dial markers, what appears on the map, the Keystone and the two retuned costs, the 18 stories, the pictures
   and the counts. Effects are worded from the files. Spliced into the round-15 template by build_r16.py. */
var S16 = D.sunward || null;
var S16NUM = {'Places':1,'Beam per field':1,'Stage':1,'Points':1,'Work':1,'Gold':1,'Old cost':1,'New cost':1,'Number':1};
function s16table(head, rows){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h){ return '<th'+(S16NUM[h] ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody></table></div>'; }
function s16sec(id, title, lead, body){ return '<div class="sec" id="'+id+'"><h2>'+title+'</h2>'+(lead ? '<p class="lead">'+lead+'</p>' : '')+body+'</div>'; }
function s16b(id){ return BIX[id] ? blink(id) : esc(id); }
function s16story(s){
  var meta = [];
  if (s.techs.length) meta.push('Needs '+listAnd(s.techs.map(function(t){ return tpTech(t.id, t.n); })));
  if (s.gate) meta.push('In a city with '+esc(s.gate));
  if (s.rule) meta.push('When '+esc(s.rule));
  var img = s.art && PICS['e:'+s.art] ? spr('e:'+s.art, s.n, 'Picture for the story '+s.n) : '';
  var ch = s.choices.map(function(c){ return '<li><b>'+c.t+'</b><ul><li>'+esc(c.eff.join('; '))+'</li></ul></li>'; }).join('');
  return '<article class="card" id="s16s-'+s.id+'"><div class="ev'+(img ? '' : ' noimg')+'">'+img+'<div class="ev-body"><h3>'+esc(s.n)+'</h3><div class="meta"><span class="tag tag-B">Story</span>'+newtag({r:16})+'<span>batch '+esc(s.b)+'</span></div>'+
    '<p class="muted" style="font-size:.86rem">'+meta.join('. ')+'.</p></div></div>'+
    '<p class="quote">'+s.text+'</p><ol class="choices">'+ch+'</ol></article>';
}
function sunwardView(){
  if (!S16) return '';
  if (RF && RF !== 16) return '<div class="empty"><p>The swarm around the Sun is new in round 16.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = S16.counts, Ru = S16.rules;
  var cards = S16.cards.map(function(id){ return BIX[id]; }).filter(Boolean);
  var nf = S16.features.reduce(function(a, g){ return a + g.items.length; }, 0);
  var tiles = [[C.markers,'marker buildings: '+C.cards+' with cards, '+C.hidden+' on this tab only'],[nf,'map features: berths, fields, veils, quarry cuts'],[C.builds,'worker builds'],
    [C.units,'unit, the '+(UIX[S16.unit] ? esc(UIX[S16.unit].n) : 'Collector Cohort')],[C.stories,'stories'],[C.costs,'retuned costs'],[0,'new technologies']];
  var toc = [['s16-round','The round'],['s16-stages','The five stages'],['s16-items','Buildings'],['s16-beam','The beam'],['s16-map','On the map'],['s16-victory','Keystone and costs'],['s16-stories','Stories'],['s16-pictures','Pictures'],['s16-counts','Counts']]
    .map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+t[1]+'</button>'; }).join('');
  var status = '<p class="pend"><b>'+(S16.installed ? 'Round 16 installed '+esc(S16.installed) : 'Round 16 - not yet installed')+'.</b> '+
    (S16.installed ? 'Read from the assembled files the install copied. ' : 'Read from the assembled files an install copies (HorizonsDev\\final), not from the game. ')+
    'Every effect on this tab and on the round\'s cards is worded from the files; the rules below come from the swarm\'s own table, HzSunwardData.py.'+
    (S16.missing.length ? ' Missing from the files: '+esc(S16.missing.join('; '))+'.' : '')+'</p>';
  // the round
  var sp = function(a){ return a.map(function(x){ return x+'/8'; }).join(', '); };
  var round = s16sec('s16-round', 'The round',
    'Until round 16 the Dyson Swarm was one building. Now it is built on the map: mass is quarried on Mercury and the asteroid rocks, Collector Cohorts lay collector fields on the places round the Sun, the swarm grows through five stages for everyone, and each empire splits the beam of its own fields on the Swarm tab of the History screen. The Dyson Swarm victory needs the Swarm Keystone as well as the Coordinator. No technology is new.',
    '<ul class="eff">'+
    '<li><b>Places.</b> Every free plot of the inner solar system within '+Ru.ring+' plots of the Sun is a place for one field (a Collector Berth while it is open). With fewer than '+Ru.minPlaces+' places on the map, or with random events switched off, the round stays dormant and the '+esc(S16.costs[1].n)+' carries the Keystone by itself.</li>'+
    '<li><b>Mass.</b> '+tpTech(Ru.merc, Ru.mercN)+' opens Mass Quarries; a quarry gives '+Ru.quarryRate.join(', then ')+' mass a turn as it deepens, '+Ru.quarryTurns[0]+' and '+Ru.quarryTurns[1]+' turns after it was opened (scaled by the game speed). One Collector Cohort costs '+Ru.massPerField+' mass at Normal speed (scaled by the game speed); the stock holds mass for '+Ru.massCap+' Cohorts.</li>'+
    '<li><b>Fields.</b> '+tpTech(Ru.orch, Ru.orchN)+' opens the berths, the '+ulink(S16.unit)+' and its one work. A field is laid on a berth outside other empires\' borders; it cannot be pillaged, settled or built over, and every field, whoever lays it, counts toward the stage.</li>'+
    '<li><b>The beam.</b> Each field gives beam points (more at later stages), at most '+Ru.maxPoints+' for one empire. A human\'s dial starts at '+sp(Ru.defaultSplit)+' on '+listAnd(S16.uses.map(esc))+' and moves in eighths; the markers in the capital change at once.</li>'+
    '<li><b>The Keystone.</b> At the last stage it goes to the leading human builder, if that empire holds at least '+Ru.keyFloor+'% of the places or no berth is open any more. Computer players never receive it.</li>'+
    '<li><b>Rivals.</b> '+(Ru.ai ? 'A computer player lays fields too: from '+Ru.aiLag+' turns after it knows '+esc(Ru.orchN)+', one field every '+Ru.aiPeriod+' turns (scaled by the game speed), paying '+Ru.aiGold+'% of the Cohort\'s '+fmt(Ru.cohortCost)+' hammers in gold ('+fmt(Ru.aiGoldNormal)+' gold at Normal speed); one computer player holds at most '+Ru.aiMax+'% of the places, all of them together at most '+Ru.aiTotal+'%. Its dial is '+sp(Ru.aiSplit)+'.' : 'switched off.')+'</li>'+
    '<li><b>The map.</b> At most '+Ru.featuresPerTurn+' map writes a turn (berths, stage looks, quarry looks); never on a city plot or on the eight plots around a city.</li>'+
    '<li><b>Book of the empire.</b> The first field, '+listAnd(Ru.milestones.map(String))+' fields, every stage and the Keystone are written into the History screen\'s book.</li></ul>'+
    '<span class="src">The hints of the loading screen</span><ul class="eff">'+S16.hints.map(function(h){ return '<li>'+h+'</li>'; }).join('')+'</ul>'+
    '<details><summary>The Pedia page of the round</summary><div class="pedia">'+S16.concept+'</div></details>');
  // stages
  var grow = S16.stages.map(function(g){
    return '<tr>'+tc('Stage', icon(g.ic,24)+' <b>'+g.k+' '+esc(g.n)+'</b>', 'wrap-cell')+tc('Places', g.k === 1 ? 'the first field' : g.pct+'%')+tc('Beam per field', (g.mult / 100).toFixed(2).replace(/0$/, ''))+
      tc('On the map', esc(g.field)+(g.veil ? '; over the Sun: '+esc(g.veil) : ''), 'wrap-cell')+tc('Marker', s16b(g.id), 'wrap-cell')+'</tr>'; });
  var stages = s16sec('s16-stages', 'The five stages', 'The stage is the share of all places that hold a field, whoever laid it. A stage never goes back; every empire is told when one is reached. Every civilization that knows '+tpTech(Ru.orch, Ru.orchN)+' holds the marker of the stage, and of each stage before it, in its capital.',
    s16table(['Stage','Places','Beam per field','On the map','Marker'], grow));
  // buildings with cards
  var brow = cards.map(function(b){ return '<tr>'+tc('Building', icon(b.ic,24)+' '+blink(b.id), 'wrap-cell')+tc('What it gives', esc(b.eff.join('; ')) || '–', 'wrap-cell')+tc('How a city gets it', esc(b.grant.rule), 'wrap-cell')+'</tr>'; });
  var items = s16sec('s16-items', 'Buildings', 'No city builds any building of round 16: the swarm sets each one. The '+plural(cards.length,'building')+' a player meets by name have cards in the Buildings view (collection "The swarm around the Sun"); the '+C.hidden+' markers that only carry the beam are listed under The beam.',
    s16table(['Building','What it gives','How a city gets it'], brow));
  // the beam
  var urow = [
    [S16.uses[0], 'every point: +'+fmt(Ru.researchFlat)+' research in the capital; every '+(4 / Ru.researchPctPer4)+' points: +1% research in every city (markers below)'],
    [S16.uses[1], 'every '+Ru.industryUnit+' points one unit: +'+fmt(Ru.industryFlat)+' hammers and +'+Ru.industryPct+'% production in every space city, through the Beam Receivers (markers below)'],
    [S16.uses[2], 'every point: '+Ru.sailPct+'% of a flight turn gained each turn by each of your ships of the Long Voyages, at most '+Ru.sailCap+'% a turn and flight; the sails never take more than '+Ru.sailMaxOff+'% off a flight (no marker: the swarm moves the ledger of round 15)'],
    [S16.uses[3], 'every '+Ru.mirrorUnit+' points one unit: +'+Ru.mirrorPct+'% on round 12\'s terraforming stages '+listAnd(Ru.mirrorStages)+' of Mars and Venus; while round 16 runs, round 12\'s multiplier cap is raised to '+Ru.solCap+' (markers below)']
  ].map(function(r){ return '<tr>'+tc('Use', '<b>'+esc(r[0])+'</b>')+tc('What it gives', esc(r[1]), 'wrap-cell')+'</tr>'; });
  var drows = [];
  S16.dials.forEach(function(g){
    g.rows.forEach(function(r){
      drows.push('<tr id="s16m-'+r.id+'">'+tc('Marker', icon(r.ic,24)+' '+esc(r.n), 'wrap-cell')+tc('Use', esc(g.n))+tc('Points', fmt(r.bit * g.unit))+
        tc('What it gives', esc(r.eff.join('; ') || 'nothing in the XML: the swarm reads it')+(r.rx ? '<small>'+icon(r.rx.ic,16)+' '+esc(r.rx.n)+' ('+esc(r.rx.where.join(', '))+'): '+esc(r.rx.eff.join('; '))+'</small>' : ''), 'wrap-cell')+'</tr>');
    });
  });
  var L = S16.ledger;
  drows.push('<tr id="s16m-'+L.id+'">'+tc('Marker', icon(L.ic,24)+' '+esc(L.n), 'wrap-cell')+tc('Use', 'the feedstock gate')+tc('Points', '–')+tc('What it gives', esc(L.eff.join('; ')), 'wrap-cell')+'</tr>');
  var beam = s16sec('s16-beam', 'The beam', 'Beam points are split in eighths on the dial of the Swarm tab. The capital holds the markers whose points add up to each use\'s share: the markers are binary digits (1, 2, 4, ... points), so any value is two to eight buildings. Points: what one marker stands for.',
    s16table(['Use','What it gives'], urow)+'<span class="src">The dial markers (in the capital; never built, not in the Buildings view)</span>'+s16table(['Marker','Use','Points','What it gives'], drows));
  // on the map
  var frows = [];
  S16.features.forEach(function(g){ g.items.forEach(function(f){
    frows.push('<tr>'+tc('Feature', icon(f.ic,24)+' <b>'+esc(f.n)+'</b>', 'wrap-cell')+tc('Group', esc(g.n))+tc('When', esc(f.when), 'wrap-cell')+tc('What it is', f.what, 'wrap-cell')+'</tr>'); }); });
  var wrow = S16.builds.map(function(b){
    return '<tr>'+tc('Build', icon(b.ic,24)+' <b>'+esc(b.n)+'</b>', 'wrap-cell')+tc('Technology', tpTech(b.tech, b.techN))+tc('Work', fmt(b.time))+tc('Gold', b.gold ? fmt(b.gold) : '–')+
      tc('By', listAnd(b.by.map(function(u){ return ulink(u.id, u.n); }))+(b.kill ? ' <small class="muted">(used up)</small>' : ' <small class="muted">(kept)</small>'), 'wrap-cell')+tc('What it does', esc(b.help), 'wrap-cell')+'</tr>'; });
  var map = s16sec('s16-map', 'On the map', 'What the swarm puts on the map. The features are drawn by the swarm itself; the two builds place their feature through a placeholder improvement ('+listAnd(S16.improvements.map(function(i){ return esc(i.n); }))+').',
    s16table(['Feature','Group','When','What it is'], frows)+'<span class="src">The two builds</span>'+s16table(['Build','Technology','Work','Gold','By','What it does'], wrow)+
    '<p class="muted" style="font-size:.86rem">The unit: '+ulink(S16.unit)+', with its card in the Units view.</p>');
  // keystone and costs
  var crow = S16.costs.map(function(c){ return '<tr>'+tc('Entry', '<b>'+esc(c.n)+'</b><small>'+esc(c.kind)+'</small>', 'wrap-cell')+tc('Old cost', fmt(c.old))+tc('New cost', fmt(c.new))+tc('Why', esc(c.why), 'wrap-cell')+'</tr>'; });
  var victory = s16sec('s16-victory', 'The Keystone and the two retuned costs', 'The Dyson Swarm victory needs the '+esc(S16.costs[1].n)+' and the '+s16b('BUILDING_HZ_SW_KEYSTONE')+'. Two costs of the old finale change by a sparse entry each, nothing else of them.',
    s16table(['Entry','Old cost','New cost','Why'], crow));
  // stories
  var SX = {}; S16.stories.forEach(function(s){ SX[s.id] = s; });
  var gtoc = S16.groups.map(function(g){ return '<button type="button" class="chip" data-scroll="s16g-'+g.k+'">'+esc(g.n)+' <span>'+g.ids.length+'</span></button>'; }).join('');
  var stories = '<div class="sec" id="s16-stories"><h2>Stories</h2><p class="lead">'+plural(C.stories,'story','stories')+' of the swarm, each once per game. A rule of the swarm decides most of them; the rest are gated by a marker alone. One more trigger, the pulse, never fires: it only runs the swarm each turn.</p>'+
    '<div class="controls"><div class="row"><span class="label">Group</span><div class="toc">'+gtoc+'</div></div></div></div>'+
    S16.groups.map(function(g){ return '<div class="sec" id="s16g-'+g.k+'"><h3>'+esc(g.n)+' <small class="muted">('+plural(g.ids.length,'story','stories')+')</small></h3><div class="techs">'+g.ids.map(function(id){ return s16story(SX[id]); }).join('')+'</div></div>'; }).join('');
  // pictures
  var byArt = {}; S16.stories.forEach(function(s){ if (s.art) (byArt[s.art] = byArt[s.art] || []).push(s.n); });
  var evg = Object.keys(byArt).filter(function(a){ return PICS['e:'+a]; }).map(function(a){ return '<figure>'+spr('e:'+a, byArt[a].join(', '), 'Picture for '+byArt[a].join(', '))+'<figcaption><small>'+esc(byArt[a].join('; '))+'</small></figcaption></figure>'; }).join('');
  var btn = S16.pictures.map(function(p){ return '<figure style="display:flex;flex-direction:column;align-items:center;gap:4px;margin:0">'+icon(p.ic,64)+'<figcaption><small>'+esc(p.id)+'</small></figcaption></figure>'; }).join('');
  var bench = S16.bench && PICS[S16.bench] ? '<span class="src">From the bench</span><figure style="margin:0">'+spr(S16.bench, 'Round 16 on the bench', 'Contact sheet of bench pictures: the five stages round the Sun, a close view, the fog pair, the victory screen and the Swarm tab at three screen sizes')+
    '<figcaption class="muted" style="font-size:.86rem">Pictures of the game on the bench: the five stages at zoom 0.45, a close view, a stage out of and in sight, the Dyson Swarm victory, and the Swarm tab at 1920 x 1080, 1366 x 768 and 1024 x 768. Click to enlarge.</figcaption></figure>' : '';
  var pics = s16sec('s16-pictures', 'Buttons, event pictures and the bench', plural(S16.pictures.length,'button')+' (shared by the markers of one kind, the features of one group, the builds and the unit) and '+plural(Object.keys(byArt).length,'event picture')+' (each shared by several stories).',
    '<span class="src">Buttons</span><div class="flags">'+btn+'</div><span class="src">Event pictures</span><div class="gal">'+evg+'</div>'+bench);
  // counts
  var krow = [['Marker buildings', C.markers], ['- with a card in the Buildings view', C.cards], ['- on this tab only', C.hidden], ['Map features', nf], ['Improvements (placeholders)', C.improvements],
    ['Worker builds', C.builds], ['Units', C.units], ['Event triggers (18 stories and the pulse)', C.triggers], ['Event outcomes', C.outcomes], ['Hints', C.hints], ['Retuned costs (sparse entries)', C.costs],
    ['Buttons', C.icons], ['Event pictures', C.events], ['Technologies, wonders, projects, civics', 0]].map(function(r){ return '<tr>'+tc('What', esc(r[0]), 'wrap-cell')+tc('Number', fmt(r[1]))+'</tr>'; });
  var bat = S16.batches.map(function(b){ return '<tr>'+tc('Batch', esc(b.k))+tc('What', esc(_cap(b.n))+'<small>'+esc(b.g)+'</small>', 'wrap-cell')+'</tr>'; });
  var counts = s16sec('s16-counts', 'Counts', 'Every number counted from the assembled files by the page\'s builder.', s16table(['What','Number'], krow)+s16table(['Batch','What'], bat));
  return '<p class="lead">Round 16 puts the Dyson Swarm on the map: quarries on Mercury, collector fields round the Sun, five stages that every empire sees, a beam each empire spends as it chooses, and a Keystone for the victory.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+stages+items+beam+map+victory+stories+pics+counts;
}
/* the round's part of the Overview */
function overview16(C){
  if (!S16) return '';
  var b16 = inRound(D.buildings, 16);
  var cards = [
    ['sunward',null,'The swarm around the Sun', plural(S16.stages.length,'stage'), 'Collector fields laid on the map round the Sun, a beam split on a dial, and the Keystone of the Dyson Swarm victory.', 16],
    ['buildings','sunward','Markers of the swarm', b16.length+' entries', 'The first field, the five stages, the feedstock and the Keystone; the swarm sets them, no city builds them.', 16],
    ['units',null,'The Collector Cohort', plural(inRound(D.units, 16).length,'unit'), 'The work unit that lays a collector field.', 16],
    ['sunward',null,'Stories', plural(S16.stories.length,'story','stories'), 'Of the quarries, the fields, the stages, the beam and the Keystone.', 16]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 16: Sunward'+(S16.installed ? '' : ' (not yet installed)')+'</h2><p class="lead">The sixteenth round builds the Dyson Swarm on the map: quarries, collector fields, five stages, a beam with a dial, rivals at the Sun, a Keystone for the victory and eighteen stories. It adds no technology. Every entry it added carries a Round 16 label; the sixteenth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* ---------- end of round 16 ---------- */
/* ---------- mosaic (round 17) ---------- */
/* Round 17 "Mosaic": D.mosaic, read by build_r17.py from the staging mirror HZ\staging (until the live install puts the
   round into final). Its 326 buildings are cards of D.buildings (round 17, collection mosaic). This tab shows the round
   as a whole: the census that chose the technologies, the rules the items were held to, then era by era every thin
   technology with what it had before and what round 17 gave it, the paintings of the era's wonders, and the counts.
   Effects are worded from the files unless the bench's dump of the game's help text was there. Spliced into the
   round-16 template by build_r17.py. */
var M17 = D.mosaic || null;
var M17NUM = {'Technologies':1,'Thin':1,'With none':1,'With one':1,'New items':1,'Items per technology':1,'Buildings':1,'WW':1,'NW':1,'B':1,'All':1,'World Wonders':1,'National Wonders':1};
function m17table(head, rows, foot){ return '<div class="tablebox"><table class="fit"><thead><tr>'+head.map(function(h){ return '<th'+(M17NUM[h] ? '' : ' class="l"')+'>'+h+'</th>'; }).join('')+'</tr></thead><tbody>'+rows.join('')+'</tbody>'+(foot ? '<tfoot>'+foot+'</tfoot>' : '')+'</table></div>'; }
function m17sec(id, title, lead, body){ return '<div class="sec" id="'+id+'"><h2>'+title+'</h2>'+(lead ? '<p class="lead">'+lead+'</p>' : '')+body+'</div>'; }
function m17kind(b){ return b.cls !== 'B' ? ' <span class="tag tag-'+b.cls+'">'+(b.cls === 'WW' ? 'World' : 'National')+'</span>' : ''; }
function m17item(id){
  var b = BIX[id]; if (!b) return esc(id);
  var where = b.where.length && b.where.join(', ') !== 'Earth' ? ' - built on '+b.where.join(', ') : '';
  return '<div>'+icon(b.ic,24)+' '+blink(id)+m17kind(b)+'<small>'+fmt(b.cost)+' hammers'+esc(where)+(b.eff.length ? ': '+esc(b.eff.join('; ')) : '')+(b.obs ? ' (obsolete with '+esc(b.obs)+')' : '')+'</small></div>';
}
function m17had(t){
  if (!t.had.length) return '<span class="muted">nothing</span>';
  return t.had.map(function(h){ return esc(h.n)+(h.c === 'WW' ? ' <small class="muted">World Wonder</small>' : h.c === 'NW' ? ' <small class="muted">National Wonder</small>' : '')+(h.k ? ' <small class="muted">('+(h.k === 'weak' ? 'below the bar' : 'special: not general')+')</small>' : ''); }).join('<br>');
}
function m17era(E){
  var rows = E.techs.map(function(t){
    return '<tr>'+tc('Technology', tpTech(t.id, t.n)+'<small>column '+t.col+'</small>', 'wrap-cell')+tc('Before round 17', m17had(t), 'wrap-cell')+
      tc('New in round 17', t.b.map(m17item).join(''), 'wrap-cell')+'</tr>';
  });
  var ww = [].concat.apply([], E.techs.map(function(t){ return t.b; })).filter(function(id){ var b = BIX[id]; return b && b.cls !== 'B' && b.sp && PICS['p:'+b.sp]; });
  var gal = ww.map(function(id){ var b = BIX[id];
    return '<figure class="c14w">'+spr('p:'+b.sp, b.n, 'Painting shown when '+b.n+' is completed')+'<figcaption>'+blink(id)+' <small class="muted">'+(b.cls === 'WW' ? 'World Wonder' : 'National Wonder')+', '+esc(b.tech)+'</small></figcaption></figure>'; }).join('');
  var n = E.WW + E.NW + E.B;
  return m17sec('m17e-'+E.k, esc(E.n), plural(E.techs.length,'thin technology','thin technologies')+' got '+plural(n,'item')+': '+plural(E.WW,'World Wonder')+', '+plural(E.NW,'National Wonder')+' and '+plural(E.B,'ordinary building')+' (batch'+(E.batches.length > 1 ? 'es ' : ' ')+listAnd(E.batches)+'). "Before round 17" is what the technology unlocked that the census counted, or that it set aside (below the bar of worth, or not general).',
    (gal ? '<span class="src">The paintings of the era\'s wonders (click to enlarge)</span><div class="gal">'+gal+'</div>' : '')+
    m17table(['Technology','Before round 17','New in round 17'], rows));
}
function mosaicView(){
  if (!M17) return '';
  if (RF && RF !== 17) return '<div class="empty"><p>The Mosaic is new in round 17.</p><button type="button" class="chip" data-r2off="1">Show everything again</button></div>';
  var C = M17.counts;
  var tiles = [[C.buildings,'buildings and wonders'],[C.techs,'thin technologies, each now at the floor of two'],[C.WW,'World Wonders'],[C.NW,'National Wonders'],[C.B,'ordinary buildings'],[C.splash,'paintings of wonders'],[0,'new technologies']];
  var toc = [['m17-round','The round'],['m17-census','The census']].concat(M17.eras.map(function(E){ return ['m17e-'+E.k, E.n]; }), [['m17-counts','Counts']])
    .map(function(t){ return '<button type="button" class="chip" data-scroll="'+t[0]+'">'+esc(t[1])+'</button>'; }).join('');
  var status = '<p class="pend"><b>'+(M17.installed ? 'Round 17 installed '+esc(M17.installed) : 'Round 17 - not yet installed')+'.</b> '+
    (M17.installed ? 'Read from the files of the install. ' : 'Read from the staged files the install will copy (HorizonsDev\\staging), not from the game. ')+
    (M17.dump ? 'The help text on the round\'s cards is the game\'s own, dumped on the bench.' : 'No help text of the game was dumped for this round yet: every effect on this tab and on the round\'s cards is worded from the files.')+
    (M17.missing.length ? ' Missing: '+esc(M17.missing.join('; '))+'.' : '')+'</p>';
  var round = m17sec('m17-round', 'The round',
    'Round 17 adds buildings only. Many technologies of the game, in every era, unlocked no building worth building, or one at most. Each of them now opens at least two: ordinary buildings, National Wonders and World Wonders, each the thing that technology really brought, with its painted button, and a painting for every wonder. No technology, civic, unit or older file changed; the Civilopedia has '+C.pages+' pages "Mosaic" on the round.',
    '<span class="src">The rules every item was held to</span><ul class="eff">'+M17.rules.map(function(r){ return '<li><b>'+esc(r[0])+'.</b> '+esc(r[1])+'</li>'; }).join('')+'</ul>'+
    (M17.hints.length ? '<span class="src">The hints of the loading screen</span><ul class="eff">'+M17.hints.map(function(h){ return '<li>'+h+'</li>'; }).join('')+'</ul>' : '')+
    (M17.concept ? '<details><summary>The first Pedia page of the round</summary><div class="pedia">'+M17.concept+'</div></details>' : ''));
  var crow = M17.census.map(function(r){ var all = r.era === 'all';
    return '<tr>'+tc('Era', all ? '<b>All</b>' : esc(r.eraN), 'wrap-cell')+tc('Technologies', fmt(r.techs))+tc('Items per technology', esc(r.per))+tc('With none', fmt(r.none))+tc('With one', fmt(r.one))+tc('Thin', fmt(r.thin))+tc('New items', fmt(r.need))+'</tr>'; });
  var census = m17sec('m17-census', 'The census',
    'Every technology of the game was counted. A building counts for a technology when that technology is the last one it needs and the building is buildable (no marker or trophy), general (no religion, corporation or civic gate) and worth building (its value per 1,000 hammers at least the 25th percentile of the core buildings of its class and era). The floor is two. The '+fmt(35)+' technologies that found a religion are left out: their buildings belong to the faith. "Thin" is a technology below the floor; "new items" what it took to lift them all to it.',
    m17table(['Era','Technologies','Items per technology','With none','With one','Thin','New items'], crow));
  var erow = M17.eras.map(function(E){ return '<tr>'+tc('Era', '<button type="button" class="linkbtn" data-scroll="m17e-'+E.k+'">'+esc(E.n)+'</button>', 'wrap-cell')+tc('Technologies', fmt(E.techs.length))+tc('World Wonders', fmt(E.WW))+tc('National Wonders', fmt(E.NW))+tc('Buildings', fmt(E.B))+tc('All', fmt(E.WW + E.NW + E.B))+'</tr>'; });
  var brow = M17.batches.map(function(b){ var c = C.batch[b.k] || {t:0, b:0, WW:0, NW:0, B:0};
    return '<tr>'+tc('Batch', esc(b.k))+tc('What', esc(_cap(b.n.replace(/^Mosaic - /, '')))+'<small>'+esc(b.g)+'</small>', 'wrap-cell')+tc('Technologies', c.t ? fmt(c.t) : '–')+tc('Buildings', c.b ? fmt(c.b) : '–')+tc('WW', c.WW ? fmt(c.WW) : '–')+tc('NW', c.NW ? fmt(c.NW) : '–')+tc('B', c.B ? fmt(c.B) : '–')+'</tr>'; });
  var counts = m17sec('m17-counts', 'Counts', 'Every number counted from the files by the page\'s builder: '+fmt(C.files)+' module and text files, '+fmt(C.icons)+' buttons and '+fmt(C.splash)+' paintings; '+fmt(C.space)+' buildings stand only in space; '+fmt(C.obs)+' ordinary buildings go obsolete; '+C.pages+' Pedia pages and '+C.hints+' hints.',
    m17table(['Era','Technologies','World Wonders','National Wonders','Buildings','All'], erow)+m17table(['Batch','What','Technologies','Buildings','WW','NW','B'], brow));
  return '<p class="lead">Round 17 fills the gaps of the technology tree: two hundred and sixty-three technologies that opened no building worth building, or only one, each get their own buildings and wonders - from the Gossip Circle of Language to the Pulsar Clock Tower.</p>'+
    status+'<div class="tiles">'+tiles.map(function(t){ return '<div class="tile"><b>'+fmt(t[0])+'</b><span>'+t[1]+'</span></div>'; }).join('')+'</div>'+
    '<div class="controls"><div class="row"><span class="label">Go to</span><div class="toc">'+toc+'</div></div></div>'+
    round+census+M17.eras.map(m17era).join('')+counts;
}
/* the round's part of the Overview */
function overview17(C){
  if (!M17) return '';
  var b17 = inRound(D.buildings, 17);
  var cards = [
    ['mosaic',null,'Buildings for thin technologies', plural(M17.counts.techs,'technology','technologies'), 'The census of the tree, and era by era each thin technology with what it had and what it got.', 17],
    ['buildings','mosaic','Mosaic buildings', b17.length+' entries', b17.filter(function(b){ return b.cls === 'WW'; }).length+' World Wonders, '+b17.filter(function(b){ return b.cls === 'NW'; }).length+' National Wonders and '+b17.filter(function(b){ return b.cls === 'B'; }).length+' ordinary buildings.', 17]
  ].map(C).join('');
  return '<div class="sec"><h2>New in round 17: Mosaic'+(M17.installed ? '' : ' (not yet installed)')+'</h2><p class="lead">The seventeenth round gives every technology that had fewer than two buildings worth building its own buildings and wonders, in every era. It adds no technology. Every entry it added carries a Round 17 label; the seventeenth switch at the top of the page hides everything else.</p><div class="colls">'+cards+'</div></div>';
}
/* ---------- end of round 17 ---------- */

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
    (on(11) && inRound(D.units, 11).length ? 'Round 11 adds '+plural(inRound(D.units, 11).length,'unit')+': lines by age, famous regiments and mercenary companies, ships and aircraft of every age, executives of the great companies and the units of its threads. ' : '')+
    (on(12) && inRound(D.units, 12).length ? 'Round 12 adds '+plural(inRound(D.units, 12).length,'unit')+': two sea workers that win land from the water. ' : '')+
    'The icons are new; the 3D models are reused from units that already ship with the game and the mod.</p><div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr))">'+cards+'</div>'+units8()+units11();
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
var PGROUP = [['PD','The Sol endgame guide'],['OG','Orbital megacities'],['QG','Curiosities'],['SG','Epics: world races and sagas'],['AG','Atlas: natural wonders, peoples, ages and the road outward'],['TY','Tapestry: the woven tech tree, its threads, civics, resources and stories'],['KY','Crescendo: the round, its threads, destinies and new areas'],['DA','The five destinies'],['BK','Firmament: orbital cities, charters and the resources of open space'],['GK','Strata: several improvements per tile'],['KZ','Grandeur: the third weave, Ages of Glory, the new civics and more'],['KX','Worldwright: the works of the land, the great works, the new worlds and the History screen'],['DX','Deep Time: the Ice Age and the long seasons'],['XX','Contents of the pack']];
var HINTS_OF = {1:'about the pack itself and the Sol endgame', 2:'of round 2 about how Caveman2Cosmos plays', 3:'of round 3 about orbital cities', 4:'of round 4 about the curiosities of history', 5:'of round 5 about the world races and sagas', 6:'of round 6 about the natural wonders, the peoples, the ages and the worldships', 7:'of round 7 about the new technologies, civics and resources', 8:'of round 8 about its threads, destinies and new areas', 9:'of round 9 about orbital cities, charters and the resources of open space', 10:'of round 10 about sharing a tile', 11:'of round 11 about its threads, Ages of Glory and new civics', 12:'of round 12 about the works of the land, the new worlds and the History screen', 13:'of round 13 about the Ice Age, the thaw and the climate epochs'};
function guide(){
  function tag(x){ return x.r > 1 && !RF ? ' <span class="tag tag-new">Round '+x.r+'</span>' : ''; }
  function pg(grp){ return R(D.pages).filter(function(p){ return p.grp===grp; }).map(function(p){ return '<details class="page" id="pg-'+p.id+'"><summary>'+esc(p.t)+tag(p)+'</summary><div class="pedia">'+p.h+'</div></details>'; }).join(''); }
  var hl = R(D.hints), hints = hl.map(function(h){ return '<li>'+h.t+tag(h)+'</li>'; }).join('');
  var parts = [1,2,3,4,5,6,7,8,9,10,11,12,13].filter(function(r){ return (!RF || RF === r) && inRound(D.hints, r).length; }).map(function(r){ return plural(inRound(D.hints, r).length,'hint')+' '+HINTS_OF[r]; });
  var hs = hl.length ? '<div class="sec"><h2>Loading-screen hints</h2><p class="muted">'+listAnd(parts)+'.</p><ol class="hints">'+hints+'</ol></div>' : '';
  var secs = PGROUP.map(function(g){ var h = pg(g[0]); return h ? '<div class="sec"><h2>'+(g[0]==='XX' && RF ? 'Contents of round '+RF : g[1])+'</h2><div class="pages">'+h+'</div></div>' : ''; }).join('');
  if (!secs && !hs) return noneR('The guide');
  var lead = RF ? 'Round '+RF+' added '+plural(R(D.pages).length,'Civilopedia page')+(RF === 3 ? ' that explain orbital megacities' : RF === 4 ? ' that introduce the curiosities' : RF === 5 ? ' that explain the world races and list every chapter of the sagas' : RF === 6 ? ' that list every natural wonder, landmark, story, spirit, people and worldship' : RF === 7 ? ' that walk through the woven tree thread by thread and list its civics, resources and stories' : RF === 8 ? ' that walk through its threads, destinies and new areas, and the destinies\' own pages' : RF === 9 ? ' that walk through the buildings of orbital cities, the charters and the resources of open space' : RF === 10 ? ' that explain how a tile is shared, who shares with whom, and the new improvements of field, road, water and space' : RF === 11 ? ' that walk through the round, its threads, the Ages of Glory and the new civics' : RF === 12 ? ' that walk through the works of the land, the great works, the new worlds and the History screen' : RF === 13 ? ' that walk through the Ice Age, the thaw and the long seasons' : ' about its own contents')+', under Civilopedia, Concepts, and new loading-screen hints.'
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
    art12()+
    art11()+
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
    (RF ? '' : '<div class="sec"><h2>Icons</h2><p class="muted">'+D.icons.n+' icons: every building, trade good, unit, tile improvement and project has its own, every new civilization a button'+(D.tapestry ? ', every new technology, civic and map resource of round 7 its emblem' : '')+(D.crescendo ? ', and every technology, civic, promotion, religion, corporation, specialist and improvement of round 8 its own' : '')+(D.firmament ? '; round 9 adds one for every building, map resource, improvement and trade good' : '')+'. They are kept in '+plural(D.icons.files.length,'sheet')+' of '+fmt(D.icons.per)+'.</p>'+D.icons.files.map(function(f, i){ var n = D.icons.counts ? D.icons.counts[i] : Math.min(D.icons.per, D.icons.n - i * D.icons.per); return (typeof HZ_IMVAR !== 'undefined' && HZ_IMVAR[f]) ? '<span class="sheet" role="img" aria-label="Icon sheet '+(i+1)+' of '+D.icons.files.length+': '+n+' icons" style="background-image:var('+HZ_IMVAR[f]+');background-size:100% 100%;width:1024px;aspect-ratio:1024 / '+(Math.ceil(n / D.icons.cols) * 64)+'"></span>' : '<img class="sheet" loading="lazy" src="'+f+'" alt="Icon sheet '+(i+1)+' of '+D.icons.files.length+': '+n+' icons" width="1024" height="'+(Math.ceil(n / D.icons.cols) * 64)+'">'; }).join('')+'</div>');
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
  ['tiles','Tile improvements',function(){ return R(D.improvements).length + (D.firmament && (!RF || RF === 9) ? D.firmament.impr.length : 0) + (D.strata && (!RF || RF === 10) ? D.strata.counts.own : 0) + (D.grandeur && (!RF || RF === 11) ? D.grandeur.impr.length : 0) + (D.worldwright && (!RF || RF === 12) ? D.worldwright.canals.length : 0); }],
  ['events','Events',function(){ return R(D.events).length; }],
  ['epics','Epics',function(){ return RF && RF !== 5 ? 0 : D.epics.races.length + D.epics.sagas.length; }],
  ['atlas','Atlas',function(){ return RF && RF !== 6 ? 0 : D.atlas.nw.length; }],
  ['tapestry','Tapestry',function(){ return RF && RF !== 7 ? 0 : D.tapestry.techs.length; }],
  ['crescendo','Crescendo',function(){ return RF && RF !== 8 ? 0 : D.crescendo.techs.length; }],
  ['destinies','Destinies',function(){ return RF && RF !== 8 ? 0 : D.crescendo.destinies.length + D.crescendo.filters.list.length; }],
  ['firmament','Firmament',function(){ return RF && RF !== 9 ? 0 : F9B.length; }],
  ['strata','Strata',function(){ return RF && RF !== 10 ? 0 : S10.rows.length; }],
  ['grandeur','Grandeur',function(){ return RF && RF !== 11 ? 0 : G11.techs.length; }],
  ['worldwright','Worldwright',function(){ return RF && RF !== 12 ? 0 : W12.techs.length; }],
  ['deeptime','Deep Time',function(){ return RF && RF !== 13 ? 0 : DT13.states.length; }],
  ['cavalcade','Cavalcade',function(){ return RF && RF !== 14 ? 0 : C14.techs.length; }],
  ['voyages','Long Voyages',function(){ return RF && RF !== 15 ? 0 : V15.stars.length; }],
  ['sunward','Sunward',function(){ return RF && RF !== 16 ? 0 : S16.stories.length; }],
  ['mosaic','Mosaic',function(){ return RF && RF !== 17 ? 0 : M17.items.length; }],
  ['units','Units',function(){ return R(D.units).length; }],
  ['promotions','Promotions',function(){ return (RF && RF !== 8 ? 0 : D.crescendo.promos.length) + (D.grandeur && (!RF || RF === 11) ? D.grandeur.promos.length : 0); }],
  ['society','Faith and society',function(){ return (RF && RF !== 8 ? 0 : D.crescendo.rels.length + D.crescendo.corps.length + D.crescendo.specs.length + D.crescendo.esp.length + D.crescendo.props.length) + (D.grandeur && (!RF || RF === 11) ? D.grandeur.corps.length : 0); }],
  ['world','Animals and cultures',function(){ return RF && RF !== 8 ? 0 : D.crescendo.animals.length + D.crescendo.cultures.length; }],
  ['leaders','Leaders',function(){ return R(D.leaders).length; }],
  ['projects','Projects and people',function(){ var n = R(D.projects).length; return n || (RF ? '' : 0); }],
  ['map','Sol map',function(){ return ''; }],
  ['guide','Guide',function(){ return R(D.pages).length; }],
  ['art','Artwork',function(){ return ''; }],
  ['perf','Performance',function(){ return ''; }],
  ['balance','Balance',function(){ return ''; }],
  ['notes','Notes',function(){ return ''; }]
].filter(function(v){ return (v[0] !== 'mosaic' || D.mosaic) && (v[0] !== 'sunward' || D.sunward) && (v[0] !== 'voyages' || D.voyages) && (v[0] !== 'cavalcade' || D.cavalcade) && (v[0] !== 'deeptime' || D.deeptime) && (v[0] !== 'worldwright' || D.worldwright) && (v[0] !== 'grandeur' || D.grandeur) && (v[0] !== 'balance' || D.balance) && (v[0] !== 'strata' || D.strata) && (v[0] !== 'firmament' || D.firmament) && (v[0] !== 'epics' || D.epics) && (v[0] !== 'atlas' || D.atlas) && (v[0] !== 'tapestry' || D.tapestry) && (['crescendo','destinies','promotions','society','world'].indexOf(v[0]) < 0 || D.crescendo); });   /* the Epics tab exists once round 5 is installed, the Atlas tab once round 6 is, the Tapestry tab once round 7 is */
var BUILD = {overview:overview, legacy:legacy, goods:goods, tiles:tilesView, events:events, epics:epicsView, atlas:atlasView, tapestry:tapestryView, crescendo:crescendoView, destinies:destiniesView, firmament:firmamentView, strata:strataView, grandeur:grandeurView, worldwright:worldwrightView, deeptime:deeptimeView, cavalcade:cavalcadeView, voyages:voyagesView, sunward:sunwardView, mosaic:mosaicView, promotions:promotionsView, society:societyView, world:worldView, units:units, leaders:leadersView, projects:projectsView, map:mapView, guide:guide, art:art, perf:perf, balance:balanceView, notes:notes};
var built = {}, cur = 'overview';
function paintTabs(){
  document.getElementById('tabs').innerHTML = VIEWS.map(function(v){ var n = v[2](); return '<a href="#'+v[0]+'" id="tab-'+v[0]+'"'+(v[0]===cur?' aria-current="page"':'')+'>'+v[1]+(n!==''?'<span>'+n+'</span>':'')+'</a>'; }).join('');
}
/* D.stage: the builder's description of the files it read (installed, or staged round-6 batches before an install) */
document.getElementById('status').innerHTML = D.worldwright && !D.stage ? (D.mosaic ? '<span><b>Round 17</b> '+(D.mosaic.installed ? 'installed '+esc(D.mosaic.installed) : '- not yet installed')+'</span>' : '')+(D.sunward ? '<span><b>Round 16</b> '+(D.sunward.installed ? 'installed '+esc(D.sunward.installed) : '- not yet installed')+'</span>' : '')+(D.voyages ? '<span><b>Round 15</b> '+(D.voyages.installed ? 'installed '+esc(D.voyages.installed) : '- design, not installed')+'</span>' : '')+(D.cavalcade ? '<span><b>Round 14</b> '+(D.cavalcade.installed ? 'installed '+esc(D.cavalcade.installed) : '- not yet installed')+'</span>' : '')+(D.deeptime ? '<span><b>Round 13</b> '+(D.deeptime.installed ? 'installed '+esc(D.deeptime.installed) : '- not yet installed')+'</span>' : '')+'<span><b>Round 12</b> '+(D.worldwright.installed ? 'installed '+esc(D.worldwright.installed)+(D.worldwright.updated ? ', updated '+esc(D.worldwright.updated) : '') : '- not yet installed')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items of rounds 1-10')+'; rounds 11 and 12 from the files</span>'
  : D.grandeur && !D.stage ? '<span><b>Round 11</b> '+(D.grandeur.installed ? 'installed '+esc(D.grandeur.installed) : '- written, reviewed and tested in the game; not yet installed')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items of rounds 1-10')+'; round 11 from the files</span>'
  : D.strata && !D.stage ? '<span><b>Round 10</b> '+(D.strata.installed ? 'installed '+esc(D.strata.installed) : '- written, reviewed and tested in the game; not yet installed')+'</span><span><b>Game help text</b> for '+(D.dump.missing ? D.dump.items+' items; '+D.dump.missing+' shown from the files' : 'all '+D.dump.items+' items')+(D.strata.pending.length ? '; '+D.strata.pending.length+' of round 10 pending' : '; round 10 included')+'</span>'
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
if (!D.grandeur) document.getElementById('only11').hidden = true;
if (!D.worldwright) document.getElementById('only12').hidden = true;
if (!D.deeptime) document.getElementById('only13').hidden = true;
if (!D.cavalcade) document.getElementById('only14').hidden = true;
if (!D.voyages) document.getElementById('only15').hidden = true;
if (!D.sunward) document.getElementById('only16').hidden = true;
if (!D.mosaic) document.getElementById('only17').hidden = true;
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
  document.getElementById('only11').setAttribute('aria-pressed', String(n === 11));
  document.getElementById('only12').setAttribute('aria-pressed', String(n === 12));
  document.getElementById('only13').setAttribute('aria-pressed', String(n === 13));
  document.getElementById('only14').setAttribute('aria-pressed', String(n === 14));
  document.getElementById('only15').setAttribute('aria-pressed', String(n === 15));
  document.getElementById('only16').setAttribute('aria-pressed', String(n === 16));
  document.getElementById('only17').setAttribute('aria-pressed', String(n === 17));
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
  if (n === 11 && D.grandeur) note = 'Showing round 11 only: '+plural(D.grandeur.techs.length,'technology','technologies')+' in '+D.grandeur.threads.length+' threads, '+inRound(D.buildings, 11).length+' buildings and wonders, '+plural(inRound(D.units, 11).length,'unit')+', '+D.grandeur.civics.length+' civics, '+plural(D.grandeur.promos.length,'promotion')+', '+plural(inRound(D.projects, 11).length,'project')+', '+plural(D.grandeur.corps.length,'corporation')+', '+plural(D.grandeur.res.length,'map resource')+', '+inRound(D.events, 11).length+' stories, the guide pages and hints.';
  if (n === 12 && D.worldwright) note = 'Showing round 12 only: '+plural(D.worldwright.works.length,'work')+' of the land, '+plural(D.worldwright.techs.length,'technology','technologies')+', '+inRound(D.buildings, 12).length+' great works of the land, '+plural(inRound(D.units, 12).length,'unit')+', '+plural(inRound(D.projects, 12).length,'world project')+', '+inRound(D.events, 12).length+' stories, the guide pages and hints.';
  if (n === 13 && D.deeptime) note = 'Showing round 13 only: '+plural(D.deeptime.states.length,'climate state')+', '+inRound(D.buildings, 13).length+' wonders and builds, '+inRound(D.events, 13).length+' stories, the guide pages and hints.';
  if (n === 14 && D.cavalcade) note = 'Showing round 14 only: '+plural(D.cavalcade.techs.length,'technology','technologies')+' in '+D.cavalcade.threads.length+' threads, '+inRound(D.buildings, 14).length+' buildings and wonders and '+D.cavalcade.civics.length+' civics.';
  if (n === 15 && D.voyages) note = 'Showing round 15 only: '+plural(D.voyages.techs.length,'technology','technologies')+', '+inRound(D.buildings, 15).length+' buildings and wonders, '+plural(inRound(D.projects, 15).length,'project')+', '+D.voyages.stars.length+' stars and '+D.voyages.stories.length+' stories.';
  if (n === 16 && D.sunward) note = 'Showing round 16 only: '+inRound(D.buildings, 16).length+' marker buildings with cards, '+plural(inRound(D.units, 16).length,'unit')+', '+plural(D.sunward.features.reduce(function(a, g){ return a + g.items.length; }, 0),'map feature')+' and '+D.sunward.stories.length+' stories; no technology.';
  if (n === 17 && D.mosaic) note = 'Showing round 17 only: '+inRound(D.buildings, 17).length+' buildings and wonders for '+plural(D.mosaic.counts.techs,'technology','technologies')+' that had too few; no technology, civic or unit.';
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
document.getElementById('only11').addEventListener('click', function(){ setRF(RF === 11 ? 0 : 11); show(cur); });
document.getElementById('only12').addEventListener('click', function(){ setRF(RF === 12 ? 0 : 12); show(cur); });
document.getElementById('only13').addEventListener('click', function(){ setRF(RF === 13 ? 0 : 13); show(cur); });
document.getElementById('only14').addEventListener('click', function(){ setRF(RF === 14 ? 0 : 14); show(cur); });
document.getElementById('only15').addEventListener('click', function(){ setRF(RF === 15 ? 0 : 15); show(cur); });
document.getElementById('only16').addEventListener('click', function(){ setRF(RF === 16 ? 0 : 16); show(cur); });
document.getElementById('only17').addEventListener('click', function(){ setRF(RF === 17 ? 0 : 17); show(cur); });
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
