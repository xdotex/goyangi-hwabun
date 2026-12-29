"""GenRank API 응답(이 컴퓨터에 저장된 것)에서 이 서비스가 쓰는 집계만 뽑아 data/derived.json으로 만든다.
API 원본 응답, 지수 순위, 키는 저장소에 넣지 않는다.
키가 있으면: GENRANK_API_KEY=... python3 extract.py --fetch   (새 주만 받는다)
이미 받은 응답만 다시 셀 때: python3 extract.py"""
import collections as C, datetime as dt, hashlib, json, os, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent / "data"))
from plants import PLANTS, VAGUE
CACHE = pathlib.Path(os.environ.get("GENRANK_CACHE", pathlib.Path.home() / "gongmo/data/genrank"))
OUT = pathlib.Path(__file__).parent / "data/derived.json"
BASE, WEEKS = "https://www.genrank.com/api/v2", 10
Q = [("plants-best-general-2", "gift", "개업 선물로 보낼 때"), ("plants-best-general-3", "living", "거실에 둘 때"),
     ("plants-indoor-air-quality-ko", "air", "공기를 맑게 하고 싶을 때"), ("houseplants-easiest-care-ko", "easy", "쉽게 키우고 싶을 때")]
PET = re.compile("고양이|강아지|반려동물|반려견|반려묘|애완|댕댕|냥이")          # '반려식물'은 세지 않는다
LINK = re.compile(r"\[[^\]]*\]\(https?://[^)]*\)|https?://\S+")                # 출처 링크 제목은 답변으로 치지 않는다
MODEL = {"anthropic/claude": "Claude", "google/gemini": "Gemini", "openai/gpt": "ChatGPT", "serpapi/bing": "Copilot", "serpapi/google-ai-mode": "구글 AI 모드",
         "serpapi/google-ai-overview": "구글 AI 개요", "serpapi/naver-ai-mode": "네이버 AI탭", "serpapi/naver-ai-overview": "네이버 AI 브리핑"}
def model(m): return next((v for k, v in MODEL.items() if m.startswith(k)), m.split("/")[-1])

class NoRedirect(urllib.request.HTTPRedirectHandler):     # 키가 다른 주소로 따라가지 않게 한다
    def redirect_request(self, *a): return None

def fetch(path, **q):
    key = os.environ.get("GENRANK_API_KEY")
    if not key: raise SystemExit("GENRANK_API_KEY 환경 변수가 없습니다. 키 발급: https://www.genrank.com/api-key")
    url = f"{BASE}{path}?" + urllib.parse.urlencode(sorted({"language": "ko", **q}.items()))
    for attempt in range(3):
        time.sleep(2.2)                                   # 분당 30회 한도
        try:
            r = urllib.request.Request(url, headers={"Authorization": "Bearer " + key, "User-Agent": "goyangi-hwabun/1.0"})
            with urllib.request.build_opener(NoRedirect).open(r, timeout=30) as f: return url, json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 2: time.sleep(min(int(e.headers.get("Retry-After") or 5), 60)); continue
            raise SystemExit(f"GenRank API 오류 {e.code}: {path}. 앞서 만든 data/derived.json은 그대로 둡니다.") from None
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2: raise SystemExit("GenRank API에 연결하지 못했습니다. 앞서 만든 data/derived.json은 그대로 둡니다.") from None

def load():
    got = {}
    for f in CACHE.glob("*/*.json"):
        d = json.loads(f.read_text())
        if "/questions/" in d["url"] and "/results" in d["url"]:
            v = d["data"]; got[(v["question"]["slug"], v["week_start"])] = v
    return got

def update(got):
    latest = next(r["week_start"] for r in fetch("/runs")[1]["runs"] if r["status"] == "completed" and r["scope"] == "national")
    for s, *_ in Q:
        for k in range(WEEKS):
            w = (dt.date.fromisoformat(latest) - dt.timedelta(days=7 * k)).isoformat()
            if (s, w) in got: continue
            url, v = fetch(f"/questions/{s}/results", week=w); got[(s, w)] = v
            f = CACHE / w / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".json"); f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"url": url, "data": v}, ensure_ascii=False))

def main():
    got = load()
    if "--fetch" in sys.argv: update(got)
    weeks = sorted(set.intersection(*({w for s, w in got if s == q[0]} for q in Q)))[-WEEKS:]    # 네 질문을 모두 받은 주만
    if not weeks: raise SystemExit("받아 둔 응답이 없습니다. --fetch로 먼저 받으세요.")
    name = {a: p["slug"] for p in PLANTS for a in [p["ko"], *p["aka"]]}
    verdict = {p["slug"]: p["v"] for p in PLANTS}
    out = {"week": weeks[-1], "weeks": weeks, "questions": [], "plants": {p["slug"]: {"q": {}} for p in PLANTS}}
    missed = C.Counter()
    for s, key, when in Q:
        cells, count, latest, by, eng, quotes, toxin, first = [], C.Counter(), C.Counter(), C.defaultdict(C.Counter), C.defaultdict(set), [], C.Counter(), C.Counter()
        text = ""
        for w in weeks:
            v = got.get((s, w))
            if not v: continue
            text = v["question"]["text"]
            for r in v["responses"]:
                t = r["response_text"] or ""
                if r["status"] != "ok" or not t: continue
                body = LINK.sub("", t); pet = bool(PET.search(body)); m = model(r["model_id"]); found = {}
                for e in r["entities"]:
                    g = name.get(e["name"])
                    if g: found[g] = min(found.get(g, 99), e["rank"] or 99); out["plants"][g].setdefault("entity", {})[e["slug"]] = e["name"]
                    else: missed[e["name"]] += 1
                for g in found: count[g] += 1; by[g][w] += 1; eng[g].add(m); latest[g] += w == weeks[-1]
                vs = {verdict[g] for g in found}
                toxin["any"] += "toxic" in vs; toxin["none"] += bool(found) and "toxic" not in vs; toxin["warned"] += "toxic" in vs and pet
                top = min(found, key=found.get) if found else None
                if top: first[top] += 1
                cells.append([w, m, int(pet)])
                if pet and key == "gift":
                    line = next(l for l in re.split(r"\n|(?<=다\.)\s|(?<=요\.)\s", body) if PET.search(l)); quotes.append([w, m, re.sub(r"[*#]|^\s*-\s*|\[\d+\]", "", line).strip()])
        out["questions"].append({"slug": s, "key": key, "when": when, "text": text, "n": len(cells), "pet": sum(c[2] for c in cells), "toxic": toxin["any"], "warned": toxin["warned"],
                                 "latest_n": sum(c[0] == weeks[-1] for c in cells), "cells": cells, **({"quotes": quotes} if quotes else {})})
        for g, n in count.items():
            out["plants"][g]["q"][key] = {"n": n, "latest": latest[g], "first": first[g], "weeks": [by[g][w] for w in weeks], "engines": sorted(eng[g])}
        print(f"{text}  답변 {len(cells)} / 반려동물 언급 {sum(c[2] for c in cells)} / 독성 식물 포함 {toxin['any']} / 독성인데 주의도 적음 {toxin['warned']}")
        print("   ", ", ".join(f"{g} {n}" for g, n in count.most_common(12)), "| 첫손", first.most_common(3))
    for p in PLANTS:                                       # GenRank 식물 페이지: 대표 이름과 같은 항목을 먼저 쓴다
        e = out["plants"][p["slug"]].pop("entity", {})
        out["plants"][p["slug"]]["genrank"] = next((s for s, n in e.items() if n == p["ko"]), next(iter(e), None))
    out["unmatched"] = [n for n, k in missed.most_common() if k >= 2]
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1)); print("측정 주", weeks[0], "~", weeks[-1], "|", OUT.stat().st_size, "바이트 | 못 맞춘 이름", missed.most_common(25))
if __name__ == "__main__": main()
