#!/usr/bin/env python3
"""잘못된 배율로 들어간 슬라이드 하나를 바로잡는다 (354).

    dbrun.sh fix_slide_scale.py --slide <slug>            # 세어만 본다
    dbrun.sh fix_slide_scale.py --slide <slug> --apply

프레임·합성본 행과 합성본 옆 사이드카의 µm/px 를 정한 값으로 고치고, **틀린 배율로
낸 검출을 지운다** — 크기 관문과 텍스처가 틀린 값으로 돌았으므로 고쳐 쓸 수 없다.
사이드카까지 고치는 것이 요점이다: 검출이 읽는 것이 그쪽이다. 지운 뒤 검출을 다시 돌린다.

사람의 교정이 하나라도 있으면 거부한다. `--apply` 앞에 `backup_db.py` 로 사본을 뜬다.
"""
import argparse
import json
import os
import sys
from pathlib import Path

import django

APP = Path(os.environ.get("DIARUGA_APP")
          or Path(__file__).resolve().parent.parent)
sys.path.insert(0, str(APP / "web"))
sys.path.append(str(APP))
sys.path.append(str(APP / "pipeline"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "diarugaweb.settings")
django.setup()

from django.conf import settings                                    # noqa: E402
from django.db import transaction                                   # noqa: E402

from viewer.models import (Detection, Frame, ObjectReview, Slide,   # noqa: E402
                           Stack)
from zen_meta import DEFAULT_UM_PER_PIXEL, scale_sidecar            # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slide", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    slide = Slide.objects.get(slug=a.slide)
    want = slide.um_per_pixel_override or DEFAULT_UM_PER_PIXEL

    def off(v):
        return v is None or abs(v - want) > want * 1e-6

    frames = [f for f in Frame.objects.filter(slide=slide) if off(f.um_per_pixel)]
    stacks = [s for s in Stack.objects.filter(viewpoint__slide=slide)
              if off(s.native_um_per_pixel)]
    dets = [d.pk for d in Detection.objects.filter(viewpoint__slide=slide)
            if off(d.um_per_pixel_native)]
    n_rev = ObjectReview.objects.filter(viewpoint__slide=slide).count()
    print(f"{slide.slug}: {want:.9f} µm/px 로 — 프레임 {len(frames)} · "
          f"합성본 {len(stacks)} · 지울 검출 {len(dets)} · 교정 {n_rev}")
    if n_rev:
        raise SystemExit("교정이 있는 슬라이드다 — 손대지 않는다")
    if not a.apply:
        print("세어만 봤다. 고치려면 --apply")
        return

    src = "cli" if slide.um_per_pixel_override else "default"
    root = Path(settings.DATA_ROOT)
    # 사이드카 먼저 — 여기서 죽으면 DB 는 그대로라 다시 돌리면 된다
    for s in stacks:
        side = scale_sidecar(root / s.focused_path)
        data = json.loads(side.read_text(encoding="utf-8"))
        data.update(um_per_pixel=want / (s.resize_scale or 1.0),
                    native_um_per_pixel=want, source=src)
        side.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")
    with transaction.atomic():
        for f in frames:
            f.um_per_pixel, f.um_per_pixel_source = want, src
            f.save(update_fields=["um_per_pixel", "um_per_pixel_source"])
        for s in stacks:
            s.um_per_pixel = want / (s.resize_scale or 1.0)
            s.native_um_per_pixel, s.um_per_pixel_source = want, src
            s.save(update_fields=["um_per_pixel", "native_um_per_pixel",
                                  "um_per_pixel_source"])
        Detection.objects.filter(pk__in=dets).delete()      # 후보는 CASCADE
        # 폴러가 이어서 돌 수 있게 — 검출이 다시 차면 스스로 done 이 된다
        slide.state = "processing"
        slide.save(update_fields=["state"])
    print("고쳤다")


if __name__ == "__main__":
    main()
