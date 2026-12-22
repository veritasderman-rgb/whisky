import { kdo, otisk, cookie, nastaveno } from '../lib/auth.js'; import { sql } from '../lib/db.js';
export async function GET(request) {
  const k = new URL(request.url).searchParams.get('k') || '', h = { location: '/', 'cache-control': 'no-store', 'referrer-policy': 'no-referrer' };
  if (await kdo(request) === 'pan') return new Response(null, { status: 303, headers: h });
  const r = nastaveno() && /^[0-9a-f]{36}$/.test(k) ? await sql`SELECT 1 FROM parovani WHERE otisk = ${await otisk(k)} AND plati_do > now()` : [];
  if (!r.length) return new Response(null, { status: 303, headers: { ...h, location: '/prihlaseni.html?chyba=qr' } });
  return new Response(null, { status: 303, headers: { ...h, 'set-cookie': await cookie('vecer', 86400) } });
}
