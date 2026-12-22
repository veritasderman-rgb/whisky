import { kdo, json } from '../lib/auth.js'; import { sql } from '../lib/db.js';
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/, DEN = /^\d{4}-\d\d-\d\d$/;
export async function GET(request) {
  const role = await kdo(request); if (!role) return json({ chyba: 'neprihlaseno' }, 401); if (role !== 'pan') return json({ zapisy: null });
  return json({ zapisy: await sql`SELECT id, whisky, to_char(datum, 'YYYY-MM-DD') AS datum, znamka, s_kym, poznamka FROM denik ORDER BY datum DESC, vytvoreno DESC` });
}
export async function POST(request) {
  const role = await kdo(request); if (!role) return json({ chyba: 'neprihlaseno' }, 401);
  const t = await request.text(); if (t.length > 6000) return json({ chyba: 'moc' }, 413);
  let z; try { z = JSON.parse(t); } catch { return json({ chyba: 'json' }, 400); }
  const zn = z.znamka == null || z.znamka === '' ? null : Number(z.znamka);
  if (!UUID.test(z.id) || !/^[a-z0-9-]{1,80}$/.test(z.whisky) || !DEN.test(z.datum) || Number.isNaN(Date.parse(z.datum)) || (zn !== null && !(Number.isInteger(zn) && zn >= 1 && zn <= 10))) return json({ chyba: 'neplatny zapis' }, 400);
  const s = String(z.s_kym || '').slice(0, 200), p = String(z.poznamka || '').slice(0, 2000);
  if (role === 'pan') await sql`INSERT INTO denik (id, whisky, datum, znamka, s_kym, poznamka) VALUES (${z.id}, ${z.whisky}, ${z.datum}, ${zn}, ${s}, ${p}) ON CONFLICT (id) DO UPDATE SET datum = excluded.datum, znamka = excluded.znamka, s_kym = excluded.s_kym, poznamka = excluded.poznamka`;
  else await sql`INSERT INTO denik (id, whisky, datum, znamka, s_kym, poznamka) VALUES (${z.id}, ${z.whisky}, ${z.datum}, ${zn}, ${s}, ${p}) ON CONFLICT (id) DO NOTHING`;
  return json({ ok: true });
}
export async function DELETE(request) {
  if (await kdo(request) !== 'pan') return json({ chyba: 'neprihlaseno' }, 401);
  const id = new URL(request.url).searchParams.get('id') || ''; if (!UUID.test(id)) return json({ chyba: 'id' }, 400);
  await sql`DELETE FROM denik WHERE id = ${id}`; return json({ ok: true });
}
