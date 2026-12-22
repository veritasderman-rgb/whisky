// Souhrn večera: co se pilo (ze scény) a známky z deníku od začátku večera.
import D from '../data/whisky.js';
import { prumer } from './denik.js';
const W = Object.fromEntries(D.whisky.map(w => [w.id, w])), HOD = 3600e3;
const den = t => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
// večer končí po osmi hodinách bez další whisky
export const vecer = s => { const l = (s.vypito || []).filter(x => W[x.id]); return l.length && Date.now() - l.at(-1).t < 8 * HOD ? l : []; };
export function souhrn(s, zapisy) {
  const l = vecer(s), od = den(l.length ? l[0].t : Date.now() - 6 * HOD), dnes = zapisy.filter(z => z.datum >= od && W[z.whisky]);
  const ids = [...new Set([...l.map(x => x.id), ...dnes.map(z => z.whisky)])];
  const radky = ids.map((id, i) => { const zn = dnes.filter(z => z.whisky === id && z.znamka); return { w: W[id], p: prumer(zn), n: zn.length, i }; });
  const nej = Math.max(...radky.map(r => r.p ?? 0)), viteze = nej > 0 ? radky.filter(r => r.p !== null && nej - r.p < .001) : [];
  return { radky: radky.sort((a, b) => (b.p ?? -1) - (a.p ?? -1) || a.i - b.i), viteze };
}
export const sklonuj = (n, a, b, c) => `${n} ${n === 1 ? a : n > 1 && n < 5 ? b : c}`;
export const ZEME = w => /Skotsk/.test(w.region) ? 'Skotsko' : /Norsko/.test(w.region) ? 'Norsko' : w.region.split(' · ').at(-1);
