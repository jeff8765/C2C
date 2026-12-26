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
