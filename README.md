# 그 화분, 고양이가 씹으면

선물할 화분을 고르기 직전에, 받는 집 고양이나 개가 씹어도 되는지 확인하는 웹입니다.

웹: https://xdotex.github.io/goyangi-hwabun/  
시연 영상(81초): https://youtu.be/WS4U5abvWR4

![첫 화면과 판정 화면](readme/phone-1.png)

## 왜 만들었나

"개업 선물로 좋은 식물 추천해 줘"라는 질문에 AI가 내놓은 답변 72개를 읽었습니다.

- 71개가 고양이와 개에게 독성인 식물을 추천했습니다. 금전수도 71개에 나왔습니다.
- 그중 고양이나 개를 언급한 답변은 4개였습니다.
- 같은 기간 "거실에 두기 좋은 큰 식물 뭐 있어?"에 대한 답변은 72개 중 48개가 고양이나 개를 언급했습니다.

내가 키울 화분을 물으면 나오는 이야기가, 남에게 보낼 화분을 물으면 빠집니다. 그 화분을 받는 사람은 답변을 볼 일도 없습니다. 이 웹은 그 빈자리를 채웁니다.

## 쓰는 순서

1. 받는 곳에 고양이가 있는지, 개가 있는지, 둘 다인지, 모르는지 고릅니다. 모르면 받는 사람에게 물어볼 말을 복사합니다.
2. AI가 많이 추천한 순서로 놓인 화분을 누릅니다. 배경색과 리본이 판정에 따라 바뀝니다.
3. 탈이 나는 화분이면 무독성으로 확인된 화분 중에서 놓을 자리에 맞는 것을 고릅니다.
4. 이름과 학명, 씹었을 때 증상을 적은 이름표를 만들어 화분에 꽂습니다. QR코드를 찍으면 이 식물의 설명이 열립니다.
5. AI에게 직접 받은 답변이 있으면 [받은 답변 검사](https://xdotex.github.io/goyangi-hwabun/paste/)에 붙여 넣습니다. 탈이 나는 화분을 짚고, AI에게 다시 물을 말을 만들어 줍니다. 글은 브라우저 밖으로 나가지 않습니다.
6. 이미 씹었다면 식물, 시각, 양, 몸무게, 증상을 골라 병원에 전할 문장을 만듭니다.

![이름표, 병원에 전할 말, 받은 답변 검사](readme/phone-2.png)

## GenRank API를 쓴 곳

**API를 부르는 코드는 [`genrank_api.py`](genrank_api.py)에 있습니다.** [`extract.py`](extract.py)가 이 파일로 답변을 받아 세고, [`build.py`](build.py)가 센 결과로 화면을 만듭니다.

| 부르는 주소 | 함수 | 화면에서 쓰는 곳 |
|---|---|---|
| `GET https://www.genrank.com/api/v2/runs` | `latest_week()` | 새로 끝난 측정 주 확인, 화면의 측정 주 |
| `GET https://www.genrank.com/api/v2/questions/{slug}/results?week=` | `update()` | 화분이 놓인 순서, 대안의 순서, 추천 답변 수, 이번 주 답변, 질문별 쪽, 답변 검사의 예시 |

```
GenRank API → genrank_api.py → cache/(올리지 않음) → extract.py → data/derived.json → build.py → docs/ → GitHub Pages
```

질문: `plants-best-general-2`(개업 선물), `plants-best-general-3`(거실), `plants-indoor-air-quality-ko`(공기질), `houseplants-easiest-care-ko`(쉬운 식물)

- 화분이 놓인 순서, 대신 보낼 화분의 순서, "72개 중 71개" 같은 숫자는 모두 이 답변에서 셉니다.
- GenRank의 순위 점수는 쓰지 않고, 지수 원본도 저장소에 넣지 않습니다. `data/derived.json`에는 직접 센 숫자와 반려동물을 언급한 문장 네 개만 있습니다.
- 화면의 숫자 옆에는 GenRank의 해당 식물 페이지나 질문 페이지를 연결했고(예: [금전수가 나온 질문](https://www.genrank.com/ko-kr/q/plants-best-general-2)), 측정 주를 적었습니다.

독성 정보는 GenRank와 별개로 ASPCA와 노스캐롤라이나 주립대(NC State) 식물 도감에서 48종을 하나씩 확인해 `data/plants.py`에 적었습니다. 판정마다 원문 주소가 있습니다. 원문끼리 말이 다른 파키라와 접란은 엇갈림으로, 근거를 찾지 못한 6종은 확인 안 됨으로 두고 대안으로 권하지 않습니다.

## 실행

```bash
pip install -r requirements.txt
python3 build.py      # docs/ 생성. 키가 필요 없습니다
python3 check.py      # 키 노출, 링크, 제목, 합계 검사
python3 -m http.server -d docs 8000
```

새 주를 반영할 때만 [GenRank API 키](https://www.genrank.com/api-key)가 필요합니다.

```bash
GENRANK_API_KEY=키 ./refresh.sh    # 새 주 받기 → 세기 → 만들기 → 검사 → 배포
```

GenRank의 새 측정 주가 끝날 때마다 `refresh.sh`를 실행합니다. 받은 응답은 `cache/`에 주별로 저장해 같은 주를 다시 부르지 않습니다.

## 느리거나 실패하거나 비었을 때

화면 안내는 [`src/app.js`](src/app.js)의 `fresh()`(확인 중, 늦어짐, 실패와 다시 확인 버튼), `redraw()`(그 주에 답변이 없음), `paste()`(식물을 못 찾음)에 있습니다. API 쪽 처리는 [`genrank_api.py`](genrank_api.py)의 `get()`에 있습니다.

| 상황 | 처리 |
|---|---|
| API 한도(429), 일시 오류(503), 연결 실패 | `genrank_api.py`가 세 번까지 시도하고 멈춥니다. 배포된 사이트는 앞 주 상태로 남습니다 |
| 화면이 새 측정(`latest.json`)을 확인하는 동안 | "새 측정이 나왔는지 확인하고 있습니다" |
| 확인이 2.5초 넘게 걸림 | "확인이 늦어지고 있습니다"와 함께 지금 자료를 보여 줍니다 |
| 불러오지 못했거나 내용이 비정상 | "새 측정을 불러오지 못했습니다"와 다시 확인 버튼 |
| 그 주에 답변이 없음 | "이번 주 답변이 없습니다"라고 적고 앞 주까지 센 숫자를 둡니다 |
| 측정 주가 15일 넘게 지남 | 화면 맨 위에 안내 |
| 붙여 넣은 글에서 식물을 못 찾음 | 안전하다는 뜻이 아니라고 적고 찾을 수 있는 식물을 보여 줍니다 |

방문자의 브라우저는 GenRank API를 부르지 않으므로 키가 드러날 길이 없습니다. 만들어진 사이트(`docs/`)는 이 브랜치에 두지 않고 `gh-pages` 브랜치에 올립니다.

## 한계

- 질문 하나에 답변 72개라 작은 차이는 우연일 수 있습니다.
- 고양이나 개를 언급했는지만 셌고, 설명이 충분했는지는 판단하지 않았습니다.
- 스투키는 같은 속 전체를 다룬 원문을 근거로 삼았습니다. 해당 페이지에 그대로 적었습니다.
- 진단이나 치료를 대신하지 않습니다.

## 쓴 도구

Python 정적 생성(Pillow, segno, fontTools), 자바스크립트(외부 라이브러리 없음), GitHub Pages. 기획, 자료 확인, 코드는 Claude Code와 함께 했고 식물과 동물 그림은 Gemini로 그렸습니다. 시연 영상의 목소리는 ElevenLabs입니다. 글꼴은 송명과 고딕 A1(SIL OFL)입니다.

출처: GenRank.com
