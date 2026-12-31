"""도감을 **종 중심으로** 다시 묶는다 — Diadiction 의 분류 목록·종 쪽 (368).

도감 화면은 문헌마다의 항목(`AtlasEntry`)을 한 줄씩 낸다. 같은 종이 문헌 수만큼
나뉘고, 옛 이름으로 실린 것은 다른 자리에 놓인다. 여기서는 **현재 학명 하나에
그 이름과 이명으로 실린 항목을 전부 모은다.**

**읽기만 한다.** 이명을 잇는 근거는 `TaxonName`(AlgaeBase 판정 · P24)이고 여기서
새로 판단하지 않는다. 판정이 없는 이름은 적힌 이름 그대로 한 종이다.

- **이명법으로만 묶는다.** `binomial` 이 빈 항목(속까지만 적힌 것 · `cf.` · 못 읽은
  것)은 어느 종인지 말할 수 없어 종 쪽에 안 넣는다
- **변종은 그 종의 쪽에 든다.** 이름표에 변종 표기를 함께 낸다. 다만 **AlgaeBase 가
  변종을 다른 종의 이명으로 보면 그 종의 쪽으로 간다**(380 · *Epithemia zebra* var.
  *saxonica* → *Epithemia saxonica*). 떠난 쪽에는 `moved` 로 어디로 갔는지 남긴다
"""
import re

from django.db.models import Count
from django.urls import reverse

from . import atlas as atlas_mod
from . import classify
from . import data
from . import infra as infra_mod
from .models import AtlasEntry, AtlasPlacement, Biodatum, TaxonName

# 로마자의 악센트까지 — `ë` 만 두었더니 *Cyclotella kützingiana* 들이 404 였다 (374)
_BINOMIAL = re.compile(r"^([A-Z][a-zß-öø-ÿ-]+) ([a-zß-öø-ÿ-]{3,})(?=\s|$)")

STATUS_LABEL = {
    "accepted": ("유효", "Accepted"),
    "synonym": ("이명", "Synonym"),
    "absent": ("AlgaeBase 에 없음", "Not in AlgaeBase"),
    "unassessed": ("확인 필요", "Unassessed"),
    "": ("판정 없음", "Not checked"),
}


def is_binomial(name: str) -> bool:
    m = _BINOMIAL.match(name or "")
    return bool(m) and " ".join(m.groups()) == name


def url_of(name: str) -> str:
    return reverse("atlas_taxon", args=[name.replace(" ", "_")])


def _synonyms() -> dict[str, str]:
    """이명 → 현재 이름의 이명법. 못 읽는 값(`사람 메모` 두 건)은 안 잇는다.
    **종의 판정만이다** — 변종은 `Names` 가 따로 든다."""
    out = {}
    for name, valid in (TaxonName.objects.filter(status="synonym", infra="")
                        .values_list("binomial", "valid_name")):
        m = _BINOMIAL.match(valid or "")
        if m and " ".join(m.groups()) != name:
            out[name] = " ".join(m.groups())
    return out


def _resolve(name: str, syn: dict) -> str:
    """이명을 따라 현재 이름까지 간다. **현재 이름이 다시 이명인 판정이 여덟
    있다** — 끝까지 따라가고, 돌고 도는 것이면 처음 이름에 멈춘다."""
    seen, cur = {name}, name
    while cur in syn:
        cur = syn[cur]
        if cur in seen:
            return name
        seen.add(cur)
    return cur


class Names:
    """적힌 이름 → 지금의 종. 종의 이명과 변종의 이명을 함께 든다 (380).

    **판정이 유효인 변종은 종을 따라간다** — *Actinocyclus ingens* var. *ovalis* 는
    유효지만 *A. ingens* 가 *A. rattrayi* 로 가 있다. 변종만 옛 종에 남기면 쪽 하나가
    둘로 갈리고, 옛 종의 주소는 이미 현재 이름으로 넘어간다."""

    def __init__(self):
        self.syn = _synonyms()
        self.below: dict[tuple, str] = {}
        for name, infra, valid in (TaxonName.objects.filter(status="synonym")
                                   .exclude(infra="")
                                   .values_list("binomial", "infra", "valid_name")):
            m = _BINOMIAL.match(valid or "")
            if m:
                self.below[name, infra] = " ".join(m.groups())

    def current(self, binomial: str, name: str = "") -> str:
        """`name` 은 문헌에 적힌 이름 전체다 — 변종 표기를 거기서 읽는다."""
        to = self.below.get((binomial, infra_mod.key(name))) if name else None
        return _resolve(to or binomial, self.syn)

    def old(self, binomial: str, name: str, cur: str) -> str:
        """`cur` 의 쪽에 「옛 이름」 으로 적을 것. 없으면 빈 글자. 종은 여기 없고
        변종만 온 것이면 변종까지 적는다 — 종만 적으면 그 종이 옮겨 온 것이 된다."""
        if self.current(binomial) == cur:
            return "" if binomial == cur else binomial
        return f"{binomial} {infra_mod.key(name)}"

    def sources(self, cur: str) -> set[str]:
        """이 종의 항목이 적혀 있을 수 있는 이명법. **넉넉하게 낸다** — 받은 항목을
        `current` 로 다시 걸러야 한다."""
        return ({cur} | {n for n in self.syn if _resolve(n, self.syn) == cur}
                | {b for (b, _), to in self.below.items()
                   if _resolve(to, self.syn) == cur})


def _bare(names) -> list[str]:
    """옛 이름에서 변종 표기를 뗀 이명법."""
    return list(dict.fromkeys(" ".join(n.split()[:2]) for n in names))


def tree(area=(), era=(), atlas_key=()) -> list[dict]:
    """분류 목록 — 속마다 종. `[{genus, n, species: [{epithet, n, old}]}]`.

    `n` 은 도감 항목 수이고 `old` 는 도감에 실린 옛 이름이다. 옛 이름을 함께
    내려야 목록에서 `Nitzschia curta` 로 찾아도 *Fragilariopsis curta* 가 나온다.
    """
    names = Names()
    qs = data._atlas_scope(AtlasEntry.objects.exclude(binomial=""),
                          atlas_key, area, era)
    by: dict[str, dict] = {}
    for binomial, name, n in (qs.order_by().values_list("binomial", "name")
                              .annotate(n=Count("id"))):
        cur = names.current(binomial, name)
        row = by.setdefault(cur, {"n": 0, "old": set()})
        row["n"] += n
        row["old"].add(names.old(binomial, name, cur))
    out: dict[str, dict] = {}
    for name in sorted(by):
        genus, _, epithet = name.partition(" ")
        g = out.setdefault(genus, {"genus": genus, "n": 0, "species": []})
        g["n"] += by[name]["n"]
        g["species"].append({"epithet": epithet, "n": by[name]["n"],
                             "old": sorted(by[name]["old"] - {""})})
    return list(out.values())


def _korean() -> classify.Korean:
    return classify.Korean(AtlasEntry.objects.filter(atlas__key="korean")
                           .order_by("seq").values_list("item_no", "binomial", "genus"))


def classes() -> dict:
    """분류로 묶기 (369) — 기준마다 칸과, 속·종이 놓이는 칸.

    `{schemes: [{key, ko, en, nodes, genus: {속: 칸}, species: {종: 칸}}]}`.
    칸은 속마다 하나이고, **속과 다른 칸에 놓이는 종만** `species` 에 적는다
    (한국 도감뿐이다 — 옮겨 간 종은 옛 속의 과에 놓인다). 거르개와 상관없이
    같은 값이라 목록과 따로 준다."""
    korean, genera = _korean(), tree()
    typed = classify.review_classes()
    own = {"modern": classify.modern_of,
           "review": lambda g: classify.review_of(g, typed),
           "korean": lambda g: korean.genus.get(g, "none")}
    out = []
    for key, ko, en in classify.SCHEMES:
        of = {g["genus"]: own[key](g["genus"]) for g in genera}
        odd = {}
        if key == "korean":
            for g in genera:
                for s in g["species"]:
                    name = f"{g['genus']} {s['epithet']}"
                    leaf = korean.place(name, _bare(s["old"]))[0]
                    if leaf != of[g["genus"]]:
                        odd[name] = leaf
        out.append({"key": key, "ko": ko, "en": en, "nodes": classify.nodes(key),
                    "genus": of, "species": odd})
    return {"schemes": out}


def _class_rows(genus: str, name: str = "", old=()) -> list[dict]:
    """종 쪽·속 쪽의 분류 줄 — 기준 셋마다 어느 칸인가와 그 근거."""
    if name:
        leaf, why, via = _korean().place(name, _bare(old))
    else:
        leaf = _korean().genus.get(genus, "none")
        why, via = "", ""
    leaves = {"korean": leaf, "modern": classify.modern_of(genus),
              "review": classify.review_of(genus)}
    return [{"key": k, "ko": ko, "en": en, "path": classify.path(k, leaves[k]),
             "why": why if k == "korean" else "", "via": via if k == "korean" else ""}
            for k, ko, en in classify.SCHEMES]


def match(q: str = "", genus: str = "", limit: int = 24, **scope) -> dict:
    """검색 결과 위에 놓을 종 — 현재 이름이나 옛 이름이 걸린 것. 아래 항목 목록과
    같은 거르개(`scope`)를 따른다: 남극만 고른 화면에 한국 도감에만 있는 종이
    놓이면 거르개가 죽은 것으로 읽힌다."""
    q, genus = (q or "").strip().lower(), (genus or "").strip().lower()
    hits = []
    if q or genus:
        for g in tree(**scope):
            for s in g["species"]:
                name = f"{g['genus']} {s['epithet']}"
                if genus and g["genus"].lower() != genus:
                    continue
                via = "" if q in name.lower() else next(
                    (o for o in s["old"] if q in o.lower()), None)
                if via is None:
                    continue
                hits.append({"name": name, "n": s["n"], "via": via,
                             "url": url_of(name)})
    return {"rows": hits[:limit], "total": len(hits),
            "more": max(0, len(hits) - limit)}


def totals() -> dict:
    """첫 화면의 숫자."""
    t = tree()
    return {
        "genera": len(t),
        "species": sum(len(g["species"]) for g in t),
        "figures": AtlasPlacement.objects.exclude(crop_image="").count(),
        "works": AtlasEntry.objects.values("atlas").distinct().count(),
    }


def grid() -> dict:
    """첫 화면의 바둑판 — 모든 종과, 종마다 실린 문헌 (368).

    `{works: [[도감 코드, 권역, 시대]], species: [[이름, [옛 이름], 기준면,
    [[문헌 번호, 크롭, 기재]]]]}`. **문헌마다 크롭 하나씩 준다** — 화면이 권역을
    거르면 그 권역 문헌의 그림을 놓아야 한다. 크롭은 `atlas/<코드>/` 를 뗀
    나머지다(그 앞은 문헌이 말한다).

    글자를 물질화하지 않는다: 기재는 있느냐만 본다."""
    names = Names()
    works: dict[str, int] = {}
    by: dict[str, dict] = {}
    crops: dict[int, str] = {}
    for eid, crop in (AtlasPlacement.objects.exclude(crop_image="")
                      .order_by("entry_id", "seq").values_list("entry_id", "crop_image")):
        crops.setdefault(eid, crop)
    rows = (AtlasEntry.objects.exclude(binomial="")
            .order_by("atlas__key", "seq")
            .values_list("id", "atlas__key", "binomial", "name",
                         "extra__description", "extra__description_text"))
    for eid, key, binomial, name, d1, d2 in rows:
        cur = names.current(binomial, name)
        s = by.setdefault(cur, {"old": set(), "w": {}})
        s["old"].add(names.old(binomial, name, cur))
        w = s["w"].setdefault(works.setdefault(key, len(works)),
                              {"crop": "", "rank": 9, "text": 0})
        w["text"] |= int(bool(d1 or d2))
        # 대표를 고르는 차례는 속 쪽과 같다 — 현재 이름의 기본종이 먼저
        rank = (binomial != cur) + 2 * infra_mod.read(name)[0]
        crop = crops.get(eid, "")
        if crop and rank < w["rank"]:
            w["crop"], w["rank"] = crop.removeprefix(f"atlas/{key}/"), rank
    dated = {names.current(b, n) for b, n in
             Biodatum.objects.exclude(binomial="").exclude(variant="total")
             .values_list("binomial", "name").distinct()}
    return {
        "works": [[k, atlas_mod.area_of(k), atlas_mod.profile_of(k)["period"]]
                  for k in works],
        "species": [[n, sorted(s["old"] - {""}), int(n in dated),
                     # 그림이 현재 이름으로 실린 문헌을 앞에 둔다 — 화면은 첫 것을 쓴다
                     [[i, w["crop"], w["text"]] for i, w in
                      sorted(s["w"].items(), key=lambda x: x[1]["rank"])]]
                    for n, s in sorted(by.items())],
    }


def _figures(row) -> list[dict]:
    """그 항목의 그림 — 크롭이 있으면 크롭 전부, 없으면 도판 쪽.

    주석이 달린 자리는 도판이 아니다(`data._row_figure` 머리말)."""
    crops = [p for p in row["places"] if p["crop_rel"]]
    if crops:
        return [{"rel": p["crop_rel"], "url": p["crop_url"],
                 "where": p["where"], "fig": p["figures"], "crop": True}
                for p in crops]
    return [{"rel": p["plate_rel"], "url": p["plate_url"],
             "where": p["where"], "fig": p["figures"], "crop": False}
            for p in row["places"] if p["plate_rel"] and not p["note"]]


def _span(datums, kind) -> str:
    ages = [b["age"] for b in datums if b["datum"] == kind]
    if not ages:
        return ""
    lo, hi = min(ages), max(ages)
    return f"{hi:g}" if lo == hi else f"{hi:g}–{lo:g}"


def genus_page(genus: str) -> dict | None:
    """속 하나 — 속한 종마다 대표 그림 하나 (368). 없는 속이면 `None`.

    `moved` 는 문헌이 이 속으로 적었지만 현재 다른 속인 종이다. 이것이 없으면
    *Denticulopsis* 로 옮겨 간 종을 *Denticula* 에서 찾는 사람이 빈손이 된다."""
    if not re.fullmatch(r"[A-Z][a-zë-]+", genus or ""):
        return None
    names = Names()
    species = next((g["species"] for g in tree() if g["genus"] == genus), [])
    loose = AtlasEntry.objects.filter(genus=genus, binomial="").count()
    gone = {}
    for binomial, name in (AtlasEntry.objects.filter(binomial__startswith=genus + " ")
                           .order_by("binomial", "name")
                           .values_list("binomial", "name").distinct()):
        cur = names.current(binomial, name)
        if not cur.startswith(genus + " "):
            gone[names.old(binomial, name, cur)] = cur
    moved = [{"old": o, "name": c, "url": url_of(c)} for o, c in sorted(gone.items())]
    if not species and not moved and not loose:
        return None
    got: dict[str, dict] = {}
    src: set[str] = set()                     # 이 속의 항목이 적힌 이명법 전부
    for s in species:
        cur = f"{genus} {s['epithet']}"
        got[cur] = {"rel": "", "rank": 9, "figs": 0, "works": set()}
        src.update([cur, *_bare(s["old"])])
    works, n_entries = set(), 0
    for r in data._atlas_rows(list(data._atlas_entry_qs()
                                   .filter(binomial__in=src)
                                   .order_by("atlas__key", "seq"))):
        cur = names.current(r["binomial"], r["name"])
        g = got.get(cur)
        if g is None:                         # 같은 종의 다른 변종 — 딴 속에 있다
            continue
        figs = _figures(r)
        n_entries += 1
        g["figs"] += len(figs)
        g["works"].add(r["atlas"]["key"])
        works.add(r["atlas"]["key"])
        # 현재 이름으로 실린 기본종의 그림이 먼저다 — 변종이나 옛 이름의 것은
        # 그것뿐일 때 쓴다
        rank = (r["binomial"] != cur) + 2 * bool(r["infra"])
        crop = next((f["rel"] for f in figs if f["crop"]), "")
        if crop and rank < g["rank"]:
            g["rel"], g["rank"] = crop, rank
    dated = {names.current(b["binomial"], b["name"])
             for rows in data._biodatums_by_binomial(src).values() for b in rows}
    return {
        "genus": genus, "moved": moved, "n_loose": loose,
        "classes": _class_rows(genus),
        "n_entries": n_entries, "n_works": len(works),
        "n_figs": sum(g["figs"] for g in got.values()), "n_datum": len(dated),
        "species": [{
            "name": n, "url": url_of(n), "old": s["old"], "datum": n in dated,
            "rel": got[n]["rel"], "figs": got[n]["figs"], "works": len(got[n]["works"]),
        } for s in species for n in [f"{genus} {s['epithet']}"]],
    }


def page(name: str) -> dict | None:
    """종 하나. 옛 이름으로 와도 현재 이름의 쪽을 내고 `asked` 로 그 사실을 준다.
    도감에도 기준면 표에도 없는 이름이면 `None`."""
    if not is_binomial(name):
        return None
    known = Names()
    cur = known.current(name)
    members = known.sources(cur)
    nearby = list(data._atlas_entry_qs().filter(binomial__in=members)
                  .order_by("atlas__key", "seq"))
    entries = [e for e in nearby if known.current(e.binomial, e.name) == cur]
    datums = [b for rows in data._biodatums_by_binomial(members).values()
              for b in rows if known.current(b["binomial"], b["name"]) == cur]
    # 이 종의 이름으로 실렸지만 AlgaeBase 가 다른 종으로 보는 변종. 이것뿐이어도
    # 쪽을 낸다 — 404 면 옛 링크로 온 사람이 어디로 갔는지 알 수 없다
    gone = {}
    for e in nearby:
        to = known.current(e.binomial, e.name)
        if to != cur and known.current(e.binomial) == cur:
            gone[known.old(e.binomial, e.name, to)] = to
    if not entries and not datums and not gone:
        return None
    datums.sort(key=lambda b: (b["datum"], -b["age"], b["ref_label"]))
    rows = data._atlas_rows(entries)
    verdicts = {(t.binomial, t.infra): t
                for t in TaxonName.objects.filter(binomial__in=members)}

    # --- 문헌마다 묶는다. 다권 도감이 먼저, 논문은 연도순(코드가 연도로 시작한다)
    works: dict[str, dict] = {}
    names: dict[str, dict] = {}
    for r in rows:
        key = r["atlas"]["key"]
        label = f"{r['binomial']} {r['infra']}".strip()
        w = works.setdefault(key, {
            **r["atlas"], "names": [], "figs": [], "texts": [],
            "area": atlas_mod.AREA_LABEL.get(atlas_mod.area_of(key), ""),
            "age": atlas_mod.profile_of(key).get("age", ""), "url": ""})
        if label not in w["names"]:
            w["names"].append(label)
        for f in _figures(r):
            w["figs"].append({**f, "name": label})
        w["url"] = w["url"] or next(
            (p["plate_url"] or p["text_url"] for p in r["places"]
             if p["plate_url"] or p["text_url"]), "")
        x = r["extra"]
        if any(x.get(k) for k in ("description", "description_text", "ecology",
                                  "distribution", "original_note")):
            w["texts"].append({"name": r["name"], **{k: x.get(k, "") for k in (
                "description", "description_text", "description_source",
                "ecology", "distribution", "original_note")}})
        n = names.setdefault(label, {"label": label, "binomial": r["binomial"],
                                     "infra": r["infra"], "works": [],
                                     "key": infra_mod.key(r["name"])})
        if r["atlas"]["short"] not in n["works"]:
            n["works"].append(r["atlas"]["short"])
    ordered = sorted(works.values(), key=lambda w: (w["key"][:1].isdigit(), w["key"]))

    for n in names.values():
        # 변종 줄에는 변종의 판정만 단다 — 종의 것을 달면 변종을 확인한 것이 된다
        t = verdicts.get((n["binomial"], n["key"])) if n["key"] or not n["infra"] else None
        st = t.status if t else ""
        n["status"] = st
        n["status_ko"], n["status_en"] = STATUS_LABEL[st]
        n["valid"] = t.valid_name if t and st == "synonym" else ""
        n["note"] = t.note if t else ""
    head = verdicts.get((cur, ""))
    st = head.status if head else ""
    authority = next((e.authority for e in entries
                      if e.binomial == cur and not infra_mod.read(e.name)[0]
                      and e.authority), "")
    genus = cur.split(" ")[0]
    # 산출 기록은 이명법만 든다 — 변종인지는 같은 항목번호의 도감 항목이 안다
    printed = {(e.atlas.key, e.item_no): e.name for e in nearby if e.item_no}
    occ = [o for b, v in data._occurrences_by_binomial(members).items() for o in v
           if known.current(b, printed.get((o["source"], o["item_no"]), "")) == cur]
    old = sorted({known.old(e.binomial, e.name, cur) for e in entries} - {""})
    return {
        "name": cur, "genus": genus, "authority": authority,
        "asked": name if name != cur else "",
        "status": st, "status_ko": STATUS_LABEL[st][0], "status_en": STATUS_LABEL[st][1],
        "status_note": head.note if head else "",
        "old": old,
        "moved": [{"old": o, "name": c, "url": url_of(c)} for o, c in sorted(gone.items())],
        "classes": _class_rows(genus, cur, old),
        "works": ordered,
        "text_works": [w for w in ordered if w["texts"]],
        "n_texts": sum(len(w["texts"]) for w in ordered),
        # 그 종만 잘라 낸 그림이 있는 문헌이 먼저다 — 도판 쪽 전체는 어느 것이
        # 이 종인지 찾아야 보인다
        "fig_works": sorted((w for w in ordered if w["figs"]),
                            key=lambda w: not any(f["crop"] for f in w["figs"])),
        "n_figs": sum(len(w["figs"]) for w in ordered),
        "areas": list(dict.fromkeys(w["area"] for w in ordered if w["area"])),
        "names": sorted(names.values(), key=lambda n: (n["binomial"] != cur, n["label"])),
        "datums": datums,
        "fo": _span(datums, "FO"), "lo": _span(datums, "LO"),
        "datum_q": sorted({b["binomial"] for b in datums}),
        "occurrences": occ,
    }
