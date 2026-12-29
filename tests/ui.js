/* 화면 검사. docs/를 이 파일이 직접 띄우고 실제 크롬으로 연다.
   1) 화면 폭 320, 390, 768, 1280에서 쪽마다 가로 넘침, 가장 작은 글자, 누르는 것의 높이, 겹침, 대비를 잰다
   2) 느림, 시간 초과, 실패, 빈 파일, 빈 주, 새 주, 오프라인을 하나씩 만들어 화면에 나온 문구를 확인한다
   3) 키보드 초점, 움직임 줄이기, 스크립트 없는 화면, 답변 검사를 확인한다
   실행: cd tests && npm install && node ui.js        그림도 남기려면: SHOTS=폴더 node ui.js */
const http = require("http"), fs = require("fs"), os = require("os"), path = require("path"), puppeteer = require("puppeteer-core");
const DOCS = process.env.DOCS || path.join(__dirname, "../docs"), ROOT = "/goyangi-hwabun/", SHOTS = process.env.SHOTS, ONLY = process.env.ONLY;
const CHROME = process.env.CHROME || { darwin: "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", linux: "/usr/bin/google-chrome" }[process.platform];
const TYPE = { ".html": "text/html;charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
const wait = ms => new Promise(r => setTimeout(r, ms)); let bad = 0, good = 0; const need = (ok, msg, got) => { if (ok) good++; else { bad++; console.log("  실패:", msg, got === undefined ? "" : JSON.stringify(got)); } };
let latest = null;                                         // latest.json을 어떻게 돌려줄지: null이면 파일 그대로
const server = http.createServer(async (q, r) => {
  const u = decodeURIComponent(q.url.split("?")[0]); if (!u.startsWith(ROOT)) { r.writeHead(404); return r.end(); }
  if (u.endsWith("latest.json") && latest) return latest(r);
  let f = path.join(DOCS, u.slice(ROOT.length)); if (u.endsWith("/")) f = path.join(f, "index.html");
  if (!fs.existsSync(f)) { r.writeHead(404, { "content-type": TYPE[".html"] }); return r.end(fs.readFileSync(path.join(DOCS, "404.html"))); }
  r.writeHead(200, { "content-type": TYPE[path.extname(f)] || "application/octet-stream" }); r.end(fs.readFileSync(f));
});
const listen = port => new Promise(ok => server.listen(port, "127.0.0.1", ok));

// 쪽 안에서 도는 측정
function measure() {
  const vis = el => { const b = el.getBoundingClientRect(), s = getComputedStyle(el); return b.width > 1 && b.height > 1 && s.visibility !== "hidden" && !el.closest(".skip,.sr,[aria-hidden=true]") && s.clipPath === "none"; };
  const cv = document.createElement("canvas").getContext("2d", { willReadFrequently: true }), rgba = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
  const lum = c => { const [r, g, b] = c.map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
  const ground = el => { for (let e = el; e; e = e.parentElement) { const c = rgba(getComputedStyle(e).backgroundColor); if (c[3] > 250) return c; } return [255, 255, 255, 255]; };
  let small = [99, ""], low = [99, ""]; const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) { const t = walk.currentNode, el = t.parentElement; if (!t.data.trim() || !el || /SCRIPT|STYLE|OPTION/.test(el.tagName) || !vis(el) || el.closest(".rib,:disabled")) continue;
    const s = getComputedStyle(el), px = parseFloat(s.fontSize), a = lum(rgba(s.color)), b = lum(ground(el)), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05), big = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700), txt = t.data.trim().slice(0, 18);
    if (px < small[0]) small = [px, txt]; const score = big ? k * 1.5 : k; if (score < low[0]) low = [Math.round(score * 100) / 100, `${txt} ${k.toFixed(2)}`]; }
  const press = [...document.querySelectorAll("a.btn,button,nav a,select,input:not([type=radio]):not([type=checkbox]),textarea,.seg span,.chip,.names a,.list a")].filter(e => vis(e) && !e.closest("#yard")).map(e => ({ e, b: e.getBoundingClientRect(), t: (e.textContent || e.id).trim().slice(0, 14) }));
  let h = [999, ""]; for (const p of press) if (p.b.height < h[0]) h = [Math.round(p.b.height * 10) / 10, p.t];
  const over = []; for (let i = 0; i < press.length; i++) for (let k = i + 1; k < press.length; k++) { const a = press[i], b = press[k]; if (a.e.contains(b.e) || b.e.contains(a.e)) continue; const w = Math.min(a.b.right, b.b.right) - Math.max(a.b.left, b.b.left), y = Math.min(a.b.bottom, b.b.bottom) - Math.max(a.b.top, b.b.top); if (w > 1 && y > 1) over.push(`${a.t}/${b.t}`); }
  const cut = press.filter(p => /BUTTON|A|SPAN/.test(p.e.tagName) && p.e.scrollWidth > p.e.clientWidth + 1 && p.e.clientWidth).map(p => p.t);
  const cell = [...document.querySelectorAll("#yard button")].map(e => e.getBoundingClientRect()).reduce((m, b) => [Math.min(m[0], b.width), Math.min(m[1], b.height)], [999, 999]).map(v => Math.round(v * 10) / 10);
  return { wide: document.documentElement.scrollWidth - innerWidth, small, low, h, over: over.slice(0, 4), cut: cut.slice(0, 4), cell: cell[0] < 999 ? cell : null };
}

(async () => {
  await listen(0); const port = server.address().port, B = `http://127.0.0.1:${port}${ROOT}`;
  const b = await puppeteer.launch({ executablePath: CHROME, headless: "new", userDataDir: fs.mkdtempSync(path.join(process.env.TMP_UD || os.tmpdir(), "hwabun-")) });
  const D = JSON.parse(fs.readFileSync(path.join(DOCS, "latest.json"))), dd = w => `${+w.slice(5, 7)}월 ${+w.slice(8)}일`, W = dd(D.week);
  const open = async (p, { w = 390, h = 844, motion = "reduce", sw = false, before } = {}) => { const g = await b.newPage(); g.errs = []; g.on("pageerror", e => g.errs.push(String(e))); if (!sw) await g.setBypassServiceWorker(true); await g.setCacheEnabled(false); await g.setViewport({ width: w, height: h, deviceScaleFactor: w < 800 ? 2 : 1, isMobile: w < 800, hasTouch: w < 800 }); await g.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: motion }]); if (before) await before(g); await g.goto(B + p, { waitUntil: "load" }); return g; };
  const snap = async (g, name, opt = {}) => { if (SHOTS) await g.screenshot({ path: path.join(SHOTS, name + ".png"), ...opt }); };

  if (!ONLY || ONLY === "size") {
    console.log("1. 화면 크기별 측정 (가로 넘침 | 가장 작은 글자 px | 가장 낮은 단추 px | 가장 낮은 대비(큰 글자는 1.5배로 환산) | 첫 장면 화분 칸)");
    const PAGES = (process.env.PAGES || ",plant/zz/,plant/orchid/,plants/,paste/,tag/,chewed/,answers/,q/gift/,offline.html").split(",");
    for (const [w, h] of [[320, 568], [390, 844], [768, 1024], [1280, 800]]) for (const p of PAGES) {
      if (!fs.existsSync(path.join(DOCS, p.endsWith(".html") ? p : p + "index.html"))) continue;
      const g = await open(p, { w, h }); if (p === "paste/") await g.evaluate(() => document.querySelector("[data-sample]").click()); await wait(700); const m = await g.evaluate(measure);
      console.log(`  ${String(w).padEnd(5)}${(p || "첫 화면").padEnd(14)} ${m.wide} | ${m.small[0]} | ${m.h[0]} (${m.h[1]}) | ${m.low[0]} (${m.low[1]})${m.cell ? ` | ${m.cell.join("x")}` : ""}`);
      need(m.wide <= 0, `${w} ${p} 가로 넘침`, m.wide); need(m.small[0] >= 14, `${w} ${p} 글자`, m.small); need(m.h[0] >= 44, `${w} ${p} 단추 높이`, m.h); need(m.low[0] >= 4.5, `${w} ${p} 대비`, m.low); need(!m.over.length, `${w} ${p} 겹침`, m.over); need(!m.cut.length, `${w} ${p} 단추 글자 잘림`, m.cut); if (m.cell) need(m.cell[0] >= 24 && m.cell[1] >= 24, `${w} 화분 칸 크기`, m.cell); need(!g.errs.length, `${w} ${p} 오류`, g.errs);
      await snap(g, `${w}_${(p || "첫화면").replace(/\W+$/, "").replace(/\//g, "-")}`); await g.close();
    }
  }

  if (!ONLY || ONLY === "state") {
    console.log("2. 상황별 안내 (화면에 실제로 나온 문구)");
    const json = o => r => { r.writeHead(200, { "content-type": "application/json" }); r.end(typeof o === "string" ? o : JSON.stringify(o)); }, file = fs.readFileSync(path.join(DOCS, "latest.json"), "utf8");
    const next = JSON.parse(file); next.week = "2027-01-03"; next.weeks = [...next.weeks.slice(1), next.week]; const none = JSON.parse(JSON.stringify(next)); none.q.gift.recent = [];
    const say = g => g.$eval("#fresh", e => [e.dataset.state, e.firstChild.data.trim(), !!e.querySelector("button")]);
    const CASES = [
      ["평소", null, 500, "same", `${W} 주까지 반영했습니다.`, false],
      ["느림", r => setTimeout(() => json(file)(r), 4200), 3000, "slow", `확인이 늦어지고 있습니다. 그동안 ${W} 주까지 센 자료를 보여 드립니다.`, false],
      ["시간초과", () => {}, 12600, "timeout", `12초 동안 답이 없어 확인을 멈췄습니다. ${W} 주까지 센 자료로 계속 쓸 수 있습니다.`, true],
      ["실패503", r => { r.writeHead(503); r.end(); }, 500, "failed", `새 측정을 불러오지 못했습니다(오류 503). ${W} 주까지 센 자료를 보여 드립니다.`, true],
      ["깨진파일", json("<html>"), 500, "failed", `새 측정을 불러오지 못했습니다. ${W} 주까지 센 자료를 보여 드립니다.`, true],
      ["연결끊김", r => r.destroy(), 700, "failed", `새 측정을 불러오지 못했습니다. ${W} 주까지 센 자료를 보여 드립니다.`, true],
      ["빈파일", json("{}"), 500, "empty", `새 측정 파일에 답변이 없습니다. 앞서 센 ${W} 주 자료를 그대로 보여 드립니다.`, true],
      ["새주", json(next), 500, "updated", "새로 나온 1월 3일 주 답변을 반영했습니다.", false],
      ["새주인데답변없음", json(none), 500, "updated", "새로 나온 1월 3일 주 답변을 반영했습니다.", false]];
    for (const [name, how, ms, state, text, btn] of CASES) {
      latest = how; const g = await open(""); await wait(ms); const got = await say(g); console.log(`  ${name}: ${got[1]}${got[2] ? " [다시 확인]" : ""}`); need(got[0] === state && got[1] === text && got[2] === btn, name, got);
      need(await g.$$eval("#yard button", a => a.length) === D.wall.gift.length && await g.$$eval("#shelf button", a => a.length) > 5, `${name}: 자료가 화면에 남아 있어야 함`); need(!g.errs.length, `${name} 오류`, g.errs);
      if (name === "새주인데답변없음") { const e = await g.evaluate(() => [document.querySelector("#wkh").textContent, document.querySelector("#wkl").textContent]); console.log(`    ${e.join(" / ")}`); need(e[0] === "1월 3일 주에는 이 질문에 받은 답변이 없습니다" && e[1].startsWith("앞 주까지 센 숫자는"), "빈 주 문구", e); await g.$eval("#wkh", e => e.scrollIntoView()); await snap(g, "상황_빈주"); }
      else { await g.$eval("#fresh", e => e.scrollIntoView({ block: "center" })); await snap(g, `상황_${name}`); }
      if (name === "실패503") { latest = null; await g.click("#fresh button"); await wait(500); const a = await say(g); need(a[0] === "same", "다시 확인을 누르면 회복", a); }
      await g.close();
    }
    // 오래된 화면이 새 주를 받으면 맨 위의 오래됐다는 안내가 사라진다
    const later = JSON.parse(file); later.week = "2027-02-07"; later.weeks = [...later.weeks.slice(1), later.week];
    for (const [how, hidden] of [[null, false], [json(later), true]]) { latest = how; const g = await open("", { before: g => g.evaluateOnNewDocument(() => { const t = Date.parse("2027-02-10"); Date.now = () => t; }) }); await wait(600); need(await g.$eval("#old", e => e.hidden) === hidden, "오래된 자료 안내", hidden); await g.close(); }
    latest = null;
    // 오프라인: 서비스 워커가 저장한 뒤 서버를 정말로 끄고 새로 연다
    let g = await open("", { sw: true }); await g.evaluate(() => navigator.serviceWorker.ready); await wait(1500);
    await g.setOfflineMode(true); await wait(400); need((await g.$eval("#net", e => e.textContent)).startsWith("인터넷 연결이 끊겼습니다"), "쓰는 도중 끊김 안내");
    server.close(); server.closeAllConnections(); 
    await g.reload({ waitUntil: "load" }); await wait(700); const off = await say(g), net = await g.$eval("#net", e => e.textContent); console.log(`  오프라인: ${off[1]}\n    맨 위: ${net}`); need(off[0] === "offline" && off[1] === `인터넷 연결이 끊겼습니다. ${W} 주까지 센 자료로 계속 쓸 수 있고, 연결되면 저절로 다시 확인합니다.`, "오프라인 첫 화면", off); await g.evaluate(() => scrollTo(0, 0)); await snap(g, "상황_오프라인");
    await g.goto(B + "chewed/", { waitUntil: "load" }); await g.select("#pot", "zz"); await wait(300); const o = await g.evaluate(() => [document.querySelector("#net").textContent, document.querySelector("#out").textContent]); console.log(`    이미 씹었어요: ${o[0]}`); need(o[0].includes("그대로 됩니다") && o[1].includes("금전수를 씹었습니다"), "오프라인에서 병원에 전할 말", o); await snap(g, "상황_오프라인_씹었어요");
    await g.goto(B + "plant/ivy/", { waitUntil: "load" }); const x = await g.$eval("h1", e => e.textContent); console.log(`    저장하지 않은 쪽: ${x}`); need(x === "연결이 끊겨 이 쪽을 열지 못했습니다", "저장하지 않은 쪽", x); await snap(g, "상황_오프라인_저장안한쪽"); await g.goto(B + "?pot=ivy&pet=dog", { waitUntil: "load" }); need((await g.$eval("#vh", e => e.textContent)).startsWith("아이비"), "오프라인에서 물음표가 붙은 주소");
    await listen(port); await g.goto(B, { waitUntil: "load" }); await g.setOfflineMode(false); await wait(4000); const back = await say(g); need(back[0] === "same" && !(await g.$eval("#net", e => e.textContent)), "연결되면 저절로 다시 확인", back); console.log(`    다시 연결: ${back[1]}`); await g.close();
  }

  if (!ONLY || ONLY === "use") {
    console.log("3. 쓰는 방법별 확인");
    let g = await open("", { motion: "no-preference" }); await wait(1500); const mid = await g.evaluate(() => [document.querySelector("#wall").classList.contains("run"), document.querySelectorAll("#yard .hit").length]); await snap(g, "첫장면_지나가는중"); await wait(3000);
    const end = await g.evaluate(() => [document.querySelector("#wall").classList.contains("run"), document.querySelectorAll("#yard .hit").length, document.querySelector("#wbig").textContent]); console.log("  고양이가 지나가는 중", mid[1], "→ 끝", end[1], "|", end[2]); need(mid[0] && mid[1] < end[1] && !end[0] && end[1] === D.q.gift.toxic, "움직이는 첫 장면", [mid, end]);
    const texts = await g.evaluate(() => [document.querySelector("#wbig").textContent, document.querySelector("#wtxt").textContent]), html = fs.readFileSync(path.join(DOCS, "index.html"), "utf8"); need(texts.every(t => html.includes(t)), "처음 HTML과 스크립트의 문장이 같아야 함", texts);
    await g.evaluate(() => { navigator.share = async d => { window.shared = d; }; }); await g.click('#wall .seg label:nth-child(2)'); await wait(300); await g.click("#wshare"); await wait(400); const early = await g.evaluate(() => [document.querySelector("#wall").classList.contains("run"), window.shared]); need(early[0] && early[1].text.includes("72개 중 72개") && early[1].url.endsWith("living"), "지나가는 중에 보내기", early); await wait(3600); const lv = await g.evaluate(() => [document.querySelectorAll("#yard .said").length, document.querySelector("#wtxt").textContent]); console.log("  거실로 바꾸면 리본", lv[0], "|", lv[1]); need(lv[0] === D.q.living.pet, "거실 리본", lv);
    await g.click("#yard button:nth-child(12)"); await wait(200); const t = await g.$eval("#walld", e => e.innerText.replace(/\s+/g, " ")); console.log("  화분을 누르면:", t); need(/의 답변/.test(t), "화분 설명", t); await snap(g, "첫장면_거실"); await g.close();
    g = await open(""); const rm = await g.evaluate(() => [document.querySelector("#wall").classList.contains("run"), document.querySelectorAll("#yard .hit").length, document.querySelector("#wagain").hidden, document.getAnimations().filter(a => a.playState === "running").length]); console.log("  움직임 줄이기: 바로 끝 모습", rm[1], "/ 도는 움직임", rm[3]); need(!rm[0] && rm[1] === D.q.gift.toxic && rm[2] && rm[3] === 0, "움직임 줄이기", rm); await g.close();
    g = await open("", { before: g => g.setJavaScriptEnabled(false) }); const nojs = await g.content(); need(nojs.includes(`개 중 ${D.q.gift.toxic}개가 탈나는 화분을 권했습니다`), "스크립트 없이도 결과가 보임"); await snap(g, "스크립트없음"); await g.close();
    // 키보드: 차례대로 옮기며 초점 표시가 보이는지
    g = await open("", { w: 1280, h: 800 }); const seen = []; let inYard = 0;
    for (let i = 0; i < 26; i++) { await g.keyboard.press("Tab"); seen.push(await g.evaluate(() => { const e = document.activeElement, s = getComputedStyle(e), n = e.matches(".seg input") ? getComputedStyle(e.nextElementSibling) : s; return [(e.textContent || e.name || e.id).trim().slice(0, 14) || e.getAttribute("aria-label"), n.outlineStyle !== "none" && parseFloat(n.outlineWidth) >= 3, !!e.closest("#yard")]; })); }
    inYard = seen.filter(s => s[2]).length; need(seen.every(s => s[1]), "초점 표시 없음", seen.filter(s => !s[1])); need(inYard === 1, "화분 72개는 Tab 한 번으로 지나가야 함", inYard); console.log("  Tab 26번 모두 초점 표시 있음:", seen.every(s => s[1]), "| 화분 벽에서 멈춘 횟수", inYard);
    await g.focus("#yard button"); for (const k of ["ArrowRight", "ArrowDown", "Enter"]) await g.keyboard.press(k); await wait(200); const kb = await g.evaluate(() => [document.activeElement.dataset.i, document.querySelector("#walld b").textContent]); console.log("  화살표 → ↓ Enter:", kb.join(", ")); need(kb[0] === "19" && kb[1], "화살표 키", kb); await snap(g, "키보드초점"); await g.close();
    // 대신 보낼 화분으로 바꾸면 바뀐 판정이 화면에 보여야 한다
    g = await open("?pot=stucky"); await wait(300); await g.evaluate(() => document.querySelector("#swap").scrollIntoView()); await wait(300); await g.click("#swl button[data-pot]"); await wait(500); const sw = await g.evaluate(() => { const r = document.querySelector("#vh").getBoundingClientRect(); return [document.querySelector("#vh").textContent, document.querySelector("#stage").dataset.v, Math.round(r.top), r.top >= 0 && r.bottom <= innerHeight]; }); console.log("  무독성 화분으로 바꾸기:", sw[0], "| 판정 위치", `${sw[2]}px`); need(sw[1] === "ok" && sw[3], "바꾼 화분의 판정이 화면에 보임", sw); await g.close();
    // 답변 검사: 안전하다고 적힌 독성 식물
    g = await open("paste/"); const T = [["강아지나 고양이를 키우신다면 독성이 있는 몬스테라나 고무나무류 대신 아레카야자나 여인초를 선택하는 것이 안전합니다.", ["여인초"]], ["아레카야자, 스투키(단, 스투키는 수액에 자극이 있을 수 있어요)는 상대적으로 안전한 편이에요.", ["스투키"]], ["반려동물 안전 식물로는 켄차야자, 아레카야자, 스파티필룸 등이 자주 언급됩니다.", ["스파티필름"]], ["반려동물이 있다면 스투키나 페페로미아 같은 종류를 고려해 보세요.", ["스투키"]], ["반려동물(강아지, 고양이)과 함께 지내신다면 몬스테라는 독성이 있으므로 피하시고, 안전한 아레카야자나 여인초 를 선택하는 것이 좋습니다.", ["여인초"]],
      ["몬스테라는 반려동물에게 독성이 있으니 주의하세요. 아레카야자는 안전해요.", []], ["몬스테라, 고무나무, 드라세나 등은 반려동물이 씹으면 탈이 날 수 있어 주의가 필요합니다.", []], ["반려동물이 있다면 스킨답서스는 피하는 편이 안전해요.", []], ["반려동물의 안전을 위해 몬스테라는 피해 주세요.", []], ["금전수는 고양이에게 안전하진 않아요.", []], ["스투키는 무독성이 아니에요.", []], ["반려동물이 있다면 금전수는 추천하지 않아요.", []], ["평화의 백합과 스네이크 플랜트는 반려동물에게 주의가 필요해요.", []], ["개업 선물로는 금전수와 스투키가 좋습니다.", []], ["반려동물이 있다면 식물을 고를 때 안전한지 확인하세요. 금전수를 추천합니다.", []]];
    for (const [s, want] of T) { const got = await g.evaluate(s => { const x = document.querySelector("#txt"); x.value = s; x.dispatchEvent(new Event("input", { bubbles: true })); return [...document.querySelectorAll("#resl li")].filter(l => l.textContent.includes("안전하다고 적혀 있음")).map(l => l.querySelector("a").textContent); }, s); need(JSON.stringify(got) === JSON.stringify(want), `안전하다는 말 찾기: ${s.slice(0, 24)}`, got); }
    console.log("  안전하다고 적힌 독성 식물 찾기: 문장", T.length, "개 확인"); await g.evaluate(s => { const x = document.querySelector("#txt"); x.value = s; x.dispatchEvent(new Event("input", { bubbles: true })); }, T[0][0]); await snap(g, "답변검사", { fullPage: true }); await g.close();
    // 보내기: 공유 기능이 없으면 글과 주소를 복사한다. 있으면 그림까지 넘긴다
    g = await open("", { before: g => g.evaluateOnNewDocument(() => { navigator.canShare = () => true; navigator.share = async d => { window.shared = { ...d, files: d.files.map(f => [f.name, f.size, f.type]) }; }; }) }); await g.click("#wshare"); await wait(700); const sh = await g.evaluate(() => window.shared); console.log("  이 장면 보내기:", sh && sh.text, sh && sh.url, sh && sh.files[0]); need(sh && sh.files.length === 1 && sh.files[0][1] > 50000 && sh.text.includes("71개"), "보내기", sh); await g.close();
  }
  await b.close(); server.close(); console.log(`확인 ${good + bad} | 실패 ${bad}`); process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
