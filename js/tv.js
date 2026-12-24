import D from '../data/whisky.js';
import { VERZE, get, set, naStav, posliTv, pripoj, hlasTv, KROKY, dalsi, zpet, cas, ytId } from './stav.js';
import { Mapa } from './mapa.js';
import MISTA, { ODKUD } from './mista.js';
import { vecer, souhrn, sklonuj, ZEME } from './souhrn.js';
import { cislo } from './denik.js';
import qrcode from '../vendor/qrcode.mjs';
import { spustBar, ohen } from './bar.js';
import { povol, jeden } from './zvuky.js';
import { kWhisky } from './scenky.js';
import T from '../data/tahaky.js';
const $ = s => document.querySelector(s), W = Object.fromEntries(D.whisky.map(w => [w.id, w]));
const esc = s => s.replace(/ · /g, '\u00a0· ').replace(/&/g, '&amp;').replace(/</g, '&lt;');
let zahajeno = false, stage = null, minule = {}, hud = null, hudReady = false, vid = null, hlasit = 0;
window.__chyba = null;
let zprava = {}, posl = '', poslCas = 0;

/* ---------- YouTube ---------- */
const api = new Promise(ok => { window.onYouTubeIframeAPIReady = ok; });
function nactiYT() { const s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; s.onerror = () => hlaska('YouTube se nenačetl. Zkontroluj připojení.'); document.head.append(s); }
const zdroj = s => s.music === 'own' ? ytId(s.own) : { v: D.music[s.music]?.yt || D.music[0].yt };
let pokusy = 0;
async function hudba(s) {
  await api; const z = zdroj(s) || { v: D.music[0].yt }; const klic = JSON.stringify(z);
  if (hud && hud.klic === klic) return hlasitost(s);
  if (hud) hud.p.destroy(); $('#hudba').innerHTML = '<div id="hudba-yt"></div>'; hudReady = false;
  const h = { klic }; hud = h;
  h.p = new YT.Player('hudba-yt', { width: '100%', height: '100%', videoId: z.v, playerVars: { autoplay: 1, controls: 0, rel: 0, playsinline: 1, iv_load_policy: 3, disablekb: 1, origin: location.origin, ...(z.list ? { listType: 'playlist', list: z.list } : { loop: 1, playlist: z.v }) },
    events: {
      onReady: () => { if (hud !== h) return; hudReady = true; h.p.setVolume(0); hlasit = 0; hlasitost(get()); },
      onStateChange: e => { if (e.data === 1) pokusy = 0; hlasStav(); },
      onError: () => { if (hud !== h) return; if (pokusy++ >= D.music.length) return hlaska('Hudba z YouTube teď nejde přehrát.'); const n = get().music === 'own' ? 0 : (get().music + 1) % D.music.length; hlaska('Tahle hudba nejde přehrát, pouštím další.'); set({ music: n }); },
    } });
}
let fade;
function hlasitost(s) {
  if (!hudReady) return; const p = hud.p, video = s.mode === 'video', cil = video || !s.play ? 0 : s.vol * (s.mode === 'jazz' ? 1 : .6) * (mluvi ? .3 : 1);
  if (cil > 0 && p.getPlayerState?.() !== 1) p.playVideo();
  clearInterval(fade); fade = setInterval(() => { hlasit += Math.sign(cil - hlasit) * Math.min(2.5, Math.abs(cil - hlasit)); p.setVolume(Math.round(hlasit)); if (Math.abs(cil - hlasit) < .5) { clearInterval(fade); if (!cil) p.pauseVideo(); } }, 50);
}
// Hostitel: historka k lahvi nahlas. Hudba se pod hlasem ztlumí.
let mluvi = null, mluvil = {};
function ticho() { if (!mluvi) return; const a = mluvi; mluvi = null; const k = setInterval(() => { a.volume = Math.max(0, a.volume - .08); if (!a.volume) { clearInterval(k); a.pause(); } }, 40); hlasitost(get()); }
function vypravej(id, za = 0) {
  if (!zahajeno || !T[id]) return; ticho(); const a = mluvi = new Audio(`zatisi/hlas/${id}.m4a`); a.volume = get().hlas / 100; mluvil[id] = Date.now(); const konec = () => { if (mluvi === a) { mluvi = null; hlasitost(get()); } }; a.onended = konec; a.onerror = konec;
  hlasitost(get()); setTimeout(() => { if (mluvi === a) a.play().catch(konec); }, za);
}
async function prehrajVideo(w) {
  await api; if (get().mode !== 'video' || get().id !== w.id) return; $('#video').innerHTML = '<div id="video-yt"></div>';
  const v = vid = {}; v.p = new YT.Player('video-yt', { width: '100%', height: '100%', videoId: w.video.yt, playerVars: { autoplay: 1, rel: 0, playsinline: 1, origin: location.origin },
    events: { onReady: e => { e.target.setVolume(100); e.target.playVideo(); }, onStateChange: e => { if (vid === v && e.data === 0) set({ mode: 'dram' }); }, onError: () => { if (vid !== v) return; hlaska('Video od Alkohol.cz teď nejde přehrát.'); set({ mode: 'dram' }); } } });
}
function zavriVideo() { if (vid) { try { vid.p.destroy(); } catch {} vid = null; setTimeout(() => { if (!vid) $('#video').innerHTML = ''; }, 700); } }

/* ---------- Obraz ---------- */
function hlaska(t) { const h = $('#hlaska'); h.textContent = t; h.classList.add('je'); clearTimeout(h.t); h.t = setTimeout(() => h.classList.remove('je'), 6000); posliTv({ co: 'hlaska', text: t }); zprava = { hlaska: t, hlaskaCas: Date.now() }; hlasSit(); }
function panel(s, w, f) {
  const k = s.step, P = $('.panel');
  const velky = (l, t) => `<div class="stitek">${l}</div><p class="velky">${esc(t)}</p>`, text = (l, t) => `<div class="stitek">${l}</div><p class="text">${esc(t)}</p>`;
  const u = `<div class="udaje">${esc(w.spec)}</div>`;
  P.innerHTML = k === 0 ? (f ? `<p class="text">${esc(f.steps[s.pos].text)}</p>${u}` : `<p class="velky">${esc(w.profile)}</p>${u}`)
    : k === 1 ? velky('Vůně', w.nose) : k === 2 ? velky('Chuť', w.palate) : k === 3 ? velky('Dozvuk', w.finish)
    : k === 4 ? text('Odkud ta chuť', w.why) : k === 5 ? text('Historie', w.history) : text('Perlička', w.trivia);
}
async function ukazLahev(w, nalej) {
  try { if (!stage) { const { Jeviste } = await import('./foto.js'); stage = stage || new Jeviste($('#foto'), $('#lahev')); } if (letim || get().id !== w.id) return; await stage.ukaz(w, stage.w ? 1.6 : 1); if (nalej) stage.nalej(); if (get().mode === 'video') stage.stop(); else if (get().mode === 'dram') stage.start(); }
  catch (e) { window.__chyba = e; console.error(e); }
}
const mapa = new Mapa($('#mapa')); let letim = false, letC = 0, naposled = null, odkud = Object.assign([...ODKUD], { start: true });
function konecLetu() { if (!letim) return; letim = false; mapa.zrus(); document.body.classList.remove('mapa'); }
async function prelet(w, misto) {
  const stejne = !odkud.start && Math.hypot(odkud[0] - misto[0], odkud[1] - misto[1]) < .004, z = stejne ? Object.assign([...misto.slice(0, 2)], { start: true }) : odkud;
  const moje = ++letC; naposled = w.id; letim = true; odkud = [misto[0], misto[1]]; stage?.stop(); $('#mapa-popis').innerHTML = `<div class="kraj">${esc(w.region)}</div><h1>${esc(w.name)}</h1><p>${esc(w.foot)}</p>`; document.body.classList.add('mapa');
  // první přelet večera a cesta do jiného kraje mají čas, sousední palírny jen krátký skok
  const dal = z.start ? 9 : Math.hypot(z[0] - misto[0], (z[1] - misto[1]) * .55), delka = z.start && !stejne ? [5200, 2300] : dal < 2 || stejne ? [2300, 1000] : dal < 9 ? [3200, 1300] : [4600, 1700];
  await mapa.let(z, misto, ...delka); if (moje !== letC || !letim || get().id !== w.id) return;
  { konecLetu(); if (get().mode === 'dram') ukazLahev(w); }
}
/* Klid: po minutě bez ovládání text ustoupí a zůstane lahev se sklenkou */
let klidT, klidKlic = '';
const probud = () => { clearTimeout(klidT); document.body.classList.remove('klid'); if (stage) stage.klid = false; if (zahajeno && get().mode === 'dram') klidT = setTimeout(() => { if (get().mode !== 'dram') return; if (letim) return probud(); document.body.classList.add('klid'); if (stage) stage.klid = true; }, 60000); };
naStav(s => { const k = [s.mode, s.id, s.step, s.flight, s.pos, s.pour, s.let].join('|'); if (k !== klidKlic) { klidKlic = k; probud(); } });

/* Co se dnes pije: whisky se počítá po 45 vteřinách na obrazovce, nebo když se u ní jde dál */
let pijeT, pijeId = null;
function vypij(id) { const l = vecer(get()); if (!l.some(x => x.id === id)) set({ vypito: [...l, { id, t: Date.now() }].slice(-30) }); }
naStav(s => { if (!zahajeno) return; if (s.mode !== 'dram' && s.mode !== 'video') { clearTimeout(pijeT); pijeId = null; return; } if (s.id !== pijeId) { clearTimeout(pijeT); pijeId = s.id; pijeT = setTimeout(() => vypij(s.id), 45000); } if (s.step > 0 && s.id === pijeId) { clearTimeout(pijeT); setTimeout(() => vypij(s.id), 0); } });

/* Konec večera */
let zapisy = [], konecT, konecKlic = '';
async function nactiZapisy() { try { const r = await fetch('/api/denik', { cache: 'no-store' }); if (r.ok) zapisy = (await r.json()).zapisy || []; } catch {} if (get().mode === 'konec') konecVecera(get()); }
async function konecVecera(s) {
  const { radky, viteze } = souhrn(s, zapisy), zeme = new Set(radky.map(r => ZEME(r.w))).size, k = JSON.stringify([radky.map(r => [r.w.id, r.p, r.n])]); if (k === konecKlic) return; konecKlic = k;
  const v = viteze[0]?.w || radky.at(-1)?.w, E = $('#konec');
  E.innerHTML = !radky.length ? '<h1>Dnešní večer</h1><p class="zav">Zatím tu nic není. Pusť první degustaci.</p>' : `<div class="kraj">Dnešní večer</div><h1>${viteze.length > 1 ? 'Dělené první místo' : viteze.length ? esc(v.name) : 'Na zdraví'}</h1>
    <div class="pod">${viteze.length > 1 ? viteze.map(r => esc(r.w.name)).join(' a ') + `, ${cislo(viteze[0].p)} z 10` : viteze.length ? `Vítěz večera, ${cislo(viteze[0].p)} z 10` : 'Známky ještě nikdo nezapsal'}</div>
    <ol class="${radky.length > 6 ? 'hodne' : ''}">${radky.slice(0, 12).map(r => `<li><span>${esc(r.w.name)}</span><b>${r.p === null ? '' : cislo(r.p)}</b></li>`).join('')}</ol>
    <p class="zav">${sklonuj(radky.length, 'whisky', 'whisky', 'whisky')} · ${sklonuj(zeme, 'země', 'země', 'zemí')}${radky.length > 12 ? ` · a dalších ${radky.length - 12}` : ''}</p>`;
  if (!zahajeno || !v) return; try { if (!stage) { const { Jeviste } = await import('./foto.js'); stage = stage || new Jeviste($('#foto'), $('#lahev')); } if (get().mode !== 'konec') return; await stage.ukaz(v, 1.3); stage.start(); } catch (e) { console.error(e); }
}
/* Odpočet do půlnoci: na Silvestra sám od 23.50, z ovladače zkouška na 15 vteřin */
let odpKonec = 0, odpT, odpPosl = -1; const novyRok = d => +new Date(d.getFullYear() + 1, 0, 1);
function odpocet() {
  clearTimeout(odpT); const s = get(), d = new Date(), E = $('#odpocet'), sil = d.getMonth() === 11 && d.getDate() === 31, cil = s.odp && Date.now() - s.odp < 20000 ? s.odp : sil ? novyRok(d) : 0; odpT = setTimeout(odpocet, 200); if (!zahajeno) return;
  if (cil && cil - d > 0 && cil - d < 600e3) { odpKonec = cil; const z = Math.ceil((cil - d) / 1000); if (z !== odpPosl) { odpPosl = z; E.innerHTML = `<b>${z > 59 ? cas(z) : z}</b>`; E.className = z <= 10 ? 'je velke' : 'je'; if (z <= 10) jeden('tik', 0, .9, s.zvuk); if (z === 12 && s.mode !== 'jazz') set({ mode: 'jazz', bg: 'zatisi' }); if (z === 12 && s.bg !== 'zatisi') set({ bg: 'zatisi' }); } return; }
  if (odpKonec && d - odpKonec >= 0 && d - odpKonec < 5000) { const rok = new Date(odpKonec + 60e3).getMonth() === 0 && new Date(odpKonec + 60e3).getDate() === 1 ? new Date(odpKonec + 60e3).getFullYear() : new Date().getFullYear() + 1; odpKonec = 0; odpPosl = -1; E.innerHTML = `<i>Šťastný nový rok</i><b>${rok}</b>`; E.className = 'je rok'; jeden('pulnoc', 0, 1, s.zvuk); if (zat?.okno) { zat.okno.slavi = (zat.t || 0) + (sil || d.getMonth() === 0 ? 900 : 45); zat.okno.dalsiR = 0; zat.okno.vynuceno = Date.now() + 60e3; } setTimeout(() => { E.className = ''; }, 14000); }
}
odpocet();
/* Zátiší podle domácího baru: běží, jen když je vidět */
let bylo = new Set(), trik = null, zat = null, zatT, zatNe = false;
async function pozadi(je) {
  clearTimeout(zatT); const c = $('#zatisi'); c.dataset.je = je ? 1 : ''; if (!je) { c.style.opacity = 0; zatT = setTimeout(() => zat?.stop(), 1700); return; }
  try { if (!zat && !zatNe) { const { Zatisi } = await import('./zatisi.js'); zat ??= new Zatisi(c); zat.hlasitost = () => get().zvuk; zat.naScenku = () => { $('#perla').classList.remove('je'); }; } if (!zat) throw 0; await zat.pripraveno; volby(get()); if (c.dataset.je) { zat.start(); c.style.opacity = 1; if (trik) { zat.spust(trik); trik = null; } } } catch (e) { zatNe = true; if (e) console.error(e); $('#bar').style.opacity = 1; }
}
const volby = s => { if (zat?.okno) zat.okno.volba = { obd: s.odp && Date.now() - s.odp < 60e3 ? 'silvestr' : s.obd, poc: s.poc }; };
setInterval(() => volby(get()), 5000);
// po návratu ke krbu přijde scénka podle poslední whisky, po konci večera anděl vítězi; každá jednou za večer
function podleWhisky(s, odkudM) {
  if (!vecer(s).length) bylo.clear(); let k = null, w = null;
  if (odkudM === 'konec') { w = souhrn(s, zapisy).viteze[0]?.w; if (w) k = [...kWhisky(w), 'andilek'].find(x => !bylo.has(x)); if (w && !bylo.has('andilek')) k = 'andilek'; }
  else if (odkudM === 'dram' || odkudM === 'video') { w = W[minule.id]; if (w && vecer(s).some(x => x.id === w.id)) k = kWhisky(w).find(x => !bylo.has(x)); }
  if (k) { bylo.add(k); setTimeout(() => { if (get().mode === 'jazz' && get().bg === 'zatisi' && !zat?.ud) zat?.spust(k); }, 9000); }
}
async function vykresli(s) {
  const w = W[s.id], f = D.flights.find(x => x.id === s.flight), m = w || s.mode === 'jazz' || s.mode === 'konec' ? s.mode : 'jazz';
  document.body.className = (letim ? 'mapa ' : '') + (m === 'jazz' ? '' : m === 'video' ? 'dram video' : m) + (document.body.classList.contains('mys') ? ' mys' : '') + (document.body.classList.contains('sqr') ? ' sqr' : '') + (m === 'dram' && document.body.classList.contains('klid') ? ' klid' : '');
  $('#hudba').style.opacity = s.bg === 'video' && !['dram', 'konec', 'uvod'].includes(m) ? 1 : 0; $('#bar').style.opacity = s.bg !== 'scena' && zahajeno ? 0 : 1;
  // scénka vyvolaná z ovladače (klíč:čas); staré povely po novém připojení se neberou
  if (zahajeno && minule.trik !== undefined && s.trik && s.trik !== minule.trik) { const [k, t] = s.trik.split(':'); if (Math.abs(Date.now() - t) < 180e3) trik = k; }
  pozadi(zahajeno && s.bg === 'zatisi' && m === 'jazz'); volby(s);
  if (zahajeno && m === 'jazz' && minule.m && minule.m !== 'jazz') podleWhisky(s, minule.m);
  // hostitel: povel z ovladače, nebo sám při Historii
  if (zahajeno && minule.rec !== undefined && s.rec && s.rec !== minule.rec) { const i = s.rec.lastIndexOf(':'), id = s.rec.slice(0, i); if (Math.abs(Date.now() - s.rec.slice(i + 1)) < 60e3) id === 'stop' ? ticho() : vypravej(id); }
  else if (zahajeno && minule.m && s.vypravi && m === 'dram' && s.step === 5 && minule.step !== 5 && !(Date.now() - mluvil[s.id] < 3 * 3600e3)) vypravej(s.id, 900);
  if (mluvi) { mluvi.volume = s.hlas / 100; if (m === 'video' || (m !== 'dram' && minule.m === 'dram') || (minule.m === 'dram' && minule.id !== s.id)) ticho(); }
  if (w && (m === 'dram' || m === 'video')) {
    if (minule.id !== s.id || minule.m === 'jazz' || minule.m === 'uvod' || minule.m === 'konec' || !minule.m) { $('.kraj').textContent = w.region; const h = $('.stred h1'); h.textContent = w.name; h.classList.toggle('dl', w.name.length > 22); $('.puvod').textContent = w.origin; }
    if (minule.id !== s.id || minule.step !== s.step || minule.flight !== s.flight || minule.pos !== s.pos) panel(s, w, f);
    $('#diamanty').innerHTML = KROKY.map((_, i) => `<i class="${i <= s.step ? 'je' : ''}"></i>`).join('');
    const n = $('#video-nabidka'); n.hidden = !w.video; if (w.video) n.lastElementChild.innerHTML = `${w.video.exact ? 'Video od Alkohol.cz' : 'Příbuzné video od Alkohol.cz'}<br><span>${esc(w.video.title)} · ${cas(w.video.sec)}</span>`;
    $('#let').innerHTML = f ? `<em>${esc(f.name)}</em> · ${s.pos + 1}. z ${f.steps.length}` : '';
    if (zahajeno) {
      const misto = MISTA[w.id], znovu = s.let !== minule.let && minule.id === s.id;
      if (m === 'dram' && misto && s.step === 0 && (znovu || (s.mapa && naposled !== s.id))) prelet(w, misto);
      else if (!letim || s.step !== 0 || m !== 'dram' || naposled !== s.id) { konecLetu(); ukazLahev(w, s.pour !== minule.pour && minule.id === s.id); }
    }
  } else { konecLetu(); if (stage) setTimeout(() => { if (!['dram', 'konec'].includes(get().mode)) stage.stop(); }, 1000); }
  if (m === 'konec') { if (minule.m !== 'konec') { konecKlic = ''; clearInterval(konecT); konecT = setInterval(nactiZapisy, 6000); nactiZapisy(); } konecVecera(s); } else { clearInterval(konecT); }
  if (m === 'uvod' && f && (minule.m !== 'uvod' || minule.flight !== s.flight)) $('#uvod').innerHTML = `<div class="kraj">${esc(f.reg)}</div><h1>${esc(f.name)}</h1><div class="pod">${esc(f.sub)}</div><p>${esc(f.intro)}</p><ol>${f.steps.map((x, i) => `<li><b>${i + 1}</b>${esc(W[x.id].name)}</li>`).join('')}</ol>`;
  if (zahajeno) { hudba(s); ohen(s.mode === 'video' ? 0 : s.fire); }
  if (m === 'video' && (minule.m !== 'video' || minule.id !== s.id)) { zavriVideo(); if (zahajeno && w.video) prehrajVideo(w); }
  if (m !== 'video') zavriVideo();
  minule = { ...s, m };
}
naStav(s => vykresli(s));

/* Perličky z tvé sbírky během jazzu */
let poradi = [];
function perla() {
  const s = get(), P = $('#perla'); if (!zahajeno || s.mode !== 'jazz' || zat?.ud) return P.classList.remove('je');
  if (!poradi.length) poradi = [...D.whisky].sort(() => Math.random() - .5);
  const w = poradi.pop(); P.querySelector('b').textContent = w.name; P.querySelector('p').textContent = w.trivia; P.classList.add('je'); setTimeout(() => P.classList.remove('je'), 40000);
}
setInterval(perla, 75000); naStav(s => { if (s.mode !== 'jazz') $('#perla').classList.remove('je'); });

/* Spojení s ovládáním */
const hraje = () => !!hudReady && hud.p.getPlayerState?.() === 1;
function hlasSit() { if (!zahajeno) return; const i = { ver: VERZE, zahajeno, hraje: hraje(), ...zprava }, k = JSON.stringify(i); if (k === posl && Date.now() - poslCas < 15000) return; posl = k; poslCas = Date.now(); hlasTv(i); }
const hlasStav = () => { posliTv({ co: 'zivot', ver: VERZE, zahajeno, hraje: hraje() }); hlasSit(); };
setInterval(hlasStav, 2000); hlasStav(); addEventListener('pagehide', () => posliTv({ co: 'konec' }));

const pomer = () => innerWidth / innerHeight, celaObr = () => { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen?.().catch(() => {}); };
const siroke = () => { $('#start .siroke').hidden = pomer() < 1.95; }; addEventListener('resize', siroke); siroke(); addEventListener('dblclick', () => { if (zahajeno) celaObr(); });
function zacni() { if (zahajeno) return; zahajeno = true; povol(); $('#start').classList.add('pryc'); if (!(pomer() < 1.95 && screen.width / screen.height > 2)) celaObr(); nactiYT(); minule = {}; pripoj({ tv: true }); vykresli(get()); probud(); setTimeout(perla, 9000); hlasStav(); qr(); }
$('#start').onclick = zacni;
addEventListener('keydown', e => {
  if (!zahajeno) { if (e.key === 'Enter' || e.key === ' ') zacni(); return; }
  const s = get(), w = W[s.id];
  if (['ArrowRight', ' ', 'PageDown'].includes(e.key)) dalsi(D.flights); else if (['ArrowLeft', 'PageUp'].includes(e.key)) zpet(D.flights);
  else if (e.key === 'v' && w?.video) set({ mode: s.mode === 'video' ? 'dram' : 'video' }); else if (e.key === 'k') set({ mode: 'konec' }); else if (e.key === 'f') celaObr(); else if (e.key === 'e') zat?.udalost(); else if (e.key === 'q') set({ qr: !s.qr }); else if (e.key === 'm' && s.mode === 'dram') set({ step: 0, let: Date.now() }); else if (e.key === 'j' || e.key === 'Escape') set({ mode: 'jazz', flight: null });
});
/* QR kód pro telefon a iPad */
// Kód se nikdy nenechá viset: po každém zapnutí (start scény, tlačítko, klávesa q) zmizí sám, a to
// podle hodin televize, takže nezáleží na tom, jestli se zápis stavu na server povede.
const QR_START = 45000, QR_RUCNE = 40000;
let qrDo = 0, qrMinule = null, qrT;
async function qr(poprve = true) {
  setTimeout(() => qr(false), 11 * 3600e3); // kód platí 12 hodin; obnova ho jen vymění, neukazuje
  try { const r = await fetch('/api/par', { method: 'POST' }); if (!r.ok) return; const { k } = await r.json(), q = qrcode(0, 'M'); q.addData(`${location.origin}/api/spojit?k=${k}`); q.make(); $('#qr div').innerHTML = q.createSvgTag({ scalable: true, margin: 2 }); $('#qr').dataset.je = 1; if (poprve && get().mode === 'jazz') qrDo = Date.now() + QR_START; ukazQr(get()); } catch {}
}
function ukazQr(s) {
  // zapnutí se pozná jen jako změna za běhu; stará hodnota „zapnuto“ z minula se nebere a uklidí se
  if (zahajeno) { if (s.qr && qrMinule === false) qrDo = Date.now() + QR_RUCNE; else if (!s.qr && qrMinule) qrDo = 0; else if (s.qr && qrMinule === null) setTimeout(() => { if (Date.now() >= qrDo && get().qr) set({ qr: false }); }, 3000); qrMinule = !!s.qr; }
  const zbyva = qrDo - Date.now(), je = !!$('#qr').dataset.je && zbyva > 0 && s.mode !== 'video' && s.mode !== 'konec';
  $('#qr').classList.toggle('je', je); document.body.classList.toggle('sqr', je && s.mode === 'dram');
  clearTimeout(qrT); if (zbyva > 0) qrT = setTimeout(() => { ukazQr(get()); if (get().qr) set({ qr: false }); }, zbyva + 50);
}
naStav(ukazQr);
let mt; addEventListener('mousemove', () => { if (document.body.classList.contains('klid')) probud(); document.body.classList.add('mys'); clearTimeout(mt); mt = setTimeout(() => document.body.classList.remove('mys'), 2500); });
spustBar($('#bar'));
