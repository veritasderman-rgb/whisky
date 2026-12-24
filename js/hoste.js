// Lístek pro hosty na iPad: co stojí na polici, výběr podle chuti a „tuhle chci ochutnat“, které se ukáže v ovládání.
import D from '../data/whisky.js';
import P from '../data/pribehy.js';
const $ = s => document.querySelector(s), W = Object.fromEntries(D.whisky.map(w => [w.id, w])), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const prof = r => w => r.test(w.profile.toLowerCase());
const CHUTE = [
  ['jemna', 'Něco jemného', w => w.smoke === 0 && prof(/jemn|lehk|hladk|krém|hedváb|svěž|vyvážen/)(w)],
  ['sladka', 'Sladká a medová', prof(/medov|vanilk|karamel|toffee|sladk/)],
  ['ovocna', 'Ovocná', w => prof(/ovoc|jable|citrus|hrušk|banán|pomeranč|tropick/)(w)],
  ['sherry', 'Sherry a koření', prof(/sherry|kořen|pepř|rum/)],
  ['orisek', 'Čokoláda a oříšky', w => prof(/čokol|oříš|ořech|kávov|marcip/)(w)],
  ['kour', 'S kouřem', w => w.smoke > 0], ['bez', 'Bez kouře', w => w.smoke === 0],
];
const KOUR = ['bez kouře', 'lehce kouřová', 'kouřová', 'hodně kouřová'];
let chut = null; 
/* každý host ruší jen to, co vybral na tomhle zařízení. */
let P0 = [], bezSite = false, plno = false, ceka = new Map(), posilam = false, moje; try { moje = new Set(JSON.parse(localStorage.getItem('hoste-moje')) || []); } catch { moje = new Set(); }
const prani = () => { const m = new Set(P0.map(x => x.id)); ceka.forEach((c, id) => c ? m.add(id) : m.delete(id)); return [...m].filter(id => W[id] && moje.has(id)).map(id => ({ id })); };
async function spoj(telo) { const o = await fetch('/api/prani', telo ? { method: 'POST', body: JSON.stringify(telo), headers: { 'content-type': 'application/json' } } : { cache: 'no-store' }); if (!o.ok && o.status !== 409) throw o.status; const d = await o.json(); P0 = d.prani; return o.ok; }
async function posli() {
  if (posilam) return; posilam = true;
  try { while (ceka.size) { const [id, chci] = ceka.entries().next().value; plno = !await spoj({ id, chci }); if (plno) moje.delete(id); if (ceka.get(id) === chci) ceka.delete(id); } bezSite = false; } catch { bezSite = true; }
  posilam = false; oznac();
}
function chci(id, ano) { ceka.set(id, ano); if (ano) moje.add(id); try { localStorage.setItem('hoste-moje', JSON.stringify([...moje])); } catch {} oznac(); posli(); }
async function obnov() { if (document.hidden) return; if (ceka.size) return posli(); try { await spoj(); bezSite = false; moje.forEach(id => { if (!P0.some(x => x.id === id)) moje.delete(id); }); } catch { bezSite = true; } oznac(); }
const lahvi = n => `${n} ${n === 1 ? 'lahev' : n > 1 && n < 5 ? 'lahve' : 'lahví'}`;

$('#chute').innerHTML = CHUTE.map(([k, t]) => `<button data-c="${k}" aria-pressed="false">${t}</button>`).join('') + '<button data-nahoda>Vyberte za mě</button>';
const vyber = () => { const f = CHUTE.find(x => x[0] === chut); return f ? D.whisky.filter(f[2]) : D.whisky; };
function police() {
  const v = vyber(), sk = [...new Set(v.map(w => w.group))];
  $('#kolik').textContent = chut ? `Tomu odpovídá ${lahvi(v.length)}. Ťukněte na lahev a dozvíte se víc.` : `Na polici je ${lahvi(v.length)}. Ťukněte na lahev, nebo si vyberte podle chuti.`;
  $('#police').innerHTML = sk.map(g => { const l = v.filter(w => w.group === g); return `<section><h2>${esc(g)}<small>${lahvi(l.length)}</small></h2><div class="rada">${l.map(w => `<button class="l" data-id="${w.id}"><img src="nahledy/${w.id}.webp" alt="" loading="lazy" width="294" height="600"><b>${esc(w.name)}</b><span>${esc(w.profile).replace(/ · /g, '\u00a0· ')}</span></button>`).join('')}</div></section>`; }).join('');
  oznac();
}
function oznac() {
  const p = prani(), s = new Set(p.map(x => x.id)); document.querySelectorAll('.l').forEach(b => { b.classList.toggle('chci', s.has(b.dataset.id)); b.setAttribute('aria-label', `${W[b.dataset.id].name}, ${W[b.dataset.id].profile}${s.has(b.dataset.id) ? ', vybráno' : ''}`); });
  $('#prani').hidden = !p.length && !plno; $('#p-zrus').hidden = !p.length; document.body.classList.toggle('vyber', !!p.length || plno);
  $('#p-text').textContent = plno ? 'Hostitel už má přání dost. Zkuste to za chvíli.' : !p.length ? '' : `${bezSite ? 'Není spojení, řekněte hostiteli' : 'Hostitel už ví, že chcete ochutnat'}: ${p.map(x => W[x.id].name).join(', ')}.`;
  const b = $('#l-chci'); if (b) { const je = s.has(b.dataset.id); b.setAttribute('aria-pressed', je); b.textContent = je ? 'Vybráno, zrušit' : 'Tuhle chci ochutnat'; }
}
/* podobné: stejná míra kouře a společná slova v profilu a chuti */
const slova = w => new Set((w.profile + ' ' + w.nose + ' ' + w.palate).toLowerCase().split(/[^a-zá-ž]+/).filter(x => x.length > 4).map(x => x.slice(0, 5)));
const podobne = w => { const a = slova(w); return D.whisky.filter(x => x !== w).map(x => [x, [...slova(x)].filter(s => a.has(s)).length - 2.2 * Math.abs(x.smoke - w.smoke)]).sort((p, q) => q[1] - p[1]).slice(0, 3).map(x => x[0]); };
/* příběh nahlas: stejná nahrávka, kterou vypráví hostitel na televizi */
let hlas = null; function ticho() { if (hlas) { hlas.pause(); hlas = null; } const b = $('#l-hlas'); if (b) { b.textContent = 'Poslechnout příběh'; b.setAttribute('aria-pressed', false); } }
function nahlas(id) {
  if (hlas) return ticho(); const a = hlas = new Audio(`zatisi/hlas/${id}.m4a`), b = $('#l-hlas'); b.textContent = 'Zastavit'; b.setAttribute('aria-pressed', true);
  a.onended = () => hlas === a && ticho(); a.play().catch(() => { if (hlas === a) { ticho(); $('#l-hlas').textContent = 'Nahrávka teď nejde pustit'; } });
}
function ukaz(id) {
  const w = W[id]; if (!w) return; ticho(); const [uvod, pribeh, historie, zajimavost] = P[id] || ['', w.trivia, w.history, ''], odst = (n, x) => x ? `<h3>${n}</h3><p class="d">${esc(x)}</p>` : '';
  $('#l-obsah').innerHTML = `<img src="nahledy/v-${id}.webp" alt=""><div class="t"><div class="kde">${esc(w.region)}, ${esc(w.abv)}</div><h2 id="l-nazev" tabindex="-1" autofocus>${esc(w.name)}</h2><div class="prof">${esc(w.profile)}</div>
<div class="kour">${[1, 2, 3].map(i => `<i class="${i <= w.smoke ? 'je' : ''}"></i>`).join('')}<span>${KOUR[w.smoke]}</span></div>
<div class="ak"><button class="hl" id="l-chci" data-id="${id}"></button><button data-zavri>Zpět na polici</button></div>
<dl><dt>Vůně</dt><dd>${esc(w.nose)}</dd><dt>Chuť</dt><dd>${esc(w.palate)}</dd><dt>Dozvuk</dt><dd>${esc(w.finish)}</dd></dl><div class="pr">${uvod ? `<p class="uvod">${esc(uvod)}</p>` : ''}<h3>Příběh</h3><p class="d">${esc(pribeh)}</p>${P[id] ? '<button id="l-hlas" aria-pressed="false">Poslechnout příběh</button>' : ''}${odst('Historie', historie)}${odst('Zajímavost', zajimavost)}${odst('Odkud ta chuť', w.why)}</div>
<div class="pod"><h3>Chutná podobně</h3>${podobne(w).map(x => `<button data-jdi="${x.id}"><span>${esc(x.name)}</span><small>${esc(x.profile)}</small></button>`).join('')}</div></div>`;
  oznac(); const d = $('#lahev'); if (!d.open) d.showModal(); d.scrollTop = 0;
  history[history.state?.lahev ? 'replaceState' : 'pushState']({ lahev: id }, '');
}
$('#police').onclick = e => { const b = e.target.closest('[data-id]'); if (b) ukaz(b.dataset.id); };
$('#lahev').onclick = e => {
  const d = $('#lahev'); if (e.target === d || e.target.closest('[data-zavri]')) return d.close(); const j = e.target.closest('[data-jdi]'); if (j) return ukaz(j.dataset.jdi);
  if (e.target.closest('#l-hlas')) return nahlas($('#l-chci').dataset.id); const b = e.target.closest('#l-chci'); if (!b) return; chci(b.dataset.id, !prani().some(x => x.id === b.dataset.id));
};
$('#lahev').addEventListener('close', () => { ticho(); posun(0); if (history.state?.lahev) history.back(); });
/* zpět na polici: tah prstem doprava kdekoli na kartě, nebo systémové gesto či tlačítko zpět */
history.scrollRestoration = 'manual'; if (history.state?.lahev) history.replaceState(null, '');
addEventListener('popstate', e => { const d = $('#lahev'); if (e.state?.lahev) ukaz(e.state.lahev); else if (d.open) d.close(); });
let tah = null; const posun = (x, plynule) => { const d = $('#lahev'); d.style.transition = plynule ? 'transform .22s ease-out' : 'none'; d.style.transform = x ? `translateX(${x}px)` : ''; d.style.setProperty('--zbyva', Math.max(0, 1 - x / innerWidth)); };
$('#lahev').addEventListener('touchstart', e => { tah = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY, t: e.timeStamp, dx: 0, smer: null } : (tah?.smer === 'x' && posun(0, true), null); }, { passive: true });
$('#lahev').addEventListener('touchmove', e => {
  if (!tah) return; const dx = e.touches[0].clientX - tah.x, dy = e.touches[0].clientY - tah.y;
  if (!tah.smer) { if (Math.hypot(dx, dy) < 9) return; tah.smer = dx > 0 && dx > Math.abs(dy) * 1.2 ? 'x' : 'y'; }
  if (tah.smer !== 'x') return; if (e.cancelable) e.preventDefault(); tah.dx = Math.max(0, dx); posun(tah.dx);
}, { passive: false });
const pust = e => {
  const z = tah; tah = null; if (z?.smer !== 'x') return; const d = $('#lahev'), svih = z.dx > 45 && z.dx / Math.max(1, e.timeStamp - z.t) > .45;
  if (e.type === 'touchcancel' || !(svih || z.dx > Math.min(160, innerWidth * .28))) return posun(0, true);
  posun(innerWidth, true); setTimeout(() => d.open && d.close(), 200);
};
$('#lahev').addEventListener('touchend', pust); $('#lahev').addEventListener('touchcancel', pust);
$('#chute').onclick = e => {
  const b = e.target.closest('button'); if (!b) return; if ('nahoda' in b.dataset) { const v = vyber(); return ukaz(v[Math.random() * v.length | 0].id); }
  chut = chut === b.dataset.c ? null : b.dataset.c; document.querySelectorAll('#chute [data-c]').forEach(q => q.setAttribute('aria-pressed', q.dataset.c === chut)); police();
};
$('#p-zrus').onclick = () => prani().forEach(x => chci(x.id, false));
/* iPad koluje: po třech minutách klidu se vrátí na začátek, výběr zůstává */
let klid; const znovu = () => { clearTimeout(klid); klid = setTimeout(() => { if (hlas) return znovu(); $('#lahev').close(); if (chut) { chut = null; document.querySelectorAll('#chute [data-c]').forEach(q => q.setAttribute('aria-pressed', false)); police(); } scrollTo(0, 0); }, 180e3); };
for (const u of ['pointerdown', 'keydown']) addEventListener(u, znovu); addEventListener('scroll', znovu, { passive: true }); znovu();
police(); obnov(); setInterval(obnov, 5000); addEventListener('visibilitychange', obnov);
if ('serviceWorker' in navigator && location.protocol !== 'file:') navigator.serviceWorker.register('sw-hoste.js', { scope: './hoste' }).catch(() => {});
