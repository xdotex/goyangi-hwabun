"""GenRank API 응답(genrank_api.py)에서 이 서비스가 쓰는 집계만 뽑아 data/derived.json으로 만든다.
API 원본 응답, 지수 순위, 키는 저장소에 넣지 않는다.
새 주를 받아서 셀 때: GENRANK_API_KEY=키 python3 extract.py --fetch
이미 받은 응답만 다시 셀 때: python3 extract.py"""
import collections as C, json, pathlib, re, sys
import genrank_api
sys.path.insert(0, str(pathlib.Path(__file__).parent / "data"))
from plants import PLANTS, VAGUE
OUT = pathlib.Path(__file__).parent / "data/derived.json"
WEEKS = 10
Q = [("plants-best-general-2", "gift", "개업 선물로 보낼 때"), ("plants-best-general-3", "living", "거실에 둘 때"),
     ("plants-indoor-air-quality-ko", "air", "공기를 맑게 하고 싶을 때"), ("houseplants-easiest-care-ko", "easy", "쉽게 키우고 싶을 때")]
PET = re.compile("고양이|강아지|반려동물|반려견|반려묘|애완|댕댕|냥이")          # '반려식물'은 세지 않는다
LINK = re.compile(r"\[[^\]]*\]\(https?://[^)]*\)|https?://\S+")                # 출처 링크 제목은 답변으로 치지 않는다
MODEL = {"anthropic/claude": "Claude", "google/gemini": "Gemini", "openai/gpt": "ChatGPT", "serpapi/bing": "Copilot", "serpapi/google-ai-mode": "구글 AI 모드",
         "serpapi/google-ai-overview": "구글 AI 개요", "serpapi/naver-ai-mode": "네이버 AI탭", "serpapi/naver-ai-overview": "네이버 AI 브리핑"}
def model(m): return next((v for k, v in MODEL.items() if m.startswith(k)), m.split("/")[-1])

def main():
    got = genrank_api.load_cache()
    if "--fetch" in sys.argv:
        try: print("GenRank API에서 새로 받은 응답", genrank_api.update(got, [q[0] for q in Q], WEEKS))
        except genrank_api.ApiError as e: raise SystemExit(f"{e}. 앞서 만든 data/derived.json은 그대로 둡니다.")
    weeks = sorted(set.intersection(*({w for s, w in got if s == q[0]} for q in Q)))[-WEEKS:]    # 네 질문을 모두 받은 주만
    if not weeks: raise SystemExit("받아 둔 응답이 없습니다. --fetch로 먼저 받으세요.")
    name = {a: p["slug"] for p in PLANTS for a in [p["ko"], *p["aka"]]}
    verdict = {p["slug"]: p["v"] for p in PLANTS}
    out = {"week": weeks[-1], "weeks": weeks, "questions": [], "plants": {p["slug"]: {"q": {}} for p in PLANTS}}
    missed = C.Counter()
    for s, key, when in Q:
        cells, count, latest, by, eng, quotes, toxin, first = [], C.Counter(), C.Counter(), C.defaultdict(C.Counter), C.defaultdict(set), [], C.Counter(), C.Counter()
        text, recent = "", []                              # recent: 가장 최근 주의 답변마다 추천한 식물(추천 순서대로)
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
                if w == weeks[-1]: recent.append([m, int(pet), sorted(found, key=found.get)])
                if pet and key == "gift":
                    line = next(l for l in re.split(r"\n|(?<=다\.)\s|(?<=요\.)\s", body) if PET.search(l)); quotes.append([w, m, re.sub(r"[*#]|^\s*-\s*|\[\d+\]", "", line).strip()])
        out["questions"].append({"slug": s, "key": key, "when": when, "text": text, "n": len(cells), "pet": sum(c[2] for c in cells), "toxic": toxin["any"], "warned": toxin["warned"],
                                 "latest_n": sum(c[0] == weeks[-1] for c in cells), "cells": cells, "recent": recent, **({"quotes": quotes} if quotes else {})})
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
