"""GenRank.com API 호출은 전부 이 파일에 있다.

  GET https://www.genrank.com/api/v2/runs?language=ko
      끝난 측정 주를 찾는다
  GET https://www.genrank.com/api/v2/questions/{slug}/results?language=ko&week=YYYY-MM-DD
      질문 하나의 한 주 답변 원문과, 답변마다 추천된 식물(entities)을 받는다

키는 환경 변수 GENRANK_API_KEY에서만 읽고 어디에도 적지 않는다.
받은 응답은 cache/에 주별로 저장해 같은 주를 다시 부르지 않는다(cache/는 저장소에 올리지 않는다).
부르는 곳: extract.py의 main()"""
import datetime as dt, hashlib, json, os, pathlib, time, urllib.error, urllib.parse, urllib.request

API = "https://www.genrank.com/api/v2"
CACHE = pathlib.Path(os.environ.get("GENRANK_CACHE") or pathlib.Path(__file__).parent / "cache")


class ApiError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):     # 키가 다른 주소로 따라가지 않게 한다
    def redirect_request(self, *a): return None


def get(path, **query):
    """GenRank API를 한 번 부른다. 한도(429)와 일시 오류(503), 연결 실패는 세 번까지 시도한다."""
    key = os.environ.get("GENRANK_API_KEY")
    if not key: raise ApiError("GENRANK_API_KEY 환경 변수가 없습니다. 키 발급: https://www.genrank.com/api-key")
    url = f"{API}{path}?" + urllib.parse.urlencode(sorted({"language": "ko", **query}.items()))
    request = urllib.request.Request(url, headers={"Authorization": "Bearer " + key, "User-Agent": "goyangi-hwabun/1.0"})
    for attempt in range(3):
        time.sleep(2.2)                                   # 분당 30회 한도
        try:
            with urllib.request.build_opener(NoRedirect).open(request, timeout=30) as f: return url, json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 2: time.sleep(min(int(e.headers.get("Retry-After") or 5), 60)); continue
            raise ApiError(f"GenRank API 오류 {e.code}: {path}") from None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            if attempt == 2: raise ApiError(f"GenRank API에 연결하지 못했습니다: {path}") from None


def latest_week():
    runs = get("/runs")[1]["runs"]
    return next(r["week_start"] for r in runs if r["status"] == "completed" and r["scope"] == "national")


def load_cache():
    """저장해 둔 응답을 {(질문 slug, 주): 응답}으로 읽는다."""
    got = {}
    for f in CACHE.glob("*/*.json"):
        d = json.loads(f.read_text())
        if "/questions/" in d["url"] and "/results" in d["url"]: got[(d["data"]["question"]["slug"], d["data"]["week_start"])] = d["data"]
    return got


def update(got, slugs, weeks):
    """가장 최근에 끝난 주부터 weeks주치 가운데 아직 없는 것만 받는다. 새로 받은 수를 돌려준다."""
    latest, new = dt.date.fromisoformat(latest_week()), 0
    for slug in slugs:
        for k in range(weeks):
            week = (latest - dt.timedelta(days=7 * k)).isoformat()
            if (slug, week) in got: continue
            url, data = get(f"/questions/{slug}/results", week=week); got[(slug, week)] = data; new += 1
            f = CACHE / week / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".json"); f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps({"url": url, "data": data}, ensure_ascii=False))
    return new
