// Portál je veřejný. Heslo chrání jen deník: číst, upravovat a mazat zápisy smí jen "pan".
// Podepsaná cookie, klíčem je HESLO, takže změna hesla odhlásí všechna zařízení.
// role: "pan" = přihlášen heslem, "host" = všichni ostatní (ovládání, katalog, zápis do deníku)
const enc = new TextEncoder(), b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export const nastaveno = () => (process.env.HESLO || '').length >= 10;
const klic = () => crypto.subtle.importKey('raw', enc.encode('whisky|' + process.env.HESLO), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
const podpis = async t => b64(await crypto.subtle.sign('HMAC', await klic(), enc.encode(t)));
const stejne = (a, b) => { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; };
export const otisk = async t => b64(await crypto.subtle.digest('SHA-256', enc.encode(t)));
export async function hesloSedi(h) { return nastaveno() && stejne(await podpis('heslo|' + h), await podpis('heslo|' + process.env.HESLO)); }
export async function cookie(role, sekund) { const t = `${role}.${Math.floor(Date.now() / 1000) + sekund}`; return `whisky=${t}.${await podpis(t)}; Path=/; Max-Age=${sekund}; HttpOnly; Secure; SameSite=Lax`; }
export async function kdo(request) {
  if (!nastaveno()) return 'host';
  const c = (request.headers.get('cookie') || '').match(/(?:^|;\s*)whisky=([^;]+)/); if (!c) return 'host';
  const [role, exp, sig] = c[1].split('.'); if (!sig || role !== 'pan' || +exp < Date.now() / 1000) return 'host';
  return stejne(sig, await podpis(`${role}.${exp}`)) ? role : 'host';
}
export const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
