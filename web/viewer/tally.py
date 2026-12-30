"""산출표 — 검토 결과를 종별로 센다 (P34).

**읽기 전용이고 저장하지 않는다.** 종명은 `DiatomObject.species` 에 이미 있고
세는 규칙도 `data._summary_rows` 에 이미 있다(`per_sp`, 202). 산출표를 테이블에
넣으면 두 벌이 되어 **종명 하나를 고치는 순간 어긋난다** — P17 의 파생 항목
(`derived_series`)이 저장하지 않는 것과 같은 이유다.

**이름이 `tally` 인 이유** — 도감 쪽에 이미 `Occurrence`(문헌의 종 × 지역 출현
기록, P20)가 있다. 이것은 검토 결과를 슬라이드·시료별로 센 집계라 다른 것이고,
한 낱말로 섞이면 화면·코드에서 둘이 같은 것으로 읽힌다. 화면 문구는 "산출표"·
"종" 이다.

## 세는 규칙 (사용자 2026-11-13)

- **파편은 세지 않는다.** 종 줄은 **세는 분류**(`ClassDef.counted=True`)의 개체만
  센다. 파편에 붙은 종명도 뺀다. 파편은 열마다 **파편 비율** 하나로만 보인다 —
  식은 비교 화면과 같다(`data.count_column`).
- **비율의 분모는 종명이 붙은 개체**다(`n_identified`) — 논문의 관례로 센 개체는
  전부 동정한 것이다. 세는 개체 전체를 분모로 하면 동정률이 낮은 지금은 모든
  종이 0 근처로 눌린다. 그래서 **동정률을 늘 함께 낸다** — 종명이 2%인 열을
  100%의 그림처럼 내면 안 된다.
- **이름은 적힌 그대로 묶는다.** 이명을 합치지 않는다(논문 이름은 그 시대의
  이름이다). 한 종명이 분류 둘에 걸쳐 있으면(`Eucampia` 와 미분류처럼) 종 줄
  하나로 더한다 — 분류는 형태로 고른 것이고 종명이 더 아래 층이다.
- **사진 없이 적은 계수**(`ManualCount`, 378)는 `add_manual` 한 곳에서 더한다.
  끊는 자리(`cut`)는 이 수를 안 본다 — 보충 시야가 손으로 적은 수를 따라
  움직이면 검토하는 사람이 범위를 잡을 수 없다.
"""

import math
from collections import Counter

from . import data, manualcount, microcount

# 산출표에 아예 안 넣는 관찰 이름표 (사용자 2026-11-30). **Smear 는 SAM 으로만
# 센 도말 관찰이라** 처리 방법이 달라 같은 깊이의 다른 관찰과 더하면 안 된다.
# `집계 제외` 를 켜는 것과 달리 사람이 관찰마다 기억할 필요가 없다 — 앞으로
# 들어오는 Smear 도 빠진다. 대소문자·앞뒤 공백을 안 가린다(`batch_scope` 와 같다).
# 목록·합계·비교 화면은 그대로 둔다 — 빼는 것은 산출표·CSV·그래프뿐이다.
TALLY_EXCLUDE_OBS = ("smear",)


# CSV 는 영문이다 — 「변종 미정」 만 옮긴다
VARIETY_CSV = {"": "variety undetermined"}


def excluded_obs(slide) -> bool:
    """이 관찰을 이름표 때문에 산출표에서 빼는가."""
    return (slide.obs_label or "").strip().lower() in TALLY_EXCLUDE_OBS


def column(summary: dict) -> dict:
    """슬라이드 하나의 집계(`data._slide_summary`)를 산출표 열 하나로 접는다.

    `per_species` 는 종명 → 수(세는 분류만). `species_cls` 는 종명 → 분류마다의
    수 — 막대 색을 고를 때 쓴다.
    """
    per_cls = {c["key"]: c["n"] for c in summary["class_counts"]}
    counted = {c["key"] for c in data.counted_classes()}
    per_species: Counter = Counter()
    species_cls: dict[str, Counter] = {}
    # *E. antarctica* 는 변종까지 적어도 **종 하나로 센다** — 변종마다의 수는
    # `per_variety` 에 따로 든다(종 줄 아래에 나눠 보인다). 안 접으면 변종을 적는
    # 순간 종의 합계와 그래프에서 그 개체가 빠진다.
    per_variety: Counter = Counter()
    for sc in summary.get("species_counts", ()):
        if sc["cls"] not in counted:
            continue                       # 파편·미분류에 붙은 종명은 안 센다
        name = data.fold_variety(sc["species"])
        var = data.eucampia_variety(sc["species"])
        if var:
            per_variety[var] += sc["n"]
        per_species[name] += sc["n"]
        species_cls.setdefault(name, Counter())[sc["cls"]] += sc["n"]
    n_identified = sum(per_species.values())
    cc = data.count_column(per_cls, summary["n_detected"])
    return {
        **cc,
        "n_detected": summary["n_detected"],
        "n_identified": n_identified,
        "n_unnamed": cc["n_counted"] - n_identified,
        "id_pct": (round(100.0 * n_identified / cc["n_counted"], 1)
                   if cc["n_counted"] else None),
        "per_species": dict(per_species),
        "species_cls": {k: dict(v) for k, v in species_cls.items()},
        "per_variety": dict(per_variety),
        # 그래프의 CRS(분류 하나 전체)와 시야당 개체가 쓴다 (P34 5단계)
        "per_cls": per_cls,
        "detected_groups": summary.get("detected_groups", 0),
    }


def variety_split(col: dict) -> list[dict]:
    """*E. antarctica* 를 변종으로 나눈 수 — 변종마다, 끝에 「변종 미정」.

    **더하면 종 줄의 수다.** 변종을 하나도 안 적었으면 빈 목록 — 전부 미정인
    줄을 늘 놓으면 표만 길어진다. 말단판은 변종을 못 가르므로(Fryxell 1991)
    미정이 남는 것이 정상이다.
    """
    per = col.get("per_variety") or {}
    if not per:
        return []
    out = [{"key": k, "label": lab, "n": per.get(k, 0)}
           for k, lab in data.EUCAMPIA_VARIETIES]
    rest = col["per_species"].get(data.EUCAMPIA_SPECIES, 0) - sum(per.values())
    out.append({"key": "", "label": "변종 미정", "n": rest})
    return out


def species_bars(col: dict) -> list[dict]:
    """슬라이드 화면 `종` 막대 (P34 3단계). 분류 막대(`data._class_bars`)와 같은 모양.

    **길이는 가장 많은 종에 대한 비율**이고(분류 막대와 같다), `share` 가 종명이
    붙은 개체에 대한 비율이다. **색은 그 종이 가장 많이 붙은 분류의 마스크 색**
    — 사진에서 파랗던 것이 막대에서도 파래야 한다(230).

    차례는 많은 순, 같으면 이름순.
    """
    colors = {r["key"]: r["color"] for r in data._class_rows()}
    per = col["per_species"]
    top = max(per.values(), default=0)
    n_id = col["n_identified"]
    out = []
    for name, n in sorted(per.items(), key=lambda kv: (-kv[1], kv[0])):
        by_cls = col["species_cls"].get(name, {})
        cls = max(sorted(by_cls), key=lambda k: by_cls[k]) if by_cls else ""
        out.append({"label": name, "n": n, "cls": cls,
                    "color": colors.get(cls) or "",
                    "pct": round(100 * n / top) if top else 0,
                    "share": round(100.0 * n / n_id, 1) if n_id else None})
    return out


# ─────────────────────────────────────────── 지점 단위 산출표 (P34 4단계)

def merge(cols: list[dict]) -> dict:
    """열 여럿을 하나로 더한다 — **같은 시료의 관찰은 더한다** (P34 6.2).

    관찰은 시료 하나를 처리 방법을 달리해 본 것이라 서로 동등하고 대표를 몰래
    고를 근거가 없다(063 · `derived_series()` 머리말). 비율은 더한 수에서 다시
    낸다 — 비율을 평균하면 개체가 적은 관찰이 같은 무게를 받는다.
    """
    per: Counter = Counter()
    pcls: Counter = Counter()
    pvar: Counter = Counter()
    for c in cols:
        pvar.update(c.get("per_variety") or {})
        per.update(c["per_species"])
        pcls.update(c.get("per_cls") or {})
    n = {k: sum(c.get(k) or 0 for c in cols)
         for k in ("n_detected", "n_counted", "n_frag", "n_identified",
                   "detected_groups")}
    # 산출 범위 (P36) — **관찰마다 따로 끊은 뒤에 더한다**(사용자 11-17). 목표도
    # 관찰 수만큼 더한다: 관찰 둘을 200 씩 세었으면 그 열은 400 중 몇이다.
    # 하나라도 미달이면 미달이다.
    sc = {}
    if cols and "goal_hit" in cols[0]:
        sc = {k: sum(c.get(k) or 0 for c in cols)
              for k in ("goal_hit", "n_reviewed", "n_scope", "n_supp", "e_n", "e_frag")}
        # **사진 없는 관찰은 목표를 늘리지 않는다** (378) — 그 수는 같은 시료의
        # 모자란 목표를 채우러 온 것이다. 그런 관찰뿐이면 목표는 하나다.
        own = [c for c in cols if not c.get("manual_only")]
        pool = sum(c["goal_hit"] for c in cols if c.get("manual_only"))
        gn = [c.get("goal_n") for c in (own or cols[:1])]
        sc["goal_n"] = None if None in gn else sum(gn)
        if None in gn:
            sc["reached"] = None
        elif own:
            sc["reached"] = pool >= sum(max(0, c["goal_n"] - c["goal_hit"]) for c in own)
        else:
            sc["reached"] = pool >= sc["goal_n"]
        sc["manual_only"] = not own
        sc["target_pct"] = (round(100.0 * sc["goal_hit"] / sc["goal_n"], 1)
                            if sc["goal_n"] else None)
    man = {k: sum((Counter(c.get(k) or {}) for c in cols), Counter())
           for k in ("per_manual", "per_partial")}
    man.update({k: sum(c.get(k) or 0 for c in cols)
                for k in ("n_manual", "n_partial", "n_manual_goal", "n_entries")})
    # 시야당 개체의 분자 — 직접 입력에는 나눌 시야가 없다
    man["n_photo"] = sum(c.get("n_photo", c["n_counted"]) for c in cols)
    return {**n, **sc, **man,
            "n_unnamed": n["n_counted"] - n["n_identified"],
            "frag_pct": (round(100.0 * n["n_frag"] / n["n_detected"], 1)
                         if n["n_detected"] else None),
            "id_pct": (round(100.0 * n["n_identified"] / n["n_counted"], 1)
                       if n["n_counted"] else None),
            "per_species": dict(per),
            "per_variety": dict(pvar),
            "per_cls": dict(pcls)}


def _name_key(name: str) -> tuple:
    """속 알파벳순, 속 안에서 종순 — 견본 표(Table 2)의 차례."""
    genus, _, rest = name.partition(" ")
    return (genus.lower(), rest.lower(), name)


def _short(name: str, prev: str) -> str:
    """바로 윗줄과 속이 같으면 속명을 첫 글자로 줄인다 (`A. ingens`). 견본 표가
    그렇게 적는다. **CSV 에는 안 쓴다** — 줄을 정렬하거나 거르면 윗줄이 바뀐다."""
    genus, sp, rest = name.partition(" ")
    if sp and prev.partition(" ")[0] == genus:
        return f"{genus[0]}. {rest}"
    return name


def _variety_rows(cols: list[dict]) -> list[dict]:
    """종 줄 아래의 변종 줄 — 칸의 모양은 종 줄과 같다. **합계에는 안 더한다**:
    위 종 줄에 이미 들어 있다."""
    whole = variety_split(merge(cols))
    n_id = sum(c["n_identified"] for c in cols)
    out = []
    for v in whole:
        cells = []
        for c in cols:
            # 이 열에는 변종이 하나도 없을 수 있다 — 그때 그 열은 전부 미정이다
            n = ((c.get("per_variety") or {}).get(v["key"], 0) if v["key"]
                 else c["per_species"].get(data.EUCAMPIA_SPECIES, 0)
                 - sum((c.get("per_variety") or {}).values()))
            cells.append({"n": n, "noid": not c["n_identified"],
                          "pct": (round(100.0 * n / c["n_identified"], 1)
                                  if n and c["n_identified"] else None)})
        out.append({**v, "cells": cells, "total": v["n"],
                    "total_pct": round(100.0 * v["n"] / n_id, 1) if n_id else None})
    return out


def rule_excluded(slide) -> str:
    """규칙으로 산출표에서 빠지는 관찰이면 그 이유, 아니면 빈 문자열."""
    if excluded_obs(slide):
        return "Smear"
    if slide.exclude_from_totals:
        return "집계 제외"
    return ""


def locality_table(site_code: str, loc_code: str, split_obs: bool = False,
                   goal_key: str = "site", drop=(), add=()) -> dict | None:
    """지점 하나의 산출표 — 열은 시료(깊이·단면 위치 차례), 줄은 종.

    **`집계 제외` 관찰은 뺀다**(목록·합계·`derived_series` 와 같은 규칙).
    **`숨김` 은 센다** — 보기 상태이지 자료의 성질이 아니다.
    **이름표가 Smear 인 관찰도 뺀다**(`TALLY_EXCLUDE_OBS` · 11-30).

    `split_obs` 면 관찰마다 열을 가른다(사용자가 나중에 조정할 수 있게).

    **열은 산출 범위로 끊은 것이다** (P36). `goal_key` 는 `parse_goal` 의 열쇠 —
    `site` 면 이 지점의 해상도, `all` 이면 끊지 않는다(260 까지의 셈).

    **넣을 관찰을 사람이 고른다** (358). `drop` 은 기본으로 들어가는 관찰 중 뺄
    것, `add` 는 규칙(집계 제외 · Smear)으로 빠지는 관찰 중 넣을 것의 슬러그다.
    **"고른 목록" 이 아니라 기본에서 달라진 것만 적는다** — 그래야 나중에 들어온
    관찰이 고르기를 한 주소에도 저절로 들어가고, 주소가 짧다. 모르는 슬러그는
    버린다(합쳐져 사라진 관찰 · 남의 지점).
    """
    from .models import Locality

    loc = (Locality.objects.select_related("site")
           .filter(site__code=site_code, code=loc_code).first())
    if loc is None:
        return None
    slides = sorted((sl for sm in loc.samples.select_related("locality").all()
                     for sl in sm.slides.live()), key=data._slide_order)
    drop, add = set(drop), set(add)
    used, slide_opts = [], []
    n_excluded = n_obs_excluded = n_dropped = n_added = 0
    for sl in slides:
        why = rule_excluded(sl)
        on = (sl.slug in add) if why else (sl.slug not in drop)
        if on:
            used.append(sl)
            n_added += bool(why)
        elif why == "Smear":
            n_obs_excluded += 1
        elif why:
            n_excluded += 1
        else:
            n_dropped += 1
        sm = sl.sample
        slide_opts.append({
            "slug": sl.slug, "name": sl.name, "on": on, "why": why,
            "head": (sm.code if sm and (loc.kind == "outcrop" or sm.depth_cm is None)
                     else f"{sm.depth_cm:g} cm" if sm else sl.name),
            "obs": sl.obs_label or (f"({sl.obs_no})" if sl.obs_no else ""),
        })
    goal = goal_for(goal_key, loc)
    scoped = data.scope_rows(used)
    manual = manualcount.for_slides(used)
    outcrop = loc.kind == "outcrop"

    # 열 — 시료마다(또는 관찰마다) 하나. 차례는 `_slide_order` 그대로라 같은
    # 시료의 관찰은 붙어 있다.
    groups: list[tuple[tuple, list]] = []
    for sl in used:
        key = (sl.sample_id, sl.id if split_obs else None)
        if groups and groups[-1][0] == key:
            groups[-1][1].append(sl)
        else:
            groups.append((key, [sl]))

    cols = []
    for _, sls in groups:
        c = merge([add_manual(cut_column(scoped[sl.id], goal), manual.get(sl.id, ()),
                              goal, manual_only=not sl.image_dir) for sl in sls])
        sm = sls[0].sample
        if outcrop or sm is None or sm.depth_cm is None:
            head = sm.code if sm else sls[0].name
        else:
            head = f"{sm.depth_cm:g} cm"
        c.update({
            "head": head,
            # 이름표가 빈 관찰이 많다 — 비우면 같은 깊이 열 둘이 구분이 안 된다
            "obs": ((sls[0].obs_label or (f"({sls[0].obs_no})" if sls[0].obs_no
                                          else sls[0].slug))
                    if split_obs else ""),
            "n_obs": len(sls),
            "slugs": [sl.slug for sl in sls],
            "depth_cm": sm.depth_cm if sm else None,
            # 현미경 계수 (P37) — **끊은 범위와 상관없다.** 관찰에 사람이 적은
            # 수를 그대로 더한다
            # 사진 없는 관찰은 안 적었어도 「일부」 로 안 친다 (378) — 셀 슬라이드가 없다
            "mc": microcount.column([sl for sl in sls
                                     if sl.image_dir or sl.mc_valves is not None]),
        })
        cols.append(c)

    names = sorted({n for c in cols for k in ("per_species", "per_partial")
                    for n in c[k]}, key=_name_key)
    rows, prev = [], ""
    for name in names:
        cells = []
        for c in cols:
            n = c["per_species"].get(name, 0)
            # 일부 종만 센 직접 입력 — 개체 수에는 들고 % 에는 안 든다
            part = c["per_partial"].get(name, 0)
            man = c["per_manual"].get(name, 0) + part
            cells.append({"n": n + part, "ratio_n": n, "part": part, "man": man,
                          "photo": n + part - man,
                          "pct": (round(100.0 * n / c["n_identified"], 1)
                                  if n and c["n_identified"] else None),
                          # 칸에서 카탈로그로 가는 길 — 관찰이 하나인 열만.
                          # 더한 열은 어느 관찰로 갈지 고를 근거가 없다
                          "slug": (c["slugs"][0] if len(c["slugs"]) == 1
                                   and n + part > man else ""),
                          "noid": not c["n_identified"]})
        total = sum(x["n"] for x in cells)
        n_id = sum(c["n_identified"] for c in cols)
        rows.append({"name": name, "short": _short(name, prev), "cells": cells,
                     "total": total,
                     "man": sum(x["man"] for x in cells),
                     "part": sum(x["part"] for x in cells),
                     # 합계 열의 % — 더한 수에서 낸다(열마다의 % 를 평균하지 않는다)
                     "total_pct": (round(100.0 * sum(x["ratio_n"] for x in cells) / n_id, 1)
                                   if n_id else None)})
        prev = name
        if name == data.EUCAMPIA_SPECIES:
            rows[-1]["varieties"] = _variety_rows(cols)
    tot = merge(cols) if cols else None
    mc_any = any(c["mc"]["n_entered"] for c in cols)
    return {"loc": loc, "site": loc.site, "is_outcrop": outcrop,
            "cols": cols, "rows": rows, "total": tot,
            "man_any": any(c["n_entries"] for c in cols),
            "mc_any": mc_any, "mc_const": microcount.constants(),
            "split_obs": split_obs, "goal": goal, "target": goal["key"],
            "n_excluded": n_excluded, "n_obs_excluded": n_obs_excluded,
            "n_dropped": n_dropped, "n_added": n_added, "slide_opts": slide_opts,
            "drop": sorted(o["slug"] for o in slide_opts if not o["on"] and not o["why"]),
            "add": sorted(o["slug"] for o in slide_opts if o["on"] and o["why"])}


# ─────────────────────────────────────────── 산출 대상 시야 (260 → P36)

# 지점의 해상도 → 완형 목표 (P36 · 사용자 11-17). 수를 칸에 안 두는 이유는
# `Locality.resolution` 머리말.
RESOLUTION_TARGET = {"low": 200, "high": 400}
GOAL_CHOICES = (200, 300, 400)
GOAL_MAX = 5000            # 직접 입력의 위쪽 — 오타(20000)를 그대로 받지 않는다
# E — Eucampia 만 센다 (P35 의 개수). **완형 유형만** 100 에 들어가고 파편은 수만 보인다.
E_TARGET = 100
E_CLS = "eucampia"
E_FRAG = "eucampia_frag"


def parse_goal(raw) -> tuple[str, str]:
    """`?target=` → `(열쇠, 오류 문구)`. 열쇠는 `site` · `all` · `E` · 정수 문자열.

    비었으면 `site`(지점의 해상도). **못 읽은 값은 조용히 바꾸지 않고 말한다** —
    1000 을 적었는데 다른 수로 그려지면 그 그림이 1000 기준인 줄 안다(260).
    """
    v = str(raw or "").strip()
    if v in ("", "site"):
        return "site", ""
    if v == "all":
        return "all", ""
    if v in ("E", "e"):
        return "E", ""
    try:
        n = int(v)
    except ValueError:
        return "site", f"목표 「{v}」 를 읽지 못해 지점 설정으로 셉니다."
    if not 1 <= n <= GOAL_MAX:
        return "site", f"목표는 1~{GOAL_MAX} 입니다 — 「{v}」 대신 지점 설정으로 셉니다."
    return str(n), ""


def goal_for(key: str, loc) -> dict:
    """열쇠와 지점 → 이 열을 세는 목표. `mode` 는 `n`(완형 n 개) · `all` · `E`."""
    if key == "all":
        return {"key": key, "mode": "all", "n": None, "label": "전체"}
    if key == "E":
        return {"key": key, "mode": "E", "n": E_TARGET, "label": f"E {E_TARGET}"}
    if key == "site":
        res = getattr(loc, "resolution", None) or "low"
        n = RESOLUTION_TARGET.get(res, RESOLUTION_TARGET["low"])
        return {"key": key, "mode": "n", "n": n, "res": res,
                "label": f"{n} ({'고' if res == 'high' else '저'}해상도)"}
    return {"key": key, "mode": "n", "n": int(key), "label": key}


def cut(sc: dict, goal: dict, counted: set) -> dict:
    """관찰 하나의 줄(`data.scope_rows` 의 한 슬라이드)을 목표에서 끊는다 (P36).

    - g0 부터 **검토를 마친 시야만** 따라간다(미검토는 줄에 아예 없다 — 건너뛴다)
    - 누적이 목표에 **닿는 시야까지**가 산출 대상, 그 뒤는 **보충 시야**
    - 마지막 시야에서 목표를 넘는 완형은 **자리 순으로 뒤의 것부터 밖**이다.
      파편·미분류·(E 일 때) 다른 개체는 그 시야 것을 **전부** 센다
    - 못 닿으면 전부 세고 `reached=False`(미달)

    누적하는 것: `n` 이면 세는 분류(완형), `E` 면 `eucampia` 하나. `all` 은 안 끊는다.
    """
    mode, n = goal["mode"], goal["n"]
    whole = {E_CLS} if mode == "E" else counted
    by_vp: dict[int, list] = {}
    for r in sc["rows"]:
        by_vp.setdefault(r[0], []).append(r)
    kept, scope, supp = [], [], []
    acc, done = 0, False
    for vp in sc["vps"]:
        if done:
            supp.append(vp)
            continue
        scope.append(vp)
        for r in by_vp.get(vp, ()):
            if mode != "all" and r[2] in whole:
                if acc >= n:
                    continue               # 마지막 시야의 넘친 완형
                acc += 1
            kept.append(r)
        if mode != "all" and acc >= n:
            done = True
    return {"rows": kept, "scope": scope, "supp": supp,
            "reached": None if mode == "all" else done, "acc": acc}


def _fold_per_sp(per_sp: Counter) -> Counter:
    out: Counter = Counter()
    for (cls, sp), n in per_sp.items():
        out[(cls, data.fold_variety(sp))] += n
    return out


def cut_column(sc: dict, goal: dict) -> dict:
    """끊은 줄을 산출표 열 하나로 — `column()` 에 그대로 넣는다. 그 뒤의 표·그래프·
    CSV 는 무엇이 끊겼는지 모른다(끊은 결과만 받는다)."""
    counted = {c["key"] for c in data.counted_classes()}
    ct = cut(sc, goal, counted)
    per_cls: Counter = Counter()
    per_sp: Counter = Counter()
    for _vp, _pos, cls, sp, _key in ct["rows"]:
        per_cls[cls] += 1
        if sp:
            per_sp[(cls, sp)] += 1
    c = column({
        "class_counts": [{"key": k, "n": v} for k, v in per_cls.items()],
        "species_counts": [{"cls": k, "species": sp, "n": v}
                           for (k, sp), v in sorted(per_sp.items())],
        "n_detected": len(ct["rows"]),
        "detected_groups": len(ct["scope"]),
    })
    mode = goal["mode"]
    hit = per_cls.get(E_CLS, 0) if mode == "E" else c["n_counted"]
    c.update({
        "goal_n": goal["n"],
        "goal_hit": hit,
        "reached": ct["reached"],
        "n_reviewed": len(sc["vps"]),
        "n_scope": len(ct["scope"]),
        "n_supp": len(ct["supp"]),
        "supp_vps": ct["supp"],
        "e_n": per_cls.get(E_CLS, 0),
        "e_frag": per_cls.get(E_FRAG, 0),
        "target_pct": (round(100.0 * hit / goal["n"], 1) if goal["n"] else None),
        # 산출 비교(202)가 파편 분류 아래의 종명까지 쓴다 — `per_species` 는 세는
        # 분류만이라 그쪽에는 모자란다. 튜플 열쇠라 JSON 으로 내보내지 않는다
        # 비교 화면도 변종을 종으로 접는다 — 산출표와 수가 같아야 한다
        "_per_sp": dict(_fold_per_sp(per_sp)),
        "goal_label": goal["label"],
    })
    return c


MANUAL_CLS = "manual"        # 분류를 모르는 직접 입력 — `ClassDef` 의 열쇠가 아니다


def add_manual(col: dict, entries, goal: dict, manual_only: bool = False) -> dict:
    """끊은 열에 사진 없이 적은 계수를 더한다 (378). 산출표·그래프·CSV·비교가 다 여기를
    지난다. **적은 것이 없어도 부른다** — 그래야 열의 모양이 하나다.

    - 전부 센 것(`complete`)은 사진의 완형과 똑같이 종 수·동정률·% 에 든다
    - 일부 종만 센 것은 `per_partial` 에 따로 든다 — 개체 수로만 보인다
    - `in_goal` 이면 목표에 든다. **사진 쪽을 줄이지 않는다** — 그래서 목표를 넘을
      수 있다(230/200). E 는 *Eucampia* 만 센다
    - 분류는 속 이름이 분류 열쇠와 같을 때만 안다(`Chaetoceros` → CRS). 나머지는
      `MANUAL_CLS` 다
    """
    counted = {c["key"] for c in data.counted_classes()}
    per = Counter(col["per_species"])
    pvar = Counter(col.get("per_variety") or {})
    pcls = Counter(col.get("per_cls") or {})
    sp_cls = {k: Counter(v) for k, v in col["species_cls"].items()}
    man, part = Counter(), Counter()
    n_man = n_part = n_goal = e_n = unnamed = 0
    for e in entries:
        rows = [(r.species, r.n) for r in e.rows.all() if r.n]
        total = sum(n for _, n in rows) + e.n_unnamed
        euc = sum(n for sp, n in rows if manualcount.genus(sp) == E_CLS)
        if e.in_goal:
            n_goal += euc if goal["mode"] == "E" else total
        if not e.complete:
            n_part += total
            for sp, n in rows:
                part[data.fold_variety(sp)] += n
            continue
        n_man += total
        e_n += euc
        unnamed += e.n_unnamed
        for sp, n in rows:
            name, var = data.fold_variety(sp), data.eucampia_variety(sp)
            g = manualcount.genus(sp)
            cls = g if g in counted else MANUAL_CLS
            per[name] += n
            man[name] += n
            pcls[cls] += n
            sp_cls.setdefault(name, Counter())[MANUAL_CLS] += n
            if var:
                pvar[var] += n
    if unnamed:
        pcls[MANUAL_CLS] += unnamed
    n_counted = col["n_counted"] + n_man
    n_id = col["n_identified"] + sum(man.values())
    hit = col["goal_hit"] + n_goal
    gn = col["goal_n"]
    return {**col,
            "per_species": dict(per), "per_variety": dict(pvar), "per_cls": dict(pcls),
            "species_cls": {k: dict(v) for k, v in sp_cls.items()},
            "n_photo": col["n_counted"], "n_counted": n_counted, "n_identified": n_id,
            "n_unnamed": n_counted - n_id,
            "id_pct": round(100.0 * n_id / n_counted, 1) if n_counted else None,
            "goal_hit": hit, "e_n": col["e_n"] + e_n,
            "reached": None if gn is None else bool(col["reached"] or hit >= gn),
            "target_pct": round(100.0 * hit / gn, 1) if gn else None,
            "per_manual": dict(man), "per_partial": dict(part),
            "n_manual": n_man, "n_partial": n_part, "n_manual_goal": n_goal,
            "n_entries": len(entries),
            "manual_only": manual_only}


def supplement_vps(slide) -> set:
    """시야 목록·검토 화면의 「보충」 표지 — **지점 설정의 목표로** 끊는다 (P36).
    화면에서 고른 목표가 아니다: 시야 목록에는 고르는 줄이 없고, 보충인지 아닌지가
    보는 화면마다 달라지면 검토하는 사람이 범위를 잡을 수 없다."""
    sc = data.scope_rows([slide])[slide.id]
    goal = goal_for("site", slide.locality)
    counted = {c["key"] for c in data.counted_classes()}
    return set(cut(sc, goal, counted)["supp"])


def scope_keys(slide) -> dict:
    """`(이미지, 키)` → `"in"`(산출표가 세는 개체) · `"supp"`(보충). 개체 카탈로그의
    산출 범위 거르개가 쓴다.

    **산출표와 같은 `cut` 을 지난다** — 여기서 시야로만 가르면 마지막 시야에서
    목표를 넘친 완형이 「산출 대상」 에 들어 카드의 수와 산출표의 수가 어긋난다.
    목표는 지점 설정이다(`supplement_vps` 와 같다). 열쇠가 없는 개체는 산출표가
    아예 안 세는 것이다(합성본에 없는 것 등).
    """
    sc = data.scope_rows([slide])[slide.id]
    counted = {c["key"] for c in data.counted_classes()}
    kept = {r[4] for r in cut(sc, goal_for("site", slide.locality), counted)["rows"]}
    return {r[4]: ("in" if r[4] in kept else "supp") for r in sc["rows"]}


def table_csv(t: dict, unit: str = "n") -> str:
    """산출표를 CSV 로 (P34 6.3). **속명을 줄이지 않는다**, **0 도 0 으로 적는다** —
    빈칸은 사람이 읽는 표의 관례이고, 받아서 계산하는 쪽에는 "안 셌다" 로 읽힌다."""
    import csv
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    pct = unit == "pct"
    heads = [c["head"] + (f" ({c['obs']})" if c["obs"] else "") for c in t["cols"]]
    w.writerow(["species", *heads, "total"])
    for r in t["rows"]:
        vals = [(x["pct"] or 0) if pct else x["n"] for x in r["cells"]]
        w.writerow([r["name"], *vals, (r["total_pct"] or 0) if pct else r["total"]])
    tot = t["total"] or {}
    w.writerow(["(identified)", *[c["n_identified"] for c in t["cols"]],
                tot.get("n_identified", 0)])
    w.writerow(["(counted, non-fragment)", *[c["n_counted"] for c in t["cols"]],
                tot.get("n_counted", 0)])
    w.writerow(["(identified %)", *[c["id_pct"] if c["id_pct"] is not None else ""
                                    for c in t["cols"]], tot.get("id_pct") or ""])
    w.writerow(["(fragment % of detected)",
                *[c["frag_pct"] if c["frag_pct"] is not None else "" for c in t["cols"]],
                tot.get("frag_pct") or ""])
    # 직접 입력 (378) — 위 수에 이미 들어 있는 것을 갈라 적는다. 언제나 개체 수다
    if t.get("man_any"):
        cs = t["cols"]
        for r in t["rows"]:
            if r["man"]:
                w.writerow([f"({r['name']} - manual entry, included above)",
                            *[x["man"] for x in r["cells"]], r["man"]])
        for lab, k in (("(manual entry: all taxa counted, in %)", "n_manual"),
                       ("(manual entry: selected taxa only, not in %)", "n_partial"),
                       ("(manual entry: counted toward goal)", "n_manual_goal")):
            w.writerow([lab, *[c[k] for c in cs], tot.get(k, 0)])
    # 변종은 종 줄에 이미 들어 있다 — 종 줄들 사이에 두면 받는 쪽이 두 번 더한다
    for r in t["rows"]:
        for v in r.get("varieties") or ():
            w.writerow([f"({r['name']} {VARIETY_CSV.get(v['key'], v['label'])})",
                        *[(x["pct"] or 0) if pct else x["n"] for x in v["cells"]],
                        (v["total_pct"] or 0) if pct else v["total"]])
    # 산출 범위 (P36) — 어떤 목표로 끊었는지 표 밖에서도 읽혀야 한다
    g = t.get("goal") or {}
    cols = t["cols"]
    w.writerow([f"(goal: {g.get('label', '')})", *["" for _ in cols], ""])
    w.writerow(["(viewpoints counted)", *[c.get("n_scope", "") for c in cols], ""])
    w.writerow(["(supplementary viewpoints)", *[c.get("n_supp", "") for c in cols], ""])
    if g.get("mode") == "E":
        w.writerow(["(Eucampia whole)", *[c.get("e_n", "") for c in cols], ""])
        w.writerow(["(Eucampia fragments)", *[c.get("e_frag", "") for c in cols], ""])
    if g.get("n"):
        w.writerow(["(goal reached)", *["yes" if c.get("reached") else "no"
                                        for c in cols], ""])
        w.writerow([f"(goal attainment %)",
                    *[c["target_pct"] for c in cols], ""])
    # 현미경 계수 (P37) — 위의 셈과 별개. **안 셌으면 빈칸이다**(0 이 아니다 —
    # 0 은 세었더니 없었다는 뜻이라 받는 쪽이 둘을 갈라 읽어야 한다)
    if any(c.get("mc", {}).get("n_entered") for c in cols):
        k = microcount.constants()
        mc = [c["mc"] for c in cols]
        def cell(m, key):
            return "" if m[key] is None else m[key]
        w.writerow(["(microscope count - separate from the viewer count)",
                    *["" for _ in cols], ""])
        w.writerow(["(mc whole valves - no fragments)", *[cell(m, "valves") for m in mc], ""])
        w.writerow(["(mc fields)", *[cell(m, "fields") for m in mc], ""])
        w.writerow(["(mc valves per g)",
                    *["" if m["vpg"] is None else f"{m['vpg']:.4g}" for m in mc], ""])
        w.writerow(["(mc relative error %)", *[cell(m, "err_pct") for m in mc], ""])
        w.writerow(["(mc observations entered / in column)",
                    *[f"{m['n_entered']}/{m['n_obs']}" for m in mc], ""])
        w.writerow([f"(mc constants: {k['dry_g']:g} g / {k['susp_ml']:g} mL / "
                    f"{k['aliquot_ul']:g} uL; beaker {k['beaker_mm']:g} mm"
                    f"{' PROVISIONAL' if k['beaker_provisional'] else ''}; "
                    f"field {k['fov_mm2']} mm2)", *["" for _ in cols], ""])
    return buf.getvalue()


# ─────────────────────────────────────────── 산출 그래프 (P34 5단계)

# **기본 종** (사용자 11-13) — 견본 Fig. 2(박영숙 외 2011)의 다섯 + CRS.
# 코드에 박은 것은 **설정이 없을 때의 값**이다. 고치는 자리는 `Setting`
# (`tally_default_taxa`, 판을 안 내고 고친다)과 코어마다의 목록이다.
#
# 항목은 종명이거나 `cls:<분류>` 다 — CRS 는 종 하나가 아니라 **`chaetoceros`
# 분류 전체**다(사용자 11-13: "일단 c 클래스 전체로").
CLS_PREFIX = "cls:"
GRP_PREFIX = "grp:"
# **종 묶음** — 논문이 한 값으로 다루는 종들. 분자는 구성 종의 합, 분모는 종처럼
# 종명이 붙은 개체다(분류 항목과 다르다). 사용자 11-15: FCC complex =
# *F. curta* + *F. cylindrus* — 남극 해빙 지표로 함께 센다.
GROUPS = {
    "fcc": {"name": "FCC complex",
            "members": ("Fragilariopsis curta", "Fragilariopsis cylindrus")},
}
# **사람이 만드는 종 묶음** (361 · 사용자 2026-12-21) — 그래프 옆에서 종 몇 개를
# 골라 이름을 붙인다. 위의 `GROUPS` 는 코드에 박은 것이라 화면에서 못 지운다.
#
# **전역이다** — 지점마다 두지 않는다. 같은 묶음을 여러 코어에서 비교하는 것이
# 쓰임새라, 지점마다 따로 만들면 이름이 같고 구성이 다른 묶음이 생긴다.
# `Setting` 하나에 `{열쇠: {"name", "members"}}` 로 둔다 — 마이그레이션이 없다.
#
# **열쇠는 이름에서 만들지 않는다**(`u` + 무작위). 저장한 목록·주소가 `grp:<열쇠>`
# 를 들고 있어서, 지운 묶음의 열쇠를 새 묶음이 이어받으면 옛 그림 주소가 말없이
# 다른 묶음을 그린다.
GROUP_SETTING_KEY = "tally_groups"
GROUP_NAME_MAX = 60
GROUP_MEMBERS_MIN = 2
GROUP_MEMBERS_MAX = 30
DEFAULT_TAXA = ["Actinocyclus actinochilus", "Eucampia antarctica",
                "Fragilariopsis kerguelensis", "grp:fcc",
                "Rhizosolenia styliformis",
                "Thalassionema nitzschioides", "cls:chaetoceros"]
SETTING_KEY = "tally_default_taxa"


def default_taxa() -> list[str]:
    from .models import Setting
    row = Setting.objects.filter(key=SETTING_KEY).first()
    v = row.value if row else None
    if isinstance(v, list) and all(isinstance(x, str) for x in v):
        return list(v)
    return list(DEFAULT_TAXA)


def taxa_for(loc) -> list[str]:
    """그 코어에 사람이 정해 둔 목록, 없으면 전역 기본."""
    own = getattr(loc, "tally_taxa", None)
    return list(own) if own else default_taxa()


def user_groups() -> dict:
    """사람이 만든 묶음 — 깨진 값은 조용히 거르지 않고 **빼기만** 한다(화면이 죽으면 안 된다)."""
    from .models import Setting
    row = Setting.objects.filter(key=GROUP_SETTING_KEY).first()
    v = row.value if row else None
    out = {}
    if isinstance(v, dict):
        for k, g in v.items():
            if (k not in GROUPS and isinstance(g, dict)
                    and isinstance(g.get("name"), str)
                    and isinstance(g.get("members"), list)):
                ms = tuple(m for m in g["members"] if isinstance(m, str) and m)
                if ms:
                    out[k] = {"name": g["name"], "members": ms}
    return out


def groups() -> dict:
    """코드에 박은 묶음 + 사람이 만든 묶음. 차례도 그렇다."""
    out = {k: {**g, "builtin": True} for k, g in GROUPS.items()}
    for k, g in user_groups().items():
        out[k] = {**g, "builtin": False}
    return out


def create_group(name: str, members) -> tuple[bool, str, str]:
    """`(됐나, 말, 열쇠)`. **서버가 다시 검사한다** — 화면의 체크 상자를 믿지 않는다."""
    import secrets
    from .models import Setting
    name = " ".join((name or "").split())
    if not name:
        return False, "묶음 이름을 적어 주세요.", ""
    if len(name) > GROUP_NAME_MAX:
        return False, f"묶음 이름은 {GROUP_NAME_MAX}자까지입니다.", ""
    ms = list(dict.fromkeys(" ".join(m.split()) for m in (members or []) if m and m.strip()))
    if any(m.startswith((CLS_PREFIX, GRP_PREFIX)) for m in ms):
        return False, "묶음에는 종만 넣을 수 있습니다(분류 항목·다른 묶음은 안 됩니다).", ""
    if len(ms) < GROUP_MEMBERS_MIN:
        return False, f"종을 {GROUP_MEMBERS_MIN}개 이상 골라 주세요.", ""
    if len(ms) > GROUP_MEMBERS_MAX:
        return False, f"한 묶음에는 종을 {GROUP_MEMBERS_MAX}개까지 넣습니다.", ""
    allg = groups()
    if any(g["name"].casefold() == name.casefold() for g in allg.values()):
        return False, f"같은 이름의 묶음이 이미 있습니다: {name}", ""
    row, _ = Setting.objects.get_or_create(key=GROUP_SETTING_KEY, defaults={"value": {}})
    v = row.value if isinstance(row.value, dict) else {}
    key = "u" + secrets.token_hex(3)
    while key in v or key in GROUPS:
        key = "u" + secrets.token_hex(3)
    v[key] = {"name": name, "members": ms}
    row.value = v
    row.save(update_fields=["value", "updated_at"])
    return True, f"묶음 「{name}」 을 만들었습니다 — " + " + ".join(_abbr(m) for m in ms), key


def delete_group(key: str) -> tuple[bool, str]:
    from .models import Setting
    if key in GROUPS:
        return False, "기본 묶음은 지울 수 없습니다."
    row = Setting.objects.filter(key=GROUP_SETTING_KEY).first()
    v = row.value if row and isinstance(row.value, dict) else {}
    if key not in v:
        return False, "그 묶음이 없습니다 — 이미 지워졌을 수 있습니다."
    name = (v.pop(key) or {}).get("name", key)
    row.value = v
    row.save(update_fields=["value", "updated_at"])
    return True, f"묶음 「{name}」 을 지웠습니다."


def taxon_label(item: str) -> dict:
    """항목의 이름표. 분류 항목은 약칭(`ClassDef.short`)을 이름으로 쓴다 — CRS."""
    if item.startswith(CLS_PREFIX):
        key = item[len(CLS_PREFIX):]
        row = next((r for r in data._class_rows() if r["key"] == key), None)
        name = (row["short"] or row["label"]) if row else key
        full = row["label"] if row else key
        return {"item": item, "name": name, "note": f"{full} 분류 전체",
                "italic": False, "is_cls": True}
    if item.startswith(GRP_PREFIX):
        g = groups().get(item[len(GRP_PREFIX):])
        if g:
            note = " + ".join(_abbr(m) for m in g["members"])
            return {"item": item, "name": g["name"], "note": note,
                    "italic": False, "is_cls": False, "is_grp": True}
    return {"item": item, "name": item, "note": "", "italic": True,
            "is_cls": False}


def _abbr(name: str) -> str:
    genus, _, rest = name.partition(" ")
    return f"{genus[0]}. {rest}" if rest else name


def _members(item: str) -> tuple:
    """종 묶음이면 구성 종, 아니면 그 종 하나. 모르는 묶음은 빈 것 — 0 이 아니라
    `None` 이 나오게 부르는 쪽이 거른다."""
    if item.startswith(GRP_PREFIX):
        g = groups().get(item[len(GRP_PREFIX):])
        return tuple(g["members"]) if g else ()
    return (item,)


def taxon_values(cols: list[dict], item: str) -> list[float | None]:
    """열마다의 % — **분모가 없는 열은 `None`**(0 이 아니다 — 안 본 것이다).

    종은 그 열의 **종명이 붙은 개체**가 분모, 분류 항목(CRS)은 **세는 개체 전체**가
    분모다. 분류는 종명 없이도 세어지므로 종명 수로 나누면 100 을 넘는다.
    """
    out = []
    if item.startswith(CLS_PREFIX):
        key = item[len(CLS_PREFIX):]
        for c in cols:
            d = c["n_counted"]
            out.append(round(100.0 * c["per_cls"].get(key, 0) / d, 2) if d else None)
    else:
        ms = _members(item)
        for c in cols:
            d = c["n_identified"]
            n = sum(c["per_species"].get(m, 0) for m in ms)
            out.append(round(100.0 * n / d, 2) if d and ms else None)
    return out


def _nice_max(v: float) -> float:
    for m in (1, 2, 5, 10, 20, 30, 40, 50, 60, 80, 100):
        if v <= m:
            return m
    return math.ceil(v / 50) * 50


# 그래프에 기본으로 들어가는 요소 (358) — 종·코어 자료 말고 늘 그리던 것들.
# 사람이 넣고 뺀다. 차례가 화면의 고르기 차례다.
PLOT_ELEMENTS = (
    ("id", "동정률 패널"),
    ("tgt", "목표 달성 글자 (동정률 패널)"),
    ("pv", "시야당 개체 패널"),
    ("mc", "현미경 계수 패널"),
    ("note", "아래 각주"),
)
PLOT_ELEMENT_KEYS = tuple(k for k, _ in PLOT_ELEMENTS)


def plot(t: dict, taxa: list[str], series_keys: list[str] | None = None,
         show=None) -> dict:
    """현대식 산출 그래프 (견본 Fig. 2). **SVG 문자열을 서버가 만든다.**

    화면에 얹는 것과 내려받는 것이 같은 그림이어야 해서다 — 논문 그림으로 가져가
    다듬을 것이라 흰 바탕·검은 선이고 테마를 안 따른다.

    - 세로축: 시추코어는 깊이(cm, 위가 얕다). **노두는 시료 차례**를 같은 간격으로
      — cm 축에 얹으면 없는 간격을 지어낸다(지점 화면과 같은 규칙).
    - 패널마다 가로축이 따로다 — 한 종이 60% 면 나머지가 다 눌린다.
    - 맨 앞에 고른 **코어 자료**(P17), 맨 뒤에 **동정률**과 **시야당 세는 개체**.
    - `show` — 넣을 기본 요소(`PLOT_ELEMENT_KEYS`). `None` 이면 전부다 (358).
    """
    from html import escape
    cols = t["cols"]
    loc = t["loc"]
    outcrop = t["is_outcrop"]
    show = set(PLOT_ELEMENT_KEYS if show is None else show)

    # ── 세로축
    prof: list = []
    if outcrop:
        ys = list(range(len(cols)))
        lo, hi = -0.5, max(len(cols) - 0.5, 0.5)
        ticks = [(i, c["head"]) for i, c in enumerate(cols)]
        axis_name = "시료 차례"
    else:
        ys = [c["depth_cm"] for c in cols]
        prof = data.core_profiles(loc, series_keys or [])
        depths = [y for y in ys if y is not None]
        for p in prof:
            for seg in p["segments"]:
                depths += [pt["cm"] for pt in seg]
        if depths:
            dmin, dmax = min(depths), max(depths)
        else:
            dmin, dmax = 0, 10
        step = data._nice_step(max(dmax - dmin, 1))
        lo = math.floor(dmin / step) * step
        hi = math.ceil(dmax / step) * step
        if hi <= lo:
            hi = lo + step
        ticks = [(v, f"{v:g}") for v in range(int(lo), int(hi) + 1, step)]
        axis_name = "깊이 (cm)"

    panels = []
    for p in prof:
        panels.append({"title": p["label"], "sub": p["unit"], "italic": False,
                       "kind": "core", "segs": p["segments"],
                       "lo": p["lo"], "hi": p["hi"]})
    for item in taxa:
        lab = taxon_label(item)
        vals = taxon_values(cols, item)
        top = max([v for v in vals if v is not None] + [0])
        panels.append({"title": lab["name"], "italic": lab["italic"],
                       "sub": ("% (세는 개체)" if lab["is_cls"]
                               else "% (종 합)" if lab.get("is_grp") else "%"),
                       "kind": "pct", "vals": vals, "xmax": _nice_max(top)})
    idv = [c["id_pct"] for c in cols]
    goal = t.get("goal") or {}
    target = goal.get("n")
    hitname = "Eucampia" if goal.get("mode") == "E" else "완형"
    # 동정률 점마다 **완형 수 / 목표 · 달성률** 을 적는다 (260) — 동정률 60% 가 완형
    # 20개의 60% 인지 400개의 60% 인지 그림에서 갈려야 한다. 못 닿은 열은 「미달」
    # (P36). 목표는 열마다다 — 관찰을 더한 열은 관찰 수만큼 크다.
    with_tgt = bool(target) and "tgt" in show
    labels = ([(c.get("goal_hit"), c.get("goal_n"), c.get("target_pct"),
                c.get("reached")) for c in cols]
              if with_tgt else None)
    if "id" in show:
        panels.append({"title": "동정률", "italic": False,
                       "sub": f"% · {hitname}/목표" if with_tgt else "%", "kind": "pct",
                       "vals": idv, "xmax": 100, "labels": labels})
    pv = [(round(c["n_photo"] / c["detected_groups"], 2)
           if c.get("detected_groups") else None) for c in cols]
    if "pv" in show:
        panels.append({"title": "시야당 개체", "italic": False, "sub": "개/시야",
                       "kind": "pct", "vals": pv,
                       "xmax": _nice_max(max([v for v in pv if v is not None] + [0]))})
    # 현미경 계수 (P37) — **뷰어의 셈과 별개다.** 한 열도 안 적었으면 패널이 없다.
    # 1 g 당 값은 자릿수가 커서 가장 큰 값의 자릿수(×10ⁿ)로 나눠 그린다. 안 적은
    # 열은 None 이라 선이 끊긴다(0 이 아니다 — 0 은 세었더니 없었다는 뜻이다).
    with_mc = bool(t.get("mc_any")) and "mc" in show
    with_note = "note" in show
    gr = groups() if with_note else {}
    if with_mc:
        mcs = [c["mc"] for c in cols]
        top = max([m["vpg"] for m in mcs if m["vpg"] is not None] + [0])
        e = int(math.floor(math.log10(top))) if top > 0 else 0
        sc = 10 ** e
        panels.append({"title": "현미경 계수", "italic": False,
                       "sub": f"×10{microcount.sup(e)} valves/g", "kind": "mc",
                       "vals": [None if m["vpg"] is None else m["vpg"] / sc
                                for m in mcs],
                       "xmax": _nice_max(top / sc) if top > 0 else 1, "mc": mcs})

    # ── 그리기
    PW, GAP, LEFT, TOP, H, BOT = 96, 12, 64, 58, 440, 26
    W = LEFT + len(panels) * (PW + GAP) + 8
    BASE = TOP + H + (BOT if with_note else 8)
    # 현미경 계수 각주 한 줄을 더 적을 자리
    HH = BASE + (12 if with_mc and with_note else 0)
    W = max(W, 200)

    def Y(v):
        return TOP + (v - lo) / (hi - lo) * H

    # 글자를 적을 만큼 시료가 떨어져 있는가 — 촘촘한 코어(1 cm 간격)에서는 글자가
    # 겹쳐 아무것도 안 읽힌다. 그때는 점의 <title> 과 표에만 남는다.
    yp = sorted(Y(y) for y in ys if y is not None)
    roomy = all(b - a >= 22 for a, b in zip(yp, yp[1:]))

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HH}" '
         f'width="{W}" height="{HH}" font-family="Helvetica, Arial, sans-serif" '
         f'font-size="10">',
         f'<rect width="{W}" height="{HH}" fill="#fff"/>']
    # 세로축 눈금
    o.append(f'<text x="12" y="{TOP + H / 2}" transform="rotate(-90 12 {TOP + H / 2})" '
             f'text-anchor="middle" fill="#000">{escape(axis_name)}</text>')
    for v, txt in ticks:
        y = Y(v)
        o.append(f'<text x="{LEFT - 6}" y="{y + 3:.1f}" text-anchor="end" fill="#000">'
                 f'{escape(str(txt))}</text>')
    for i, pn in enumerate(panels):
        x0 = LEFT + i * (PW + GAP)
        o.append(f'<g class="panel" data-kind="{pn["kind"]}">')
        # 제목 — 두 줄로 나눠 좁은 칸에 넣는다
        words = pn["title"].split(" ", 1)
        style = ' font-style="italic"' if pn["italic"] else ""
        for j, w in enumerate(words):
            o.append(f'<text x="{x0 + PW / 2}" y="{12 + j * 12}" text-anchor="middle" '
                     f'font-weight="bold"{style} fill="#000">{escape(w)}</text>')
        o.append(f'<text x="{x0 + PW / 2}" y="{38}" text-anchor="middle" fill="#555">'
                 f'{escape(pn["sub"])}</text>')
        o.append(f'<rect x="{x0}" y="{TOP}" width="{PW}" height="{H}" fill="none" '
                 f'stroke="#000" stroke-width="0.8"/>')
        for v, _ in ticks:
            y = Y(v)
            o.append(f'<line x1="{x0}" x2="{x0 + 4}" y1="{y:.1f}" y2="{y:.1f}" stroke="#000" stroke-width="0.6"/>')
        if pn["kind"] == "core":
            # 범위는 유효숫자 셋 — 반입값 그대로 찍으면 `2.89738` 이 칸을 넘는다
            if pn["lo"] is not None:
                o.append(f'<text x="{x0 + 1}" y="{TOP - 6}" fill="#000">{pn["lo"]:.3g}</text>')
                o.append(f'<text x="{x0 + PW - 1}" y="{TOP - 6}" text-anchor="end" '
                         f'fill="#000">{pn["hi"]:.3g}</text>')
            for seg in pn["segs"]:
                pts = [(x0 + pt["x"] / 100 * PW, Y(pt["cm"])) for pt in seg
                       if lo <= pt["cm"] <= hi]
                if len(pts) > 1:
                    o.append('<polyline fill="none" stroke="#000" stroke-width="0.8" points="'
                             + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"/>')
                elif pts:
                    o.append(f'<circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="1.5"/>')
        else:
            xm = pn["xmax"]
            # 양 끝 눈금 글자는 칸 안쪽으로 붙인다 — 가운데 맞춤이면 옆 칸의 0 과 겹친다
            for tv, anchor, dx in ((0, "start", 1), (xm / 2, "middle", 0),
                                   (xm, "end", -1)):
                tx = x0 + tv / xm * PW
                o.append(f'<line x1="{tx:.1f}" x2="{tx:.1f}" y1="{TOP}" y2="{TOP - 3}" stroke="#000" stroke-width="0.6"/>')
                o.append(f'<text x="{tx + dx:.1f}" y="{TOP - 6}" text-anchor="{anchor}" '
                         f'fill="#000">{tv:g}</text>')
            # 분모가 없는 열(None)에서 선을 끊는다 — 이으면 안 본 자리를 본 것처럼 그린다
            run: list = []
            runs = []
            pts = []
            for y, v in zip(ys, pn["vals"]):
                if y is None or v is None:
                    if run:
                        runs.append(run)
                    run = []
                    continue
                pt = (x0 + min(v, xm) / xm * PW, Y(y), v)
                run.append(pt)
                pts.append(pt)
            if run:
                runs.append(run)
            is_mc = pn["kind"] == "mc"
            # 현미경 계수는 점선 — 뷰어의 셈과 다른 수라는 것이 그림에서 갈려야 한다
            dash = ' stroke-dasharray="3 2"' if is_mc else ""
            for r in runs:
                if len(r) > 1:
                    o.append(f'<polyline fill="none" stroke="#000" stroke-width="0.9"{dash} points="'
                             + " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in r) + '"/>')
            if is_mc:
                k = 0
                for y, v, m in zip(ys, pn["vals"], pn["mc"]):
                    if y is None or v is None:
                        continue
                    x, yy, _ = pts[k]
                    k += 1
                    if m["err_pct"] is not None:
                        # 포아송 ±1/√A — 칸 밖으로 나가는 쪽은 칸 끝에서 자른다
                        x1 = x0 + max(v * (1 - m["err_pct"] / 100), 0) / xm * PW
                        x2 = x0 + min(v * (1 + m["err_pct"] / 100), xm) / xm * PW
                        o.append(f'<line class="err" x1="{x1:.1f}" x2="{x2:.1f}" y1="{yy:.1f}" '
                                 f'y2="{yy:.1f}" stroke="#000" stroke-width="0.6"/>')
                    tip = (f"{microcount.fmt_vpg(m['vpg'])} valves/g · 완형 각 "
                           f"{m['valves']} / 시야 {m['fields']}"
                           + (f" · ±{m['err_pct']:g}%" if m["err_pct"] is not None else "")
                           + (" · 적음" if m["low"] else "")
                           + (f" · 일부(관찰 {m['n_entered']}/{m['n_obs']})"
                              if m["n_entered"] < m["n_obs"] else ""))
                    o.append(f'<circle class="mcpt" cx="{x:.1f}" cy="{yy:.1f}" r="2.6" '
                             f'fill="#fff" stroke="#000" stroke-width="0.8">'
                             f'<title>{escape(tip)}</title></circle>')
                o.append("</g>")
                continue
            labs = pn.get("labels")
            k = 0
            for y, v, lab in zip(ys, pn["vals"], labs or [None] * len(ys)):
                if y is None or v is None:
                    continue
                x, yy, _ = pts[k]
                k += 1
                tip = f"{v:g}"
                if lab:
                    tip += (f" · {hitname} {lab[0]}/{lab[1]} · 목표 달성 {lab[2]:g}%"
                            + ("" if lab[3] else " · 미달"))
                o.append(f'<path class="pt" d="M{x:.1f} {yy - 3:.1f}L{x + 3:.1f} {yy:.1f}'
                         f'L{x:.1f} {yy + 3:.1f}L{x - 3:.1f} {yy:.1f}Z" fill="#fff" '
                         f'stroke="#000" stroke-width="0.8"><title>{escape(tip)}</title></path>')
            # 달성률 글자는 **점의 반대쪽 절반**에 — 점·선과 안 겹친다
            if labs and roomy:
                for y, v, lab in zip(ys, pn["vals"], labs):
                    if y is None or lab is None:
                        continue
                    yy = Y(y)
                    right = v is None or v < xm / 2
                    tx, anchor = (x0 + PW - 3, "end") if right else (x0 + 3, "start")
                    o.append(f'<text class="tgt" x="{tx}" y="{yy - 1:.1f}" text-anchor="{anchor}" '
                             f'font-size="8" fill="#000">{lab[0]}/{lab[1]}</text>')
                    o.append(f'<text class="tgt" x="{tx}" y="{yy + 8:.1f}" text-anchor="{anchor}" '
                             f'font-size="8" fill="#555">{lab[2]:g}%'
                             + ("" if lab[3] else " 미달") + '</text>')
        o.append("</g>")
    if with_note:
        n_man = sum(c["n_manual"] for c in cols)
        o.append(f'<text x="{LEFT}" y="{BASE - 8}" fill="#555">{escape(loc.code)} · '
                 f'% 의 분모: 종 = 종명이 붙은 개체 · 분류 항목 = 세는 개체 · 파편은 세지 않는다 · '
                 f'검토를 마친 시야만'
                 + (f' · 목표 {escape(goal.get("label", ""))} — g0 부터 검토를 마친 시야를 따라가'
                    f' {hitname} 수가 목표에 닿는 시야까지 센다(뒤는 보충 시야)' if target
                    else ' · 목표 없음 — 검토를 마친 시야 전부')
                 + (f' · 사진 없이 직접 입력한 {n_man}개 포함' if n_man else "")
                 + "".join(f' · {escape(taxon_label(x)["name"])} = {escape(taxon_label(x)["note"])}'
                           for x in taxa if x.startswith(GRP_PREFIX) and x[len(GRP_PREFIX):] in gr)
                 + '</text>')
    if with_mc and with_note:
        k = microcount.constants()
        o.append(f'<text x="{LEFT}" y="{BASE + 4}" fill="#555">현미경 계수 = 사람이 '
                 f'현미경에서 센 완형 각 수(빈 시야 포함 · 파편 제외 · 뷰어의 셈과 별개) → '
                 f'1 g 당 · 점선 · 막대는 ±1/√각 수 · 비커 안지름 {k["beaker_mm"]:g} mm'
                 + (" (임시값)" if k["beaker_provisional"] else "")
                 + f' · 시야 {k["fov_mm2"]} mm²</text>')
    o.append("</svg>")
    return {"svg": "".join(o), "panels": len(panels),
            "n_points": sum(1 for pn in panels if pn["kind"] == "pct"
                            for v, y in zip(pn["vals"], ys)
                            if v is not None and y is not None)}


def taxa_options(t: dict, loc) -> list[dict]:
    """고를 수 있는 항목 — **전역 기본 · 이 코어에 저장한 것 · 표에 나온 종 · 분류 항목**.

    차례: 전역 기본 목록의 차례 → 저장한 것 → 나머지 종(속 알파벳순) → 분류 항목.
    분류 항목은 **세는 분류 중 분류학으로 알아본 것**(`is_taxon`)만 — 원형·봉상은
    형태라 산출 그래프의 줄이 아니다.
    """
    seen: dict[str, dict] = {}

    def add(item, src):
        if item and item not in seen:
            seen[item] = {**taxon_label(item), "src": src,
                          "total": None}

    for x in default_taxa():
        add(x, "default")
    for x in (getattr(loc, "tally_taxa", None) or []):
        add(x, "saved")
    for r in t["rows"]:
        add(r["name"], "table")
    for k in groups():
        add(GRP_PREFIX + k, "group")
    for r in data._class_rows():
        if r["counted"] and r.get("is_taxon"):
            add(CLS_PREFIX + r["key"], "class")
    tot = t.get("total") or {}
    for item, o in seen.items():
        if item.startswith(CLS_PREFIX):
            o["total"] = (tot.get("per_cls") or {}).get(item[len(CLS_PREFIX):], 0)
        else:
            ps = tot.get("per_species") or {}
            o["total"] = sum(ps.get(m, 0) for m in _members(item))
    return list(seen.values())


# ─────────────────────────────────────────── 슬라이드 산출표 (261)

def slide_table(slide, goal_key: str = "site", sort: str = "n") -> dict:
    """슬라이드 하나의 **산출표 화면** (261 · 사용자 11-15: "지금 건 그대로 두고
    화면을 따로 하나"). 슬라이드 화면 분류 상자의 `종` 쪽(258)과 **같은 셈**이다 —
    `column()` 하나를 두 화면이 쓴다. 다른 것은 펼친 정도다:

    - 요약 — 검토 완료 시야 · 완형(세는 개체) · 해상도 목표 · 동정률 · 파편
    - 종 표 — 개수 · 종명 붙은 개체 중 % · 세는 개체 중 % · 붙은 분류
    - 분류 표 — 분류마다 개체 · **그 분류 안의 동정률** · 세는가

    `sort` — `n`(많은 순, 기본) · `name`(속 알파벳순 — 옛 산출표의 차례, 윗줄과 같은
    속은 줄인다).

    **셈은 산출 범위로 끊은 것이다** (P36) — `goal_key` 는 `parse_goal` 의 열쇠.
    """
    summary = data._slide_summary(slide)
    goal = goal_for(goal_key, slide.locality)
    entries = manualcount.for_slides([slide]).get(slide.id, ())
    col = add_manual(cut_column(data.scope_rows([slide])[slide.id], goal), entries,
                     goal, manual_only=not slide.image_dir)
    n_id, n_cnt = col["n_identified"], col["n_counted"]
    rows_by = {r["key"]: r for r in data._class_rows()}

    sp_rows = []
    for name in {**col["per_species"], **col["per_partial"]}:
        n = col["per_species"].get(name, 0)
        part = col["per_partial"].get(name, 0)
        by_cls = col["species_cls"].get(name, {})
        cls_keys = sorted(by_cls, key=lambda k: (-by_cls[k], k))
        sp_rows.append({
            "name": name, "n": n + part, "ratio_n": n, "part": part,
            "photo": n - col["per_manual"].get(name, 0),
            "share_id": round(100.0 * n / n_id, 1) if n_id else None,
            "share_cnt": round(100.0 * n / n_cnt, 1) if n_cnt else None,
            "cls": [{"key": k, "short": ("직접 입력" if k == MANUAL_CLS
                               else (rows_by.get(k) or {}).get("short", k)),
                     "color": (rows_by.get(k) or {}).get("color") or "",
                     "n": by_cls[k]} for k in cls_keys],
        })
        if name == data.EUCAMPIA_SPECIES:
            sp_rows[-1]["varieties"] = [
                {**v, "share_id": round(100.0 * v["n"] / n_id, 1) if n_id else None,
                 "share_cnt": round(100.0 * v["n"] / n_cnt, 1) if n_cnt else None}
                for v in variety_split(col)]
    if sort == "name":
        sp_rows.sort(key=lambda r: _name_key(r["name"]))
        prev = ""
        for r in sp_rows:
            r["short"] = _short(r["name"], prev)
            prev = r["name"]
    else:
        sp_rows.sort(key=lambda r: (-r["n"], _name_key(r["name"])))
        for r in sp_rows:
            r["short"] = r["name"]
    top = max((r["n"] for r in sp_rows), default=0)
    for r in sp_rows:
        r["bar"] = round(100 * r["n"] / top) if top else 0

    # 분류마다 — 세는 분류 먼저(정렬 차례), 파편은 뒤에 따로
    id_by_cls: Counter = Counter()
    for name, by_cls in col["species_cls"].items():
        id_by_cls.update(by_cls)
    cls_rows = []
    for r in data._class_rows():
        n = col["per_cls"].get(r["key"], 0)
        if not n:
            continue
        counted = bool(r["counted"])
        cls_rows.append({
            "key": r["key"], "label": r["label"], "short": r["short"],
            "color": r["color"] or "", "n": n, "counted": counted,
            "n_id": id_by_cls.get(r["key"], 0) if counted else None,
            "id_pct": (round(100.0 * id_by_cls.get(r["key"], 0) / n, 1)
                       if counted else None),
            "share_cnt": round(100.0 * n / n_cnt, 1) if counted and n_cnt else None,
        })
    # 분류를 모르는 직접 입력 — 이 줄이 없으면 분류를 더한 수가 완형과 안 맞는다
    n = col["per_cls"].get(MANUAL_CLS, 0)
    man_row = {"key": MANUAL_CLS, "label": "직접 입력 (분류 없음)", "short": "직접 입력",
               "color": "", "n": n, "counted": True, "n_id": None, "id_pct": None,
               "share_cnt": round(100.0 * n / n_cnt, 1) if n_cnt else None}
    cls_rows.sort(key=lambda c: (not c["counted"],
                                 rows_by[c["key"]]["sort_order"], c["key"]))
    if n:
        cls_rows.insert(sum(c["counted"] for c in cls_rows), man_row)
    return {
        "entries": entries,
        "col": col, "target": goal["key"], "goal": goal, "loc": slide.locality,
        "target_pct": col["target_pct"],
        "target_bar": (min(100, round(col["target_pct"]))
                       if col["target_pct"] is not None else 0),
        "n_groups": summary["n_groups"],
        "reviewed_groups": summary["reviewed_groups"],
        "sp_rows": sp_rows, "cls_rows": cls_rows, "sort": sort,
    }


def slide_csv(st: dict) -> str:
    """슬라이드 산출표 CSV — 종 표 + 요약 줄. 속명을 줄이지 않는다."""
    import csv
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["species", "n", "% of identified", "% of counted", "classes"])
    for r in st["sp_rows"]:
        w.writerow([r["name"], r["n"],
                    r["share_id"] if r["share_id"] is not None else "",
                    r["share_cnt"] if r["share_cnt"] is not None else "",
                    " ".join(f'{c["key"]}:{c["n"]}' for c in r["cls"])])
    c = st["col"]
    w.writerow([])
    for r in st["sp_rows"]:
        for v in r.get("varieties") or ():
            w.writerow([f"({r['name']} {VARIETY_CSV.get(v['key'], v['label'])})",
                        v["n"], v["share_id"] if v["share_id"] is not None else "",
                        v["share_cnt"] if v["share_cnt"] is not None else "", ""])
    for k, v in (("identified", c["n_identified"]),
                 ("counted (non-fragment)", c["n_counted"]),
                 ("unnamed", c["n_unnamed"]),
                 ("identified %", c["id_pct"] if c["id_pct"] is not None else ""),
                 ("fragments", c["n_frag"]),
                 ("fragment % of detected",
                  c["frag_pct"] if c["frag_pct"] is not None else ""),
                 ("goal", st["goal"]["label"]),
                 ("goal attainment %", st["target_pct"] if st["target_pct"] is not None else ""),
                 ("goal reached", "" if c["reached"] is None
                  else ("yes" if c["reached"] else "no")),
                 ("viewpoints counted", c["n_scope"]),
                 ("supplementary viewpoints", c["n_supp"]),
                 ("Eucampia whole", c["e_n"]),
                 ("Eucampia fragments", c["e_frag"]),
                 ("manual entry: all taxa counted, in %", c["n_manual"]),
                 ("manual entry: selected taxa only, not in %", c["n_partial"]),
                 ("manual entry: counted toward goal", c["n_manual_goal"]),
                 ("reviewed viewpoints", st["reviewed_groups"]),
                 ("viewpoints", st["n_groups"])):
        w.writerow([f"({k})", v])
    return buf.getvalue()
