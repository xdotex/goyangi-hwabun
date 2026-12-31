/* 연결이 없을 때 쓰는 서비스 워커. 급할 때 여는 "이미 씹었어요"가 지하나 병원 가는 길에서도 열리게 한다.
   쪽(HTML)은 새것을 먼저 받고 4초 안에 못 받으면 저장한 것을 쓴다. 그림과 글꼴은 저장한 것을 먼저 쓴다.
   latest.json은 건드리지 않는다. 그래야 status.js가 느림, 실패, 오프라인을 그대로 알 수 있다. */
const V = "hwabun-1dad4b56", ROOT = new URL("./", self.location).href;
const CORE = ["", "chewed/", "paste/", "plants/", "offline.html", "style.css?v=1dad4b56", "app.js?v=1dad4b56", "status.js?v=1dad4b56", "fonts/song.woff2", "fonts/gothic.woff2", "fonts/gothic-b.woff2", "bow.svg", "icon.png", "img/cat-walk.webp", "img/cat-sit.webp", "img/cat-reach.webp", "img/zz.webp", "img/zz-s.webp"];
self.addEventListener("install", e => e.waitUntil(caches.open(V).then(c => c.addAll(CORE.map(u => new Request(ROOT + u, { cache: "reload" })))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("hwabun-") && k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())));
const keep = async (req, res) => { if (res.ok && res.type === "basic") { const c = await caches.open(V); await c.put(req, res); } };
const plain = u => u.split(/[?#]/)[0];                     // 쪽은 물음표 뒤를 떼고 하나로 저장한다
self.addEventListener("fetch", e => {
  const r = e.request, u = r.url;
  if (r.method !== "GET" || !u.startsWith(ROOT) || u.startsWith(ROOT + "latest.json")) return;
  const net = key => { const got = fetch(r), saved = got.then(res => keep(key, res.clone())); e.waitUntil(saved.catch(() => {})); return got; };
  if (r.mode === "navigate") {
    e.respondWith((async () => {
      const got = net(plain(u)), old = await caches.match(plain(u));
      if (!old) return got.catch(() => caches.match(ROOT + "offline.html"));
      got.catch(() => {});
      return Promise.race([got.then(res => res.status >= 500 ? old : res, () => old), new Promise(ok => setTimeout(() => ok(old), 4000))]);
    })());
  } else e.respondWith(caches.match(r).then(x => x || net(r)));
});
