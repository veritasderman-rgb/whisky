// Společný stav ovládání a scény. Okna ve stejném prohlížeči se domlouvají okamžitě přes
// BroadcastChannel, telefon a iPad přes /api/stav (databáze). Bez serveru funguje jen první cesta.
const KEY = 'whisky-stav';
const ch = new BroadcastChannel('whisky');
export const KROKY = ['Představení', 'Vůně', 'Chuť', 'Dozvuk', 'Odkud ta chuť', 'Historie', 'Perlička'];
// Zvyš při každé změně scény: ovládání pak pozná, že na televizi běží stará verze.
export const VERZE = 41;
const VYCHOZI = { mode: 'jazz', id: null, step: 0, flight: null, pos: 0, pour: 0, let: 0, music: 0, own: '', play: true, vol: 55, fire: 25, zvuk: 60, hlas: 80, vypravi: true, rec: '', obd: 'auto', poc: 'auto', odp: 0, bg: 'video', mapa: true, qr: false, trik: '', vypito: [], prani: [] };

let stav = { ...VYCHOZI };
try { stav = { ...VYCHOZI, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch {}

const posluchaci = [], tvPosluchaci = [], sitPosluchaci = [];
export const get = () => stav;
function prijmi(novy) { if (JSON.stringify(novy) === JSON.stringify(stav)) return; stav = novy; try { localStorage.setItem(KEY, JSON.stringify(stav)); } catch {} posluchaci.forEach(f => f(stav)); }
export function set(zmena) {
  prijmi({ ...stav, ...zmena });
  ch.postMessage({ t: 'stav', stav, zmena });
  Object.assign(ceka, zmena); clearTimeout(casovac); casovac = setTimeout(odesli, 90);
}
export const naStav = f => { posluchaci.push(f); f(stav); };
export const naTv = f => tvPosluchaci.push(f);
export const naSit = f => sitPosluchaci.push(f);
export const posliTv = zprava => ch.postMessage({ t: 'tv', ...zprava });
ch.onmessage = ({ data }) => {
  if (data.t === 'stav') { cizi = Date.now(); prijmi({ ...VYCHOZI, ...data.stav }); }
  if (data.t === 'tv') tvPosluchaci.forEach(f => f(data));
};

/* ---------- Síť ---------- */
let ceka = {}, casovac, leti = false, verze = 0, cizi = 0, posledniZmena = Date.now(), chyby = 0, tvInfo = null, bezi = false;
const sit = (o) => sitPosluchaci.forEach(f => f(o));
async function volej(telo) {
  const r = await fetch('/api/stav', telo ? { method: 'POST', body: JSON.stringify(telo), headers: { 'content-type': 'application/json' } } : { cache: 'no-store' });
  if (r.status === 401) { location.href = '/prihlaseni.html'; throw 0; } if (!r.ok) throw r.status; return r.json();
}
function zpracuj(o) {
  chyby = 0; if (o.v > verze) { const prvni = !verze; verze = o.v; if (!prvni || Object.keys(o.stav).length) { posledniZmena = Date.now(); if (!Object.keys(ceka).length) prijmi({ ...VYCHOZI, ...o.stav }); } }
  sit({ ok: true, tv: o.tv, tvPred: o.tvPred, role: o.role });
}
async function odesli() {
  if (!bezi || leti || !Object.keys(ceka).length) return; const z = ceka; ceka = {}; leti = true;
  try { zpracuj(await volej({ zmena: z })); } catch (e) { if (chyby++ < 5) { ceka = { ...z, ...ceka }; setTimeout(odesli, 1200); } else ceka = {}; sit({ ok: false }); }
  leti = false; if (Object.keys(ceka).length) setTimeout(odesli, 40);
}
export async function hlasTv(info) { if (!bezi) return; try { zpracuj(await volej({ tv: info })); } catch {} }
// tv: ptá se pořád; ovládání jen když je vidět. Po delší pauze se ptá řidčeji.
export function pripoj({ tv = false } = {}) {
  if (bezi || location.protocol === 'file:') return; bezi = true; let t;
  const tik = async () => {
    clearTimeout(t); if (!tv && document.hidden) return;
    if (!leti && !Object.keys(ceka).length && Date.now() - cizi > 700) { const v0 = verze; leti = true; try { const o = await volej(); if (v0 === verze) zpracuj(o); } catch { chyby++; sit({ ok: false }); } leti = false; if (Object.keys(ceka).length) odesli(); }
    const klid = Date.now() - posledniZmena; t = setTimeout(tik, chyby > 3 ? 15000 : klid > 4 * 3600e3 ? 20000 : klid > 1800e3 ? 3000 : tv ? 900 : 1600);
  };
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { posledniZmena = Math.max(posledniZmena, Date.now() - 1700e3); tik(); } }); tik();
}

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
