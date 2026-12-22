import D from '../data/whisky.js';
import { get, set, naStav, naTv, KROKY, degustace, ochutnavka, dalsi, zpet, cas, ytId } from './stav.js';
const $ = s => document.querySelector(s), W = Object.fromEntries(D.whisky.map(w => [w.id, w]));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;'), norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const hlaska = t => { const h = $('#hlaska'); h.textContent = t; h.classList.add('je'); clearTimeout(h.t); h.t = setTimeout(() => h.classList.remove('je'), 5000); };

/* TV */
let okno = null, posledni = 0, tv = {};
$('#otevri').onclick = () => { okno = window.open('tv.html', 'whisky-tv', 'popup,width=1280,height=720'); if (!okno) hlaska('Chrome okno zablokoval. Povol vyskakovací okna, nebo otevři tv.html ručně.'); else okno.focus(); };
naTv(z => { if (z.co === 'hlaska') return hlaska(z.text); if (z.co === 'konec') posledni = 0; else { posledni = Date.now(); tv = z; } stavTv(); });
function stavTv() { const je = Date.now() - posledni < 7000, e = $('#tv-stav'); e.classList.toggle('je', je && tv.zahajeno); e.textContent = !je ? 'Scéna není otevřená' : !tv.zahajeno ? 'Scéna čeká na „Začít večer“' : tv.hraje ? 'Scéna běží, hudba hraje' : 'Scéna běží'; $('#otevri').classList.toggle('hl', !je); }
setInterval(stavTv, 2000);

/* Sbírka */
const skupiny = [...new Set(D.whisky.map(w => w.group))], F = { g: null, x: null };
$('#filtry').innerHTML = skupiny.map(g => `<button data-g="${g}" aria-pressed="false">${g}</button>`).join('') + [['kour', 'S kouřem'], ['bez', 'Bez kouře'], ['video', 'S videem']].map(([k, t]) => `<button data-x="${k}" aria-pressed="false">${t}</button>`).join('');
$('#filtry').onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.g ? 'g' : 'x', v = b.dataset[k]; F[k] = F[k] === v ? null : v; document.querySelectorAll(`#filtry [data-${k}]`).forEach(q => q.setAttribute('aria-pressed', q.dataset[k] === F[k])); seznam(); };
$('#hledej').oninput = () => seznam();
const vyber = () => { const q = norm($('#hledej').value.trim()); return D.whisky.filter(w => (!F.g || w.group === F.g) && (!F.x || (F.x === 'kour' ? w.smoke : F.x === 'bez' ? !w.smoke : w.video)) && (!q || norm([w.name, w.origin, w.region, w.profile, w.nose, w.palate].join(' ')).includes(q))); };
function seznam() {
  const v = vyber(), s = get();
  $('#seznam').innerHTML = v.map(w => `<li class="${s.mode !== 'jazz' && s.id === w.id ? 'je' : ''}"><button data-id="${w.id}"><span class="c">${w.no}</span><b>${esc(w.name)}</b><span class="v">${w.video ? (w.video.exact ? 'video' : 'příbuzné video') : ''}</span><small>${esc(w.region)}, ${esc(w.abv)} · ${esc(w.profile)}</small></button></li>`).join('') || '<li style="padding:1em .35em;color:var(--dym)">Nic neodpovídá. Zkus zrušit filtr nebo kratší hledání.</li>';
}
$('#seznam').onclick = e => { const b = e.target.closest('[data-id]'); if (b) degustace(b.dataset.id); };
$('#nahodna').onclick = () => { const v = vyber().filter(w => w.id !== get().id); if (v.length) degustace(v[Math.random() * v.length | 0].id); };

/* Ochutnávky */
$('#ochutnavky').innerHTML = D.flights.map(f => `<article><h3>${esc(f.name)}</h3><p>${esc(f.sub)}</p><ol>${f.steps.map(x => `<li>${esc(W[x.id].name)}</li>`).join('')}</ol><button class="hl" data-f="${f.id}">Spustit na TV</button></article>`).join('');
$('#ochutnavky').onclick = e => { const b = e.target.closest('[data-f]'); if (b) ochutnavka(D.flights.find(f => f.id === b.dataset.f)); };
document.querySelectorAll('[data-z]').forEach(b => b.onclick = () => { document.querySelectorAll('[data-z]').forEach(q => { const je = q === b; q.setAttribute('aria-selected', je); $('#' + q.dataset.z).hidden = !je; }); });

/* Teď na TV */
function ted(s) {
  const w = W[s.id], f = D.flights.find(x => x.id === s.flight), T = $('#ted');
  if (s.mode === 'jazz' || !w) { T.innerHTML = `<div class="co">Teď na TV</div><h2>Jazz</h2><p class="n">Vyber lahev ze sbírky a na televizi začne degustace.</p>${w ? `<div class="rada"><button data-a="zpetkw">Vrátit se: ${esc(w.name)}</button></div>` : ''}`; return; }
  if (s.mode === 'uvod') { T.innerHTML = `<div class="co">Ochutnávka, úvod</div><h2>${esc(f.name)}</h2><p class="n">${esc(f.intro)}</p><div class="rada"><button class="hl" data-a="dalsi">První: ${esc(w.name)}</button><button data-a="jazz">Zpět k jazzu</button></div>`; return; }
  const texty = [f ? f.steps[s.pos].text : w.profile, w.nose, w.palate, w.finish, w.why, w.history, w.trivia], konec = s.step === KROKY.length - 1, pristi = f && s.pos < f.steps.length - 1 ? W[f.steps[s.pos + 1].id] : null;
  T.innerHTML = `<div class="co">${f ? `${esc(f.name)}, ${s.pos + 1}. z ${f.steps.length}` : 'Degustace'}</div><h2>${esc(w.name)}</h2><p class="n"><b>${KROKY[s.step]}:</b> ${esc(texty[s.step])}</p>
  <div class="rada">${KROKY.map((k, i) => `<button data-k="${i}" aria-pressed="${i === s.step && s.mode === 'dram'}">${k}</button>`).join('')}</div>
  <div class="rada"><button data-a="zpet" ${s.mode === 'dram' && !s.step && !f ? 'disabled' : ''}>Zpět</button><button class="hl" data-a="dalsi" ${konec && !pristi && s.mode === 'dram' ? 'disabled' : ''}>${konec && pristi ? 'Další lahev: ' + esc(pristi.name) : 'Další'}</button><button data-a="nalit">Nalít znovu</button><button data-a="jazz">Zpět k jazzu</button></div>
  <div class="vid">${w.video ? (s.mode === 'video' ? '<button class="hl" data-a="stop">Ukončit video</button>' : '<button class="hl" data-a="video">Pustit video</button>') + `<span>${w.video.exact ? 'Alkohol.cz' : 'Alkohol.cz, příbuzné'}: ${esc(w.video.title)}, ${cas(w.video.sec)}</span>` : '<span>Alkohol.cz k téhle whisky ani palírně video nemá.</span>'}</div>`;
}
$('#ted').onclick = e => {
  const b = e.target.closest('button'); if (!b) return; if (b.dataset.k) return set({ mode: 'dram', step: +b.dataset.k });
  ({ dalsi: () => dalsi(D.flights), zpet: () => zpet(D.flights), jazz: () => set({ mode: 'jazz' }), zpetkw: () => set({ mode: 'dram' }), video: () => set({ mode: 'video' }), stop: () => set({ mode: 'dram' }), nalit: () => set({ mode: 'dram', pour: Date.now() }) })[b.dataset.a]?.();
};

/* Hudba */
$('#hudba').insertAdjacentHTML('beforeend', D.music.map((m, i) => `<label class="volba"><input type="radio" name="m" value="${i}"><span>${m.title} <small>${m.note}</small></span></label>`).join('') + '<label class="volba"><input type="radio" name="m" value="own"><span>Vlastní odkaz z YouTube</span></label><div class="vlastni"><input id="own" aria-label="Odkaz na video nebo playlist z YouTube" placeholder="Odkaz na video nebo playlist"><button id="own-ok">Pustit</button></div>');
const vlastni = () => { if (!ytId($('#own').value)) { hlaska('Tohle nevypadá jako odkaz na YouTube.'); obnov(get()); return; } set({ own: $('#own').value.trim(), music: 'own', play: true }); };
$('#hudba').onchange = e => { if (e.target.name !== 'm') return; e.target.value === 'own' ? vlastni() : set({ music: +e.target.value, play: true }); };
$('#own-ok').onclick = e => { e.preventDefault(); vlastni(); };
for (const k of ['vol', 'fire']) $('#' + k).oninput = e => set({ [k]: +e.target.value });
$('#play').onclick = () => set({ play: !get().play });
document.querySelectorAll('[data-bg]').forEach(b => b.onclick = () => set({ bg: b.dataset.bg }));
function obnov(s) {
  document.querySelectorAll('[name=m]').forEach(r => { r.checked = r.value === String(s.music); }); if (document.activeElement !== $('#own')) $('#own').value = $('#own').value || s.own;
  for (const k of ['vol', 'fire']) { $('#' + k).value = s[k]; $('#' + k).nextElementSibling.textContent = s[k]; }
  $('#play').textContent = s.play ? 'Ztišit hudbu' : 'Pustit hudbu'; document.querySelectorAll('[data-bg]').forEach(b => b.setAttribute('aria-pressed', b.dataset.bg === s.bg));
}
let klic; naStav(s => { ted(s); obnov(s); const k = s.id + s.mode; if (k !== klic) { klic = k; seznam(); } }); stavTv();
