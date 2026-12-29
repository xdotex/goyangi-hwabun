/* 느림, 빈 결과, 실패, 오프라인을 알리는 곳. 화면에 나오는 안내 문구는 전부 SAY에 있다.
   app.js의 fresh()와 week()가 이 문구를 쓰고, tests/ui.js가 상황을 하나씩 만들어 같은 문구가 나오는지 확인한다. */
window.STATUS = (() => {
  "use strict";
  const SLOW = 2500, STOP = 12000;                         // 늦다고 알리는 때, 기다리기를 멈추는 때(밀리초)
  const SAY = {
    checking: () => "새 측정이 나왔는지 확인하고 있습니다.",
    slow: d => `확인이 늦어지고 있습니다. 그동안 ${d} 주까지 센 자료를 보여 드립니다.`,
    timeout: d => `12초 동안 답이 없어 확인을 멈췄습니다. ${d} 주까지 센 자료로 계속 쓸 수 있습니다.`,
    offline: d => `인터넷 연결이 끊겼습니다. ${d} 주까지 센 자료로 계속 쓸 수 있고, 연결되면 저절로 다시 확인합니다.`,
    failed: (d, code) => `새 측정을 불러오지 못했습니다${code ? `(오류 ${code})` : ""}. ${d} 주까지 센 자료를 보여 드립니다.`,
    empty: d => `새 측정 파일에 답변이 없습니다. 앞서 센 ${d} 주 자료를 그대로 보여 드립니다.`,
    same: d => `${d} 주까지 반영했습니다.`,
    updated: d => `새로 나온 ${d} 주 답변을 반영했습니다.`,
    noAnswers: d => `${d} 주에는 이 질문에 받은 답변이 없습니다`,
    noAnswersMore: () => "앞 주까지 센 숫자는 위에 그대로 있습니다. 다음 측정이 나오면 다시 채워집니다.",
    net: { chewed: "인터넷 연결이 끊겼습니다. 병원에 전할 말 만들기와 복사는 그대로 됩니다. 전화도 할 수 있습니다.", other: "인터넷 연결이 끊겼습니다. 이미 연 화면은 계속 쓸 수 있습니다." }
  };
  const RETRY = ["timeout", "failed", "empty"];            // 다시 확인 단추를 함께 보여 주는 상황

  /* latest.json을 받아 상황 이름과 내용을 돌려준다. onSlow는 2.5초가 지나면 한 번 불린다 */
  async function load(url, keys, onSlow) {
    if (navigator.onLine === false) return { state: "offline" };
    const stop = new AbortController(), slow = setTimeout(onSlow, SLOW), end = setTimeout(() => stop.abort(), STOP);
    try {
      const r = await fetch(url, { cache: "no-cache", signal: stop.signal });
      if (!r.ok) return { state: "failed", code: r.status };
      let n; try { n = JSON.parse(await r.text() || "{}"); } catch (e) { if (stop.signal.aborted) throw e; return { state: "failed" }; }
      if (!n || !n.week || !n.q || !n.n || keys.some(k => !n.q[k] || !n.q[k].n)) return { state: "empty" };
      return { state: "ok", data: n };
    } catch { return { state: stop.signal.aborted ? "timeout" : navigator.onLine === false ? "offline" : "failed" }; }
    finally { clearTimeout(slow); clearTimeout(end); }
  }

  /* 안내를 적는다. 다시 해 볼 수 있는 상황이면 단추를 붙인다 */
  function show(el, state, day, { code, retry } = {}) {
    el.dataset.state = state; el.textContent = SAY[state](day, code);
    if (retry && RETRY.includes(state)) { const b = document.createElement("button"); b.type = "button"; b.textContent = "다시 확인"; b.addEventListener("click", retry); el.append(" ", b); }
  }

  // 모든 쪽: 연결이 끊기면 맨 위에 알리고, 돌아오면 지운다
  const net = document.getElementById("net"), here = document.getElementById("out") ? "chewed" : "other";
  const draw = () => { net.textContent = navigator.onLine === false ? SAY.net[here] : ""; };
  addEventListener("offline", draw); addEventListener("online", draw); draw();
  // 한 번 연 뒤에는 연결이 없어도 열리게 한다(sw.js)
  if ("serviceWorker" in navigator) addEventListener("load", () => navigator.serviceWorker.register(document.body.dataset.root + "sw.js").catch(() => {}));
  return { SAY, load, show, SLOW, STOP };
})();
