// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The search of the page, as window.FIND. What is typed is looked for at the start of words, not anywhere in them: "vè" is not in
// "weave" and "bô" not in "carbon". A word typed with its marks only fits words with the same marks ("đèn" is not "đen"); typed
// without marks it fits both. SAME holds the other names people use, and the colours, as the parts' options are in English.
(root => {
const low = s => String(s ?? '').toLowerCase().normalize('NFC');
const plain = s => low(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
const SAME = `
pô, bô, ống bô, ống pô > ống xả, exhaust
đuôi gió, đuôi cá > cánh gió, spoiler
màu xe, sơn xe, màu thân xe > màu sơn, paint colour
hạ gầm, nâng gầm, độ gầm, nhún, phuộc, giảm xóc > gầm, suspension
widebody, wide body, body rộng, thân rộng > bộ kit, body kit
bodykit > body kit
ca pô, ca bô, nắp máy > capo, hood
sườn > hông, skirt
la zăng, lazang, la dăng, niềng, vành > mâm, rims
thắng > phanh, brake
vỏ, bánh > lốp, mâm
tay lái, volang, vô lăng > vô lăng, steering wheel
còi, còi hụ, hụ > còi, siren
đèn gầm, underglow > neon
kính xe, dán kính > màu kính, tint
hộp số, số > hộp số, transmission
decal, sticker, stickers > tem, livery, sticker
đen > black
trắng > white
đỏ > red
vàng > gold, yellow
xám > grey, gray
bạc > silver
xanh > blue, green
xanh dương, xanh biển, xanh nước biển > blue
xanh lá, xanh lá cây, xanh lục > green
cam > orange
tím > purple
hồng > pink
nâu > brown
be, kem > beige, cream
đồng > bronze, copper
mờ, nhám > matte, satin
bóng > gloss
ánh kim > metallic
crôm > chrome
wing > spoiler
wheel, wheels > rims
tire, tires > tyre, tyres
color > colour
gray > grey
muffler > exhaust
rollcage > roll cage
lowering, lift > suspension
cảnh sát, công an > police
xe máy, mô tô > bikes, mô tô
bán tải > pickups, bán tải`.trim().split('\n').flatMap(l => { const [a, b] = l.split(' > '); return a.split(', ').map(x => [x, b.split(', ')]); });

const wordsOf = s => s.split(/[^\p{L}\p{N}#&'+.]+/u).filter(Boolean);
const marked = w => w !== plain(w);
// a typed word against a text's word: from its start; "rims" finds "rim"
const fits = (typed, w) => marked(typed) ? w.startsWith(typed) : plain(w).startsWith(typed) || typed.length > 3 && typed.endsWith('s') && plain(w) === typed.slice(0, -1);
const holds = (typed, words) => words.some(w => fits(typed, w));

const kept = new Map();
// what was typed and the same with other names in its place: [[word, ...], ...], the typed one first
function ways(q){
  const text = wordsOf(low(q)).join(' ');
  if (kept.has(text)) return kept.get(text);
  const out = new Map([[text, 0]]);
  for (let round = 0; round < 2; round++) for (const [s, n] of [...out]) {
    if (n !== round) continue;
    for (const [from, to] of SAME) {
      const f = marked(s) && s.split(' ').some(marked) ? low(from) : plain(from), at = ` ${s} `.indexOf(` ${f} `);
      if (at < 0) continue;
      for (const x of to) { const y = ` ${s} `.replace(` ${f} `, ` ${x} `).trim(); if (!out.has(y) && out.size < 40) out.set(y, round + 1); }
    }
  }
  // "pô xe", "mâm xe": the word for the car says nothing here
  for (const [s, n] of [...out]) if (n || out.size === 1) { const y = ` ${s} `.replace(/ (xe|car) /g, ' ').trim(); if (y && !out.has(y)) out.set(y, 9); }
  const l = [...out.keys()].map(wordsOf).filter(w => w.length);
  if (kept.size > 200) kept.clear();
  kept.set(text, l);
  return l;
}
// whether a text (one option) has what was typed. In a short list a piece of a word will do
function has(q, text){
  const p = plain(q).trim();
  if (!p) return true;
  const w = wordsOf(low(text));
  return ways(q).some(l => l.every(x => holds(x, w))) || p.length > 2 && !marked(low(q).trim()) && plain(text).includes(p);
}
// how well a part fits: {score, by, left}. item: {title, label, group, options: [{name, w, find: text to look in, in place of the name}], boost: what puts it before others when
// only options fit}; by: its options that fit when the name
// alone doesn't, left: the words they were found by. null when it doesn't
function part(q, item){
  const id = low(q).trim();
  if (/^[0-9a-f]{8}$/.test(id)) { const by = item.options.filter(o => o.w === id); if (by.length) return {score: 500, by, left: ''}; }
  const T = wordsOf(low(item.title)), L = wordsOf(low(item.label)), G = wordsOf(low(item.group));
  let best = null, typed = null;
  ways(q).forEach((l, n) => {
    const name = l.filter(x => holds(x, T)), rest = l.filter(x => !holds(x, T)), left = rest.filter(x => !holds(x, L) && !holds(x, G));
    typed ??= left.join(' ');
    let score = 0, by = [];
    if (!rest.length) score = 200 + (T.join(' ') === l.join(' ') ? 60 : fits(l[0], T[0]) ? 30 : 0) - Math.min(20, T.length * 2);
    else if (!left.length) score = rest.some(x => holds(x, L)) || name.length ? 100 + (L.length === l.length ? 20 : 0) - Math.min(10, L.length) : 40;
    else {
      by = item.options.filter(o => { const w = wordsOf(low(o.find || o.name)); return left.every(x => holds(x, w)); });
      if (!by.length) return;
      score = name.length ? 120 : l.length > left.length ? 60 : 20;
    }
    score += (by.length ? item.boost || 0 : 0) - (n ? 5 : 0);
    if (!best || score > best.score) best = {score, by, left: left.join(' ')};
  });
  // "vàng" is gold and yellow: what was typed finds all of them, where it is all about the options
  if (best?.by.length && typed) { const all = item.options.filter(o => has(typed, o.find || o.name)); if (best.by.every(o => all.includes(o))) Object.assign(best, {by: all, left: typed}); }
  return best;
}
root.FIND = {plain, ways, has, part};
})(globalThis);
