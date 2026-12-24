import { hesloSedi, cookie, otisk } from '../lib/auth.js'; import { sql } from '../lib/db.js';
const jdi = (kam, c) => new Response(null, { status: 303, headers: { location: kam, 'cache-control': 'no-store', ...(c ? { 'set-cookie': c } : {}) } });
export async function POST(request) {
  const f = new URLSearchParams(await request.text()), kam = /^\/[\w-]+\.html$/.test(f.get('kam') || '') ? f.get('kam') : '/';
  const zpet = ch => jdi(`/prihlaseni.html?chyba=${ch}${kam === '/' ? '' : '&kam=' + encodeURIComponent(kam)}`);
  const ip = await otisk('ip|' + (request.headers.get('x-real-ip') || (request.headers.get('x-forwarded-for') || '').split(',')[0]));
  // pokus se zapíše ještě před kontrolou, aby limit platil i pro souběžné požadavky; po vyčerpání limitu se už nic nepřidává
  await sql`INSERT INTO pokusy (ip) SELECT ${ip}::text WHERE (SELECT count(*) FROM pokusy WHERE ip = ${ip} AND cas > now() - interval '15 minutes') <= 10`;
  const [{ n }] = await sql`SELECT count(*)::int AS n FROM pokusy WHERE ip = ${ip} AND cas > now() - interval '15 minutes'`;
  if (n > 10) return zpet('moc');
  if (!(await hesloSedi(f.get('heslo') || ''))) return zpet('heslo');
  await sql`DELETE FROM pokusy WHERE ip = ${ip} OR cas < now() - interval '1 day'`;
  return jdi(kam, await cookie('pan', 180 * 86400));
}
