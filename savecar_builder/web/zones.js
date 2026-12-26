// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: where on a car a part of the list sits, by its name. Used when the 3D has no shape of its own for it: a colour, a
// setting, or a place where nothing is fitted yet. -> 'wheelF' | 'wheelR' | 'wheel' | 'front' | 'hood' | 'rear' | 'top' | 'side' | 'inside' | 'whole',
// or '' when there is nothing to look at (what is under the hood, performance).
const RULES = [
  [/brake reser|brake resov|\b(engine|transmission|boost|hoses?|pullies|intakes?|induction|turbo|supercharger|fuel tank|wash (cap|reser)|exhaust vfx|flames|chassis|underbody|performance)\b/, ''],
  [/\b(interior|seat|steering(?! angle)|roll ?cage|rollcage|sunstrip)\b/, 'inside'],
  [/\bfront\b.*\b(axle|wheel)|suspension front/, 'wheelF'],
  [/\brear\b.*\b(axle|wheel)|suspension rear|calipers rear/, 'wheelR'],
  [/\b(rims?|wheels?|tyres?|camber|spacing|calipers?|brakediscs|brakes|suspension|centre caps|steering angle)\b/, 'wheel'],
  [/\broof\b/, 'top'],
  [/\b(skirt|side|doors?|mirrors?|fenders?|wings)\b/, 'side'],
  [/\b(rear|spoiler|diffuser|exhaust|chute|trunk|boot|tow hook|tail light|plate)\b/, 'rear'],
  [/\b(bonnet|hood)\b/, 'hood'],
  [/\b(front|splitter|grill|headlight|canards?|bull ?bars?|towing)\b/, 'front'],
  [/\b(paint|body|livery|sticker|styling|wear|dirt|trim)\b/, 'whole']];
export function zoneOf(text) {
  const s = String(text || '').toLowerCase().replace(/[_/]+/g, ' ');
  for (const [re, z] of RULES) if (re.test(s)) return z;
  return '';
}
