// Společný stav ovládání a scény. Obě okna běží ve stejném prohlížeči,
// domlouvají se přes BroadcastChannel a poslední stav drží localStorage.
const KEY = 'whisky-stav';
const ch = new BroadcastChannel('whisky');
export const KROKY = ['Představení', 'Vůně', 'Chuť', 'Dozvuk', 'Odkud ta chuť', 'Historie', 'Perlička'];
const VYCHOZI = { mode: 'jazz', id: null, step: 0, flight: null, pos: 0, pour: 0, music: 0, own: '', play: true, vol: 55, fire: 25, bg: 'video' };

let stav = { ...VYCHOZI };
try { stav = { ...VYCHOZI, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}

const posluchaci = [], tvPosluchaci = [];
export const get = () => stav;
export function set(zmena) {
  stav = { ...stav, ...zmena };
  try { localStorage.setItem(KEY, JSON.stringify(stav)); } catch {}
  ch.postMessage({ t: 'stav', stav });
  posluchaci.forEach(f => f(stav));
}
export const naStav = f => { posluchaci.push(f); f(stav); };
export const naTv = f => tvPosluchaci.push(f);
export const posliTv = zprava => ch.postMessage({ t: 'tv', ...zprava });
ch.onmessage = ({ data }) => {
  if (data.t === 'stav') { stav = data.stav; posluchaci.forEach(f => f(stav)); }
  if (data.t === 'tv') tvPosluchaci.forEach(f => f(data));
};

// Kroky, které umí obě strany (tlačítka i klávesy)
export function degustace(id, navic = {}) { set({ mode: 'dram', id, step: 0, flight: null, pos: 0, ...navic }); }
export function ochutnavka(f) { set({ mode: 'uvod', flight: f.id, pos: 0, id: f.steps[0].id, step: 0 }); }
export function dalsi(flights) {
  if (stav.mode === 'video') return set({ mode: 'dram' });
  if (stav.mode === 'uvod') return set({ mode: 'dram', step: 0 });
  if (stav.mode !== 'dram') return;
  if (stav.step < KROKY.length - 1) return set({ step: stav.step + 1 });
  const f = flights.find(x => x.id === stav.flight);
  if (f && stav.pos < f.steps.length - 1) set({ pos: stav.pos + 1, id: f.steps[stav.pos + 1].id, step: 0 });
}
export function zpet(flights) {
  if (stav.mode === 'video') return set({ mode: 'dram' });
  if (stav.mode !== 'dram') return;
  if (stav.step > 0) return set({ step: stav.step - 1 });
  const f = flights.find(x => x.id === stav.flight);
  if (!f) return;
  if (stav.pos > 0) set({ pos: stav.pos - 1, id: f.steps[stav.pos - 1].id, step: 0 });
  else set({ mode: 'uvod' });
}
export const cas = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
export function ytId(text) {
  const t = (text || '').trim();
  const pl = t.match(/[?&]list=([\w-]+)/), v = t.match(/(?:v=|youtu\.be\/|embed\/|live\/|shorts\/)([\w-]{11})/) || t.match(/^([\w-]{11})$/);
  if (v) return { v: v[1] };
  if (pl) return { list: pl[1] };
  return null;
}
