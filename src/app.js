(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const R = document.body.dataset.root, seed = $("#data"), D = seed ? JSON.parse(seed.textContent) : null, P = D ? D.plants : null;
  const j = (w, a, b) => { const c = w.charCodeAt(w.length - 1) - 0xac00; return w + (c >= 0 && c < 11172 && c % 28 ? a : b); };
  const has = (o, k) => k !== null && Object.prototype.hasOwnProperty.call(o, k);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const val = n => { const x = $(`input[name="${n}"]:checked`); return x ? x.value : ""; };
  const store = { get() { try { return JSON.parse(localStorage.getItem("pots") || "[]"); } catch { return []; } }, set(v) { try { localStorage.setItem("pots", JSON.stringify(v)); return true; } catch { return false; } } };
  const arg = new URLSearchParams(location.search);

  // 복사: 권한이 없으면 글을 선택해 준다
  $$("[data-copy]").forEach(b => b.addEventListener("click", async () => {
    const el = document.getElementById(b.dataset.copy), old = b.textContent;
    try { await navigator.clipboard.writeText(el.textContent); b.textContent = "복사했습니다"; }
    catch { const s = getSelection(), r = document.createRange(); r.selectNodeContents(el); s.removeAllRanges(); s.addRange(r); b.textContent = "선택된 글을 복사하세요"; }
    setTimeout(() => { b.textContent = old; }, 2200);
  }));

  // 측정 주가 오래되면 알린다
  const age = (Date.now() - Date.parse(document.body.dataset.week)) / 864e5, old = $("#old");
  if (old && age > 15) { const [, m, d] = document.body.dataset.week.split("-"); old.hidden = false; old.firstElementChild.innerHTML = `추천 횟수는 ${+m}월 ${+d}일 주까지 센 것입니다. 그 뒤의 답변은 <a href="https://www.genrank.com/ko-kr/c/animals-plants">GenRank</a>에서 볼 수 있습니다. 독성 정보는 그대로 유효합니다.`; }

  // 우리 집 화분
  $$("[data-own]").forEach(b => {
    const s = b.dataset.own, draw = () => { const on = store.get().includes(s); b.setAttribute("aria-pressed", on); b.textContent = on ? "우리 집 화분에서 빼기" : "우리 집에 있어요"; };
    b.addEventListener("click", () => { const v = store.get(), ok = store.set(v.includes(s) ? v.filter(x => x !== s) : [...v, s]); draw(); if (!ok) b.textContent = "이 브라우저에는 저장할 수 없습니다"; }); draw();
  });
  const home = $("#home");
  if (home && P) {
    const mine = store.get().filter(s => has(P, s));
    if (mine.length) { const bad = mine.filter(s => P[s].v === "toxic"), un = mine.filter(s => P[s].v === "unknown" || P[s].v === "mixed"); home.hidden = false;
      $("#homet").textContent = bad.length ? `${mine.length}개 중 ${bad.length}개는 고양이와 개가 씹으면 안 되는 화분입니다. 입이 닿지 않는 방으로 옮기세요.` : "독성으로 확인된 화분은 없습니다."; if (un.length) $("#homet").textContent += ` ${un.map(s => P[s].ko).join(", ")}: 안전한지 확실하지 않으니 입이 닿지 않게 두세요.`;
      $("#homel").innerHTML = mine.map(s => `<li><a href="${R}plant/${s}/">${esc(P[s].ko)}</a></li>`).join(""); }
  }

  const hurt = (p, who) => p.signs ? `${j(who, "이", "가")} 씹으면 나타날 수 있는 증상: ${p.signs}.${who !== "개" && p.cat ? ` ${p.cat}.` : ""}` : `${j(p.src, "이", "가")} 고양이와 개에게 문제가 되는 식물로 분류했습니다. 구체적인 증상은 적혀 있지 않습니다.`;
  const link = (u, t) => `<a href="${esc(u)}">${esc(t)}</a>`, proof = p => !p.url ? "독성 근거: 찾지 못함" : p.v === "mixed" ? `무독성이라는 원문: ${link(p.url, `${p.src}의 ${p.page} 페이지`)}<br>문제가 된다는 원문: ${link(p.url2, p.src2)}` : `${p.v === "ok" ? "무독성" : "독성"} 근거: ${link(p.url, `${p.src}의 ${p.page} 페이지`)}`;
  const stage = $("#stage"); let redraw = () => {}; const day = w => `${+w.slice(5, 7)}월 ${+w.slice(8)}일`;
  if (stage && P) { main(); fresh(); } if ($("#tag")) tag(); if ($("#out")) chewed(); if ($("#txt")) paste();

  function main() {
    const st = { pot: has(P, arg.get("pot")) ? arg.get("pot") : "zz", pet: ["cat", "dog", "both", "unsure"].includes(arg.get("pet")) ? arg.get("pet") : "cat", for: has(D.q, arg.get("for")) ? arg.get("for") : "gift", size: "any" };
    const WHO = { cat: "고양이", dog: "개", both: "고양이와 개", unsure: "고양이나 개" }, OCC = { gift: "축 개업", living: "거실 화분", air: "공기 정화", easy: "쉬운 화분" };
    const scene = $(".scene"), catI = $(".pet.cat"), potI = $(".pot");
    const dogI = Object.assign(new Image(), { className: "pet dog", alt: "" }); scene.insertBefore(dogI, potI);
    const gift = () => st.for === "gift", verb = (a, b) => gift() ? a : b;
    const count = s => P[s].n[st.for] || 0, oks = () => Object.keys(P).filter(s => P[s].v === "ok").sort((a, b) => count(b) - count(a));

    function verdict() {
      const p = P[st.pot], nm = j(p.ko, "은", "는"), who = WHO[st.pet];
      if (p.v === "toxic") {
        const body = hurt(p, who);
        return [st.pet === "unsure" ? `${nm} ${verb("물어보고 보내세요", "확인하고 들이세요")}` : `${nm} ${verb("보내지 마세요", "들이지 마세요")}`, body];
      }
      if (p.v === "ok") return [st.pet === "unsure" ? `${j(p.ko, "이라면", "라면")} 묻지 않고 ${verb("보내도", "들여도")} 됩니다` : `${nm} ${verb("보내도", "들여도")} 됩니다`, `${j(p.src, "이", "가")} 고양이와 개에게 무독성으로 분류한 식물입니다. 무독성이라도 많이 뜯어 먹으면 토할 수 있습니다.${p.note ? " " + p.note : ""}`];
      if (p.v === "mixed") return [`${nm} 원문끼리 말이 다릅니다`, p.note];
      return [`${j(p.ko, "이", "가")} 안전한지 확인하지 못했습니다`, p.note];
    }
    function draw(move) {
      const p = P[st.pot], q = D.q[st.for], [h, t] = verdict();
      stage.dataset.v = p.v; $("#h1").textContent = `${gift() ? "선물할 화분, 그\u00a0집" : "집에 둘 화분,"} ${st.pet === "dog" ? "개가" : st.pet === "both" ? "고양이와 개가" : "고양이가"} 씹어도 될까요?`;
      $("#vh").textContent = h; $("#vt").textContent = t;
      $("#vs").innerHTML = proof(p) + `<br>“${esc(q.text)}”에 대한 AI 답변 ${q.n}개 중 ${count(st.pot)}개가 추천(${D.span}). ${p.g ? `<br>${link(p.g, `GenRank의 ${p.ko} 페이지`)}` : "<br>"} <a class="gap" href="${R}plant/${st.pot}/">${esc(p.ko)} 자세히</a>`;
      $(".pick legend").textContent = gift() ? "받는 곳에 누가 있나요" : "집에 누가 있나요"; $("#askbox").hidden = !(st.pet === "unsure" && p.v !== "ok" && gift());
      $("#b1").textContent = p.v === "ok" ? "다른 무독성 화분 보기" : verb("대신 보낼 화분 보기", "대신 들일 화분 보기"); $("#b2").href = `${R}tag/?pot=${st.pot}`;
      const pose = { toxic: ["reach", "sniff"], ok: ["sit", "sit"], unknown: ["walk", "walk"], mixed: ["walk", "walk"] }[p.v];
      catI.src = `${R}img/cat-${pose[0]}.webp`; catI.classList.toggle("low", pose[0] !== "reach"); dogI.src = `${R}img/dog-${pose[1]}.webp`; dogI.classList.toggle("low", pose[1] === "sit");
      catI.hidden = st.pet === "dog"; dogI.hidden = !(st.pet === "dog" || st.pet === "both"); potI.src = `${R}img/${st.pot}.webp`;
      scene.dataset.pet = st.pet; scene.setAttribute("aria-label", `${p.ko} 화분과 ${WHO[st.pet]} 그림`);
      $(".rib .v").textContent = p.v === "toxic" ? (st.pet === "unsure" ? "먼저 물어보세요" : st.pet === "both" ? "둘 다 탈나요" : `${WHO[st.pet]}에게 탈나요`) : p.v === "ok" ? "무독성 화분" : p.v === "mixed" ? "원문이 엇갈려요" : "확인 안 된 화분"; $(".rib .o").textContent = OCC[st.for];
      $$("#shelf button").forEach(b => b.setAttribute("aria-pressed", b.dataset.pot === st.pot));
      if (move) { scene.classList.remove("go"); void scene.offsetWidth; scene.classList.add("go"); }
      swap(); const u = new URLSearchParams({ pot: st.pot, pet: st.pet, for: st.for }); if (move) history.replaceState(null, "", "?" + u);
    }
    function shelf() {
      $("#shelf").innerHTML = Object.keys(P).filter(count).sort((a, b) => count(b) - count(a)).map(s => `<button type="button" data-pot="${s}" data-v="${P[s].v}" aria-pressed="false"><b>${esc(P[s].ko)}</b><small>${count(s)}개 답변</small><img src="${R}img/${s}-s.webp" alt="" loading="lazy" width="108" height="112"></button>`).join("");
      $("#shelf").scrollLeft = 0;
    }
    function swap() {
      const p = P[st.pot], look = p.look, fit = oks().filter(s => s !== st.pot && (st.size === "any" || P[s].size === st.size)), first = look && fit.includes(look[0]) ? [look[0]] : [];
      const pick = [...first, ...fit.filter(s => s !== first[0])].slice(0, 3), q = D.q[st.for];
      $("#swh").textContent = p.v === "ok" ? "다른 무독성 화분" : `${p.ko} 대신 ${verb("보낼", "들일")} 화분`;
      $("#swp").textContent = (first.length ? `첫 번째는 ${j(p.ko, "과", "와")} 비슷한 느낌으로 골랐고, 나머지는 ` : "") + "고양이와 개에게 무독성으로 확인된 화분을 같은 질문의 답변에 많이 나온 순서로 골랐습니다.";
      $("#swl").innerHTML = pick.map(s => `<li data-v="ok"><a class="im" href="${R}plant/${s}/" tabindex="-1" aria-hidden="true"><img src="${R}img/${s}.webp" alt="" loading="lazy" width="300" height="400"></a><h3><a href="${R}plant/${s}/">${esc(P[s].ko)}</a></h3>${s === first[0] ? `<p>${esc(look[1])}입니다.</p>` : ""}<p class="small">${count(s) && P[s].g ? `${link(P[s].g, `AI 답변 ${q.n}개 중 ${count(s)}개`)}가 추천했고, ` : "이 질문의 답변에는 없었지만 "}${esc(P[s].src)} 기준 무독성입니다.</p><div class="btns" style="margin-top:8px"><button class="btn line" type="button" data-pot="${s}" style="padding:6px 13px">이 화분으로 바꾸기</button></div></li>`).join("");
    }
    document.addEventListener("click", ev => { const b = ev.target.closest("button[data-pot]"); if (!b) return; st.pot = b.dataset.pot; draw(true); if (b.closest("#swl")) scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth" }); });
    document.addEventListener("change", ev => {
      const { name, value } = ev.target; if (!["pet", "for", "size"].includes(name)) return; st[name] = value;
      if (name === "for") { week(value); shelf(); if (!count(st.pot)) st.pot = $("#shelf button").dataset.pot; }
      name === "size" ? swap() : draw(true);
    });
    $(`input[name="pet"][value="${st.pet}"]`).checked = true; $("#for").value = st.for;
    if (st.for !== "gift") { shelf(); week(st.for); } draw(false); redraw = () => { shelf(); week(st.for); draw(false); };
    const on = $("#shelf [aria-pressed=true]"); if (on) $("#shelf").scrollLeft = on.offsetLeft - 20;
  }

  function tag() {
    const c = $("#tag"), x = c.getContext("2d"), sel = $("#pot"), stt = $("#tagst"); if (has(P, arg.get("pot"))) sel.value = arg.get("pot");
    const btns = ["#save", "#share", "#print"].map(q => $(q)), lock = v => btns.forEach(b => { b.disabled = v; });
    const load = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; }); let run = 0, font;
    const lines = (t, w) => { const out = []; let l = ""; for (const word of t.split(" ")) { const n = l ? l + " " + word : word; if (x.measureText(n).width > w && l) { out.push(l); l = word; } else l = n; } if (l) out.push(l); return out; };
    async function draw() {
      const id = ++run, s = sel.value, p = P[s]; lock(true);
      try { font ||= new FontFace("Song Full", `url(${R}fonts/song-full.woff2)`).load().then(f => document.fonts.add(f)); await font; } catch { /* 글꼴을 못 받으면 기기 명조로 그린다 */ }
      let pot, qr; try { [pot, qr] = await Promise.all([load(`${R}img/${s}.webp`), load(`${R}qr/${s}.png`)]); } catch { if (id !== run) return; x.clearRect(0, 0, c.width, c.height); stt.textContent = "그림을 불러오지 못했습니다. 연결을 확인하고 화분을 다시 고르세요."; return; }
      if (id !== run) return;
      const W = 900, H = 1360, song = n => `${n}px "Song Full","Song Myung",serif`, body = (n, b = 400) => `${b} ${n}px "Gothic A1",sans-serif`, bad = p.v === "toxic", col = bad ? "#c52f4d" : { ok: "#bfe2d0", mixed: "#f0cd62" }[p.v] || "#c6ced4";
      x.clearRect(0, 0, W, H); x.fillStyle = "#fdfcf9"; x.fillRect(0, 0, W, H); x.fillStyle = col; x.fillRect(0, 0, W, 700);
      const k = Math.min(540 / pot.width, 600 / pot.height); x.drawImage(pot, 60, 672 - pot.height * k, pot.width * k, pot.height * k);
      const strip = (t, sx, y0) => { const a = [...t].filter(ch => ch !== " "), step = Math.min(54, 520 / a.length), h = 46 + step * a.length + 50; x.fillStyle = "#fdfcf9"; x.beginPath(); x.moveTo(sx, y0); x.lineTo(sx + 78, y0); x.lineTo(sx + 78, y0 + h); x.lineTo(sx + 39, y0 + h - 26); x.lineTo(sx, y0 + h); x.fill(); x.fillStyle = "#151515"; x.font = song(Math.min(46, step * .9)); x.textAlign = "center"; x.textBaseline = "middle"; a.forEach((ch, i) => x.fillText(ch, sx + 39, y0 + 44 + step * (i + .4))); };
      const m = $("#msg").value.trim(), f = $("#from").value.trim(); if (m) strip(m, 772, 0); if (f) strip(f, 676, 0);
      x.textAlign = "left"; x.textBaseline = "alphabetic"; x.fillStyle = "#17271f"; x.font = song(84); x.fillText(p.ko, 60, 812); x.font = `italic ${body(30)}`; x.fillText(p.sci, 62, 860);
      x.font = song(42); x.fillStyle = bad ? "#b3203f" : "#17271f"; let y = 938; const head = bad ? "고양이와 개가 씹지 않게 두세요" : p.v === "ok" ? "고양이와 개에게 무독성" : p.v === "mixed" ? "안전하다는 원문과 아니라는 원문이 있음" : "고양이와 개에게 안전한지 확인 안 됨"; x.fillText(head, 60, y);
      x.fillStyle = "#17271f"; x.font = body(30); y += 54; const t = bad ? `${p.signs ? `씹었을 때: ${p.signs}. ` : "고양이와 개에게 문제가 되는 식물로 분류되어 있습니다. "}증상이 없어도 동물병원에 전화하고 이 이름표를 보여 주세요.` : p.v === "ok" ? "무독성이라도 많이 뜯어 먹으면 토할 수 있습니다. 토하면 동물병원에 전화하세요." : p.v === "mixed" ? "고양이와 개의 입이 닿지 않는 곳에 두세요. 씹고 토하면 동물병원에 전화하고 이 이름표를 보여 주세요." : "안전하다는 근거를 찾지 못했습니다. 입이 닿지 않는 곳에 두세요.";
      for (const l of lines(t, 780).slice(0, 4)) { x.fillText(l, 60, y); y += 44; }
      x.imageSmoothingEnabled = false; x.drawImage(qr, 60, 1168, 150, 150); x.imageSmoothingEnabled = true; x.font = body(25); x.fillStyle = "#52635a";
      x.fillText("QR코드를 찍으면 이 식물의 설명이 열립니다", 234, 1232); x.fillText(p.src ? `근거: ${p.src}${p.src2 ? ", " + p.src2 : ""}` : "근거: 찾지 못함", 234, 1270); c.setAttribute("aria-label", `${p.ko} 이름표. ${head}. ${t}`); lock(false);
    }
    const blob = () => new Promise(ok => c.toBlob(ok, "image/png")), file = () => `이름표_${P[sel.value].ko}.png`;
    $("#save").addEventListener("click", async () => { const b = await blob(); if (!b) { stt.textContent = "그림을 만들지 못했습니다. 화면을 캡처해 쓰세요."; return; } const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = file(); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); stt.textContent = "그림으로 저장했습니다. 인쇄해 화분에 꽂거나 받는 사람에게 보내세요."; });
    if (navigator.canShare && navigator.canShare({ files: [new File([""], "a.png", { type: "image/png" })] })) { const s = $("#share"); s.hidden = false; s.addEventListener("click", async () => { try { await navigator.share({ files: [new File([await blob()], file(), { type: "image/png" })] }); } catch (er) { if (er.name !== "AbortError") stt.textContent = "보내지 못했습니다. 그림으로 저장한 뒤 보내세요."; } }); }
    $("#print").addEventListener("click", () => print()); sel.addEventListener("change", draw); $("#msg").addEventListener("input", draw); $("#from").addEventListener("input", draw); draw();
  }

  // 최근 주의 답변. 처음 HTML에도 같은 내용이 들어 있다
  function week(k) {
    const q = D.q[k], bad = q.recent.filter(r => r[2].some(s => has(P, s) && P[s].v === "toxic")).length;
    $("#wkh").textContent = q.recent.length ? `${day(D.week)} 주에는 답변 ${q.recent.length}개 중 ${bad}개가 독성 식물을 추천했습니다` : `${day(D.week)} 주에는 받은 답변이 없습니다`;
    $("#wkq").innerHTML = `“${esc(q.text)}”에 대한 답변입니다. 매주 새 측정이 나오면 바뀝니다. ${link(`https://www.genrank.com/ko-kr/q/${q.slug}`, `GenRank의 “${q.text}” 페이지`)}`;
    $("#wkl").innerHTML = q.recent.length ? q.recent.map(([m, pet, ps]) => `<li><span class="small">${esc(m)}${pet ? ", 고양이나 개를 언급함" : ""}</span><p>${ps.filter(s => has(P, s)).map(s => `<a data-v="${P[s].v}" href="${R}plant/${s}/">${esc(P[s].ko)}</a>`).join(" ") || "이 사이트가 판정한 식물은 나오지 않았습니다."}</p></li>`).join("") : "<li>이 질문에는 이번 주 답변이 없습니다. 앞 주까지 센 숫자는 위에 그대로 있습니다.</li>";
  }
  // 새 측정 주가 배포됐는지 확인한다. 늦거나 실패하면 알리고, 화면에 있던 자료를 계속 쓴다
  async function fresh() {
    const f = $("#fresh"), stop = new AbortController(), now = day(D.week); f.textContent = "새 측정이 나왔는지 확인하고 있습니다.";
    const slow = setTimeout(() => { f.textContent = `확인이 늦어지고 있습니다. 먼저 ${now} 주까지 센 자료를 보여 드립니다.`; }, 2500), end = setTimeout(() => stop.abort(), 12000);
    try {
      const r = await fetch(`${R}latest.json`, { cache: "no-cache", signal: stop.signal }); if (!r.ok) throw new Error(r.status);
      const n = await r.json(); if (!n.week || !n.q || !n.n || Object.keys(D.q).some(k => !n.q[k])) throw new Error("빈 응답");
      if (n.week > D.week) { D.week = n.week; D.span = n.span; Object.assign(D.q, n.q); for (const s in P) P[s].n = n.n[s] || {}; redraw(); f.textContent = `새로 나온 ${day(D.week)} 주 답변을 반영했습니다.`; }
      else f.textContent = `${now} 주까지 반영했습니다. 가장 최근 측정입니다.`;
    } catch { f.innerHTML = `새 측정을 불러오지 못했습니다. ${now} 주까지 센 자료를 보여 드립니다. <button type="button">다시 확인</button>`; $("button", f).addEventListener("click", fresh); }
    clearTimeout(slow); clearTimeout(end);
  }

  // 받은 답변 검사: 이름과 다른 이름을 긴 것부터 찾는다. 글은 브라우저 밖으로 나가지 않는다
  function paste() {
    const VAGUE = { "돈나무": "금전수와 파키라를 함께 부르는 이름입니다. 둘 다 고양이에게 문제가 될 수 있으니 학명을 확인하세요.", "고무나무": "여러 종을 묶어 부르는 이름입니다. 뱅갈고무나무, 떡갈고무나무, 인도고무나무, 벤자민고무나무는 모두 독성입니다.", "드라세나": "여러 종을 묶어 부르는 이름입니다. 행운목, 산세베리아, 개운죽이 여기에 들고 모두 독성입니다." };
    const LILY = { ko: "백합", v: "toxic", text: "ASPCA는 백합이 고양이에게 신부전을 일으킬 수 있다고 적었습니다. 개에게는 무독성으로 분류했습니다. 고양이가 있는 집에는 꽃다발로도 보내지 마세요.", url: "https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/lily" };
    const names = new Map([["백합", "lily"], ["돈나무", "?돈나무"], ["고무나무", "?고무나무"], ["드라세나", "?드라세나"]]);
    for (const s in P) for (const n of [P[s].ko, ...P[s].aka]) if (!/[()]/.test(n)) { names.set(n.toLowerCase(), s); if (/[가-힣](나무|야자|고사리)$/.test(n)) names.set(n.replace(/\s?(고무나무|나무|야자|고사리)$/, " $1"), s); }
    const keys = [...names.keys()].sort((x, y) => y.length - x.length).map(n => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    const find = new RegExp(keys.join("|"), "gi"), box = $("#txt"), intro = [$("#resh").textContent, $("#rest").textContent];
    function draw() {
      const t = box.value, hit = new Map(); let html = "", at = 0;
      for (const m of t.matchAll(find)) { if (m[0].length < 3 && /[가-힣]/.test(t[m.index - 1] || "")) continue;   // 다른 낱말의 일부인 두 글자는 뺀다
        const id = names.get(m[0].toLowerCase()), v = id === "lily" ? "toxic" : id[0] === "?" ? "unknown" : P[id].v; hit.set(id, v); html += esc(t.slice(at, m.index)) + `<mark data-v="${v}">${esc(m[0])}</mark>`; at = m.index + m[0].length; }
      const ids = [...hit.keys()], of = v => ids.filter(i => hit.get(i) === v), bad = of("toxic"), ok = of("ok"), rest = [...of("mixed"), ...of("unknown")], mark = $("#marked");
      mark.hidden = !ids.length; mark.innerHTML = html + esc(t.slice(at)); $("#reask").hidden = !(bad.length + rest.length); $("#resl").innerHTML = "";
      if (!t.trim()) { $("#resh").textContent = intro[0]; $("#rest").textContent = intro[1]; return; }
      if (!ids.length) { $("#resh").textContent = "아는 식물 이름을 찾지 못했습니다"; $("#rest").innerHTML = `한글 이름으로 적혀 있는지 확인해 주세요. 안전하다는 뜻이 아닙니다. ${link(`${R}plants/`, "찾을 수 있는 식물 보기")}`; return; }
      $("#resh").textContent = bad.length ? `찾은 식물 ${ids.length}종 중 ${bad.length}종은 씹으면 탈이 납니다` : rest.length ? `찾은 식물 ${ids.length}종 중 ${rest.length}종은 안전한지 알 수 없습니다` : `찾은 식물 ${ids.length}종은 모두 무독성입니다`;
      $("#rest").textContent = "무독성이라도 많이 뜯어 먹으면 토할 수 있습니다. 여기서 짚지 않은 식물은 확인하지 못한 것입니다.";
      const tagOf = (v, w) => `<span class="mk1" data-v="${v}">${w}</span>`;
      $("#resl").innerHTML = [...bad, ...rest, ...ok].map(i => {
        if (i === "lily") return `<li><b>백합${tagOf("toxic", "고양이에게 독성")}</b>${esc(LILY.text)} ${link(LILY.url, "ASPCA 원문")}</li>`;
        if (i[0] === "?") return `<li><b>${esc(i.slice(1))}${tagOf("unknown", "이름만으로 알 수 없음")}</b>${esc(VAGUE[i.slice(1)])}</li>`;
        const p = P[i], alt = p.v !== "ok" && p.look ? ` 대신 ${link(`${R}plant/${p.look[0]}/`, P[p.look[0]].ko)}: ${esc(p.look[1])}.` : "";
        return `<li><b>${link(`${R}plant/${i}/`, p.ko)}${tagOf(p.v, { toxic: "독성", ok: "무독성", mixed: "원문이 엇갈림", unknown: "확인 안 됨" }[p.v])}</b>${p.v === "toxic" ? esc(hurt(p, "고양이나 개")) : p.v === "ok" ? `${esc(p.src)} 기준.` : esc(p.note)}${alt}</li>`; }).join("");
      const no = [...bad, ...rest].map(i => i === "lily" ? "백합" : i[0] === "?" ? i.slice(1) : P[i].ko);
      $("#reaskt").textContent = `화분을 받을 집에 고양이나 개가 있을 수 있어. ${no.join(", ")} 말고, 고양이와 개가 씹어도 독성이 없는 식물만 다시 추천해 줘. 식물마다 학명과 근거가 되는 자료 주소도 알려 줘.`;
    }
    $$("[data-sample]").forEach(b => b.addEventListener("click", () => { box.value = b.dataset.sample; draw(); }));
    box.addEventListener("input", draw); draw();
  }

  function chewed() {
    const sel = $("#pot"), mine = store.get().filter(s => has(P, s)); sel.value = has(P, arg.get("pot")) ? arg.get("pot") : "";
    if (mine.length) { const g = document.createElement("optgroup"); g.label = "우리 집 화분"; mine.forEach(s => g.append(new Option(P[s].ko, s))); sel.insertBefore(g, sel.children[1]); if (has(P, arg.get("pot"))) sel.value = arg.get("pot"); }
    function draw() {
      const pick = val("who"), who = pick || "고양이나 개", p = P[sel.value], t = $("#time").value, amt = val("amt"), kg = parseFloat($("#kg").value), sym = $$('input[name="sym"]:checked').map(i => i.value), L = [];
      L.push(`${pick ? j(pick, "이", "가") + " " : ""}${p ? `${j(p.ko, "을", "를")} 씹었습니다. 학명은 ${p.sci}입니다.` : "화분을 씹었습니다. 어떤 식물인지는 모릅니다."}`);
      if (t) { const [h, m] = t.split(":").map(Number); L.push(`씹은 시각은 ${h < 12 ? "오전" : "오후"} ${h % 12 || 12}시${m ? ` ${m}분` : ""}쯤입니다.`); }
      if (amt) L.push(`${amt} 먹은 것 같습니다.`); if (kg > 0) L.push(`몸무게는 ${kg}kg입니다.`);
      const seen = sym.filter(v => v !== "아직 없음"); if (seen.length) L.push(`지금 보이는 증상: ${seen.join(", ")}.`); else if (sym.length) L.push("아직 눈에 띄는 증상은 없습니다."); const did = val("did"); if (did) L.push(did === "yes" ? "집에서 먹인 것이 있어 함께 말씀드리겠습니다." : "집에서 따로 먹인 것은 없습니다."); L.push("지금 가도 될까요?");
      $("#out").textContent = L.join("\n"); $("#sms").href = `sms:?&body=${encodeURIComponent(L.join("\n"))}`;
      $("#outn").innerHTML = !p ? "잎과 화분 전체가 보이게 사진을 찍어 가세요." : p.v === "toxic" ? `${esc(hurt(p, who))} <a href="${esc(p.url)}">원문</a>` : p.v === "ok" ? `${esc(p.src)} 기준 무독성이지만 토하거나 처지면 전화하세요. <a href="${esc(p.url)}">원문</a>` : p.v === "mixed" ? `${esc(p.note)} <a href="${esc(p.url)}">원문</a>` : "독성 여부가 확인되지 않은 식물입니다. 독성이 있다고 생각하고 전화하세요.";
    }
    document.addEventListener("input", draw); document.addEventListener("change", draw); draw();
  }
})();
