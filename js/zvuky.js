// Zvuky scének: kdy (vteřina scénky), co (zatisi/zvuky/*.m4a), jak nahlas (0–1). Prohlížeč je pustí až po kliknutí na „Začít večer“.
export const ZVUKY = {
  nalev: [[.15, 'zatka', .8], [2.85, 'nalev', .9], [7.2, 'postav', .8]], sklenka: [[.2, 'sklenka', .7], [3.35, 'sklenka', .7]], kniha: [[.3, 'kniha', .7], [2.9, 'kniha', .7]],
  postava: [[0, 'kroky', .55], [3.4, 'cinknuti', .9], [4.7, 'kroky', .55]], postava_zpet: [[0, 'kroky', .55], [4.1, 'cinknuti', .9], [5, 'kroky', .55]], dudak: [[0, 'dudy2', .75]], kocka: [[.8, 'mys', .5], [4.6, 'kocka', .8], [6, 'mys', .5]], trpaslik: [[0, 'trpchuze', .7], [5.9, 'trpaslik', .9]],
  drak: [[.5, 'drak', 1]], letajici: [[.2, 'stranky', .6]], krouzky: [[0, 'puf', .7], [1.1, 'puf', .7], [2.1, 'puf', .7]], kostka: [[.4, 'kostka', 1], [.66, 'kostka', .45], [.8, 'kostka', .58], [.93, 'kostka', .42], [1.02, 'kostka', .55], [1.22, 'kostka', .77], [1.37, 'kostka', .48], [2.3, 'fanfara', .6]],
  lochneska: [[.45, 'vynor', .8], [2.1, 'lochneska', .8], [5.1, 'vynor', .7]], andilek: [[.05, 'mavani', 1], [3.2, 'kridla', .6], [4.2, 'dosed', 1], [5.15, 'pozdrav', .7], [6.2, 'andel', .9]], darek: [[.2, 'rolnicky', .8]], prsten: [[.1, 'prsten', .8]], runy: [[.4, 'runy', .8]], orel: [[1, 'orel', .7]], pruvod: [[0, 'pruvod', .8]],
  pavouk: [[.2, 'pavouk', .6], [4, 'pavouk', .5]], bludicky: [[.8, 'bludicky', .7]], netopyr: [[.3, 'netopyr', .8], [1.6, 'netopyr', .45]], lektvar: [[.5, 'vreni', .8], [3.3, 'mlha', 1], [4.2, 'lektvar', .45]], vodnik: [[.9, 'vodnik', .8]], pani: [[.8, 'pani', .7]], havran: [[.7, 'kostka', .25], [1.3, 'kostka', .25], [1.9, 'kostka', .25], [2.5, 'kostka', .25], [4.9, 'havran', .9], [5.5, 'havran', .9], [7.1, 'kostka', .25], [7.6, 'kostka', .25], [8.1, 'kostka', .25]],
  teleport: [[.1, 'teleport', .8], [5.9, 'teleport', .8]], talir: [[.3, 'talir', .7], [2.5, 'teleport', .4]], raketa: [[0, 'raketa1', 1], [4.6, 'raketa2', 1]], robot: [[0, 'robot', .7], [3.3, 'pip', .7], [6.4, 'robot', .7]], planeta: [[.3, 'planeta', .6]], skok: [[.95, 'nabeh', .9], [3.38, 'tunel', 1], [5.55, 'vystup', 1], [5.8, 'planeta', .5]],
  jiskry: [[0, 'jiskry', .8]], zarovka: [[0, 'zarovka', .6]], auto: [[.2, 'auto', .7]],
  silvestr: [[1.4, 'sklenka', .3], [2.15, 'zatka2', 1], [3, 'ohnostroj2', 1], [6.3, 'jiskry', .5]], vlacek: [[0, 'vlacek', .9], [5.6, 'vlacek', .9]], lod: [[0, 'lod', .8], [3.88, 'delo', 1], [9.2, 'kostka', .3]], fenix: [[.2, 'fenix', .9], [6.6, 'popel', 1]],
  sachy: [[.1, 'bludicky', .3], [1.45, 'figurka', .9], [2.2, 'figurka', .9], [2.95, 'figurka', .9], [3.7, 'figurka', 1], [4.45, 'figurka', .9], [5.3, 'figurka', 1], [6.1, 'figurka', 1], [6.2, 'kostka', .4], [7.5, 'kral', 1], [8.9, 'bludicky', .3]],
  kostlivec: [[.2, 'pani', .35], [.6, 'kosti', .9], [3.7, 'cinknuti', .8], [4.9, 'nalev', .4], [7.05, 'hromada', 1], [8.7, 'pani', .3]], kotlik: [[.2, 'postav', .6], [1.5, 'puf', .5], [1.8, 'kotlik', 1]], ovce: [[.2, 'ovce', .9], [5.2, 'ovce', .35]],
  golem: [[.3, 'cihly', 1], [4.2, 'dopad', .3], [6.75, 'poleno', 1], [8.3, 'cihly', .9]], velikonoce: [[0, 'zajic', .8], [3.9, 'zajic', .7], [4.6, 'vejce', 1]], carodejnice: [[.8, 'carodejnice', 1], [3.55, 'cinknuti', .8]], leto: [[0, 'cvrcci', .8], [4.62, 'hrom2', 1], [7.3, 'zarovka', .6]],
  podzim: [[0, 'listi', 1]], halloween: [[.1, 'cihly', .25], [2, 'puf', .5], [2.4, 'dyne', 1], [2.9, 'netopyr', .6], [5.7, 'dyne', .6]],
  mec: [[.3, 'jiskry', .5], [.4, 'teleport', .4], [2.68, 'mec', 1], [3.2, 'bludicky', .4]],
  mimik: [[.42, 'postav', 1], [2.7, 'mimik', 1], [3.2, 'mince', .8], [7.2, 'cinknuti', .4]],
  demoni: [[0, 'bludicky', .5], [1.3, 'demon', .9], [4.05, 'dopad', 1], [4.3, 'pes', .7], [4.9, 'pes', .6], [5.65, 'sek', .9], [6, 'kouzlo', .8], [6.95, 'demon', .7], [8, 'sek', .7], [8.7, 'kouzlo', .8], [9.4, 'kouzlo', .8], [10.35, 'sek', 1], [10.6, 'smrt', 1], [14.2, 'bludicky', .4]],
};
let kon = null, ven = null; const ulozene = {};
export function povol() { try { if (!kon) { kon = new AudioContext(); ven = kon.createDynamicsCompressor(); ven.threshold.value = -10; ven.ratio.value = 12; ven.attack.value = .002; ven.connect(kon.destination); } kon.resume(); } catch {} }
// jednorázový zvuk mimo scénky (hrom, ohňostroj) a tichý ruch za oknem ve smyčce
export function jeden(n, za = 0, h = 1, hlas = 60) { const v = hlas / 100; if (!kon || v <= 0) return; nacti(n).then(b => { if (!b || kon.state !== 'running') return; const s = kon.createBufferSource(), g = kon.createGain(); s.buffer = b; g.gain.value = h * v * v * 3.2; s.connect(g).connect(ven); s.start(kon.currentTime + za); }); }
let ruch = null;
export function smycka(co, hlas) {
  if (!kon) return; const n = co?.[0] || null, h = co ? co[1] * (hlas / 100) ** 2 * 2.4 : 0;
  if (ruch?.n !== n) { if (ruch) { const x = ruch; x.g?.gain.setTargetAtTime(0, kon.currentTime, .8); setTimeout(() => { try { x.s?.stop(); } catch {} }, 4000); } ruch = n ? { n } : null; if (n) { const x = ruch; nacti(n).then(b => { if (!b || ruch !== x) return; x.s = kon.createBufferSource(); x.g = kon.createGain(); x.s.buffer = b; x.s.loop = true; x.g.gain.value = 0; x.s.connect(x.g).connect(ven); x.s.start(); x.h = -1; }); } }
  if (ruch?.g && ruch.h !== h) { ruch.h = h; ruch.g.gain.setTargetAtTime(h, kon.currentTime, 1.2); }
}
async function nacti(n) { return ulozene[n] ??= fetch(`zatisi/zvuky/${n}.m4a`).then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status)).then(b => kon.decodeAudioData(b)).catch(() => null); }
export const priprav = k => { if (kon) for (const [, n] of ZVUKY[k] || []) nacti(n); };
// Ozvučení jedné scénky: krok(čas) volá scéna při každém snímku, ticho() zvuk plynule ukončí
export function ozvuc(k, hlasitost) {
  const plan = ZVUKY[k]; if (!plan || !kon) return null; const hraje = []; let i = 0; priprav(k);
  return {
    krok(c) { while (i < plan.length && c >= plan[i][0]) { const [, n, h] = plan[i++], v = hlasitost() / 100; if (v <= 0) continue; nacti(n).then(async b => { if (!b) return; if (kon.state !== 'running') { await Promise.race([kon.resume(), new Promise(r => setTimeout(r, 400))]).catch(() => {}); if (kon.state !== 'running') return; } const s = kon.createBufferSource(), g = kon.createGain(); s.buffer = b; g.gain.value = h * v * v * 3.2; s.connect(g).connect(ven); s.start(); hraje.push(g); }); } },
    ticho() { for (const g of hraje) { try { g.gain.setTargetAtTime(0, kon.currentTime, .25); } catch {} } },
  };
}
