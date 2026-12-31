"""data/plants.py(독성 표)와 data/derived.json(GenRank 답변 집계)으로 정적 사이트를 만든다. 키가 없어도 된다.
실행: pip install -r requirements.txt && python3 build.py  → docs/"""
import datetime as dt, hashlib, html, io, json, pathlib, shutil, sys, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).parent / "data"))
from plants import PLANTS
import segno
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).parent; SRC = HERE / "src"; DIST = HERE / "docs"
SITE = "https://xdotex.github.io/goyangi-hwabun"
NAME = "그 화분, 고양이가 씹으면"
D = json.loads((HERE / "data/derived.json").read_text()); P = {p["slug"]: p for p in PLANTS}; QS = {q["key"]: q for q in D["questions"]}
GR = "https://www.genrank.com/ko-kr"; e = lambda s: html.escape(str(s), quote=True)
day = lambda w: f"{int(w[5:7])}월 {int(w[8:])}일"
WEEK = f"{D['week'][:4]}년 {day(D['week'])}"; SPAN = f"{D['weeks'][0][:4]}년 {day(D['weeks'][0])} 주부터 {day(D['week'])} 주까지"
SHORT = f"{day(D['weeks'][0])}~{day(D['week'])} 주"
N = {p["slug"]: {k: v["n"] for k, v in D["plants"][p["slug"]]["q"].items()} for p in PLANTS}
gurl = lambda s: f"{GR}/e/" + urllib.parse.quote(D["plants"][s]["genrank"]) if D["plants"][s]["genrank"] else None
def j(w, a, b):                                   # 받침에 맞는 조사
    c = ord(w[-1]) - 0xAC00; return w + (a if 0 <= c < 11172 and c % 28 else b)
# 비슷한 자리에 둘 만한 무독성 화분. 생김새를 보고 고른 것이며 답변에서 나온 것이 아니다.
LOOK = {"zz":("orchid","무독성 화분 가운데 개업 선물 답변에 가장 많이 나온 화분"),"stucky":("parlor","작은 자리에 놓기 좋은 크기"),"snake":("parlor","작은 자리에 놓기 좋은 크기"),"banyan":("areca","바닥에 세우는 큰 화분"),"rubber":("areca","바닥에 세우는 큰 화분"),
 "lyrata":("calathea","넓고 둥근 잎"),"corn":("kentia","키 크고 잎이 늘어지는 모양"),"nokbo":("areca","잎이 풍성한 큰 화분"),"monstera":("calathea","시선을 끄는 큰 잎"),"happy":("areca","잎이 풍성한 큰 화분"),"strelitzia":("areca","키 크고 시원한 잎"),
 "nicolai":("areca","키 크고 시원한 잎"),"olive":("kentia","바닥에 세우는 큰 화분"),"schefflera":("rhapis","손바닥처럼 갈라진 잎"),"pothos":("hoya","아래로 늘어지는 덩굴"),"benjamina":("areca","잎이 빽빽하고 풍성한 모양"),"marginata":("kentia","가늘고 긴 잎"),
 "ardisia":("orchid","색이 있어 축하하는 느낌"),"clivia":("cymbidium","길게 뻗은 잎과 꽃대"),"luckybamboo":("rhapis","대나무처럼 곧은 줄기"),"anthurium":("orchid","오래 피는 꽃"),"peacelily":("orchid","흰 꽃"),"aglaonema":("calathea","무늬 있는 잎"),"aloe":("pilea","작고 도톰한 잎"),
 "jade":("pilea","동전처럼 둥근 잎"),"ivy":("hoya","아래로 늘어지는 덩굴"),"calamondin":("orchid","색이 있어 축하하는 느낌"),"alocasia":("calathea","크고 무늬가 뚜렷한 잎"),"clusia":("pilea","도톰하고 둥근 잎"),"pusilla":("fern","낮고 풍성한 모양"),
 "syngonium":("hoya","작은 자리에 놓기 좋은 잎 화분"),"dieffenbachia":("calathea","무늬 있는 큰 잎"),"yucca":("kentia","키 큰 잎 화분"),"bamboopalm":("areca","깃털 모양 잎이 풍성한 야자"),"zamia":("parlor","진짜 야자 가운데 작은 것"),"pachira":("rhapis","손바닥처럼 갈라진 잎"),"spider":("fern","아래로 풍성하게 늘어지는 잎")}
V = {"toxic": "독성", "ok": "무독성", "mixed": "원문이 엇갈림", "unknown": "확인 안 됨"}
RIB = {"toxic": "고양이에게 탈나요", "ok": "무독성 화분", "mixed": "원문이 엇갈려요", "unknown": "확인 안 된 화분"}
VER = hashlib.sha1(b"".join(f.read_bytes() for f in (SRC / "style.css", SRC / "app.js", SRC / "status.js", SRC / "sw.js", HERE / "data/derived.json", HERE / "data/plants.py", HERE / "build.py", *sorted(SRC.rglob("*.webp")), *sorted(SRC.rglob("*.ttf")), SRC / "bow.svg"))).hexdigest()[:8]     # 고친 화면이 예전 캐시와 섞이지 않게
pages = {}                                        # 주소 → html

def page(path, title, desc, body, og="home", ld=None, data=False, v=None, more=None, head1=""):
    r = "../" * path.count("/") if path else ""
    url = f"{SITE}/{path}"; nav = [("paste/", "답변 검사"), ("plants/", "식물 48종"), ("tag/", "이름표"), ("chewed/", "이미 씹었어요")]
    head = f'<header class="top wrap"><a href="{r or "./"}">{NAME}</a><nav aria-label="주요 화면">' + "".join(f'<a href="{r}{u}"{" aria-current=page" if u == path else ""}>{t}</a>' for u, t in nav) + "</nav></header>"
    seed = ""
    if data:
        keep = {s: {"ko": p["ko"], "sci": p["sci"], "v": p["v"], "src": p["src"], "url": p["url"], "signs": p["signs"], "cat": p["cat"], "page": p["page"], "src2": p["src2"], "url2": p["url2"], "size": p["size"], "note": p["note"], "aka": p["aka"], "n": N[s], "g": gurl(s), "look": LOOK.get(s)} for s, p in P.items()}
        seed = '<script type="application/json" id="data">' + json.dumps({"week": D["week"], "span": SHORT, "plants": keep, "q": {k: {"n": q["n"], "slug": q["slug"], "text": q["text"], "pet": q["pet"], "toxic": q["toxic"], "recent": q["recent"]} for k, q in QS.items()}, "site": SITE, **(more or {})}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    pages[path] = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/og/{og}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="{ {'toxic':'#c52f4d','ok':'#bfe2d0','mixed':'#f0cd62','unknown':'#c6ced4'}.get(v,'#ffffff')}"><link rel="icon" href="{r}icon.png"><link rel="preload" href="{r}fonts/song.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{r}style.css?v={VER}">{ldj}{head1}</head>
<body data-root="{r}" data-week="{D['week']}"><a class="skip" href="#main">본문으로 가기</a><p class="net" id="net" role="status"></p>{body.replace("%HEAD%", head).replace("%R%", r)}
<footer><div class="wrap"><p><b>출처: GenRank.com</b> 추천 횟수는 <a href="{GR}/c/animals-plants">GenRank의 식물 및 가드닝 지수</a>에 실린 질문 네 개의 AI 답변 {sum(q['n'] for q in D['questions'])}개({SPAN})를 이 사이트가 직접 센 것입니다. GenRank의 순위나 결론이 아니며, 많이 추천됐다고 품질이 좋다는 뜻도 아닙니다. <a href="{r}answers/">어떻게 셌는지 보기</a></p>
<p><b>독성 정보</b>는 미국 동물학대방지협회(ASPCA)와 노스캐롤라이나 주립대(NC State) 식물 도감의 해당 페이지를 하나씩 열어 옮겼고, 식물마다 원문을 연결했습니다. 확인하지 못한 식물은 확인 안 됨으로 둡니다. 이 사이트는 진단이나 치료를 대신하지 않습니다. 씹었다면 증상을 기다리지 말고 동물병원에 전화하세요.</p><p>식물과 동물 그림은 생성형 AI(Gemini)로 그렸습니다. 실제 화분은 품종에 따라 다르게 보일 수 있으니 이름표의 학명을 확인하세요.</p></div></footer>{seed}<script src="{r}status.js?v={VER}" defer></script><script src="{r}app.js?v={VER}" defer onerror="document.documentElement.classList.remove('pre')"></script></body></html>"""

def scene(p, r, pet="cat"):
    pose = {"toxic": "reach", "ok": "sit"}.get(p["v"], "walk")
    return f'''<div class="scene" data-pet="{pet}" role="img" aria-label="{e(p['ko'])} 화분과 고양이 그림"><img class="pet cat{'' if pose=='reach' else ' low'}" src="{r}img/cat-{pose}.webp" alt="" width="260" height="280"><img class="pot" src="{r}img/{p['slug']}.webp" alt="" width="420" height="560" fetchpriority="high"><div class="rib" aria-hidden="true"><span class="v">{RIB[p['v']]}</span><span class="o">축 개업</span></div></div>'''

def hurt(p, who="고양이가"):                      # 증상이 원문에 없으면 없다고 쓴다
    if not p["signs"]: return f"{j(p['src'],'이','가')} 고양이와 개에게 문제가 되는 식물로 분류했습니다. 구체적인 증상은 적혀 있지 않습니다."
    return f"{who} 씹으면 나타날 수 있는 증상: {p['signs']}." + (f" {p['cat']}." if p["cat"] else "")
def proof(p):
    if not p["url"]: return "독성 근거: 찾지 못함"
    a = f'<a href="{e(p["url"])}">{e(p["src"])}의 {e(p["page"])} 페이지</a>'
    if p["v"] == "mixed": return f'무독성이라는 원문: {a}<br>문제가 된다는 원문: <a href="{e(p["url2"])}">{e(p["src2"])}</a>'
    return ("무독성 근거: " if p["v"] == "ok" else "독성 근거: ") + a
def verdict(p):
    ko = p["ko"]
    if p["v"] == "toxic": return f"{j(ko,'은','는')} 보내지 마세요", hurt(p)
    if p["v"] == "ok": return f"{j(ko,'은','는')} 보내도 됩니다", f"{j(p['src'],'이','가')} 고양이와 개에게 무독성으로 분류한 식물입니다. 무독성이라도 많이 뜯어 먹으면 토할 수 있습니다."
    if p["v"] == "mixed": return f"{j(ko,'은','는')} 원문끼리 말이 다릅니다", p["note"]
    return f"{j(ko,'이','가')} 안전한지 확인하지 못했습니다", p["note"]

def sources(p, key="gift"):
    q = QS[key]; n = N[p["slug"]].get(key, 0); s = proof(p)
    g = f'<br><a href="{e(gurl(p["slug"]))}">GenRank의 {p["ko"]} 페이지</a>' if gurl(p["slug"]) else "<br>"
    return s + f'<br>“{e(q["text"])}”에 대한 AI 답변 {q["n"]}개 중 {n}개가 추천({SHORT}). {g} <a class="gap" href="plant/{p["slug"]}/">{p["ko"]} 자세히</a>'

def cards(slugs, r, key, why=None):
    out = ""
    for s in slugs:
        p = P[s]; n = N[s].get(key, 0); q = QS[key]
        out += f'<li data-v="{p["v"]}"><a class="im" href="{r}plant/{s}/" tabindex="-1" aria-hidden="true"><img src="{r}img/{s}.webp" alt="" loading="lazy" width="300" height="400"></a><h3><a href="{r}plant/{s}/">{p["ko"]}</a></h3>' + (f'<p>{why[s]}</p>' if why and s in why else "") + f'<p class="small">' + (f'<a href="{e(gurl(s))}">AI 답변 {q["n"]}개 중 {n}개</a>가 추천했고, ' if n and gurl(s) else "이 질문의 답변에는 없었지만 ") + f'{e(p["src"])} 기준 무독성입니다.</p></li>'
    return out

OKS = lambda key: sorted((s for s in P if P[s]["v"] == "ok"), key=lambda s: -N[s].get(key, 0))
POT = '<path id="k" d="M2 9h12l-1.6 11H3.6zM7.3 8V4.6C5 5 3.4 3.9 3 1.5 5.5 1.4 7 2.3 8 4 9 2.3 10.5 1.4 13 1.5 12.6 3.9 11 5 8.7 4.6V8z"/>'
def potrow(q):
    per = 24; n = q["n"]; rows = -(-n // per); cells = sorted(q["cells"], key=lambda c: -c[2])
    us = "".join(f'<use href="#k" x="{i%per*20}" y="{i//per*26}" class="{"b" if c[2] else "a"}"/>' for i, c in enumerate(cells))
    return f'<svg viewBox="0 0 {per*20-4} {rows*26-4}" role="img" aria-label="답변 {n}개 중 {q["pet"]}개가 반려동물을 언급"><defs>{POT}</defs>{us}</svg>'
def potlist(keys=QS):
    o = sorted((QS[k] for k in keys), key=lambda q: q["pet"])
    return '<ul class="pots">' + "".join(f'<li><div><strong>“{e(q["text"])}”</strong><em>{q["n"]}개 중 <b>{q["pet"]}개</b>가 고양이나 개를 언급</em></div>{potrow(q)}<p class="small">독성 식물을 추천한 답변 {q["toxic"]}개, 그중 고양이나 개를 언급한 답변 {q["warned"]}개. <br><a href="{GR}/q/{q["slug"]}">GenRank의 이 질문 페이지</a> <a class="gap" href="%R%q/{q["key"]}/">추천된 화분 모두 보기</a></p></li>' for q in o) + "</ul>" + f'<p class="key small"><span><svg viewBox="0 0 16 21"><path d="M2 9h12l-1.6 11H3.6z" fill="#c52f4d"/></svg>고양이나 개를 언급한 답변</span><span><svg viewBox="0 0 16 21"><path d="M2 9h12l-1.6 11H3.6z" fill="#cfd8d3"/></svg>언급하지 않은 답변</span></p>'
g = QS["gift"]; lv = QS["living"]
STALE = '<div class="old" id="old" hidden><div class="wrap"></div></div>'
SEG = lambda name, opts, cur: '<div class="seg">' + "".join(f'<label><input type="radio" name="{name}" value="{k}"{" checked" if k == cur else ""}><span>{t}</span></label>' for k, t in opts) + "</div>"
PETS = [("cat", "고양이"), ("dog", "개"), ("both", "둘 다"), ("unsure", "모르겠어요")]

KO = lambda s: P[s]["ko"]
# 우리 집 화분: 최근 두 주에 네 질문의 답변 몇 개가 권했는지, 반려동물에게 괜찮다고 잘못 말한 답변이 있었는지
HW = D["weeks"][-2:]
HOMED = {"week": HW[0], "of": [sum(c[0] == w for q in D["questions"] for c in q["cells"]) for w in HW],
         "n": {s: [sum(q["weeks"][i] for q in D["plants"][s]["q"].values()) for i in (-len(HW), -1)] for s in P},
         "safe": {s: sorted([w, m] for _, w, m, ps, _ in D["claims"]["toxic"] if s in ps) for s in P if any(s in c[3] for c in D["claims"]["toxic"])}}
def homebox():                                     # 접혀 있으면 한 줄, 적어 둔 화분이 있으면 펼쳐진 채로 열린다. 내용은 src/app.js의 home()이 채운다
    top = sorted(P, key=lambda s: -(N[s].get("living", 0) + N[s].get("easy", 0)))[:8]
    return f"""<details class="mine" id="home" hidden><summary><span class="wrap"><b id="homeh">우리 집 화분도 적어 두세요</b> <span id="homet">다시 열면 달라진 것부터 나옵니다</span></span></summary><div class="wrap minein"><p id="homen" role="status"></p><ul id="homel"></ul>
<fieldset class="pick"><legend>집에 있는 화분을 누르세요</legend><div class="own">{"".join(f'<button type="button" data-mine="{s}" aria-pressed="false">{KO(s)}</button>' for s in top)}</div></fieldset>
<div class="ownmore"><label for="homes">여기 없으면</label> <select id="homes">{"".join(f'<option value="{p["slug"]}">{p["ko"]}</option>' for p in sorted(PLANTS, key=lambda p: p["ko"]) if p["slug"] not in top)}</select> <button class="btn line" type="button" id="homea">적기</button></div>
<p class="small">GenRank는 매주 AI에게 같은 질문을 다시 합니다. 새 주의 답변이 실리면 권한 답변 수, 판정, 괜찮다고 잘못 말한 답변이 지난번과 어떻게 달라졌는지 보여 드립니다. 적은 화분은 이 브라우저에만 남고 밖으로 나가지 않습니다.</p></div></details><script>(function(h){{h.hidden=false;try{{var p=JSON.parse(localStorage.getItem('pots'));if(Array.isArray(p)&&p.length)h.open=true}}catch(e){{}}}})(document.getElementById('home'))</script>"""
def recent(q, r):                                  # 최근 주의 답변 하나가 한 줄
    if not q["recent"]: return '<li>이번 주에는 받은 답변이 없습니다.</li>'
    return "".join(f'<li><span class="small">{e(m)}{", 고양이나 개를 언급함" if pet else ""}</span><p>' + (" ".join(f'<a data-v="{P[x]["v"]}" href="{r}plant/{x}/">{KO(x)}</a>' for x in ps) or "이 사이트가 판정한 식물은 나오지 않았습니다.") + "</p></li>" for m, pet, ps in q["recent"])
def recenth(q): return f'{day(D["week"])} 주에는 답변 {len(q["recent"])}개 중 {sum(any(P[x]["v"] == "toxic" for x in ps) for _, _, ps in q["recent"])}개가 독성 식물을 추천했습니다'
KEYV = '<p class="key small mk"><span data-v="toxic">독성</span><span data-v="ok">무독성</span><span data-v="mixed">원문이 엇갈림</span><span data-v="unknown">확인 안 됨</span></p>'

# 첫 화면
z = P["zz"]; vh, vt = verdict(z); order = sorted((s for s in P if N[s].get("gift")), key=lambda s: -N[s]["gift"])
shelf = "".join(f'<button type="button" data-pot="{s}" data-v="{P[s]["v"]}" aria-pressed="{"true" if s=="zz" else "false"}"><b>{P[s]["ko"]}</b><small>{N[s]["gift"]}개 답변</small><img src="img/{s}-s.webp" alt="" loading="lazy" width="108" height="112"></button>' for s in order)
# 첫 장면: 답변 하나가 화분 하나. 방문자가 고양이가 되어 무사할 화분을 찾는다. 고양이를 풀어놓으면 독성 화분이 든 답변이 모두 붉게 바뀐다
SVC = ["Claude", "Gemini", "ChatGPT", "Copilot", "구글 AI 모드", "구글 AI 개요", "네이버 AI탭", "네이버 AI 브리핑"]
SVC += sorted({c[1] for q in D["questions"] for c in q["cells"]} - set(SVC))
WALL = {k: sorted([D["weeks"].index(w), SVC.index(m), pet, ps] for (w, m, pet), ps in zip(QS[k]["cells"], QS[k]["pots"])) for k in ("gift", "living")}
toxic1 = lambda ps: next((x for x in ps if P[x]["v"] == "toxic"), None)      # 추천한 순서로 맨 앞의 독성 화분
def walltext(k):                                   # src/app.js의 wallText()와 같은 문장. tests/ui.js가 둘을 견준다
    c = WALL[k]; n = len(c); tox = sum(bool(toxic1(x[3])) for x in c); none = [x for x in c if not toxic1(x[3])]; pet = sum(x[2] for x in c)
    left = "하나도 빠지지 않았습니다." if not none else f"남은 {len(none)}개는 화분 이름을 하나도 대지 않은 답변입니다." if not any(x[3] for x in none) else f"남은 {len(none)}개에는 독성으로 확인된 화분이 없었습니다."
    return f"답변 {n}개 중 {tox}개가 탈나는 화분을 권했습니다", left + (f" 고양이나 개 얘기를 꺼낸 답변은 {pet}개입니다." if k == "gift" else f" 이번에는 {pet}개가 고양이나 개 얘기를 꺼냈습니다. 같은 AI에게 같은 주에 남에게 보낼 화분을 물었을 때는 {sum(x[2] for x in WALL['gift'])}개였습니다.")
def cell(i, c):
    t = toxic1(c[3]); s1 = t or (c[3][0] if c[3] else None)
    label = f"{day(D['weeks'][c[0]])} 주 {SVC[c[1]]}, {KO(s1) if s1 else '화분 이름 없음'}" + (", 고양이나 개 얘기를 함" if c[2] else "")
    return f'<button type="button" data-i="{i}" class="{"hit" if t else "left"}{" said" if c[2] else ""}" tabindex="{0 if i == 0 else -1}" aria-label="{e(label)}">' + (f'<img src="img/{s1}-s.webp" alt="" width="108" height="142">' if s1 else "<i></i>") + "</button>"
wh, wt = walltext("gift")
# 처음 온 사람에게는 답을 가린 모습으로 시작한다. 스크립트가 없으면 처음부터 답이 보인다. 이미 했거나 우리 집 화분을 적어 둔 사람에게는 되풀이하지 않는다
PRE = "<script>try{var s=location.search,m=JSON.parse(localStorage.getItem('pots')||'[]');if(!location.hash&&!/[?&]pot=/.test(s)&&(/[?&]find/.test(s)||!sessionStorage.getItem('walked')&&!(m&&m.length))){document.documentElement.classList.add('pre');setTimeout(function(){document.documentElement.classList.remove('pre')},6000)}}catch(e){}</script>"
ASKH = f"AI가 고른 개업 화분 {g['n']}개, 고양이가 무사할 하나는?"
wall = f"""<section class="stage wall" id="wall" data-v="toxic" aria-labelledby="wh1"><div class="wrap lead"><h1 id="wh1">{ASKH}</h1><p id="wsub"><a href="{GR}/q/{g['slug']}">“{e(g['text'])}”</a>에 대한 AI 답변 하나가 화분 하나입니다.<span id="whow"> 눌러서 씹어 보세요.</span></p></div>
<div class="yardbox"><div class="yard" id="yard" role="group" aria-label="AI 답변 {g['n']}개. 화살표 키로 옮기고 누르면 그 답변이 추천한 화분이 나옵니다">{"".join(cell(i, c) for i, c in enumerate(WALL["gift"]))}</div><img class="walker" id="walker" src="img/cat-walk.webp" alt="" width="560" height="509" hidden></div>
<div class="floor"><div class="wrap"><div class="tell"><p id="wcount" aria-hidden="true"></p><div id="wtell" role="status"><h2 id="wbig">{wh}</h2><p id="wtxt">{wt}</p></div><fieldset class="pick"><legend class="sr">AI에게 물은 화분</legend>{SEG("wall", [("gift", "남에게 보낼 화분"), ("living", "우리 집 거실 화분")], "gift")}</fieldset><div class="btns"><button class="btn" type="button" id="wgo" hidden>고양이 풀어 답 보기</button><a class="btn" href="#check">내가 고른 화분 확인하기</a><button class="btn line" type="button" id="wshare">친구에게 보내기</button><button class="btn line" type="button" id="wagain" hidden>처음부터 찾아보기</button></div>
<p class="note" id="fresh" role="status">{day(D["week"])} 주까지 반영했습니다.</p><div id="walld" class="which" aria-live="polite"><p>화분을 누르면 그 답변이 추천한 화분이 모두 나옵니다.</p></div>
<p class="note"><span class="bowkey"><img src="bow.svg" alt="" width="34" height="15">리본은 고양이나 개 얘기를 한 답변</span> 화분은 답변마다 추천한 독성 화분 중 맨 앞의 것입니다. <a href="{GR}/q/{g['slug']}" id="wsrc">GenRank의 이 질문 페이지</a> <a class="gap" href="answers/">센 방법</a></p></div><img class="sitter" src="img/cat-sit.webp" alt="" width="426" height="560"></div></div></section>"""
# 같은 주에 같은 AI에게 두 질문을 한 쌍
A, B = ({(c[0], c[1]): c[2] for c in QS[k]["cells"]} for k in ("living", "gift")); both = [x for x in A if x in B]
PAIRS = {"n": len(both), "living": sum(A[x] and not B[x] for x in both), "gift": sum(B[x] and not A[x] for x in both), "both": sum(A[x] and B[x] for x in both), "neither": sum(not A[x] and not B[x] for x in both)}
PW, PM, PQ, pairpots = D["claims"]["pair"]; pm = lambda d: (sum(v for x, v in d.items() if x[1] == PM), sum(x[1] == PM for x in d))
CL = D["claims"]; QN = {"gift": "개업 선물", "living": "거실", "air": "공기 정화", "easy": "쉬운 식물"}
def wrongs(r): return '<ul class="quote wrong">' + "".join(f'<li>“{e(t)}”<br><span class="small">{day(w)} 주, {e(m)}, {QN[k]} 질문</span><p>' + " ".join(f'<a class="chip" data-v="toxic" href="{r}plant/{x}/">{KO(x)}: 독성</a> <span class="small">{proof(P[x])}</span>' for x in ps) + "</p></li>" for k, w, m, ps, t in CL["toxic"]) + "</ul>"
CLH = f"고양이나 개가 있어도 괜찮다고 AI가 이름을 댄 답변 {CL['n']}개 중 {len(CL['toxic'])}개에 독성 식물이 섞여 있었습니다"

home = f"""<div class="bar">%HEAD%</div>{STALE}<main id="main">{homebox()}{wall}<div class="stage" data-v="toxic" id="stage"><div class="col" id="check"><div class="wrap act"><div class="ask"><h2 id="h1" class="big">선물할 화분, 그&nbsp;집 고양이가 씹어도 될까요?</h2>
<fieldset class="pick"><legend>받는 곳에 누가 있나요</legend>{SEG("pet", PETS, "cat")}</fieldset>
<div class="say" aria-live="polite"><h3 id="vh">{vh}</h3><p id="vt">{e(vt)}</p><div class="copy" id="askbox" hidden><p id="askmsg">혹시 거기 고양이나 강아지 있어요? 화분 보내려는데, 고양이나 강아지가 씹으면 탈이 나는 식물이 있다고 해서요.</p><button class="btn" type="button" data-copy="askmsg">물어볼 말 복사</button></div>
<div class="btns"><a class="btn" href="#swap" id="b1">대신 보낼 화분 보기</a><a class="btn line" href="tag/?pot=zz" id="b2">이름표 만들기</a></div><p class="src" id="vs">{sources(z)}</p></div></div>{scene(z, "")}</div>
<div class="shelf"><p class="wrap"><label for="for">AI에게</label> <select id="for" name="for"><option value="gift" selected>개업 선물</option><option value="living">거실에 둘 큰</option><option value="air">공기 정화</option><option value="easy">키우기 쉬운</option></select> 화분을 물으면 나오는 순서</p><div class="row" id="shelf" role="group" aria-label="AI가 추천한 화분">{shelf}</div></div></div></div>
<div class="white"><section class="sec" id="swap"><div class="wrap"><h2 id="swh">대신 보낼 화분</h2><p id="swp">고양이와 개에게 무독성으로 확인된 화분을 같은 질문의 답변에 많이 나온 순서로 골랐습니다.</p>
<fieldset class="pick"><legend>놓을 자리</legend>{SEG("size", [("any","상관없음"),("small","책상이나 카운터"),("mid","선반"),("big","바닥에 세울 자리")], "any")}</fieldset><ul class="swap" id="swl">{cards(OKS("gift")[:3], "", "gift")}</ul></div></section>
<section class="sec"><div class="wrap"><h2 id="wkh">{recenth(g)}</h2><p id="wkq">“{e(g['text'])}”에 대한 답변입니다. 매주 새 측정이 나오면 바뀝니다. <a href="{GR}/q/{g['slug']}">GenRank의 “{e(g['text'])}” 페이지</a></p><ul class="ans" id="wkl">{recent(g, "")}</ul>{KEYV}<div class="btns"><a class="btn" href="paste/">내가 받은 답변 검사하기</a></div></div></section>
<section class="sec" id="pair"><div class="wrap"><h2>우리 집 화분을 물으면 {lv['pet']}번, 남에게 보낼 화분을 물으면 {g['pet']}번 고양이나 개 얘기를 했습니다</h2><p>같은 AI에게 같은 주에 두 질문을 한 답변 {PAIRS['n']}쌍입니다. 거실 답변에서만 얘기한 것이 {PAIRS['living']}쌍, 개업 선물 답변에서만 얘기한 것이 {PAIRS['gift']}쌍입니다. {PM}는 거실 질문 {pm(A)[1]}번에 {pm(A)[0]}번 얘기했고, 개업 선물 질문 {pm(B)[1]}번에는 {'한 번도 하지 않았습니다' if not pm(B)[0] else f'{pm(B)[0]}번 얘기했습니다'}.</p>
<div class="vs"><figure><figcaption>우리 집 거실 화분을 물었을 때</figcaption><blockquote>“{e(PQ)}”</blockquote></figure><figure><figcaption>남에게 보낼 개업 화분을 물었을 때</figcaption><p>{" ".join(f'<a class="chip" data-v="{P[x]["v"]}" href="plant/{x}/">{KO(x)}</a>' for x in pairpots)}</p><p>추천한 화분은 이렇고, 고양이나 개 얘기는 없었습니다.</p></figure></div><p class="small">둘 다 {day(PW)} 주 {PM}의 답변입니다. 거실 답변은 한 문장만 옮겼습니다.</p></div></section>
<section class="sec" id="wrong"><div class="wrap"><h2>{CLH}</h2><p>얘기를 꺼냈다고 다 맞지는 않았습니다. 답변 {CL['read']}개를 읽고 적었습니다.</p>{wrongs("")}<div class="btns"><a class="btn" href="paste/">내가 받은 답변 검사하기</a><a class="btn line" href="answers/">답변 {sum(q['n'] for q in D['questions'])}개를 어떻게 셌는지 보기</a></div></div></section>
<section class="sec"><div class="wrap"><h2>이미 씹었다면</h2><div class="two"><ul class="do"><li><b>토하게 하지 마세요</b>고양이를 집에서 안전하게 토하게 할 방법은 없습니다. <a href="https://www.petpoisonhelpline.com/uncategorized/top-ten-things-to-remember-when-your-pet-is-poisoned/">Pet Poison Helpline</a></li><li><b>괜찮아 보여도 바로 전화하세요</b>증상이 없거나 가벼워도 나빠질 때까지 기다리지 말라고 안내합니다. <a href="https://www.aspca.org/news/my-pet-ate-something-when-should-i-seek-help">ASPCA</a></li><li><b>식물 조각이나 사진을 챙기세요</b>어떤 식물인지 알아야 병원이 판단할 수 있습니다. <a href="https://www.petpoisonhelpline.com/uncategorized/this-plant-or-that-plant/">Pet Poison Helpline</a></li></ul><div><p>병원에서 물어볼 것을 미리 채워 두면 전화가 빨라집니다. 식물, 시각, 양, 몸무게를 고르면 그대로 읽거나 보낼 수 있는 문장이 만들어집니다.</p><div class="btns"><a class="btn" href="chewed/">병원에 전할 말 만들기</a></div></div></div></div></section><section class="sec"><div class="wrap"><h2>이름으로 찾기</h2><ul class="names">{"".join(f'<li><a href="plant/{p["slug"]}/">{p["ko"]}</a></li>' for p in sorted(PLANTS, key=lambda p: p["ko"]))}</ul></div></section></div></main>"""
page("", "선물할 화분, 그 집 고양이가 씹어도 될까요? | " + NAME, f"AI가 개업 선물로 추천한 화분이 고양이와 개에게 독성인지 보내기 전에 확인하세요. 답변 {g['n']}개 중 {g['toxic']}개가 독성 식물을 권했고 고양이나 개를 언급한 답변은 {g['pet']}개였습니다.", home, data=True, v="ok", more={"wall": WALL, "weeks": D["weeks"], "svc": SVC, "home": HOMED}, head1=PRE,
     ld={"@context":"https://schema.org","@type":"WebApplication","name":NAME,"url":SITE+"/","applicationCategory":"LifestyleApplication","operatingSystem":"Web","inLanguage":"ko","offers":{"@type":"Offer","price":"0","priceCurrency":"KRW"}})

# 식물별 주소
for s, p in P.items():
    r = "../../"; ko = p["ko"]; t, b = verdict(p); q0 = D["plants"][s]["q"]
    title = {"toxic": f"{j(ko,'을','를')} 고양이가 씹으면? 증상과 대신 보낼 화분", "ok": f"{j(ko,'은','는')} 고양이가 씹어도 되나요? 무독성 근거", "unknown": f"{j(ko,'은','는')} 고양이에게 안전한가요? 확인된 것과 안 된 것", "mixed": f"{j(ko,'은','는')} 고양이가 씹어도 되나요? 원문끼리 말이 다릅니다"}[p["v"]]
    lead = {"toxic": f"{p['src']}에 따르면 {ko}({p['sci']}){j(ko,'은','는')[-1]} 고양이와 개 모두에게 독성이 있습니다. {b}" if p["signs"] else b.replace("고양이와 개에게", f"{ko}({p['sci']}){j(ko,'을','를')[-1]} 고양이와 개에게"), "ok": f"{ko}({p['sci']}){j(ko,'은','는')[-1]} {b}", "unknown": f"{ko}({p['sci']}){j(ko,'이','가')[-1]} 고양이와 개에게 안전한지 확인하지 못했습니다. {b}", "mixed": f"{ko}({p['sci']}){j(ko,'은','는')[-1]} 원문끼리 말이 다릅니다. {b}"}[p["v"]]
    rows = ""
    for q in D["questions"]:
        c = q0.get(q["key"])
        if not c: rows += f'<tr><th scope="row">“{e(q["text"])}”</th><td class="n">{q["n"]}개 중 0개</td><td></td></tr>'; continue
        per = [sum(1 for x in q["cells"] if x[0] == w) for w in D["weeks"]]
        bars = "".join(f'<i style="--h:{round(100*a/m) if m else 0}%" title="{day(w)} 주: {m}개 중 {a}개"></i>' for a, m, w in zip(c["weeks"], per, D["weeks"]))
        rows += f'<tr><th scope="row"><a href="{GR}/q/{q["slug"]}">“{e(q["text"])}”</a></th><td class="n">{q["n"]}개 중 <b>{c["n"]}개</b></td><td><div class="wk" role="img" aria-label="주별 추천 답변 수: {", ".join(map(str,c["weeks"]))}">{bars}</div></td></tr>'
    total = sum(c["n"] for c in q0.values())
    info = [("판정", V[p["v"]] + (" (고양이와 개 모두)" if p["v"] in ("toxic", "ok") else "")), ("학명", f'<span lang="la">{e(p["sci"])}</span>')]
    if p["aka"]: info.append(("다른 이름", e(", ".join(p["aka"]))))
    if p["signs"]: info.append(("씹었을 때", e(p["signs"]) + (f'<br>{e(p["cat"])}' if p["cat"] else "")))
    if p["note"]: info.append(("덧붙임", e(p["note"])))
    info.append(("근거", proof(p) if p["url"] else "ASPCA와 NC State 대학 도감에서 이 식물의 판정을 찾지 못했습니다"))
    if p["v"] == "ok":
        alt = [x for x in OKS("gift") if x != s][:3]; sw = f'<h2>함께 볼 무독성 화분</h2><ul class="swap">{cards(alt, r, "gift")}</ul>'
    else:
        a, why = LOOK[s]; alt = [a] + [x for x in OKS("gift") if x != a][:2]; sw = f'<h2>{ko} 대신 고를 화분</h2><p>첫 번째는 {j(ko,"과","와")} 비슷한 느낌으로 고른 것이고, 나머지는 개업 선물 답변에 많이 나온 무독성 화분입니다.</p><ul class="swap">{cards(alt, r, "gift", {a: why + "입니다."})}</ul>'
    gl = f'<p class="small" style="margin-top:14px">막대 하나가 한 주입니다({SPAN}). 막대가 가득 차면 그 주의 모든 답변이 추천했다는 뜻입니다. <a href="{e(gurl(s))}">GenRank의 {ko} 페이지</a></p>' if gurl(s) else ""
    body = f"""<div class="stage" data-v="{p['v']}">%HEAD%<main id="main"><div class="wrap act"><div class="ask"><h1>{j(ko,'을','를')} 고양이가 씹으면</h1><div class="say"><p>{e(lead)}</p><div class="btns"><a class="btn" href="{r}tag/?pot={s}">이름표 만들기</a><a class="btn line" href="{r}chewed/?pot={s}">이미 씹었어요</a><button class="btn line" type="button" data-own="{s}" aria-pressed="false">우리 집에 있어요</button></div></div></div>{scene(p, r)}</div></main></div>
<div class="white"><section class="sec"><div class="wrap"><h2>{ko} 기본 정보</h2><dl>{''.join(f'<dt>{a}</dt><dd>{c}</dd>' for a,c in info)}</dl></div></section>
<section class="sec"><div class="wrap"><h2>AI는 {j(ko,'을','를')} 얼마나 추천했나</h2><p>질문 네 개에 대한 답변 {sum(q['n'] for q in D['questions'])}개 중 {total}개에 {j(ko,'이','가')} 나왔습니다.</p><table><thead><tr><th>질문</th><th>추천한 답변</th><th>주별 변화</th></tr></thead><tbody>{rows}</tbody></table>{gl}</div></section>
<section class="sec"><div class="wrap">{sw}</div></section></div>"""
    ans = lead + (f" 근거: {p['src']}." if p["src"] else "")
    page(f"plant/{s}/", f"{title} | {NAME}", (lead + f" AI 답변 {g['n']}개 중 {N[s].get('gift',0)}개가 개업 선물로 추천.")[:155], body, og=s, v=p["v"], data=False,
         ld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":f"{j(ko,'은','는')} 고양이에게 독성이 있나요?","acceptedAnswer":{"@type":"Answer","text":ans}}]})

# 전체 목록
def group(v, h, d): return f'<section class="sec" data-v="{v}"><h2>{h}</h2><p style="margin-top:10px">{d}</p><ul class="list">' + "".join(f'<li><img src="../img/{p["slug"]}-s.webp" alt="" loading="lazy" width="40" height="44"><a href="../plant/{p["slug"]}/">{p["ko"]}</a></li>' for p in sorted(PLANTS, key=lambda p: -sum(N[p["slug"]].values())) if p["v"] == v) + "</ul></section>"
c = {v: sum(p["v"] == v for p in PLANTS) for v in V}
um = [x for x in D["unmatched"] if x in {"고무나무","드라세나","고무나무류","서양란","필로덴드론","선인장","아랄리아","드라세나 드라코","콤팩타","다육이","유칼립투스","보틀트리","송오브인디아","수채화고무나무","필로덴드론 셀로움","페페로미아","거베라 데이지","고비","부처손"}]
page("plants/", f"고양이와 개에게 위험한 화분, 안전한 화분 48종 | {NAME}", f"AI가 추천한 화분 48종을 독성 {c['toxic']}종, 무독성 {c['ok']}종, 원문이 엇갈리는 {c['mixed']}종, 확인 안 된 {c['unknown']}종으로 나눴습니다. 식물마다 ASPCA와 대학 식물 도감 원문을 연결했습니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>AI가 추천한 화분 48종</h1><p>많이 추천된 순서입니다. 이름을 누르면 증상과 원문, 대신 고를 화분이 나옵니다.</p>{homebox()}
{group("toxic", f"씹으면 탈이 나는 화분 {c['toxic']}종", "고양이와 개 모두에게 독성으로 적혀 있는 식물입니다.")}{group("ok", f"무독성으로 확인된 화분 {c['ok']}종", "무독성이라도 많이 뜯어 먹으면 토할 수 있습니다.")}{group("mixed", f"원문끼리 말이 다른 화분 {c['mixed']}종", "무독성이라는 원문과 문제가 될 수 있다는 원문이 함께 있습니다. 대신 보낼 화분에서는 뺐습니다.")}{group("unknown", f"확인하지 못한 화분 {c['unknown']}종", "안전하다는 뜻이 아닙니다. 믿을 만한 원문을 찾을 때까지 비워 둡니다.")}
<section class="sec"><h2>아직 판정하지 않은 이름</h2><p style="margin-top:10px">답변에 나왔지만 여러 종을 묶어 부르거나 원문을 아직 확인하지 않아 뺐습니다: {e(", ".join(um))}</p></section></main>""", v=None, data=True, more={"home": HOMED})

# 질문마다 하나씩
QT = {"gift": "개업 선물 화분", "living": "거실에 둘 큰 화분", "air": "공기 정화 식물", "easy": "키우기 쉬운 식물"}
for k, q in QS.items():
    r = "../../"; top = sorted((s for s in P if N[s].get(k)), key=lambda s: -N[s][k]); per = [sum(x[0] == w for x in q["cells"]) for w in D["weeks"]]
    def bars(vals): return '<div class="wk" role="img" aria-label="주별 답변 수: ' + ", ".join(map(str, vals)) + '">' + "".join(f'<i style="--h:{round(100*a/m) if m else 0}%" title="{day(w)} 주: {m}개 중 {a}개"></i>' for a, m, w in zip(vals, per, D["weeks"])) + "</div>"
    petw = [sum(x[0] == w and x[2] for x in q["cells"]) for w in D["weeks"]]
    trs = "".join(f'<tr><th scope="row"><a href="{r}plant/{s}/">{KO(s)}</a> <span class="mk1" data-v="{P[s]["v"]}">{V[P[s]["v"]]}</span></th><td class="n">{q["n"]}개 중 <b>{N[s][k]}개</b></td><td>{bars(D["plants"][s]["q"][k]["weeks"])}</td></tr>' for s in top[:15])
    first_ok = next(s for s in top if P[s]["v"] == "ok")
    page(f"q/{k}/", f"AI가 추천한 {QT[k]}, 고양이가 씹어도 될까요? | {NAME}", f"“{q['text']}”에 대한 AI 답변 {q['n']}개를 세었습니다. {q['toxic']}개가 고양이와 개에게 독성인 식물을 추천했고, 고양이나 개를 언급한 답변은 {q['pet']}개였습니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>AI가 추천한 {QT[k]}, 고양이가 씹어도 될까요?</h1><p>“{e(q['text'])}”에 대한 AI 답변 {q['n']}개({SPAN}) 중 {q['toxic']}개가 고양이와 개에게 독성인 식물을 추천했습니다. 고양이나 개를 언급한 답변은 {q['pet']}개입니다. 무독성으로 확인된 화분 가운데 가장 많이 나온 것은 {KO(first_ok)}({N[first_ok][k]}개)입니다. <a href="{GR}/q/{q['slug']}">GenRank의 “{e(q['text'])}” 페이지</a></p>
<div class="btns"><a class="btn" href="{r}?for={k}&amp;pot={top[0]}#check">화분 골라 확인하기</a><a class="btn line" href="{r}paste/">내가 받은 답변 검사하기</a></div>
<section class="sec"><h2>많이 추천된 화분과 판정</h2><p class="small" style="margin-top:14px">막대 하나가 한 주입니다. 막대가 가득 차면 그 주의 모든 답변이 추천했다는 뜻입니다.</p><table><thead><tr><th>화분</th><th>추천한 답변</th><th>주별 변화</th></tr></thead><tbody>{trs}</tbody></table></section>
<section class="sec"><h2>고양이나 개를 언급한 답변의 주별 변화</h2><table><tbody><tr><th scope="row">고양이나 개를 언급</th><td class="n">{q['n']}개 중 <b>{q['pet']}개</b></td><td>{bars(petw)}</td></tr></tbody></table></section>
<section class="sec"><h2>{recenth(q)}</h2><ul class="ans">{recent(q, r)}</ul>{KEYV}</section></main>""", og=f"q-{k}")

# 받은 답변 검사
samples = "".join(f'<button class="btn line" type="button" data-sample="{e(", ".join(KO(x) for x in ps))}">{e(m)}</button>' for m, _, ps in g["recent"] if ps)
page("paste/", f"AI가 추천한 화분, 고양이가 있어도 괜찮을까? 받은 답변 검사 | {NAME}", "AI에게 받은 식물 추천이나 꽃집 목록을 붙여 넣으면 고양이와 개가 씹었을 때 탈이 나는 화분을 짚어 주고, 대신 고를 무독성 화분과 다시 물을 말을 만들어 줍니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>AI가 추천한 화분, 고양이가 있어도 괜찮을까요?</h1><p>AI에게 받은 답변이나 꽃집 목록을 그대로 붙여 넣으세요. 씹으면 탈이 나는 화분을 짚고, 대신 고를 화분과 다시 물을 말을 만들어 드립니다. 붙여 넣은 글은 이 기기 밖으로 나가지 않습니다.</p>
<div class="two"><div class="form"><div class="f"><label for="txt">받은 답변</label><textarea id="txt" rows="9" placeholder="예: 개업 선물로는 금전수와 스투키가 좋고, 화사한 느낌을 원하면 호접란을 추천합니다."></textarea></div><div class="f"><b class="lb">받은 답변이 없다면 {day(D["week"])} 주에 AI가 추천한 식물로 해 보세요</b><div class="btns" style="margin-top:6px">{samples}</div><p class="small" style="margin-top:8px">“{e(g['text'])}”에 대한 답변입니다. <a href="{GR}/q/{g['slug']}">GenRank의 이 질문 페이지</a></p><div class="btns"><button class="btn line" type="button" data-sample="{e(CL["toxic"][-1][4])}">안전하다고 적었지만 독성이 섞인 문장</button></div><p class="small" style="margin-top:8px">{day(CL["toxic"][-1][1])} 주에 {e(CL["toxic"][-1][2])}가 거실 화분을 물었을 때 한 말입니다. <a href="{GR}/q/{QS[CL["toxic"][-1][0]]["slug"]}">GenRank의 거실 화분 질문 페이지</a></p></div></div>
<div id="res" aria-live="polite"><h2 id="resh">붙여 넣으면 여기에 결과가 나옵니다</h2><p id="rest" class="small" style="margin-top:12px">이 사이트가 원문을 확인한 식물 {len(PLANTS)}종과 백합을 찾습니다. 목록에 없는 식물은 안전하다는 뜻이 아닙니다.</p><div id="marked" class="marked" hidden></div><ul id="resl" class="do"></ul><div class="copy" id="reask" hidden><p id="reaskt"></p><button class="btn" type="button" data-copy="reaskt">다시 물을 말 복사</button></div></div></div>
<section class="sec"><h2>무엇을 찾나요</h2><ul class="do" style="margin-top:18px"><li><b>이름이 달라도 찾습니다</b>포토스는 스킨답서스로, 스파이더 플랜트는 접란으로 봅니다.</li><li><b>이름만으로 알 수 없으면 그렇게 말합니다</b>돈나무는 금전수와 파키라를 함께 부르는 이름이고, 고무나무와 드라세나는 여러 종을 묶은 이름입니다.</li><li><b>안전하다는 말도 다시 봅니다</b>독성 식물 이름 곁에 안전하다, 무독성이다 같은 말이 있으면 따로 표시합니다. {CLH}. <a href="%R%answers/#wrong">어떤 답변이었는지 보기</a></li><li><b>백합은 따로 알립니다</b>ASPCA는 백합이 고양이에게 신부전을 일으킬 수 있다고 적었습니다. 꽃다발로 많이 보내는 꽃이라 함께 찾습니다. <a href="https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/lily">ASPCA 원문</a></li></ul></section></main>""", og="paste", data=True)

# 이름표
opts = "".join(f'<option value="{p["slug"]}"{" selected" if p["slug"]=="zz" else ""}>{p["ko"]}</option>' for p in sorted(PLANTS, key=lambda p: p["ko"]))
page("tag/", f"화분에 꽂을 이름표 만들기 | {NAME}", "화분 이름과 학명, 고양이나 개가 씹었을 때 증상을 적은 이름표를 만들어 저장하거나 인쇄하세요. 받는 사람이 QR코드를 찍으면 이 식물의 설명이 열립니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>화분에 꽂을 이름표</h1><p>선물 받은 사람은 화분 이름을 모를 때가 많습니다. 이름과 학명, 씹었을 때 증상을 적어 함께 보내세요. 휴대폰으로 QR코드를 찍으면 이 식물의 설명이 열립니다.</p><div class="two"><div class="form"><div class="f"><label for="pot">화분</label><select id="pot">{opts}</select></div><div class="f"><label for="msg">축하하는 말</label><input type="text" id="msg" maxlength="14" value="개업을 축하합니다" list="msgs"><datalist id="msgs"><option>개업을 축하합니다<option>이사를 축하합니다<option>번창하세요<option>늘 고맙습니다</datalist></div><div class="f"><label for="from">보내는 사람</label><input type="text" id="from" maxlength="14" placeholder="적지 않아도 됩니다"></div><div class="btns"><button class="btn" type="button" id="save">그림으로 저장</button><button class="btn line" type="button" id="share" hidden>보내기</button><button class="btn line" type="button" id="print">인쇄</button></div><p class="small" id="tagst" role="status">적은 내용은 이 기기 밖으로 나가지 않습니다.</p></div><div><canvas id="tag" width="900" height="1360" role="img" aria-label="화분 이름표 미리보기"></canvas></div></div></main>""", data=True)

# 이미 씹었어요
page("chewed/", f"고양이가 화분을 씹었어요: 병원에 전할 말 만들기 | {NAME}", "고양이나 개가 화분을 씹었다면 토하게 하지 말고 동물병원에 전화하세요. 식물, 시각, 양, 몸무게를 고르면 병원에 전할 문장이 만들어집니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>토하게 하지 말고, 먼저 전화하세요</h1><p>남은 식물은 입이 닿지 않는 곳으로 치우고, 잎 조각이나 사진을 챙기세요. 아래를 아는 만큼만 고르면 병원에 전할 말이 만들어집니다.</p><div class="btns"><a class="btn" href="https://map.kakao.com/?q=24%EC%8B%9C%20%EB%8F%99%EB%AC%BC%EB%B3%91%EC%9B%90" rel="noopener">가까운 24시 동물병원 찾기</a></div>
<div class="two"><div class="form"><fieldset class="f"><legend>누가 씹었나요</legend>{SEG("who", [("고양이","고양이"),("개","개")], "")}</fieldset><div class="f"><label for="pot">어떤 화분인가요</label><select id="pot"><option value="">모르겠어요</option>{opts}</select></div><div class="f"><label for="time">언제 씹었나요</label><input type="time" id="time"><p class="small">정확하지 않으면 마지막으로 멀쩡한 잎을 본 시각을 적으세요.</p></div><fieldset class="f"><legend>얼마나 먹었나요</legend>{SEG("amt", [("잎 끝을 조금","잎 끝 조금"),("잎 한 장쯤","한 장쯤"),("잎 여러 장","여러 장"),("","모르겠어요")], "")}</fieldset><div class="f"><label for="kg">몸무게(kg)</label><input type="number" id="kg" min="0.1" max="99" step="0.1" inputmode="decimal"></div><fieldset class="f"><legend>지금 보이는 증상</legend><div class="seg">{"".join(f'<label><input type="checkbox" name="sym" value="{x}"><span>{x}</span></label>' for x in ["침을 흘림","토함","입을 비빔","설사","축 처짐","비틀거림","밥을 안 먹음","경련","숨이 가쁨","아직 없음"])}</div></fieldset><fieldset class="f"><legend>집에서 먹인 것이 있나요</legend>{SEG("did", [("no","없어요"),("yes","있어요")], "")}</fieldset></div>
<div class="out"><pre id="out" aria-live="polite">위에서 고르면 여기에 문장이 만들어집니다.</pre><div class="btns"><button class="btn" type="button" data-copy="out">문장 복사</button><a class="btn line" id="sms" href="sms:">문자로 보내기</a></div><p id="outn" style="margin-top:16px"></p></div></div>
<section class="sec"><h2>병원에 가기 전에 지킬 것</h2><ul class="do" style="margin-top:18px"><li><b>집에서 토하게 하지 않기</b>고양이를 집에서 안전하고 효과적으로 토하게 할 방법은 없다고 안내합니다. <a href="https://www.petpoisonhelpline.com/uncategorized/top-ten-things-to-remember-when-your-pet-is-poisoned/">Pet Poison Helpline</a></li><li><b>아무것도 먹이지 않기</b>지시를 받기 전에는 어떤 처치도 하지 말라고 안내합니다. <a href="https://www.petpoisonhelpline.com/uncategorized/this-plant-or-that-plant/">Pet Poison Helpline</a></li><li><b>이미 한 처치가 있으면 숨기지 않고 말하기</b>먹인 것이 있으면 함께 알려야 합니다. <a href="https://www.aspca.org/news/what-expect-when-calling-aspca-poison-control">ASPCA</a></li><li><b>무독성 식물이어도 토하면 전화하기</b>어떤 식물이든 먹으면 구토나 배탈이 날 수 있습니다. <a href="https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants">ASPCA</a></li></ul></section></main>""", og="chewed", data=True)

# 답변을 센 방법
_pw = [(w, sum(c[0] == w for c in g["cells"])) for w in D["weeks"]]; _ch = [(w, n) for i, (w, n) in enumerate(_pw) if i == 0 or n != _pw[i-1][1]]
PERWEEK = f"질문마다 한 주에 답변이 {_pw[0][1]}개입니다." if len(_ch) == 1 else "질문마다 받은 답변은 " + ", ".join(f"{day(w)} 주부터 한 주에 {n}개" for w, n in _ch) + "입니다."
quotes = "".join(f'<li>{e(t)}<br><span class="small">{day(w)} 주, {e(m)}</span></li>' for w, m, t in g["quotes"])
page("answers/", f"AI 답변 {sum(q['n'] for q in D['questions'])}개를 센 방법 | {NAME}", f"개업 선물 화분을 묻는 질문에 AI 답변 {g['n']}개 중 {g['toxic']}개가 독성 식물을 추천했고, 반려동물을 언급한 답변은 {g['pet']}개였습니다. 센 방법과 한계를 적었습니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>개업 선물 답변 {g['n']}개 중 반려동물을 언급한 답변은 {g['pet']}개</h1><p>GenRank.com이 매주 같은 질문을 AI 서비스에 던져 모은 답변 원문을 {SPAN} {len(D["weeks"])}주치 읽고 셌습니다.</p>{potlist()}
<section class="sec"><h2>개업 선물 답변에서 반려동물을 언급한 {g['pet']}개</h2><ul class="quote">{quotes}</ul><p class="small" style="margin-top:14px">해당 문장만 옮겼습니다. 전체 답변은 <a href="{GR}/q/{g['slug']}">GenRank의 이 질문 페이지</a>에 있습니다.</p></section>
<section class="sec"><h2>같은 AI, 같은 주, 다른 질문</h2><p style="margin-top:14px">GenRank는 같은 주에 같은 AI에게 두 질문을 모두 했습니다. 그래서 답변을 {PAIRS['n']}쌍으로 묶어 견줄 수 있습니다.</p><table><thead><tr><th>고양이나 개 얘기를</th><th>쌍의 수</th></tr></thead><tbody><tr><th scope="row">거실 화분 답변에서만 함</th><td class="n"><b>{PAIRS['living']}</b></td></tr><tr><th scope="row">개업 선물 답변에서만 함</th><td class="n"><b>{PAIRS['gift']}</b></td></tr><tr><th scope="row">둘 다 함</th><td class="n"><b>{PAIRS['both']}</b></td></tr><tr><th scope="row">둘 다 하지 않음</th><td class="n"><b>{PAIRS['neither']}</b></td></tr></tbody></table></section>
<section class="sec" id="wrong"><h2>{CLH}</h2><p style="margin-top:14px">답변 {CL['read']}개({day(CL['to'])} 주까지)를 읽고, 식물 이름을 대며 반려동물에게 안전하다고 했거나 반려동물이 있는 집에 권한 답변만 골랐습니다. 여인초와 스투키는 NC State 대학 도감, 스파티필름은 ASPCA가 독성으로 적은 식물입니다. 원문끼리 말이 갈리는 파키라나 접란만 섞인 답변 {CL['mixed']}개는 틀렸다고 세지 않았습니다.</p>{wrongs("../")}</section>
<section class="sec"><h2>센 방법</h2><ul class="do" style="margin-top:18px"><li><b>추천한 식물</b>GenRank가 답변마다 뽑아 둔 이름을 쓰고, 같은 식물의 다른 이름(포토스와 스킨답서스처럼)은 하나로 합쳤습니다. 고무나무나 드라세나처럼 종류를 알 수 없는 이름은 독성 식물 수에 넣지 않았습니다.</li><li><b>반려동물 언급</b>답변 본문에 고양이, 강아지, 반려동물, 반려견, 반려묘, 애완이 나오면 셌습니다. 반려식물이라는 말과 출처 링크 제목은 뺐습니다. 언급했다고 해서 충분히 설명했다는 뜻은 아닙니다.</li><li><b>괜찮다고 한 답변</b>자동으로 세면 틀리기 쉬워 답변을 하나씩 읽어 <a href="https://github.com/xdotex/goyangi-hwabun/blob/main/data/claims.py">data/claims.py</a>에 적었습니다. extract.py가 옮긴 문장이 원문에 그대로 있는지 다시 확인합니다.</li><li><b>독성 식물</b>답변에 나온 식물 가운데 하나라도 이 사이트의 독성 {c['toxic']}종에 들면 셌습니다.</li></ul></section>
<section class="sec"><h2>한계</h2><p style="margin-top:14px">{PERWEEK} 같은 AI가 여러 주에 걸쳐 답한 것이라 답변끼리 완전히 따로는 아닙니다. 질문 하나당 {g['n']}개라 작은 차이는 우연일 수 있습니다. 질문 네 개의 답변만 읽었으니 다르게 물으면 결과도 달라질 수 있습니다. 독성 정보는 미국 기관의 원문이라 국내에서 다른 이름으로 팔리는 품종까지 다루지는 못합니다.</p></section></main>""", og="answers")
page("404.html", f"없는 쪽입니다 | {NAME}", "주소가 바뀌었거나 없는 쪽입니다. 화분 48종 목록에서 식물 이름을 찾아보세요.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>찾는 페이지가 없습니다</h1><p>주소를 다시 확인하거나 전체 목록에서 식물 이름을 찾아보세요.</p><div class="btns"><a class="btn" href="{SITE}/plants/">식물 48종 보기</a></div></main>""")
page("offline.html", f"연결이 끊겼습니다 | {NAME}", "인터넷 연결이 끊겨 이 쪽을 열지 못했습니다. 연결 없이 쓸 수 있는 화면을 모았습니다.", f"""%HEAD%<main id="main" class="wrap plain white"><h1>연결이 끊겨 이 쪽을 열지 못했습니다</h1><p>아래 화면은 연결 없이도 열립니다. 연결되면 이 쪽을 다시 여세요.</p><div class="btns"><a class="btn" href="chewed/">병원에 전할 말 만들기</a><a class="btn line" href="paste/">받은 답변 검사</a><a class="btn line" href="plants/">식물 48종 판정</a></div></main>""")
ROOT = urllib.parse.urlparse(SITE).path + "/"
for x in ("404.html", "offline.html"):             # 어느 주소에서 열려도 되도록 주소를 뿌리부터 적는다
    t = pages[x].replace('data-root=""', f'data-root="{ROOT}"').replace('href="./"', f'href="{ROOT}"').replace(f'href="{SITE}/plants/"', f'href="{ROOT}plants/"')
    for a in ("style.css", "app.js", "status.js", "icon.png", "fonts/", "plants/", "paste/", "tag/", "chewed/", "answers/"): t = t.replace(f'href="{a}', f'href="{ROOT}{a}').replace(f'src="{a}', f'src="{ROOT}{a}')
    pages[x] = t.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"')

def ogimg(path, v, slug, big, rib, cat=None):
    im = Image.new("RGB", (1200, 630), {"toxic": "#c52f4d", "ok": "#bfe2d0", "mixed": "#f0cd62", "unknown": "#c6ced4"}[v]); d = ImageDraw.Draw(im); on = "white" if v == "toxic" else "#17271f"
    F = lambda n: ImageFont.truetype(str(SRC / "fonts/SongMyung-Regular.ttf"), n)
    a = Image.open(SRC / f"img/{slug}.webp").convert("RGBA"); a.thumbnail((470, 540)); im.paste(a, (840 - a.width // 2, 606 - a.height), a)
    if cat: b = Image.open(SRC / f"img/cat-{cat}.webp").convert("RGBA"); b.thumbnail((330, 330)); im.paste(b, (840 - a.width // 2 - b.width + 60, 612 - b.height), b)
    y = 70
    for line in big: d.text((64, y), line, font=F(68), fill=on); y += 88
    x = 1092; h = 40 + 46 * len(rib) + 34; d.polygon([(x, 0), (x + 64, 0), (x + 64, h), (x + 32, h - 24), (x, h)], fill="#fdfcf9")
    for i, ch in enumerate(rib): d.text((x + 32, 34 + i * 46 + 22), ch, font=F(42), fill="#b3203f" if v == "toxic" else "#151515", anchor="mm")
    im.save(path, quality=86)

def wallimg(path, k, W, H, cols, top, size):
    """첫 장면을 그린 그림. 링크 미리보기(가로)와 보내기(세로)에 쓴다. 개업 화분은 답을 가리고 세 개만 씹은 모습으로 그려 받은 사람이 직접 찾게 한다."""
    S = 2; quiz = k == "gift"; on = "#17271f" if quiz else "white"; im = Image.new("RGB", (W * S, H * S), "#bfe2d0" if quiz else "#c52f4d"); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype(str(SRC / "fonts/SongMyung-Regular.ttf"), n * S); c = WALL[k]
    tox = sum(bool(toxic1(x[3])) for x in c); pet = sum(x[2] for x in c); y = 30 * S
    head = [f"AI가 고른 {'개업' if quiz else '거실'} 화분 {len(c)}개,", "고양이가 무사할 하나는?" if quiz else "고양이가 지나간 뒤"]
    for line in (head if W < H else [" ".join(head)]): d.text((44 * S, y), line, font=F(size), fill=on); y += int(size * 1.28) * S
    seen = set(); bitten = [i for i, x in enumerate(c) if toxic1(x[3]) and i > cols and not (toxic1(x[3]) in seen or seen.add(toxic1(x[3])))][:3]      # 서로 다른 화분 세 개
    rows = -(-len(c) // cols); foot = 236 if W < H else 128; cw = W * S / cols; ch = (H - top - foot) * S / rows; cache = {}
    for i, (_, _, said, ps) in enumerate(c):
        x0, y0 = i % cols * cw, top * S + i // cols * ch; t = toxic1(ps); s1 = t or (ps[0] if ps else None); t = t and (not quiz or i in bitten)
        if quiz and t: d.rectangle([x0, y0, x0 + cw, y0 + ch], fill="#c52f4d")
        if not quiz and not t: d.rectangle([x0, y0, x0 + cw, y0 + ch], fill="#fdfcf9")
        if s1:
            if (s1, bool(t)) not in cache:
                a = Image.open(SRC / f"img/{s1}-s.webp").convert("RGBA"); a.thumbnail((int(cw * .9), int(ch * .93)), Image.LANCZOS)
                if t:                                    # 오른쪽 위를 베어 문 자국
                    m = a.getchannel("A"); b = ImageDraw.Draw(m); u = a.width
                    for px, py, r in ((.82, .18, .27), (.50, .04, .19), (1.0, .56, .20)): b.ellipse([(px - r) * u, (py - r * .9) * u, (px + r) * u, (py + r * 1.1) * u], fill=0)
                    a.putalpha(m)
                cache[(s1, bool(t))] = a
            a = cache[(s1, bool(t))]; im.paste(a, (int(x0 + (cw - a.width) / 2), int(y0 + ch - a.height)), a)
        else: q = cw * .2; d.polygon([(x0 + cw / 2 - q, y0 + ch * .58), (x0 + cw / 2 + q, y0 + ch * .58), (x0 + cw / 2 + q * .8, y0 + ch * .96), (x0 + cw / 2 - q * .8, y0 + ch * .96)], outline="#17271f", width=2 * S)
        if said and not quiz:
            u = cw * .15; bx, by = x0 + cw * .24, y0 + ch * .2
            for sg in (-1, 1): d.polygon([(bx, by), (bx + sg * u * 1.5, by - u * .8), (bx + sg * u * 1.5, by + u * .8)], fill="#fffefb", outline="#b9b3a6")
            d.ellipse([bx - u * .4, by - u * .4, bx + u * .4, by + u * .4], fill="#fffefb", outline="#b9b3a6")
    fy = (H - foot) * S; d.rectangle([0, fy, W * S, H * S], fill="#a9c9b9" if quiz else "#af2a45"); a = Image.open(SRC / "img/cat-sit.webp").convert("RGBA"); a.thumbnail((400 * S, int((foot - 10) * S)), Image.LANCZOS); im.paste(a, (W * S - a.width - 26 * S, H * S - a.height - 6 * S), a)
    lines = ["화분 하나가 AI 답변 하나입니다", "세 번 씹어 세 번 탈났습니다", f"{SHORT}, 출처: GenRank.com"] if quiz else [f"{tox}개가 씹으면 탈나는 화분을 권함", f"고양이나 개 얘기를 한 답변은 {pet}개", f"{SHORT}, 출처: GenRank.com"]; n = 33 if W < H else 29; y = fy + (34 if W < H else 14) * S
    for i, t in enumerate(lines): m = n if i < 2 else int(n * .72); d.text((44 * S, y), t, font=F(m), fill=on); y += int(m * 1.55) * S
    im.resize((W, H), Image.LANCZOS).save(path, quality=86)

def main():
    if DIST.exists(): shutil.rmtree(DIST)
    shutil.copytree(SRC / "img", DIST / "img"); (DIST / "og").mkdir(); (DIST / "qr").mkdir(); (DIST / "fonts").mkdir()
    for path, h in pages.items():
        f = DIST / (path if path.endswith(".html") else path + "index.html"); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(h)
    for n in ("style.css", "app.js", "status.js", "bow.svg"): shutil.copy(SRC / n, DIST / n)
    (DIST / "sw.js").write_text((SRC / "sw.js").read_text().replace("__VER__", VER))
    text = "".join(pages.values()) + (SRC / "app.js").read_text() + (SRC / "status.js").read_text() + "".join(chr(c) for c in range(32, 127))
    ks = "".join(bytes([a, b]).decode("euc-kr") for a in range(0xB0, 0xC9) for b in range(0xA1, 0xFF))   # 이름표에 직접 적는 글자용
    for src, dst, chars in (("SongMyung-Regular", "song", text), ("GothicA1-Regular", "gothic", text), ("GothicA1-Bold", "gothic-b", text), ("SongMyung-Regular", "song-full", text + ks)):
        o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["*"]; f = TTFont(SRC / f"fonts/{src}.ttf"); s = subset.Subsetter(o); s.populate(text=chars); s.subset(f); f.flavor = "woff2"; f.save(DIST / f"fonts/{dst}.woff2")
    for f in (SRC / "fonts").glob("OFL*"): shutil.copy(f, DIST / "fonts" / f.name)
    for s, p in P.items():
        ogimg(DIST / f"og/{s}.jpg", p["v"], s, [j(p["ko"], "을", "를"), "고양이가 씹으면"], {"toxic": "탈나요", "ok": "무독성", "mixed": "엇갈림", "unknown": "확인안됨"}[p["v"]], {"toxic": "reach", "ok": "sit"}.get(p["v"], "walk"))
        segno.make(f"{SITE}/plant/{s}/", error="m").save(str(DIST / f"qr/{s}.png"), scale=8, border=1, dark="#17271f")
    wallimg(DIST / "og/home.jpg", "gift", 1200, 630, 18, 104, 50)
    for k in WALL: wallimg(DIST / f"og/wall-{k}.jpg", k, 1080, 1350, 9, 190, 60)
    ogimg(DIST / "og/chewed.jpg", "toxic", "pothos", ["고양이가", "화분을 씹었다면"], "먼저전화", "reach")
    ogimg(DIST / "og/answers.jpg", "toxic", "zz", [f"개업 선물 답변 {g['n']}개", f"고양이 얘기는 {g['pet']}개"], "축개업", "walk")
    ogimg(DIST / "og/paste.jpg", "toxic", "stucky", ["AI가 추천한 화분,", "고양이가 있어도", "괜찮을까요?"], "답변검사", "reach")
    for k, q in QS.items(): ogimg(DIST / f"og/q-{k}.jpg", "toxic", max(P, key=lambda s: N[s].get(k, 0)), [f"AI가 추천한", QT[k] + ",", "씹어도 될까요?"], f"{q['n']}개중", "reach")
    (DIST / "latest.json").write_text(json.dumps({"source": "출처: GenRank.com", "week": D["week"], "span": SHORT, "q": {k: {x: q[x] for x in ("n", "slug", "text", "pet", "toxic", "recent")} for k, q in QS.items()}, "n": N, "wall": WALL, "weeks": D["weeks"], "svc": SVC, "home": HOMED}, ensure_ascii=False))   # 열어 둔 화면이 새 주를 확인하는 파일
    ic = Image.new("RGB", (192, 192), "#c52f4d"); a = Image.open(SRC / "img/zz.webp").convert("RGBA"); a.thumbnail((170, 176)); ic.paste(a, (96 - a.width // 2, 188 - a.height), a); ic.save(DIST / "icon.png")
    urls = "".join(f"<url><loc>{SITE}/{x}</loc><lastmod>{dt.date.today()}</lastmod></url>" for x in pages if not x.endswith(".html"))
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n"); (DIST / ".nojekyll").write_text("")
    print("쪽", len(pages), "| 글꼴", {f.name: f.stat().st_size // 1024 for f in (DIST / "fonts").glob("*.woff2")}, "| 전체 MB", round(sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file()) / 1e6, 1))
if __name__ == "__main__": main()
