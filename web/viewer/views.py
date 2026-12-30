import hashlib
import json
import math
import os
import re
import time
from collections import Counter, defaultdict
from datetime import date
from urllib.parse import urlencode

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.http import (FileResponse, Http404, HttpResponse,
                         HttpResponseBadRequest, JsonResponse)
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import (antarctica, atlas as atlas_mod, biodatum as bd_mod, data, korea,
               ross, manage_data, offline, outcrop, regroup, thresholds as th)
from . import observations as obs
from . import manualcount, microcount
from . import taxa
from .models import (Candidate, Detection, DiatomObject, ManualCount,
                     Frame, Image as ImageModel,
                     Locality,
                     ObjectReview, Run, RunBatch,
                     Sample, Site,
                     Slide, ThresholdSet, Viewpoint, ViewpointReview)

import sys
from pathlib import Path
# **뷰어가 저장소의 스크립트 둘을 함께 쓴다** (100 에서 자리를 옮겼다).
#
# - `pipeline/judge.py` — 판정 규칙. 뷰어와 파이프라인이 **같은 것**을 봐야
#   한다: 규칙이 둘이면 화면과 검출이 다른 말을 한다
# - `ops/db_sentinel.py` — 무결성 깃발. `/healthz` 가 그것을 읽는다
#
# 저장소 뿌리는 `web/viewer` 의 두 단계 위다. **컨테이너 안에서도 같다** —
# 이미지가 저장소를 통째로 `/app` 에 담으므로 `/app/pipeline`·`/app/ops` 다.
_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_ROOT / "pipeline"))
sys.path.insert(0, str(_ROOT / "ops"))
import judge  # noqa: E402
import db_sentinel  # noqa: E402

# 파일명으로 그대로 쓰이므로 경로 성분이 될 수 있는 문자를 막는다.
SAFE_STEM = re.compile(r"^[A-Za-z0-9._-]+$")

# 메모 길이 상한. 사람이 손으로 적는 것이라 넉넉하면 충분하다.
NOTE_MAX = 500


def _note(v) -> str:
    """시야 코멘트를 정리한다. **문이 둘이라 여기 한 벌만 둔다** (180 B2).

    `{"only": "note"}` 와 옛 탭의 판 payload 가 같은 값을 보내는데, 규칙이
    갈라지면 어느 문으로 들어왔느냐에 따라 저장되는 글이 달라진다.
    """
    if not isinstance(v, str):
        return ""
    # 줄바꿈은 남기고 앞뒤 공백만 정리한다. 빈 메모는 저장하지 않는다.
    return v.replace("\r\n", "\n").strip()[:NOTE_MAX]

# 문턱 조정 화면에 보여줄 순서와 이름. 판정에서 먼저 걸리는 것을 위에 둔다.
THRESHOLD_FIELDS = [
    ("texture_min", "텍스처", "1차 관문 — 규조각인가", 0, 8000, 50),
    ("round_texture_min", "원형 areolae", "원형에만 걸리는 하한", 0, 8000, 50),
    ("min_um", "크기 하한", "타원 장축 µm", 0, 60, 0.5),
    ("max_um", "크기 상한", "타원 장축 µm", 20, 400, 5),
    ("round_max_elong", "원형 신장비", "이 값 미만이면 원형으로 본다", 1, 3, 0.05),
    ("round_min_iou", "원형 타원 IoU", "", 0, 1, 0.01),
    ("round_min_solidity", "원형 볼록성", "", 0, 1, 0.01),
    ("rod_min_elong", "봉상 신장비 하한", "", 1, 10, 0.1),
    ("rod_max_elong", "봉상 신장비 상한", "", 2, 40, 0.5),
    ("rod_min_iou", "봉상 타원 IoU", "우상목은 피침형이라 구조적으로 낮다", 0, 1, 0.01),
    ("rod_min_solidity", "봉상 볼록성", "", 0, 1, 0.01),
]


def _with_hidden(request) -> bool:
    """숨긴 슬라이드를 보이는가. `?hidden=1`.

    **화면이 아니라 서버가 거른다** — 권역 갈래와 같은 이유다(`index.html` 머리말).
    표·카드·지도가 같은 목록을 봐야 하고, 코어 묶음의 "N장" 도 그것으로 센다.
    화면에서 줄만 감추면 셋이 서로 다른 것을 보게 된다.

    **합계는 이 값을 안 본다** — `datasets_total()` 머리말.
    """
    return request.GET.get("hidden") == "1"


# 인자 없이 여는 첫 화면 (사용자 2026-10-30): 남극 · 지도 · 남극 전체 ·
# RS14-GC04. 코어 열쇠는 지도 나무의 `data-core`(`<지역>-<지점>`)다.
FIRST_AREA = "ant"
FIRST_CORE = "RS14-GC04"


def _no_head(items: list, field: str) -> list:
    """해역 겹이 없을 때(`data.by_sea` 가 None) 머리 없는 묶음 하나로 감싼다 —
    템플릿이 겹이 있든 없든 같은 고리 하나로 돈다."""
    return [{"key": None, "no_head": True, field: items}]


def index(request):
    # 권역(한국·남극)은 `?area=` 로 고른다. 고르는 일을 data.area_tabs() 에 맡겨
    # 없는 값이 들어와도 빈 화면이 되지 않게 한다.
    #
    # **주소에 아무것도 없으면 첫 화면이다** — 늘 남극 · 지도 · 남극 전체 ·
    # RS14-GC04 로 연다. 기억해 둔 보기 방식·지도 범위·고른 코어보다 앞선다
    # (사용자 결정 2026-10-30). 권역 탭·숨김 토글은 주소에 `area` 를 싣고
    # 가므로 화면 안에서 고른 것은 그대로 돈다 — "전체" 는 `?area=all` 로 간다.
    # 보기 방식·범위·코어는 화면이 정하므로 `first` 표시만 내려보낸다.
    first = not request.GET
    area = data.area_tabs(FIRST_AREA if first else request.GET.get("area"))
    with_hidden = _with_hidden(request)
    rows = data.datasets(area["selected"])
    shown = [r for r in rows if with_hidden or not r["hidden"]]
    # **"전체" 에는 지도가 없다.** 투영이 권역마다 다르므로(남극 EPSG:3031 ·
    # 한국 EPSG:5179) 섞인 것을 한 지도에 올릴 수가 없다. 억지로 하나를 고르면
    # 다른 권역의 시료가 조용히 빠지거나 엉뚱한 자리에 찍힌다.
    show_map = not area["is_all"]
    groups = data.datasets_by_locality(rows, with_hidden)
    sites = data.datasets_by_site(groups)
    return render(request, "viewer/index.html", {
        # **보이는 것만.** 합계 줄의 "N장" 이 이것으로 센다 — 화면에 없는 장을
        # 세면 줄을 세어 봐도 안 맞는다.
        "datasets": shown,
        # 표·카드 둘 다 코어로 묶어 낸다. 코어가 분석의 단위이고(깊이에 따른
        # 변화가 목적이다) 슬라이드가 늘수록 평평한 목록은 못 읽는다.
        # 지도 오른쪽 칸은 지점 묶음을 그대로 쓴다(코어를 골라 그 상자를 낸다).
        "groups": groups,
        # 표·카드는 그 위에 해역 → 지역 머리를 둔다 — 지도 옆 나무와 같은 겹이다.
        # 해역이 하나도 없는 권역(한국)은 해역 머리 없이 지역부터다.
        "seas": data.datasets_by_sea(sites) or _no_head(sites, "sites"),
        "first": first,
        "first_core": FIRST_CORE,
        "area": area,
        "show_map": show_map,
        # **합계만은 숨긴 것까지 센다** — 토글이 숫자를 흔들면 안 된다.
        # 어긋남은 `n_hidden_in` 으로 화면이 적는다.
        "totals": data.datasets_total(rows),
        "with_hidden": with_hidden,
        # **켜 놓았을 때도 실제 숨김 수를 센다** (`len(rows) - len(shown)` 이
        # 아니다 — 그러면 켠 순간 0 이 되어 몇 장이 숨겨진 것인지 사라진다).
        "n_hidden": sum(1 for r in rows if r["hidden"]),
        # 표의 분류 열. 줄이 아니라 여기서 정한다 — 슬라이드마다 0인 분류를
        # 빼면 열 수가 달라져 세로로 안 맞는다.
        # 묶음 열이 끼어 있다 (224) — "검출" 칸의 합은 여전히 분류만 더한다
        "count_classes": data.with_groups(data.counted_classes()),
        # **표의 "검출" 칸이 어느 묶음의 것인가** (088). 이 목록의 숫자는 전부
        # 검토 대상 묶음에서 나온다(`_kept_masks`·`datasets` 가 `reviewing()` 을
        # 지난다) — 묶음을 갈면 통째로 달라지므로 화면이 그것을 말해야 한다.
        # `dataset_detail`·`group_detail` 은 이미 같은 값을 담고 있다.
        "review_batch": data.review_batch_label(),
        # 지도는 세 번째 보기 방식이다. 해안선이 10~27 KB 뿐이라 늘 함께 보낸다 —
        # 따로 요청하게 만들면 전환이 즉시 되지 않는다.
        "antmap": (_map_ctx(area["selected"],
                            data.map_points(area["selected"], with_hidden))
                   if show_map else None),
    })


def _map_ctx(area: str, pts: list) -> dict:
    """권역에 맞는 지도 상수. 이름이 `antmap` 인 것은 남극만 있던 때의 흔적이다.

    **투영이 다르면 좌표 단위도 다르다** — 남극은 km, 한국은 m 다. 마커 그림은
    남극 기준(반지름 70)으로 그려져 있어서, 한국 지도에서는 같은 눈에 보이는
    크기가 되도록 `mark` 배율로 키운다. 이 값을 잘못 주면 마커가 안 보이거나
    지도를 덮는다.
    """
    common = {"points": pts, "any_approx": any(not q["exact"] for q in pts),
              # 나무는 표와 같은 겹(해역 → 지역 → 지점)이다 — `data.by_sea`
              "seas": data.by_sea(pts) or _no_head(pts, "sites")}
    if area == "kr":
        x, y, w, h = korea.VIEWBOX
        return {
            **common, "kind": "kr",
            "land": korea.LAND,
            "viewbox": f"{x} {y} {w} {h}",
            "vb": korea.VIEWBOX,
            "sea_labels": korea.SEA_LABELS,
            # 눈금은 한 축만 자료로 갖고 있다. 나머지는 여기서 viewBox 안쪽으로
            # 붙인다 — 위경도로 자리를 잡으면 지도 밖으로 잘려 나간다.
            "lat_ticks": [(lab, x + round(w * 0.035), ty)
                          for lab, ty in korea.LAT_TICKS],
            "lon_ticks": [(lab, tx, y + h - round(h * 0.025))
                          for lab, tx in korea.LON_TICKS],
            # 남극 지도의 viewBox 폭이 7600(km)이다. 그 비로 마커를 키운다.
            "mark": round(w / 7600, 1),
            "scale_bar": korea.SCALE_BAR_M,
            "scale_mid": korea.SCALE_BAR_M // 2,
            "scale_label": korea.SCALE_BAR_LABEL,
            "scale_x": x + round(w * 0.06),
            "scale_y": y + h - round(h * 0.06),
        }
    # 로스해 확대 상태에서 오른쪽 나무가 틀 안의 것만 내도록(203) 지점·지역에
    # 틀 밖 표시를 적는다. 판정은 `ross.in_frame` 하나다 — 확대 지도가 마커를
    # 거르는 그 규칙이라, 마커가 있는 지점은 나무에도 있고 없는 것은 없다.
    for q in pts:
        for c in q["cores"]:
            c["ross_out"] = not ross.in_frame(c["x"], c["y"])
        q["ross_out"] = all(c["ross_out"] for c in q["cores"]) if q["cores"] else True
    for g in common["seas"]:
        g["ross_out"] = all(q["ross_out"] for q in g["sites"])
    return {
        **common, "kind": "ant",
        "land": antarctica.LAND,
        "boundary": antarctica.BOUNDARY_KM,
        "lat_circles": antarctica.LAT_CIRCLES,
        "boundary_label": antarctica.BOUNDARY_LABEL,
        "lon_labels": antarctica.LON_LABELS,
        "lon_spokes": antarctica.LON_SPOKES,
        "sea_labels": antarctica.SEA_LABELS,
        # 로스해 확대 틀. 전체 지도와 함께 늘 보낸다(30 KB) — 화면에서 즉시
        # 갈아탄다. 전체 지도가 이 틀의 사각형을 그려 어디를 확대하는지 보인다.
        "ross": ross.context(pts),
    }


def system_settings_ops(request):
    """관리 · 운영 — 검토할 묶음과 조리법 (083).

    **자료 화면과 갈라 둔다.** 묻는 것이 다르다: 저쪽은 "이 관찰이 어느 지점의
    것인가"(새 슬라이드가 들어올 때), 이쪽은 "지금 무엇을 보고 있고 새 자료를
    어떻게 채우는가"(회차를 돌릴 때). 한 화면에 있으면 자주 쓰는 것이 드물게
    쓰는 것에 묻힌다 — 실제로 층 편집표 셋 아래에 묶음 고르기가 있었다.
    """
    if request.method == "POST":
        p = request.POST
        act = (p.get("act") or "").strip()
        if act == "review_batch":
            ok, m = manage_data.set_review_batch(_num(p.get("batch"), int) or 0)
        elif act == "recipe":
            ok, m = manage_data.set_recipe(_num(p.get("batch"), int) or 0, p)
        elif act == "new_batch":
            ok, m = manage_data.create_batch(p)
        else:
            ok, m = False, "모르는 동작입니다."
        return redirect(f"{reverse('system_settings_ops')}?{'msg' if ok else 'err'}={m}")

    plan = []
    for r in data.batches_to_run():
        plan.append({**r, "args": " ".join(_recipe_args(r["recipe"]))})
    return render(request, "viewer/system_settings_ops.html", {
        "msg": request.GET.get("msg", ""), "err": request.GET.get("err", ""),
        "batches": manage_data.batch_choices(),
        "batches_all": manage_data.batches_with_recipe(),
        "backends": manage_data.BACKENDS,
        "plan": plan,
    })


def _recipe_args(recipe: dict) -> list:
    """조리법을 명령줄 모양으로 — **화면이 보여줄 뿐 여기서 돌리지 않는다.**

    `batch_plan.py` 와 같은 것을 내야 한다. 그쪽이 폴러가 실제로 먹는 것이고,
    화면이 다른 것을 보여주면 사람이 화면을 믿고 틀린 명령을 만든다.
    """
    out = []
    for k, flag in (("backend", "--backend"), ("scale", "--scale"),
                    ("points_per_side", "--points-per-side"),
                    ("min_um", "--min-um"), ("max_um", "--max-um"),
                    ("weights", "--weights"), ("yolo_conf", "--yolo-conf"),
                    ("yolo_imgsz", "--yolo-imgsz")):
        if recipe.get(k) is not None:
            out += [flag, str(recipe[k])]
    if recipe.get("all_images"):
        out.append("--all-images")
    return out


def system_settings_pipeline(request):
    """시스템 설정 · 파이프라인 — 폴러가 살아 있는가, 무엇이 밀려 있는가 (098).

    097 이 이 화면의 값을 증명했다: 폴러 3단계가 사흘을 조용히 죽어 있었는데
    멈춘 것을 알려 주는 자리가 없었다. 값 셋 — 마지막 정찰(정찰 파일의 나이) ·
    마지막 실행(Run) · 끝나지 않은 슬라이드와 그 진행. 해석은 화면이 먼저
    한다(경고 줄) — 사람이 숫자를 조합해서 알아내게 두지 않는다.
    """
    return render(request, "viewer/system_settings_pipeline.html",
                  {"p": data.pipeline_status()})


def system_settings_history(request):
    """시스템 설정 · 소개 — DiaRUGA 가 걸어온 길 (268). 수는 `history.py` 머리말.

    **`base.html` 을 안 쓴다** — 장면이 화면 전체를 쓴다(GSM 의 소개를 본떴다).
    읽기만 한다.
    """
    from . import history
    return render(request, "viewer/history.html", history.context())


def system_settings_dataset(request):
    """관리 · 학습 자료 — 검토가 끝난 결과에서 **정답을 뽑는** 자리 (083).

    **가중치를 만드는 화면이 아니다.** 학습은 그다음 별도의 일이고, 이 구분이
    흐려지면 "학습이 왜 안 좋지" 를 자료 문제와 학습 문제로 가를 수 없다.
    """
    t = manage_data.training_overview()
    return render(request, "viewer/system_settings_dataset.html", {
        "t": t,
        # 내보낼 곳 이름을 제안한다 — 회차마다 새 이름이어야 덮어쓰지 않는다
        "suggest": timezone.now().strftime("%y%m%d"),
    })


def _merged_away(slug):
    """합쳐진 관찰의 옛 주소면 받은 관찰의 주소를, 아니면 `None` (216).

    시야 번호는 옮기면서 바뀌므로 시야 주소(`g/<n>`)도 관찰 첫 화면으로 보낸다 —
    엉뚱한 시야를 여는 것보다 목록에서 고르게 하는 편이 낫다.
    """
    sl = (Slide.objects.filter(slug=slug, merged_into__isnull=False)
          .select_related("merged_into").first())
    return reverse("dataset", args=[sl.merged_into.slug]) if sl else None


def dataset(request, slug):
    to = _merged_away(slug)
    if to:
        return redirect(f"{to}?from={slug}")
    ctx = data.dataset_detail(slug)
    if ctx is None:
        raise Http404(f"unknown dataset: {slug}")
    # 방금 무엇을 했는지. 바뀐 수를 주소에 실어 새로고침해도 남게 한다 —
    # POST 뒤에 redirect 하므로(뒤로 가기가 다시 쓰지 않게) 이 길밖에 없다.
    sl = (Slide.objects.select_related("sample__locality__site").filter(slug=slug).first())
    ctx["manual_entries"] = sl.manual_counts.count() if sl else 0
    ctx["manual_loc"] = sl.locality if sl else None
    ctx["marked"] = request.GET.get("marked") or ""
    ctx["marked_n"] = request.GET.get("n") or ""
    ctx["marked_frozen"] = request.GET.get("frozen") or ""
    ctx["obs_done"] = request.GET.get("obs") or ""
    ctx["came_from"] = request.GET.get("from") or ""
    return render(request, "viewer/dataset.html", ctx)



def compare(request):
    """산출 비교 — 슬라이드 몇 장을 `?s=<slug>&s=<slug>` 로 받아 나란히 놓는다 (202).

    **고르는 자리도 이 화면이다.** 목록 화면에 체크박스를 두면 권역 탭·숨김
    토글과 얽혀 고른 것이 탭을 넘길 때 사라진다 — 주소에 실어 두면 적어 둔
    링크가 곧 그 비교다.

    **모르는 slug 는 거르고 알린다.** 404 로 세우면 링크 하나가 낡았을 때
    나머지도 못 본다.
    """
    from . import tally
    slugs = [s for s in request.GET.getlist("s") if s]
    goal_key, goal_err = tally.parse_goal(request.GET.get("target"))
    ctx = data.compare_slides(slugs, goal_key)
    ctx["goal"] = tally.goal_for(goal_key, None)
    ctx["goal_err"] = goal_err
    ctx.update(_target_ctx(request, ctx))
    ctx["picker"] = data.compare_picker({c["slug"] for c in ctx["cols"]})
    ctx["review_batch"] = data.review_batch_label()
    return render(request, "viewer/compare.html", ctx)


@require_POST
def mark_all(request, slug):
    """시야 전체를 검토 완료로 / 미검토로. **POST 로만 온다.**

    GET 으로 열어 두면 주소를 누르는 것만으로 508 시야의 판단이 뒤집힌다 —
    브라우저의 미리 가져오기나 링크 검사기도 그것을 누른다.

    `done` 깃발만 뒤집고 시야 코멘트·개체 교정은 안 건드린다
    (`data.mark_all_reviewed` 머리말).
    """
    want = (request.POST.get("act") or "").strip()
    if want not in ("done", "undone"):
        raise Http404("unknown act")

    # 자동 처리가 안 끝났으면 검토를 막는 규칙이 여기에도 걸린다 (P01 §1) —
    # 한 시야씩은 막아 놓고 전체 표시로는 뚫리면 막은 뜻이 없다.
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    if data.review_blocked(slide):
        return redirect(f"{reverse('dataset', args=[slug])}?marked=blocked")

    out = data.mark_all_reviewed(slug, done=(want == "done"))
    if out is None:
        raise Http404(f"unknown dataset: {slug}")
    # 얼린 시야는 건너뛴다(P32 ②) — 건너뛴 수를 화면이 적게 한다. "30개를
    # 표시했습니다" 만 내면 나머지가 왜 그대로인지 알 수 없다
    return redirect(f"{reverse('dataset', args=[slug])}"
                    f"?marked={want}&n={out['changed']}"
                    f"&frozen={out.get('frozen', 0)}")


def core_redirect(request, site_code, core_code):
    """옛 `/core/…` 주소를 새 `/loc/…` 로 보낸다.

    **301 이 아니라 302 다.** 영구 리다이렉트는 브라우저가 캐시해서, 나중에
    주소 규칙을 다시 손볼 때 되돌릴 방법이 없다.
    """
    return redirect("core", site_code=site_code, core_code=core_code)


def settings_redirect(request, tab=""):
    """옛 `/manage/…` 주소를 새 `/settings/…` 로 보낸다.

    시스템 설정이 데이터셋 목록과 같은 층의 최상위 메뉴가 되면서 주소를
    `/system-settings/` 로 옮겼다 (2026-08-08). **옛 주소를 지우지 않는다** —
    사내에 이미 퍼진 링크와 브라우저 기록이 조용히 깨진다. `core/` → `loc/`
    때와 같은 갈래다.

    **302 다.** 영구 리다이렉트는 브라우저가 캐시해서, 나중에 주소 규칙을 다시
    손볼 때 되돌릴 방법이 없다.

    쿼리스트링을 그대로 넘긴다 — 저장 뒤 `?msg=…` 로 돌아오는 길이 있고,
    옛 주소를 북마크한 사람이 그 메시지를 잃으면 "저장이 됐나" 를 묻게 된다.
    """
    name = {"ops": "system_settings_ops",
            "dataset": "system_settings_dataset"}.get(tab, "system_settings")
    url = reverse(name)
    if request.META.get("QUERY_STRING"):
        url = f"{url}?{request.META['QUERY_STRING']}"
    return redirect(url)


def core_page(request, site_code, core_code):
    """지점 하나 — 위치 방향으로 본 화면. 근거는 `data.locality_detail()` 머리말.

    **지점·지역 속성은 여기서 안 고친다.** 그쪽은 `/d/<slug>/edit/` 이 한다 —
    같은 `Locality`·`Site` 행에 쓰는 문을 둘로 만들지 않는다.

    **코어 자료는 여기서 넣는다** (P17 5단계). 다른 행이고, 다른 문 둘이 받는다
    (`core_series_edit`·`core_points_edit`). 이 뷰 자체는 여전히 GET 이다.
    """
    with_hidden = _with_hidden(request)
    # 어느 측정 항목을 그릴 것인가 — `?series=ms_whole,wc,opal,toc` (P17 4단계).
    #
    # **주소가 없는 것과 비어 있는 것은 다르다.** 없으면 매핑표가 켜 둔 넷이
    # 켜지고, 비어 있으면 **다 끈 것**이다. 하나로 보면 전부 끌 방법이 없어진다.
    ctx = data.locality_detail(site_code, core_code, with_hidden,
                               _series_arg(request))
    if ctx is None:
        raise Http404(f"unknown locality: {site_code}/{core_code}")
    return render(request, "viewer/core.html", {
        **ctx, "with_hidden": with_hidden,
        # 사진을 올리거나 지운 뒤 여기로 돌아온다 (POST → redirect)
        "msg": request.GET.get("msg", ""), "err": request.GET.get("err", ""),
        "max_photos": outcrop.MAX_PHOTOS,
    })


def tally_page(request, site_code, core_code):
    """지점의 산출표 (P34 4단계) — 열은 시료, 줄은 종. 셈은 `tally.py` 머리말.

    `?obs=1` 관찰마다 열을 가른다 · `?unit=pct` 칸을 % 로 · `?format=csv` 내려받기.
    `?drop=<slug>` 기본으로 들어가는 관찰을 뺀다 · `?add=<slug>` 규칙으로 빠지는
    관찰(집계 제외 · Smear)을 넣는다 (358).
    **주소에 남긴다** — 논문 그림으로 가져갈 표라 같은 모양을 다시 열 수 있어야 한다.
    """
    from . import tally
    # 관찰 고르기 폼(`slpick=1&sl=…`)은 **고른 목록**을 보낸다 — 기본에서 달라진
    # 것(`drop`·`add`)으로 바꿔 다시 연다. 고른 목록을 주소에 그대로 두면 나중에
    # 들어온 관찰이 그 주소에서 안 보인다.
    if request.GET.get("slpick") == "1":
        base = tally.locality_table(site_code, core_code)
        if base is None:
            raise Http404(f"unknown locality: {site_code}/{core_code}")
        chosen = set(request.GET.getlist("sl"))
        q = [(k, v) for k, vs in request.GET.lists()
             if k not in ("slpick", "sl", "drop", "add", "msg") for v in vs]
        for o in base["slide_opts"]:
            if o["why"] and o["slug"] in chosen:
                q.append(("add", o["slug"]))
            elif not o["why"] and o["slug"] not in chosen:
                q.append(("drop", o["slug"]))
        return redirect(f"{request.path}?{urlencode(q)}")
    split = request.GET.get("obs") == "1"
    unit = "pct" if request.GET.get("unit") == "pct" else "n"
    # 산출 범위의 목표 (260 → P36) — 표·CSV·그래프가 같은 값으로 끊는다
    goal_key, goal_err = tally.parse_goal(request.GET.get("target"))
    t = tally.locality_table(site_code, core_code, split_obs=split, goal_key=goal_key,
                             drop=request.GET.getlist("drop"),
                             add=request.GET.getlist("add"))
    if t is None:
        raise Http404(f"unknown locality: {site_code}/{core_code}")
    t["goal_err"] = goal_err
    # 다른 단추(표·그래프 · 개수·% · 관찰 가르기 · CSV)가 고른 관찰을 잃지 않게
    # 함께 싣는다 — 모르는 슬러그를 걸러 낸 값으로 다시 쓴다
    t["sel_qs"] = urlencode([("drop", x) for x in t["drop"]]
                            + [("add", x) for x in t["add"]])
    t["sel_hidden"] = [(k, v) for k, vs in request.GET.lists()
                       if k not in ("slpick", "sl", "drop", "add", "msg", "format")
                       for v in vs]
    t["reset_qs"] = urlencode(t["sel_hidden"])
    t["n_used"] = sum(o["on"] for o in t["slide_opts"])
    if request.GET.get("view") == "plot":
        return _tally_plot(request, t)
    if request.GET.get("format") == "csv":
        # 엑셀이 UTF-8 로 읽게 BOM 을 붙인다 — 없으면 머리의 µ·한글이 깨진다
        resp = HttpResponse("\ufeff" + tally.table_csv(t, unit),
                            content_type="text/csv; charset=utf-8")
        name = f"{t['loc'].code}_tally{'_pct' if unit == 'pct' else ''}.csv"
        resp["Content-Disposition"] = f'attachment; filename="{name}"'
        return resp
    return render(request, "viewer/tally.html", {**t, "unit": unit,
                                                 **_target_ctx(request, t)})


def manual_counts(request, site_code, core_code):
    """사진 없이 적는 계수 (378) — 지점 하나의 입력과 목록. 읽고 쓰는 문은
    `manualcount`, 산출표에 더하는 규칙은 `tally.add_manual`.

    `?edit=<번호>` 고치기 · `?slide=<슬러그>` 그 관찰을 미리 고른다. 쓰기는 POST 다.
    **저장이 거절되면 적은 것을 그대로 돌려준다** — 종 열 줄을 다시 적게 하지 않는다.
    """
    loc = (Locality.objects.select_related("site")
           .filter(site__code=site_code, code=core_code).first())
    if loc is None:
        raise Http404(f"unknown locality: {site_code}/{core_code}")
    mine = ManualCount.objects.filter(slide__sample__locality=loc)
    p, errors = request.POST, []
    entry_id = p.get("entry") if request.method == "POST" else request.GET.get("edit")
    entry = None
    if entry_id:
        entry = mine.filter(pk=entry_id).first() if entry_id.isdigit() else None
        if entry is None:
            raise Http404(f"unknown entry: {entry_id}")
    if request.method == "POST":
        q = {}
        if p.get("act") == "delete" and entry is not None:
            q["done"] = "gone" if manualcount.delete(entry) else "deleted"
        else:
            v, errors, unknown = manualcount.parse(p)
            if not errors:
                try:
                    manualcount.save(loc, v, p.get("target", ""), entry)
                    q["done"] = "saved"
                    q["unknown"] = unknown
                except ValueError as e:
                    errors.append(str(e))
        if not errors:
            return redirect(f"{request.path}?{urlencode(q, doseq=True)}")
        f = {k: p.get(k, "") for k in ("target", "n_views", "n_unnamed", "complete",
                                       "in_goal", "counted_by", "counted_on", "note")}
        rows = [r for r in zip(p.getlist("sp"), p.getlist("n")) if any(r)]
    elif entry is not None:
        f = {"n_views": entry.n_views, "n_unnamed": entry.n_unnamed or "",
             "complete": str(int(entry.complete)), "in_goal": str(int(entry.in_goal)),
             "counted_by": entry.counted_by, "note": entry.note,
             "counted_on": entry.counted_on.isoformat() if entry.counted_on else ""}
        rows = [(r.species, r.n) for r in entry.rows.all()]
    else:
        pick = request.GET.get("slide", "")
        f, rows = {"target": f"slide:{pick}" if pick else ""}, []

    samples = []
    for sm in sorted(loc.samples.prefetch_related("slides"),
                     key=lambda s: (s.depth_cm is None, s.depth_cm or 0,
                                    s.sample_no or 0, s.code)):
        samples.append({"code": sm.code, "new": f"new:{sm.pk}",
                        "slides": [{"v": f"slide:{sl.slug}", "slug": sl.slug,
                                    "badge": sl.obs_badge}
                                   for sl in sm.slides.live().order_by("obs_no", "id")]})
    entries = []
    for e in (mine.select_related("slide__sample").prefetch_related("rows")
              .order_by("slide__sample__depth_cm", "slide__sample__sample_no", "id")):
        rs = list(e.rows.all())
        entries.append({"e": e, "rows": rs, "total": sum(r.n for r in rs) + e.n_unnamed})
    names = {*manualcount.used_names(), *manualcount.registry_names()}
    return render(request, "viewer/manual_counts.html", {
        "loc": loc, "site": loc.site, "samples": samples, "entries": entries,
        "entry": entry, "f": f, "errors": errors,
        "rows": rows + [("", "")] * max(1, 6 - len(rows)),
        "names": sorted(names), "done": request.GET.get("done", ""),
        "unknown": request.GET.getlist("unknown"),
    }, status=400 if errors else 200)


def _target_ctx(request, t):
    """목표 고르기 단추 (260 → P36). 다른 인자는 그대로 두고 `target` 만 바꾼 주소를
    만든다 — 고른 종·관찰 가르기가 목표를 바꿀 때 풀리면 안 된다.

    `지점 설정` · 200 · 300 · 400 · 전체 · E 와 직접 입력. **지점 설정이 기본**이라
    그 단추는 `target` 을 지운 주소다 — 주소가 짧을수록 지점의 값을 따른다.
    """
    from . import tally
    q = request.GET.copy()
    q.pop("msg", None)
    q.pop("format", None)
    goal = t["goal"]
    cur = goal["key"]
    links = []
    q.pop("target", None)
    loc = t.get("loc")
    # 지점이 여럿인 화면(산출 비교)은 수를 못 적는다 — 열마다 다를 수 있다
    site_v = (f"지점 설정 {tally.goal_for('site', loc)['n']}" if loc is not None
              else "지점 설정")
    links.append({"v": site_v, "on": cur == "site",
                  "qs": q.urlencode(), "title": "이 지점의 해상도 — 정보 편집에서 바꿉니다"})
    for v in [*map(str, tally.GOAL_CHOICES), "all", "E"]:
        q["target"] = v
        links.append({"v": {"all": "전체", "E": f"E {tally.E_TARGET}"}.get(v, v),
                      "on": cur == v, "qs": q.urlencode(),
                      "title": {"all": "끊지 않는다 — 검토를 마친 시야 전부",
                                "E": f"완형 Eucampia 만 {tally.E_TARGET} 개까지 센다"
                                     " — 파편은 수만 보인다"}.get(v, "")})
    q.pop("target", None)
    custom = cur if cur.isdigit() and int(cur) not in tally.GOAL_CHOICES else ""
    return {"target_links": links, "goal_hidden": list(q.lists()),
            "goal_custom": custom, "goal_max": tally.GOAL_MAX}


def slide_tally(request, slug):
    """슬라이드 하나의 산출표 화면 (261). 셈은 `tally.slide_table`.

    `?target=` 해상도 목표(200~400) · `?sort=name` 속 알파벳순 · `?format=csv`.
    슬라이드 화면 분류 상자의 `종` 쪽(258)은 그대로 둔다 — 이 화면은 그것을 펼친 것이다.
    """
    from . import tally
    to = _merged_away(slug)
    if to:
        return redirect(f"{to}tally/?from={slug}")
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    sort = "name" if request.GET.get("sort") == "name" else "n"
    goal_key, goal_err = tally.parse_goal(request.GET.get("target"))
    st = tally.slide_table(slide, goal_key, sort)
    st["goal_err"] = goal_err
    if request.GET.get("format") == "csv":
        resp = HttpResponse("\ufeff" + tally.slide_csv(st),
                            content_type="text/csv; charset=utf-8")
        resp["Content-Disposition"] = f'attachment; filename="{slug}_tally.csv"'
        return resp
    loc = slide.locality
    return render(request, "viewer/slide_tally.html", {
        **st, "slug": slug, "label": slide.name, "slide": slide, "loc": loc,
        **_target_ctx(request, st),
    })


def _tally_plot(request, t):
    """산출 그래프 (P34 5단계). 그림은 `tally.plot` 이 SVG 로 만든다.

    **무엇을 그릴지** — `?pick=1&sp=…&sp=…&series=…`. `pick` 이 없으면 그 코어에
    저장한 목록(없으면 전역 기본)이다. **`pick=1` 에 `sp` 가 없는 것은 "다 끈 것"**
    이다 — 없는 것과 비운 것이 같으면 다 끌 수가 없다(P17 `?series=` 와 같은 규칙).
    """
    from . import tally
    loc = t["loc"]
    picked_req = request.GET.get("pick") == "1"
    if picked_req:
        want = [x for x in request.GET.getlist("sp") if x]
        series = [x for x in request.GET.getlist("series") if x]
    else:
        want = tally.taxa_for(loc)
        series = []
    # 기본 요소 (358) — 같은 규칙이지만 **표시를 따로 둔다**(`elpick=1`). `pick=1`
    # 에 기대면 358 전에 적어 둔 그림 주소가 요소를 다 끈 것으로 읽힌다.
    if request.GET.get("elpick") == "1":
        show = [x for x in request.GET.getlist("el") if x in tally.PLOT_ELEMENT_KEYS]
    else:
        show = list(tally.PLOT_ELEMENT_KEYS)
    options = tally.taxa_options(t, loc)
    known = {o["item"] for o in options}
    # **차례는 목록의 차례다** — 주소에 적힌 차례가 그림의 차례가 되면 같은
    # 조합이 다른 그림이 된다(P17 `core_profiles` 와 같은 규칙).
    wanted = set(want)
    taxa = [o["item"] for o in options if o["item"] in wanted]
    for o in options:
        o["on"] = o["item"] in wanted
    # 시추코어만 코어 자료를 얹는다 — 노두는 깊이 축이 없다
    core_opts = [] if t["is_outcrop"] else [
        cs for cs in data.core_series(loc) if not cs["key"].startswith("xrf_")]
    have = {cs["key"] for cs in core_opts}
    series = [k for k in series if k in have]
    for cs in core_opts:
        cs["on"] = cs["key"] in series
    pl = tally.plot(t, taxa, series, show)
    elements = [{"key": k, "label": lab, "on": k in show,
                 # 그릴 것이 없는 요소 — 고를 수는 있지만 그림이 안 바뀐다
                 "idle": (k == "mc" and not t.get("mc_any"))
                         or (k == "tgt" and not t["goal"].get("n"))}
                for k, lab in tally.PLOT_ELEMENTS]
    if request.GET.get("format") == "svg":
        resp = HttpResponse(pl["svg"], content_type="image/svg+xml; charset=utf-8")
        resp["Content-Disposition"] = (f'attachment; filename="{loc.code}_tally_plot.svg"')
        return resp
    return render(request, "viewer/tally.html", {
        **t, "view": "plot", "unit": "n", "plot": pl,
        "taxa_options": options, "core_opts": core_opts, "elements": elements,
        "unknown_taxa": [x for x in want if x not in known],
        # 묶음 만들기 (361) — 종만 고른다(분류 항목·묶음은 묶음에 못 든다)
        "group_species": [o for o in options if o.get("italic")],
        "user_groups": [{"key": k, "name": g["name"],
                         "note": " + ".join(tally._abbr(m) for m in g["members"])}
                        for k, g in tally.user_groups().items()],
        "saved_taxa": list(loc.tally_taxa or []),
        "is_saved": list(loc.tally_taxa or []) == taxa,
        "qs": request.GET.urlencode(),
        "msg": request.GET.get("msg", ""),
        # 묶음을 못 만든 말(361)은 성공 띠와 달라 보여야 한다
        "msg_bad": request.GET.get("bad") == "1",
        **_target_ctx(request, t),
    })


def _resolutions() -> list[tuple]:
    """정보 편집의 해상도 고르기 — `(값, 이름, 목표 수)` (P36)."""
    from . import tally
    return [(k, lab, tally.RESOLUTION_TARGET[k]) for k, lab in Locality.RESOLUTION]


@require_POST
def tally_taxa_save(request, site_code, core_code):
    """그 코어의 기본 종 목록을 저장한다 (P34 5단계 · 0056). `reset` 이면 비운다 —
    비우면 전역 기본으로 돌아간다. **POST 전용** — 주소를 누르는 것만으로 사람이
    정한 목록이 바뀌면 안 된다."""
    from urllib.parse import urlencode
    loc = (Locality.objects.filter(site__code=site_code, code=core_code).first())
    if loc is None:
        raise Http404(f"unknown locality: {site_code}/{core_code}")
    if request.POST.get("reset") == "1":
        loc.tally_taxa = []
        msg = "이 지점의 목록을 비웠습니다 — 전역 기본 목록을 씁니다."
    else:
        items = [x.strip()[:120] for x in request.POST.getlist("sp") if x.strip()]
        loc.tally_taxa = list(dict.fromkeys(items))[:40]
        msg = f"이 지점의 기본 목록으로 {len(loc.tally_taxa)}개를 저장했습니다."
    loc.save(update_fields=["tally_taxa"])
    url = reverse("tally", args=[site_code, core_code])
    # 고른 관찰(358)을 잃지 않는다 — `drop`·`add` 만 다시 싣는다
    from urllib.parse import parse_qsl
    back = [(k, v) for k, v in parse_qsl(request.POST.get("back", ""))
            if k in ("drop", "add")]
    return redirect(f"{url}?{urlencode([('view', 'plot'), *back, ('msg', msg)])}")


@require_POST
def tally_group_edit(request, site_code, core_code):
    """종 묶음을 만들고 지운다 (361). **묶음은 전역이다** — 어느 지점의 그래프에서
    만들어도 모든 지점의 고르기에 뜬다(`tally.create_group` 머리말).

    돌아갈 때 **지금 그림을 잃지 않는다** — 켜 둔 종(`sp`)·코어 자료·요소·목표·
    고른 관찰을 다시 싣고, 만든 묶음은 바로 켜서 보여 준다.
    """
    from urllib.parse import parse_qsl, urlencode
    from . import tally
    loc = Locality.objects.filter(site__code=site_code, code=core_code).first()
    if loc is None:
        raise Http404(f"unknown locality: {site_code}/{core_code}")
    act = request.POST.get("act", "")
    on = [x for x in request.POST.getlist("sp") if x]
    if act == "create":
        ok, msg, key = tally.create_group(request.POST.get("name", ""),
                                          request.POST.getlist("member"))
        if ok:
            on.append(tally.GRP_PREFIX + key)
    elif act == "delete":
        key = request.POST.get("key", "")
        ok, msg = tally.delete_group(key)
        if ok:
            on = [x for x in on if x != tally.GRP_PREFIX + key]
    else:
        ok, msg = False, "모르는 요청입니다."
    keep = [(k, v) for k, v in parse_qsl(request.POST.get("back", ""))
            if k in ("series", "el", "elpick", "target", "drop", "add")]
    q = [("view", "plot"), ("pick", "1"), *[("sp", x) for x in dict.fromkeys(on)],
         *keep, ("msg", msg), *([] if ok else [("bad", "1")])]
    return redirect(f"{reverse('tally', args=[site_code, core_code])}?{urlencode(q)}")


@require_POST
def core_series_edit(request, site_code, core_code):
    """측정 항목을 만들고 고치고 지운다 (P17 5단계). **속성만 건드린다.**

    **POST 전용이다.** 주소를 누르는 것만으로 항목이 지워지면 안 된다.

    점은 여기서 안 만진다 — `core_points_edit` 가 따로 받는다. 층이 다른 것을
    한 payload 에 실었다가 난 사고가 116 이다.
    """
    # **`outcrop_only=False` 를 줘야 한다.** 이 문의 임자는 시추코어인데
    # `_locality` 는 노두 전용이 기본이다 — 그냥 부르면 404 다.
    loc = _locality(site_code, core_code, outcrop_only=False)
    # **노두에는 코어 자료가 없다.** 단면상의 위치는 거리가 아니라 순서라 cm
    # 축이 안 잡힌다(`data.locality_detail` 머리말). 화면이 이미 안 내지만
    # **화면에서 막는 것은 막는 것이 아니다.**
    if loc.kind == "outcrop":
        return _back_to_core(site_code, core_code, False,
                             "노두 지점에는 깊이 축이 없어 코어 자료를 둘 수 없습니다.")
    act = (request.POST.get("act") or "").strip()
    key = (request.POST.get("key") or "").strip()
    if act == "create":
        ok, m = manage_data.create_series(loc, request.POST)
    elif act == "update":
        ok, m = manage_data.update_series(loc, key, request.POST)
    elif act == "delete":
        ok, m = manage_data.delete_series(loc, key)
    else:
        ok, m = False, "모르는 요청입니다."
    return _back_to_core(site_code, core_code, ok, m)


@require_POST
def core_points_edit(request, site_code, core_code):
    """점을 붙여넣는다 (P17 5단계). **항목 하나만 건드리는 좁은 문이다.**

    `act=preview` 는 아무것도 안 쓰고 무엇이 일어날지만 보인다 — 몇 점이 새로
    들어오고 몇 점이 덮이고 몇 줄이 버려지는가. **미리 보기와 저장이 같은
    파서를 지난다**(`manage_data.parse_points`) — 둘로 나누면 "미리 보기에서는
    되는데 저장하면 다르다" 가 생긴다.

    **서버가 다시 검사한다.** 미리 보기를 안 거친 요청이 그대로 들어올 수 있다.
    """
    loc = _locality(site_code, core_code, outcrop_only=False)
    # **노두에는 코어 자료가 없다.** 단면상의 위치는 거리가 아니라 순서라 cm
    # 축이 안 잡힌다(`data.locality_detail` 머리말). 화면이 이미 안 내지만
    # **화면에서 막는 것은 막는 것이 아니다.**
    if loc.kind == "outcrop":
        return _back_to_core(site_code, core_code, False,
                             "노두 지점에는 깊이 축이 없어 코어 자료를 둘 수 없습니다.")
    key = (request.POST.get("key") or "").strip()
    text = request.POST.get("points") or ""
    if (request.POST.get("act") or "") == "preview":
        ok, pv = manage_data.preview_points(loc, key, text)
        if not ok:
            return _back_to_core(site_code, core_code, False, pv["error"])
        # 미리 보기는 화면을 다시 그린다. 고른 항목·숨김은 그대로 이어 간다.
        ctx = data.locality_detail(site_code, core_code, _with_hidden(request),
                                   _series_arg(request))
        return render(request, "viewer/core.html", {
            **ctx, "with_hidden": _with_hidden(request),
            "msg": "", "err": "", "max_photos": outcrop.MAX_PHOTOS,
            "preview": pv, "preview_key": key,
        })
    ok, m = manage_data.save_points(
        loc, key, text, replace=bool(request.POST.get("replace")))
    return _back_to_core(site_code, core_code, ok, m)


def _back_to_core(site_code, core_code, ok, msg):
    """쓰고 나서 지점 화면으로 돌려보낸다 (POST → redirect).

    **되돌아가는 자리가 하나여야 한다** — 새로고침이 같은 쓰기를 다시 하지
    않게 하는 것이 이 패턴의 목적이고, `outcrop_edit` 가 이미 같은 문을 쓴다.
    """
    here = reverse("core", args=[site_code, core_code])
    return redirect(f"{here}?{urlencode({'msg' if ok else 'err': msg})}")


def _series_arg(request):
    """`?series=` 를 읽는다. **없는 것과 비어 있는 것은 다르다** (P17 4단계)."""
    raw = request.GET.get("series")
    return None if raw is None else [k for k in raw.split(",") if k]


def _highlight_arg(request):
    """링크가 짚어 온 개체 — `?obj=<mask_key>&img=<이미지>` (118).

    카탈로그·크롭·계측 표에서 사진을 누르면 그 시야로 오는데, **거기 개체가
    수십 개라 어느 것을 보고 눌렀는지 다시 찾아야 했다** (사용자 보고
    2026-08-13). 링크가 개체와 그 개체가 있는 판을 함께 나르고 화면이 그 자리를
    표시한다.

    **`img` 가 함께 가야 한다.** 시야 하나에 판이 여럿이고(합성본 + 프레임마다
    하나) 교정도 판마다 따로다 — 키만 보내면 화면은 지금 열린 판에서만 찾고,
    프레임에서 잡힌 개체는 "못 찾았다" 가 된다.

    **서버는 그 값이 실제로 있는지 안 본다.** 어느 판에 무엇이 있는지는 화면이
    이미 들고 있고(`shot_dets`), 못 찾으면 화면이 그렇게 적는다. 여기서 404 를
    내면 **적어 둔 링크 하나가 낡았다는 이유로 시야 전체를 못 열게 된다** —
    표시는 곁들이는 것이지 이 화면이 서는 조건이 아니다.
    """
    key = (request.GET.get("obj") or "").strip()
    # 64 는 `ReviewMark.mask_key` 의 폭이다. 그보다 긴 것은 이 DB 에 있을 수
    # 없는 값이라 찾을 것도 없다.
    if not key or len(key) > 64:
        return None
    img = (request.GET.get("img") or "").strip()
    return {"key": key, "image": img if img.isdigit() else ""}


def group(request, slug, gid):
    """검토 화면. `?batch=<실행 번호>` 로 **엔진을 갈아 끼운다** (051).

    검출 엔진 고르기는 `/engine/` 이라는 다른 화면에만 있던 기능이다. 비교하려면
    화면을 나갔다 들어와야 했고, 그때마다 어느 시야를 보고 있었는지 잃었다. 이제
    검토 화면 안에서 고른다 — 시야는 그대로 두고 그림 위의 개체만 바뀐다.
    **그 화면은 075 에서 지웠다. 비교는 이 길 하나로만 한다.**

    **이 시야의 주 묶음일 때만 교정이 저장된다**(P32). 다른 묶음을 고르면 읽기
    전용이고 화면 가운데 위에 그렇게 적힌다. 근거는 `data.group_detail` 머리말.
    """
    to = _merged_away(slug)
    if to:
        return redirect(f"{to}?from={slug}")
    # 이 시야에 쌓인 묶음들. 검토 화면이 그리는 현재 검출도 그중 하나로 나온다.
    raw = (request.GET.get("batch") or "").strip()
    try:
        run_id = int(raw) if raw else None
    except ValueError:
        run_id = None

    bs = data.batches_for_viewpoint(slug, gid, run_id)
    picked = next((b for b in bs if b["on"]), None) if run_id else None
    # 모르는 묶음이거나, 지금 검토 화면이 이미 그리고 있는 그것이면 제 주소로
    # 돌려보낸다. **읽기 전용 화면으로 현재 검출을 보게 두면 안 된다** — 같은
    # 것을 교정만 뗀 채 보게 되고, 거기서 고친 것은 저장되지 않는다.
    if run_id is not None and (picked is None or picked["current"]):
        return redirect("group", slug=slug, gid=gid)

    ctx = data.group_detail(slug, gid, run_id)
    if ctx is None:
        raise Http404(f"unknown group: {slug}/{gid}")

    # **엔진이 아니라 묶음으로 고른다** (2026-10-30 · 사용자). 엔진으로 접으면
    # YOLO 차수가 화면에 안 보이고 주 묶음이 무엇인지도 안 적힌다 (`batch_boxes`).
    here = reverse("group", args=[slug, gid])
    boxes = data.batch_boxes(slug, gid, bs)
    for b in boxes:
        # 주 묶음이 곧 검토 가능한 화면이다 — 맨 주소로 간다.
        b["url"] = here if b["current"] else f"{here}?batch={b['run_id']}"
        # 아무 것도 안 켜져 있으면(=?batch= 가 없으면) 주 묶음을 보고 있는 것이다
        b["now"] = b["on"] if run_id else b["current"]
    ctx["batch_boxes"] = boxes
    # 링크가 짚어 온 개체 (118). 읽기 전용 갈래(`?batch=`)에도 그대로 얹는다 —
    # 표시는 보는 일이지 고치는 일이 아니다.
    ctx["hl"] = _highlight_arg(request)
    # **오프라인 검토기를 여기서 꺼낸다** (사용자 2026-09-07). 지금 보고 있는
    # 시야가 기본 범위다 — 어디를 꺼낼지는 대개 지금 보는 자리에서 정한다.
    #
    # **자동 처리 중에는 안 놓는다** — 그때 꺼낸 파일로 검토해 봐야 반입이
    # 막힌다(`save_review` 가 409 로 물린다). 헛수고를 만들지 않는다.
    #
    # **다른 엔진을 보는 화면(`?batch=`)에도 안 놓는다.** 파일은 늘 **검토 대상
    # 묶음**으로 구워지므로(`review_bundle`), 지금 보고 있는 것과 다른 것이
    # 나온다 — 화면에서 고른 것과 손에 쥔 것이 다른 자리를 만들지 않는다(051).
    slide = Slide.objects.filter(slug=slug).first()
    ctx["off"] = (None if (slide is None or ctx.get("review_blocked")
                           or ctx.get("readonly"))
                  else offline_pick_ctx(slide, "review", str(gid)))
    # 가르기·합치기 칸이 그리는 프레임 줄 — 썸네일과 촬영 간격 (2026-09-29).
    # **얼린 정답 시야에는 안 낸다**(P32 ②) — 서버가 거절하는 일을 화면이 되는
    # 것처럼 보이면 안 된다(051). 칸이 빈 시야(4차를 기다리는 것)는 가를 수 있다
    answer = ctx.get("frozen") and Viewpoint.objects.filter(
        slide=slide, idx=gid, batch__frozen=True).exists()
    if slide is not None and not ctx.get("readonly") and not answer:
        ctx["regroup_rows"] = regroup.frame_rows(
            Frame.objects.filter(slide=slide, viewpoint__idx=gid)
            .order_by("seq"))
    # 왼쪽 칸의 시야 바둑판·검토율 (229). 다른 엔진을 보는 중이면 바둑판도
    # 그 엔진으로 옮겨 다니게 `?batch=` 를 붙인다 — 맨 주소로 가면 엔진이 풀린다
    if slide is not None:
        ctx["vside"] = data.slide_tiles(slide)
        ctx["vside_q"] = f"?batch={run_id}" if run_id else ""
    # 도감 칸의 속 목록 (229 · 232) — **이름순**(`atlas_genera` 가 주는 그대로).
    # 229 는 많은 순으로 다시 정렬했는데 한 줄 단추일 때의 규칙이었다 — 목록이
    # 되면 이름으로 짚어 가므로 이름순이어야 찾는다(196 의 도감 화면과 같다)
    ctx["atlas_genera"] = data.atlas_genera()
    return render(request, "viewer/group.html", ctx)


@require_POST
def split_group(request, slug, gid):
    """시야를 프레임 경계에서 가른다. **두 걸음이다 — 미리보기 다음에 확인.**

    검토가 끝난 시야를 지우는 일이라(그 아래 검출·교정이 `CASCADE` 로 딸려 간다)
    한 번의 눌림으로 끝나면 안 된다. 첫 POST 는 **무엇이 사라지는지 보여 주기만**
    하고, `confirm=1` 이 실린 두 번째 POST 만 실제로 고친다.

    **읽기 전용(`?batch=`)에는 이 길이 없다.** 화면 조각을 `_detection.html`
    (읽기 전용과 공유한다)이 아니라 `group.html` 에만 두었고, 서버도 다시 막는다 —
    027 이 정확히 그 자리에서 났다: "읽기 전용" 이라 적어 놓고 CSS 로 버튼만
    감췄더니 한 번의 클릭이 교정 37건을 지웠다. **화면에서 감추는 것은 막는 것이
    아니다.**

    처리 중인 슬라이드도 막는다. 파이프라인이 쓰는 중에 시야를 지우면 SQLite 가
    잠기고(HANDOFF 3.8 — 그렇게 프레임 229장을 잃었다), 반쯤 처리된 상태 위에
    재분할을 얹으면 무엇이 옳은 상태인지 알 수 없게 된다.
    """
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    if data.review_blocked(slide):
        return HttpResponse("자동 처리가 끝나기 전에는 시야를 가를 수 없습니다.",
                            status=409)

    cuts = [c for c in request.POST.getlist("after") if c.strip()]
    ctx = {"slug": slug, "label": slide.name, "id": gid, "cuts": cuts,
           "back_url": reverse("group", args=[slug, gid])}

    if request.POST.get("confirm") == "1":
        try:
            r = regroup.apply_split(slide, cuts, source="viewer")
        except ValueError as e:
            ctx["preview"] = {"ok": False, "errors": [str(e)]}
            return render(request, "viewer/regroup_confirm.html", ctx,
                          status=400)
        # 방금 만든 첫 조각으로 보낸다 — 사람이 한 일을 눈으로 확인해야 한다.
        # 검출이 아직 없어 화면은 사진만 낸다 (stack.detection.preview_only).
        return redirect("group", slug=slug, gid=r["first_idx"])

    ctx["preview"] = regroup.preview(slide, cuts)
    return render(request, "viewer/regroup_confirm.html", ctx,
                  status=200 if ctx["preview"]["ok"] else 400)


@require_POST
def merge_group(request, slug, gid):
    """이웃한 시야와 합친다. **두 걸음이다 — 미리보기 다음에 확인.**

    `split_group` 의 짝이고 막는 것도 같다 — 읽기 전용 화면에는 이 길이 없고,
    처리 중인 슬라이드는 서버가 거절한다. `with` 가 합칠 이웃의 번호다.
    """
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    if data.review_blocked(slide):
        return HttpResponse("자동 처리가 끝나기 전에는 시야를 합칠 수 없습니다.",
                            status=409)

    other = (request.POST.get("with") or "").strip()
    idxs = [gid, other]
    ctx = {"slug": slug, "label": slide.name, "id": gid, "other": other,
           "back_url": reverse("group", args=[slug, gid])}

    if request.POST.get("confirm") == "1":
        try:
            r = regroup.apply_merge(slide, idxs, source="viewer")
        except ValueError as e:
            ctx["preview"] = {"ok": False, "errors": [str(e)]}
            return render(request, "viewer/regroup_merge.html", ctx,
                          status=400)
        return redirect("group", slug=slug, gid=r["idx"])

    ctx["preview"] = regroup.merge_preview(slide, idxs)
    return render(request, "viewer/regroup_merge.html", ctx,
                  status=200 if ctx["preview"]["ok"] else 400)


@require_POST
def delete_group(request, slug, gid):
    """시야 하나를 지운다 (217). **두 걸음이다 — 미리보기 다음에 확인.**

    `split_group`·`merge_group` 의 짝이고 막는 것도 같다 — 읽기 전용 화면에는
    이 길이 없고, 처리 중인 슬라이드는 서버가 거절한다. 사진 행은 남는다
    (`regroup.apply_delete` 머리말).
    """
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    if data.review_blocked(slide):
        return HttpResponse("자동 처리가 끝나기 전에는 시야를 지울 수 없습니다.",
                            status=409)

    ctx = {"slug": slug, "label": slide.name, "id": gid,
           "back_url": reverse("group", args=[slug, gid])}

    if request.POST.get("confirm") == "1":
        try:
            r = regroup.apply_delete(slide, gid, source="viewer")
        except ValueError as e:
            ctx["preview"] = {"ok": False, "errors": [str(e)]}
            return render(request, "viewer/regroup_delete.html", ctx,
                          status=400)
        return redirect("group", slug=slug, gid=r["idx"])

    ctx["preview"] = regroup.delete_preview(slide, gid)
    return render(request, "viewer/regroup_delete.html", ctx,
                  status=200 if ctx["preview"]["ok"] else 400)


@require_POST
def merge_observation(request, slug):
    """같은 시료의 다른 관찰을 이 관찰로 합친다 (216). **미리보기 다음에 확인.**

    시야를 지우지 않고 옮기므로 교정이 안 사라진다(`observations` 머리말).
    그래도 두 걸음인 것은 **주소와 카탈로그 번호가 바뀌기** 때문이다 — 어느
    관찰이 받고 어느 시야가 몇 번이 되는지를 보고 누르게 한다.
    """
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    other = (request.POST.get("other") or "").strip()
    back = reverse("dataset_edit", args=[slug])
    ctx = {"slug": slug, "label": slide.name, "slide": slide, "mode": "merge",
           "other": other, "back_url": back}
    if request.POST.get("confirm") == "1":
        try:
            r = obs.apply_merge(slide, other, source="viewer")
        except ValueError as e:
            ctx["preview"] = {"ok": False, "errors": [str(e)]}
            return render(request, "viewer/observation_confirm.html", ctx,
                          status=400)
        return redirect(reverse("dataset", args=[slug])
                        + f"?obs=merged&n={r['moved']}")
    ctx["preview"] = obs.merge_preview(slide, other)
    return render(request, "viewer/observation_confirm.html", ctx,
                  status=200 if ctx["preview"]["ok"] else 400)


@require_POST
def split_observation(request, slug):
    """고른 시야를 새 관찰로 떼거나, 합쳐졌던 관찰로 되돌린다 (216)."""
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    idxs = [i for i in request.POST.getlist("idx") if i.strip()]
    target = (request.POST.get("target") or obs.NEW).strip()
    back = reverse("dataset_edit", args=[slug])
    ctx = {"slug": slug, "label": slide.name, "slide": slide, "mode": "split",
           "idxs": idxs, "target": target, "back_url": back}
    if request.POST.get("confirm") == "1":
        try:
            r = obs.apply_split(slide, idxs, target, source="viewer")
        except ValueError as e:
            ctx["preview"] = {"ok": False, "errors": [str(e)]}
            return render(request, "viewer/observation_confirm.html", ctx,
                          status=400)
        # 옮겨 간 쪽을 연다 — 사람이 한 일을 눈으로 확인해야 한다
        return redirect(reverse("dataset", args=[r["to"]])
                        + f"?obs=split&n={r['moved']}&from={slug}")
    ctx["preview"] = obs.split_preview(slide, idxs, target)
    return render(request, "viewer/observation_confirm.html", ctx,
                  status=200 if ctx["preview"]["ok"] else 400)


def _num(raw, cast=float):
    """빈 칸은 None 으로. 잘못된 값은 예외를 올려 보낸다 — 조용히 0 이 되면 안 된다."""
    raw = (raw or "").strip()
    if not raw:
        return None
    return cast(raw)


def dataset_edit(request, slug):
    """관찰·시료·지점·지역의 속성을 사람이 채우는 화면. 층 넷을 한 폼으로 낸다.

    폴더 이름에서 뽑을 수 있는 것(지역·지점·시료 코드·위치)은 파이프라인이 채워
    두었고, 뽑을 수 없는 것(정식 명칭·좌표·수심·채취일)은 비어 있다. 코드만으로
    "RS = 로스해" 를 단정하지 않는다 — `models.Site` 머리말이 정한 방침이다.
    화면에서는 그것을 **추천으로만** 보여 주고 사람이 확인해 넣게 한다.

    **위 세 층은 여러 관찰이 공유한다.** 여기서 고치면 같은 시료의 다른 관찰,
    같은 지점의 다른 시료에도 반영되므로 몇 개가 함께 바뀌는지 미리 알린다.

    **소속이 없으면 붙이거나 만든다.** 폴더 이름이 규칙에 안 맞으면 파이프라인이
    아무것도 못 붙이는데(실제로 `BP09-0901` 이 그랬다), 여기서 만들 수 없으면
    영영 붙일 길이 없다 — 지역이 없는 관찰은 어느 권역 탭에도 안 나온다.
    """
    to = _merged_away(slug)
    if to:
        return redirect(f"{to}?from={slug}")
    slide = (Slide.objects.filter(slug=slug)
             .select_related("sample__locality__site").first())
    if slide is None:
        raise Http404(f"unknown dataset: {slug}")
    sample = slide.sample
    loc = sample.locality if sample else None
    site = loc.site if loc else None

    # 이 관찰이 처음부터 들고 있던 소속인가. **폼의 시료·지점·지역 칸을 저장에
    # 쓸지 말지가 여기서 갈린다** — 화면은 이 시점의 값으로 그려지므로, 소속이
    # 없던 관찰의 탭은 **빈 칸**이다. 그 빈 칸을 남의 행에 그대로 쓰면 이미
    # 채워 둔 좌표·수심·해역이 지워지고, 그 행을 쓰는 관찰 전부가 함께 당한다.
    had = {"sample": sample is not None, "loc": loc is not None,
           "site": site is not None}

    errors, saved, messages_made = [], False, ""
    if request.method == "POST":
        p = request.POST
        made = {"sample": False, "loc": False, "site": False}

        # --- 1) 이미 있는 시료에 그대로 붙이는 길 -------------------------
        #
        # 코드를 세 칸에 다시 받아 적게 하는 것이 코드를 맞히기 놀이가 됐다 —
        # `BP09-0901 (1)` 을 붙이려고 시료 코드만 적으면 **아무 일도 안 일어나고
        # "저장했습니다" 가 떴다.** 골라서 붙이는 길을 따로 둔다.
        attach = (p.get("attach_sample") or "").strip()
        if sample is None and attach:
            sample = (Sample.objects.select_related("locality__site")
                      .filter(pk=attach).first())
            if sample is None:
                errors.append("고른 시료를 찾지 못했습니다.")
            else:
                loc, site = sample.locality, sample.locality.site

        # --- 2) 코드를 적어 새로 만드는 길 --------------------------------
        #
        # **같은 코드가 이미 있으면 그것에 붙인다.** 새로 만들면 unique 로 죽고,
        # 무엇보다 같은 지역·지점이 둘로 갈라진다.
        site_code = (p.get("site_code") or "").strip()
        loc_code = (p.get("core_code") or "").strip()
        sample_code = (p.get("sample_code") or "").strip()
        if sample is None and site is None and site_code:
            site = Site.objects.filter(code=site_code).first()
            if site is None:
                site, made["site"] = Site(code=site_code), True
        if sample is None and loc is None and loc_code and site is not None:
            loc = (Locality.objects.filter(site=site, code=loc_code).first()
                   if site.pk else None)
            if loc is None:
                loc, made["loc"] = Locality(site=site, code=loc_code), True
        if sample is None and sample_code and loc is not None:
            sample = (Sample.objects.filter(locality=loc, code=sample_code)
                      .first() if loc.pk else None)
            if sample is None:
                sample = Sample(locality=loc, code=sample_code)
                made["sample"] = True

        # 아래 칸만 적고 위를 비운 경우. 예전에는 조용히 통과했다 —
        # **아무것도 안 한 저장이 성공으로 보이면 사람이 같은 일을 다시 한다.**
        if sample is None and (sample_code or loc_code) and not attach:
            errors.append(
                "시료를 붙이려면 지역·지점·시료 코드를 모두 채워야 합니다 — "
                "위의 기존 시료에 붙이기 에서 고르는 쪽이 안전합니다.")

        own = {k: had[k] or made[k] for k in had}
        try:
            slide.name = (p.get("slide_name") or slide.name).strip()
            slide.description = (p.get("description") or "").strip()
            slide.um_per_pixel_override = _num(p.get("um_per_pixel_override"))
            # 관찰 이름표. **`obs_no` 는 여기서 못 고친다** — 폴더 접미사가
            # 정하는 자동값이라 사람이 고쳐 봐야 다음 반입에 덮인다.
            slide.obs_label = (p.get("obs_label") or "").strip()[:10]
            # 체크박스는 안 켜면 아무것도 안 보낸다 — 없는 것이 곧 꺼짐이다.
            slide.hide_in_list = bool(p.get("hide_in_list"))
            slide.exclude_from_totals = bool(p.get("exclude_from_totals"))
            # 현미경 계수 (P37). **칸이 안 오면 그대로 둔다** — 이 칸을 모르는
            # 옛 화면이 저장하면서 적은 수를 지우면 안 된다. 칸이 와서 비어
            # 있으면 "안 셌다" 로 되돌린다(0 과 다르다).
            if "mc_valves" in p:
                v = _num(p.get("mc_valves"), int)
                if v is not None and v < 0:
                    raise ValueError("현미경 계수의 각 수는 0 이상이어야 합니다")
                slide.mc_valves = v
            if "mc_fields" in p:
                f = _num(p.get("mc_fields"), int)
                if f is not None and not (1 <= f <= 32767):
                    raise ValueError("현미경 계수의 시야 수는 1 이상이어야 합니다")
                slide.mc_fields = f if f is not None else microcount.DEFAULT_FIELDS
            if "mc_note" in p:
                slide.mc_note = (p.get("mc_note") or "").strip()

            # **붙이기만 할 때는 위 세 층의 칸을 안 쓴다** (`own`).
            if sample and own["sample"]:
                sample.code = (p.get("sample_code") or sample.code).strip()
                sample.note = (p.get("sample_note") or "").strip()
                # **지점 유형이 어느 칸을 쓸지 정한다.** 화면이 안 쓰는 칸을
                # 잠그면 브라우저가 값을 안 보내는데, 그것을 "비웠다" 로 읽으면
                # 유형을 잘못 골랐다 되돌릴 때 값이 이미 사라져 있다.
                kind = (p.get("locality_kind") or "").strip()
                kind = kind if kind in dict(Locality.KIND) else (
                    loc.kind if loc else "core")
                if kind == "outcrop":
                    sample.sample_no = _num(p.get("sample_no"), int)
                else:
                    sample.depth_cm = _num(p.get("depth_cm"))
            if loc and own["loc"]:
                loc.code = (p.get("core_code") or loc.code).strip()
                k = (p.get("locality_kind") or "").strip()
                if k in dict(Locality.KIND):
                    loc.kind = k
                # 모르는 값·빈 값이면 그대로 둔다 — 비었다고 저해상도로 되돌리면
                # 고른 해상도가 조용히 바뀐다(P36)
                r = (p.get("core_resolution") or "").strip()
                if r in dict(Locality.RESOLUTION):
                    loc.resolution = r
                loc.collect_kind = (p.get("core_kind") or "").strip()
                loc.lat = _num(p.get("core_lat"))
                loc.lon = _num(p.get("core_lon"))
                loc.water_depth_m = _num(p.get("core_water_depth"))
                d = (p.get("core_collected_at") or "").strip()
                loc.collected_at = date.fromisoformat(d) if d else None
                loc.note = (p.get("core_note") or "").strip()
            if site and own["site"]:
                site.code = (p.get("site_code") or site.code).strip()
                site.name = (p.get("site_name") or "").strip()
                site.region = (p.get("site_region") or "").strip()
                # 목록·지도를 가르는 값이라 아무 문자열이나 들어오면 안 된다.
                # 모르는 값이 오면 조용히 바꾸지 않고 그대로 둔다.
                a = (p.get("site_area") or "").strip()
                if a in dict(Site.AREA):
                    site.area = a
                site.lat = _num(p.get("site_lat"))
                site.lon = _num(p.get("site_lon"))
                site.note = (p.get("site_note") or "").strip()
        except ValueError as e:
            errors.append(f"값을 읽지 못했습니다: {e}")

        if not errors:
            # 넷을 한 덩어리로 저장한다. 아래만 바뀌고 위가 안 바뀌면 화면에
            # 보이는 것과 저장된 것이 어긋난다.
            try:
                attached = False
                with transaction.atomic():
                    if site and own["site"]:
                        site.save()
                    if loc and own["loc"]:
                        loc.site = site          # 새로 만든 지역이면 이제야 pk
                        loc.save()
                    if sample and own["sample"]:
                        sample.locality = loc
                        sample.save()
                    # **붙일지는 시료를 저장한 뒤에 본다** (205). 앞에서 재면
                    # 새로 만든 시료의 `pk` 도 소속 없는 관찰의 `sample_id` 도
                    # `None` 이라 "이미 같다" 가 되어 — 행 셋은 생기고 문구도
                    # 뜨는데 관찰은 그대로 비어 있었다. 063 이 말한 "아무것도
                    # 안 한 저장이 성공으로 보이는" 그 갈래다.
                    if sample is not None and slide.sample_id != sample.pk:
                        slide.sample = sample
                        attached = True
                    slide.save()
                saved = True
                new = " · ".join(x for x in (
                    f"지역 {site.code}" if made["site"] else "",
                    f"지점 {loc.code}" if made["loc"] else "",
                    f"시료 {sample.code}" if made["sample"] else "") if x)
                if new:
                    messages_made = f"{new} 을(를) 새로 만들어 붙였습니다."
                elif attached:
                    # **무엇에 붙었는지 적는다.** 고르는 화면이라 엉뚱한 시료를
                    # 골랐을 때 사람이 알아챌 자리가 여기밖에 없다.
                    messages_made = (f"{site.code} · {loc.code} · {sample.code} "
                                     f"시료에 붙였습니다.")
            except IntegrityError as e:
                errors.append(f"같은 코드가 이미 있습니다: {e}")

    # 붙일 수 있는 시료 목록. 이미 시료가 있으면 안 만든다 — 시료를 **옮기는**
    # 것은 다른 일이다(관리 화면이 맡는다).
    sample_choices, sibling = [], None
    if sample is None:
        for sm in (Sample.objects.select_related("locality__site")
                   .order_by("locality__site__code", "locality__code",
                             "depth_cm", "sample_no", "code")):
            sample_choices.append({
                "pk": sm.pk,
                "site_code": sm.locality.site.code,
                "loc_code": sm.locality.code,
                "code": sm.code,
                "n_slides": sm.slides.live().count(),
            })
        # 같은 시료의 다른 관찰이 이미 어딘가 붙어 있으면 그것이 답이다.
        sibling = next((s for s in slide.sibling_observations() if s.sample_id),
                       None)

    scales = data.scales_by_slide()
    return render(request, "viewer/dataset_edit.html", {
        "slug": slug,
        "label": slide.name,
        "slide": slide,
        "sample": sample,
        "core": loc,
        "site": site,
        "locality_kinds": Locality.KIND,
        "resolutions": _resolutions(),
        "sample_choices": sample_choices,
        "sibling": sibling,
        "sibling_sample_pk": sibling.sample_id if sibling else None,
        "core_code": loc.code if loc else "-",
        "site_code": site.code if site else "-",
        "sample_code": sample.code if sample else "-",
        "n_slides_sample": (sample.slides.live().count()
                            if sample and sample.pk else 0),
        "n_samples_loc": loc.samples.count() if loc and loc.pk else 0,
        "n_slides_site": (Slide.objects.live().filter(
            sample__locality__site=site).count() if site and site.pk else 0),
        "n_viewpoints": slide.viewpoints.count(),
        "n_manual": slide.manual_counts.count(),
        "mc": microcount.column([slide]),
        "mc_const": microcount.constants(),
        "n_frames": slide.frames.count(),
        # 관찰 합치기·가르기 (216)
        "merge_candidates": obs.merge_candidates(slide),
        "split_targets": obs.split_targets(slide),
        "split_rows": obs.split_rows(slide),
        "absorbed": list(slide.absorbed.order_by("slug")),
        "site_areas": Site.AREA,
        "um_per_pixel": scales.get(slug),
        "errors": errors,
        "saved": saved,
        "made": messages_made,
        # 아직 없는 층은 화면이 그렇게 말해야 한다 — 빈 칸만 보이면 "고치는 곳"
        # 으로 읽히지 "만드는 곳" 으로는 안 읽힌다.
        "no_site": site is None,
        "no_core": loc is None,
        "no_sample": sample is None,
    })



def system_settings(request):
    """관리 화면 — 지역·지점·시료를 만들고 고치고 지운다. 소속도 여기서 옮긴다.

    **관찰은 여기서 안 만들고 안 지운다.** 폴더가 만드는 것이고 그 아래에
    재생성 불가한 교정이 달려 있다 — 옮기고 떼는 것만 된다.

    **쓰기는 전부 POST 다.** GET 으로 열어 두면 주소를 누르는 것만으로 지워진다.
    지우기에는 문턱이 따로 있다 (`manage_data` 머리말).
    """
    msg, err = "", ""
    if request.method == "POST":
        p = request.POST
        act = (p.get("act") or "").strip()
        if act == "create":
            ok, m = manage_data.create((p.get("kind") or "").strip(), p)
        elif act == "delete":
            ok, m = manage_data.delete((p.get("kind") or "").strip(),
                                       _num(p.get("pk"), int) or 0)
        elif act == "move_slide":
            ok, m = manage_data.move_slide(_num(p.get("slide"), int) or 0,
                                           _num(p.get("sample"), int))
        elif act == "move_sample":
            ok, m = manage_data.move_sample(_num(p.get("sample"), int) or 0,
                                            _num(p.get("locality"), int) or 0)
        else:
            ok, m = False, "모르는 동작입니다."
        # POST 뒤에 redirect 한다 — 새로 고침이 같은 일을 다시 하면 안 된다.
        return redirect(f"{reverse('system_settings')}?{'msg' if ok else 'err'}={m}")

    msg, err = request.GET.get("msg", ""), request.GET.get("err", "")
    ctx = manage_data.overview()
    # 지우기 문턱을 **미리** 계산해 행에 달아 둔다. 눌러 보고 "지울 수 없습니다"
    # 를 만나면 무엇을 먼저 치워야 하는지 알 수 없다. 템플릿 필터를 새로 만들지
    # 않으려고 dict 가 아니라 객체에 붙인다.
    for kind, rows in (("site", ctx["sites"]), ("locality", ctx["localities"]),
                       ("sample", ctx["samples"])):
        for row in rows:
            row.block_why = " · ".join(manage_data.deletable(kind, row.pk)[1])
    return render(request, "viewer/system_settings.html", {
        **ctx,
        "site_areas": Site.AREA,
        "locality_kinds": Locality.KIND,
        "resolutions": _resolutions(),
        "msg": msg, "err": err,
    })


# 표 한 장에 몇 줄까지 낼 것인가. 369cm 슬라이드가 1,166줄이라 전부 내면
# HTML 이 371 KB 가 된다 — 화면에서 그만큼을 한 번에 훑을 일도 없다.
DETECT_PER_PAGE = 300


def detections(request, slug):
    """데이터셋 전체에서 검출된 후보를 한 표로 모아 크기 분포를 본다."""
    label = data.slide_label(slug)
    if label is None:
        raise Http404(f"unknown dataset: {slug}")

    rows = data.candidate_rows(slug)
    rows.sort(key=lambda r: -r["long_side_um"])

    # **요약은 전부를 기준으로 낸다.** 보고 있는 쪽만 세면 페이지를 넘길 때마다
    # 중앙값이 달라져서, 그 값이 무엇의 중앙값인지 알 수 없게 된다.
    sizes = sorted(r["long_side_um"] for r in rows)
    summary = None
    if sizes:
        summary = {
            "n": len(sizes),
            "min": round(sizes[0], 1),
            "median": round(sizes[len(sizes) // 2], 1),
            "max": round(sizes[-1], 1),
            "mean": round(sum(sizes) / len(sizes), 1),
        }

    total = len(rows)
    try:
        offset = max(0, int(request.GET.get("offset", 0)))
    except ValueError:
        offset = 0
    page = rows[offset:offset + DETECT_PER_PAGE]

    return render(
        request,
        "viewer/detections.html",
        {"slug": slug, "label": label, "rows": page, "summary": summary,
         "total": total,
         # **이 표가 어느 묶음의 개체인가** (088). `candidate_rows` 가
         # `reviewing()` 을 지나므로 묶음을 갈면 표도 요약도 통째로 달라진다.
         "review_batch": data.review_batch_label(),
         "shown_from": offset + 1 if page else 0,
         "shown_to": offset + len(page),
         "prev_url": (f"?offset={max(0, offset - DETECT_PER_PAGE)}"
                      if offset else None),
         "next_url": (f"?offset={offset + DETECT_PER_PAGE}"
                      if offset + DETECT_PER_PAGE < total else None)},
    )


CROPS_PER_PAGE = 500


def crops(request, slug):
    """검출된 개체만 잘라 썸네일로 늘어놓는다.

    시야를 하나씩 넘겨보지 않고 "이것들이 정말 규조각인가" 를 한 화면에서
    훑을 수 있어야 한다. 크기 내림차순이라 의심스러운 것(작고 밋밋한 것)이
    뒤쪽에 모인다.
    """
    label = data.slide_label(slug)
    if label is None:
        raise Http404(f"unknown dataset: {slug}")

    rows = data.candidate_rows(slug)
    cls = request.GET.get("cls") or ""
    if cls in data.CLASSES:
        rows = [r for r in rows if r.get("cls") == cls]
    elif cls == "manual":
        rows = [r for r in rows if r.get("manual")]
    elif cls == "labeled":
        rows = [r for r in rows if r.get("cls_user")]
    elif cls == "noted":
        rows = [r for r in rows if r.get("note")]
    rows.sort(key=lambda r: -r["long_side_um"])

    # 방향을 세워서 보여준다 — 폴리곤의 주축을 세로로. 갤러리에서 형태를 나란히
    # 비교하려면 방향이 통일돼야 한다. 원형처럼 축 비율이 1에 가까우면 돌리지
    # 않는다(굳이 보간으로 흐릴 이유가 없다).
    upright = request.GET.get("upright", "1") != "0"
    n_upright = 0
    for r in rows:
        geo = data.crop_geometry(r, rotate=upright)
        if not geo:
            continue
        r["rot"], r["out"] = geo["rot"], geo["out"]
        if geo["rot"]:
            n_upright += 1
        # 스케일바 — 크롭 폭이 몇 µm 인지 알기 때문에 그릴 수 있다.
        r["sb"] = data.scalebar_for(geo["out_w"], r.get("um_per_pixel") or 0)

    total = len(rows)
    try:
        offset = max(0, int(request.GET.get("offset", 0)))
    except ValueError:
        offset = 0
    page = rows[offset:offset + CROPS_PER_PAGE]

    def page_url(off, **extra):
        q = {"offset": off}
        if cls:
            q["cls"] = cls
        if not upright:
            q["upright"] = 0
        q.update(extra)
        return f"?{urlencode(q)}"

    return render(
        request,
        "viewer/crops.html",
        {
            "slug": slug,
            "label": label,
            "rows": page,
            # 같은 이유로 여기도 (088)
            "review_batch": data.review_batch_label(),
            "cls": cls,
            "upright": upright,
            "n_upright": n_upright,
            "upright_url": f"?{urlencode({'cls': cls} if cls else {})}",
            "flat_url": f"?{urlencode(dict({'cls': cls} if cls else {}, upright=0))}",
            "total": total,
            "shown_from": offset + 1 if page else 0,
            "shown_to": offset + len(page),
            "per_page": CROPS_PER_PAGE,
            "prev_url": page_url(max(0, offset - CROPS_PER_PAGE)) if offset else None,
            "next_url": (page_url(offset + CROPS_PER_PAGE)
                         if offset + CROPS_PER_PAGE < total else None),
        },
    )


CATALOG_PER_PAGE = 120

# 카드를 놓는 차례 (265). 기본은 번호 차례(시야 → 자리)이고, 장축 길이로 두
# 방향이다. 길이를 모르는 카드는 어느 방향이든 끝에 놓는다
CATALOG_SORTS = {
    "len": ("장축 긴 것부터", True),
    "len_asc": ("장축 짧은 것부터", False),
}


def catalog_len(r):
    """카드의 장축 길이(µm). 모르면 `None` (265).

    **카드가 「크기」 줄에 적는 값을 먼저 쓴다** — 개체가 가장 크게 잡힌 판에서
    잰 것이다(222). 정렬·거르기가 다른 값을 보면 카드에 적힌 숫자와 놓인
    차례가 어긋난다. 그 값이 없을 때만 고른 줄의 검출값으로 떨어진다.
    """
    v = (r.get("axes") or {}).get("major")
    if v is None:
        v = r.get("major_um")
    return float(v) if v else None


def _um_arg(request, name):
    """`?lmin=`·`?lmax=` — 0 이상의 수가 아니면 안 건 것으로 읽는다."""
    try:
        v = float(request.GET.get(name) or "")
    except ValueError:
        return None
    return v if v >= 0 and v == v and v != float("inf") else None

# 카드에 얹는 거르개. 크롭 화면(`crops`)과 같은 것을 쓰되 **동정 진행률**을
# 보는 둘을 더한다 — 이 화면에서 사람이 알고 싶은 것은 "어디까지 했나" 다.
#
# **`named`·`unnamed` 는 진행도와 같은 기준이다** (2026-08-11) — 종명·등급·자세가
# 다 차야 완료다. 둘이 다른 뜻이면 진행도가 "80%" 인데 "덜 된 것" 거르개가 빈
# 화면을 내는 상태가 생기고, 사람은 무엇을 믿어야 할지 모른다.
def _untyped(r, kind):
    """유형을 사람이 안 고른 카드의 넷째 갈래 (225 · 사용자 2026-10-21).

    유형 칸이 비면 화면은 엔진의 추측(`rod`·`round`)을 대신 그린다 — 그래서
    "비었다" 가 화면에서 안 보인다. YOLO 4차 자료를 만들기 전에 사람이 훑을
    수 있게 넷으로 가른다. **손그림이 먼저다** — 그린 개체에는 엔진값이 없다.
    """
    if r.get("cls_user"):
        return False
    drawn = r.get("source") == "manual"
    if kind == "drawn":
        return drawn
    if drawn:
        return False
    cls = r.get("cls") or ""
    return cls == kind if kind else not cls


# **거르개는 두 축이다** (255 · 사용자 2026-11-12). 유형(`cls`)과 동정 상태(`st`)를
# 따로 걸어 "봉상 중 덜 된 것" 을 볼 수 있다. 예전에는 한 줄에 스물일곱 칩이
# 나란히 있었고 전부 `cls` 하나를 나눠 썼다 — 하나를 누르면 다른 것이 풀렸다.
#
# **`named`·`unnamed` 는 진행도와 같은 기준이다** (2026-08-11) — 종명·등급·자세가
# 다 차야 완료다.
CATALOG_STATUS = {
    "unnamed": ("덜 된 것", lambda r: not data.catalog_done(r)),
    "named": ("동정 완료", data.catalog_done),
    "noted": ("코멘트 있음", lambda r: bool(r.get("note"))),
}

# **정제용** — 4차 검출 전에 자료를 다듬으려고 둔 것들이다(225·226). 지금
# 동정하는 사람에게는 쓸 일이 드물어 화면에서는 접어 둔다. 주소(`?cls=`)는
# 그대로라 적어 둔 링크가 안 깨진다.
CATALOG_FILTERS = {
    "manual": ("수동 복구", lambda r: r.get("manual")),
    "labeled": ("유형을 사람이 지정", lambda r: r.get("cls_user")),
    # 유형 미지정 넷 (225)
    "untyped_rod": ("유형 미지정 · 엔진 봉상", lambda r: _untyped(r, "rod")),
    "untyped_round": ("유형 미지정 · 엔진 원형", lambda r: _untyped(r, "round")),
    "untyped_none": ("유형 미지정 · 엔진값 없음", lambda r: _untyped(r, "")),
    "untyped_drawn": ("유형 미지정 · 손그림", lambda r: _untyped(r, "drawn")),
}
UNTYPED_FILTERS = ("untyped_rod", "untyped_round", "untyped_none",
                   "untyped_drawn")
# 합성본에 없음 (226) — 4차는 합성본으로 배운다(P29). 프레임에만 있는 개체는
# 합성본 라벨에서 빠져 그 자리가 배경으로 학습된다.
CATALOG_FILTERS["off_stack"] = ("합성본에 없음",
                                lambda r: r.get("on_stack") is False)


# 종명이 어디까지 적혔나. `Chaetoceros spp.` · `Stephanopyxis group` 은 종까지
# 간 것이 아니다 — 실제로 그렇게 적혀 있다.
_NOT_SPECIES = {"sp.", "sp", "spp.", "spp", "group"}
# **`indet.` 는 동정불가로 판정한 것이다** (사용자 2026-12-17) — `Centrales
# indet.` · `Pennales indet.`. 아직 덜 한 것(종명 없음)과도, 속까지 간 것과도
# 다르다. 이름은 적힌 그대로 두고, 학습 자료에서는 유형을 따라간다
# (`export_yolo.py` 는 종명을 안 본다).
_INDET = {"indet.", "indet"}
_OPEN_NAME = {"cf.", "cf", "aff.", "aff", "?"}


def name_level(species) -> str:
    """`none` · `indet`(동정불가) · `open`(cf./aff.) · `genus` · `species`."""
    words = (species or "").lower().split()
    if not words:
        return "none"
    if any(w in _INDET for w in words):
        return "indet"
    if any(w in _OPEN_NAME or w.endswith("?") for w in words):
        return "open"
    if len(words) == 1 or any(w in _NOT_SPECIES for w in words[1:]):
        return "genus"
    return "species"


def _whole(r):
    """완형이거나 유형을 아직 안 정한 것 — 등급·자세를 매길 자리다."""
    return not data.is_fragment(r.get("cls"))


def _is_euc(r):
    return r.get("cls") == data.EUCAMPIA_CLS


# **값을 하나 고르는 거르개 줄들.** 주소의 칸마다 축 하나이고 서로 함께 걸린다.
# 등급·자세의 「미정」 은 완형만 센다 — 파편에는 애초에 안 매긴다.
# `scope` 는 산출표의 셈이 있어야 해서 뷰가 `r["tally_scope"]` 를 얹은 뒤에 돈다.
CATALOG_AXES = {
    "scope": ("산출", [
        ("in", "산출 대상", lambda r: r.get("tally_scope") == "in"),
        ("supp", "보충", lambda r: r.get("tally_scope") == "supp"),
        ("out", "산출 밖", lambda r: not r.get("tally_scope"))]),
    "lv": ("이름", [
        ("species", "종까지", lambda r: name_level(r.get("species")) == "species"),
        ("genus", "속까지", lambda r: name_level(r.get("species")) == "genus"),
        ("open", "cf. · aff.", lambda r: name_level(r.get("species")) == "open"),
        ("indet", "동정불가 (indet.)",
         lambda r: name_level(r.get("species")) == "indet"),
        ("none", "종명 없음", lambda r: name_level(r.get("species")) == "none")]),
    "grade": ("등급", [
        *[(k, k, lambda r, k=k: r.get("grade") == k) for k, _ in DiatomObject.GRADE],
        ("none", "미정", lambda r: _whole(r) and not r.get("grade"))]),
    "pose": ("자세", [
        *[(k, t, lambda r, k=k: r.get("pose") == k) for k, t in DiatomObject.POSE],
        ("none", "미정", lambda r: _whole(r) and not r.get("pose"))]),
    "vpos": ("판 위치", [
        *[(k, t, lambda r, k=k: _is_euc(r) and r.get("valve_pos") == k)
          for k, t in DiatomObject.VALVE_POS],
        ("none", "미정", lambda r: _is_euc(r) and not r.get("valve_pos"))]),
    "var": ("변종", [
        *[(k, t, lambda r, k=k: _is_euc(r) and r.get("variety") == k)
          for k, t in data.EUCAMPIA_VARIETIES],
        ("none", "변종 미정", lambda r: _is_euc(r) and not r.get("variety"))]),
}
# Eucampia 를 골랐을 때만 펴는 줄. 다른 유형으로 옮기면 함께 풀린다 — 남으면 빈
# 화면이 뜨고 무엇이 걸렸는지는 접힌 줄에 있다.
EUC_AXES = ("vpos", "var")


def _catalog_hl(rows, hl):
    """짚어 온 개체(`?obj=&img=`)의 행. 없으면 `None` (149).

    **열쇠가 `(mask_key, 이미지)` 둘이다** — 118 이 반대 방향에서 쓰는 것과
    같다. 시야 하나에 판이 여럿이고 교정도 판마다 따로라, 키만으로 짚으면
    다른 판의 같은 자리를 집는다.

    `img` 가 비어 있으면 키만으로 찾는다 — 검출이 없는 판에서 눌러 온 경우다.
    """
    if not hl:
        return None
    for r in rows:
        if r["key"] != hl["key"]:
            continue
        if hl["image"] and str(r.get("image_id")) != hl["image"]:
            continue
        return r
    return None


def species_key(name) -> str:
    """종명을 비교할 꼴 — 공백을 접고 소문자로. 적을 때 두 칸을 띄운 것과 한
    칸을 띄운 것이 다른 종으로 갈리면 안 된다."""
    return " ".join((name or "").split()).lower()


# 속명 앞에 붙는 한정어 — `cf. Eucampia antarctica` 의 속은 `Eucampia` 다
_GENUS_SKIP = {"cf.", "cf", "aff.", "aff", "?", "~"}


def species_genus(name: str) -> str:
    """종명의 속 — 한정어를 건너뛴 첫 낱말. 비교할 꼴(`species_key`)로 받는다."""
    for w in (name or "").split():
        if w.lower() not in _GENUS_SKIP:
            return w.strip("?").lower()
    return ""


def _species_options(rows, sp, gen, href) -> dict:
    """학명 고르기 목록 (344). 속마다 `<optgroup>` 하나, 그 안의 첫 줄이 속
    전체다. **수는 고를 때 놓일 카드의 수다** — 학명 말고 다른 거르개를 다
    건 채로 센다(칩과 같은 약속). 골라 둔 것은 0 이어도 남긴다 — 안 남기면
    지금 무엇으로 걸렀는지가 목록에서 사라진다.

    적힌 꼴이 여럿이면(대소문자·공백) **가장 많이 쓴 꼴**을 이름으로 보인다.
    """
    by_key: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        raw = " ".join((r.get("species") or "").split())
        if raw:
            by_key[raw.lower()][raw] += 1
    if sp and sp.lower() not in by_key:
        by_key[sp.lower()][sp] += 0
    genera: dict[str, dict] = {}
    for key, forms in by_key.items():
        g = species_genus(key)
        shown = forms.most_common(1)[0][0]
        n = sum(forms.values())
        grp = genera.setdefault(g, {"key": g, "n": 0, "species": [], "label": ""})
        grp["n"] += n
        grp["label"] = grp["label"] or next(
            (w.strip("?") for w in shown.split() if w.lower() not in _GENUS_SKIP),
            shown)
        grp["species"].append({"label": shown, "n": n,
                               "on": bool(sp) and key == sp.lower(),
                               "href": href(sp=shown, gen="")})
    if gen and gen.lower() not in genera:
        genera[gen.lower()] = {"key": gen.lower(), "n": 0, "species": [],
                               "label": gen}
    out = []
    for g in sorted(genera.values(), key=lambda g: g["label"].lower()):
        g["species"].sort(key=lambda s: s["label"].lower())
        g["on"] = bool(gen) and g["key"] == gen.lower()
        g["href"] = href(gen=g["label"], sp="")
        out.append(g)
    picked = ""
    if sp:
        picked = next((s["label"] for g in out for s in g["species"] if s["on"]), sp)
    elif gen:
        picked = next((g["label"] for g in out if g["on"]), gen)
    return {"genera": out, "picked": picked, "picked_genus": bool(gen) and not sp,
            "n_names": sum(len(g["species"]) for g in out),
            "clear": href(sp="", gen="")}


def catalog(request, slug):
    """개체 카탈로그 — 검출된 규조 개체마다 카드 하나, 거기에 동정을 적는다.

    **검토 대상 묶음 하나만 따라간다** (사용자 방침 2026-08-10). 고르는 장치를
    두지 않는 이유는 `data.catalog_rows` 머리말에 있다 — 화면마다 다른 판을 보는
    상태가 051 이 난 자리다. 대신 **어느 엔진의 판인지 머리에 적는다.**
    """
    label = data.slide_label(slug)
    if label is None:
        raise Http404(f"unknown dataset: {slug}")

    rows = data.catalog_rows(slug)

    # **진행도에서 파편을 뺀다** (사용자 2026-08-11). 파편에는 등급·자세를 안
    # 매기므로 완료가 될 수 없고, 분모에 두면 진행률이 영영 100%에 못 닿는다 —
    # 실측으로 살아 있는 교정의 65%가 파편이다. **모수가 틀린 막대는 안 보는
    # 것만 못하다.** 분류가 없는 것은 남긴다(정하면 완형일 수 있다).
    scope = [r for r in rows if not data.is_fragment(r.get("cls"))]
    n_all = len(scope)
    n_named = sum(1 for r in scope if data.catalog_done(r))
    # `catalog_rows` 를 다시 부르지 않는다: 한 판을 통째로 다시 만드는 함수다.
    n_frag = len(rows) - n_all

    # **지운 것은 따로 본다** (P16 5.1). 카탈로그에서 지울 수 있게 됐으니
    # 되살릴 자리도 같은 화면에 있어야 한다 — 섞어서 내지는 않는다.
    #
    # **진행도는 위에서 이미 냈다.** 여기서 갈아 끼우는 것은 화면에 놓을 카드
    # 뿐이라 `n_all`·`n_named`·`n_frag` 는 통과분 기준으로 남는다 — 분모가 지운
    # 것으로 바뀌면 "모수가 틀린 막대" 가 된다(파편에서 이미 겪은 자리다).
    show_gone = request.GET.get("gone") == "1"
    if show_gone:
        rows = data.catalog_rows(slug, gone=True)

    # **검토 화면이 짚어 온 개체** (149). `?obj=<mask_key>&img=<이미지>` 로 오고
    # 열쇠는 118 이 반대 방향에서 쓰는 것과 같다.
    #
    # **찾은 자리로 데려가는 것까지가 이 기능이다.** 카드가 거르개에 걸려
    # 있거나(파편은 기본으로 감춘다) 다른 쪽에 있으면 화면은 **아무 일도 안 한
    # 것처럼 보인다** — 눌러서 왔는데 늘 보던 첫 판이 뜨면 사람은 링크가 고장
    # 났다고 읽는다. 그래서 감춘 것을 펴고 그 쪽으로 넘기며, **그렇게 했다고
    # 적는다.**
    hl = _highlight_arg(request)
    hl_row = _catalog_hl(rows, hl)
    hl_say = ""
    if hl and hl_row is None and not show_gone:
        # **지운 개체일 수 있다.** 그쪽은 화면이 아예 달라서(P16 5.1) 안 찾아
        # 보면 "없다" 고 말하게 된다. `catalog_rows` 는 한 판을 통째로 다시
        # 만드는 함수라 **못 찾았을 때만** 부른다.
        gone_rows = data.catalog_rows(slug, gone=True)
        hl_row = _catalog_hl(gone_rows, hl)
        if hl_row is not None:
            rows, show_gone = gone_rows, True
            hl_say = "오검출로 지운 개체입니다 — 「지운 것」 을 열었습니다."
    if hl and hl_row is None:
        # **왜 없는지 말한다.** 표시가 없기만 하면 사람은 이 화면을 훑으며
        # 그 개체를 계속 찾는다 (118 이 반대쪽에서 겪은 자리).
        hl_say = ("짚어 온 개체의 카드가 이 카탈로그에 없습니다 — 카탈로그는 "
                  "시야마다 판 하나만 봅니다(프레임에만 있는 개체는 안 나옵니다).")

    cls = request.GET.get("cls") or ""
    st = request.GET.get("st") or ""
    # **옛 주소를 받아 준다** (255). 동정 상태 셋은 `cls` 에 있다가 `st` 로
    # 옮겼다 — 적어 둔 링크가 "전체" 를 내면 안 된다.
    if cls in CATALOG_STATUS:
        if not st:
            st = cls
        cls = ""
    if st not in CATALOG_STATUS:
        st = ""
    # **파편은 기본으로 감춘다** (사용자 2026-08-11). 처음부터 다 내면 카드가
    # 파편으로 덮여 동정할 것이 안 보인다. 감추는 것은 화면일 뿐이라 진행도·
    # 개수는 그대로다.
    #
    # **파편 분류를 콕 집었으면 감추지 않는다** — 그 칩을 누르고 빈 화면을 보면
    # 사람은 자료가 없다고 읽는다. 「합성본에 없음」 도 같다(절반이 파편이다 ·
    # 226). **지운 것을 보는 화면에서도 안 감춘다** (P16) — 되살리러 온 사람에게
    # 지운 것의 절반을 감추면 "지웠는데 없다" 가 된다.
    frag_req = request.GET.get("frag") == "1"
    # **짚어 온 개체가 파편이면 펴 준다.** 안 펴면 눌러서 온 사람에게 빈 자리가
    # 보인다.
    if hl_row is not None and data.is_fragment(hl_row.get("cls")):
        frag_req = True
    show_frag = frag_req or show_gone or cls == "off_stack"

    # 찾는 것은 번호·종명·코멘트 셋이다. 번호를 통째로 붙여 넣는 쓰임이
    # 첫째이므로 부분 일치이고 대소문자를 안 가린다 (`catalog.parse` 와 같다).
    #
    # **멤버 아무 번호나 맞춘다** (P18 "공개·인용"). 번호는 판정 하나의 이름이라
    # 한 개체에 번호가 여럿이고, 묶기 전에 적어 둔 번호가 묶은 뒤에도 찾아져야
    # 한다 — 카드가 내보이는 앵커의 번호만 맞추면 나머지 번호로 찾아온 사람에게
    # "없다" 고 답하게 된다.
    q = (request.GET.get("q") or "").strip()
    low = q.lower()

    # **차례와 크기 범위** (265 · 사용자 2026-11-20). 범위는 거르개라 칩의 수에도
    # 걸리고, 차례는 거르개가 아니라 「모두 풀기」 가 안 건드린다.
    #
    # **슬라이더의 양 끝은 거르기 전의 카드에서 잡는다** — 건 뒤의 것에서 잡으면
    # 유형을 누를 때마다 눈금이 바뀌어 같은 자리의 손잡이가 다른 길이를 뜻한다.
    sort = request.GET.get("sort") or ""
    if sort not in CATALOG_SORTS:
        sort = ""
    lens = [v for v in (catalog_len(r) for r in rows) if v is not None]
    size_lo = math.floor(min(lens)) if lens else 0
    size_hi = math.ceil(max(lens)) if lens else 0
    lmin, lmax = _um_arg(request, "lmin"), _um_arg(request, "lmax")
    if lmin is not None and lmax is not None and lmin > lmax:
        lmin, lmax = lmax, lmin

    def size_ok(r):
        """범위를 걸었으면 **길이를 모르는 카드는 뺀다** — 범위 안인지 말할 수
        없는 것을 섞어 내면 "20~40 µm" 를 걸고 본 카드 중에 아닌 것이 낀다."""
        if lmin is None and lmax is None:
            return True
        v = catalog_len(r)
        return (v is not None and (lmin is None or v >= lmin)
                and (lmax is None or v <= lmax))

    def um_str(v):
        return "" if v is None else f"{v:g}"

    def q_ok(r):
        return (not q
                or low in r["catalog_no"].lower()
                or any(low in n.lower() for n in (r.get("member_nos") or []))
                or low in (r.get("species") or "").lower()
                or low in (r.get("note") or "").lower())

    # **학명** (344 · 사용자 2026-12-08 "개체 찾기가 너무 어렵다"). 검색칸도
    # 종명을 찾지만 **무엇이 적혀 있는지를 알아야** 칠 수 있다 — 이 카탈로그에
    # 적힌 이름을 속별로 늘어놓고 고르게 한다. 속 하나(`gen`)나 종 하나(`sp`).
    # 맞추는 것은 공백을 접고 대소문자를 안 가린 **온전한 이름**이다 —
    # 부분 일치면 `Eucampia antarctica` 를 고를 때 `var. recta` 까지 딸려 온다.
    sp = " ".join((request.GET.get("sp") or "").split())
    gen = "" if sp else " ".join((request.GET.get("gen") or "").split())

    def sp_ok(r):
        if not (sp or gen):
            return True
        name = species_key(r.get("species"))
        if sp:
            return name == sp.lower()
        return species_genus(name) == gen.lower()

    # 값을 하나 고르는 줄들 (`CATALOG_AXES`). 모르는 값은 안 건 것으로 읽는다
    ax, ax_pred = {}, {}
    for name, (_label, opts) in CATALOG_AXES.items():
        v = request.GET.get(name) or ""
        pred = next((p for k, _t, p in opts if k == v), None)
        ax[name] = v if pred else ""
        ax_pred[name] = pred
    # **지운 것은 산출표가 세지 않는다** — 그 화면에서는 이 줄이 뜻이 없다
    if show_gone:
        ax["scope"], ax_pred["scope"] = "", None
    else:
        from . import tally
        sl0 = Slide.objects.select_related("sample__locality").filter(slug=slug).first()
        in_tally = tally.scope_keys(sl0) if sl0 else {}
        for r in rows:
            r["tally_scope"] = next(
                (in_tally[k] for k in r["member_keys"] if k in in_tally), "")

    def ax_ok(r, skip=()):
        return all(p is None or name in skip or p(r)
                   for name, p in ax_pred.items())

    def st_ok(r, key=None):
        key = st if key is None else key
        return not key or bool(CATALOG_STATUS[key][1](r))

    def cls_ok(r, key=None, show=None):
        """유형 축. 파편을 감추는 것까지 여기서 본다 — 칩의 수와 카드의 수가
        같은 식에서 나와야 "12" 를 눌렀는데 9장이 놓이는 일이 없다."""
        key = cls if key is None else key
        show = show_frag if show is None else show
        frag = data.is_fragment(r.get("cls"))
        if key in data.CLASSES:
            return r.get("cls") == key
        hide = frag and not (show or key == "off_stack")
        members = data.group_members(key)
        if members is not None:
            # 묶음(원통상) — 안의 분류를 함께 낸다 (224)
            return r.get("cls") in members and not hide
        if key in CATALOG_FILTERS:
            return bool(CATALOG_FILTERS[key][1](r)) and not hide
        return not hide

    # **칩의 수는 다른 축과 검색을 건 채로 센다** — 눌렀을 때 놓일 카드의 수다.
    # 수가 0 인 유형은 칩을 안 놓는다(이 슬라이드에 없는 속까지 늘어놓던 것이
    # 줄을 길게 만들었다). 지금 골라 둔 것은 0 이어도 놓는다 — 안 놓으면 풀
    # 자리가 없다.
    pool_0 = [r for r in rows if q_ok(r) and st_ok(r) and size_ok(r) and sp_ok(r)]
    pool_t = [r for r in pool_0 if ax_ok(r)]
    # 다른 유형으로 옮기면 Eucampia 줄은 풀린다 — 칩의 수도 푼 채로 센다
    pool_e = [r for r in pool_0 if ax_ok(r, skip=EUC_AXES)]
    pool_s = [r for r in rows if q_ok(r) and cls_ok(r) and size_ok(r) and sp_ok(r)
              and ax_ok(r)]
    # 학명 목록의 수는 학명 말고 다른 것을 다 건 채로 센다
    pool_n = [r for r in rows if q_ok(r) and st_ok(r) and cls_ok(r) and size_ok(r)
              and ax_ok(r)]

    def n_cls(key):
        pool = pool_t if key == data.EUCAMPIA_CLS else pool_e
        return sum(1 for r in pool if cls_ok(r, key))

    # 감춘 파편의 수 — **"없다" 와 "감췄다" 는 다르다.** 지금 건 거르개 안에서 센다
    # 유형 하나를 콕 집었을 때는 「전체」 로 돌아갔을 때의 수를 적는다 — 그
    # 유형 안에는 파편이 없어(또는 전부 파편이라) 늘 0 이 된다.
    _fk = "" if cls in data.CLASSES else cls
    f_frag_n = sum(1 for r in pool_t if data.is_fragment(r.get("cls"))
                   and cls_ok(r, _fk, show=True))

    def href(**over):
        """지금 건 것에서 하나만 바꾼 주소. 쪽은 처음으로 돌아간다."""
        cur = {"cls": cls, "st": st, "q": q,
               "frag": "1" if frag_req else "", "gone": "1" if show_gone else "",
               "sort": sort, "lmin": um_str(lmin), "lmax": um_str(lmax),
               "sp": sp, "gen": gen, **ax}
        cur.update(over)
        if cur["cls"] != cls and cur["cls"] != data.EUCAMPIA_CLS:
            cur.update({k: "" for k in EUC_AXES})
        qd = {k: v for k, v in cur.items() if v}
        return "?" + urlencode(qd, safe=":")

    def chip(key, label, n, **extra):
        return dict({"key": key, "label": label, "n": n, "on": cls == key,
                     "href": href(cls="" if cls == key else key)}, **extra)

    whole, frags = [], []
    for d in data.class_list():
        if d.get("group_first"):
            g = d["group_first"]
            n = n_cls(g["key"])
            if n or cls == g["key"]:
                whole.append(chip(g["key"], g["label"], n, grp=True))
        n = n_cls(d["key"])
        if n or cls == d["key"]:
            (whole if d["counted"] else frags).append(
                chip(d["key"], d["label"], n, sub=bool(d["group"])))
    cleanup = [chip(k, v[0], n_cls(k)) for k, v in CATALOG_FILTERS.items()]
    status = [{"key": k, "label": v[0], "on": st == k,
               "n": sum(1 for r in pool_s if st_ok(r, k)),
               "href": href(st="" if st == k else k)}
              for k, v in CATALOG_STATUS.items()]

    def axis(name):
        label, opts = CATALOG_AXES[name]
        pool = [r for r in pool_0 if cls_ok(r) and ax_ok(r, skip=(name,))]
        return {"label": label, "chips": [
            {"key": k, "label": t, "on": ax[name] == k,
             "n": sum(1 for r in pool if p(r)),
             "href": href(**{name: "" if ax[name] == k else k})}
            for k, t, p in opts]}

    f_axes = {name: axis(name) for name in CATALOG_AXES
              if not (name == "scope" and show_gone)
              and (name not in EUC_AXES or cls == data.EUCAMPIA_CLS or ax[name])}

    f_species = _species_options(pool_n, sp, gen, href)

    # 범위 밖이라 빠진 카드의 수 — "없다" 와 "걸렀다" 는 다르다
    n_size_out = sum(1 for r in rows
                     if q_ok(r) and st_ok(r) and cls_ok(r) and sp_ok(r)
                     and ax_ok(r) and not size_ok(r))
    rows = [r for r in rows
            if q_ok(r) and st_ok(r) and cls_ok(r) and size_ok(r) and sp_ok(r)
            and ax_ok(r)]
    if sort:
        # 안정 정렬이라 길이가 같으면 번호 차례가 남는다. **모르는 것은 끝이다** —
        # 0 으로 치면 「짧은 것부터」 에서 맨 앞을 차지한다
        desc = CATALOG_SORTS[sort][1]
        known = [r for r in rows if catalog_len(r) is not None]
        known.sort(key=catalog_len, reverse=desc)
        rows = known + [r for r in rows if catalog_len(r) is None]

    for r in rows:
        # 묶었으면 가장 큰 프레임을 그린다 — 번호는 그대로다 (`link_mains`).
        view = r.get("view") or r
        # **세워서 자른다** — 크롭 갤러리와 같다(`crops`). 방향이 통일돼야 형태를
        # 나란히 비교할 수 있고, 동정은 그 비교로 한다. 축 비율이 1에 가까우면
        # 안 돌린다(굳이 보간으로 흐릴 이유가 없다 — `crop_geometry`).
        geo = data.crop_geometry(view, rotate=True)
        r["src_rel"] = view.get("rel") or r["image_rel"]
        r["src_bbox"] = view.get("bbox_xywh") or r["bbox_xywh"]
        r["rot"], r["out"] = (geo["rot"], geo["out"]) if geo else (0, "")
        if geo:
            r["sb"] = data.scalebar_for(geo["out_w"], r.get("um_per_pixel") or 0)

    total = len(rows)
    try:
        offset = max(0, int(request.GET.get("offset", 0)))
    except ValueError:
        offset = 0
    # **그 카드가 있는 쪽을 연다.** 한 판에 120장이라 개체가 셋째 쪽에 있으면
    # 첫 판만 보고 "없다" 가 된다.
    #
    # **거르개까지 풀지는 않는다** — 사람이 걸어 둔 것을 링크가 걷으면 지금
    # 보고 있던 자리를 잃는다. 대신 걸렸다고 적는다.
    if hl_row is not None:
        # **값이 아니라 그 행 자체로 찾는다** — 행에 리스트가 매달려 있어
        # `==` 는 깊이 비교가 된다.
        idx = next((i for i, r in enumerate(rows) if r is hl_row), -1)
        if idx < 0:
            hl_row = None
            hl_say = ("짚어 온 개체가 지금 걸어 둔 거르개에 걸려 안 보입니다 — "
                      "거르개를 지우면 나옵니다.")
        else:
            offset = (idx // CATALOG_PER_PAGE) * CATALOG_PER_PAGE
    page = rows[offset:offset + CATALOG_PER_PAGE]

    def page_url(off):
        qd = {"offset": off}
        if cls:
            qd["cls"] = cls
        if st:
            qd["st"] = st
        if q:
            qd["q"] = q
        # 쪽을 넘기면서 차례·범위가 풀리면 앞 쪽에서 본 카드가 다시 나온다
        if sort:
            qd["sort"] = sort
        if lmin is not None:
            qd["lmin"] = um_str(lmin)
        if lmax is not None:
            qd["lmax"] = um_str(lmax)
        if sp:
            qd["sp"] = sp
        if gen:
            qd["gen"] = gen
        qd.update({k: v for k, v in ax.items() if v})
        # 다음 쪽으로 넘어가면서 파편이 도로 감춰지면 안 된다 — 사람은 켠 것이
        # 꺼진 줄 모르고 개체가 사라졌다고 읽는다.
        if show_frag:
            qd["frag"] = "1"
        # 지운 것을 보다가 다음 쪽으로 넘어가면 통과분으로 돌아가면 안 된다 —
        # 파편 체크박스와 같은 이유다.
        if show_gone:
            qd["gone"] = "1"
        return f"?{urlencode(qd)}"

    # **이미 적힌 종명이 도감의 어느 자리인가** (149). 카드에 `도판` 을 놓으려면
    # 이것이 있어야 하는데, **카드마다 물으면 한 판에 질의가 120번 난다** (105 —
    # 카탈로그가 이미 그렇게 느렸던 자리다). 한 번만 묻고 나눠 준다.
    #
    # **화면에 놓을 카드에만 건다.** 거른 뒤의 `rows` 전체에 걸면 안 보이는
    # 카드까지 묻는다.
    atlas_hits = data.atlas_for_names(r.get("species") or "" for r in page)
    for r in page:
        r["atlas_hit"] = atlas_hits.get((r.get("species") or "").strip().lower())

    # **왜 못 적는가를 화면이 말한다.** 잠가 놓고 이유를 안 적으면 사람이 같은
    # 일을 몇 번이고 다시 한다 (063).
    batch = data.review_batch_info()
    # **왜 이만큼만 나오는가를 말한다** (P18). 카드가 개체 단위가 되면서
    # **검토 안 한 시야는 카드가 없다** — 개체는 사람이 손대기 전까지 없고,
    # 완료를 누르면 그 시야의 남은 마스크가 전부 개체가 된다(`confirm_kept`).
    #
    # **조용히 줄면 자료가 사라진 것으로 읽힌다.** 파편을 감출 때 몇 개를
    # 감췄는지 적는 것과 같은 줄이다.
    n_vp = Viewpoint.objects.filter(slide__slug=slug).count()
    # 시야마다 **그 주 묶음에서** 끝냈는가로 센다(P32) — 카드가 시야마다의 주
    # 묶음으로 나오므로 세는 것도 같아야 한다
    sl = Slide.objects.filter(slug=slug).first()
    n_done = len(data.done_viewpoints(slide=sl)) if sl else 0

    if batch is None:
        blocked = ("검토할 묶음이 정해져 있지 않아 개체가 하나도 안 보입니다 — "
                   "시스템 설정 · 운영에서 고르세요.")
    elif not batch["code"]:
        blocked = (f"묶음 \"{batch['label']}\" 의 카탈로그 코드가 비어 있어 "
                   f"번호를 만들 수 없습니다 — 시스템 설정 · 운영에서 채우세요.")
    else:
        blocked = data.review_blocked(
            Slide.objects.filter(slug=slug).first())

    return render(request, "viewer/catalog.html", {
        "slug": slug,
        "label": label,
        # **오프라인 동정기를 여기서 꺼낸다** (사용자 2026-09-07). 동정하는
        # 화면에서 동정 도구를 꺼낸다 — 다른 화면으로 가서 슬라이드를 다시
        # 고르게 하면 방금 보던 것과 다른 것을 꺼내는 자리가 생긴다.
        #
        # **자동 처리 중에는 안 놓는다** — 그때 꺼낸 파일로 동정해 봐야 반입이
        # 막힌다.
        "off": (None if blocked else
                offline_pick_ctx(Slide.objects.filter(slug=slug).first(),
                                 "catalog")),
        "rows": page,
        "batch": batch,
        "review_batch": (batch or {}).get("label", ""),
        "blocked": blocked,
        "readonly": bool(blocked),
        "cls": cls,
        "st": st,
        # 거르개 줄 (255) — 주소는 여기서 만들어 내려보낸다. 템플릿이 칩마다
        # 질의 문자열을 손으로 이어 붙이던 자리가 일곱이었다
        "f_whole": whole,
        "f_frags": frags,
        "f_status": status,
        "f_cleanup": cleanup,
        "f_cleanup_open": cls in CATALOG_FILTERS,
        "f_all": {"n": n_cls(""), "href": href(cls="")},
        "f_axes": f_axes,
        "ax_on": [(k, v) for k, v in ax.items() if v],
        "f_any": bool(cls or st or q or sp or gen or any(ax.values())
                      or lmin is not None or lmax is not None),
        "f_clear": href(cls="", st="", q="", lmin="", lmax="", sp="", gen="",
                        **{k: "" for k in CATALOG_AXES}),
        # 학명 (344)
        "f_species": f_species,
        "sp": sp,
        "gen": gen,
        # 차례·크기 범위 (265)
        "sort": sort,
        "f_sorts": ([{"label": "번호 차례", "on": not sort, "href": href(sort="")}]
                    + [{"label": v[0], "on": sort == k, "href": href(sort=k)}
                       for k, v in CATALOG_SORTS.items()]),
        "size": {
            "lo": size_lo, "hi": size_hi,
            # 손잡이의 자리 — 눈금 밖으로 건 값은 끝에 붙인다(주소의 값은 그대로)
            "a": min(max(lmin if lmin is not None else size_lo, size_lo), size_hi),
            "b": min(max(lmax if lmax is not None else size_hi, size_lo), size_hi),
            "lmin": um_str(lmin), "lmax": um_str(lmax),
            "on": lmin is not None or lmax is not None,
            "base": href(lmin="", lmax=""),
            "n_out": n_size_out,
        },
        "frag_href": href(frag="" if frag_req else "1"),
        "frag_locked": show_gone or cls == "off_stack",
        "frag_on": frag_req,
        "f_frag_n": f_frag_n,
        "gone_href": href(gone="" if show_gone else "1"),
        "q_clear": href(q=""),
        "q": q,
        "show_frag": show_frag,
        "n_frag": n_frag,
        "show_gone": show_gone,
        # **등급·자세는 완형에만 매긴다.** 어느 분류가 완형인지를 화면이 알아야
        # 카드가 두 칸을 감추고, 유형을 파편으로 바꿀 때 물어볼 수 있다.
        # 서버는 `data.check_grade_pose` 가 다시 검사한다 — 화면에서 막는 것은
        # 막는 것이 아니다(063).
        "n_vp": n_vp,
        "n_done": n_done,
        "counted_keys": [r["key"] for r in data.counted_classes()],
        "grades": DiatomObject.GRADE,
        "poses": DiatomObject.POSE,
        "valve_positions": DiatomObject.VALVE_POS,
        "varieties": data.EUCAMPIA_VARIETIES,
        "species_seen": data.species_seen(),
        # 짚어 온 개체 (149). 카드 하나에 표시가 붙고, 못 찾았으면 왜 없는지가
        # `hl_say` 에 있다 — 아무 말 없이 표시만 없으면 사람이 계속 찾는다.
        "hl_key": (hl_row or {}).get("key", ""),
        "hl_image": (hl_row or {}).get("image_id", "") or "",
        "hl_say": hl_say,
        "n_all": n_all,
        "n_named": n_named,
        "n_left": n_all - n_named,
        "pct": round(100 * n_named / n_all) if n_all else 0,
        "total": total,
        "shown_from": offset + 1 if page else 0,
        "shown_to": offset + len(page),
        "per_page": CATALOG_PER_PAGE,
        "prev_url": page_url(max(0, offset - CATALOG_PER_PAGE)) if offset else None,
        "next_url": (page_url(offset + CATALOG_PER_PAGE)
                     if offset + CATALOG_PER_PAGE < total else None),
    })


def _catalog_fields(src, *, with_note=True):
    """카드가 보낸 칸들을 고른다. **`None` 은 안 고친다, `""` 는 비운다.**

    둘을 같이 다루면 화면이 안 보내는 칸을 저장이 지운다 — `drawn` 과 같은 규칙.
    문자열이 아닌 값은 `ValueError` 다(부르는 쪽이 400 으로 낸다).

    **일괄에는 코멘트가 없다** (P16 3.3). 같은 글을 여러 개체에 붙이는 것은
    *이 규조각을 두고 하는 말* (0036)이라는 그 칸의 뜻과 어긋난다.
    """
    def text(name, limit):
        v = src.get(name)
        if v is None:
            return None                      # **안 고친다** (빈 것과 다르다)
        if not isinstance(v, str):
            raise ValueError(name)
        return v[:limit]

    fields = {"species": text("species", data.SPECIES_MAX),
              "cls": text("cls", 32),
              # 값이 셋뿐이라 자르는 길이가 뜻이 없다 — 모르는 값은
              # `check_grade_pose` 가 `ValueError` 로 물린다(409).
              "grade": text("grade", 8),
              "pose": text("pose", 16),
              "valve_pos": text("valve_pos", 16)}
    if with_note:
        fields["note"] = text("note", NOTE_MAX)
    return fields


@require_POST
def save_catalog(request, slug):
    """카드 한 장을 저장한다. **개체 하나만 고친다** (`data.save_catalog_entry`).

    `/review` 처럼 범위를 갈아치우지 않으므로 017·027·053 계열의 사고가
    구조적으로 안 생긴다. 그래도 짚는 것은 그때와 같은 방식이다 —
    **`(slug, gid)` 로 시야를, id 로 이미지를** 짚고 서버가 다시 확인한다.

    문이 넷이다 (`act` · P16 5절). **주소를 늘리지 않는다** — 짚는 방식과 막는
    검사가 완전히 같아서, 주소로 가르면 같은 검사를 네 벌 적게 된다.

    | `act` | 무엇을 | 어느 층에 |
    |---|---|---|
    | `save`(기본) | 종명·유형·등급·자세·코멘트 | 개체 (`DiatomObject`) |
    | `remove`·`restore` | 오검출로 지우기·되돌리기 | `(이미지, 묶음, mask_key)` |
    | `bulk` | 고른 카드들에 넷을 한 번에 | 개체 — 하나씩 저장한다 |

    **`remove` 를 `save` 와 한 payload 에 안 싣는다** (116). 층이 다른 것을 한
    요청으로 보내면 한쪽을 고르는 일이 다른 쪽까지 갈아치운다.
    """
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return HttpResponseBadRequest("bad json")

    act = payload.get("act") or "save"
    if act == "bulk":
        return _save_catalog_bulk(slug, payload)
    if act not in ("save", "remove", "restore"):
        return HttpResponseBadRequest("bad act")

    try:
        gid = int(payload.get("gid"))
        image_id = int(payload.get("image"))
    except (TypeError, ValueError):
        return HttpResponseBadRequest("bad gid/image")

    vp, why = data.find_viewpoint(slug=slug, gid=gid)
    if vp is None:
        return JsonResponse({"ok": False, "error": why}, status=409)

    blocked = data.review_blocked(vp.slide)
    if blocked:
        return JsonResponse({"ok": False, "error": blocked}, status=409)

    if act in ("remove", "restore"):
        try:
            saved = data.set_catalog_removed(vp, image_id, payload.get("key"),
                                             act == "remove")
        except ValueError as e:
            return JsonResponse({"ok": False, "error": str(e)}, status=409)
        return JsonResponse({"ok": True, **saved})

    try:
        fields = _catalog_fields(payload)
    except ValueError:
        return HttpResponseBadRequest("bad field")

    try:
        saved = data.save_catalog_entry(vp, image_id, payload.get("key"),
                                        **fields)
    except ValueError as e:
        return JsonResponse({"ok": False, "error": str(e)}, status=409)
    return JsonResponse({"ok": True, **saved})


def _save_catalog_bulk(slug, payload):
    """고른 카드들에 같은 값을 넣는다 (P16 5.2).

        {"act": "bulk",
         "items": [{"gid": 3, "image": 12, "key": "10_10_50_50"}, …],
         "fields": {"cls": "diatom", "grade": "A"}}

    **한 트랜잭션으로 묶지 않는다.** 40장 중 하나가 409 면 나머지 39장의 저장까지
    되돌아가고, 사람은 무엇이 걸렸는지 모른 채 전부 다시 한다. **개체마다
    `save_catalog_entry` 를 부른다** — 저장하는 규칙이 둘이 되지 않는다.

    **결과를 항목마다 돌려준다.** "N장 중 M장 저장됨" 한 줄로 끝내면 화면이
    실패한 카드를 짚어 주지 못한다 (063 — 못 한 것은 오류로 말한다).
    """
    items = payload.get("items")
    if not isinstance(items, list) or not items:
        return HttpResponseBadRequest("no items")
    # 한 판에 놓이는 카드 수가 상한이다 — 화면에 없는 것을 고를 수는 없다.
    if len(items) > CATALOG_PER_PAGE:
        return HttpResponseBadRequest("too many items")

    try:
        fields = _catalog_fields(payload.get("fields") or {}, with_note=False)
    except ValueError:
        return HttpResponseBadRequest("bad field")
    if all(v is None for v in fields.values()):
        return HttpResponseBadRequest("no fields")

    results, n_ok = [], 0
    # **막는 검사는 슬라이드마다 한 번이다** (105 — 같은 값을 되묻지 말 것).
    blocked, seen = None, {}
    for it in items:
        if not isinstance(it, dict):
            results.append({"ok": False, "error": "항목이 객체가 아니다"})
            continue
        try:
            gid = int(it.get("gid"))
            image_id = int(it.get("image"))
        except (TypeError, ValueError):
            results.append({"ok": False, "error": "gid·image 가 없다"})
            continue
        here = {"gid": gid, "image": image_id, "key": it.get("key")}

        if gid not in seen:
            seen[gid] = data.find_viewpoint(slug=slug, gid=gid)
        vp, why = seen[gid]
        if vp is None:
            results.append({**here, "ok": False, "error": why})
            continue
        if blocked is None:
            blocked = data.review_blocked(vp.slide) or ""
        if blocked:
            return JsonResponse({"ok": False, "error": blocked}, status=409)

        try:
            saved = data.save_catalog_entry(vp, image_id, it.get("key"),
                                            **fields)
        except ValueError as e:
            results.append({**here, "ok": False, "error": str(e)})
            continue
        results.append({**here, "ok": True, **saved})
        n_ok += 1

    return JsonResponse({"ok": True, "n_ok": n_ok, "n": len(items),
                         "results": results})


def crop(request):
    """
    ?p=<DATA_ROOT 기준 상대경로>&b=<x,y,w,h>&w=<출력 폭>

    검출 개체 하나만 잘라 낸다. 데이터셋 하나에 개체가 800~1,100개라 매번
    자르면 갤러리가 못 쓸 정도로 느려지므로 축소본과 같은 방식으로 캐시한다.
    """
    path = data.safe_image_path(request.GET.get("p", ""))
    if path is None:
        raise Http404("image not found or outside allowed dirs")

    try:
        box = [int(round(float(v))) for v in request.GET.get("b", "").split(",")]
    except ValueError:
        return HttpResponseBadRequest("bad bbox")
    if len(box) != 4 or box[2] <= 0 or box[3] <= 0:
        return HttpResponseBadRequest("bad bbox")

    try:
        width = max(32, min(int(request.GET.get("w", 200)), 512))
    except ValueError:
        return HttpResponseBadRequest("bad width")

    # pad=0 이면 넘겨받은 box 를 그대로 자른다. 마스크를 겹쳐 그리는 쪽에서는
    # 잘린 범위를 정확히 알아야 폴리곤을 맞출 수 있으므로 여백을 직접 계산한다.
    raw_pad = request.GET.get("pad")
    try:
        pad = None if raw_pad is None else max(0, min(int(raw_pad), 512))
    except ValueError:
        return HttpResponseBadRequest("bad pad")

    # rot/out: 개체를 세워서 보여줄 때 쓴다(장축을 세로로). 회전량과 결과 크기는
    # 폴리곤을 가진 쪽(crops 뷰)이 계산해 넘긴다 — 여기서는 마스크가 없다.
    rot = request.GET.get("rot")
    size = request.GET.get("out")
    try:
        rot = None if rot is None else max(-180.0, min(float(rot), 180.0))
        if size is not None:
            ow, oh = (int(v) for v in size.split(","))
            if not (0 < ow <= 4096 and 0 < oh <= 4096):
                raise ValueError("out")
            size = (ow, oh)
    except ValueError:
        return HttpResponseBadRequest("bad rot/out")

    if rot is not None and size is not None:
        out = _upright_thumb(path, box, width, rot, size)
    else:
        out = _crop_thumb(path, box, width, pad)
    if out is None:
        raise Http404("cannot crop")
    return _jpeg(request, out)


def _upright_thumb(path, box, width, rot, size):
    """개체를 세워서 잘라 낸 축소본. 장축이 세로가 된다.

    한 번의 affine 변환으로 회전과 자르기를 함께 한다 — 잘라서 돌리면 모서리가
    비고 두 번 보간하게 된다. 회전 규약은 data.rotated_extent() 와 같아야 한다
    (같은 회전행렬을 쓰고, PIL 에는 그 역변환을 넘긴다).
    """
    from PIL import Image

    x, y, w, h = box
    # out 은 여백까지 포함한 최종 크기다(data.crop_geometry 가 정한다) — 여기서
    # 여백을 더하면 몇 µm 폭인지 알 수 없어 스케일바를 그릴 수 없다.
    ow, oh = size

    stat = path.stat()
    key = f"up|{path}|{stat.st_mtime_ns}|{x},{y},{w},{h}|{rot:.2f}|{ow}x{oh}|{width}"
    name = hashlib.sha1(key.encode()).hexdigest()[:20] + ".jpg"
    cache_dir = settings.THUMB_CACHE
    out = cache_dir / name
    if out.exists():
        return out

    rad = math.radians(rot)
    cos, sin = math.cos(rad), math.sin(rad)
    scx, scy = x + w / 2.0, y + h / 2.0        # 원본에서 개체 중심
    ocx, ocy = ow / 2.0, oh / 2.0              # 결과에서의 중심

    # PIL 의 AFFINE 은 결과 -> 원본 사상을 받는다. 회전의 역행렬이다.
    a1, b1 = cos, sin
    d1, e1 = -sin, cos
    c1 = scx - (a1 * ocx + b1 * ocy)
    f1 = scy - (d1 * ocx + e1 * ocy)

    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        with Image.open(path) as img:
            img = img.convert("RGB")
            piece = img.transform((ow, oh), Image.AFFINE, (a1, b1, c1, d1, e1, f1),
                                  resample=Image.BICUBIC)
            piece.thumbnail((width, width), Image.LANCZOS)
            tmp = out.with_suffix(".tmp")
            piece.save(tmp, "JPEG", quality=84)
            tmp.replace(out)
    except OSError:
        return None
    return out


# 축소본은 늘 JPEG 이지만(`_thumbnail` 이 그렇게 굽는다) **원본은 아니다** —
# 도감 도판이 PNG 로 들어왔다 (129). 확장자로 정한다.
_CTYPE = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}


def _jpeg(request, path):
    """이미지 응답. v= (원본 mtime) 가 붙은 주소면 영구 캐시를 허용한다.

    주소에 mtime 이 들어 있으므로 그림이 바뀌면 주소가 바뀐다 — 옛 그림을
    붙잡고 있을 수가 없다. v= 없이 들어온 주소는 캐시를 막는다.
    """
    ctype = _CTYPE.get(path.suffix.lower(), "image/jpeg")
    resp = FileResponse(path.open("rb"), content_type=ctype)
    if request.GET.get("v"):
        resp["Cache-Control"] = "public, max-age=31536000, immutable"
    else:
        resp["Cache-Control"] = "no-cache"
    return resp


def _crop_thumb(path, box, width, pad=None):
    """잘라낸 축소본 경로. 원본 mtime 이 바뀌면 자동으로 다시 만든다."""
    from PIL import Image

    x, y, w, h = box
    stat = path.stat()
    key = f"crop|{path}|{stat.st_mtime_ns}|{x},{y},{w},{h}|{width}|{pad}"
    name = hashlib.sha1(key.encode()).hexdigest()[:20] + ".jpg"
    cache_dir = settings.THUMB_CACHE
    out = cache_dir / name
    if out.exists():
        return out

    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        with Image.open(path) as img:
            img = img.convert("RGB")
            # 개체가 테두리에 딱 붙으면 형태를 판단하기 어렵다. 조금 넓게 잡는다.
            if pad is None:
                pad = max(4, round(0.08 * max(w, h)))
            left = max(0, x - pad)
            top = max(0, y - pad)
            right = min(img.width, x + w + pad)
            bottom = min(img.height, y + h + pad)
            if right <= left or bottom <= top:
                return None
            piece = img.crop((left, top, right, bottom))
            # 가로세로 어느 쪽도 width 를 넘지 않게 — 봉상은 아주 납작하다.
            piece.thumbnail((width, width), Image.LANCZOS)
            tmp = out.with_suffix(".tmp")
            piece.save(tmp, "JPEG", quality=84)
            tmp.replace(out)
    except OSError:
        return None
    return out


# 정식 다권 도감. 나머지는 전부 논문·보고서에서 도판만 뗀 발췌본이다 —
# **파일이나 DB 어디에도 이 구분을 담을 자리가 없다**(`atlas.py` 는 "파일이
# 자료" 원칙이라 사람의 판단을 안 담고, `Atlas` 모델도 분류 칼럼이 없다).
# 어느 파서가 만들었는지도 못 믿는다 — `east-antarctic` 은 `parse_atlas.py`
# 의 `ATLASES` 목록에 있지만 title 자체가 "도판집" 이고 논문류다. 그래서
# 사람이 정한 값을 화면 표시용으로만 여기 못 박는다.
_BOOK_ATLAS_CODES = {"korean", "schmidt"}


def atlas_index(request, works=False):
    """도감 — 첫 화면은 **모든 종의 바둑판**(368), 찾으면 문헌마다의 항목이다
    (P15 §6 · 129 · 131). `works` 면 도판집 목록이다(`atlas_works`).

    **두 자료가 한 화면에 있고 서로 안 매달린다.** 글자(`AtlasEntry`)는 DB 에서
    오고 도판은 파일에서 온다(`viewer/atlas.py`). 반입 전이면 검색만 비고,
    도판을 안 구웠으면 카드만 빈다 — 한쪽이 없다고 다른 쪽이 안 뜨지 않는다.
    """
    q = (request.GET.get("q") or "").strip()
    genus = (request.GET.get("genus") or "").strip()
    # **도감·권역·시대는 여럿을 고른다** (346 · 사용자 2026-12-09). 주소에서
    # 반복 칸이다(`area=antarctic&area=natlantic`). 같은 칸 안에서는 어느
    # 하나라도, 칸끼리는 둘 다 맞는 것이다(`atlas.scope_keys`). 시대는 그
    # 논문이 다루는 범위의 가장 오래된 쪽이다(`atlas.PERIODS` · 343·345).
    atlas_keys, areas, eras = _atlas_picks(request.GET)
    try:
        offset = max(0, int(request.GET.get("offset", 0)))
    except ValueError:
        offset = 0

    plates = atlas_mod.atlases()
    # **권역은 검색이 아니라 보는 자리다** (196). 권역만 고른 채로는 카드
    # 목록이 그 권역으로 좁혀질 뿐 결과 화면으로 안 넘어간다 — 사람이 청한
    # 것이 "한국·남극·전역으로 구분해서 보는 것" 이다.
    searched = bool(q or atlas_keys or genus)
    if not searched and not works:
        # 첫 화면 (368). 거르기는 화면이 한다 — 주소의 `area`·`era` 도 거기서 읽는다
        return render(request, "viewer/atlas_home.html",
                      {"totals": taxa.totals(), **_taxa_picks()})
    books = data.atlas_list()
    if areas or eras:
        # 도감 칩도 그 권역·시대 것만 — 범위 밖의 도감을 고를 문이 애초에
        # 없게. 주소로 들고 온 것은 남긴다(고른 것이 칩에서 사라지면 무엇으로
        # 걸렀는지가 안 보인다).
        keys = set(atlas_mod.scope_keys(areas, eras)) | set(atlas_keys)
        books = [b for b in books if b["key"] in keys]
    ctx = {
        "atlases": plates,
        "atlas_keys": atlas_keys, "areas": areas, "eras": eras,
        # 모르는 값이면 그 값으로는 아무것도 안 걸린다. 조용히 넘기면 거르개가
        # 죽은 것을 모른다 — 화면이 말한다.
        "area_unknown": [a for a in areas if a not in atlas_mod.AREA_LABEL],
        "era_unknown": [e for e in eras if e not in atlas_mod.PERIOD_LABEL],
        "area_groups": _atlas_area_groups(plates, areas, eras),
        # 굽는 중일 수 있다. **몇 쪽 중 몇 쪽인지 화면이 말한다** — 안 말하면
        # 덜 구운 상태를 "원본이 그만큼" 으로 읽는다.
        "partial": [a for a in plates if a["partial"]],
        "books": books,
        "searched": searched,
        "genera": data.atlas_genera(atlas_keys, areas, eras),
        "q": q, "genus": genus,
    }
    if searched:
        ctx.update(data.atlas_search(q, atlas_keys, genus, offset, area=areas,
                                     era=eras))
        base = reverse("atlas")
        keep = _atlas_qs(q, atlas_keys, genus, areas, eras)
        for name, off in (("prev_url", ctx["prev_offset"]),
                          ("next_url", ctx["next_offset"])):
            ctx[name] = (f"{base}?{urlencode(keep + [('offset', off)])}"
                         if off is not None else None)
        # 칩 주소는 `offset` 을 안 들고 간다 — 거르는 것을 바꾸면 결과가
        # 달라지는데 옛 페이지 번호를 그대로 쓰면 빈 화면이 나온다.
        ctx["chip_base"] = base
        ctx["keep_q"] = q
    # **거르개 주소는 화면이 아니라 여기서 만든다** (141). 다섯(`q`·`atlas`·
    # `genus`·`area`·`era`)이 서로 살아남아야 하는데 템플릿에서 이어 붙이면
    # 자리마다 빠뜨리는 것이 달라진다 — 실제로 도감 칩이 `genus` 를 떨어뜨리고
    # 있었다. 거른 것을 **하나씩 지울 수 있어야** 한다.
    ctx.update(_atlas_chips(q, atlas_keys, genus, areas, ctx["books"], eras))
    if searched:
        # 걸린 종 (368)
        ctx["taxa"] = (taxa.match(q, genus, area=areas, era=eras,
                                  atlas_key=atlas_keys) if q or genus else None)
    ctx.update(_taxa_picks())
    return render(request, "viewer/atlas.html", ctx)


def atlas_works(request):
    """도판집 목록 — 권역·시대로 묶은 도감 카드 (196 · 343). 첫 화면이 종
    바둑판이 되면서 제 주소를 받았다 (368)."""
    return atlas_index(request, works=True)


def _atlas_picks(get):
    """주소의 `atlas`·`area`·`era` → 코드 목록 셋 (346). 반복 칸이다.

    권역·시대는 **정해 둔 차례로** 세운다(`AREAS`·`PERIODS` · 모르는 것은 끝에)
    — 누른 차례가 주소에 남으면 같은 거르개가 주소 둘이 된다. 도감은 들어온
    차례다(차례를 정할 표가 따로 없다)."""
    def ordered(vals, table):
        rank = {c: i for i, (c, _) in enumerate(table)}
        return sorted(vals, key=lambda c: rank.get(c, len(rank)))
    return (atlas_mod.codes(get.getlist("atlas")),
            ordered(atlas_mod.codes(get.getlist("area")), atlas_mod.AREAS),
            ordered(atlas_mod.codes(get.getlist("era")), atlas_mod.PERIODS))


def _atlas_qs(q, atlas_keys, genus, areas, eras) -> list:
    """거르개 → 주소의 `(이름, 값)` 쌍. 반복 칸이라 사전이 아니라 쌍이다."""
    out = [("q", q)] if q else []
    out += [("atlas", k) for k in atlas_keys]
    out += [("genus", genus)] if genus else []
    out += [("area", a) for a in areas]
    out += [("era", e) for e in eras]
    return out


def atlas_compare(request):
    """도감 종 2~5개를 나란히 (238). **읽기만 한다.**

    고른 종은 주소의 `e`(반복)에 실린다 — `<도감>:<표제어>` 이고 준 차례가
    칸의 차례다. 새로고침해도 공유해도 같은 비교가 열린다. 바둑판 보기의
    고르기 칸이 여기로 보낸다. 하나만 남으면 비교가 아니지만 화면은 그대로
    낸다 — 칸을 빼다 하나가 남았을 때 빈 화면으로 튕기면 무엇이 있었는지를
    잃는다. 다섯을 넘으면 앞의 다섯만 놓고 그렇게 말한다.
    """
    keys = request.GET.getlist("e")
    got = data.atlas_compare(keys)
    rows = got["rows"]
    base = reverse("atlas_compare")
    shown = [r["key"] for r in rows]
    for r in rows:
        rest = [k for k in shown if k != r["key"]]
        # 칸을 빼는 링크. 못 찾은 열쇠는 들고 가지 않는다 — 띠가 한 번 말했다
        r["drop_url"] = base + ("?" + urlencode([("e", k) for k in rest])
                                if rest else "")
    # 한 종이라도 값이 있는 줄만 낸다 — 다 빈 줄은 비교할 것이 없다
    has = {
        "taxon": any(r["taxon"] for r in rows),
        "occurrences": any(r["occurrences"] for r in rows),
        "biodatums": any(r["biodatums"] for r in rows),
        **{k: any(r["extra"].get(k) for r in rows)
           for k in ("ecology", "distribution", "original_note")},
        "description": any(r["extra"].get("description")
                           or r["extra"].get("description_text") for r in rows),
    }
    return render(request, "viewer/atlas_compare.html", {
        "rows": rows, "has": has, "missing": got["missing"], "over": got["over"],
        "max": data.ATLAS_COMPARE_MAX,
    })


def _atlas_area_groups(plates, areas=(), eras=()):
    """도감 카드를 권역별로 (196). `[{code, label, books, papers, periods}]` —
    권역 차례는 `atlas.AREAS` 다. **권역을 모르는 도감은 "권역 미정" 으로 따로
    선다** — `global` 에 뭉개면 새 도감이 조용히 "전역" 에 앉는다(`area_of`
    머리말). 안에서는 다권 도감과 논문 도판집을 계속 가른다(08-31,
    `_BOOK_ATLAS_CODES`). 빈 권역은 안 낸다 — 빈 제목이 서면 "도감이 없다"
    로 읽힌다.

    **논문은 시대로 한 번 더 묶는다** (343). 한 권역에 스물일곱 편이 연도순
    한 격자로 서면 백악기 논문과 표층 플랑크톤이 이웃한다. 묶음은 그 논문이
    다루는 범위의 가장 오래된 쪽이고(`atlas.PERIODS`), 시대를 모르는 것은
    "시대 미정" 으로 끝에 선다 — 안 내면 카드가 조용히 사라진다. 묶음
    안에서는 연도순이다(코드가 연도로 시작한다).
    """
    if eras:
        # **시대를 걸면 시대가 없는 것(다권 도감 Schmidt · 시대 미정)은
        # 빠진다** (345) — 거르개 칩의 수(`scope_keys`)와 같은 식이어야 한다
        plates = [a for a in plates if a.get("period", "") in eras]
    want = [(code, label) for code, label in atlas_mod.AREAS
            if not areas or code in areas]
    if not areas:
        want.append(("", "권역 미정"))
    out = []
    for code, label in want:
        mine = [a for a in plates if a["area"] == code]
        if not mine:
            continue
        papers = [a for a in mine if a["code"] not in _BOOK_ATLAS_CODES]
        periods = []
        for pc, pl in (*atlas_mod.PERIODS, ("", "시대 미정")):
            got = [a for a in papers if a.get("period", "") == pc]
            if got:
                periods.append({"code": pc, "label": pl, "papers": got})
        out.append({
            "code": code, "label": label,
            "books": [a for a in mine if a["code"] in _BOOK_ATLAS_CODES],
            "papers": papers,
            "periods": periods,
        })
    return out


def biodatum_chart(request):
    """생층서 기준면 범위 그림 (P28 §4.2).

    속 하나(또는 검색어)를 고르면 그 속의 종들이 세로 시간축(Ma · **아래가
    오래된 쪽**) 위에 FO→LO 막대로 놓이고, 사건마다 문헌의 점이 따로 찍힌다
    — 같은 사건을 여러 문헌이 다르게 본 것이 점의 흩어짐으로 보인다.

    **권역은 체크박스다** — 태평양 자료를 남극과 한 축에 놓고 볼 때가 있다.
    둘 다 끄면 아무것도 안 그리고 화면이 그렇게 말한다. 속·검색어·슬라이드
    없이는 결과를 안 낸다(도감 화면과 같은 규칙 · 196) — 170 이름을 한 번에
    그리면 가로 4 m 다.

    210 에서 더한 것 — 속을 여럿(`genus` 반복) · 종 숨기기(`hide`) · 세로축
    창(`from`·`to` — Ma 또는 MIS 이름 · 왼쪽 기둥의 띠를 눌러도 잡힌다) ·
    슬라이드 하나로 좁히기(`slide` — 그 슬라이드에서 사람이 적은 종명만).
    """
    g = request.GET
    areas = [a for a in g.getlist("area") if a in bd_mod.AREA_LABEL]
    # 폼이 보낸 요청(`f=1`)이 아니면 — 처음 열었거나 카드의 링크로 왔거나 —
    # 둘 다 켠다. 체크박스는 다 끄면 아무것도 안 보내므로 **사람이 둘 다 끈
    # 것**은 `f` 로만 가려진다
    if g.get("f") != "1":
        areas = [a for a, _ in bd_mod.AREAS]
    genera = data.biodatum_genera(areas)
    # 속은 여럿이다(210 — 체크박스). 카드의 링크는 하나만 준다. 목록에 있는
    # 표기로 맞춘다 — 대소문자가 달라도 같은 속이다
    canon = {x["genus"].lower(): x["genus"] for x in genera}
    genus = []
    for v in g.getlist("genus"):
        c = canon.get((v or "").strip().lower())
        if c and c not in genus:
            genus.append(c)
    q = (g.get("q") or "").strip()
    refs = [r for r in g.getlist("ref") if r in bd_mod.AREA_OF_REF]
    include_via = g.get("via") == "1"
    model = g.get("model") or "average"
    if model not in dict(bd_mod.MODELS):
        model = "average"
    hide = [h for h in g.getlist("hide") if h]
    split = g.get("split") == "1"         # 논문에 적힌 이름대로 가른다 (372)
    sort = g.get("sort") if g.get("sort") in dict(data.BIODATUM_SORTS) else "fo"
    # 슬라이드 하나로 좁힌다(210) — 그 슬라이드에서 사람이 적은 종명만.
    # 속·검색어 없이도 그린다(슬라이드가 곧 거르개다)
    slide = None
    if (g.get("slide") or "").strip():
        slide = data.biodatum_slide_species(g["slide"].strip())
    # 세로축 창(210) — Ma 숫자 또는 MIS 단계 이름. 못 읽는 쪽은 자료가 정한다
    y_min, y_max = bd_mod.window(g.get("from", ""), g.get("to", ""))
    searched = bool(genus or q or (slide and slide["label"]))

    est = data.biodatum_age_estimate(slide["slug"]) if slide and slide["label"] else None
    chart = None
    if searched and areas:
        got = data.biodatum_chart(areas=areas, genus=genus, q=q, refs=refs,
                                  include_via=include_via, model=model, hide=hide,
                                  split=split, sort=sort,
                                  binomials=slide["binomials"] if slide else None)
        got["layout"] = bd_mod.layout(got["species"], got["zones"],
                                      y_max=y_max, y_min=y_min or 0.0, est=est)
        # 창 밖의 종·점은 그림에도 표에도 없다 — 요약 수도 그림을 따른다
        got["n_species"] = got["layout"]["n_species"]
        got["n_points"] = got["layout"]["n_points"]
        chart = got
    references = data.biodatum_references()
    # 띠를 눌러 범위를 바꾸는 링크 — 지금 거르개는 그대로, 창만 바꾼다
    base = g.copy()
    for k in ("from", "to"):
        base.pop(k, None)
    ctx = {
        "areas": bd_mod.AREAS, "area_on": areas, "genus": genus, "q": q,
        "refs_on": refs, "include_via": include_via, "model": model,
        "models": bd_mod.MODELS,
        "split": split, "sort": sort, "sorts": data.BIODATUM_SORTS,
        "genera": genera, "hide": hide, "slide": slide,
        "slide_groups": data.compare_picker([slide["slug"]] if slide else []),
        "y_from": g.get("from", ""), "y_to": g.get("to", ""),
        "windowed": y_min is not None or y_max is not None,
        "qs_base": base.urlencode(),
        "references": references,
        "searched": searched, "chart": chart, "est": est,
        # 반입 전이면 거르개도 그림도 빈다 — 화면이 그 사실을 말한다
        "no_data": not references,
    }
    return render(request, "viewer/biodatum.html", ctx)


def _taxa_picks() -> dict:
    """왼쪽 분류 목록의 권역·시대 고르기."""
    return {"taxa_areas": atlas_mod.AREAS, "taxa_eras": atlas_mod.PERIODS}


def atlas_taxon(request, name):
    """종 하나 — 그 이름과 이명으로 실린 것을 문헌을 넘어 모은다 (368).

    주소는 `_` 로 잇는다(`Fragilariopsis_curta`). **옛 이름으로 오면 현재 이름의
    주소로 넘긴다** — 같은 종이 주소 둘을 가지면 적어 둔 링크가 갈린다. 무엇으로
    왔는지는 `from` 이 들고 간다."""
    want = name.replace("_", " ").strip()
    if " " not in want:                       # 이름 하나면 속이다
        got = taxa.genus_page(want)
        if got is None:
            raise Http404(f"unknown genus: {name}")
        return render(request, "viewer/atlas_genus.html", {**got, **_taxa_picks()})
    got = taxa.page(want)
    if got is None:
        raise Http404(f"unknown taxon: {name}")
    if got["asked"]:
        return redirect(taxa.url_of(got["name"]) + "?" + urlencode({"from": want}))
    came = (request.GET.get("from") or "").strip()
    # 주소에 아무 글자나 적어 넣을 수 있다 — 실제로 이 종의 옛 이름일 때만 낸다
    got["came"] = came if came in got["old"] or came in {
        n["binomial"] for n in got["names"]} - {got["name"]} else ""
    return render(request, "viewer/atlas_taxon.html", {**got, **_taxa_picks()})


def atlas_species(request):
    """첫 화면의 바둑판 자료 — 모든 종 (368). 거르기는 화면이 한다."""
    r = JsonResponse(taxa.grid())
    r["Cache-Control"] = "private, max-age=600"
    return r


def atlas_taxa(request):
    """왼쪽 분류 목록의 자료 (368). 화면마다 싣지 않고 따로 부른다 — 3천 종을
    쪽마다 박으면 쪽이 그만큼 무거워진다. 브라우저가 10분 들고 있는다."""
    _, areas, eras = _atlas_picks(request.GET)
    r = JsonResponse({"genera": [
        [g["genus"], [[s["epithet"], s["n"], s["old"]] for s in g["species"]]]
        for g in taxa.tree(areas, eras)]})
    r["Cache-Control"] = "private, max-age=600"
    return r


def atlas_classes(request):
    """분류로 묶기 — 기준 셋의 칸과 속·종이 놓이는 자리 (369)."""
    r = JsonResponse(taxa.classes())
    r["Cache-Control"] = "private, max-age=600"
    return r


def atlas_suggest(request):
    """종명 칸의 자동완성 (149). **읽기만 한다.**

    `/atlas/?q=` 의 검색과 다른 자리다 — 저쪽은 사람이 읽는 화면이고 여기는
    **입력칸이 쓸 값**이다. 그래서 `binomial` 이 있는 항목만 낸다
    (`data._atlas_name_rows` 머리말 — 119 가 가른 둘을 도로 섞지 않는다).

    **못 찾아도 200 이다.** 자동완성은 거드는 것이라 빈 목록이 정상이고,
    오류로 내면 화면이 "고장" 을 적을 자리를 만들어야 한다 — 도감 색인이
    아직 절반인 지금은 안 걸리는 이름이 흔하다.
    """
    # 도감 화면의 검색창은 거르개(도감·권역) 안의 이름만 받는다 (196) —
    # 거르개 밖의 이름을 권하면 골라도 결과가 빈다
    atlas_keys, areas, eras = _atlas_picks(request.GET)
    rows = data.atlas_suggest(request.GET.get("q") or "", limit=20,
                              atlas_key=atlas_keys, area=areas, era=eras)
    return JsonResponse({"rows": rows})


def _atlas_chips(q, atlas_keys, genus, areas, books, eras=()):
    """도감·권역·시대 칩의 주소. **`offset` 은 안 들고 간다** — 거르개가 바뀌면
    결과 수가 달라져 옛 페이지 번호가 빈 화면이 된다.

    **칩은 넣었다 빼는 단추다** (346 · 사용자 2026-12-09). 누르면 그 값이
    고른 목록에 들어가고, 이미 들어 있으면 빠진다. 「모든 …」 이 그 칸을
    비운다.

    **권역·시대를 바꾸면 범위 밖으로 나간 도감은 뗀다.** 도감이 권역보다 좁아
    (`data._atlas_scope`) 둘을 그대로 들고 가면 한국 도감을 고른 채 남극만
    남기는 갈래가 생기는데, 그때 화면은 남극이 켜져 있고 결과는 한국 도감이다.
    범위 안에 남는 도감은 그대로 둔다 — 권역을 하나 더 켠다고 고른 도감이
    풀리면 다시 골라야 한다.

    속은 칩이 아니라 폼의 고르는 목록이라(196) 여기 주소가 없다 — 폼이 `q`·
    `atlas`·`area`·`era` 를 숨은 칸으로 들고 가서 같은 것이 살아남는다.
    """
    # 찾은 것이 없는 주소는 도판집 목록이다 (368) — `/atlas/` 는 종 바둑판이라
    # 권역 칩을 눌렀는데 다른 화면이 열린다. 찾은 채로 있다가 다 빼면 첫 화면이다
    here = reverse("atlas" if q or atlas_keys or genus else "atlas_works")

    def url(atlas=None, area=None, era=None, **over):
        a = areas if area is None else area
        e = eras if era is None else era
        k = atlas_keys if atlas is None else atlas
        if area is not None or era is not None:
            inside = set(atlas_mod.scope_keys(a, e))
            k = [x for x in k if x in inside]
        keep = {"q": q, "genus": genus, **over}
        pairs = _atlas_qs(keep["q"], k, keep["genus"], a, e)
        base = reverse("atlas") if keep["q"] or k or keep["genus"] else here
        return f"{base}?{urlencode(pairs)}" if pairs else base

    def flip(lst, code, table):
        got = [x for x in lst if x != code] if code in lst else [*lst, code]
        rank = {c: i for i, (c, _) in enumerate(table)} if table else {}
        return sorted(got, key=lambda c: rank.get(c, len(rank))) if table else got

    # 칩마다 도감이 몇인지 적는다 — 고르기 전에 크기가 보인다. 권역 칩은 지금
    # 시대 안에서, 시대 칩은 지금 권역 안에서 센다 — **그 값 하나의 크기**다
    # (켜면 늘어나는 양이 아니다)
    chips = [{**b, "url": url(atlas=flip(atlas_keys, b["key"], None)),
              "on": b["key"] in atlas_keys,
              "area": atlas_mod.area_of(b["key"])} for b in books]
    # **권역·시대를 안 골랐으면 도감을 칩으로 안 편다** (343). 아흔넷이 칩 한
    # 줄에 서면 고르는 줄이 아니라 벽이다. 다권 도감 둘만 칩으로 두고 나머지는
    # 권역별로 묶은 고르기 목록(`<optgroup>`)에 싣는다. 권역을 고르면 그
    # 권역의 것만 남으니(많아야 스물일곱) 그때는 칩이다.
    if areas or eras:
        book_chips, book_groups = chips, []
    else:
        book_chips = [c for c in chips if c["key"] in _BOOK_ATLAS_CODES]
        book_groups = []
        for code, label in (*atlas_mod.AREAS, ("", "권역 미정")):
            got = [c for c in chips
                   if c["area"] == code and c["key"] not in _BOOK_ATLAS_CODES]
            if got:
                book_groups.append({"label": label, "books": got})
    return {
        # 「지운다」 — 찾은 것(검색어·도감·속)만 지우고 권역·시대는 남긴다
        "clear_url": url(atlas=[], q="", genus=""),
        "atlas_all_url": url(atlas=[]),
        "area_all_url": url(area=[]),
        "area_chips": [{"code": code, "label": label,
                        "n": len(atlas_mod.scope_keys([code], eras)),
                        "url": url(area=flip(areas, code, atlas_mod.AREAS)),
                        "on": code in areas}
                       for code, label in atlas_mod.AREAS],
        "era_all_url": url(era=[]),
        "era_chips": [{"code": code, "label": label,
                       "n": len(atlas_mod.scope_keys(areas, [code])),
                       "url": url(era=flip(eras, code, atlas_mod.PERIODS)),
                       "on": code in eras}
                      for code, label in atlas_mod.PERIODS],
        "book_chips": book_chips,
        "book_groups": book_groups,
        # 목록에서 고른 논문은 칩으로도 남는다 — 무엇으로 걸렀는지가 목록
        # 안에 숨으면 안 보인다. 누르면 빠진다
        "book_picked": [c for c in chips if c["on"]
                        and c["key"] not in _BOOK_ATLAS_CODES] if book_groups else [],
    }


def atlas_volume(request, atlas, vol):
    """권 하나 — 쪽 격자."""
    try:
        offset = max(0, int(request.GET.get("offset", 0)))
    except ValueError:
        offset = 0
    # **쪽 번호로 곧장 간다** (`?n=`). 색인이 `PDF p.174` 를 알려 주는데 격자를
    # 넘겨 가며 찾게 하면 그 번호를 들고 온 뜻이 없다. 없는 쪽이면 격자로
    # 물러나되 **말은 한다** — 조용히 첫 판을 내면 사람이 갔다고 믿는다.
    raw_n = (request.GET.get("n") or "").strip()
    # **보던 모양을 들고 간다** (141). 두 쪽으로 읽다 쪽 번호로 뛰면 두 쪽으로
    # 열려야 한다 — 한 장으로 떨어뜨리면 찾아간 자리에서 보기를 다시 고르게 된다.
    keep = "?spread=1" if request.GET.get("spread") == "1" else ""
    if raw_n.isdigit():
        if atlas_mod.page(atlas, vol, int(raw_n)) is not None:
            return redirect(reverse("atlas_page", args=[atlas, vol, int(raw_n)])
                            + keep)
        missing = raw_n
    else:
        missing = ""

    ctx = atlas_mod.volume(atlas, vol, offset)
    if ctx is None:
        raise Http404(f"unknown atlas volume: {atlas}/{vol}")
    ctx["missing_n"] = missing
    here = reverse("atlas_volume", args=[atlas, vol])
    ctx["prev_url"] = (f"{here}?offset={ctx['prev_offset']}"
                       if ctx["prev_offset"] is not None else None)
    ctx["next_url"] = (f"{here}?offset={ctx['next_offset']}"
                       if ctx["next_offset"] is not None else None)
    return render(request, "viewer/atlas_volume.html", ctx)


def atlas_page(request, atlas, vol, n):
    """쪽 하나. **색인이 짚어 오는 자리다** — 주소의 `n` 이 `PDF p.N` 이다.

    안 구워진 쪽은 404 다. 빈 그림을 내면 사람이 **원본에 그 쪽이 없다**고
    읽는다 — 아직 안 뜬 것과 원본에 없는 것은 다른 말이다.
    """
    # **두 쪽 보기** (131). 원래 책처럼 펼쳐 본다 — Schmidt 는 해설면과 도판면이
    # 한 펼침이라 왼쪽에서 읽고 오른쪽을 본다. 상태를 주소에 둔다: 눌러서 온
    # 자리를 적어 두거나 새로고침해도 보던 모양 그대로여야 한다.
    two = request.GET.get("spread") == "1"
    ctx = (atlas_mod.spread(atlas, vol, n) if two
           else atlas_mod.page(atlas, vol, n))
    if ctx is None:
        raise Http404(f"unknown atlas page: {atlas}/{vol}/{n}")
    ctx["spread"] = two
    ctx["grid_url"] = (reverse("atlas_volume", args=[atlas, vol])
                       + f"?offset={ctx['grid_offset']}")
    suffix = "?spread=1" if two else ""
    for k, name in (("prev", "prev_url"), ("next", "next_url")):
        ctx[name] = (reverse("atlas_page", args=[atlas, vol, ctx[k]]) + suffix
                     if ctx[k] else None)
    # 보기를 바꾸는 문. **지금 보고 있는 쪽을 들고 간다** — 펼침에서 한 장으로
    # 갈 때 첫 쪽으로 돌아가면 찾던 자리를 잃는다.
    here = reverse("atlas_page", args=[atlas, vol, n])
    ctx["one_url"], ctx["two_url"] = here, here + "?spread=1"
    # 한 장 보기의 오른쪽 목록 (364) — 이 쪽에 나오는 항목. 두 쪽 보기는
    # 펼침이 화면 폭을 다 쓰므로 안 붙인다
    if not two:
        ctx["entries"] = data.atlas_page_entries(atlas, vol, n)
        # 한 항목이라도 크롭이 있으면 모든 줄에 썸네일 칸을 둔다 — 없는
        # 줄만 글자가 왼쪽으로 붙으면 학명 줄이 들쭉날쭉해 훑기 어렵다
        ctx["entries_have_crops"] = any(r["here"] for r in ctx["entries"])
    return render(request,
                  "viewer/atlas_spread.html" if two else "viewer/atlas_page.html",
                  ctx)


def threshold_page(request, slug=None):
    """문턱 조정 화면.

    한 시야를 보며 정한 값이 124개 시야 전부에 걸린다. 그 영향을 눈으로 볼 수
    없으면 적용하고 나서 시야를 하나씩 확인해야 한다 — 그래서 이 화면은 **영향받는
    시야를 영향 큰 순으로** 늘어놓는다. 영향 없는 시야는 볼 이유가 없다.
    """
    # 이름만 있으면 된다. dataset_detail() 은 시야를 전부 훑어 0.46초가 든다.
    label = data.slide_label(slug) if slug else None
    if slug and label is None:
        raise Http404(f"unknown dataset: {slug}")
    # 배율이 다르면 텍스처 문턱을 같이 걸 수 없다 (devlog 013). 전역 적용 화면에서
    # 미리 알린다 — 적용하고 나서 한쪽이 무너진 것을 발견하면 되돌리기가 번거롭다.
    scales = data.scales_by_slide()
    return render(request, "viewer/thresholds.html", {
        "slug": slug or "",
        "label": label or "전체",
        "fields": THRESHOLD_FIELDS,
        "current": th.current_values(slug),
        "defaults": dict(judge.DEFAULTS),
        "presets": list(ThresholdSet.objects.values(
            "id", "name", *judge.FIELDS)),
        "spread": th.threshold_spread(slug),
        "scale_mixed": len(set(scales.values())) > 1,
        "scale_list": " · ".join(f"{s} {v:g}" for s, v in sorted(scales.items())),
    })


@require_POST
def threshold_preview(request):
    """문턱을 받아 전체 영향과 시야별 뒤집힘을 돌려준다. 저장하지 않는다."""
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return HttpResponseBadRequest("bad json")

    slug = payload.get("slug") or None
    try:
        values = th.clean_values(payload.get("values") or {},
                                 th.current_values(slug))
    except ValueError as e:
        return HttpResponseBadRequest(f"bad threshold: {e}")

    pool = th.load_pool(slug)
    result = th.preview(values, pool)
    index = th.detection_index(slug)

    # 영향 큰 순으로 — 볼 것이 위에 오게 한다
    rows = []
    for did, r in result["per_det"].items():
        meta = index.get(did)
        if not meta:
            continue
        flips = len(r["added"]) + len(r["removed"])
        rows.append({**meta, "before": r["before"], "after": r["after"],
                     "added": r["added"], "removed": r["removed"],
                     "flips": flips})
    rows.sort(key=lambda x: (-x["flips"], x["slug"], x["gid"]))

    # 무엇을 보여줄지는 **서버가 정한다.** 영향 큰 순으로 잘라 보낸 뒤 클라이언트가
    # 또 거르면, 잘린 것이 이미 전부 "영향받는 것" 이라 필터가 헛돈다 — 반대로
    # 영향이 없을 때는 켜는 순간 화면이 텅 빈다.
    touched = [r for r in rows if r["flips"]]
    only_touched = bool(payload.get("only_touched", True))
    limit = max(1, min(int(payload.get("limit") or 24), 200))

    if only_touched:
        shown = touched[:limit]
    else:
        # 끄면 영향 없는 시야도 섞여야 뜻이 통한다 — 영향받는 것이 24개를 넘으면
        # 그것만으로 화면이 차서 켠 것과 구분이 안 된다. 절반은 영향 순으로,
        # 나머지는 시야 순으로 채운다.
        head = touched[:max(1, limit // 2)]
        seen = {r["detection_id"] for r in head}
        rest = sorted((r for r in rows if r["detection_id"] not in seen),
                      key=lambda x: (x["slug"], x["gid"]))
        shown = head + rest[:limit - len(head)]
    verdicts = {r["detection_id"]: result["per_det"][r["detection_id"]]["verdict"]
                for r in shown}

    return JsonResponse({
        "ok": True,
        "values": values,
        "total": result["total"],
        # preview 가 낸 판정을 다시 세기만 한다 — 두 번 판정하지 않는다
        "classes": th.class_counts_from(result["per_det"]),
        "rows": shown,
        "n_rows": len(rows),
        "n_touched": len(touched),
        "only_touched": only_touched,
        "verdicts": verdicts,
    })


@require_POST
def threshold_apply(request):
    """미리보기와 같은 판정을 실제로 저장한다.

    **검토 대상 묶음이 얼었으면 거절한다**(P32 ②). 문턱은 그 묶음의 통과·탈락을
    다시 매겨 정답 시야에 보이는 개체를 바꾼다 — 미리보기는 그대로 둔다.
    """
    frozen = RunBatch.objects.filter(for_review=True, frozen=True).first()
    if frozen is not None:
        return JsonResponse({"ok": False, "error": (
            f"검토 대상 묶음({frozen.label})이 얼어 있어 문턱을 적용할 수 없습니다 "
            f"— 정답 시야의 통과·탈락이 바뀝니다.")}, status=409)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return HttpResponseBadRequest("bad json")

    slug = payload.get("slug") or None
    try:
        values = th.clean_values(payload.get("values") or {},
                                 th.current_values(slug))
    except ValueError as e:
        return HttpResponseBadRequest(f"bad threshold: {e}")

    run = Run.objects.create(kind="refilter", status="running",
                             params={"values": values, "slide": slug or "*",
                                     "via": "viewer"})
    try:
        out = th.apply_values(values, slug, run)
    except Exception as e:                       # noqa: BLE001
        run.status = "failed"
        run.error = str(e)
        run.finished_at = timezone.now()
        run.save()
        raise
    run.status = "done"
    run.finished_at = timezone.now()
    run.save()
    return JsonResponse({"ok": True, "run": run.pk, **out})


def threshold_masks(request):
    """시야 하나의 폴리곤. 슬라이더를 움직일 때마다 다시 받지 않게 따로 둔다.

    폴리곤은 시야당 29 KB 로 무겁지만 문턱과 무관하다 — 한 번 받아 두고, 이후에는
    판정(mask_key -> cls)만 갈아 끼우면 색이 바뀐다.
    """
    try:
        det_id = int(request.GET.get("det", ""))
    except ValueError:
        return HttpResponseBadRequest("bad det")
    # **검토 대상 묶음의 검출만** (P10 1단계). 정규화 뒤에는 쌓아 둔 것도
    # 전부 `is_current` 라, 그것만 걸면 다른 엔진의 마스크가 나간다.
    det = Detection.objects.reviewing().filter(pk=det_id).first()
    if det is None:
        raise Http404("unknown detection")
    masks = []
    for c in det.candidates.all():
        pts = data.mask_points({"polygon": c.polygon})
        if pts:
            masks.append({"k": c.mask_key, "p": pts})
    resp = JsonResponse({"ok": True, "masks": masks})
    # 폴리곤은 검출이 바뀌지 않는 한 그대로다
    resp["Cache-Control"] = "private, max-age=300"
    return resp


def threshold_history(request, slug=None):
    """문턱을 언제 무엇으로 바꿨나. 되돌리기의 근거가 된다."""
    runs = (Run.objects.filter(kind="refilter", status="done")
            .order_by("-started_at")[:50])
    rows = []
    for r in runs:
        v = (r.params or {}).get("values") or (r.params or {}).get("overrides") or {}
        # 웹은 슬라이더 11개를 통째로 보내므로 그대로 보여주면 무엇을 바꿨는지
        # 안 보인다. 기본값과 다른 것만 추린다 — 불러오기는 전체 값을 쓴다.
        changed = {k: val for k, val in v.items()
                   if abs(float(val) - judge.DEFAULTS.get(k, val)) > 1e-9}
        rows.append({
            "id": r.pk,
            "at": r.started_at.strftime("%m-%d %H:%M"),
            "slide": (r.params or {}).get("slide", "*"),
            "via": (r.params or {}).get("via", "cli"),
            "values": v,          # 불러올 때 쓴다
            "changed": changed,   # 화면에 보여줄 것
            "counts": r.counts or {},
        })
    return JsonResponse({"ok": True, "rows": rows})


def api_dataset(request, slug):
    ctx = data.dataset_detail(slug)
    if ctx is None:
        raise Http404(f"unknown dataset: {slug}")
    return JsonResponse(ctx)


def image(request):
    """
    ?p=<DATA_ROOT 기준 상대경로>&w=<가로 픽셀>

    폴더명에 공백이 있어서 경로를 URL 세그먼트가 아니라 쿼리로 받는다.
    w 가 있으면 축소본을 만들어 캐시한다. 원본이 2752x2208 이라
    그리드에 원본을 그대로 물리면 페이지가 못 쓸 정도로 무거워진다.
    """
    rel = request.GET.get("p", "")
    path = data.safe_image_path(rel)
    if path is None:
        raise Http404("image not found or outside allowed dirs")

    raw = request.GET.get("w")
    if not raw:
        return _jpeg(request, path)

    try:
        width = max(32, min(int(raw), 2048))
    except ValueError:
        raise Http404("bad width")

    thumb = _thumbnail(path, width)
    if thumb is None:
        return _jpeg(request, path)
    return _jpeg(request, thumb)


def _locality(site_code, core_code, outcrop_only=True):
    qs = Locality.objects.select_related("site").filter(
        site__code=site_code, code=core_code)
    if outcrop_only:
        qs = qs.filter(kind="outcrop")
    loc = qs.first()
    if loc is None:
        raise Http404(f"unknown outcrop locality: {site_code}/{core_code}")
    return loc


def outcrop_photo(request, site_code, core_code, index):
    """노두 지점의 현장 사진 한 장. `?w=` 로 축소본.

    **파일 이름을 URL 로 안 받는다.** 서버가 그 지점의 사진 목록을 만들고 순번
    하나를 고를 뿐이라 `../` 로 바깥을 가리킬 방법이 없다.
    """
    path = outcrop.photo_path(_locality(site_code, core_code), index)
    if path is None:
        raise Http404("outcrop photo not found")
    raw = request.GET.get("w")
    if not raw:
        return _jpeg(request, path)
    try:
        width = max(32, min(int(raw), 2048))
    except ValueError:
        raise Http404("bad width")
    thumb = _thumbnail(path, width)
    return _jpeg(request, thumb or path)


@require_POST
def outcrop_edit(request, site_code, core_code):
    """현장 사진을 올리거나 지운다. 노두 지점에만 있다.

    **POST 전용이다.** GET 으로 열어 두면 주소를 누르는 것만으로 지워진다.

    올린 파일은 **줄여서 JPEG 으로 다시 쓴다**(`outcrop.save_upload`) — 카메라
    원본이 장당 12 MB 라 그대로 두면 여럿이 쓰는 NAS 공유가 금방 찬다.
    이름도 우리가 짓는다(`<지점코드> (n).jpg`).
    """
    loc = _locality(site_code, core_code)
    act = (request.POST.get("act") or "").strip()
    here = reverse("core", args=[site_code, core_code])

    if act == "delete":
        try:
            i = int(request.POST.get("i") or "")
        except ValueError:
            raise Http404("bad index")
        ok, m = outcrop.delete_photo(loc, i)
    elif act == "upload":
        files = request.FILES.getlist("photo")
        if not files:
            ok, m = False, "고른 파일이 없습니다."
        else:
            done, msgs = 0, []
            for f in files:
                good, m1 = outcrop.save_upload(loc, f)
                done += 1 if good else 0
                if not good:
                    msgs.append(m1)
            ok = done > 0
            m = (f"{done}장을 올렸습니다." if done else "") + \
                (" " + " · ".join(msgs) if msgs else "")
    else:
        raise Http404("unknown act")
    return redirect(f"{here}?{'msg' if ok else 'err'}={m.strip()}")


def _thumbnail(path, width):
    """축소본 경로를 돌려준다. 원본 mtime 이 바뀌면 자동으로 다시 만든다."""
    from PIL import Image

    stat = path.stat()
    key = f"{path}|{stat.st_mtime_ns}|{width}"
    name = hashlib.sha1(key.encode()).hexdigest()[:20] + ".jpg"
    cache_dir = settings.THUMB_CACHE
    out = cache_dir / name
    if out.exists():
        return out

    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        with Image.open(path) as img:
            img = img.convert("RGB")
            if img.width > width:
                height = round(img.height * width / img.width)
                img = img.resize((width, height), Image.LANCZOS)
            tmp = out.with_suffix(".tmp")
            img.save(tmp, "JPEG", quality=82)
            tmp.replace(out)
    except OSError:
        return None
    return out


@require_POST
def save_object_link(request, slug, gid):
    """같은 개체 묶음 하나를 저장하거나 푼다 (P11 2단계).

        {"act": "save",   "link_id": 3 또는 없음,
         "members": [{"image": 12, "mask_key": "10_10_50_50", "rep": true}, …]}
        {"act": "unlink", "link_id": 3}

    **`/review` 에 싣지 않는다.** 그 길은 "그 시야의 교정 전체를 갈아치운다"
    는 전제 위에 있고 두 번 사고 낸 자리다 — 전제가 다른 자료를 같은 길에
    실으면 세 번째가 된다. 여기는 묶음 하나 단위다.

    **서버가 다시 검사한다** (화면에서 막는 것은 막는 것이 아니다):
    이미지가 그 시야의 것인가 · 마스크가 실재하는가(검토 대상 묶음의 현재
    검출, 또는 사람이 그린 교정) · **지운 마스크가 아닌가** · 대표가 정확히
    하나인가 · 멤버가 둘 이상인가. 기하는 서버가 스스로 뜬다 — 화면이 보낸
    것을 믿지 않는다.
    """
    vp = (Viewpoint.objects.filter(slide__slug=slug, idx=gid)
          .select_related("slide").first())
    if vp is None:
        raise Http404(f"unknown viewpoint: {slug}/g{gid}")

    def bad(msg, status=400):
        return JsonResponse({"ok": False, "error": msg}, status=status)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return bad("JSON 이 아니다")

    act = payload.get("act") or "save"
    link_id = payload.get("link_id")

    # **묶기·풀기는 개체의 구성을 바꾼다** — 얼린 시야에서는 둘 다 막는다(P32 ②).
    # 분류·종명을 맞추는 것은 카탈로그 문으로 간다.
    try:
        data.guard_frozen(vp)
    except data.FrozenError as e:
        return bad(str(e), 409)

    if act == "unlink":
        link = DiatomObject.objects.filter(pk=link_id, viewpoint=vp).first()
        if link is None:
            return bad("그 묶음이 이 시야에 없다", 404)
        # **개체를 지우지 않는다 — 가른다** (P12). `ObjectReview.diatom_object`
        # 가 `CASCADE` 라 `link.delete()` 는 이제 **그 판들의 교정을 통째로
        # 지운다.** 풀기는 "이것들이 한 개체가 아니다" 라는 말이지 "이 판단들이
        # 없던 일" 이라는 말이 아니다.
        with transaction.atomic():
            rows = list(ObjectReview.objects.filter(diatom_object=link)
                        .select_related("diatom_object"))
            for row in rows[1:]:
                _split_off(row, link)
            if rows:
                # 남은 하나는 혼자이므로 자기가 대표다
                ObjectReview.objects.filter(pk=rows[0].pk).update(is_rep=True)
        return JsonResponse({"ok": True, "links": data.object_links_of(vp)})

    if act != "save":
        return bad(f"모르는 act: {act}")

    # **그 시야의 주 묶음**(P32) — 화면이 보여 준 판과 같은 묶음이어야 한다(051)
    rb = data.primary_batch_id(vp)
    if rb is None:
        return bad("검토 대상 묶음이 정해져 있지 않다")

    # **묶으면서 분류·종명을 하나로 맞춘다** (사용자 요청 2026-08-10).
    #
    # 묶음은 "이 판들의 이것이 한 개체다" 라는 말이므로 분류도 종명도 하나여야
    # 하는데, 묶기 **전에** 판마다 따로 적어 둔 것이 서로 다를 수 있다. 화면이
    # 그것을 알리고 사람이 하나를 고르면 여기로 실려 온다.
    #
    # **안 보내면 안 건드린다** (`None`). `""` 는 **비운다**는 말이다 —
    # `save_catalog_entry` 와 같은 규칙이고, 둘을 같이 다루면 화면이 안 보낸
    # 칸을 저장이 지운다.
    unify_label = payload.get("label")
    if unify_label is not None:
        unify_label = str(unify_label)
        if unify_label and unify_label not in data.CLASSES:
            return bad(f"모르는 분류다: {unify_label}")
    unify_species = payload.get("species")
    if unify_species is not None:
        if not isinstance(unify_species, str):
            return bad("종명이 문자열이 아니다")
        unify_species = unify_species.strip()[:data.SPECIES_MAX]

    members = payload.get("members") or []
    if len(members) < 2:
        return bad("멤버가 둘 미만이다 — 혼자인 묶음은 뜻이 없다")
    reps = [m for m in members if m.get("rep")]
    if len(reps) != 1:
        return bad(f"대표가 {len(reps)}개다 — 정확히 하나여야 한다")

    # 이미지 → 시야 검증을 한 번에. 남의 시야 이미지는 화면에 안 그려지므로
    # 여기 걸리는 것은 화면 밖에서 만든 요청이다.
    img_ids = [m.get("image") for m in members]
    if len(set(img_ids)) != len(img_ids):
        return bad("같은 이미지의 멤버가 둘이다")
    # `ImageModel` 이다 — 이 파일은 PIL 의 `Image` 를 함수 안에서 따로
    # 임포트한다. 같은 이름을 쓰면 어느 쪽인지 읽는 사람이 매번 따져야 한다.
    imgs = {i.pk: i for i in ImageModel.objects.filter(pk__in=img_ids)}
    resolved = []
    for m in members:
        img = imgs.get(m.get("image"))
        key = m.get("mask_key") or ""
        if img is None or img.viewpoint_id != vp.pk:
            return bad(f"이미지 {m.get('image')} 가 이 시야의 것이 아니다")
        # 마스크가 실재하는가 — 검토 대상 묶음의 현재 검출에서 찾고, 없으면
        # 사람이 그린 교정에서 찾는다. 기하도 여기서 뜬다.
        cand = (Candidate.objects
                .filter(detection__image=img, detection__is_current=True,
                        detection__run__batch_id=rb, mask_key=key)
                .first())
        if cand is not None:
            # **지운 마스크는 못 묶는다.** 사람이 오검출로 지운 것을 묶으면
            # "이 개체는 오검출이면서 실재한다" 가 된다.
            gone = ObjectReview.objects.filter(
                image=img, batch_id=rb, mask_key=key, removed=True).exists()
            if gone:
                return bad(f"{key} 는 오검출로 지운 마스크다")
            # **칸 이름은 `bbox` 다** (`ObjectReview.geom` · 2026-09-03). 여기서
            # `bbox_xywh` 로 적으면 그 행을 읽는 쪽이 전부 못 읽는다 —
            # `_orphan_dict` 는 그리지 않고(그러면 다음 저장이 그 행을 지운다),
            # 화면의 `addDrawn` 은 상자를 `[0,0,1,1]` 로 놓는다. 실제로 앉힌
            # 마스크 하나가 그렇게 앉았다(rs23 g11 · 2026-09-03).
            geom = {"bbox": [cand.bbox_x, cand.bbox_y,
                             cand.bbox_w, cand.bbox_h],
                    "polygon": cand.polygon}
            # **문턱에서 떨어진 후보도 묶을 수 있다** (102). 그 프레임에서 가장
            # 좋은 마스크가 탈락해 있는 일이 실제로 있다 — 초점이 흐려 텍스처가
            # 모자란 판이 그렇다. 사람이 "이것이 그 개체다" 라고 하면 그것은
            # **검출이 맞다는 판단이기도 하므로 되살린다**(탈락 펼침판을 눌러
            # 되살리는 것과 같은 뜻이다).
            #
            # **서버가 한다.** 화면에서 하려면 그 판(이미지)에 대고 `/review` 를
            # 따로 보내야 하는데, 그 길은 "그 이미지의 교정 전체를 갈아치운다"
            # 는 전제라 다른 판의 상태를 실어 보내는 사고가 난다(027·053 계열).
            # 여기서는 행 하나만 좁게 세운다.
            # **후보를 들고 간다.** 판정 행을 새로 세울 때 이것을 안 넘기면
            # `bind_method="orphan"` · `candidate=NULL` 로 앉는다 — 짝이
            # 멀쩡히 있는데 "재검출로 짝을 잃은 교정" 으로 기록되는 것이고,
            # `check_db` 3번의 바인딩 집계와 `/orphans/`·`rebind` 가 그 값을
            # 본다. 실제로 그렇게 앉았다 (테스트 인스턴스 2026-08-11).
            resolved.append((img, rb, key, bool(m.get("rep")), geom,
                             not cand.passed, cand))
            continue
        drawn = ObjectReview.objects.filter(
            image=img, batch__isnull=True, mask_key=key).first()
        if drawn is not None and not drawn.removed:
            # 사람이 그린 것은 후보가 없다 — 행도 이미 있다
            resolved.append((img, None, key, bool(m.get("rep")), drawn.geom,
                             False, None))
            continue
        return bad(f"{key} 는 이 화면의 마스크가 아니다")

    try:
        with transaction.atomic():
            # ── 1. 멤버마다 판정 행을 확보한다 ─────────────────────────────
            #
            # **없으면 세운다.** P12 이후 판정 행이 곧 멤버이고, 개체는 그
            # 행이 생길 때 함께 생긴다 (`data.judgement_for` 가 그 문이다).
            rows, revived = [], 0
            for img, b, key, rep, geom, rej, cand in resolved:
                row = data.judgement_for(vp, img, b, key, cand)
                fields = []
                # **이미 있는 행도 다시 맺는다** (`save_review` 와 같은 줄).
                # `judgement_for` 는 있는 행을 그대로 돌려주므로, 옛 바인딩이
                # `orphan` 이면 다시 묶어도 그대로 남는다 — 그런데 여기까지 온
                # 것은 그 (이미지, 묶음, 키) 의 후보를 **방금 찾았다**는 뜻이라
                # 짝이 없다는 기록이 거짓이다. 고아 화면·`rebind` 가 그 값을 본다.
                if cand and row.candidate_id != cand.pk:
                    row.candidate = cand
                    row.bind_method = "exact"
                    row.bind_score = 1.0
                    fields += ["candidate", "bind_method", "bind_score"]
                if not row.geom:
                    row.geom = geom
                    fields.append("geom")
                if rej:
                    # 탈락 후보를 묶었다 → 되살린다. **있는 행은 안 덮는다** —
                    # 분류·코멘트가 붙어 있을 수 있고, 다른 축의 판단이다.
                    if not row.accepted:
                        row.accepted = True
                        fields.append("accepted")
                    revived += 1
                if fields:
                    row.save(update_fields=fields)
                rows.append((row, rep))

            # ── 2. 합칠 그릇을 고른다 ────────────────────────────────────
            if link_id:
                link = DiatomObject.objects.filter(pk=link_id,
                                                   viewpoint=vp).first()
                if link is None:
                    raise _Reject("그 묶음이 이 시야에 없다", 404)
            else:
                # **대표의 개체를 그릇으로 쓴다.** 분류·종명이 개체에 살고,
                # 대표는 사람이 "이 개체의 얼굴" 로 고른 판이다 — 그쪽 값을
                # 남기는 것이 덮어쓰기를 가장 적게 한다.
                link = next((r.diatom_object for r, rep in rows if rep),
                            rows[0][0].diatom_object)

            # **이미 다른 묶음에 속한 마스크는 안 받는다** (409). P12 이후로는
            # 옮기는 것이 기술적으로 가능해졌는데, 그러면 **남의 묶음이 조용히
            # 깨진다** — 사람이 먼저 풀고 다시 묶어야 한다.
            #
            # **고치는 요청(`link_id`)일 때만 그릇 자신을 뺀다.** 새로 묶는
            # 요청이라면 그릇으로 고른 개체가 이미 묶음이어도 안 된다 — 그쪽이
            # "이미 묶인 마스크를 새 묶음의 대표로 보냈다" 는 경우다.
            others = (DiatomObject.objects
                      .filter(pk__in={r.diatom_object_id for r, _ in rows})
                      .annotate(n=Count("members")).filter(n__gte=2))
            if link_id:
                others = others.exclude(pk=link.pk)
            if others.exists():
                raise _Reject("멤버 중 하나가 이미 다른 묶음에 속해 있다", 409)

            # **그릇이 안 든 값은 멤버에게서 물려받는다.** 대표의 개체를 그릇으로
            # 삼으므로, 대표가 비어 있고 다른 판에만 분류·종명이 있으면 합치는
            # 순간 그것이 사라진다 — **묶는다고 남의 동정을 잃으면 안 된다.**
            # 107 의 팝업이 "하나뿐이면 미리 고른다" 로 하던 일을 서버도 한다
            # (화면을 안 거치고 들어오는 요청이 있다). 여럿이 다르면 여기서
            # 고르지 않는다 — 그것은 사람이 팝업에서 정할 일이다.
            #
            # **엇갈리는데 안 골랐으면 묶지 않는다.** 개체가 값을 하나만 들 수
            # 있으므로 "그대로" 는 성립하지 않는다 — 그릇의 값이 남의 동정을
            # 덮는다. 107 의 팝업이 그것을 물어보게 돼 있고, 여기 걸리는 것은
            # **팝업을 안 지난 요청**이다. 종명은 현미경을 보며 적는 것이라
            # 자동으로 고르면 안 된다.
            carried = []
            given = {"label": unify_label, "species": unify_species}
            for fld in ("label", "species"):
                vals = {getattr(r.diatom_object, fld) for r, _ in rows
                        if getattr(r.diatom_object, fld)}
                if given[fld] is not None or len(vals) < 2:
                    if not getattr(link, fld) and len(vals) == 1:
                        setattr(link, fld, next(iter(vals)))
                        carried.append(fld)
                    continue
                what = "분류" if fld == "label" else "종명"
                raise _Reject(
                    f"판마다 {what} 이 다르다 — 무엇을 남길지 골라야 묶을 수 "
                    f"있다 ({' · '.join(sorted(vals))})", 409)
            # **판 위치도 물려받는다** (0059). 팝업에는 이 칸이 없으므로 엇갈리면
            # 카드에서 먼저 맞추게 한다 — 조용히 한쪽을 고르지 않는다.
            vals = {r.diatom_object.valve_pos for r, _ in rows
                    if r.diatom_object.valve_pos} | {link.valve_pos} - {""}
            if len(vals) > 1:
                names = dict(DiatomObject.VALVE_POS)
                raise _Reject(
                    "판마다 Eucampia 판 위치가 다르다 — 한쪽을 먼저 맞춰야 묶을 "
                    f"수 있다 ({' · '.join(sorted(names.get(v, v) for v in vals))})",
                    409)
            if vals and not link.valve_pos:
                link.valve_pos = next(iter(vals))
                carried.append("valve_pos")
            link.batch_id = rb
            link.save(update_fields=["batch", "updated_at"] + carried)

            # ── 3. 이번 목록에 없는 옛 멤버는 떼어 낸다 ──────────────────
            #
            # **지우지 않는다.** 예전에는 `link.members.all().delete()` 로
            # 갈아끼웠는데, 지금 그 줄은 교정을 지운다.
            keep = {r.pk for r, _ in rows}
            for row in (ObjectReview.objects.filter(diatom_object=link)
                        .exclude(pk__in=keep).select_related("diatom_object")):
                _split_off(row, link)

            # ── 4. 그릇으로 옮긴다 ──────────────────────────────────────
            #
            # **규칙은 `data.merge_into_object` 하나다** — 그린 마스크가 판마다
            # 번질 때도 같은 문을 지난다. 대표를 내렸다 세우는 순서와 빈 개체를
            # 걷는 순서가 거기 적혀 있다.
            data.merge_into_object(link, rows)

            # **고른 값을 개체에 적는다.** 묶음이 선 뒤라야 한다 — 그 전에
            # 하면 아직 합쳐지지 않은 개체에 쓰게 되고, 같은 트랜잭션 안이라
            # 묶기가 실패하면 이것도 함께 물러난다.
            unified = _unify_members(link, resolved, unify_label, unify_species)
    except _Reject as e:
        return bad(e.msg, e.status)
    except IntegrityError:
        # 유일 제약 — 그 마스크가 이미 다른 묶음에 속해 있다
        return bad("멤버 중 하나가 이미 다른 묶음에 속해 있다", 409)

    return JsonResponse({"ok": True, "link_id": link.pk, "revived": revived,
                         "unified": unified,
                         "links": data.object_links_of(vp)})


@require_POST
def spread_detection(request, slug, gid):
    """검출 마스크 하나를 **같은 시야의 다른 판에도 앉힌다** (P19).

        {"image": 12, "mask_key": "736_615_189_258"}

    **`/review` 에 안 싣는다.** 그 길은 *"그 (이미지, 묶음)의 교정 전체를
    갈아치운다"* 는 전제 위에 있고, 116 이 층이 다른 것을 한 payload 에 실었다가
    갈래 둘을 냈다 — 여기는 마스크 하나 단위다. `/link` 와 같은 자리다.

    **서버가 다시 검사한다** (화면에서 막는 것은 막는 것이 아니다): 이미지가 그
    시야의 것인가 · 그 마스크가 **검토 대상 묶음의 살아 있는 통과 후보**인가 ·
    오검출로 지운 것이 아닌가. 겹침은 **안 본다**(P19 4.3 · 사용자 방침).

    **읽기 전용 묶음은 여기 못 온다** — 시야의 주 묶음(`primary_batch_id`)에만 앉히기
    때문이다. 그 라디오로 다른 회차를 보고 있으면 화면이 항목을 안 낸다(051).
    """
    vp = (Viewpoint.objects.filter(slide__slug=slug, idx=gid)
          .select_related("slide").first())
    if vp is None:
        raise Http404(f"unknown viewpoint: {slug}/g{gid}")

    def bad(msg, status=400):
        return JsonResponse({"ok": False, "error": msg}, status=status)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return bad("JSON 이 아니다")

    # 번지기는 개체의 구성을 바꾼다 — 얼린 시야는 막는다(P32 ②). 묶음은 그 시야의
    # 주 묶음이다(화면이 보여 준 판과 같아야 한다 · 051)
    rb = data.primary_batch_id(vp)
    try:
        data.guard_frozen(vp, rb)
    except data.FrozenError as e:
        return bad(str(e), 409)
    if rb is None:
        return bad("검토 대상 묶음이 정해져 있지 않다")

    img = ImageModel.objects.filter(pk=payload.get("image")).first()
    if img is None or img.viewpoint_id != vp.pk:
        return bad(f"이미지 {payload.get('image')} 가 이 시야의 것이 아니다")

    key = payload.get("mask_key") or ""
    # **검출 마스크만 앉힌다.** 사람이 그린 것은 `_spread_drawn` 이 저장할 때
    # 이미 번지게 한다 — 여기로 오면 같은 일을 두 문이 하게 된다.
    cand = (Candidate.objects
            .filter(detection__image=img, detection__is_current=True,
                    detection__run__batch_id=rb, mask_key=key)
            .first())
    if cand is None:
        return bad(f"{key} 는 이 화면의 검출 마스크가 아니다")
    gone = ObjectReview.objects.filter(
        image=img, batch_id=rb, mask_key=key, removed=True).exists()
    if gone:
        return bad(f"{key} 는 오검출로 지운 마스크다")

    # 기하는 **서버가 스스로 뜬다** — 화면이 보낸 것을 믿지 않는다(`/link` 와
    # 같은 줄).
    # 칸 이름은 `bbox` 다 — `/link` 쪽과 같은 줄이다(그 주석에 왜가 있다).
    geom = {"bbox": [cand.bbox_x, cand.bbox_y, cand.bbox_w, cand.bbox_h],
            "polygon": cand.polygon}

    try:
        with transaction.atomic():
            out = data.spread_detection(vp, img, rb, key, geom, cand)
    except IntegrityError:
        return bad("멤버 중 하나가 이미 다른 묶음에 속해 있다", 409)

    if not out["n"]:
        return bad("앉힐 판이 없다")
    return JsonResponse({"ok": True, "n": out["n"], "key": out["key"],
                         "spread": out["spread"],
                         "links": data.object_links_of(vp)})


class _Reject(Exception):
    """묶기를 거절한다 — **`atomic()` 안에서는 예외로만 물러난다.**

    `return` 은 트랜잭션을 되돌리지 않는다. 거절하기 전에 세운 판정 행(그리고
    그것이 데리고 온 개체)이 그대로 남아, **거절했는데 빈 껍데기가 생긴다** —
    103 에서 겪은 "한쪽은 거절, 한쪽은 통과" 와 같은 모양이다.
    """

    def __init__(self, msg, status=400):
        super().__init__(msg)
        self.msg, self.status = msg, status


def _split_off(row, src) -> DiatomObject:
    """판정 하나를 묶음에서 떼어 **자기 개체**로 보낸다 (P12 의 "풀기").

    사람이 적은 것은 **전부 물려준다.** 묶여 있는 동안 그 값은 이 판의 것이기도
    했고, 가른다고 해서 사람이 적은 동정이 사라질 이유가 없다 — 재생성 불가
    자료를 구조 변경의 부수 효과로 잃지 않는다.

    **칸이 늘면 여기도 는다.** 0034·0035 가 등급·자세를 개체에 앉히고 이 줄을
    안 고쳐, 풀기 한 번에 사람이 매긴 등급이 사라지고 있었다 — 예외도 경고도
    없는 종류다. 코멘트를 얹으면서(0036) 함께 채운다.
    """
    obj = DiatomObject.objects.create(
        viewpoint_id=src.viewpoint_id, batch_id=src.batch_id,
        label=src.label, species=src.species, note=src.note,
        grade=src.grade, pose=src.pose, valve_pos=src.valve_pos)
    ObjectReview.objects.filter(pk=row.pk).update(diatom_object=obj,
                                                  is_rep=True)
    # **갈라 나간 개체는 자기가 앵커다** (P18). 멤버가 하나뿐이라 고를 것이 없다.
    # 그리고 **떠나온 쪽의 앵커가 이 행이었으면 그쪽은 앵커를 잃는다** —
    # `SET_NULL` 로 비고, 다음 줄이 남은 멤버로 넘긴다.
    DiatomObject.objects.filter(pk=obj.pk).update(anchor_id=row.pk)
    data.reanchor([src.pk])
    return obj


def _unify_members(link, resolved, label, species) -> dict:
    """묶음의 분류·종명을 고른 값으로 맞춘다 (107 · P12 에서 한 줄이 됐다).

    돌려주는 것은 `{이미지 id: {"label": …, "species": …}}` — **화면이 이걸
    받아야 한다.** 다른 판의 상태는 화면이 열릴 때 받은 것이라 방금 맞춘 값을
    모르고, 그 판에서 다음 저장이 나가면 자기가 아는 옛 값을 보내 되돌린다
    (104 와 같은 자리).

    **쓰는 자리는 개체 하나다.** 예전에는 멤버마다 행을 찾아 적고, 행이 없으면
    세우고, 빈 껍데기를 안 만들려고 갈래를 타야 했다 — 분류가 판마다 살았기
    때문이다. 지금은 개체가 들고 있어 그 전부가 필요 없다.

    **분류·종명 말고는 안 건드린다** — 삭제·되살림·코멘트·기하는 판마다 하는
    판단이라 묶는다고 같아질 이유가 없다.
    """
    if label is None and species is None:
        return {}
    fields = []
    if label is not None and link.label != label:
        link.label = label
        fields.append("label")
    if species is not None and link.species != species:
        link.species = species
        fields.append("species")
    if fields:
        link.save(update_fields=fields + ["updated_at"])

    # 바뀌지 않았어도 화면에 알린다 — 아직 교정 행이 없던 판은 화면 쪽 상태에도
    # 없어서, 안 알리면 그 판만 옛 값으로 남는다.
    ent = {}
    if label is not None:
        ent["label"] = label
    if species is not None:
        ent["species"] = species
    return {str(img.pk): dict(ent) for img, *_ in resolved}


def parse_review_payload(payload: dict) -> dict:
    """`/review` 의 **판 payload** 를 검사해 `data.save_review` 의 인자로 만든다.

    문이 둘이라 여기 하나로 모았다 (P25 5절) — 검토 화면이 보내는 것과,
    오프라인 파일이 돌아와 싣는 것이 같은 값이다. 검사가 두 벌이면 **한쪽만
    통과하는 값**이 생기고, 그 값이 앉는 자리가 하필 재생성 불가한 교정이다.

    받는 것은 남이 만든 자료다 — 오프라인 파일은 이 서버 밖에서 몇 날을 돌아
    온다. 그래서 **모양을 하나하나 본다.** 못 받는 값은 `ValueError` 로
    올린다(부르는 쪽이 400 으로 낸다).

    `done` 은 여기서 안 본다 — `{"only": "done"}` 갈래가 그 값을 먼저 쓰므로
    부르는 쪽에 남는다.
    """
    def keys(name):
        v = payload.get(name) or []
        if not isinstance(v, list):
            raise ValueError("bad keys")
        return sorted({str(k) for k in v if isinstance(k, (str, int))})

    removed, accepted = keys("removed"), keys("accepted")

    def mapping(name, clean):
        v = payload.get(name) or {}
        if not isinstance(v, dict):
            raise ValueError(name)
        out = {}
        for k, raw in v.items():
            k = str(k)
            # **그린 개체의 키는 흘린다** (2026-09-03). 그 분류는 `drawn` 이
            # 나르고, `save_review` 도 세 목록(`removed`·`accepted`·`labels`)에서
            # 같은 키를 같은 규칙으로 흘린다 — 여기서 400 으로 물리면 **그 방어에
            # 닿지도 못한 채** 저장 전체가 거절되고, 화면은 같은 payload 를 계속
            # 다시 보낸다(`postReview` 가 실패를 다시 저장할 것으로 남긴다).
            # 배포 중에 열려 있던 옛 탭이 그 키를 실어 보낸다.
            if data.MANUAL_KEY.match(k):
                continue
            if not data.CAND_KEY.match(k):
                raise ValueError(name)
            val = clean(raw)
            if val is not None:
                out[k] = val
        return dict(sorted(out.items()))

    def as_label(v):
        return str(v) if v in data.CLASSES else None

    # **개체 코멘트는 안 받는다** (0036). 적는 자리를 개체 카탈로그 하나로
    # 모았다 — 이 화면은 읽기만 한다. 옛 탭이 `notes` 를 실어 보내면 **조용히
    # 흘린다**: 오류로 물리면 그 저장에 함께 실린 삭제·되살림까지 잃는다
    # (`save_review` 머리말).
    try:
        labels = mapping("labels", as_label)
    except ValueError:
        raise ValueError("bad labels")

    # 시야 전체에 대한 메모. 개체에 붙지 않는 이야기(촬영 상태, 판정이 애매한
    # 이유 등)를 적을 곳이 있어야 한다.
    #
    # **안 실렸으면 `None` 이다** — 완료와 같은 규칙(180 B2). 지금 화면은 이것을
    # `{"only": "note"}` 로 따로 보내고, 옛 탭만 여기 싣는다.
    note = _note(payload["note"]) if "note" in payload else None
    if not isinstance(payload.get("note", ""), (str, type(None))):
        raise ValueError("bad note")

    # **어느 이미지를 보고 한 교정인가** (P09 1단계). 시야 하나에 현재 검출이
    # 여럿일 수 있으므로(합성본 하나 + 프레임마다 하나) 화면이 짚어서 보낸다.
    #
    # **이름이 아니라 id 다.** 프레임 이름은 슬라이드끼리 겹치고(143종) 053 이
    # 정확히 그 자리에서 났다 — 이름은 겹쳐도 주소는 안 겹친다. 서버는 그 id 가
    # **이 시야의 것인지** 다시 확인한다(`save_review` 안에서).
    image_id = payload.get("image")
    if image_id is not None:
        try:
            image_id = int(image_id)
        except (TypeError, ValueError):
            raise ValueError("bad image")

    # **사람이 그린 개체** (P09 3단계). `[{key, polygon, cls}]` 이고
    # 기하는 서버가 다시 잰다 — 클라이언트가 보낸 면적을 믿으면 브라우저마다
    # 다른 숫자가 DB 에 앉는다(P09 5.8).
    #
    # **없는 것과 빈 것은 다르다.** 없으면 `None` 으로 넘겨 손대지 않고, 빈
    # 목록이면 "그린 것이 하나도 없다" 로 받아 지운다 — 둘을 같이 다루면
    # **그리기를 모르는 옛 탭의 저장 한 번**이 그린 개체를 전부 지운다.
    drawn = payload.get("drawn")
    if drawn is not None:
        if not isinstance(drawn, list) or len(drawn) > 500:
            raise ValueError("bad drawn")
        clean = []
        for it in drawn:
            if not isinstance(it, dict):
                raise ValueError("bad drawn item")
            cls = as_label(it.get("cls")) or ""
            # 코멘트는 여기서도 안 받는다 — 위 `notes` 와 같은 갈래다(0036).
            clean.append({"key": it.get("key"), "polygon": it.get("polygon"),
                          "cls": cls})
        drawn = clean

    # **사람이 고친 기하** (P09 4단계). `{키: 폴리곤}` 이고 **빈 폴리곤은
    # "엔진 것으로 되돌린다"** 는 말이다. 그린 개체(`drawn`)와 달리 엔진 개체의
    # 교정이라 묶음에 속한다 — `Candidate` 는 안 건드리고 교정 행의 `geom` 만
    # 덮는다(P09 5.6).
    edits = payload.get("edits")
    if edits is not None:
        if not isinstance(edits, dict) or len(edits) > 500:
            raise ValueError("bad edits")
        for v in edits.values():
            if not isinstance(v, list):
                raise ValueError("bad edits polygon")

    return {"removed": removed, "accepted": accepted, "labels": labels,
            "note": note, "image": image_id, "drawn": drawn, "edits": edits}


@require_POST
def save_review(request):
    """
    교정 결과를 저장한다.

        {"stem": ..., "slug": ..., "gid": int,
         "done": bool, "removed": [key], "accepted": [key],
         "labels": {key: "round"|"round_frag"|"rod"|"rod_frag"},
         "note":   "이 시야에 대한 메모"}

    **`{"only": "done"}` 이면 완료 표시 하나만 쓴다** (116 덧) — 교정은 안
    싣고 안 지운다. 완료는 `(시야, 묶음)` 이고 교정은 `(이미지, 묶음)` 이라
    층이 다르다 (`data.save_done` 머리말).

    **개체 코멘트(`notes`)는 여기로 안 온다** (0036) — 카탈로그에서만 적는다.
    옛 탭이 보내면 조용히 흘린다.

    키는 bbox 에서 만든 것이라 검출을 다시 돌려도 같은 마스크면 그대로 붙는다.
    문턱만 바꾸는 refilter.py 실행에는 영향받지 않는다. 저장 위치는 DB 이고
    (예전에는 review/<stem>_review.json), git 에 남길 감사 기록은
    export_review.py 가 내보낸다.

    labels 는 자동 판정을 사람이 덮어쓴 것이다 — 조각난 규조각이 봉상/원형으로
    잘못 분류되는 것을 손으로 고치는 수단이고, 학습 데이터의 정답이 된다.

    ## 어느 시야에 쓰는가는 `(slug, gid)` 가 정한다

    예전에는 `stem` 하나로 찾았다. **프레임 이름은 슬라이드끼리 겹친다** —
    싱글턴 시야는 stem 이 곧 프레임 이름이라, 12개 화면이 **다른 슬라이드의
    시야를 열고 있었다.** 이 뷰는 마지막에 그 시야의 교정을 통째로 갈아치우므로
    (`data.save_review`), "검토 완료" 만 누른 빈 payload 하나가 남의 교정 7건을
    지웠다 — 사본에서 재현했다(2026-08-05). 예외도 409 도 없이 200 이었다.

    `stem` 은 남겨 두고 **검증용**으로 쓴다: 그 시야의 현재 검출과 다르면 받지
    않는다. 화면과 저장 대상이 어긋난 채 통과하는 길을 남기지 않는다.
    """
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return HttpResponseBadRequest("bad json")

    stem = str(payload.get("stem", ""))
    if not SAFE_STEM.match(stem):
        return HttpResponseBadRequest("bad stem")

    # 옛 화면(배포 중에 열려 있던 탭)은 slug·gid 를 안 보낸다. 그때는 stem 으로
    # 찾되 **모호하면 거절한다** — 아무거나 집는 길은 없앤다.
    slug = str(payload.get("slug", "") or "")
    gid = payload.get("gid")
    if gid is not None:
        try:
            gid = int(gid)
        except (TypeError, ValueError):
            return HttpResponseBadRequest("bad gid")

    vp, why = data.find_viewpoint(stem=stem, slug=slug, gid=gid)
    if vp is None:
        return JsonResponse({"ok": False, "error": why}, status=409)

    # 자동 처리가 끝나기 전에는 저장을 받지 않는다 (P01 §1).
    # 반쯤 처리된 슬라이드를 검토하면 아직 안 돌아간 시야의 검출이 뒤늦게
    # 들어오면서 이미 본 화면이 바뀐다. 최상위 폴더 하나를 단위로 열고 닫는다.
    blocked = data.review_blocked(vp.slide)
    if blocked:
        return JsonResponse({"ok": False, "error": blocked}, status=409)

    # 검토 완료 표시. 교정이 하나도 없어도(고칠 것이 없어서) 켜질 수 있으므로
    # 삭제·복구 목록과 독립적으로 저장한다.
    #
    # **없는 것과 빈 것이 다르다** (180 B2 · `drawn`·`edits` 와 같은 규칙).
    # 지금 화면은 완료를 판 payload 에 안 싣는다 — 안 실린 것을 `False` 로 읽으면
    # **마스크 저장 한 번이 다른 탭에서 켠 완료를 끈다.** 옛 탭은 계속 싣고,
    # 그때는 그 값을 쓴다.
    done = payload.get("done")
    if done is not None:
        done = bool(done)

    # **완료만 보내는 요청** (116 덧). `{"only": "done"}` 이면 교정을 안 싣고
    # `(시야, 묶음)` 한 줄만 쓴다 — 표시 하나를 켜자고 그 판의 교정을
    # 갈아치우는 갈래를 남기지 않는다 (`data.save_done` 머리말).
    #
    # **위의 검사는 다 지난 뒤다** — `stem` 과 `(slug, gid)` 로 시야를 짚었고
    # (053), 자동 처리가 끝났는지도 봤다. 여기서 줄이는 것은 payload 뿐이다.
    if payload.get("only") == "done":
        try:
            saved = data.save_done(vp, bool(done))
        except ValueError as e:
            return JsonResponse({"ok": False, "error": str(e)}, status=409)
        return JsonResponse({"ok": True, **saved})

    # **코멘트만 보내는 요청** (180 B2). 완료와 같은 층이라 같은 모양의 문을
    # 둔다 — 시야 코멘트는 `(시야, batch=NULL)` 한 줄이고 판마다 다르지 않다.
    if payload.get("only") == "note":
        raw = payload.get("note", "")
        if not isinstance(raw, (str, type(None))):
            return HttpResponseBadRequest("bad note")
        return JsonResponse({"ok": True, **data.save_note(vp, _note(raw))})

    # **검사는 문 하나로 모았다** (P25 5절). 화면이 보내는 것과 오프라인
    # 파일이 되돌려 싣는 것이 같은 값이라, 검사가 갈리면 **한쪽만 통과하는 값**이
    # 생긴다 — 그 값이 앉는 자리가 하필 재생성 불가한 교정이다.
    try:
        f = parse_review_payload(payload)
    except ValueError as e:
        return HttpResponseBadRequest(str(e))
    removed, accepted = f["removed"], f["accepted"]
    labels, note, image_id = f["labels"], f["note"], f["image"]
    drawn, edits = f["drawn"], f["edits"]

    try:
        saved = data.save_review(vp, done=done, note=note, removed=removed,
                                 accepted=accepted, labels=labels,
                                 image=image_id, drawn=drawn, edits=edits)
    except ValueError as e:
        # 현재 검출에 없는 키가 섞여 왔다. 아무것도 바꾸지 않고 돌려보낸다 —
        # 그대로 두면 그 시야의 교정이 통째로 지워진다 (data.save_review 주석).
        return JsonResponse({"ok": False, "error": str(e)}, status=409)
    if saved is None:
        return HttpResponseBadRequest("unknown stem")
    return JsonResponse({"ok": True, "done": done, "note": bool(note), **saved})


# --- 오프라인 검토기·동정기 (P25) --------------------------------------------
#
# 현장·이동 중에는 서버에 못 붙는다. 화면 하나를 **파일 하나로 구워** 들고
# 나가고, 돌아와서 결과를 올린다. 굽는 규칙은 `viewer/offline.py` 하나뿐이다.


def offline_pick_ctx(slide: Slide, kind: str, gids: str = "") -> dict | None:
    """**일하는 화면 안의 꺼내기 패널**이 쓰는 것 (`_offline_pick.html`).

    검토 화면에는 검토기를, 카탈로그 화면에는 동정기를 놓는다 (사용자
    2026-09-07) — 범위를 고르는 일은 그 슬라이드를 보면서 하는 일이라, 목록에서
    다시 고르게 하면 **방금 보던 것과 다른 것을 꺼내는 자리**가 생긴다.

    판 수와 개체 수가 함께 간다. 화면이 그 자리에서 곱해 **예상 크기**를
    보이고, 서버가 막을 때 쓰는 것과 같은 숫자다(`offline.VIEW_PX`).

    시야가 하나도 없으면 `None` — 꺼낼 것이 없는 자리에 패널을 놓지 않는다.
    """
    ids = list(slide.viewpoints.order_by("idx").values_list("idx", "n_frames"))
    if not ids:
        return None
    # 시야마다 그 주 묶음의 판정으로 센다 (P32 · `data.primary_cards`)
    cards = data.primary_cards(slide=slide).get(slide.pk, 0)
    return {
        "slug": slide.slug,
        "kind": kind,
        "gids": gids,
        "n": len(ids),
        "first": ids[0][0],
        "last": ids[-1][0],
        # 판 수 — 시야마다 합성본 하나 + 프레임. 크기를 곱하는 재료다.
        "shots": sum((f or 0) + 1 for _i, f in ids),
        "cards": cards,
        "max_vp": offline.MAX_VIEWPOINTS,
        "max_mb": offline.MAX_BYTES // (1024 * 1024),
        "batch_label": data.review_batch_label(),
        "px_bytes": {k: v["bytes"] for k, v in offline.VIEW_PX.items()},
        "px_opts": [{"key": k, "label": v["label"], "kb": v["bytes"] // 1024,
                     "on": k == offline.VIEW_PX_DEFAULT}
                    for k, v in offline.VIEW_PX.items()],
        "crop_bytes": offline.BYTES_PER_CROP,
    }


def _offline_slides() -> list[dict]:
    """고르기 화면의 슬라이드 목록.

    **시야 번호의 범위와 판 수까지 적는다.** 범위를 손으로 적는 칸이 있는데
    무엇을 적을 수 있는지 화면이 말해야 하고, **파일이 얼마나 커질지**는 판
    수(시야마다 합성본 + 프레임)가 정한다 — 화면이 그 자리에서 곱해 보인다.
    """
    # 개체 수는 따로 센다 — 같은 질의에 조인을 더 걸면 위의 합계가 부풀어
    # 오른다(다대일 조인이 행을 늘린다).
    #
    # 시야마다 그 주 묶음의 판정으로 센다 (P32 · `data.primary_cards`) — 슬라이드
    # 전부를 한 번에 푼다
    cards = data.primary_cards()
    rows = []
    for sl in Slide.objects.order_by("name"):
        ids = list(sl.viewpoints.order_by("idx")
                   .values_list("idx", "n_frames"))
        if not ids:
            continue
        n_shots = sum((f or 0) + 1 for _i, f in ids)
        rows.append({"slug": sl.slug, "name": sl.name, "n": len(ids),
                     "first": ids[0][0], "last": ids[-1][0],
                     "shots": n_shots, "cards": cards.get(sl.pk, 0)})
    return rows


def offline_page(request, slug=""):
    """오프라인 결과를 **되돌려 넣는 자리** (P25 5절).

    **꺼내는 자리는 여기가 아니다** (사용자 2026-09-07) — 검토 화면과 카탈로그
    화면 안에 있다(`offline_pick_ctx`). 범위를 고르는 일은 그 슬라이드를
    보면서 하는 일이고, 여기서 다시 고르게 하면 방금 보던 것과 다른 것을
    꺼내는 자리가 생긴다. 되돌려 넣는 것만 **어느 슬라이드의 것이든 한 자리**로
    온다 — 파일이 제가 어디서 왔는지를 들고 있기 때문이다.
    """
    return render(request, "viewer/offline.html", _offline_ctx(slug))


def _offline_ctx(pick: str = "", **more) -> dict:
    """고르기 화면이 늘 쓰는 것. **크기를 재는 재료가 함께 간다.**"""
    ctx = {
        "slides": _offline_slides(),
        "pick": pick,
        "max_vp": offline.MAX_VIEWPOINTS,
        "max_mb": offline.MAX_BYTES // (1024 * 1024),
        "batch_label": data.review_batch_label(),
        # 화면이 그 자리에서 곱해 보이는 실측값 (`offline.VIEW_PX`).
        "px_bytes": {k: v["bytes"] for k, v in offline.VIEW_PX.items()},
        "px_opts": [{"key": k, "label": v["label"],
                     "kb": v["bytes"] // 1024,
                     "on": k == offline.VIEW_PX_DEFAULT}
                    for k, v in offline.VIEW_PX.items()],
        "crop_bytes": offline.BYTES_PER_CROP,
    }
    ctx.update(more)
    return ctx


def _offline_fail(request, why: str, pick: str = ""):
    """고르기 화면으로 돌려보내며 **왜 안 됐는지 적는다.**

    빈 파일을 내려보내지 않는다 — 받은 사람은 열어 보고서야 알게 되고, 그때는
    이미 현장이다.
    """
    return render(request, "viewer/offline.html", _offline_ctx(pick, error=why),
                  status=400)


@require_POST
def offline_export(request):
    """번들 하나를 굽어 **파일로 내려보낸다.**

    프로그램이 둘이다 (사용자 방침 2026-09-07).

    | `kind` | 무엇을 | 그림 |
    |---|---|---|
    | `review` | 시야의 검출을 검토한다 | 시야마다 합성본 한 장 |
    | `catalog` | 개체를 동정한다 | 개체마다 세운 크롭 |
    """
    slug = (request.POST.get("slug") or "").strip()
    kind = (request.POST.get("kind") or "review").strip()
    slide = Slide.objects.filter(slug=slug).first()
    if slide is None:
        return _offline_fail(request, "슬라이드를 고르십시오.")
    if kind not in ("review", "catalog"):
        return _offline_fail(request, "모르는 프로그램입니다.", slug)

    ids = list(slide.viewpoints.order_by("idx").values_list("idx", flat=True))
    try:
        gids = offline.parse_gids(request.POST.get("gids") or "", ids)
    except ValueError as e:
        return _offline_fail(request, str(e), slug)
    if not gids:
        return _offline_fail(request, "이 슬라이드에는 시야가 없습니다.", slug)
    if len(gids) > offline.MAX_VIEWPOINTS:
        return _offline_fail(
            request,
            f"시야 {len(gids)}개는 한 파일에 담기에 많습니다 "
            f"(최대 {offline.MAX_VIEWPOINTS}개). 범위를 나눠 두 번 꺼내십시오.",
            slug)

    px = (request.POST.get("px") or offline.VIEW_PX_DEFAULT).strip()
    if px not in offline.VIEW_PX:
        return _offline_fail(request, "모르는 해상도입니다.", slug)

    # **크기를 굽기 전에 잰다** (사용자 2026-09-07). 다 굽고 나서 "너무 큽니다"
    # 라고 하면 그 시간이 통째로 버려지고, 넘겨 보내면 현장에서 안 열린다.
    est = offline.estimate(slide, gids, kind, px)
    if est["bytes"] > offline.MAX_BYTES:
        mb = est["bytes"] / 1024 / 1024
        fits = max(1, int(len(gids) * offline.MAX_BYTES / est["bytes"]))
        return _offline_fail(
            request,
            f"이 범위는 약 {mb:.0f} MB 입니다 — 한 파일에 담을 수 있는 "
            f"{offline.MAX_BYTES // 1024 // 1024} MB 를 넘습니다. "
            f"같은 해상도라면 시야 {fits}개쯤이 들어갑니다 — 범위를 나누거나 "
            "해상도를 낮추십시오.", slug)

    # **검토 대상 묶음이 없으면 굽지 않는다.** 그 위에서 한 교정은 반입 때
    # 거절되므로(`offline.check`), 현장에 나가서 하는 일이 헛수고가 된다.
    if data.review_batch_id() is None:
        return _offline_fail(request, "검토 대상 묶음이 정해져 있지 않습니다 — "
                                      "시스템 설정에서 먼저 고르십시오.", slug)

    b = (offline.catalog_bundle(slug, gids) if kind == "catalog"
         else offline.review_bundle(slug, gids, px))
    items = b["cards"] if kind == "catalog" else b["views"]
    if not items:
        why = " · ".join(f'g{s["gid"]} {s["why"]}' for s in b["skipped"][:5])
        return _offline_fail(request, "꺼낼 것이 없습니다. " + why, slug)

    ctx = {
        "head": b["head"],
        "skipped": b["skipped"],
        "slug": slug,
        # **오프라인 표시.** `base.html` 이 이것으로 나가는 링크를 걷고,
        # 조각들이 사진 주소 대신 빈 자리를 낸다.
        "offline": 1,
        "blank_px": offline.BLANK_PX,
        # 화면 전체에 얹히는 워터마크. `Test Server` 와 같은 자리·같은 이유다 —
        # 이 화면을 운영으로 알고 검토하면 그 교정이 아무 데도 안 남는다.
        "env_label": "오프라인 사본",
        "species_seen": data.species_seen(),
        "grades": DiatomObject.GRADE,
        "poses": DiatomObject.POSE,
    }
    # **파일이 제 크기를 안다.** 받은 사람이 "이게 왜 이렇게 큰가" 를 물을
    # 자리가 여기 하나뿐이고, 다음에 범위를 어떻게 자를지도 이 숫자로 정한다.
    ctx["size_mb"] = round(b["n_bytes"] / 1024 / 1024, 1)
    if kind == "catalog":
        ctx["cards"] = b["cards"]
        ctx["n_shots"] = sum(len(c["shots"]) for c in b["cards"])
        tpl = "viewer/offline_catalog.html"
    else:
        ctx["views"] = b["views"]
        ctx["n_shots"] = sum(v["n_shots"] for v in b["views"])
        ctx["px_label"] = offline.VIEW_PX[px]["label"]
        tpl = "viewer/offline_review.html"

    html = render_to_string(tpl, ctx, request=request)
    resp = HttpResponse(html, content_type="text/html; charset=utf-8")
    # **파일 이름은 ASCII 로 둔다** — 메일·USB 를 건너다니는 파일이라 한글
    # 이름이 깨지는 자리가 많다. 무엇인지는 파일을 열면 머리줄에 적혀 있다.
    name = (f"DiaRUGA-{kind}-{slug}-g{gids[0]}-g{gids[-1]}-"
            f"{timezone.localtime():%Y%m%d}.html")
    resp["Content-Disposition"] = f'attachment; filename="{name}"'
    return resp


@require_POST
def offline_import(request):
    """오프라인 결과를 되돌려 넣는다 (P25 4·5절). **두 걸음이다.**

    첫 POST 는 **무엇이 바뀌는지 보여 주기만** 하고, `apply=1` 이 실린 두 번째
    POST 만 쓴다 — `split_group` 과 같은 모양이고 같은 이유다: `/review` 는 그
    판의 교정을 통째로 갈아치우므로 한 번의 눌림으로 끝나면 안 된다.

    **두 번째 걸음이 지문을 다시 잰다** (`offline.apply_plan`). 미리보기와 적용
    사이에 누가 온라인에서 그 시야를 검토할 수 있다.
    """
    if "file" in request.FILES:
        up = request.FILES["file"]
        if up.size > 12 * 1024 * 1024:
            return _offline_fail(request, "결과 파일이 너무 큽니다 — 오프라인 "
                                          "화면이 낸 JSON 이 맞는지 보십시오.")
        raw = up.read()
    else:
        # 두 번째 걸음. 미리보기 화면이 첫 걸음의 파일을 그대로 들고 있다 —
        # **파일을 다시 고르게 하지 않는다**(그 사이 사람이 다른 파일을 고르면
        # 화면이 보여 준 것과 다른 것이 들어간다).
        raw = (request.POST.get("payload") or "").encode("utf-8")
    if not raw.strip():
        return _offline_fail(request, "결과 파일을 고르십시오.")

    try:
        res = offline.read_result(raw)
    except ValueError as e:
        return _offline_fail(request, str(e))

    ctx = {"res_json": json.dumps(res, ensure_ascii=False),
           "batch_label": data.review_batch_label()}
    if request.POST.get("apply") == "1":
        r = offline.apply_plan(res, set(request.POST.getlist("pick")))
        ctx.update(r)
        ctx["plan"] = offline.plan(res)      # 적용 뒤의 모습을 다시 잰다
        ctx["applied"] = True
        return render(request, "viewer/offline_import.html", ctx)

    ctx["plan"] = offline.plan(res)
    return render(request, "viewer/offline_import.html", ctx)


# /healthz 가 "자료가 있다" 고 볼 테이블. 없으면 이 뷰어는 볼 것이 없는 상태다.
HEALTH_TABLES = (("slide", Slide), ("viewpoint", Viewpoint),
                 ("detection", Detection), ("objectreview", ObjectReview))


SPLASH_ASSETS = {"logo.gif": "image/gif", "logo.png": "image/png"}


def splash_asset(request, name):
    """첫 화면 로고 (235 · `base.html` 의 `#splash`).

    이 배포에는 정적 파일을 내보내는 길이 없어(`STATIC_ROOT` 도 nginx 자리도
    없다) 뷰가 직접 낸다. 이름은 둘만 받는다 — 경로를 받지 않는다. 파일은
    판과 함께만 바뀌므로 하루 캐시를 준다.
    """
    ctype = SPLASH_ASSETS.get(name)
    if not ctype:
        raise Http404(name)
    from .context import SPLASH_DIR
    resp = FileResponse((SPLASH_DIR / name).open("rb"), content_type=ctype)
    resp["Cache-Control"] = "public, max-age=86400"
    return resp


def healthz(request):
    """판·DB·안전망 상태를 한 번에 낸다 (`.guides/web/operations.md` §4).

    ## 세 상태, 그리고 degraded 가 200 인 이유

    | 상태 | 코드 | 뜻 |
    |---|---|---|
    | `ok` | 200 | 정상 |
    | `degraded` | **200** | 서비스는 되는데 손상이 감지됐다 (백업 깃발 등) |
    | `unhealthy` | 503 | DB 를 못 열거나 자료가 통째로 없다 |

    **`degraded` 를 503 으로 두면 안 된다.** 두 가지가 깨진다. 하나는 503 이
    "여기로 보내지 말라" 는 교통 신호라, 재시작으로 안 고쳐질 상태에 대고 앞단이
    호스트를 빼거나 계속 돌리게 된다. 다른 하나가 더 실질적이다 — `deploy.sh` 의
    기동 게이트가 **200 을 기다린다**(deployment.md §5). degraded 에 503 을 내면
    "백업이 깨졌다" 는 신호가 배포 자체를 못 끝내게 만든다. 배포를 막는 일은
    `smoke.sh` 가 `status != ok` 로 하고, 이쪽은 살아 있다고만 답한다.

    ## 가볍게 유지한다

    인증이 없는 엔드포인트다. 여기서 `integrity_check` 나 전체 훑기를 돌리면
    누구나 부를 수 있는 DoS 표면이 된다. **비싼 검사는 백업이 한 번 하고**
    (`backup_db.py`), 여기서는 그것이 남긴 깃발 파일을 읽기만 한다
    (data-safety.md §2). 나머지는 `count(*)` 넷과 `stat` 하나다.

    ## 빈 DB 함정

    `slide` 가 0 이면 **unhealthy** 다. 마운트가 어긋나 컨테이너가 빈 DB 를 새로
    만들어도 "파일이 있는가" 검사는 통과한다 — `rows > 0` 만이 그것을 잡는다
    (data-safety.md §8). 그래서 배포 게이트가 여기서 걸리는 편이 맞다.
    """
    info = {"status": "ok", "version": os.environ.get("IMAGE_TAG", "")}
    notes = []

    # 1) DB — 연결과 행 수. 못 열면 나머지는 볼 것도 없다.
    try:
        info["db"] = {name: model.objects.count() for name, model in HEALTH_TABLES}
    except Exception as e:                       # noqa: BLE001 — 무엇이 나오든 죽지 않는다
        info["status"] = "unhealthy"
        info["db"] = None
        notes.append(f"DB 를 읽지 못했다: {e}")
    else:
        if info["db"]["slide"] == 0:
            info["status"] = "unhealthy"
            notes.append("슬라이드가 0 이다 — DB 마운트가 어긋났을 수 있다")

    # 2) 백업이 세운 무결성 깃발. 파일을 읽기만 한다.
    flags = db_sentinel.read(settings.DIARUGA_DB)
    info["integrity_flags"] = flags
    if flags and info["status"] == "ok":
        info["status"] = "degraded"
    for f in flags:
        # **"백업 실패" 라고 적지 않는다.** 깃발을 세우는 주인이 백업만이 아니다 —
        # 폴러도 자동 처리 뒤 화면이 안 뜨면 여기 세운다(061). 원인을 짐작해 적으면
        # 엉뚱한 곳을 파게 만든다(026 에서 그렇게 4시간 반을 잃었다).
        notes.append(f"무결성 깃발 [{f['source']} {f['time']}] {f['reason']}")

    # 3) 백업 신선도. 문턱을 안 주면 알려만 준다 (settings.BACKUP_MAX_AGE_H 주석).
    age_h = None
    try:
        snaps = list(settings.BACKUP_DIR.glob("DiaRUGA_*.db"))
        if snaps:
            newest = max(snaps, key=lambda p: p.stat().st_mtime)
            age_h = round((time.time() - newest.stat().st_mtime) / 3600, 1)
    except OSError:
        pass
    info["backup"] = {"age_h": age_h, "max_age_h": settings.BACKUP_MAX_AGE_H}
    if settings.BACKUP_MAX_AGE_H and (age_h is None
                                      or age_h > settings.BACKUP_MAX_AGE_H):
        if info["status"] == "ok":
            info["status"] = "degraded"
        notes.append("백업 사본이 없다" if age_h is None else
                     f"백업이 낡았다 — 가장 새 사본이 {age_h} 시간 전 "
                     f"(문턱 {settings.BACKUP_MAX_AGE_H})")

    info["notes"] = notes
    code = 503 if info["status"] == "unhealthy" else 200
    resp = JsonResponse(info, status=code, json_dumps_params={"ensure_ascii": False})
    # 앞단이나 브라우저가 이 답을 캐시하면 지난 상태를 보고 판단하게 된다
    resp["Cache-Control"] = "no-store"
    return resp
