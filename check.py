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
    need(t.count("<h1") == 1, f"h1 개수 {n}"); need("출처: GenRank.com" in t, f"출처 없음 {n}"); need(n == "404.html" or "noindex" not in t, f"noindex {n}")
    og = re.search(r'og:image" content="[^"]*/og/(.*?)"', t)[1]; need((DOC / "og" / og).exists(), f"대표 그림 없음 {n}")
    if n == "404.html": continue
    for u in re.findall(r'(?:href|src)="([^"#]*)', t):
        if re.match(r"https?:|sms:|mailto:|$", u): continue
        q = (f.parent / urllib.parse.unquote(u.split("?")[0])).resolve(); need(q.is_file() or (q / "index.html").is_file(), f"끊긴 링크 {n} → {u}")
# 3. 숫자가 서로 맞는지
for q in D["questions"]:
    need(q["n"] == len(q["cells"]) and q["pet"] == sum(c[2] for c in q["cells"]) and q["warned"] <= q["toxic"] <= q["n"], f"합계 {q['slug']}")
    for s, p in D["plants"].items():
        c = p["q"].get(q["key"]); need(not c or (sum(c["weeks"]) == c["n"] <= q["n"]), f"주별 합계 {s}")
L = json.loads((DOC / "latest.json").read_text()); need(L["week"] == D["week"] and "GenRank.com" in L["source"], "latest.json")
for q in D["questions"]: need(len(q["recent"]) == q["latest_n"] and L["q"][q["key"]]["recent"] == q["recent"], f"최근 주 답변 {q['slug']}"); need((DOC / "q" / q["key"] / "index.html").exists(), f"질문 쪽 {q['key']}")
for p in PLANTS: need((p["v"] == "unknown") == (not p["url"]), f"판정과 근거 {p['slug']}"); need(p["v"] == "toxic" or not p["signs"], f"증상 {p['slug']}"); need((p["v"] == "mixed") == bool(p["url2"]), f"두 번째 원문 {p['slug']}")
print("쪽", len(titles), "| 식물", len(PLANTS), "| 문제", len(bad)); print("\n".join(bad[:40])); sys.exit(bool(bad))
