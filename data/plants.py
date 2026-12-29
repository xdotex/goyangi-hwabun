"""식물 표. 독성 판정은 원문 페이지를 직접 열어 확인한 것만 적는다.
v: toxic(원문에 개·고양이 독성 표기) / ok(원문에 무독성 표기) / mixed(원문끼리 판정이 다름) / unknown(믿을 만한 원문을 찾지 못함)"""
A = "https://www.aspca.org/pet-care/aspca-poison-control/toxic-and-non-toxic-plants/"
N = "https://plants.ces.ncsu.edu/plants/"
MOUTH = "입안이 따갑고 부음, 침을 많이 흘림, 구토, 삼키기 어려움"
DRAC = "구토(가끔 피가 섞임), 기운 없음, 식욕 부진, 침 흘림"
PUPIL = "고양이는 동공이 커질 수 있음"
# slug, 이름, 답변에 나온 다른 이름, 학명, 판정, 출처 이름, 출처 주소, 증상, 고양이만의 증상, 크기, 덧붙임
R = [
("zz","금전수",["보석금전수","돈나무 (금전수)","환금수"],"Zamioculcas zamiifolia","toxic","NC State 대학 식물 도감",N+"zamioculcas-zamiifolia/","설사와 구토(많이 먹었을 때)","","mid","ASPCA도 문의가 자주 들어오는 화분으로 금전수를 꼽습니다. 이름표에는 돈나무라고 적혀 오기도 합니다."),
("stucky","스투키",["스투기"],"Dracaena stuckyi","toxic","NC State 대학 식물 도감",N+"dracaena/","구토, 설사, 침 흘림, 기운 없음, 비틀거림",PUPIL,"small","스투키만 따로 다룬 원문은 찾지 못해, 같은 드라세나속 전체를 다룬 페이지를 근거로 삼았습니다."),
("banyan","뱅갈고무나무",[],"Ficus benghalensis","toxic","NC State 대학 식물 도감",N+"ficus-benghalensis/","식욕 저하, 침 흘림, 구토, 설사","","big","잎을 꺾으면 나오는 흰 수액이 피부에 자극을 줄 수 있습니다."),
("orchid","호접란",["만천홍","하얀 서양란"],"Phalaenopsis sp.","ok","ASPCA",A+"phalaenopsis-orchid","","","mid",""),
("pachira","파키라",["돈나무 (파키라)","머니 트리","행복나무 (파키라)","파키라 외목대"],"Pachira aquatica","mixed","ASPCA",A+"money-tree","","","big","ASPCA는 무독성으로 분류하면서도 먹으면 구토나 무른 변이 있을 수 있다고 적었고, NC State 대학 도감은 고양이에게 문제가 되는 식물로 봅니다. 고양이가 있는 집이라면 다른 화분이 낫습니다."),
("corn","행운목",["드라세나 맛상게아나","Dracaena fragrans 'Java'"],"Dracaena fragrans","toxic","ASPCA",A+"corn-plant",DRAC,PUPIL,"big",""),
("nokbo","녹보수",[],"Radermachera hainanensis","unknown","","","","","big","ASPCA와 NC State 대학 도감에서 이 학명을 찾지 못했습니다. 안전하다는 뜻이 아닙니다."),
("monstera","몬스테라",["몬스테라 델리시오사","몬스테리아"],"Monstera deliciosa","toxic","ASPCA",A+"swiss-cheese-plant",MOUTH,"","big",""),
("rubber","인도고무나무",["멜라니 (고무나무)","멜라닌 고무나무","바이올린고무나무__x"],"Ficus elastica","toxic","NC State 대학 식물 도감",N+"ficus-elastica/","","","big","NC State 대학 도감이 고양이와 개 모두에게 문제가 되는 식물로 분류합니다."),
("snake","산세베리아",["시어머니 혀","호랑이꼬리란"],"Sansevieria trifasciata","toxic","ASPCA",A+"snake-plant","메스꺼움, 구토, 설사","","mid",""),
("happy","해피트리",[],"Radermachera sinica","unknown","","","","","big","같은 이름으로 다른 나무(Heteropanax fragrans)도 팔립니다. 둘 다 개와 고양이에게 안전한지 확인해 주는 원문을 찾지 못했습니다."),
("strelitzia","극락조",["극락조 (Strelitzia)","스트렐리치아"],"Strelitzia reginae","toxic","ASPCA",A+"bird-paradise-flower","가벼운 메스꺼움, 구토, 졸림","","big","주로 열매와 씨앗이 원인이라고 적혀 있습니다."),
("olive","올리브나무",["올리브 나무"],"Olea europaea","unknown","","","","","big","ASPCA에 있는 Russian olive는 이름만 비슷한 다른 식물입니다. 올리브나무 자체의 판정은 찾지 못했습니다."),
("lyrata","떡갈고무나무",["바이올린고무나무"],"Ficus lyrata","toxic","ASPCA","https://www.aspca.org/news/houseplant-safe-your-pets","가벼운 구토와 설사","","big",""),
("areca","아레카야자",["아레카 야자"],"Dypsis lutescens","ok","ASPCA",A+"areca-palm","","","big",""),
("nicolai","여인초",["극락조화(여인초)","여인초 (혹은 자이언트 극락조)","큰극락조화"],"Strelitzia nicolai","toxic","NC State 대학 식물 도감",N+"strelitzia-nicolai/","메스꺼움, 구토, 졸림","","big","여인초라는 이름으로 두 식물이 팔립니다. 흔히 팔리는 큰극락조화(Strelitzia nicolai) 기준이며, 부채파초(Ravenala)는 원문을 찾지 못했습니다."),
("schefflera","셰플레라",["쉐플렐라"],"Schefflera","toxic","ASPCA",A+"schefflera",MOUTH,"","big","홍콩야자라는 이름으로도 팔립니다. 이름은 야자지만 야자가 아닙니다."),
("pothos","스킨답서스",["포토스","골든포토스","페토스","Epipremnum aureum 'N'Joy'"],"Epipremnum aureum","toxic","ASPCA",A+"golden-pothos",MOUTH,"","small",""),
("benjamina","벤자민고무나무",["벤자민"],"Ficus benjamina","toxic","ASPCA",A+"fig","위장과 피부 자극","","big",""),
("marginata","드라세나 마지나타",["Dracaena marginata","마지나타","드라세나 마지나타 레인보우","붉은가장자리드라세나"],"Dracaena marginata","toxic","ASPCA",A+"red-marginated-dracaena","구토, 기운 없음, 식욕 부진, 침 흘림, 비틀거림","고양이는 동공이 커지고 배가 아프거나 심장이 빨리 뛸 수 있음","big",""),
("ardisia","만냥금",["백량금"],"Ardisia crenata","unknown","","","","","mid","플로리다 대학 식물 도감은 열매와 잎이 반려동물에게 독이 될 수 있다고 의심하지만, 입증한 문헌은 없다고 적었습니다. 확인될 때까지는 피하는 편이 낫습니다."),
("clivia","군자란",[],"Clivia spp.","toxic","ASPCA",A+"clivia-lily","구토, 침 흘림, 설사. 많이 먹으면 경련, 저혈압, 떨림, 부정맥","","mid","알뿌리의 독성이 가장 강합니다."),
("luckybamboo","개운죽",[],"Dracaena sanderiana","toxic","NC State 대학 식물 도감",N+"dracaena-sanderiana/",DRAC,PUPIL,"small","대나무처럼 생겼지만 드라세나입니다."),
("anthurium","안스리움",["안시리움","안수리움"],"Anthurium scherzeranum","toxic","ASPCA",A+"flamingo-flower",MOUTH,"","mid",""),
("peacelily","스파티필름",[],"Spathiphyllum","toxic","ASPCA",A+"peace-lily",MOUTH,"","mid",""),
("parlor","테이블야자",[],"Chamaedorea elegans","ok","ASPCA",A+"parlor-palm","","","small",""),
("hoya","호야",[],"Hoya carnosa","ok","ASPCA",A+"wax-plant","","","small",""),
("aglaonema","아글라오네마",["스노우 사파이어 (아글라오네마 품종)"],"Aglaonema modestum","toxic","ASPCA",A+"chinese-evergreen",MOUTH,"","mid",""),
("aloe","알로에",["알로에 베라 식물","알로에베라"],"Aloe vera","toxic","ASPCA",A+"aloe","구토, 기운 없음, 설사","","small",""),
("jade","염자",["옥식물","제이드 플랜트"],"Crassula argentea","toxic","ASPCA",A+"jade-plant","구토, 기운 없음, 비틀거림","","small","이 식물도 돈나무라고 불릴 때가 있습니다."),
("spider","접란",["스파이더 플랜트","나비란","클로로피텀"],"Chlorophytum comosum","mixed","ASPCA",A+"spider-plant","","","small","ASPCA의 식물 목록은 무독성으로 적었지만, 같은 곳의 다른 글은 개와 고양이에게 가벼운 독성이 있다고 적었습니다. 잎을 뜯는 습관이 있는 집이라면 다른 화분이 낫습니다."),
("ivy","아이비",["잉글리시 아이비"],"Hedera helix","toxic","ASPCA",A+"english-ivy","구토, 복통, 침 흘림, 설사","","small","열매보다 잎의 독성이 더 강합니다."),
("kentia","켄차야자",["켄티아야자","겐차야자"],"Howea forsteriana","ok","ASPCA",A+"kentia-palm","","","big",""),
("rhapis","관음죽",[],"Rhapis excelsa","ok","NC State 대학 식물 도감",N+"rhapis-excelsa/","","","big",""),
("fern","보스턴고사리",["보스턴 고사리"],"Nephrolepis exaltata","ok","ASPCA",A+"boston-fern","","","small",""),
("calamondin","유주나무",[],"Citrus mitis","toxic","ASPCA",A+"calamondin-orange","구토, 설사, 기운 없음, 햇빛에 닿은 피부의 염증","","mid",""),
("alocasia","알로카시아",["자이언트 알로카시아"],"Alocasia spp.","toxic","ASPCA",A+"alocasia",MOUTH,"","big",""),
("calathea","칼라데아",["칼라데아 오르비폴리아"],"Calathea spp.","ok","ASPCA",A+"calathea","","","mid",""),
("pilea","필레아 페페",["필레아페페","필레아 페페로미오이데스"],"Pilea peperomioides","ok","NC State 대학 식물 도감",N+"pilea-peperomioides/","","","small","동전처럼 둥근 잎이 달립니다."),
("clusia","크루시아",[],"Clusia major","toxic","ASPCA",A+"clusia-rosea","소화 불량, 구토","","big","열매의 독성이 가장 강하다고 적혀 있습니다."),
("staghorn","박쥐란",[],"Platycerium bifurcatum","ok","ASPCA",A+"common-staghorn-fern","","","mid",""),
("cymbidium","동양란",["착한동양란"],"Cymbidium spp.","ok","ASPCA","https://www.aspca.org/news/mothers-day-bouquets-whats-safe-pets","","","mid","심비디움 기준입니다. 한두 입 넘게 먹으면 가벼운 배탈이 날 수 있다고 적혀 있습니다."),
("pusilla","산호수",[],"Ardisia pusilla","unknown","","","","","small","가까운 식물인 만냥금(Ardisia crenata)은 독성이 의심된다는 기록이 있습니다. 산호수 자체의 원문은 찾지 못했습니다."),
("syngonium","싱고니움",["싱고늄"],"Syngonium podophyllum","toxic","ASPCA",A+"nephthytis",MOUTH,"","small",""),
("dieffenbachia","디펜바키아",[],"Dieffenbachia","toxic","ASPCA",A+"dieffenbachia",MOUTH,"","mid",""),
("yucca","유카",["유카 (식물)"],"Yucca spp.","toxic","ASPCA",A+"yucca","구토","","big",""),
("bamboopalm","대나무야자",[],"Chamaedorea seifrizii","unknown","","","","","big","ASPCA의 Bamboo Palm 항목은 테이블야자(Chamaedorea elegans)를 가리킵니다. 대나무야자의 학명으로 된 판정은 찾지 못했습니다."),
("zamia","멕시코소철",[],"Zamia spp.","toxic","ASPCA",A+"cardboard-palm","피 섞인 구토와 설사, 황달, 멍, 간 손상. 목숨을 잃을 수 있음","","mid","씨앗 한두 개로도 치명적일 수 있다고 적혀 있습니다. 이 목록에서 가장 조심할 식물입니다."),
]
K = ["slug","ko","aka","sci","v","src","url","signs","cat","size","note"]
PLANTS = [dict(zip(K, r)) for r in R]
URL2 = {"pachira": ("NC State 대학 식물 도감", N + "pachira-aquatica/"), "spider": ("ASPCA의 다른 글", "https://www.aspca.org/news/houseplant-safe-your-pets")}   # 판정이 다른 두 번째 원문
for p in PLANTS: p["page"] = "Dracaena(드라세나속)" if p["slug"] == "stucky" else p["sci"]        # 원문 쪽의 이름
for p in PLANTS: p["src2"], p["url2"] = URL2.get(p["slug"], ("", ""))
for p in PLANTS: p["aka"] = [a for a in p["aka"] if not a.endswith("__x")]
# 종류를 알 수 없어 따로 판정하지 않는 이름과, 식물이 아닌 답
VAGUE = {"고무나무":"고무나무라고만 적은 답변","고무나무류":"고무나무라고만 적은 답변","드라세나":"드라세나라고만 적은 답변"}
