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
