import { kdo, json } from '../lib/auth.js'; import { sql } from '../lib/db.js';
const text = n => x => x === null || (typeof x === 'string' && x.length <= n), cislo = (a, b) => x => Number.isFinite(x) && x >= a && x <= b, ano = x => typeof x === 'boolean';
const POLE = { mode: x => ['jazz', 'uvod', 'dram', 'video', 'konec'].includes(x), id: text(80), step: cislo(0, 9), flight: text(80), pos: cislo(0, 20), pour: cislo(0, 1e14), let: cislo(0, 1e14), music: x => x === 'own' || cislo(0, 50)(x), own: text(300), play: ano, vol: cislo(0, 100), fire: cislo(0, 100), zvuk: cislo(0, 100), hlas: cislo(0, 100), vypravi: ano, rec: x => typeof x === 'string' && /^(stop:\d{10,15}|[a-z0-9-]{1,80}:\d{10,15})?$/.test(x), obd: x => ['auto', 'zima', 'vanoce', 'silvestr', 'jaro', 'velikonoce', 'leto', 'podzim', 'halloween'].includes(x), poc: x => ['auto', 'jasno', 'zatazeno', 'snih', 'dest', 'mlha', 'bourka'].includes(x), odp: cislo(0, 1e14), bg: x => ['video', 'scena', 'zatisi'].includes(x), mapa: ano, qr: ano, trik: x => typeof x === 'string' && /^([a-z]{2,20}:\d{10,15})?$/.test(x),
  prani: x => Array.isArray(x) && x.length <= 12 && x.every(y => y && typeof y === 'object' && Object.keys(y).length === 2 && /^[a-z0-9-]{1,80}$/.test(y.id) && cislo(0, 1e14)(y.t)),
  vypito: x => Array.isArray(x) && x.length <= 30 && x.every(y => y && typeof y === 'object' && Object.keys(y).length === 2 && /^[a-z0-9-]{1,80}$/.test(y.id) && cislo(0, 1e14)(y.t)) };
const ven = (r, role) => json({ v: Number(r.v), stav: r.stav, tv: r.tv, tvPred: r.pred === null ? null : Number(r.pred), role });
export async function GET(request) {
  const role = await kdo(request); if (!role) return json({ chyba: 'neprihlaseno' }, 401);
  const [r] = await sql`SELECT v, stav, tv, extract(epoch FROM now() - tv_cas) AS pred FROM stav WHERE id = 1`; return ven(r, role);
}
export async function POST(request) {
  const role = await kdo(request); if (!role) return json({ chyba: 'neprihlaseno' }, 401);
  const t = await request.text(); if (t.length > 4000) return json({ chyba: 'moc' }, 413);
  let b; try { b = JSON.parse(t); } catch { return json({ chyba: 'json' }, 400); }
  if (b?.tv && role === 'pan') { const tv = { ver: Number(b.tv.ver) || 0, zahajeno: !!b.tv.zahajeno, hraje: !!b.tv.hraje, hlaska: String(b.tv.hlaska || '').slice(0, 200), hlaskaCas: Number(b.tv.hlaskaCas) || 0 };
    const [r] = await sql`UPDATE stav SET tv = ${JSON.stringify(tv)}::jsonb, tv_cas = CASE WHEN ${!!b.tv.konec} THEN NULL ELSE now() END WHERE id = 1 RETURNING v, stav, tv, 0 AS pred`; return ven(r, role); }
  const z = {}; for (const [k, ok] of Object.entries(POLE)) if (b?.zmena && k in b.zmena && ok(b.zmena[k])) z[k] = b.zmena[k];
  const [r] = await sql`UPDATE stav SET stav = stav || ${JSON.stringify(z)}::jsonb, v = v + 1 WHERE id = 1 RETURNING v, stav, tv, extract(epoch FROM now() - tv_cas) AS pred`; return ven(r, role);
}
