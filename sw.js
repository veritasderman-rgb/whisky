// Katalog funguje i bez internetu: nejdřív uložená verze, na pozadí se stáhne nová.
const C='whisky-v8', S=["katalog.html", "css/fonts.css", "css/katalog.css", "js/katalog.js", "js/denik.js", "js/tahak.js", "data/tahaky.js", "css/denik.css", "data/whisky.js", "manifest.webmanifest", "icons/ikona-180.png", "icons/ikona-192.png", "fonts/cormorant-garamond-latin-500-italic.woff2", "fonts/cormorant-garamond-latin-500-normal.woff2", "fonts/cormorant-garamond-latin-600-normal.woff2", "fonts/cormorant-garamond-latin-ext-500-italic.woff2", "fonts/cormorant-garamond-latin-ext-500-normal.woff2", "fonts/cormorant-garamond-latin-ext-600-normal.woff2", "fonts/eb-garamond-latin-400-italic.woff2", "fonts/eb-garamond-latin-400-normal.woff2", "fonts/eb-garamond-latin-500-normal.woff2", "fonts/eb-garamond-latin-600-normal.woff2", "fonts/eb-garamond-latin-ext-400-italic.woff2", "fonts/eb-garamond-latin-ext-400-normal.woff2", "fonts/eb-garamond-latin-ext-500-normal.woff2", "fonts/eb-garamond-latin-ext-600-normal.woff2"];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(S)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&!x.startsWith('hoste-')).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url); if(e.request.method!=='GET'||u.origin!==location.origin) return;
  const cesta=u.pathname.slice(new URL(self.registration.scope).pathname.length);
  if(!S.includes(cesta)&&cesta!=='katalog') return;
  const klic=cesta==='katalog'?'katalog.html':e.request;
  e.respondWith(caches.open(C).then(async c=>{ const m=await c.match(klic,{ignoreSearch:true}); const s=fetch(e.request).then(r=>{ if(r.ok&&!r.redirected) c.put(klic,r.clone()); if(r.status===401) return m||r; return r; }); if(m){ e.waitUntil(s.catch(()=>{})); return m; } return s; }));
});
