#!/usr/bin/env python3
"""NAS 의 CZI 받는 폴더를 JPG 날짜 폴더로 바꾼다 (359).

    python czi_inbox.py               # 폴러가 1분마다 부른다
    python czi_inbox.py --dry-run     # 무엇을 할지만 말한다
    python czi_inbox.py --stable-min 0  # 시험·손으로 돌릴 때

현미경 PC 에서 ZEN 이 JPG 로 내보내는 데 시간이 꽤 걸린다(사용자 2026-12-21).
CZI 는 ZEN 의 제 형식이라 저장이 빠르다. 그래서 CZI 로 저장해 여기에 놓으면
서버가 바꾼다 — 장당 0.13초.

    DiatomPhotos/_czi/<슬라이드>/Snap-35165.czi …      ← 사람이 놓는다
        ↓ (바꾸고 확인한 뒤 CZI 를 지운다)
    DiatomPhotos/<촬영일 YYMMDD>/<슬라이드>/Snap-35165.jpg
                                           Snap-35165.jpg_metadata.xml

그 뒤는 지금까지와 같다 — `scan_nas.py` 가 날짜 폴더를 새것으로 보고
`ingest_nas.py` 가 가져간다. **이 스크립트는 DB 를 안 만지고 Django 도 안
부른다.** NAS 에 파일을 놓기만 한다.

## CZI 를 지우는 것은 맨 마지막이다

사용자 방침: 바꾼 뒤에는 CZI 를 지워도 된다. **바꾸기 전에 지우는 일만은
없어야 한다.** 그래서 순서를 이렇게 박았다 —

1. 폴더가 `--stable-min` 동안 안 변했을 때만 손댄다 (올리는 중인 파일을 안 읽는다)
2. `_czi/_work/<슬라이드>/` 에 전부 쓴다 — 하나라도 못 바꾸면 거기서 멈춘다
3. 쓴 것을 **다시 열어** 장수·크기를 CZI 와 맞춘다
4. 날짜 폴더로 **이름을 바꿔** 한 번에 옮긴다 (같은 NFS 라 원자적이다 —
   폴러가 반쯤 찬 폴더를 가져갈 틈이 없다)
5. 옮겨진 자리에서 **파일 목록을 다시 대조한다**
6. 그다음에야 CZI 를 지운다 — 2~5 중 어디서 멈춰도 CZI 는 그대로다

날짜 폴더에 같은 슬라이드 이름이 이미 있으면 **덮지도 합치지도 않는다.**
이미 반입된 슬라이드에 사진이 더 붙으면 시야가 어긋난다. 멈추고 알리기만 한다
— 사람이 폴더 이름을 바꿔 다시 놓으면 된다.

## 밝기는 ZEN 이 내보내던 JPG 에 맞췄다

Axiocam 506c 는 14비트다. 전 범위(0~16383)에 감마 0.45 를 걸어 8비트로
줄인다 — ZEN 의 기본 표시 감마이고, 같은 날 ZEN 이 내보낸 JPG 와 배경 밝기가
165 대 158 로 맞는다. **대비를 늘리지 않는다.** 검출 모델과 텍스처 문턱이 그
JPG 로 맞춰져 있다 — 톤이 달라지면 검출이 흔들린다.

## 한 장짜리만 받는다

Z 스택·타일·다채널 CZI 는 JPG 한 장으로 접을 방법이 하나가 아니다. 받지
않고 알린다(CZI 는 그대로 남는다). 지금 찍는 방식(스냅 한 장씩, 초점 시리즈는
여러 파일)은 전부 한 장짜리다.

## 권한은 열어 둔다

컨테이너는 1000:1000 으로 NAS 에 쓴다. 그대로 두면 755·644 가 되어 윈도우
(SMB) 쪽에서 그 폴더를 지우거나 이름을 못 바꾼다. ZEN 이 놓던 폴더처럼
777·666 으로 둔다.

## 메타데이터

CZI 안의 XML 을 통째로 `<이름>.jpg_metadata.xml` 로 쓴다. `zen_meta.py` 가
촬영 시각(`AcquisitionDateAndTime` — 초점 시리즈를 묶는 열쇠)과 픽셀 크기를
거기서 읽는다. ZEN 이 내보내던 사이드카와 뿌리 요소가 다르지만 두 값의 자리는
같다(시험이 확인한다).
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

INBOX_NAME = "_czi"
WORK_NAME = "_work"
GAMMA = 0.45
JPEG_QUALITY = 95
KST = dt.timezone(dt.timedelta(hours=9))     # 한국은 서머타임이 없다
# 16비트 칸에 든 값의 실제 비트 수. XML 에 `ComponentBitCount` 가 없을 때만 쓴다
# — Axiocam 506c 가 14비트다.
DEFAULT_BITS = {"Bgr48": 14, "Gray16": 14, "Bgr24": 8, "Gray8": 8}


class Refused(Exception):
    """이 폴더는 바꾸지 않는다. CZI 는 그대로 둔다."""


# ── 읽기 ────────────────────────────────────────────────────────────────

def read_czi(path: Path):
    """CZI 한 장 → (RGB 또는 회색 배열, 비트 수, XML).

    pylibCZIrw 는 여기서만 부른다 — 시험이 이 함수를 바꿔 끼운다.
    """
    from pylibCZIrw import czi as pyczi
    with pyczi.open_czi(str(path)) as d:
        box = d.total_bounding_box
        many = [k for k in ("T", "Z", "C") if box.get(k, (0, 1))[1] - box.get(k, (0, 1))[0] > 1]
        if many:
            raise Refused(f"{path.name}: 한 장짜리가 아니다 ({'·'.join(many)} 가 여럿)")
        if len(d.scenes_bounding_rectangle) > 1:
            raise Refused(f"{path.name}: 장면(scene)이 여럿이다")
        ptypes = set(d.pixel_types.values())
        if len(ptypes) != 1 or next(iter(ptypes)) not in DEFAULT_BITS:
            raise Refused(f"{path.name}: 모르는 화소 형식 {sorted(ptypes)}")
        ptype = next(iter(ptypes))
        xml = d.raw_metadata
        a = d.read(plane={"T": 0, "Z": 0, "C": 0})
    m = re.search(r"<ComponentBitCount>\s*(\d+)\s*</ComponentBitCount>", xml)
    bits = int(m.group(1)) if m else DEFAULT_BITS[ptype]
    if a.ndim == 3 and a.shape[2] == 3:
        a = a[..., ::-1]                         # CZI 는 BGR 이다
    elif a.ndim == 3 and a.shape[2] == 1:
        a = a[..., 0]
    return a, bits, xml


def acquired_at(xml: str):
    m = re.search(r"<AcquisitionDateAndTime>\s*([^<]+?)\s*</AcquisitionDateAndTime>", xml)
    if not m:
        return None
    s = m.group(1).replace("Z", "+00:00")
    # ZEN 은 소수점 아래를 7자리까지 적는다 — fromisoformat 은 6자리까지만 받는다
    s = re.sub(r"(\.\d{6})\d+", r"\1", s)
    try:
        t = dt.datetime.fromisoformat(s)
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone.utc)
    return t


def to_8bit(a, bits: int):
    """ZEN 이 내보내던 톤: 전 범위 → 감마 0.45."""
    import numpy as np
    if a.dtype == np.uint8:
        return a
    top = float((1 << bits) - 1)
    lut = (np.clip(np.arange(65536, dtype=np.float64) / top, 0, 1) ** GAMMA
           * 255 + 0.5).astype(np.uint8)
    return lut[a]


# ── 폴더 하나 ───────────────────────────────────────────────────────────

def czis_in(d: Path):
    return sorted(p for p in d.iterdir()
                  if p.is_file() and p.suffix.lower() == ".czi")


def convert_folder(slide_dir: Path, root: Path, reader=read_czi, log=print):
    """`_czi/<슬라이드>` 하나를 날짜 폴더로. 성공하면 옮긴 자리를 돌려준다.

    **CZI 를 지우는 것은 마지막 줄이다** — 그 앞 어디서 예외가 나도 CZI 는
    남는다. 시험이 단계마다 실패를 끼워 넣어 그것을 확인한다.
    """
    from PIL import Image

    name = slide_dir.name
    czis = czis_in(slide_dir)
    if not czis:
        raise Refused(f"{name}: CZI 가 없다")

    work = root / INBOX_NAME / WORK_NAME / name
    if work.exists():
        shutil.rmtree(work)          # 지난번에 죽고 남은 것 — 우리가 쓴 것뿐이다
    work.mkdir(parents=True)
    os.chmod(work, 0o777)

    try:
        expected = {}                # jpg 이름 → (가로, 세로)
        times = []
        for c in czis:
            a, bits, xml = reader(c)
            t = acquired_at(xml)
            if t is None:
                raise Refused(f"{c.name}: 촬영 시각이 없다 — 날짜 폴더를 정할 수 없다")
            times.append(t)
            jpg = work / (c.stem + ".jpg")
            if jpg.name in expected:
                raise Refused(f"{c.name}: 같은 이름이 둘이다 (대소문자만 다르다)")
            Image.fromarray(to_8bit(a, bits)).save(jpg, quality=JPEG_QUALITY)
            meta = work / (jpg.name + "_metadata.xml")
            meta.write_text(xml, encoding="utf-8")
            for f in (jpg, meta):
                os.chmod(f, 0o666)
            expected[jpg.name] = (a.shape[1], a.shape[0])

        # 3) 쓴 것을 다시 열어 본다
        _verify(work, expected)

        date = min(times).astimezone(KST).strftime("%y%m%d")
        target = root / date / name
        if target.exists():
            raise Refused(f"{name}: {date}/{name} 이 이미 있다 — 덮지도 합치지도 "
                          f"않는다. 폴더 이름을 바꿔 다시 놓을 것")
        # 4) 한 번에 옮긴다
        if not target.parent.exists():
            target.parent.mkdir()
            os.chmod(target.parent, 0o777)
        os.rename(work, target)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise

    # 5) 옮긴 자리에서 다시 대조한다
    _verify(target, expected)

    # 6) 이제야 지운다
    for c in czis:
        c.unlink()
    try:
        slide_dir.rmdir()            # 다른 파일이 있으면 폴더는 남긴다
    except OSError:
        pass
    log(f"{name}: CZI {len(czis)}장 → {target.parent.name}/{name} (CZI 는 지웠다)")
    return target


def _verify(d: Path, expected: dict):
    from PIL import Image
    have = {p.name for p in d.iterdir() if p.is_file()}
    want = set(expected) | {j + "_metadata.xml" for j in expected}
    if have != want:
        raise RuntimeError(f"{d}: 파일 목록이 어긋난다 — 빠짐 {sorted(want - have)[:3]} "
                           f"· 남음 {sorted(have - want)[:3]}")
    for j, size in expected.items():
        with Image.open(d / j) as im:
            im.load()                 # 끝까지 읽어 본다 — 잘린 JPG 는 여기서 죽는다
            if im.size != size:
                raise RuntimeError(f"{d / j}: 크기가 {im.size} 다 (CZI 는 {size})")
        if (d / (j + "_metadata.xml")).stat().st_size == 0:
            raise RuntimeError(f"{d / j}: 메타데이터가 비었다")


# ── 받는 폴더 전체 ──────────────────────────────────────────────────────

def survey(d: Path):
    n, total, newest = 0, 0, 0.0
    for p in d.iterdir():
        if p.is_file():
            st = p.stat()
            n += 1
            total += st.st_size
            newest = max(newest, st.st_mtime)
    return f"{n}:{total}", newest


def run(root: Path, state_file: Path, stable_min: float, dry_run=False,
        reader=read_czi, log=print, now=None):
    """받는 폴더를 한 바퀴 돈다. 실패한 폴더 수를 돌려준다.

    **올리는 중인 폴더는 안 건드린다** — 파일 수·바이트가 `stable_min` 동안
    그대로이고 마지막 쓰기에서 1분이 지나야 한다(`scan_nas.py` 와 같은 기준).
    거절하거나 실패한 폴더는 내용이 바뀔 때까지 다시 손대지 않는다 — 1분마다 같은 줄이
    로그에 쌓이면 다른 사고를 가린다.
    """
    inbox = root / INBOX_NAME
    if not inbox.is_dir():
        return 0
    now = time.time() if now is None else now
    try:
        prev = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev = {}
    state, failed = {}, 0

    for d in sorted(inbox.iterdir()):
        if not d.is_dir() or d.name.startswith(("_", ".")):
            continue
        sig, newest = survey(d)
        was = prev.get(d.name, {})
        since = was["since"] if was.get("sig") == sig else now
        state[d.name] = {"sig": sig, "since": since}
        if not czis_in(d):
            continue
        if (now - since) / 60 < stable_min or (stable_min > 0 and now - newest < 60):
            continue                 # 아직 들어오는 중
        if was.get("refused") == sig:
            state[d.name]["refused"] = sig
            continue                 # 이미 말했다 — 바뀌면 다시 본다
        if dry_run:
            log(f"{d.name}: CZI {len(czis_in(d))}장을 바꿀 것이다")
            continue
        try:
            convert_folder(d, root, reader=reader, log=log)
            state.pop(d.name, None)
        except Refused as e:
            log(f"받지 않음 — {e} (CZI 는 그대로 둔다)")
            state[d.name]["refused"] = sig
            failed += 1
        except Exception as e:       # noqa: BLE001 — 폴더 하나가 나머지를 막지 않게
            log(f"변환 실패 — {d.name}: {type(e).__name__}: {e} (CZI 는 그대로 둔다)")
            state[d.name]["refused"] = sig
            failed += 1

    if not dry_run:
        try:
            state_file.parent.mkdir(parents=True, exist_ok=True)
            tmp = state_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
            tmp.replace(state_file)
        except OSError as e:
            log(f"경고: 상태를 적지 못했다 ({e}) — 안정성 판단이 진행되지 않는다")
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=os.environ.get(
        "DIARUGA_NAS_PHOTOS", "/nfs/temp-share/DiatomPhotos"))
    ap.add_argument("--state", default=os.environ.get(
        "DIARUGA_CZI_STATE", "/data3/DiaRUGA/logs/czi_inbox_state.json"))
    ap.add_argument("--stable-min", type=float, default=5.0,
                    help="이만큼(분) 폴더가 안 변해야 바꾼다")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    failed = run(Path(a.root), Path(a.state), a.stable_min, dry_run=a.dry_run)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
