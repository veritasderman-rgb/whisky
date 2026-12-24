// Přání hostů z lístku „tuhle chci ochutnat“: přidá nebo zruší jedno přání, takže si je dvě zařízení nepřepíšou.
import { json } from '../lib/auth.js'; import { sql } from '../lib/db.js'; import D from '../data/whisky.js';
const ZNAME = new Set(D.whisky.map(w => w.id)), MAX = 12;
const platna = l => (Array.isArray(l) ? l : []).filter(x => ZNAME.has(x?.id) && Date.now() - x.t < 12 * 3600e3);
export async function GET() { const [r] = await sql`SELECT stav->'prani' AS p FROM stav WHERE id = 1`; return json({ prani: platna(r?.p) }); }
export async function POST(request) {
  if (request.headers.get('sec-fetch-site') === 'cross-site') return json({ chyba: 'odjinud' }, 403);
  const t = await request.text(); if (t.length > 200) return json({ chyba: 'moc' }, 413);
  let b; try { b = JSON.parse(t); } catch { return json({ chyba: 'json' }, 400); }
  if (!ZNAME.has(b?.id) || typeof b.chci !== 'boolean') return json({ chyba: 'neplatne' }, 400);
  for (let i = 0; i < 4; i++) { // když mezitím stav změní někdo jiný, zkusí se to znovu
    const [r] = await sql`SELECT v, stav->'prani' AS p FROM stav WHERE id = 1`, p = platna(r.p), je = p.some(x => x.id === b.id);
    if (je === b.chci) return json({ prani: p }); if (b.chci && p.length >= MAX) return json({ chyba: 'plno', prani: p }, 409);
    const n = b.chci ? [...p, { id: b.id, t: Date.now() }] : p.filter(x => x.id !== b.id);
    const z = await sql`UPDATE stav SET stav = stav || ${JSON.stringify({ prani: n })}::jsonb, v = v + 1 WHERE id = 1 AND v = ${r.v} RETURNING v`; if (z.length) return json({ prani: n });
  }
  return json({ chyba: 'zkus znovu' }, 503);
}
