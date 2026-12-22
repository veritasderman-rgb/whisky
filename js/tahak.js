// Tahák pro hostitele: co o whisky říct, než ji ochutnáte. Na televizi se neukazuje.
import T from '../data/tahaky.js';
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const ZDROJ = { v: 'Z videa Alkohol.cz o téhle whisky, doplněno z karty.', p: 'Z příbuzného videa Alkohol.cz a z karty.', k: 'Z karty a z webu. Video není, nebo nemá přepis.' };
const D = document.createElement('dialog'); D.className = 'zapis tahak'; D.setAttribute('aria-labelledby', 't-nazev'); document.body.append(D); D.addEventListener('click', e => { if (e.target === D || e.target.closest('[data-zavri]')) D.close(); });
let sleduje = false; D.addEventListener('close', () => { sleduje = false; });
export const maTahak = id => !!T[id];
function napln(w) {
  const t = T[w.id]; if (!t) return false; const o = (n, x) => x ? `<h3>${n}</h3><p>${esc(x)}</p>` : '';
  D.innerHTML = `<div class="tk"><h2 id="t-nazev" tabindex="-1" autofocus style="outline:0">${esc(w.name)}</h2>${t.rikej ? `<p class="rikej">čti přibližně: ${esc(t.rikej)}</p>` : ''}<p class="start">${esc(t.start)}</p>${o('Co to je', t.co)}${o('Historka', t.pribeh)}${o('U skleničky', t.chut)}${o('Na závěr', t.zaver)}${t.pozor ? `<p class="pozor"><b>Pozor:</b> ${esc(t.pozor)}</p>` : ''}<p class="zdroj">${ZDROJ[t.zdroj]}</p><div class="tl"><button class="hl" data-zavri>Zavřít</button></div></div>`;
  D.dataset.id = w.id; D.scrollTop = 0; return true;
}
export function tahak(w, sleduj) { if (napln(w)) { sleduje = !!sleduj; if (!D.open) D.showModal(); D.scrollTop = 0; } }
// otevřený tahák jde s lahví na televizi
export function dalsiTahak(w) { if (D.open && sleduje && w && D.dataset.id !== w.id) napln(w); }
