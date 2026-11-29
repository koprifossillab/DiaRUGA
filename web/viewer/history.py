"""소개 — DiaRUGA 가 걸어온 길 (268 · 사용자 2026-11-30).

관리 탭줄의 「소개」 가 여는 화면(`system-settings/history/`)이 쓰는 값이다. GSM 의 소개
화면(장면을 스크롤로 넘기는 것)을 본떴다.

**수는 두 갈래다.**

- **지금의 수**(`live_counts`) — DB 에서 그 자리에서 센다. 화면을 열 때마다 맞다
- **그때의 수**(`ROUNDS` · `EVAL_*`) — devlog 에 적힌 성적을 옮겨 적었다. 다시 잴 수 없는
  것(학습 val · 그날의 검토 수)이라 코드에 둔다. 칸마다 출처 번호가 있다 — 숫자를 고칠 때는
  devlog 를 먼저 고치고 여기를 따라 고친다. **같은 val 위의 수끼리만 비교한다**(242 8.6 —
  val 이 모델과 함께 자랐다)

읽기 전용이다 — 저장하지 않는다.
"""
from __future__ import annotations

from django.db.models import Count, Q


def live_counts() -> dict:
    """첫 장면의 칩 — 지금 운영 DB 의 크기."""
    from .models import (DiatomObject, Frame, Locality, ObjectReview, RunBatch,
                         Slide, Viewpoint, ViewpointReview)
    rb = RunBatch.objects.filter(for_review=True).first()
    return {
        "localities": Locality.objects.count(),
        "slides": Slide.objects.live().count(),
        "viewpoints": Viewpoint.objects.count(),
        "reviewed": (ViewpointReview.objects.filter(done=True)
                     .values("viewpoint_id").distinct().count()),
        "frames": Frame.objects.count(),
        "reviews": ObjectReview.objects.count(),
        "objects": DiatomObject.objects.count(),
        "named": DiatomObject.objects.exclude(species="").count(),
        "review_batch": rb.label if rb else "",
        "batches": list(RunBatch.objects.order_by("id")
                        .annotate(n_done=Count("viewpoint_reviews",
                                               filter=Q(viewpoint_reviews__done=True)))
                        .values("label", "for_review", "n_done")),
    }


# ── SAM2 + judge 와 YOLO 첫 판 — 같은 자(WAP450 `val_slide`)로 잰 것 (025 §5)
FIRST_COMPARE = [
    {"name": "SAM2 + judge", "recall": 79.6, "precision": 14.8, "sec": "23초"},
    {"name": "YOLO 첫 판 (11m seg)", "recall": 57.4, "precision": 62.9, "sec": "0.04초"},
]

# ── 4차 val(69 시야 · 980개) 위의 밀도별 재현율 — 클래스 무시 (242 §2)
DENSITY = {
    "bins": ["10개 미만", "10~30", "30 이상"],
    "rows": [
        {"name": "3차 (첫 판 가중치)", "vals": [50, 42, 35]},
        {"name": "4차 11l", "vals": [75, 79, 77]},
    ],
}

# ── 두 번 보완한 val(1,723) 위의 4차 ↔ 4.1차 (242 §8.6)
V41 = [
    {"name": "4차 11m", "map": 0.524, "map50": 0.844, "miss": 599, "extra": 57},
    {"name": "4차 11l", "map": 0.522, "map50": 0.863, "miss": 596, "extra": 77},
    {"name": "4.1차 11m", "map": 0.575, "map50": 0.896, "miss": 273, "extra": 121},
    {"name": "4.1차 11l", "map": 0.575, "map50": 0.910, "miss": 282, "extra": 95},
]

# ── 운영의 4.1차를 학습 밖 슬라이드(RS14-GC04 6cm)의 검토로 잰 것 (256 → 267)
EVAL_ROUNDS = [
    {"when": "11-12", "views": 14, "precision": 63.5, "recall": 58.3,
     "whole": 53.0, "frag": 61.0, "agree": 84.0, "people": 542, "src": "256"},
    {"when": "11-30", "views": 35, "precision": 60.6, "recall": 66.6,
     "whole": 56.3, "frag": 72.2, "agree": 83.0, "people": 1192, "src": "267"},
]
# 4.1차가 낸 클래스마다의 정밀도 (267)
EVAL_CLASS = [
    {"cls": "round", "label": "원형", "n": 64, "p": 73},
    {"cls": "rod_frag", "label": "봉상 파편", "n": 579, "p": 66},
    {"cls": "rod", "label": "봉상", "n": 253, "p": 65},
    {"cls": "round_frag", "label": "원형 파편", "n": 275, "p": 61},
    {"cls": "eucampia", "label": "Eucampia", "n": 82, "p": 22},
    {"cls": "other", "label": "기타", "n": 42, "p": 7},
]
# 놓친 393 은 어디에 있었나 (267)
EVAL_MISS = [
    {"label": "근처에 후보가 없다", "n": 292},
    {"label": "부분 겹침", "n": 37},
    {"label": "지운 후보와 겹친다 (다시 그림)", "n": 36},
    {"label": "판정이 탈락시킴 — 텍스처 부족", "n": 21},
    {"label": "판정이 탈락시킴 — 중첩 정리", "n": 7},
]
# 신뢰도 문턱을 올리면 (267)
EVAL_CONF = [
    {"conf": "0.01 (지금)", "p": 60.6, "r": 66.6},
    {"conf": "0.05", "p": 72.2, "r": 52.9},
    {"conf": "0.1", "p": 77.3, "r": 46.5},
    {"conf": "0.2", "p": 80.4, "r": 40.4},
    {"conf": "0.3", "p": 84.2, "r": 36.7},
]


def context() -> dict:
    """템플릿에 넘길 것 전부. 막대 폭(%)은 여기서 낸다 — 템플릿에서 셈을 안 한다."""
    miss_top = max(m["n"] for m in EVAL_MISS)
    v41_top = max(r["miss"] for r in V41)
    live = live_counts()
    # 첫 장면의 칩은 천 단위 쉼표로 — 템플릿에 쉼표 필터가 없다(humanize 를 안 쓴다)
    live_f = {k: f"{v:,}" for k, v in live.items() if isinstance(v, int)}
    return {
        "live": live, "live_f": live_f,
        "first": FIRST_COMPARE,
        "density": DENSITY,
        "v41": [{**r, "w_miss": round(100 * r["miss"] / v41_top, 1)} for r in V41],
        "eval_rounds": EVAL_ROUNDS,
        "eval_now": EVAL_ROUNDS[-1],
        "eval_class": EVAL_CLASS,
        "eval_miss": [{**m, "w": round(100 * m["n"] / miss_top, 1)} for m in EVAL_MISS],
        "eval_conf": EVAL_CONF,
    }
