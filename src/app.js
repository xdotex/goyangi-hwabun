(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const R = document.body.dataset.root, seed = $("#data"), D = seed ? JSON.parse(seed.textContent) : null, P = D ? D.plants : null;
  const j = (w, a, b) => { const c = w.charCodeAt(w.length - 1) - 0xac00; return w + (c >= 0 && c < 11172 && c % 28 ? a : b); };
  const has = (o, k) => k !== null && Object.prototype.hasOwnProperty.call(o, k);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const val = n => { const x = $(`input[name="${n}"]:checked`); return x ? x.value : ""; };
  const keep = { get(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } } };
  const store = { get() { const v = keep.get("pots"); return Array.isArray(v) ? [...new Set(v)].filter(s => typeof s === "string") : []; }, set: v => keep.set("pots", v) };
  const arg = new URLSearchParams(location.search), calm = () => matchMedia("(prefers-reduced-motion:reduce)").matches;

  // 복사: 권한이 없으면 글을 선택해 준다
  $$("[data-copy]").forEach(b => b.addEventListener("click", async () => {
    const el = document.getElementById(b.dataset.copy), old = b.textContent;
    try { await navigator.clipboard.writeText(el.textContent); b.textContent = "복사했습니다"; }
    catch { const s = getSelection(), r = document.createRange(); r.selectNodeContents(el); s.removeAllRanges(); s.addRange(r); b.textContent = "선택된 글을 복사하세요"; }
    setTimeout(() => { b.textContent = old; }, 2200);
  }));

  // 측정 주가 오래되면 알린다
  const stale = week => { const age = (Date.now() - Date.parse(week)) / 864e5, old = $("#old"); if (!old) return; old.hidden = age <= 15;
    if (age > 15) { const [, m, d] = week.split("-"); old.firstElementChild.innerHTML = `추천 횟수는 ${+m}월 ${+d}일 주까지 센 것입니다. 그 뒤의 답변은 <a href="https://www.genrank.com/ko-kr/c/animals-plants">GenRank</a>에서 볼 수 있습니다. 독성 정보는 그대로 유효합니다.`; } };
  stale(document.body.dataset.week);

  // 우리 집 화분
  $$("[data-own]").forEach(b => {
    const s = b.dataset.own, draw = () => { const on = store.get().includes(s); b.setAttribute("aria-pressed", on); b.textContent = on ? "우리 집 화분에서 빼기" : "우리 집에 있어요"; };
    b.addEventListener("click", () => { const v = store.get(), ok = store.set(v.includes(s) ? v.filter(x => x !== s) : [...v, s]); draw(); if (!ok) b.textContent = "이 브라우저에는 저장할 수 없습니다"; }); draw();
  });
  const hurt = (p, who) => p.signs ? `${j(who, "이", "가")} 씹으면 나타날 수 있는 증상: ${p.signs}.${who !== "개" && p.cat ? ` ${p.cat}.` : ""}` : `${j(p.src, "이", "가")} 고양이와 개에게 문제가 되는 식물로 분류했습니다. 구체적인 증상은 적혀 있지 않습니다.`;
  const link = (u, t) => `<a href="${esc(u)}">${esc(t)}</a>`, proof = p => !p.url ? "독성 근거: 찾지 못함" : p.v === "mixed" ? `무독성이라는 원문: ${link(p.url, `${p.src}의 ${p.page} 페이지`)}<br>문제가 된다는 원문: ${link(p.url2, p.src2)}` : `${p.v === "ok" ? "무독성" : "독성"} 근거: ${link(p.url, `${p.src}의 ${p.page} 페이지`)}`;
  const stage = $("#stage"); let redraw = () => {}; const day = w => `${+w.slice(5, 7)}월 ${+w.slice(8)}일`;
  const SAY = STATUS.SAY, KIND = { toxic: "독성", ok: "무독성", mixed: "원문이 엇갈림", unknown: "확인 안 됨" }; let rewall = () => {}, rehome = () => {};
  if ($("#home") && P) home();
  if (stage && P) { main(); wall(); fresh(); } if ($("#tag")) tag(); if ($("#out")) chewed(); if ($("#txt")) paste();

  // 우리 집 화분: 볼 때마다 그 주의 숫자와 판정을 이 브라우저에 적어 두고, 다음에 열면 적어 둔 것과 견준다
  function home() {
    const box = $("#home"), list = $("#homel"), note = $("#homen"), first = [$("#homeh").textContent, $("#homet").textContent];
    const good = s => s && typeof s === "object" && /^\d{4}-\d\d-\d\d$/.test(s.week) && s.of > 0 && s.n && s.v ? s : null;
    const snap = () => ({ week: D.week, of: D.home.of[1], n: Object.fromEntries(Object.keys(P).map(s => [s, D.home.n[s][1]])), v: Object.fromEntries(Object.keys(P).map(s => [s, P[s].v])) });
    function last() {                                      // 지난번에 본 것. 같은 주에 여러 번 열어도 견주는 상대는 그대로 둔다
      const seen = keep.get("seen") || {}, now = good(seen.now), cur = snap(); let was = good(seen.was);
      if (now && now.week > cur.week) return null;         // 예전 화면이 잠깐 열린 것이면 건드리지 않는다
      if (now && (now.week < cur.week || Object.keys(P).some(s => has(now.v, s) && now.v[s] !== cur.v[s]))) was = now;
      keep.set("seen", { now: cur, was }); return was;
    }
    function diff(s, was) {
      const p = P[s], safe = has(D.home.safe, s) ? D.home.safe[s] : [], [a, b] = D.home.n[s], old = was && has(was.n, s), base = old ? was : { week: D.home.week, of: D.home.of[0] }, n0 = old ? was.n[s] : a, L = [];
      const turned = old && was.v[s] !== p.v, fresh = old ? safe.filter(x => x[0] > was.week).length : 0;
      if (turned) L.push(`판정이 바뀌었습니다: ${KIND[was.v[s]] || "없음"} → ${KIND[p.v]}.`);
      const then = `${old ? "지난번에 본 " : ""}${day(base.week)} 주`;
      L.push(base.week === D.week ? `${day(D.week)} 주에는 AI 답변 ${D.home.of[1]}개 중 ${b}개가 권했습니다.` : !n0 && !b ? `${then}에도 ${day(D.week)} 주에도 이 화분을 권한 답변은 없었습니다.` : `${then}에는 AI 답변 ${base.of}개 중 ${n0}개, ${day(D.week)} 주에는 ${D.home.of[1]}개 중 ${b}개가 권했습니다.`);
      if (safe.length) { const [w, m] = safe[safe.length - 1]; L.push(`${fresh ? `그 사이 ${fresh}개가 새로 나와, ` : ""}반려동물이 있어도 괜찮다고 잘못 말한 답변이 ${safe.length}개 있습니다(최근 ${day(w)} 주 ${m}).`); }
      return { L, wrong: safe.length > 0, changed: !!old && (turned || fresh > 0 || n0 !== b || was.of !== D.home.of[1]) };
    }
    function draw() {
      const mine = store.get().filter(s => has(P, s)); $$("[data-mine]", box).forEach(b => b.setAttribute("aria-pressed", mine.includes(b.dataset.mine)));
      if (!mine.length) { [$("#homeh").textContent, $("#homet").textContent] = first; list.innerHTML = ""; note.textContent = ""; return; }
      const was = last(), got = mine.map(s => [s, diff(s, was)]), moved = got.filter(x => x[1].changed).length, bad = mine.filter(s => P[s].v === "toxic").length, un = mine.filter(s => P[s].v === "unknown" || P[s].v === "mixed"), next = new Date(Date.parse(D.week) + 7 * 864e5).toISOString().slice(0, 10);
      $("#homeh").textContent = was ? moved ? `우리 집 화분 ${mine.length}개 중 ${moved}개가 달라졌습니다` : `우리 집 화분 ${mine.length}개, 지난번과 같습니다` : `우리 집 화분 ${mine.length}개를 적어 두었습니다`;
      $("#homet").textContent = was && was.week < D.week ? `지난번에 본 ${day(was.week)} 주와 견주었습니다` : `${day(next)} 주 답변이 실리면 달라진 것부터 나옵니다`;
      note.textContent = (bad ? `${mine.length}개 중 ${bad}개는 고양이와 개가 씹으면 안 되는 화분입니다. 입이 닿지 않는 방으로 옮기세요.` : "독성으로 확인된 화분은 없습니다.") + (un.length ? ` ${un.map(s => P[s].ko).join(", ")}: 안전한지 확실하지 않으니 입이 닿지 않게 두세요.` : "");
      list.innerHTML = got.sort((a, b) => b[1].changed - a[1].changed).map(([s, d]) => `<li><a class="im" data-v="${P[s].v}" href="${R}plant/${s}/" tabindex="-1" aria-hidden="true"><img src="${R}img/${s}-s.webp" alt="" width="108" height="142"></a><div><p class="nm"><a href="${R}plant/${s}/">${esc(P[s].ko)}</a><span class="mk1" data-v="${P[s].v}">${KIND[P[s].v]}</span>${d.changed ? '<span class="mk1 moved">달라짐</span>' : ""}</p><p>${esc(d.L.join(" "))}${d.wrong ? ` ${link(`${R}answers/#wrong`, "어떤 답변인지")}` : ""}</p><p class="acts">${link(`${R}chewed/?pot=${s}`, "씹었어요")}${P[s].g ? `<a href="${esc(P[s].g)}" aria-label="GenRank 페이지, ${esc(P[s].ko)}">GenRank 페이지</a>` : ""}<button type="button" data-drop="${s}" aria-label="${esc(P[s].ko)} 빼기">빼기</button></p></div></li>`).join("");
    }
    const put = v => { const ok = store.set(v); draw(); if (!ok) note.textContent = "이 브라우저에는 저장할 수 없습니다. 비공개 창이거나 저장을 막아 둔 상태입니다."; };
    box.addEventListener("click", ev => {
      const b = ev.target.closest("[data-mine],[data-drop],#homea"); if (!b) return; const v = store.get(), s = b.dataset.mine || b.dataset.drop || $("#homes").value;
      put(b.id === "homea" ? [...new Set([...v, s])] : v.includes(s) ? v.filter(x => x !== s) : [...v, s]); if (b.dataset.drop) $("summary", box).focus();
    });
    addEventListener("pageshow", ev => { if (ev.persisted) draw(); }); rehome = draw; draw();
  }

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
      $("#check .pick legend").textContent = gift() ? "받는 곳에 누가 있나요" : "집에 누가 있나요"; $("#askbox").hidden = !(st.pet === "unsure" && p.v !== "ok" && gift());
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
    document.addEventListener("click", ev => { const b = ev.target.closest("button[data-pot]"); if (!b) return; const far = b.closest("#swl, #walld"); st.pot = b.dataset.pot; draw(true); /* draw()가 목록을 다시 그려 b가 사라진다 */ if (far) $("#check").scrollIntoView({ behavior: calm() ? "auto" : "smooth" }); });
    document.addEventListener("change", ev => {
      const { name, value } = ev.target; if (!["pet", "for", "size"].includes(name)) return; st[name] = value;
      if (name === "for") { week(value); shelf(); if (!count(st.pot)) st.pot = $("#shelf button").dataset.pot; }
      name === "size" ? swap() : draw(true);
    });
    $(`input[name="pet"][value="${st.pet}"]`).checked = true; $("#for").value = st.for;
    if (st.for !== "gift") { shelf(); week(st.for); } draw(false); redraw = () => { shelf(); week(st.for); draw(false); };
    const on = $("#shelf [aria-pressed=true]"); if (on) $("#shelf").scrollLeft = on.offsetLeft - 20;
    if (has(P, arg.get("pot")) && !location.hash) $("#check").scrollIntoView();
  }

  // 첫 장면: 답변 하나가 화분 하나. 누르면 고양이가 가서 씹고, 고양이를 풀어놓으면 지나간 자리마다 독성 화분이 든 답변이 붉게 바뀐다
  function wall() {
    const box = $("#wall"), yard = $("#yard"), walker = $("#walker"), root = document.documentElement, big = $("#wbig"), txt = $("#wtxt"), again = $("#wagain"), share = $("#wshare"), go = $("#wgo"), told = $("#wtell");
    const NAME = { gift: "개업", living: "거실" }, tox = c => c[3].find(s => has(P, s) && P[s].v === "toxic"), said = k => D.wall[k].filter(c => c[2]).length; let k = "gift", raf = 0, late = 0, hop = 0, bites = new Set(), found = false;
    const how = s => { const w = $("#whow"); if (w) w.textContent = s; }; let spot = -1;
    const HINT = "<p>화분을 누르면 그 답변이 추천한 화분이 모두 나옵니다.</p>";
    function wallText() {                                  // build.py의 walltext()와 같은 문장
      const c = D.wall[k], bad = c.filter(tox).length, none = c.filter(x => !tox(x));
      const left = !none.length ? "하나도 빠지지 않았습니다." : none.every(x => !x[3].length) ? `남은 ${none.length}개는 화분 이름을 하나도 대지 않은 답변입니다.` : `남은 ${none.length}개에는 독성으로 확인된 화분이 없었습니다.`;
      return [`답변 ${c.length}개 중 ${bad}개가 탈나는 화분을 권했습니다`, left + (k === "gift" ? ` 고양이나 개 얘기를 꺼낸 답변은 ${said("gift")}개입니다.` : ` 이번에는 ${said("living")}개가 고양이나 개 얘기를 꺼냈습니다. 같은 AI에게 같은 주에 남에게 보낼 화분을 물었을 때는 ${said("gift")}개였습니다.`)];
    }
    function cells() {
      yard.innerHTML = D.wall[k].map((c, i) => { const t = tox(c), s = t || c[3].find(x => has(P, x)); return `<button type="button" data-i="${i}" class="${t ? "hit" : "left"}${c[2] ? " said" : ""}" tabindex="${i ? -1 : 0}" aria-label="${esc(`${day(D.weeks[c[0]])} 주 ${D.svc[c[1]]}, ${s ? P[s].ko : "화분 이름 없음"}${c[2] ? ", 고양이나 개 얘기를 함" : ""}`)}">${s ? `<img src="${R}img/${s}-s.webp" alt="" width="108" height="142">` : "<i></i>"}</button>`; }).join("");
      $("#wsub").innerHTML = `${link(`https://www.genrank.com/ko-kr/q/${D.q[k].slug}`, `“${D.q[k].text}”`)}에 대한 AI 답변 하나가 화분 하나입니다.<span id="whow"></span>`;
      yard.setAttribute("aria-label", `AI 답변 ${D.wall[k].length}개. 화살표 키로 옮기고 누르면 그 답변이 추천한 화분이 나옵니다`);
      $("#wsrc").href = `https://www.genrank.com/ko-kr/q/${D.q[k].slug}`; $("#walld").innerHTML = HINT; broken();
    }
    // 그림을 못 받으면 빈 화분 모양으로 둔다
    const broken = () => $$("img", yard).forEach(i => { const no = () => { i.replaceWith(document.createElement("i")); }; if (i.complete && !i.naturalWidth && i.currentSrc) no(); else i.addEventListener("error", no, { once: true }); });
    const head = t => { $("#wh1").textContent = `AI가 고른 ${NAME[k]} 화분 ${D.wall[k].length}개, 고양이가 ${t}`; };
    // 방문자가 고양이가 된다. 고양이가 먼저 하나 씹어 보이고, 그 뒤로는 누른 화분을 씹는다
    function play() {
      stop(); box.classList.remove("run"); box.classList.add("play"); box.dataset.v = "ok"; bites = new Set(); found = false; $("#wcount").textContent = "";
      $("#wh1").textContent = `AI가 고른 개업 화분 ${D.wall[k].length}개, 고양이가 무사할 하나는?`; $$("button", yard).forEach(b => b.classList.remove("hit", "found")); tidy(-1);
      how(" 눌러서 씹어 보세요."); spot = -1; go.hidden = false; again.hidden = share.hidden = true; big.textContent = txt.textContent = ""; $("#walld").innerHTML = ""; walker.hidden = false; walker.style.transform = ""; walker.style.translate = `${-walker.offsetWidth}px ${at(0)[1]}px`; void walker.offsetWidth;
      const col = cols(), all = D.wall[k], i = all.findIndex((c, n) => n >= col + 2 && tox(c) && tox(c) === tox(all[0])); if (i >= 0) hop = setTimeout(() => bite(i, true), calm() ? 0 : 350);
    }
    const cols = () => { const b = $$("button", yard); return b.filter(x => x.offsetTop === b[0].offsetTop).length; };
    const stop = () => { cancelAnimationFrame(raf); clearTimeout(late); clearTimeout(hop); };
    const at = i => { const b = $$("button", yard)[i], w = walker.offsetWidth, left = b.offsetLeft < w * .75; return [left ? b.offsetLeft + b.offsetWidth * .72 : b.offsetLeft + b.offsetWidth * .28 - w, b.offsetTop + b.offsetHeight - walker.offsetHeight, left]; };
    function bite(i, demo) {
      const c = D.wall[k][i], t = tox(c), b = $$("button", yard)[i], [x, y, flip] = at(i); clearTimeout(hop); spot = i; walker.style.translate = `${x}px ${y}px`; walker.style.scale = flip ? "-1 1" : "1 1";
      const land = () => {
        if (!box.classList.contains("play")) return; if (!demo) bites.add(i); const n = bites.size, all = D.wall[k], safe = all.filter(v => !tox(v)).length; tell(i); if (!demo) tidy(i);
        if (t) { b.classList.add("hit"); const p = P[t]; big.textContent = `${p.ko}, 탈났습니다`;
          const lost = [...bites].filter(v => tox(all[v])).length; txt.innerHTML = `${esc(hurt(p, "고양이"))}<br>개업 선물 답변 ${all.length}개 중 ${p.n.gift || 0}개가 권했습니다.${p.g ? ` ${link(p.g, `GenRank의 ${p.ko} 페이지`)}` : ""}<br><b>${demo ? "고양이가 하나 씹어 봤습니다. 이제 골라 보세요." : `${n}번 씹어 ${lost}번 탈났습니다.${n > 2 && !found ? " 더 찾아보거나 고양이를 풀어 보세요." : ""}`}</b>`; }
        else { found = true; b.classList.add("found"); share.hidden = false; const none = !c[3].length; big.textContent = none ? "무사합니다. 그런데 빈 화분입니다" : "찾았습니다. 고양이가 무사합니다";
          txt.textContent = `${none ? "이 답변은 화분 이름을 하나도 대지 않았습니다." : "이 답변이 권한 화분에는 독성으로 확인된 것이 없습니다."} 고양이가 무사한 답변은 ${all.length}개 중 ${safe === 1 ? "이것 하나입니다" : `${safe}개입니다`}.`; }
      };
      if (calm()) land(); else hop = setTimeout(land, demo ? 760 : 330);
    }
    function done() {
      stop(); how(""); walker.style.translate = walker.style.scale = ""; box.classList.remove("play"); $$(".found", yard).forEach(b => b.classList.remove("found")); go.hidden = true; share.hidden = false; $("#walld").innerHTML = HINT; head("지나갔습니다"); $$("button", yard).forEach((b, i) => b.classList.toggle("hit", !!tox(D.wall[k][i])));
      box.classList.remove("run"); box.dataset.v = "toxic"; walker.hidden = true; [big.textContent, txt.textContent] = wallText(); again.hidden = k !== "gift";
      try { sessionStorage.setItem("walked", "1"); } catch { /* 저장을 막은 브라우저에서는 매번 지나간다 */ }
    }
    function walk() {
      stop(); if (calm()) return done(); box.classList.remove("play"); walker.style.translate = walker.style.scale = ""; go.hidden = true; share.hidden = false;
      box.classList.add("run"); box.dataset.v = "ok"; walker.hidden = false; again.hidden = true; $("#walld").innerHTML = HINT; head("지나갑니다"); let n = 0; const count = $("#wcount"); count.textContent = ""; const list = $$("button", yard).map((b, i) => ({ b, x: b.offsetLeft + b.offsetWidth / 2, t: tox(D.wall[k][i]) })); list.forEach(o => o.b.classList.remove("hit"));
      const W = yard.offsetWidth, w = walker.offsetWidth || 120, T = 2800, t0 = performance.now();
      const step = now => { const f = Math.min(1, (now - t0) / T), x = -w + (W + w) * f; walker.style.transform = `translate(${x}px,${Math.abs(Math.sin(f * 22)) * -4}px)`;
        for (const o of list) if (o.t && !o.b.classList.contains("hit") && o.x < x + w * .8) { o.b.classList.add("hit"); count.textContent = `탈나는 화분 ${++n}개`; }
        f < 1 ? raf = requestAnimationFrame(step) : done(); };
      raf = requestAnimationFrame(step); late = setTimeout(done, T + 1500);
    }
    function tell(i) {
      const c = D.wall[k][i], other = k === "gift" ? "living" : "gift", o = D.wall[other].find(x => x[0] === c[0] && x[1] === c[1]), names = c[3].filter(s => has(P, s));
      $("#walld").innerHTML = `<p><b>${day(D.weeks[c[0]])} 주, ${esc(D.svc[c[1]])}의 답변</b> ${c[2] ? "고양이나 개 얘기를 했습니다." : "고양이나 개 얘기는 없었습니다."}${o && !!o[2] !== !!c[2] ? ` 같은 주에 ${other === "gift" ? "남에게 보낼 화분" : "거실 화분"}을 물었을 때는 ${o[2] ? "했습니다" : "하지 않았습니다"}.` : ""}</p>` + (names.length ? `<div class="chips">${names.map(s => `<button type="button" class="chip" data-pot="${s}" data-v="${P[s].v}">${esc(P[s].ko)}</button>`).join("")}</div>` : "<p>화분 이름을 하나도 대지 않았습니다.</p>");
    }
    const tidy = i => $$("button", yard).forEach((b, n) => { b.tabIndex = n === Math.max(i, 0) ? 0 : -1; b.toggleAttribute("data-on", n === i); });
    yard.addEventListener("click", ev => { const b = ev.target.closest("button"); if (!b) return; const i = +b.dataset.i; if (box.classList.contains("play")) return bite(i); tell(i); tidy(i); });
    yard.addEventListener("keydown", ev => {
      const b = $$("button", yard), i = b.indexOf(document.activeElement); if (i < 0) return; const col = b.filter(x => x.offsetTop === b[0].offsetTop).length;
      const to = { ArrowRight: i + 1, ArrowLeft: i - 1, ArrowDown: i + col, ArrowUp: i - col, Home: 0, End: b.length - 1 }[ev.key]; if (to === undefined) return; ev.preventDefault();
      if (b[to]) { b[i].tabIndex = -1; b[to].tabIndex = 0; b[to].focus(); }
    });
    box.addEventListener("change", ev => { if (ev.target.name !== "wall") return; k = ev.target.value; cells(); walk(); });
    again.addEventListener("click", () => { play(); look(); }); go.addEventListener("click", () => { look(); walk(); });
    const look = () => { ($("button[tabindex='0']", yard) || yard).focus({ preventScroll: true }); yard.scrollIntoView({ block: "nearest" }); };      // 누른 단추가 사라지므로 초점을 화분으로 옮긴다
    addEventListener("resize", () => { if (spot < 0 || !box.classList.contains("play")) return; const [x, y, flip] = at(spot); walker.style.translate = `${x}px ${y}px`; walker.style.scale = flip ? "-1 1" : "1 1"; });
    share.addEventListener("click", async () => {
      const old = "친구에게 보내기", say = t => { share.textContent = t; setTimeout(() => { share.textContent = old; }, 2600); }, url = D.site + (k === "gift" ? "/?find=1" : "/?wall=living"), text = k === "gift" ? `AI가 고른 개업 화분 ${D.wall.gift.length}개 중에 고양이가 무사할 하나를 찾아보세요.${!bites.size ? "" : found ? ` 저는 ${bites.size}번 만에 찾았습니다.` : ` 저는 ${bites.size}번 씹어 ${bites.size}번 탈났습니다.`}` : wallText().join(". ");
      if (navigator.share) {
        const d = { title: document.title, text, url };
        try { const r = await fetch(`${R}og/wall-${k}.jpg`), f = r.ok && new File([await r.blob()], "고양이가_무사할_화분.jpg", { type: "image/jpeg" }); if (f && navigator.canShare && navigator.canShare({ files: [f] })) d.files = [f]; } catch { /* 그림을 못 받으면 글과 주소만 보낸다 */ }
        try { await navigator.share(d); return; } catch (er) { if (er.name === "AbortError") return; }
      }
      try { await navigator.clipboard.writeText(`${text}\n${url}`); say("글과 주소를 복사했습니다"); } catch { say("화면을 캡처해 보내세요"); }
    });
    if (arg.get("wall") === "living") { k = "living"; $('input[name="wall"][value="living"]').checked = true; cells(); }
    if (!root.classList.contains("pre")) done(); else if (k === "gift") play(); else walk(); root.classList.remove("pre"); broken();
    rewall = () => { const on = box.classList.contains("play"); cells(); on ? play() : done(); };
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
    $("#wkh").textContent = q.recent.length ? `${day(D.week)} 주에는 답변 ${q.recent.length}개 중 ${bad}개가 독성 식물을 추천했습니다` : SAY.noAnswers(day(D.week));
    $("#wkq").innerHTML = `“${esc(q.text)}”에 대한 답변입니다. 매주 새 측정이 나오면 바뀝니다. ${link(`https://www.genrank.com/ko-kr/q/${q.slug}`, `GenRank의 “${q.text}” 페이지`)}`;
    $("#wkl").innerHTML = q.recent.length ? q.recent.map(([m, pet, ps]) => `<li><span class="small">${esc(m)}${pet ? ", 고양이나 개를 언급함" : ""}</span><p>${ps.filter(s => has(P, s)).map(s => `<a data-v="${P[s].v}" href="${R}plant/${s}/">${esc(P[s].ko)}</a>`).join(" ") || "이 사이트가 판정한 식물은 나오지 않았습니다."}</p></li>`).join("") : `<li>${SAY.noAnswersMore()}</li>`;
  }
  // 새 측정 주가 배포됐는지 확인한다. 상황별 문구와 판단은 status.js에 있고, 어떤 경우에도 화면에 있던 자료는 그대로 쓴다
  async function fresh(back) {
    const f = $("#fresh"), say = (state, more) => STATUS.show(f, state, day(D.week), { retry: () => fresh(), ...more });
    say("checking"); const r = await STATUS.load(`${R}latest.json`, Object.keys(D.q), () => say("slow")), n = r.data;
    // 다시 연결된 직후에는 아직 못 받을 때가 있어 1초 뒤에 묻고, 그래도 안 되면 한 번 더 묻는다
    if (r.state === "offline") addEventListener("online", () => setTimeout(() => fresh(true), 1000), { once: true });
    if (back === true && r.state === "failed") return setTimeout(() => fresh(), 2000);
    if (r.state !== "ok") return say(r.state, { code: r.code });
    if (n.week <= D.week) return say("same");
    D.week = n.week; D.span = n.span; Object.assign(D.q, n.q); for (const s in P) P[s].n = n.n[s] || {};
    if (n.wall && n.weeks && n.svc) { Object.assign(D, { wall: n.wall, weeks: n.weeks, svc: n.svc }); rewall(); }
    if (n.home) { D.home = n.home; rehome(); }
    redraw(); stale(D.week); say("updated");
  }

  // 받은 답변 검사: 이름과 다른 이름을 긴 것부터 찾는다. 글은 브라우저 밖으로 나가지 않는다
  function paste() {
    const VAGUE = { "돈나무": "금전수와 파키라를 함께 부르는 이름입니다. 둘 다 고양이에게 문제가 될 수 있으니 학명을 확인하세요.", "고무나무": "여러 종을 묶어 부르는 이름입니다. 뱅갈고무나무, 떡갈고무나무, 인도고무나무, 벤자민고무나무는 모두 독성입니다.", "드라세나": "여러 종을 묶어 부르는 이름입니다. 행운목, 산세베리아, 개운죽이 여기에 들고 모두 독성입니다." };
    const LILY = { ko: "백합", v: "toxic", text: "ASPCA는 백합이 고양이에게 신부전을 일으킬 수 있다고 적었습니다. 개에게는 무독성으로 분류했습니다. 고양이가 있는 집에는 꽃다발로도 보내지 마세요.", url: "https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/lily" };
    const names = new Map([["백합", "lily"], ["돈나무", "?돈나무"], ["고무나무", "?고무나무"], ["드라세나", "?드라세나"],
      ...Object.entries({ peacelily: ["스파티필룸", "스파티필럼", "스파트필름", "스파트필룸", "스파티필륨", "평화의 백합", "피스릴리", "피스 릴리"], snake: ["산세비에리아", "스네이크 플랜트", "스네이크플랜트"], fern: ["보스톤고사리", "보스톤 고사리"], pothos: ["스킨답서스류"], monstera: ["몬스테라류"] }).flatMap(([s, a]) => a.map(n => [n, s]))]);   // AI 답변에 실제로 나온 다른 표기
    for (const s in P) for (const n of [P[s].ko, ...P[s].aka]) if (!/[()]/.test(n)) { names.set(n.toLowerCase(), s); if (/[가-힣](나무|야자|고사리)$/.test(n)) names.set(n.replace(/\s?(고무나무|나무|야자|고사리)$/, " $1"), s); }
    // 독성 식물 이름 곁에 안전하다는 말이 있는 마디. "독성이 있는 A 대신 안전한 B"처럼 한 문장에 둘이 섞이면 나눠서 본다
    const CLAIM = /안전|비독성|무독성|독성이 없|독성 없|무해|괜찮/, NOT = /독성이 있|유독|해로|주의|위험|안전하[지진]|안전한지|괜찮[지진]|괜찮은지|않|아니|아닌|피하|피해|말고/, EASY = /반려동물이 있(다면|는|으면).{0,60}(추천|고려|권)/;
    const clauses = t => { const out = []; let at = 0; for (const m of t.matchAll(/[.!?;\n]|(?<=[고며만데서])[,，]|\s대신|보다는|말고/g)) { out.push([at, m.index + m[0].length]); at = m.index + m[0].length; } out.push([at, t.length]); return out; };
    const claimed = (t, i) => { const plain = t.replace(/\([^()\n]*\)/g, x => " ".repeat(x.length)), c = clauses(plain).find(([a, b]) => i >= a && i < b), w = c ? plain.slice(...c) : ""; return (CLAIM.test(w) || EASY.test(w)) && !NOT.test(w); };
    const keys = [...names.keys()].sort((x, y) => y.length - x.length).map(n => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    const find = new RegExp(keys.join("|"), "gi"), box = $("#txt"), intro = [$("#resh").textContent, $("#rest").textContent];
    function draw() {
      const t = box.value, hit = new Map(), wrong = new Set(); let html = "", at = 0;
      for (const m of t.matchAll(find)) { if (m[0].length < 3 && /[가-힣]/.test(t[m.index - 1] || "")) continue;   // 다른 낱말의 일부인 두 글자는 뺀다
        const id = names.get(m[0].toLowerCase()), v = id === "lily" ? "toxic" : id[0] === "?" ? "unknown" : P[id].v; hit.set(id, v); if (v === "toxic" && claimed(t, m.index)) wrong.add(id); html += esc(t.slice(at, m.index)) + `<mark data-v="${v}">${esc(m[0])}</mark>`; at = m.index + m[0].length; }
      const ids = [...hit.keys()], of = v => ids.filter(i => hit.get(i) === v), bad = of("toxic"), ok = of("ok"), rest = [...of("mixed"), ...of("unknown")], mark = $("#marked");
      mark.hidden = !ids.length; mark.innerHTML = html + esc(t.slice(at)); $("#reask").hidden = !(bad.length + rest.length); $("#resl").innerHTML = "";
      if (!t.trim()) { $("#resh").textContent = intro[0]; $("#rest").textContent = intro[1]; return; }
      if (!ids.length) { $("#resh").textContent = "아는 식물 이름을 찾지 못했습니다"; $("#rest").innerHTML = `한글 이름으로 적혀 있는지 확인해 주세요. 안전하다는 뜻이 아닙니다. ${link(`${R}plants/`, "찾을 수 있는 식물 보기")}`; return; }
      $("#resh").textContent = bad.length ? `찾은 식물 ${ids.length}종 중 ${bad.length}종은 씹으면 탈이 납니다` : rest.length ? `찾은 식물 ${ids.length}종 중 ${rest.length}종은 안전한지 알 수 없습니다` : `찾은 식물 ${ids.length}종은 모두 무독성입니다`;
      $("#rest").textContent = (wrong.size ? `그중 ${j([...wrong].map(i => i === "lily" ? "백합" : P[i].ko).join(", "), "은", "는")} 붙여 넣은 글에 안전하다는 말이 함께 있지만 독성으로 분류된 식물입니다. ` : "") + "무독성이라도 많이 뜯어 먹으면 토할 수 있습니다. 여기서 짚지 않은 식물은 확인하지 못한 것입니다.";
      const tagOf = (v, w) => `<span class="mk1" data-v="${v}">${w}</span>`;
      $("#resl").innerHTML = [...bad, ...rest, ...ok].map(i => {
        if (i === "lily") return `<li><b>백합${tagOf("toxic", "고양이에게 독성")}</b>${esc(LILY.text)} ${link(LILY.url, "ASPCA 원문")}</li>`;
        if (i[0] === "?") return `<li><b>${esc(i.slice(1))}${tagOf("unknown", "이름만으로 알 수 없음")}</b>${esc(VAGUE[i.slice(1)])}</li>`;
        const p = P[i], alt = p.v !== "ok" && p.look ? ` 대신 ${link(`${R}plant/${p.look[0]}/`, P[p.look[0]].ko)}: ${esc(p.look[1])}.` : "";
        return `<li><b>${link(`${R}plant/${i}/`, p.ko)}${wrong.has(i) ? tagOf("mixed", "안전하다고 적혀 있음") : ""}${tagOf(p.v, KIND[p.v])}</b>${p.v === "toxic" ? esc(hurt(p, "고양이나 개")) : p.v === "ok" ? `${esc(p.src)} 기준.` : esc(p.note)}${alt}</li>`; }).join("");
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
