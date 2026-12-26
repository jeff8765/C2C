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
