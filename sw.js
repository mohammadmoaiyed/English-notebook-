// Offline support: keeps the app's own files so it opens without internet.
const CACHE="english-notebook-v64";
const FILES=["./","./index.html","./manifest.webmanifest","./icon.svg","./icon-192.png","./icon-512.png","./bg.jpg","./packs.js","./packs-fa.js","./practice-more.js","./grammar.js","./grammar-book.js","./grammar-more.js","./grammar-deep.js","./grammar-fa.js","./cambridge.js","./cam/11.js","./cam/12.js","./cam/15.js","./cam/18.js","./cam/16.js","./cam/13.js","./cam/14.js","./cam/17.js","./cam/19.js","./cam/20.js","./cam/21.js","./cam-more.js","./ef/200.js","./mind/100.js","./mind/101.js","./mind/102.js","./mind/103.js","./comp/ui.js","./comp/py-worker.js","./comp/runner.py","./comp/shell.py","./comp/s1/u1.txt","./comp/s1/u2.txt","./comp/s1/u3.txt","./comp/s1/u4.txt","./comp/s1/u5.txt","./comp/s1/u6.txt","./comp/s1/u7.txt","./comp/s1/u8.txt","./comp/s1/u9.txt","./comp/s1/u10.txt","./comp/s1/u11.txt","./comp/db.py","./comp/db/tables.txt","./comp/db/u1.txt","./comp/db/u2.txt","./comp/db/u3.txt","./comp/db/u4.txt","./comp/db/u5.txt","./comp/db/u6.txt","./comp/db/u7.txt","./comp/db/u8.txt","./comp/db/u9.txt","./lib/pdfjs/pdf.min.mjs","./lib/pdfjs/pdf.worker.min.mjs"];
// Python for the computer section is big (12 MB) and never changes, so it is kept apart, once, from its first use.
const PYC="english-notebook-pyodide-0.29.5";
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k!==PYC).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=="GET"||u.origin!==location.origin)return; // dictionaries, GitHub sync: always network
  if(u.pathname.includes("/lib/pyodide/")){e.respondWith(caches.open(PYC).then(c=>c.match(e.request).then(r=>r||fetch(e.request).then(n=>{if(n.ok)c.put(e.request,n.clone());return n}))));return}
  // network first (to get updates), cache when offline
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match("./index.html"))));
});
