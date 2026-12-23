// Zvuky scének: kdy (vteřina scénky), co (zatisi/zvuky/*.m4a), jak nahlas (0–1). Prohlížeč je pustí až po kliknutí na „Začít večer“.
export const ZVUKY = {
  nalev: [[.15, 'zatka', .8], [2.85, 'nalev', .9], [7.2, 'postav', .8]], sklenka: [[.2, 'sklenka', .7], [3.35, 'sklenka', .7]], kniha: [[.3, 'kniha', .7], [2.9, 'kniha', .7]],
  postava: [[0, 'kroky', .55], [3.4, 'cinknuti', .9], [4.7, 'kroky', .55]], postava_zpet: [[0, 'kroky', .55], [4.1, 'cinknuti', .9], [5, 'kroky', .55]], dudak: [[0, 'dudy', .75]], kocka: [[.3, 'mys', .5], [2.6, 'kocka', .8]], trpaslik: [[1.3, 'trpaslik', .8]],
  drak: [[0, 'drak', 1]], letajici: [[.2, 'stranky', .6]], krouzky: [[0, 'puf', .7], [1.5, 'puf', .7], [3, 'puf', .7]], kostka: [[.35, 'kostka', 1], [.95, 'kostka', .7], [1.4, 'kostka', .5], [1.7, 'kostka', .3]],
  lochneska: [[.45, 'vynor', .8], [2.1, 'lochneska', .8], [5.1, 'vynor', .7]], andilek: [[.2, 'andel', .8]], darek: [[.2, 'rolnicky', .8]], prsten: [[.1, 'prsten', .8]], runy: [[.4, 'runy', .8]], orel: [[.2, 'orel', .7]], pruvod: [[0, 'pruvod', .8]],
  pavouk: [[.3, 'pavouk', .6], [4.6, 'pavouk', .5]], bludicky: [[.8, 'bludicky', .7]], netopyr: [[.2, 'netopyr', .8]], lektvar: [[.4, 'lektvar', .7]], vodnik: [[.9, 'vodnik', .8]], pani: [[.8, 'pani', .7]], havran: [[.3, 'kridla', .7], [2.9, 'havran', .9], [6.4, 'kridla', .7]],
  teleport: [[0, 'teleport', .8], [5.6, 'teleport', .8]], talir: [[.3, 'talir', .7]], raketa: [[0, 'raketa1', 1], [4.6, 'raketa2', 1]], robot: [[0, 'robot', .7], [3.3, 'pip', .7], [6, 'robot', .7]], planeta: [[.3, 'planeta', .6]], skok: [[1.4, 'skok', 1]],
  jiskry: [[0, 'jiskry', .8]], zarovka: [[0, 'zarovka', .6]], auto: [[.2, 'auto', .7]],
};
let kon = null; const ulozene = {};
export function povol() { try { kon ??= new AudioContext(); kon.resume(); } catch {} }
async function nacti(n) { return ulozene[n] ??= fetch(`zatisi/zvuky/${n}.m4a`).then(r => r.ok ? r.arrayBuffer() : Promise.reject(r.status)).then(b => kon.decodeAudioData(b)).catch(() => null); }
export const priprav = k => { if (kon) for (const [, n] of ZVUKY[k] || []) nacti(n); };
// Ozvučení jedné scénky: krok(čas) volá scéna při každém snímku, ticho() zvuk plynule ukončí
export function ozvuc(k, hlasitost) {
  const plan = ZVUKY[k]; if (!plan || !kon) return null; const hraje = []; let i = 0; priprav(k);
  return {
    krok(c) { while (i < plan.length && c >= plan[i][0]) { const [, n, h] = plan[i++], v = hlasitost() / 100; if (v <= 0) continue; nacti(n).then(b => { if (!b || kon.state !== 'running') return; const s = kon.createBufferSource(), g = kon.createGain(); s.buffer = b; g.gain.value = h * v * v * 1.6; s.connect(g).connect(kon.destination); s.start(); hraje.push(g); }); } },
    ticho() { for (const g of hraje) { try { g.gain.setTargetAtTime(0, kon.currentTime, .25); } catch {} } },
  };
}
