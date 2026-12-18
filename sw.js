const CACHE='daytide-alpha-0.12';
const FILES=['./','index.html','getting-started.html','privacy.html','manifest.webmanifest','icon-192.png','icon-512.png','apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);
  if(u.origin!==location.origin){e.respondWith(caches.match(q).then(r=>r||fetch(q).then(res=>{const c=res.clone();caches.open(CACHE).then(x=>x.put(q,c));return res}).catch(()=>r)));return}
  // Same site: always ask GitHub for the newest copy (skip the browser's 10-minute cache), fall back to the saved copy offline.
  e.respondWith(fetch(q,{cache:'no-cache'}).then(res=>{if(res.ok){const c=res.clone();caches.open(CACHE).then(x=>x.put(q,c))}return res}).catch(()=>caches.match(q,{ignoreSearch:true}).then(r=>r||caches.match('index.html'))))});
