"""사진 없이 사람이 적는 계수 — 읽고 쓰는 문 하나 (378).

저장하는 모양과 이유는 `models.ManualCount` 머리말, 산출표에 더하는 규칙은
`tally.add_manual` 에 있다. 여기는 폼을 읽어 저장하는 쪽이다.
"""
import re
from datetime import date

from django.db import transaction

from .models import (DiatomObject, ManualCount, ManualCountRow, Sample, Slide,
                     TaxonName)

N_MAX = 100_000              # 오타(80000000)를 그대로 받지 않는다
SPECIES_MAX = 120
OBS_LABEL = "직접 입력"
_ABBR = re.compile(r"^([A-Z])\.\s*(\S.*)$")


def genus(species: str) -> str:
    return (species or "").split(" ")[0].lower()


def for_slides(slides) -> dict[int, list]:
    """관찰 번호 → 적은 것들. 질의는 관찰 수와 무관하게 둘이다."""
    out: dict[int, list] = {}
    for e in (ManualCount.objects.filter(slide__in=[s.id for s in slides])
              .prefetch_related("rows").order_by("id")):
        out.setdefault(e.slide_id, []).append(e)
    return out


def used_names() -> list[str]:
    """우리 자료에 이미 적힌 종명 — 카탈로그와 직접 입력."""
    a = DiatomObject.objects.exclude(species="").values_list("species", flat=True)
    b = ManualCountRow.objects.values_list("species", flat=True)
    return sorted({*a.distinct(), *b.distinct()})


def registry_names() -> list[str]:
    return list(TaxonName.objects.filter(infra="").values_list("binomial", flat=True))


def resolve_name(raw: str, used, registry) -> tuple[str, str]:
    """적은 종명 → `(저장할 이름, 오류)`.

    산출표는 글자 그대로 묶으므로 `F. curta` 를 그대로 두면 *Fragilariopsis curta*
    와 줄이 갈린다. 약자는 **하나로 정해질 때만** 편다 — 이미 쓴 이름을 먼저 보고,
    없으면 학명 판정표를 본다. 둘 이상이면 고르게 한다.
    """
    name = " ".join((raw or "").split())
    if len(name) > SPECIES_MAX:
        return "", f"종명이 너무 깁니다: {name[:40]}…"
    m = _ABBR.match(name)
    if m:
        for pool in (used, registry):
            hits = sorted({x for x in pool if x[:1] == m[1]
                           and x.partition(" ")[2].lower() == m[2].lower()})
            if len(hits) == 1:
                return hits[0], ""
            if hits:
                return "", f"「{name}」 이 여럿입니다 — {' · '.join(hits[:6])} 중에서 속명까지 적으세요."
        return "", f"「{name}」 의 속명을 알 수 없습니다 — 속명까지 적으세요."
    # 대소문자만 다르면 이미 쓴 꼴로 맞춘다
    low = name.lower()
    for pool in (used, registry):
        for x in pool:
            if x.lower() == low:
                return x, ""
    return name, ""


def _int(raw, what, errors, blank=None):
    raw = (raw or "").strip()
    if not raw:
        return blank
    try:
        v = int(raw)
    except ValueError:
        v = -1
    if not 0 <= v <= N_MAX:
        errors.append(f"{what} 은(는) 0~{N_MAX} 의 정수여야 합니다 — 「{raw}」")
        return blank
    return v


def parse(p) -> tuple[dict, list[str], list[str]]:
    """폼 → `(값, 오류, 살펴볼 이름)`. **고르지 않은 것을 짐작하지 않는다** —
    비율·목표에 넣는지는 수를 바꾸는 선택이라 기본값이 없다."""
    errors: list[str] = []
    used, registry = used_names(), registry_names()
    known = set(used) | set(registry)
    rows: dict[str, int] = {}
    unknown = []
    for raw_sp, raw_n in zip(p.getlist("sp"), p.getlist("n")):
        if not raw_sp.strip() and not raw_n.strip():
            continue
        if not raw_sp.strip():
            errors.append(f"종명 없이 수({raw_n.strip()})만 적은 줄이 있습니다 — "
                          "종명을 모르면 「종명 없는 완형」 칸에 적으세요.")
            continue
        if not raw_n.strip():
            errors.append(f"「{raw_sp.strip()}」 의 개체 수가 비어 있습니다.")
            continue
        name, err = resolve_name(raw_sp, used, registry)
        n = _int(raw_n, f"「{raw_sp.strip()}」 의 개체 수", errors)
        if err:
            errors.append(err)
        if err or n is None:
            continue
        if name in rows:
            errors.append(f"「{name}」 이 두 줄입니다 — 한 줄로 더해 적으세요.")
            continue
        rows[name] = n
        if name not in known:
            unknown.append(name)
    v = {"rows": rows,
         "n_views": _int(p.get("n_views"), "시야 수", errors),
         "n_unnamed": _int(p.get("n_unnamed"), "종명 없는 완형", errors, 0),
         "counted_by": (p.get("counted_by") or "").strip()[:60],
         "note": (p.get("note") or "").strip()}
    for key, ask in (("complete", "센 범위(전부 / 일부 종만)를 고르세요."),
                     ("in_goal", "산출 목표에 넣을지 고르세요.")):
        if p.get(key) not in ("0", "1"):
            errors.append(ask)
        v[key] = p.get(key) == "1"
    d = (p.get("counted_on") or "").strip()
    try:
        v["counted_on"] = date.fromisoformat(d) if d else None
    except ValueError:
        errors.append(f"날짜를 읽지 못했습니다 — 「{d}」")
    if not errors and not sum(rows.values()) and not v["n_unnamed"]:
        errors.append("적은 개체가 없습니다.")
    return v, errors, unknown


def _new_slide(sample) -> Slide:
    """사진 없는 관찰. **`image_dir` 가 비어 있는 것이 그 표지다** — 폴러가 아는
    폴더와 안 겹치고, `state="done"` 이라 파이프라인이 안 집는다."""
    from .observations import _unique_slug
    loc = sample.locality
    sib = sample.slides.exclude(image_dir="").order_by("obs_no", "id").first()
    name = sib.base_name if sib else f"{loc.site.code}-{loc.code} {sample.code}"
    # 슬러그 규칙은 `group_focus_series.slide_slug` 와 같다 — 허용 문자가 아닌 것이
    # 남으면 목록이 링크를 못 만들어 통째로 500 이 된다(057)
    part = re.sub(r"_+", "_", re.sub(r"[^a-z0-9_-]+", "_", name.lower())).strip("_")
    return Slide.objects.create(
        name=name[:200], slug=_unique_slug(f"manual_{part}"[:110]),
        image_dir="", sample=sample, obs_label=OBS_LABEL, state="done",
        state_note="사진 없이 직접 입력한 관찰")


@transaction.atomic
def save(loc, v: dict, target: str = "", entry=None) -> ManualCount:
    """새로 적거나(`target`) 고친다(`entry`). `target` 은 `new:<시료>` ·
    `slide:<슬러그>`. **이 지점의 것이 아니면 `ValueError`**."""
    if entry is None:
        kind, _, key = target.partition(":")
        if kind == "new" and key.isdigit():
            sm = Sample.objects.filter(pk=int(key), locality=loc).first()
            slide = _new_slide(sm) if sm else None
        elif kind == "slide":
            slide = Slide.objects.live().filter(slug=key, sample__locality=loc).first()
        else:
            slide = None
        if slide is None:
            raise ValueError("넣을 층준과 관찰을 고르세요.")
        entry = ManualCount(slide=slide)
    for k in ("n_views", "n_unnamed", "complete", "in_goal", "counted_by",
              "counted_on", "note"):
        setattr(entry, k, v[k])
    entry.save()
    entry.rows.all().delete()
    ManualCountRow.objects.bulk_create(
        [ManualCountRow(entry=entry, species=s, n=n) for s, n in v["rows"].items()])
    return entry


@transaction.atomic
def delete(entry) -> bool:
    """한 건을 지운다. 이것 때문에 생긴 빈 관찰이면 그 관찰도 지우고 `True`.
    사람이 다른 것(설명·현미경 계수)을 적어 뒀으면 관찰은 남긴다."""
    sl = entry.slide
    entry.delete()
    if (sl.image_dir or sl.manual_counts.exists() or sl.viewpoints.exists()
            or sl.frames.exists() or sl.absorbed.exists() or sl.description
            or sl.mc_note or sl.mc_valves is not None):
        return False
    sl.delete()
    return True
