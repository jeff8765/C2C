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

