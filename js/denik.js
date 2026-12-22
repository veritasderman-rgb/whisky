// Deník degustací. Bez připojení se zápis uloží v zařízení a odešle, jakmile to půjde.
const Q = 'whisky-denik-fronta', Z = 'whisky-denik', cti = k => { try { return JSON.parse(localStorage.getItem(k)) || []; } catch { return []; } }, pis = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), posl = [];
let zapisy = cti(Z), muze = true, odesilam = false;
const vse = () => { const f = cti(Q), m = new Map(zapisy.map(z => [z.id, z])); f.forEach(z => m.set(z.id, { ...z, ceka: true })); return [...m.values()].sort((a, b) => b.datum.localeCompare(a.datum)); };
const hlas = () => posl.forEach(f => f(vse(), muze));
export const naDenik = f => { posl.push(f); f(vse(), muze); };
export const zapisyK = id => vse().filter(z => z.whisky === id);
export const prumer = l => { const z = l.filter(x => x.znamka); return z.length ? z.reduce((a, x) => a + x.znamka, 0) / z.length : null; };
export const cislo = n => n === null ? '' : String(Math.round(n * 10) / 10).replace('.', ',');
export const den = d => { const [r, m, x] = d.split('-'); return `${+x}. ${+m}. ${r}`; };
export async function nacti() { await odesli(); try { const r = await fetch('/api/denik', { cache: 'no-store' }); if (!r.ok) return hlas(); const o = await r.json(); muze = o.zapisy !== null; if (muze) { zapisy = o.zapisy; pis(Z, zapisy); } hlas(); } catch { hlas(); } }
async function odesli() { if (odesilam) return; odesilam = true; try { for (const z of cti(Q)) { const r = await fetch('/api/denik', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(z) }); if (!r.ok && r.status !== 400) break; pis(Q, cti(Q).filter(x => x.id !== z.id || JSON.stringify(x) !== JSON.stringify(z))); if (r.ok) zapisy = [...zapisy.filter(x => x.id !== z.id), z]; } } catch {} odesilam = false; }
async function uloz(z) { pis(Q, [...cti(Q).filter(x => x.id !== z.id), z]); hlas(); await odesli(); if (muze) pis(Z, zapisy); hlas(); return !cti(Q).some(x => x.id === z.id); }
export async function smaz(id) { if (cti(Q).some(x => x.id === id) && !zapisy.some(x => x.id === id)) { pis(Q, cti(Q).filter(x => x.id !== id)); hlas(); return true; } try { const r = await fetch('/api/denik?id=' + id, { method: 'DELETE' }); if (!r.ok) return false; } catch { return false; } pis(Q, cti(Q).filter(x => x.id !== id)); zapisy = zapisy.filter(x => x.id !== id); pis(Z, zapisy); hlas(); return true; }
addEventListener('online', () => nacti());

const dnes = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const uuid = () => crypto.randomUUID ? crypto.randomUUID() : ([1e7] + -1e3 + -4e3 + -8e3 + -1e11).replace(/[018]/g, c => (c ^ crypto.getRandomValues(new Uint8Array(1))[0] & 15 >> c / 4).toString(16));
const D = document.createElement('dialog'); D.className = 'zapis'; D.setAttribute('aria-labelledby', 'z-nazev'); document.body.append(D); D.addEventListener('click', e => { if (e.target === D) D.close(); });
// otevře zápis k whisky; se starým zápisem ho upraví
export function zapis(w, stary, sHistorii) {
  const h = sHistorii && !stary ? zapisyK(w.id) : [];
  D.innerHTML = `<form><h2 id="z-nazev">${esc(w.name)}</h2>${h.length ? `<div class="hist">${h.map(z => `<p><b>${z.znamka ? z.znamka + '/10' : 'bez známky'}</b> ${den(z.datum)}${z.s_kym ? ', ' + esc(z.s_kym) : ''}${z.poznamka ? `<br>${esc(z.poznamka)}` : ''}</p>`).join('')}</div>` : ''}
  <fieldset><legend>Známka</legend><div class="znamky">${Array.from({ length: 10 }, (_, i) => `<label><input type="radio" name="znamka" value="${i + 1}" ${stary?.znamka === i + 1 ? 'checked' : ''}><span>${i + 1}</span></label>`).join('')}</div></fieldset>
  <div class="dva"><label>Datum<input type="date" name="datum" required value="${stary?.datum || dnes()}"></label><label>S kým<input name="s_kym" maxlength="200" autocomplete="off" value="${esc(stary?.s_kym || '')}"></label></div>
  <label>Poznámka<textarea name="poznamka" rows="3" maxlength="2000" placeholder="Co v ní cítíš, k čemu seděla">${esc(stary?.poznamka || '')}</textarea></label>
  <div class="tl"><button class="hl">${stary ? 'Uložit změny' : 'Zapsat'}</button><button type="button" data-zavri>Zavřít</button><span role="status"></span></div></form>`;
  D.querySelector('[data-zavri]').onclick = () => D.close();
  D.querySelector('form').onsubmit = async e => { e.preventDefault(); const f = new FormData(e.target), st = D.querySelector('[role=status]'); st.textContent = 'Ukládám…';
    const ok = await uloz({ id: stary?.id || uuid(), whisky: w.id, datum: f.get('datum'), znamka: f.get('znamka') ? +f.get('znamka') : null, s_kym: f.get('s_kym').trim(), poznamka: f.get('poznamka').trim() });
    st.textContent = ok ? 'Zapsáno.' : 'Uloženo v zařízení, odešle se po připojení.'; setTimeout(() => D.close(), ok ? 500 : 1800); };
  D.showModal();
}
