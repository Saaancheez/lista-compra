// Permite abrir la lista sin cobertura. Sube el número al publicar otra versión.
const V='lista-20261229',BASE=['./','manifest.webmanifest','productos.json','info.json','icono-192.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(BASE)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
const guarda=(q,r)=>{if(r.ok){const c=r.clone();caches.open(V).then(x=>x.put(q,c))}return r};
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);
 if(q.method!=='GET'||u.origin!==location.origin)return;
 if(q.mode==='navigate')e.respondWith(fetch(q).then(r=>guarda('./',r)).catch(()=>caches.match('./')));
 else if(/(productos|info)\.json$/.test(u.pathname))e.respondWith(fetch(q,{cache:'no-cache'}).then(r=>guarda(q,r)).catch(()=>caches.match(q)));
 else e.respondWith(caches.match(q).then(r=>r||fetch(q).then(r=>guarda(q,r))));
});
