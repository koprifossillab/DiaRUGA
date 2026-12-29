"""도감의 종을 분류로 묶는 기준 셋 (369 · 사용자 2026-12-29).

    korean   한국동식물도감 제9권(정영호 1968)의 목·과
    modern   오늘날 분류 — WoRMS(DiatomBase)의 목·과
    review   검토 화면에서 붙이는 유형 — `ClassDef` (원형·봉상·속·원통상 묶음)

**묶어 보는 자리일 뿐 이름은 안 바꾼다.** 어느 기준이든 종의 이름은 `taxa` 가
정한 현재 학명이고, 여기서는 그 종이 어느 칸에 놓이는가만 답한다. 모르는 것은
"없음" 칸에 놓는다 — 비슷한 자리에 끼워 넣지 않는다.

**한국 도감의 과는 항목 번호로 정한다.** 색인의 `section` 은 과 머리를 두 곳
놓쳐 *Cocconeis* 일곱 항목이 Eunotiaceae 에, *Cymatopleura* 하나가
Nitzschiaceae 에 들어가 있다. 아래 표는 책의 차례를 PaperMeister 판독(doc 10768
p.11–30)으로 읽고 한글 이름을 쪽 이미지에서 확인한 것이다.
"""
import json
from functools import lru_cache
from pathlib import Path

from .models import ClassDef

_WORMS = Path(__file__).resolve().parent / "assets" / "classification" / "worms_genera.json"

SCHEMES = [
    ("korean", "한국동식물도감", "Korean flora (1968)"),
    ("modern", "오늘날 분류", "Current classification"),
    ("review", "검토 유형", "Review class"),
]

# ─── 한국동식물도감 제9권. (아강, (목, …), (과, …, 첫 항목, 끝 항목))
_KOREAN = [
    ("Centricae", "중심형 규조 아강", [
        ("Discales", "원반규조 목", [
            ("Coscinodiscaceae", "체모양원반 과", 169, 229),
            ("Actinodiscaceae", "방사상원반 과", 230, 238),
            ("Eupodiscaceae", "원반 과", 239, 242)]),
        ("Soleniales", "원통상규조 목", [
            ("Soleniaceae", "원통상 과", 243, 270)]),
        ("Biddulphiales", "실패돌말 목", [
            ("Chaetoceraceae", "가지돌말 과", 271, 330),
            ("Biddulphiaceae", "실패돌말 과", 331, 349),
            ("Anaulaceae", "아나우라 과", 350, 351)])]),
    ("Pennatae", "우상규조 아강", [
        ("Araphidales", "위배선규조 목", [
            ("Fragilariaceae", "띠돌말 과", 352, 413)]),
        ("Raphidioidales", "원시배선규조 목", [
            ("Eunotiaceae", "유노티아 과", 414, 439)]),
        ("Monoraphidales", "단배선규조 목", [
            ("Achnanthaceae", "아크난테스 과", 440, 457)]),
        ("Biraphidales", "양배선규조 목", [
            ("Naviculaceae", "깃돌말 과", 458, 578),
            ("Cymbellaceae", "킴벨라 과", 579, 629),
            ("Amphiproraceae", "암피프로라 과", 630, 630),
            ("Epithemiaceae", "피각 과", 631, 639),
            ("Nitzschiaceae", "니트찌아 과", 640, 668),
            ("Surirellaceae", "수리렐라 과", 669, 680)])]),
]
# 책(또는 색인)이 다르게 적은 속 → 지금 철자. 이것이 없으면 *Chaetoceros* 의
# 종이 책에 없는 속이 된다
_KOREAN_SPELLING = {
    "Chaetoceras": "Chaetoceros", "Sceletonema": "Skeletonema",
    "Raphoneis": "Rhaphoneis", "Gramatophora": "Grammatophora",
    "Rhicophenia": "Rhoicosphenia", "Ditylium": "Ditylum",
    "Gophonema": "Gomphonema", "Navicla": "Navicula", "Cyrosigma": "Gyrosigma",
}

# ─── 검토 유형. **칸은 `ClassDef` 에서 읽는다** — 검토 화면과 이름·차례·묶음이
# 같고, 유형을 더하면 여기에도 생긴다. 파편(`counted=False`)은 종의 성질이 아니라
# 뺀다. 속 유형(`is_taxon` · Eucampia …)은 이름이 같은 속이 저절로 그리 간다.
# 아래 표는 **형태 유형(원형·봉상)과, 유형이 없는 것의 모양**만 정한다. 유형이
# 없는 것은 검토 화면의 말대로 「미분류」 다.
_REVIEW_EN = {"round": "Round", "rod": "Rod", "cylinder": "Cylindrical"}
_UNCLASSED = [
    ("unclassed", "", "미분류", "Unclassified"),
    ("between", "unclassed", "타원·반달 — 원형과 봉상 사이", "Oval — between round and rod"),
    ("shape", "unclassed", "세모·뿔·통 모양", "Angular, horned or tubular"),
    ("notdiatom", "unclassed", "규조가 아닌 것", "Not diatoms"),
    ("unset", "unclassed", "모양을 모르는 속", "Shape unknown"),
]
# 목이 정하는 기본값 — 속을 따로 적은 것(`_REVIEW_GENUS`)이 이긴다.
_REVIEW_ORDER = {
    "round": """Arachnoidiscales Asterolamprales Aulacoseirales Coscinodiscales
        Ethmodiscales Liparogyrales Melosirales Paraliales Stictocyclales
        Stictodiscales Thalassiosirales""",
    "rod": """Achnanthales Bacillariales Climacospheniales Cyclophorales
        Cymatosirales Cymbellales Dictyoneidales Eunotiales Fragilariales
        Licmophorales Lyrellales Mastogloiales Naviculales Rhabdonematales
        Rhaponeidales Rhopalodiales Striatellales Surirellales Tabellariales
        Thalassionematales Thalassiophysales""",
    "shape": """Anaulales Biddulphiales Corethrales Hemiaulales Leptocylindrales
        Lithodesmiales Rhizosoleniales Triceratiales""",
}
# 속마다 정한 것. **각면(위에서 본 모양)으로 정했다** — 검토자가 유형을 붙인 속
# (*Paralia*·*Stephanopyxis* 원형, *Fragilariopsis* 봉상 …)은 그 유형과 같고,
# 목이 없는 화석속은 도감의 크롭을 보고 적었다. 도감에 그림이 없거나 모양을
# 모르는 것은 `unset` 이다. 타원 가운데 *Cocconeis*·*Diploneis* 등 일곱은 봉상,
# *Anorthoneis*·*Cymatotheca* 는 원형으로 사용자가 정했다 (2026-12-29)
_REVIEW_GENUS = {
    "round": """Auliscus Campylodiscus Eupodiscus Pseudauliscus Psammodiscus
        Pyxidicula Acanthodiscus Actinocylcus Actinostephanos Annellus Anuloplicata
        Asterompharus Bacterosira Bipalla Cladogramma Corona Coronia Coscinodiscopsis
        Cosmiodiscus Crossophialus Fenestrella Glyphodiscus Hercotheca Horodiscus
        Hyalotrochus Kozloviella Macrora Microorbis Moisseevia Monopsia Muelleriopsis
        Omphalopelta Omphalophortron Poretzkia Porodiscus Pseudoporosira Pyrgodiscus
        Rattrayella Stepanodiscus Stephanogonia Stephanonycites Trochosira Trochus
        Tryblioptychus Tschestnovia Xanthiopsis Anorthoneis Cymatotheca""",
    "rod": """Dimeregramma Glyphodesmis Plagiogramma Talaroneis Acanthes Amblyamphora
        Bogorovia Cavitatus Craspedopleura Crucidenticula Cussia Dickieia Drepanotheca
        Epithema Fricker Gogorevia Gomphadelpha Gomphonella Grunoviella Grunowiella
        Helminthopsis Huttonia Ikebea Incisoria Katathiraia Lancineis Liriogramma
        Longinata Mediaria Myriactis Navivla Odontidium Paraplanothidium Playaensis
        Praecymatosira Pseudodimerogramma Pseudoplanothidium Rossiella Rouxia
        Rutilariopsis Schizostauron Tetramphora Vallithidium
        Ammodchium Amphicocconeis Campyloneis Cocconeiopsis Cocconeis
        Diploneis Tetracyclus""",
    "between": """Eunotogramma Euodia Hemidiscus Lyrella Petroneis Raphidodiscus
        Rhaphoneis Chasea Goniothecium Liradiscus Mastodiscus Mastogloria
        Monoalveoneis Orthoneis Praethalassiosiropsis Xanthiopyxis""",
    "shape": """Bacteriastrum Peripteropsis Amblypyrgus Ancylopyrgus Archepyrgus
        Basilicostephanus Baxteria Biddulphiella Bilingua Calyptosporium Ceratangula
        Costopyxis Cypellachaetes Dasyangea Denticella Dextradonator Dicladia Entogonia
        Eupyxidicula Eurossia Eustephanias Flexibiddulphia Furtheca Gladiopsis
        Kentrodiscus Kerkis Kreagra Ktenodiscus Lisitzinia Meristosolen Micrampulla
        Monobrachia Odontotropis Parodontella Peponia Periptera Ploiaria Pseudopyxilla
        Pterotheca Rhynchopyxis Simonseniella Solium Symbolophora Terpsinoe Triceratum
        Tubaformis Zygoceros""",
    # 규질편모조와 에브리아 — WoRMS 가 강으로 말해 주는 것 밖의 셋
    "notdiatom": "Cannoplus Hermesium Parathranium",
    "unset": "Gyrodiscus Yoshidaia",
}


def _flat(table):
    return {w: k for k, words in table.items() for w in words.split()}


_BY_ORDER, _BY_GENUS = _flat(_REVIEW_ORDER), _flat(_REVIEW_GENUS)


@lru_cache(maxsize=1)
def worms() -> dict:
    return json.loads(_WORMS.read_text(encoding="utf-8"))


# ─── 칸. `(id, 부모, 한국어, 영어)` — 놓이는 차례다

def _korean_nodes():
    for sub, ko, orders in _KOREAN:
        yield sub, "", ko, sub
        for order, ko_o, fams in orders:
            yield order, sub, ko_o, order
            for fam, ko_f, _, _ in fams:
                yield fam, order, ko_f, fam
    yield "none", "", "이 책에 없는 속", "Not in this book"


def _modern_nodes():
    w = worms()
    fams = {(o, f) for v in w["genera"].values() if v
            for c, o, f in [v] if o and c == "Bacillariophyceae"}
    for sub in ("Coscinodiscophycidae", "Fragilariophycidae", "Bacillariophycidae"):
        yield sub, "", sub, sub
        for order in sorted(o for o, s in w["orders"].items() if s == sub):
            # `Chaetocerotanae incertae sedis` 는 목을 안 정한 자리다 — WoRMS 가
            # 적은 그대로 낸다
            yield order, sub, order, order
            for fam in sorted(f for o, f in fams if o == order and f):
                yield f"{order}/{fam}", order, fam, fam
    yield "noorder", "", "목·과를 정하지 않은 속", "Order not assigned"
    yield "notdiatom", "", "규조가 아닌 것", "Not diatoms"
    yield "absent", "", "WoRMS 에 없는 속", "Not in WoRMS"
    yield "unchecked", "", "확인하지 않은 속", "Not checked yet"


def _review_classes() -> list:
    return list(ClassDef.objects.filter(active=True, counted=True)
                .select_related("group").order_by("sort_order", "key"))


def _review_nodes():
    seen = set()
    for c in _review_classes():
        g = c.group
        if g and g.key not in seen:
            seen.add(g.key)
            yield g.key, "", g.label, _REVIEW_EN.get(g.key, g.label)
        yield c.key, g.key if g else "", c.label, _REVIEW_EN.get(c.key, c.label)
    yield from _UNCLASSED


def review_classes() -> dict:
    """속 유형이 받는 속 `{속: 유형}` 과 지금 쓰는 유형 전부(`"": {…}`). 부르는
    쪽이 한 번만 묻고 넘긴다."""
    rows = _review_classes()
    return {**{c.label: c.key for c in rows if c.is_taxon},
            "": {c.key for c in rows}}


@lru_cache(maxsize=None)
def _fixed(scheme: str) -> tuple:
    return tuple({"korean": _korean_nodes, "modern": _modern_nodes}[scheme]())


def nodes(scheme: str) -> tuple:
    # 유형은 관리 화면에서 바뀐다 — 들고 있지 않고 물을 때마다 읽는다
    return tuple(_review_nodes()) if scheme == "review" else _fixed(scheme)


def path(scheme: str, leaf: str) -> list[dict]:
    """칸 하나까지 위에서부터 — 종 쪽·속 쪽이 낸다."""
    by = {n[0]: n for n in nodes(scheme)}
    out = []
    while leaf:
        nid, parent, ko, en = by[leaf]
        # 한글 옆에 영문을 늘 함께 낸다(사용자 2026-12-29). 학명뿐이면 한 번만
        out.append({"id": nid, "ko": ko, "en": en, "both": en != ko})
        leaf = parent
    return out[::-1]


# ─── 속·종이 놓이는 칸

def modern_of(genus: str) -> str:
    if _BY_GENUS.get(genus) == "notdiatom":
        return "notdiatom"
    w = worms()
    if genus not in w["genera"]:
        return "unchecked"
    got = w["genera"][genus]
    if not got:
        return "absent"
    cls, order, family = got
    if cls != "Bacillariophyceae":
        return "notdiatom"
    if not order:
        return "noorder"
    return f"{order}/{family}" if family else order


def review_of(genus: str, own: dict | None = None) -> str:
    """검토 유형의 칸. `own` 은 `review_classes()` 다.

    표가 정한 유형이 꺼져 있으면(`active=False`) 미분류로 간다 — 없는 칸을 주면
    그 종의 쪽이 통째로 500 이다."""
    own = review_classes() if own is None else own
    if genus in own:
        return own[genus]
    if genus not in _BY_GENUS and modern_of(genus) == "notdiatom":
        return "notdiatom"
    got = worms()["genera"].get(genus)
    leaf = _BY_GENUS.get(genus) or _BY_ORDER.get(got[1] if got else "", "unset")
    fixed = {n[0] for n in _UNCLASSED}
    return leaf if leaf in fixed or leaf in own[""] else "unset"


def _family_at(item_no) -> str:
    """항목 번호 → 과. 번호가 아니면 빈 칸."""
    n = int(item_no) if str(item_no or "").isdigit() else 0
    return next((fam for _, _, orders in _KOREAN for _, _, fams in orders
                 for fam, _, lo, hi in fams if lo <= n <= hi), "")


class Korean:
    """한국 도감의 배치. 책의 항목(`(항목 번호, 이명법, 속)`)에서 만든다.

    차례대로 본다: ① 그 종이 책에 있다 ② 속이 책에 있다 ③ **문헌이 쓴 옛 속이
    책에 있다** — *Azpeitia* 는 책에 없지만 옛 이름이 *Coscinodiscus* 다. 옛 속이
    여럿이고 과가 갈리면 정하지 않는다. 다 아니면 "이 책에 없는 속" 이다."""

    def __init__(self, entries):
        self.species, self.genus = {}, {}
        for item_no, binomial, genus in entries:
            fam = _family_at(item_no)
            if not fam:
                continue
            if binomial:
                self.species.setdefault(binomial, fam)
            for g in {genus, _KOREAN_SPELLING.get(genus, genus)} - {""}:
                self.genus.setdefault(g, fam)

    def place(self, name: str, old=()) -> tuple[str, str, str]:
        """`(칸, 근거, 근거가 된 이름)`. 근거는 `species`·`genus`·`old`·``."""
        for n in (name, *old):
            if n in self.species:
                return self.species[n], "species", n
        genus = name.split(" ")[0]
        if genus in self.genus:
            return self.genus[genus], "genus", genus
        was = {}
        for n in old:
            g = n.split(" ")[0]
            if g in self.genus:
                was.setdefault(self.genus[g], g)
        if len(was) == 1:
            (fam, g), = was.items()
            return fam, "old", g
        return "none", "", ""
