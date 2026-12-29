"""도감 도판 — 목록·쪽 넘기기. **DB 에 행이 없다** (P15 §6 · 129).

`outcrop.py` 와 같은 자리다 — **파일이 곧 자료다.** 도감 PDF 를 쪽마다 PNG 로
떠 둔 것(`tools/render_atlas_pages.py`)을 읽어 화면에 낸다. 모델도 마이그레이션도
없다.

## 왜 DB 를 안 쓰나

도판 이미지는 **재생성 가능한 것**이다 — 원본 PDF 가 NAS 에 있고 스크립트를
다시 돌리면 그대로 나온다. 재생성 가능한 것에 행을 만들면 그 행과 파일이
어긋나는 상태를 사람이 관리하게 된다. `AtlasEntry`(글자 자료)는 옆 세션이
DB 로 넣는 중이고 **이 모듈은 거기 안 매달린다** — DB 가 비어 있어도 도판은
넘겨 볼 수 있다.

## 쪽 번호가 열쇠다

파일 이름이 **`PDF p.N` 그대로**다(`p0068.png`). 색인 셋이 전부 그 번호로 자리를
짚으므로(`Tafel 26 (Band1 PDF p.68/69)`) 색인에서 화면으로 가는 길이 계산 없이
선다. **번호를 옮겨 적는 자리를 안 만든다** — 옮겨 적으면 어긋난다.

## 목록은 스크립트가 만든 것을 읽는다

`atlas/atlases.json` 은 굽는 스크립트가 낸다. 여기서 폴더를 훑어 세지 않는다 —
**세는 자리가 둘이 되면 갈린다.** 다만 파일이 없으면 훑는 쪽으로 물러난다
(굽는 중이거나 옛 자료일 수 있다).

## 위험한 자리

- **코드에 경로가 못 들어가게 못 박는다.** `[a-z0-9-]` 만 받는다 — 주소에서 온
  값으로 디렉토리를 만들기 때문이다
- **자리가 없어도 죽지 않는다.** `/data3` 가 안 붙은 날에 화면이 500 이 되면
  안 된다 — `outcrop.py` 와 같은 규칙이다
- **확장자를 못 박는다.** 굽다 만 부스러기나 `.json` 을 쪽으로 세지 않는다
"""
import json
import re
from pathlib import Path

from django.conf import settings

# 주소에서 오는 값이라 못 박는다.
CODE = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")
# 쪽 파일. 굽는 스크립트가 짓는 이름과 같아야 한다.
PAGE = re.compile(r"^p(\d{4,})\.png$")
EXT = ".png"
# 격자 한 판. 카탈로그(`CATALOG_PER_PAGE`)와 같은 성격이다.
PER_PAGE = 60

# ── 권역·시추·시대 (196 · 343) ──────────────────────────────────────
#
# 도감 열다섯이 한 줄로 서면 어느 것이 남극이고 어느 것이 한국인지 이름을
# 읽어야 안다. **권역은 자료가 아니라 사람의 판단이라** 파일(`atlases.json`)
# 에도 DB(`Atlas`)에도 없고 여기 못 박는다 — `views._BOOK_ATLAS_CODES` 와 같은
# 성격이다. 다만 저쪽과 달리 **세 자리가 같은 값을 써야 한다**(도감 화면 ·
# `data.atlas_search` 의 거르개 · 오프라인 꾸러미 `tools/build_offline_atlas.py`)
# 라 뷰가 아니라 이 모듈에 둔다 — `vol_code` 를 한 자리에 모은 것과 같은 이유.
#
# **권역은 해역이다** (343). 196 에서는 한국 · 남극 · 전역 셋이었는데 P38 이
# 북대서양·흑해·인도양 논문 쉰셋을 들여 「전역」 한 칸에 앉았다 — 지중해와
# 베링해가 한 격자에 섰다. 「남극」 은 `Site.area` 의 말 그대로이고, 남위 약
# 45° 남쪽(남극해 대비를 쓰는 곳 · 315 채텀 라이즈)까지 든다. 「한국」 은
# 한국 도감(담수조류) · 노두 논문 · 동해 시료만 실린 DSDP 31 이다.
# **`global` 은 어느 해역에도 안 매인 것**이다 — Schmidt(세계 도감) ·
# 세 대양을 함께 다룬 Fenner 1984.
#
# 시추는 `DSDP <Leg>`·`ODP <Leg>` 이고 시추가 아니면 비운다. 시대는 그 논문이
# 다루는 **층준의 범위**이고, 묶음(`PERIODS`)은 **그 범위의 가장 오래된 쪽**
# 으로 잡는다 — 「에오세~홀로세」 는 고제3기에 놓인다. 원문 제목이 시대를
# 말하지 않는 스무 편은 원문 앞 세 쪽에서 시대 낱말을 세어 잡았다(343).
AREAS = (
    ("korea", "한국"),
    ("npacific", "북태평양"),
    ("tpacific", "적도·열대 태평양"),
    ("antarctic", "남극"),
    ("natlantic", "북대서양·북극해"),
    ("satlantic", "적도·남대서양"),
    ("indian", "인도양"),
    ("medblack", "지중해·흑해"),
    ("global", "전역"),
)
AREA_LABEL = dict(AREAS)

# 오래된 것부터. 「현생」 은 표층·조간대·담수 — 화석이 아닌 것.
PERIODS = (
    ("K", "백악기"),
    ("Pg", "고제3기"),
    ("N", "신제3기"),
    ("Q", "제4기"),
    ("R", "현생"),
)
PERIOD_LABEL = dict(PERIODS)

# 도감 코드 → (권역, 시추, 묶음 시대, 시대 범위)
PROFILE = {
    # ── 한국
    "korean": ("korea", "", "R", "현생 담수"),
    "1936-skvortzov": ("korea", "", "N", "신제3기"),           # 함남 안변
    "1975-lee-pohang": ("korea", "", "N", "신제3기"),
    "1975-koizumi-westmargin": ("korea", "DSDP 31", "N", "신제3기"),  # 도판 시료가 전부 동해 Site 299·301·302
    "1986-lee-sekorea": ("korea", "", "N", "신제3기"),
    "1991-lee-yeonil": ("korea", "", "N", "마이오세"),          # 연일층군
    "1988-koizumi-protojapansea": ("korea", "", "N", "전기 마이오세"),   # 포항·감포 일대 + 일본 쪽 동해 연안
    "1992-lee-galmal": ("korea", "", "Q", "제4기"),
    "1993-bae-southsea": ("korea", "", "R", "현생 표층"),
    "1993-lee-chaetoceros": ("korea", "", "N", "마이오세"),     # 연일층군
    "1994-lee-namyangman": ("korea", "", "R", "현생 조간대"),
    "2017-yun-ulleung": ("korea", "", "Q", "제4기"),            # 울릉분지 코어
    # ── 북태평양 (베링해 · 일본 앞바다 · 북동태평양 · 북서태평양 기요)
    "1973-koizumi-northpacific": ("npacific", "DSDP 19", "N", "후기 신생대"),
    "1973-schrader-northeastpacific": ("npacific", "DSDP 18", "N", "마이오세~홀로세"),
    "1975-koizumi-nwpacific": ("npacific", "DSDP 32", "N", "신제3기"),
    "1980-barron-japantrench": ("npacific", "DSDP 57", "N", "전기 마이오세~제4기"),
    "1980-koizumi-emperor": ("npacific", "DSDP 55", "N", "신제3기"),
    "1981-barron-eastpacific": ("npacific", "DSDP 63", "N", "마이오세~제4기"),
    "1985-akiba-yanagisawa": ("npacific", "DSDP 87", "N", "신제3기"),   # 북태평양 분대 표준종
    "1985-koizumi-westpacific": ("npacific", "DSDP 86", "N", "신제3기"),
    "1986-akiba-northpacific": ("npacific", "DSDP 87", "N", "중기 마이오세~제4기"),
    "1995-fenner-guyots": ("npacific", "ODP 144", "N", "후기 신제3기"),
    "1995-gladenkov-detroit": ("npacific", "ODP 145", "Pg", "올리고세~중기 마이오세"),
    "1995-hemphill-santabarbara": ("npacific", "ODP 146", "Q", "후기 플라이스토세~홀로세"),
    "2013-shiomi-kesennuma": ("npacific", "", "R", "현생 표층"),
    "2002-olschesky-nwpacific": ("npacific", "ODP 185", "N", "플라이오세~후기 플라이스토세"),
    "2003-maruyama-sanriku": ("npacific", "ODP 186", "N", "중기 마이오세~플라이스토세"),
    "2005-winter-nwpacific": ("npacific", "ODP 191", "N", "후기 마이오세~플라이스토세"),
    # ── 적도·열대 태평양 (중미 앞바다 · 필리핀해 포함)
    "1973-bukry-panama": ("tpacific", "DSDP 16", "N", "마이오세~플라이스토세"),
    "1980-barron-eastpacific-tropical": ("tpacific", "DSDP 54", "N", "후기 플라이오세~제4기"),
    "1982-jouse-guatemala": ("tpacific", "DSDP 67", "N", "플라이오세~플라이스토세"),
    "1982-martini-philippine": ("tpacific", "DSDP 59·60", "N", "플라이오세~제4기"),
    "1985-barron-equatorial": ("tpacific", "DSDP 85", "Pg", "후기 에오세~홀로세"),
    "1985-winsborough-middleamerica": ("tpacific", "DSDP 84", "Pg", "에오세~플라이스토세"),
    "1993-lange-ontongjava": ("tpacific", "ODP 130", "Q", "제4기"),
    "2004-barron-eqpacific": ("tpacific", "ODP 199", "Pg", "올리고세"),
    # ── 남극 (남극해 · 아남극 · 남위 약 45° 남쪽)
    "east-antarctic": ("antarctic", "", "Q", "중기 플라이스토세 이후"),
    "1975-hajos-cretaceous": ("antarctic", "DSDP 29", "K", "후기 백악기"),
    "1975-mccollum-southernocean": ("antarctic", "DSDP 28", "Pg", "올리고세~제4기"),
    "1976-fenner-plankton": ("antarctic", "DSDP 35", "R", "현생 표층"),
    "1976-hajos-tasman": ("antarctic", "DSDP 29", "Pg", "후기 에오세~전기 올리고세"),
    "1976-schrader-southpacific": ("antarctic", "DSDP 35", "Pg", "올리고세~제4기"),
    "1977-gombos-falkland": ("antarctic", "DSDP 36", "Pg", "고제3기·신제3기"),
    "1983-ciesielski-subantarctic": ("antarctic", "DSDP 71", "N", "신제3기·제4기"),
    "1983-gombos-eocene": ("antarctic", "DSDP 71", "Pg", "중기 에오세"),
    "1983-gombos-oligocene": ("antarctic", "DSDP 71", "Pg", "후기 에오세~전기 마이오세"),
    "1986-ciesielski-chatham": ("antarctic", "DSDP 90", "N", "중기 마이오세~제4기"),  # 남위 45°31′ · 남극해 대비
    "1988-kim-mariancove": ("antarctic", "", "Q", "후기 제4기"),    # 킹조지섬
    "1990-gersonde-cretaceous": ("antarctic", "ODP 113", "K", "전기 백악기"),
    "1990-gersonde-taxonomy": ("antarctic", "ODP 113", "N", "신제3기"),
    "1990-gersonde-weddell": ("antarctic", "ODP 113", "N", "신제3기"),
    "1990-harwood-cretaceous": ("antarctic", "ODP 113", "K", "전기 백악기"),
    "1991-baldauf-kerguelen": ("antarctic", "ODP 119", "Pg", "올리고세~제4기"),
    "1991-fenner-atlantic": ("antarctic", "ODP 114", "N", "후기 플라이오세~제4기"),
    "1991-fenner-paleocene": ("antarctic", "ODP 114", "Pg", "팔레오세"),
    "1991-fryxell-eucampia": ("antarctic", "ODP 119", "N", "플라이오세~제4기"),
    "1992-harwood-kerguelen": ("antarctic", "ODP 120", "Pg", "중기 에오세~플라이스토세"),
    "1996-lee-bransfield": ("antarctic", "", "Q", "제4기"),
    "2001-park-bransfield": ("antarctic", "", "Q", "제4기"),
    "2002-censarek-miocene": ("antarctic", "ODP 113·177", "N", "중·후기 마이오세"),
    "2002-iwai-peninsula": ("antarctic", "ODP 178", "N", "신제3기"),
    "2002-zielinski-rouxia": ("antarctic", "ODP 177", "Q", "플라이스토세"),
    "2003-arney-kerguelen": ("antarctic", "ODP 183", "Pg", "전기 올리고세~중기 마이오세"),
    "2003-bohaty-kerguelen": ("antarctic", "ODP 183", "N", "신제3기"),
    # ── 북대서양·북극해 (노르웨이-그린란드해 · 래브라도해 · 배핀만 포함)
    "1976-schrader-norwegiansea": ("natlantic", "DSDP 38", "Pg", "에오세~제4기"),
    "1978-bukry-blakenose": ("natlantic", "DSDP 44", "Pg", "에오세·마이오세"),
    "1978-dzinoridze-norwegian": ("natlantic", "DSDP 38", "Pg", "팔레오세~플라이스토세"),
    "1980-bukry-northwestatlantic": ("natlantic", "DSDP 51–53", "Pg", "에오세"),
    "1984-baldauf-rockall": ("natlantic", "DSDP 81", "Pg", "에오세~홀로세"),
    "1987-baldauf-northatlantic": ("natlantic", "DSDP 94", "N", "마이오세~제4기"),
    "1989-baldauf-labrador": ("natlantic", "ODP 105", "Pg", "올리고세"),
    "1989-monjanel-baffin": ("natlantic", "ODP 105", "N", "마이오세~홀로세"),
    "1996-burckle-newjersey": ("natlantic", "ODP 150", "Pg", "에오세~플라이스토세"),
    "1996-koc-iceland": ("natlantic", "ODP 151", "N", "신제3기"),
    "1996-scherer-greenland": ("natlantic", "ODP 151", "Pg", "후기 고제3기"),
    "1996-stabell-iceland": ("natlantic", "ODP 151", "N", "중기 마이오세~현생"),
    "1999-koc-gardar": ("natlantic", "ODP 162", "Q", "플라이스토세"),
    "2001-winter-bermuda": ("natlantic", "ODP 172", "Q", "후기 플라이스토세"),
    # ── 적도·남대서양 (남위 약 45° 북쪽)
    "1977-fenner-atlantic": ("satlantic", "DSDP 39", "Pg", "에오세~플라이스토세"),
    "1983-gombos-riogrande": ("satlantic", "DSDP 72", "Pg", "후기 올리고세~전기 마이오세"),
    "1984-gombos-cape": ("satlantic", "DSDP 73", "Pg", "후기 팔레오세"),
    "1984-gombos-southatlantic": ("satlantic", "DSDP 73", "N", "후기 신제3기"),
    "1984-sancetta-benguela": ("satlantic", "DSDP 75", "N", "마이오세~플라이스토세"),
    # ── 인도양 (티모르 해구 · 오스트레일리아 남쪽 바이트 포함)
    "1974-jouse-timor": ("indian", "DSDP 27", "Q", "플라이스토세"),
    "1974-schrader-indian": ("indian", "DSDP 24", "N", "마이오세~플라이스토세"),
    "1990-fenner-westindian": ("indian", "ODP 115", "Pg", "에오세·올리고세"),
    "1990-kaczmarska-bengalfan": ("indian", "ODP 116", "N", "후기 신생대"),
    "1991-fourtanier-eastindian": ("indian", "ODP 121", "Pg", "팔레오세·에오세"),
    "1991-fourtanier-indian": ("indian", "ODP 121", "Pg", "올리고세~제4기"),
    "2003-sanfilippo-australianbight": ("indian", "ODP 182", "Pg", "올리고세"),
    # ── 지중해·흑해
    "1973-hajos-mediterranean": ("medblack", "DSDP 13", "N", "마이오세~플라이스토세"),
    "1978-jouse-blacksea": ("medblack", "DSDP 42B", "N", "후기 신생대"),
    "1978-schrader-blacksea": ("medblack", "DSDP 42B", "N", "신제3기~제4기"),
    "1978-schrader-messinian": ("medblack", "DSDP 42A", "N", "메시니안(후기 마이오세)"),
    # ── 전역
    "schmidt": ("global", "", "", "현생·화석"),
    "2014-shimada-mesozoic": ("global", "", "K", "백악기"),    # 웨델해 ODP 693 · 홋카이도 나카가와
    "1984-fenner-paleogene": ("global", "DSDP 75 외", "Pg", "중기 에오세~올리고세"),
    # `working-names`(작업 이름)는 도감이 아니라 쪽도 카드도 없다 —
    # 권역이 없는 것이 맞다. `test_atlas_area` 7번이 그것만 봐준다
}
AREA_OF = {k: v[0] for k, v in PROFILE.items()}


def area_of(code: str) -> str:
    """도감 코드 → 권역 코드. **모르면 빈 문자열이다** — `global` 로 뭉개면
    새 도감이 조용히 "전역" 에 앉는다. 화면은 빈 것을 "권역 미정" 으로 따로
    세워 눈에 띄게 한다."""
    return AREA_OF.get(code or "", "")


def profile_of(code: str) -> dict:
    """도감 코드 → `{drill, period, period_label, age}` (343). 모르면 다 빈
    값이다 — 카드가 그 줄을 안 낸다."""
    _, drill, period, age = PROFILE.get(code or "", ("", "", "", ""))
    return {"drill": drill, "period": period,
            "period_label": PERIOD_LABEL.get(period, ""), "age": age}


def area_keys(area: str) -> list[str]:
    """그 권역에 든 도감 코드. 모르는 권역이면 빈 목록 — 거르개가 그 값을
    받으면 결과가 비어 **없는 권역으로 걸렀다는 것이 화면에 드러난다.**"""
    return [k for k, a in AREA_OF.items() if a == area]


def codes(v) -> list[str]:
    """거르개 값 → 코드 목록 (346). 하나(문자열)도 여럿(목록)도 받는다 — 주소의
    `area`·`era`·`atlas` 가 반복 칸이 되면서 부르는 자리마다 모양이 갈렸다.
    빈 값은 버리고 겹친 것은 하나로, 차례는 들어온 대로다."""
    if isinstance(v, str):
        v = [v]
    out = []
    for x in v or ():
        x = (x or "").strip()
        if x and x not in out:
            out.append(x)
    return out


def scope_keys(area=(), era=()) -> list[str]:
    """권역·시대로 좁힌 도감 코드 (345 · 여럿은 346). **같은 칸 안에서는 어느
    하나라도, 칸끼리는 둘 다** 맞는 것이다 — 남극·북대서양을 고르고 제4기를
    걸면 두 권역의 제4기 도감이다. 모르는 값이면 그 값으로는 아무것도 안
    걸린다 — `area_keys` 와 같은 약속이다(없는 값으로 걸렀다는 것이 화면에
    드러난다). 시대는 그 논문이 다루는 범위의 가장 오래된 쪽이라
    (`PERIODS`) 시대가 빈 Schmidt 는 시대를 걸면 빠진다."""
    areas, eras = set(codes(area)), set(codes(era))
    return [k for k, (a, _d, p, _age) in PROFILE.items()
            if (not areas or a in areas) and (not eras or p in eras)]


def _root() -> Path:
    """PNG 가 놓인 자리. **`DATA_ROOT` 아래여야 한다** — `/img` 가 거기만 연다."""
    return Path(settings.DATA_ROOT) / "atlas"


def rel_of(atlas: str, vol: str, page: int) -> str:
    """`/img?p=` 에 실을 상대경로. `DATA_ROOT` 기준이다."""
    return f"atlas/{atlas}/{vol}/p{page:04d}{EXT}"


def vol_code(volume: str | None) -> str:
    """색인이 적은 권 표기를 **경로용 코드**로 (129).

        "Band4" → "band4"       None · "" → "main"

    **이 변환은 여기 하나뿐이다.** 색인 자료(`AtlasPlacement.volume`)는
    원문 표기(`Band4`)를 그대로 들고 있어야 한다 — 인용에 쓰이는 값이라
    화면의 경로 규칙을 알 이유가 없다(옆 세션과 합의, 2026-08-18). 그러면
    맞추는 일이 화면 몫이 되는데, **세 화면과 링크 만드는 자리가 각자
    `.lower()` 하면 넷째 도감에서 갈린다.** `naming.py` 가 폴더 이름 규칙을
    한 자리로 모은 것과 같은 이유다.
    """
    v = (volume or "").strip().lower()
    return v or "main"


def page_url(atlas: str, volume: str | None, pdf_page) -> str:
    """색인 항목 하나가 짚는 쪽으로 가는 주소. 못 만들면 빈 문자열.

    **여기서 파일이 있는지 안 본다.** 링크 하나마다 디스크를 짚으면 검색 결과
    한 판에 수백 번이 된다(105 의 "카드마다 되묻기"). 안 구운 쪽이면 그 화면이
    **404 로 정직하게 말한다** — 빈 그림을 내지 않는다. 링크를 흐리게 할 자리는
    `has_page()` 로 따로 묻는다.
    """
    from django.urls import reverse

    try:
        n = int(pdf_page)
    except (TypeError, ValueError):
        return ""
    vol = vol_code(volume)
    if n < 1 or not _ok(atlas, vol):
        return ""
    return reverse("atlas_page", args=[atlas, vol, n])


def has_page(atlas: str, volume: str | None, pdf_page) -> bool:
    """그 쪽이 실제로 떠 있는가. **디스크를 짚는다** — 자주 부르지 말 것."""
    try:
        n = int(pdf_page)
    except (TypeError, ValueError):
        return False
    return n in _pages_on_disk(atlas, vol_code(volume))


def _ok(*codes: str) -> bool:
    return all(bool(c) and bool(CODE.match(c)) for c in codes)


def _manifest() -> dict:
    """굽는 스크립트가 낸 목록. 없으면 빈 dict."""
    try:
        return json.loads((_root() / "atlases.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _pages_on_disk(atlas: str, vol: str) -> list[int]:
    """그 권에 실제로 있는 쪽 번호. 번호순."""
    if not _ok(atlas, vol):
        return []
    out = []
    try:
        for f in (_root() / atlas / vol).iterdir():
            m = PAGE.match(f.name)
            if m:
                out.append(int(m.group(1)))
    except OSError:
        return []
    return sorted(out)


def atlases() -> list[dict]:
    """도감 목록. 표지는 그 도감 첫 권의 첫 쪽이다.

    **목록 파일이 없으면 폴더를 훑는다** — 굽는 중이거나 목록을 잃은 자리에서도
    화면이 서야 한다. 그때는 이름을 모르니 코드를 그대로 쓴다.
    """
    mf = _manifest().get("atlases") or {}
    codes = sorted(mf) if mf else sorted(
        p.name for p in _safe_iter(_root()) if p.is_dir() and _ok(p.name))

    out = []
    for code in codes:
        if not _ok(code):
            continue
        entry = mf.get(code) or {}
        vols = entry.get("volumes")
        if not vols:
            vols = [{"code": p.name, "label": p.name}
                    for p in _safe_iter(_root() / code)
                    if p.is_dir() and _ok(p.name)]
        vlist, total, have = [], 0, 0
        for v in vols:
            vcode = v.get("code") or ""
            if not _ok(vcode):
                continue
            on_disk = _pages_on_disk(code, vcode)
            vlist.append({
                "code": vcode,
                "label": v.get("label") or vcode,
                "source": v.get("source") or "",
                # **쪽 수 둘을 갈라 말한다.** 원본이 몇 쪽인지와 우리가 몇 쪽을
                # 떴는지는 다른 값이고, 굽다 만 상태를 화면이 감추면 안 된다.
                "pages": v.get("pages") or len(on_disk),
                "rendered": len(on_disk),
                "first": on_disk[0] if on_disk else None,
            })
            total += v.get("pages") or len(on_disk)
            have += len(on_disk)
        if not vlist:
            continue
        cover = next((v for v in vlist if v["first"]), None)
        out.append({
            "code": code,
            "label": entry.get("label") or code,
            "area": area_of(code),
            **profile_of(code),
            "volumes": vlist,
            "pages": total,
            "rendered": have,
            "partial": have < total,
            "cover_rel": rel_of(code, cover["code"], cover["first"]) if cover else "",
        })
    return out


def _safe_iter(p: Path):
    try:
        return sorted(p.iterdir())
    except OSError:
        return []


def volume(atlas: str, vol: str, offset: int = 0) -> dict | None:
    """권 하나 — 쪽 격자 한 판."""
    if not _ok(atlas, vol):
        return None
    at = next((a for a in atlases() if a["code"] == atlas), None)
    if at is None:
        return None
    v = next((x for x in at["volumes"] if x["code"] == vol), None)
    if v is None:
        return None
    nums = _pages_on_disk(atlas, vol)
    offset = max(0, min(offset, max(0, len(nums) - 1)))
    page_nums = nums[offset:offset + PER_PAGE]
    return {
        "atlas": at, "volume": v, "total": len(nums), "offset": offset,
        "per_page": PER_PAGE,
        "pages": [{"n": n, "rel": rel_of(atlas, vol, n)} for n in page_nums],
        "prev_offset": offset - PER_PAGE if offset > 0 else None,
        "next_offset": (offset + PER_PAGE
                        if offset + PER_PAGE < len(nums) else None),
    }


def left_parity(atlas_code: str) -> str:
    """펼침에서 **왼쪽에 놓이는 쪽 번호의 홀짝**. `"even"` 또는 `"odd"`.

    도감마다 다르다 — 굽는 스크립트의 `LEFT_PARITY` 가 원본이고 목록 파일에
    실려 온다. 자료로 갈랐다(131): Schmidt 는 도판면(홀수)의 Tafel 번호가
    **우상단**이라 홀수가 오른쪽이고, 한국·동남극은 색인의 `책 p.` ↔ `PDF p.`
    대응이 그 반대를 말한다.

    **모르면 `"odd"` 로 본다** — 첫 쪽이 표지로 혼자 오른쪽에 서는 흔한 모양이
    아니라, 1·2 가 나란히 서는 쪽이다. 다만 굽는 스크립트가 표에 없는 도감을
    아예 거절하므로 여기까지 오는 일은 목록이 낡았을 때뿐이다.
    """
    at = (_manifest().get("atlases") or {}).get(atlas_code) or {}
    return "even" if at.get("left_parity") == "even" else "odd"


def spread(atlas: str, vol: str, n: int) -> dict | None:
    """`n` 이 든 펼침 하나 — 원래 책처럼 두 쪽 (131).

    **번호가 바깥 모서리로 간다.** 왼쪽 쪽 번호는 좌상단, 오른쪽은 우상단이다
    (사용자 2026-08-18) — 책이 그렇게 찍혀 있고, 화면의 표시가 그것과 어긋나면
    어느 쪽을 보고 있는지 매번 되짚게 된다.

    **한쪽이 없을 수 있다.** 첫 쪽이 표지로 혼자 서거나(짝수-왼쪽 도감의 p.1)
    마지막 쪽이 짝을 못 만나는 자리다. 그때는 있는 쪽만 낸다 — 없는 자리에 빈
    칸을 그리면 사람이 **안 구운 쪽**으로 읽는다.
    """
    if not _ok(atlas, vol):
        return None
    nums = _pages_on_disk(atlas, vol)
    if not nums or n not in nums:
        return None

    want_even = left_parity(atlas) == "even"
    left = n if ((n % 2 == 0) == want_even) else n - 1
    right = left + 1
    lo, hi = nums[0], nums[-1]

    def side(num, where):
        if num < lo or num > hi or num not in nums:
            return None
        return {"n": num, "rel": rel_of(atlas, vol, num), "side": where}

    l, r = side(left, "left"), side(right, "right")
    if l is None and r is None:
        return None

    at = next((a for a in atlases() if a["code"] == atlas), None)
    v = next((x for x in (at or {}).get("volumes", []) if x["code"] == vol), None)
    first = (l or r)["n"]
    last = (r or l)["n"]
    # 앞뒤로 **펼침 단위**로 옮긴다. 한 쪽씩 가면 같은 펼침을 두 번 본다.
    # **구워 둔 쪽 가운데서** 고른다 — 도판 쪽만 뜬 논문은 번호가 건너뛰어
    # `last + 1` 이 없는 쪽이다(404 로 갔다 · 374)
    prev_n = max((x for x in nums if x < first), default=None)
    next_n = min((x for x in nums if x > last), default=None)
    return {
        "atlas": at, "volume": v, "left": l, "right": r, "n": n,
        "prev": prev_n, "next": next_n,
        "pos": nums.index(first) + 1, "total": len(nums),
        "grid_offset": (nums.index(first) // PER_PAGE) * PER_PAGE,
    }


def page(atlas: str, vol: str, n: int) -> dict | None:
    """쪽 하나 — 앞뒤로 넘길 자리까지.

    **없는 쪽은 `None` 이다.** 색인이 짚어 온 번호가 아직 안 구워졌을 수 있고,
    그때 화면은 "없다" 고 말해야 한다 — 빈 그림을 내면 사람이 원본에 그 쪽이
    없다고 읽는다.
    """
    if not _ok(atlas, vol):
        return None
    nums = _pages_on_disk(atlas, vol)
    if n not in nums:
        return None
    at = next((a for a in atlases() if a["code"] == atlas), None)
    if at is None:
        return None
    v = next((x for x in at["volumes"] if x["code"] == vol), None)
    i = nums.index(n)
    return {
        "atlas": at, "volume": v, "n": n, "rel": rel_of(atlas, vol, n),
        "prev": nums[i - 1] if i > 0 else None,
        "next": nums[i + 1] if i < len(nums) - 1 else None,
        "pos": i + 1, "total": len(nums),
        # 격자로 돌아갈 때 이 쪽이 보이는 자리에서 열리게 한다
        "grid_offset": (i // PER_PAGE) * PER_PAGE,
    }
