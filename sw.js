// Offline support: keeps the app's own files so it opens without internet.
const CACHE="english-notebook-v57";
const FILES=["./","./index.html","./manifest.webmanifest","./icon.svg","./icon-192.png","./icon-512.png","./bg.jpg","./packs.js","./packs-fa.js","./practice-more.js","./grammar.js","./grammar-book.js","./grammar-more.js","./grammar-deep.js","./grammar-fa.js","./cambridge.js","./cam/11.js","./cam/12.js","./cam/15.js","./cam/18.js","./cam/16.js","./cam/13.js","./cam/14.js","./cam/17.js","./cam/19.js","./cam/20.js","./cam/21.js","./cam-more.js","./mind/100.js","./mind/101.js","./mind/102.js","./mind/103.js","./lib/pdfjs/pdf.min.mjs","./lib/pdfjs/pdf.worker.min.mjs"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=="GET"||u.origin!==location.origin)return; // dictionaries, GitHub sync: always network
  // network first (to get updates), cache when offline
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request).then(r=>r||caches.match("./index.html"))));
});
