"""공개 전에 돌리는 검사. 하나라도 어긋나면 실패로 끝난다. 실행: python3 check.py"""
import html, json, os, pathlib, re, sys, urllib.parse
H = pathlib.Path(__file__).parent; DOC = H / "docs"; bad = []; D = json.loads((H / "data/derived.json").read_text())
sys.path.insert(0, str(H / "data")); from plants import PLANTS
def need(ok, msg): None if ok else bad.append(msg)
# 1. 키와 API 원본이 섞이지 않았는지
key = os.environ.get("GENRANK_API_KEY")
for f in H.rglob("*"):
    if not f.is_file() or {".git", "cache"} & set(f.parts) or "__pycache__" in f.parts: continue
    b = f.read_bytes()
    need(not (key and key.encode() in b), f"키가 들어 있음: {f.name}")
    if f.suffix in {".py", ".js", ".json", ".html", ".md"} and f.name != "check.py":
        t = b.decode(); need("response_text\":" not in t and "methodology_version" not in t, f"API 원본이 들어 있음: {f}")
        need(not re.search(r"Bearer [A-Za-z0-9_\-]{16,}|/Users/|@gmail", t), f"개인 정보나 토큰 모양의 글: {f}")
# 2. 쪽마다 제목, 설명, 대표 그림, 내부 링크
titles = {}
for f in DOC.rglob("*.html"):
    t = f.read_text(); n = str(f.relative_to(DOC)); ti = re.search("<title>(.*?)</title>", t)[1]; de = re.search('name="description" content="(.*?)"', t)[1]
    need(ti not in titles, f"제목 겹침 {n}"); titles[ti] = n; need(20 <= len(html.unescape(de)) <= 160, f"설명 길이 {len(de)} {n}")
    need(t.count("<h1") == 1, f"h1 개수 {n}"); need("출처: GenRank.com" in t, f"출처 없음 {n}"); need(n in ("404.html", "offline.html") or "noindex" not in t, f"noindex {n}")
    og = re.search(r'og:image" content="[^"]*/og/(.*?)"', t)[1]; need((DOC / "og" / og).exists(), f"대표 그림 없음 {n}")
    if n == "404.html": continue
    for u in re.findall(r'(?:href|src)="([^"#]*)', t):
        if re.match(r"https?:|sms:|mailto:|$", u): continue
        x = urllib.parse.unquote(u.split("?")[0]); q = (DOC / x.removeprefix("/goyangi-hwabun/") if x.startswith("/goyangi-hwabun/") else f.parent / x).resolve(); need(q.is_file() or (q / "index.html").is_file(), f"끊긴 링크 {n} → {u}")
# 3. 숫자가 서로 맞는지
for q in D["questions"]:
    need(q["n"] == len(q["cells"]) and q["pet"] == sum(c[2] for c in q["cells"]) and q["warned"] <= q["toxic"] <= q["n"], f"합계 {q['slug']}")
    for s, p in D["plants"].items():
        c = p["q"].get(q["key"]); need(not c or (sum(c["weeks"]) == c["n"] <= q["n"]), f"주별 합계 {s}")
L = json.loads((DOC / "latest.json").read_text()); need(L["week"] == D["week"] and "GenRank.com" in L["source"], "latest.json")
for q in D["questions"]: need(len(q["recent"]) == q["latest_n"] and L["q"][q["key"]]["recent"] == q["recent"], f"최근 주 답변 {q['slug']}"); need((DOC / "q" / q["key"] / "index.html").exists(), f"질문 쪽 {q['key']}")
for p in PLANTS: need((p["v"] == "unknown") == (not p["url"]), f"판정과 근거 {p['slug']}"); need(p["v"] == "toxic" or not p["signs"], f"증상 {p['slug']}"); need((p["v"] == "mixed") == bool(p["url2"]), f"두 번째 원문 {p['slug']}")
# 4. 첫 장면: 화면에 적은 숫자를 세어 둔 답변에서 다시 센다
V = {p["slug"]: p["v"] for p in PLANTS}; HOME = (DOC / "index.html").read_text(); Q = {q["key"]: q for q in D["questions"]}; text = lambda t: html.unescape(re.sub("<[^>]+>", "", t))
for k in ("gift", "living"):
    q = Q[k]; need(len(q["pots"]) == q["n"], f"화분 수 {k}"); need(sum(any(V[s] == "toxic" for s in ps) for ps in q["pots"]) == q["toxic"], f"독성 답변 수 {k}")
    w = L["wall"][k]; need(len(w) == q["n"] and sum(c[2] for c in w) == q["pet"], f"latest.json 첫 장면 {k}")
yard = re.search(r'id="yard".*?</div>', HOME, re.S)[0]; need(yard.count("<button") == Q["gift"]["n"], "첫 장면 화분 수"); need(yard.count('class="hit') == Q["gift"]["toxic"], "첫 장면 독성 수"); need(yard.count(" said") == Q["gift"]["pet"], "첫 장면 리본 수")
need(f'답변 {Q["gift"]["n"]}개 중 {Q["gift"]["toxic"]}개가' in HOME, "첫 장면 문장")
# 5. 같은 주, 같은 AI로 묶은 쌍
A, B = ({(c[0], c[1]): c[2] for c in Q[k]["cells"]} for k in ("living", "gift")); need(set(A) == set(B) and len(A) == Q["living"]["n"], "쌍이 맞지 않음")
only = sum(A[x] > B[x] for x in A), sum(B[x] > A[x] for x in A); need(f"거실 답변에서만 얘기한 것이 {only[0]}쌍, 개업 선물 답변에서만 얘기한 것이 {only[1]}쌍" in text(HOME), "쌍 문장")
# 6. 괜찮다고 한 답변: 손으로 적은 표와 화면의 숫자, 독성 판정
from claims import CLAIMS, SPELL
name = {a: p["slug"] for p in PLANTS for a in [p["ko"], *p["aka"]]}; bad5 = [c for c in CLAIMS if any(V[name[SPELL.get(x, x)]] == "toxic" for x in c[3])]
need((len(CLAIMS), len(bad5)) == (D["claims"]["n"], len(D["claims"]["toxic"])), "claims.py와 derived.json이 다름"); need(all(c[4] for c in bad5), "옮긴 문장 없음")
for f in (DOC / "index.html", DOC / "answers/index.html"): need(f"답변 {len(CLAIMS)}개 중 {len(bad5)}개에 독성 식물이" in f.read_text(), f"괜찮다고 한 답변 수 {f.name}")
# 7. 상황 안내: 문구가 한 파일에 있고, 서비스 워커가 미리 받는 파일이 모두 있다
S = (DOC / "status.js").read_text(); need(all(re.search(rf"\b{x}: ", S) for x in ("checking", "slow", "timeout", "offline", "failed", "empty", "noAnswers")), "상황 안내 문구")
for u in json.loads(re.search(r"const CORE = (\[.*?\]);", (DOC / "sw.js").read_text())[1]): q = DOC / u.split("?")[0]; need(q.is_file() or (q / "index.html").is_file(), f"미리 받을 파일 없음 {u}")
need("__VER__" not in (DOC / "sw.js").read_text(), "sw.js 판 번호"); need(all((DOC / f"og/wall-{k}.jpg").exists() for k in ("gift", "living")), "보낼 그림")
# 8. 우리 집 화분: 최근 두 주의 숫자를 답변에서 다시 센다. 첫 장면의 숫자 옆에는 GenRank 질문 쪽이 연결되어 있다
W2 = D["weeks"][-2:]; O = L["home"]; need(O["week"] == W2[0] and O["of"] == [sum(c[0] == w for q in D["questions"] for c in q["cells"]) for w in W2], "우리 집 화분: 두 주의 답변 수")
for s, p in D["plants"].items(): need(O["n"][s] == [sum(c["weeks"][i] for c in p["q"].values()) for i in (-2, -1)] and max(O["n"][s]) <= max(O["of"]), f"우리 집 화분: 권한 답변 수 {s}")
need({s: len(v) for s, v in O["safe"].items()} == {s: sum(s in c[3] for c in D["claims"]["toxic"]) for c0 in D["claims"]["toxic"] for s in c0[3]}, "우리 집 화분: 괜찮다고 잘못 말한 답변 수")
need(f'id="wsub"><a href="https://www.genrank.com/ko-kr/q/{Q["gift"]["slug"]}"' in HOME, "첫 장면의 GenRank 질문 쪽 링크"); need(HOME.index('id="home"') < HOME.index('id="wall"'), "우리 집 화분이 첫 화면 위쪽에 있어야 함")
print("쪽", len(titles), "| 식물", len(PLANTS), "| 문제", len(bad)); print("\n".join(bad[:40])); sys.exit(bool(bad))
