import D from '../data/whisky.js';
import { nacti, naDenik, zapis, smaz, prumer, cislo, den } from './denik.js';
import MISTA from './mista.js';
import { tahak, dalsiTahak, maTahak } from './tahak.js';
import { vecer, souhrn } from './souhrn.js';
import { OBDOBI, POCASI } from './okno.js';
import { SCENKY as VSECHNY, HOTOVE } from './scenky.js';
import { VERZE, get, set, naStav, naTv, naSit, pripoj, KROKY, degustace, ochutnavka, dalsi, zpet, cas, ytId } from './stav.js';
const $ = s => document.querySelector(s), W = Object.fromEntries(D.whisky.map(w => [w.id, w]));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;'), norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const hlaska = t => { const h = $('#hlaska'); h.textContent = t; h.classList.add('je'); clearTimeout(h.t); h.t = setTimeout(() => h.classList.remove('je'), 5000); };

/* TV */
let okno = null, posledni = 0, tv = {};
// Nejdřív samostatné okno. Když ho Chrome nebo rozšíření nepustí, projde obyčejný odkaz a scéna se otevře v kartě.
$('#otevri').onclick = e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; try { okno = window.open('tv.html', 'whisky-tv', 'popup,width=1280,height=720'); } catch { okno = null; } if (okno) { e.preventDefault(); okno.focus(); } else hlaska('Scéna je v nové kartě. Vytáhni ji myší do vlastního okna.'); };
naTv(z => { if (z.co === 'hlaska') return hlaska(z.text); if (z.co === 'konec') posledni = 0; else { posledni = Date.now(); tv = z; } stavTv(); });
let sit = null, hlaskaCas = Date.now(), pan = true;
naSit(o => { if (o.ok) { sit = { ...o, cas: Date.now() }; if (o.tv?.hlaska && o.tv.hlaskaCas > hlaskaCas) { hlaskaCas = o.tv.hlaskaCas; if (Date.now() - posledni > 7000) hlaska(o.tv.hlaska); } if (pan !== (o.role === 'pan')) { pan = o.role === 'pan'; document.querySelectorAll('#qr,[data-z=denik]').forEach(e => e.hidden = !pan); } } else sit = { ok: false }; stavTv(); });
function stavTv() {
  const tady = Date.now() - posledni < 7000, dalku = sit?.ok && sit.tvPred !== null && sit.tvPred + (Date.now() - sit.cas) / 1000 < 40, z = tady ? tv : dalku ? sit.tv : {}, je = tady || dalku, e = $('#tv-stav');
  e.classList.toggle('je', !!(je && z.zahajeno)); e.textContent = sit && !sit.ok ? 'Bez spojení se serverem' : !je ? 'Scéna není otevřená' : z.zahajeno && z.ver !== VERZE ? 'Na TV běží stará verze: obnov scénu (Ctrl+F5) a klikni na „Začít večer“' : !z.zahajeno ? 'Scéna čeká na „Začít večer“' : z.hraje ? 'Scéna běží, hudba hraje' : 'Scéna běží'; $('#otevri').classList.toggle('hl', !je);
}
setInterval(stavTv, 2000);

const nahoru = () => { if (innerWidth <= 820) scrollTo({ top: 0, behavior: 'smooth' }); };
/* Sbírka */
const skupiny = [...new Set(D.whisky.map(w => w.group))], F = { g: null, x: null };
$('#filtry').innerHTML = skupiny.map(g => `<button data-g="${g}" aria-pressed="false">${g}</button>`).join('') + [['kour', 'S kouřem'], ['bez', 'Bez kouře'], ['video', 'S videem']].map(([k, t]) => `<button data-x="${k}" aria-pressed="false">${t}</button>`).join('');
$('#filtry').onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.g ? 'g' : 'x', v = b.dataset[k]; F[k] = F[k] === v ? null : v; document.querySelectorAll(`#filtry [data-${k}]`).forEach(q => q.setAttribute('aria-pressed', q.dataset[k] === F[k])); seznam(); };
$('#hledej').oninput = () => seznam();
const vyber = () => { const q = norm($('#hledej').value.trim()); return D.whisky.filter(w => (!F.g || w.group === F.g) && (!F.x || (F.x === 'kour' ? w.smoke : F.x === 'bez' ? !w.smoke : w.video)) && (!q || norm([w.name, w.origin, w.region, w.profile, w.nose, w.palate].join(' ')).includes(q))); };
function seznam() {
  const v = vyber(), s = get();
  $('#seznam').innerHTML = v.map(w => `<li class="${['uvod', 'dram', 'video'].includes(s.mode) && s.id === w.id ? 'je' : ''}"><button data-id="${w.id}"><span class="c">${w.no}</span><b>${esc(w.name)}</b><span class="v">${w.video ? (w.video.exact ? 'video' : 'příbuzné video') : ''}</span><small>${esc(w.region)}, ${esc(w.abv)} · ${esc(w.profile)}</small></button></li>`).join('') || '<li style="padding:1em .35em;color:var(--dym)">Nic neodpovídá. Zkus zrušit filtr nebo kratší hledání.</li>';
}
$('#seznam').onclick = e => { const b = e.target.closest('[data-id]'); if (b) { degustace(b.dataset.id); nahoru(); } };
$('#nahodna').onclick = () => { const v = vyber().filter(w => w.id !== get().id); if (v.length) degustace(v[Math.random() * v.length | 0].id); };

/* Ochutnávky */
$('#ochutnavky').innerHTML = D.flights.map(f => `<article><h3>${esc(f.name)}</h3><p>${esc(f.sub)}</p><ol>${f.steps.map(x => `<li>${esc(W[x.id].name)}</li>`).join('')}</ol><button class="hl" data-f="${f.id}">Spustit na TV</button></article>`).join('');
$('#ochutnavky').onclick = e => { const b = e.target.closest('[data-f]'); if (b) { ochutnavka(D.flights.find(f => f.id === b.dataset.f)); nahoru(); } };
document.querySelectorAll('[data-z]').forEach(b => b.onclick = () => { document.querySelectorAll('[data-z]').forEach(q => { const je = q === b; q.setAttribute('aria-selected', je); $('#' + q.dataset.z).hidden = !je; }); });

/* Teď na TV */
function ted(s) {
  const w = W[s.id], f = D.flights.find(x => x.id === s.flight), T = $('#ted'), v = vecer(s);
  if (s.mode === 'konec') return tedKonec(s, T);
  if (s.mode === 'jazz' || !w) { T.innerHTML = `<div class="co">Teď na TV</div><h2>Jazz</h2><p class="n">Vyber lahev ze sbírky a na televizi začne degustace.</p>${v.length ? `<p class="n" style="min-height:0">Dnes večer: ${v.map(x => esc(W[x.id].name)).join(', ')}.</p>` : ''}<div class="rada">${w ? `<button data-a="zpetkw">Vrátit se: ${esc(w.name)}</button>` : ''}${v.length ? '<button data-a="konec">Ukončit večer</button>' : ''}</div>`; return; }
  if (s.mode === 'uvod') { T.innerHTML = `<div class="co">Ochutnávka, úvod</div><h2>${esc(f.name)}</h2><p class="n">${esc(f.intro)}</p><div class="rada"><button class="hl" data-a="dalsi">První: ${esc(w.name)}</button><button class="tah" data-a="tahak">Tahák</button><button data-a="jazz">Zpět k jazzu</button></div>`; return; }
  const texty = [f ? f.steps[s.pos].text : w.profile, w.nose, w.palate, w.finish, w.why, w.history, w.trivia], konec = s.step === KROKY.length - 1, pristi = f && s.pos < f.steps.length - 1 ? W[f.steps[s.pos + 1].id] : null;
  T.innerHTML = `<div class="co">${f ? `${esc(f.name)}, ${s.pos + 1}. z ${f.steps.length}` : 'Degustace'}</div><h2>${esc(w.name)}</h2><p class="n"><b>${KROKY[s.step]}:</b> ${esc(texty[s.step])}</p>
  <div class="rada">${KROKY.map((k, i) => `<button data-k="${i}" aria-pressed="${i === s.step && s.mode === 'dram'}">${k}</button>`).join('')}</div>
  <div class="rada hlavni"><button data-a="zpet" ${s.mode === 'dram' && !s.step && !f ? 'disabled' : ''}>Zpět</button><button class="hl" data-a="dalsi" ${konec && !pristi && s.mode === 'dram' ? 'disabled' : ''}>${konec && pristi ? 'Další lahev: ' + esc(pristi.name) : 'Další'}</button></div>
  <div class="rada"><button class="tah" data-a="tahak">Tahák</button>${maTahak(w.id) ? '<button data-a="rec">Historka nahlas</button><button data-a="ticho">Ztišit hostitele</button>' : ''}<button data-a="zapsat">Zapsat do deníku</button><button data-a="nalit">Nalít znovu</button>${MISTA[w.id] ? '<button data-a="let">Mapa</button>' : ''}<button data-a="jazz">Zpět k jazzu</button><button data-a="konec">Ukončit večer</button></div>
  <div class="vid">${w.video ? (s.mode === 'video' ? '<button class="hl" data-a="stop">Ukončit video</button>' : '<button class="hl" data-a="video">Pustit video</button>') + `<span>${w.video.exact ? 'Alkohol.cz' : 'Alkohol.cz, příbuzné'}: ${esc(w.video.title)}, ${cas(w.video.sec)}</span>` : '<span>Alkohol.cz k téhle whisky ani palírně video nemá.</span>'}</div>`;
}
function tedKonec(s, T) {
  const { radky, viteze } = souhrn(s, zz), pil = new Set(vecer(s).map(x => x.id));
  T.innerHTML = `<div class="co">Teď na TV</div><h2>Konec večera</h2><p class="n" style="min-height:0">${!pan ? 'Přidej ještě své známky, na televizi se započítají samy.' : viteze.length ? `Vede ${viteze.map(r => esc(r.w.name)).join(' a ')}, ${cislo(viteze[0].p)} z 10.` : 'Vítěze určí známky v deníku. Dopiš je tady, televize se přepočítá sama.'}</p>
  <ul class="vecer">${radky.map(r => `<li><b>${esc(r.w.name)}</b><span>${r.p === null ? '' : `${cislo(r.p)}/10, ${r.n}×`}</span><button data-zap="${r.w.id}">Známka</button>${pil.has(r.w.id) && !r.n ? `<button data-pryc="${r.w.id}" aria-label="Vyřadit ${esc(r.w.name)} z večera">Vyřadit</button>` : ''}</li>`).join('')}</ul>
  <div class="rada"><button data-a="jazz">Zpět k jazzu</button>${pan ? '<button data-a="novy">Začít nový večer</button>' : ''}</div>`;
}
$('#ted').onclick = e => {
  const b = e.target.closest('button'); if (!b) return; if (b.dataset.k) return set({ mode: 'dram', step: +b.dataset.k });
  if (b.dataset.zap) return zapis(W[b.dataset.zap]); if (b.dataset.pryc) return set({ vypito: vecer(get()).filter(x => x.id !== b.dataset.pryc) });
  ({ dalsi: () => dalsi(D.flights), zpet: () => zpet(D.flights), jazz: () => set({ mode: 'jazz' }), zpetkw: () => set({ mode: 'dram' }), video: () => set({ mode: 'video' }), stop: () => set({ mode: 'dram' }), nalit: () => set({ mode: 'dram', pour: Date.now() }), let: () => set({ mode: 'dram', step: 0, let: Date.now() }), zapsat: () => zapis(W[get().id]), tahak: () => tahak(W[get().id], true), rec: () => set({ rec: `${get().id}:${Date.now()}` }), ticho: () => set({ rec: `stop:${Date.now()}` }), konec: () => { set({ mode: 'konec' }); nacti(); }, novy: () => set({ mode: 'jazz', vypito: [], flight: null, id: null, step: 0, pos: 0 }) })[b.dataset.a]?.();
};

/* Deník */
let razeni = 'datum', zz = [];
function denik() {
  const E = $('#denik'), zn = zz.filter(z => W[z.whisky]); if (!zn.length) { E.innerHTML = '<p>Deník je zatím prázdný. První zápis uděláš u whisky, která je zrovna na televizi, nebo z karty v katalogu.</p>'; return; }
  const sk = {}; zn.forEach(z => (sk[z.whisky] ||= []).push(z)); const por = Object.entries(sk).map(([id, l]) => ({ id, l, p: prumer(l) })).sort((a, b) => (b.p ?? 0) - (a.p ?? 0));
  E.innerHTML = `<div class="filtry"><button data-r="datum" aria-pressed="${razeni === 'datum'}">Podle data</button><button data-r="znamka" aria-pressed="${razeni === 'znamka'}">Podle známky</button></div>` + (razeni === 'znamka'
    ? `<ol class="zebricek">${por.map(x => `<li><b>${esc(W[x.id].name)}</b><span>${x.p === null ? 'bez známky' : cislo(x.p) + '/10'}, ${x.l.length}×</span></li>`).join('')}</ol>`
    : zn.map(z => `<article data-id="${z.id}"><h3>${esc(W[z.whisky].name)}</h3><p>${den(z.datum)}${z.znamka ? `, <b>${z.znamka}/10</b>` : ''}${z.s_kym ? ', ' + esc(z.s_kym) : ''}${z.ceka ? ' (čeká na odeslání)' : ''}</p>${z.poznamka ? `<div>${esc(z.poznamka)}</div>` : ''}<div class="rada"><button data-u>Upravit</button><button data-s>Smazat</button></div></article>`).join(''));
}
naDenik(l => { zz = l; denik(); if (get().mode === 'konec') ted(get()); });
setInterval(() => { if (get().mode === 'konec' && !document.hidden) nacti(); }, 8000);
$('#denik').onclick = async e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.r) { razeni = b.dataset.r; return denik(); } const z = zz.find(x => x.id === b.closest('article').dataset.id); if ('u' in b.dataset) return zapis(W[z.whisky], z); if (b.dataset.s !== 'ano') { b.dataset.s = 'ano'; b.textContent = 'Opravdu smazat?'; setTimeout(() => { if (b.isConnected) { b.dataset.s = ''; b.textContent = 'Smazat'; } }, 4000); return; } if (!await smaz(z.id)) hlaska('Zápis se nepodařilo smazat, zkus to znovu.'); };
$('#qr').onclick = () => set({ qr: !get().qr }); $('#mapa').onclick = () => set({ mapa: !get().mapa });

/* Hudba */
$('#hudba').insertAdjacentHTML('beforeend', D.music.map((m, i) => `<label class="volba"><input type="radio" name="m" value="${i}"><span>${m.title} <small>${m.note}</small></span></label>`).join('') + '<label class="volba"><input type="radio" name="m" value="own"><span>Vlastní odkaz z YouTube</span></label><div class="vlastni"><input id="own" aria-label="Odkaz na video nebo playlist z YouTube" placeholder="Odkaz na video nebo playlist"><button id="own-ok">Pustit</button></div>');
const vlastni = () => { if (!ytId($('#own').value)) { hlaska('Tohle nevypadá jako odkaz na YouTube.'); obnov(get()); return; } set({ own: $('#own').value.trim(), music: 'own', play: true }); };
$('#hudba').onchange = e => { if (e.target.name !== 'm') return; e.target.value === 'own' ? vlastni() : set({ music: +e.target.value, play: true }); };
$('#own-ok').onclick = e => { e.preventDefault(); vlastni(); };
for (const k of ['vol', 'fire', 'zvuk', 'hlas']) $('#' + k).oninput = e => set({ [k]: +e.target.value });
$('#play').onclick = () => set({ play: !get().play });
document.querySelectorAll('[data-bg]').forEach(b => b.onclick = () => set({ bg: b.dataset.bg }));
for (const [k, l] of [['obd', OBDOBI], ['poc', POCASI]]) { $('#' + k).innerHTML = l.map(([h, t]) => `<option value="${h}">${t}</option>`).join(''); $('#' + k).onchange = e => set({ [k]: e.target.value, mode: 'jazz', bg: 'zatisi' }); }
$('#odp').onclick = () => { set({ odp: Date.now() + 15000, mode: 'jazz', bg: 'zatisi' }); hlaska('Na televizi za chvíli začne odpočet od patnácti.'); };
$('#vypravi').onclick = () => set({ vypravi: !get().vypravi });
/* Scénky u krbu */
const SCENKY = VSECHNY.map(([n, l]) => [n, l.filter(x => HOTOVE.has(x[0]))]).filter(x => x[1].length);
$('#scenky').insertAdjacentHTML('beforeend', SCENKY.map(([n, l]) => `<h3>${n}</h3><div class="filtry">${l.map(([k, t]) => `<button data-trik="${k}">${t}</button>`).join('')}</div>`).join('') + '<div class="rada"><button class="hl" data-trik="">Překvap mě</button></div>');
let trikT; $('#scenky').onclick = e => {
  const b = e.target.closest('[data-trik]'); if (!b) return; const vse = SCENKY.flatMap(x => x[1]).map(x => x[0]).filter(k => k !== 'nalev' && k !== get().trik.split(':')[0]), k = b.dataset.trik || vse[Math.random() * vse.length | 0];
  set({ trik: `${k}:${Date.now()}`, mode: 'jazz', bg: 'zatisi' }); if (!$('#tv-stav').classList.contains('je')) hlaska('Scéna na televizi neběží, nejdřív ji otevři a klikni na „Začít večer“.');
  document.querySelectorAll('#scenky [data-trik]').forEach(q => q.setAttribute('aria-pressed', q === b)); clearTimeout(trikT); trikT = setTimeout(() => b.setAttribute('aria-pressed', false), 4000);
};
function obnov(s) {
  document.querySelectorAll('[name=m]').forEach(r => { r.checked = r.value === String(s.music); }); if (document.activeElement !== $('#own')) $('#own').value = $('#own').value || s.own;
  for (const k of ['obd', 'poc']) $('#' + k).value = s[k]; $('#vypravi').setAttribute('aria-pressed', s.vypravi);
  for (const k of ['vol', 'fire', 'zvuk', 'hlas']) { $('#' + k).value = s[k]; $('#' + k).nextElementSibling.textContent = s[k]; }
  $('#qr').textContent = s.qr ? 'Schovat QR kód' : 'QR kód na TV'; $('#mapa').setAttribute('aria-pressed', s.mapa); $('#play').textContent = s.play ? 'Ztišit hudbu' : 'Pustit hudbu'; document.querySelectorAll('[data-bg]').forEach(b => b.setAttribute('aria-pressed', b.dataset.bg === s.bg));
}
/* Přání hostů z lístku na iPadu */
let znama = null; function prani(s) {
  const p = (s.prani || []).filter(x => W[x.id] && Date.now() - x.t < 12 * 3600e3), E = $('#prani'); E.hidden = !p.length;
  E.innerHTML = `<h2>Hosté by chtěli ochutnat</h2><ul class="vecer">${p.map(x => `<li><b>${esc(W[x.id].name)}</b><button class="hl" data-pust="${x.id}">Pustit na TV</button><button data-hotovo="${x.id}">Vyřízeno</button></li>`).join('')}</ul>`;
  const nove = p.filter(x => znama && !znama.has(x.id)); if (nove.length) hlaska(`Hosté by chtěli ochutnat ${W[nove[0].id].name}.`); znama = new Set(p.map(x => x.id));
}
$('#prani').onclick = e => { const b = e.target.closest('button'); if (!b) return; const id = b.dataset.pust || b.dataset.hotovo, bez = { prani: (get().prani || []).filter(x => x.id !== id) }; b.dataset.pust ? degustace(id, bez) : set(bez); };
let klic, klicP; naStav(s => { const kp = JSON.stringify(s.prani || []); if (kp !== klicP) { klicP = kp; prani(s); } ted(s); dalsiTahak(W[s.id]); obnov(s); const k = s.id + s.mode; if (k !== klic) { klic = k; seznam(); } }); stavTv(); pripoj(); nacti();
