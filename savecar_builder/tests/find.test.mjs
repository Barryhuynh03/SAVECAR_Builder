// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Run: node --test savecar_builder/tests/find.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import '../web/find.js';
const {part, has} = globalThis.FIND;
const P = [['Mâm', 'Rims', 'Bánh xe', ['Turbo Fans', 'Golden Mesh']], ['Màu mâm 1', 'Wheel rim 1 colour', 'Bánh xe', ['Gold · #9E7242', 'Black · #262626']], ['Ống xả', 'Exhaust', 'Máy', ['Titanium Exhaust']],
  ['Cánh gió sau', 'Spoiler', 'Thân xe Đuôi xe', ['Race Wing']], ['Vè bánh', 'Wings', 'Thân xe', []], ['Vật liệu cản trước', 'Front bumper finish', 'Thân xe', ['Twill Weave Gloss Carbon', 'Painted']],
  ['Màu sơn chính', 'Primary paint colour', 'Sơn, tem Màu xe', ['Torino Red · #8A0B00', 'Golden Brown']], ['Đèn nóc', 'Roof lights', 'Đèn', []], ['Sơn lò xo phuộc', 'Suspension Coil Respray', 'Máy', ['Anodized Red']],
  ['Bộ kit toàn thân', 'Body Kit', 'Thân xe', []], ['Turbo, siêu nạp', 'Induction', 'Máy', []], ['Khung chắn trước', 'Bull bar', 'Thân xe', []]]
  .map(([title, label, group, o]) => ({title, label, group, options: o.map((name, i) => ({name, w: '0000000' + i}))}));
const find = q => P.map(p => [part(q, p), p.title]).filter(x => x[0]).sort((a, b) => b[0].score - a[0].score).map(x => x[1]);

test('marks count when they are typed', () => {
  assert.deepEqual(find('vè'), ['Vè bánh']);              // not "weave"
  assert.equal(find('đèn')[0], 'Đèn nóc');
  assert.ok(!find('đèn').includes('Màu mâm 1'));
  assert.ok(find('đen').includes('Màu mâm 1') && !find('đen').includes('Đèn nóc'));
  assert.ok(!find('còi').includes('Sơn lò xo phuộc'));    // "coil"
});
test('other names of a part', () => {
  for (const [q, t] of [['pô', 'Ống xả'], ['bô', 'Ống xả'], ['ống bô', 'Ống xả'], ['đuôi gió', 'Cánh gió sau'], ['duoi gio', 'Cánh gió sau'], ['màu xe', 'Màu sơn chính'], ['mau xe', 'Màu sơn chính'], ['widebody', 'Bộ kit toàn thân'],
    ['la zăng', 'Mâm'], ['wheels', 'Mâm'], ['turbo', 'Turbo, siêu nạp'], ['mam', 'Mâm'], ['pô xe', 'Ống xả'], ['ống xả', 'Ống xả']]) assert.equal(find(q)[0], t, q);
  assert.deepEqual(find('wing').sort(), ['Cánh gió sau', 'Vè bánh']);
  assert.ok(!find('bô').includes('Vật liệu cản trước'));  // "carbon"
});
test('a part and one of its options together', () => {
  const r = part('mâm vàng', P[1]);
  assert.deepEqual([r.by.map(o => o.name), r.left], [['Gold · #9E7242'], 'vàng']);
  assert.deepEqual(find('mâm vàng').sort(), ['Màu mâm 1', 'Mâm']);
  assert.deepEqual(find('sơn đỏ').slice(0, 1), ['Màu sơn chính'].slice(0, 1));
});
test('a hash, nothing, and nonsense', () => {
  assert.ok(part('00000001', P[0]).by[0].name === 'Golden Mesh');
  assert.deepEqual(find('zzzz'), []);
});
test('the box of one list', () => {
  assert.ok(has('đỏ', 'Torino Red · #8A0B00') && has('torino', 'Torino Red') && has('8A0B', 'Torino Red · #8A0B00') && has('rino', 'Torino Red') && !has('vè', 'Twill Weave'));
  assert.ok(has('', 'x') && has('  ', 'x') && !has('xanh', 'Torino Red'));
});

test('one or many', () => assert.ok(FIND.part('gold rims', {title: 'Wheel Rim 1 Colour', label: '', group: '', options: [{w: '1', name: 'Gold'}]})));
test('every colour of the name typed, and of its group', () => {
  const item = {title: 'Màu sơn', label: 'paint colour', group: '', options: [{w: '1', name: 'Gold'}, {w: '2', name: 'Race Yellow'}, {w: '3', name: 'Mango', find: 'Mango Vàng Yellow'}, {w: '4', name: 'Navy'}]};
  const r = FIND.part('vàng', item);
  assert.deepEqual([r.by.map(o => o.w), r.left], [['1', '2', '3'], 'vàng']);
});
