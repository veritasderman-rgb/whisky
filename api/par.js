// Scéna si řekne o jednorázový odkaz do QR kódu. Platí 12 hodin.
import { kdo, otisk, json } from '../lib/auth.js'; import { sql } from '../lib/db.js';
export async function POST(request) {
  if (await kdo(request) !== 'pan') return json({ chyba: 'neprihlaseno' }, 401);
  const k = [...crypto.getRandomValues(new Uint8Array(18))].map(b => b.toString(16).padStart(2, '0')).join('');
  await sql`DELETE FROM parovani WHERE plati_do < now()`; await sql`INSERT INTO parovani (otisk, plati_do) VALUES (${await otisk(k)}, now() + interval '12 hours')`;
  return json({ k });
}
