// Bez přihlášení je vidět jen přihlašovací stránka. Bez nastaveného HESLO se neukáže nic.
import { kdo, nastaveno } from './lib/auth.js';
const VOLNE = /^\/(prihlaseni\.html|(manifest|hoste)\.webmanifest|favicon\.ico|(css|fonts|icons)\/.*|api\/(prihlaseni|spojit))$/;
export default async function middleware(request) {
  const u = new URL(request.url);
  if (VOLNE.test(u.pathname)) return;
  if (!nastaveno()) return new Response('Portál ještě nemá nastavené heslo (proměnná HESLO, aspoň 10 znaků).', { status: 503, headers: { 'content-type': 'text/plain; charset=utf-8' } });
  if (await kdo(request)) return;
  if (request.method === 'GET' && (request.headers.get('accept') || '').includes('text/html')) return new Response(null, { status: 302, headers: { location: '/prihlaseni.html' + (u.pathname === '/' ? '' : '?kam=' + encodeURIComponent(u.pathname)), 'cache-control': 'no-store' } });
  return new Response('Nepřihlášeno', { status: 401, headers: { 'cache-control': 'no-store' } });
}
