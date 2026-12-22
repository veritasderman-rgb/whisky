import D from '../data/whisky.js';
import { nacti, naDenik, zapis, zapisyK, prumer, cislo as desetinne } from './denik.js';
import { tahak } from './tahak.js';
const $ = s => document.querySelector(s), W = Object.fromEntries(D.whisky.map(w => [w.id, w])), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;'), norm = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const cas = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
const karta = w => `<div class="misto" id="k-${w.id}"><article class="karta"><div class="in"><div class="reg">${esc(w.region)}</div><h2 class="name${w.name.length > 22 ? " dl" : ""}">${esc(w.name)}</h2><div class="origin">${esc(w.origin)}</div><div class="spec">${esc(w.spec)}</div><div class="profile">${esc(w.profile)}</div><div class="delic"></div>
<div class="notes"><b>Vůně</b><span>${esc(w.nose)}</span><b>Chuť</b><span>${esc(w.palate)}</span><b>Dozvuk</b><span>${esc(w.finish)}</span></div><div class="delic"></div>
<div class="sec" style="margin-top:0"><h3>Odkud ta chuť</h3><p>${esc(w.why)}</p></div><div class="sec"><h3>Historie</h3><p>${esc(w.history)}</p></div><div class="sec"><h3>Perlička</h3><p>${esc(w.trivia)}</p></div>
<div class="pata">${w.video ? `<button class="vb" data-v="${w.id}"><span>${w.video.exact ? 'Video od Alkohol.cz' : 'Příbuzné video od Alkohol.cz'}, ${cas(w.video.sec)}<small>${esc(w.video.title)}</small></span></button>` : ''}<button class="db" data-t="${w.id}">Tahák</button><button class="db" data-d="${w.id}">Zapsat</button></div></div></article></div>`;
const let_ = f => `<div class="misto" id="k-${f.id}"><article class="karta"><div class="in"><div class="reg">${esc(f.reg)}</div><h2 class="name">${esc(f.name)}</h2><div class="profile">${esc(f.sub)}</div><p class="intro">${esc(f.intro)}</p><div class="delic"></div>${f.steps.map((s, i) => `<button class="st" data-jdi="${s.id}"><i>${i + 1}</i><b>${esc(W[s.id].name)}</b><span>${esc(s.text)}</span></button>`).join('')}</div></article></div>`;
const poradi = [...D.flights.map(f => f.id), ...D.whisky.map(w => w.id)];
$('#pas').innerHTML = D.flights.map(let_).join('') + D.whisky.map(karta).join('');
const pas = $('#pas'); let naSirku = 1, kde = 0;
function rozmer() {
  const w = innerWidth, h = pas.clientHeight; naSirku = w / h > 1.22 ? 2 : 1; const mw = w / naSirku;
  document.documentElement.style.setProperty('--mw', mw + 'px'); document.documentElement.style.setProperty('--z', Math.min((mw - 22) / 561, (h - 20) / 770).toFixed(4));
  document.querySelectorAll('.misto').forEach((m, i) => m.classList.toggle('volne', naSirku === 2 && i % 2 === 1)); pas.scrollLeft = Math.floor(kde / naSirku) * naSirku * mw;
}
const krok = () => innerWidth / naSirku;
function cislo() { kde = Math.round(pas.scrollLeft / krok()); const n = kde - D.flights.length; $('#kde').textContent = n < 0 ? 'Ochutnávky' : `${n + 1} z ${D.whisky.length}`; }
let c; pas.addEventListener('scroll', () => { clearTimeout(c); c = setTimeout(cislo, 80); }, { passive: true });
function jdi(id, plynule) { const i = poradi.indexOf(id); if (i < 0) return; pas.scrollTo({ left: Math.floor(i / naSirku) * naSirku * krok(), behavior: plynule ? 'smooth' : 'instant' }); kde = i; }
addEventListener('resize', rozmer); addEventListener('orientationchange', () => setTimeout(rozmer, 250));
addEventListener('keydown', e => { if (document.querySelector('dialog[open]')) return; if (e.key === 'ArrowRight') pas.scrollBy({ left: innerWidth, behavior: 'smooth' }); if (e.key === 'ArrowLeft') pas.scrollBy({ left: -innerWidth, behavior: 'smooth' }); });
pas.onclick = e => { const v = e.target.closest('[data-v]'), j = e.target.closest('[data-jdi]'); const zd = e.target.closest('[data-d]'); const zt = e.target.closest('[data-t]'); if (zt) return tahak(W[zt.dataset.t]); if (zd) return zapis(W[zd.dataset.d], null, true); if (j) jdi(j.dataset.jdi); if (v) { if (!navigator.onLine) { $('#v-ram').textContent = ''; $('#v-nazev').textContent = 'Video potřebuje internet, karty fungují i bez něj.'; return $('#video').showModal(); } const w = W[v.dataset.v]; $('#v-nazev').textContent = w.video.title; $('#v-ram').innerHTML = `<iframe src="https://www.youtube.com/embed/${w.video.yt}?autoplay=1&playsinline=1&rel=0" title="${esc(w.video.title)}" allow="autoplay; encrypted-media; fullscreen; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`; $('#video').showModal(); } };
$('#v-zavri').onclick = () => $('#video').close(); $('#video').addEventListener('close', () => { $('#v-ram').innerHTML = ''; });
/* rejstřík */
let x = null;
function vysledky() {
  const q = norm($('#q').value.trim()), v = D.whisky.filter(w => (!x || (x === 'kour' ? w.smoke : !w.smoke)) && (!q || norm([w.name, w.origin, w.region, w.profile, w.nose, w.palate].join(' ')).includes(q))); let g = '';
  $('#vysledky').innerHTML = v.map(w => (w.group !== g ? `<h2>${g = w.group}</h2>` : '') + `<button data-jdi="${w.id}"><span>${esc(w.name)}</span><small>${esc(w.abv)}</small></button>`).join('') || '<p>Nic neodpovídá. Zkus kratší hledání.</p>';
}
$('#b-rej').onclick = () => { vysledky(); $('#rejstrik').showModal(); $('#rejstrik').scrollTop = 0; document.activeElement?.blur(); };
$('#b-och').onclick = () => jdi(D.flights[0].id);
$('#q').oninput = vysledky; $('#rejstrik').onclick = e => { const f = e.target.closest('[data-x]'), j = e.target.closest('[data-jdi]'); if (e.target === $('#rejstrik')) $('#rejstrik').close(); if (f) { x = x === f.dataset.x ? null : f.dataset.x; document.querySelectorAll('#rejstrik [data-x]').forEach(b => b.setAttribute('aria-pressed', b.dataset.x === x)); vysledky(); } if (j) { $('#rejstrik').close(); jdi(j.dataset.jdi); } };
naDenik(() => document.querySelectorAll('[data-d]').forEach(b => { const l = zapisyK(b.dataset.d), p = prumer(l); b.textContent = !l.length ? 'Zapsat' : p === null ? `Deník, ${l.length}×` : `${desetinne(p)}/10, ${l.length}×`; })); nacti();
rozmer(); jdi(location.hash.slice(1) || D.whisky[0].id); cislo();
if ('serviceWorker' in navigator && location.protocol !== 'file:') navigator.serviceWorker.register('sw.js').catch(() => {});
