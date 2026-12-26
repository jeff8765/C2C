// Runs the page script under node with a minimal DOM stub and reports what each view produced.
const fs = require('fs'), path = require('path');
const data = fs.readFileSync(path.join(__dirname, 'data.json'), 'utf8');
const els = {};
function el(id) {
  if (!els[id]) els[id] = {
    id, hidden: false, innerHTML: '', textContent: id === 'hz-data' ? data : '', value: '', dataset: {}, children: [],
    attrs: {}, classList: { contains() { return false; } },
    setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; },
    addEventListener() {}, appendChild(c) { this.children.push(c); }, querySelectorAll() { return this.children; },
    querySelector() { return el(id + '>x'); }, scrollIntoView() {}, getContext() { return null; },
  };
  return els[id];
}
global.document = { getElementById: el, createElement: () => el('new' + Math.random()), addEventListener() {} };
global.window = { addEventListener() {}, scrollTo() {} };
const hashes = ['overview', 'buildings', 'legacy', 'goods', 'events', 'units', 'guide', 'art', 'notes', 'map'];
let src = fs.readFileSync(path.join(__dirname, 'page.js'), 'utf8');
// expose show() for the dry run
src = src.replace("show(location.hash.slice(1) || 'overview');", "global.__show = show; show('overview');");
global.location = { hash: '' };
try { eval(src); } catch (e) { console.log('LOAD ERROR', e.stack); process.exit(1); }
for (const h of hashes) {
  try {
    if (h === 'map') { const cv = el('solmap'); cv.dataset = { done: '1' }; }
    global.__show(h);
    const html = h === 'buildings' ? el('b-grid').innerHTML : el('v-' + h).innerHTML;
    const bad = (html.match(/undefined|NaN|\[object/g) || []).length;
    console.log(h.padEnd(10), 'chars', String(html.length).padStart(7), 'articles', (html.match(/<article/g) || []).length, 'imgs', (html.match(/<img/g) || []).length, 'bad tokens', bad, h === 'buildings' ? el('b-count').textContent : '');
    if (bad) console.log('   ', html.match(/.{60}(undefined|NaN|\[object).{40}/)[0]);
  } catch (e) { console.log(h, 'ERROR', e.stack.split('\n').slice(0, 4).join(' | ')); }
}
