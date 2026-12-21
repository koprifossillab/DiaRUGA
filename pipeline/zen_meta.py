#!/usr/bin/env python3
"""사진의 µm/픽셀을 정하고, ZEISS ZEN 메타데이터(`<파일명>.jpg_metadata.xml`)를 읽는다.

µm/픽셀에는 계측값(면적·장단축)·크기 관문(10~150 µm)·텍스처 대역(0.4~1.6 µm)이
모두 걸려 있다. 틀리면 **예외도 경고도 없이 결과 전체가 배율만큼 어긋난다.**

**배율은 따로 적지 않으면 언제나 `DEFAULT_UM_PER_PIXEL` 이다** (사용자 2026-12-21 —
전부 같은 배율로 찍고 반입한다). XML 의 값은 쓰지 않고, 어긋나면 알리기만 한다.
다르게 찍었으면 슬라이드 속성의 배율 칸이나 `--um-per-pixel` 로 적는다.

합성본처럼 XML 이 없는 파생 이미지에는 `<파일명>_scale.json` 사이드카를
쓴다(`write_scale_sidecar`) — 리사이즈하거나 배율을 따로 적은 것이 거기 실린다.
"""
import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# 40x/0.95 + 1.6x optovar + 0.63x adapter, Axiocam 506 (4.54 µm pixel).
# **따로 적지 않은 사진은 전부 이 값이다.**
#
# XML 을 믿지 않는 이유: ZEN 은 소프트웨어에서 *선택된* 렌즈로 배율을 적는다. 실제와
# 어긋난 적이 세 번이다 —
#
# - 260731: 100x 로 적혀 µm/px 가 2.5배 작았다 (devlog 015)
# - 261129 의 셋: 5x 로 적혔다
# - 261220 `RS21-GC02 100cm`: 대물·옵토바 기록이 아예 없고 12.8배 큰 1.4413 이었다.
#   앞의 둘을 고치던 "대물렌즈만 40x 로 놓고 다시 계산" 은 기록이 있어야 돌아서
#   이것을 놓쳤고, 규조가 전부 크기 관문 밖으로 나가 **검출이 0개**였다 (354)
DEFAULT_UM_PER_PIXEL = 0.11259920634920635

_warned = set()


def _warn(key, msg):
    """같은 원인의 경고는 한 번만 — 배치에서 수백 줄이 쏟아지지 않게."""
    if key in _warned:
        return
    _warned.add(key)
    print(f"[scale] {msg}", file=sys.stderr)


def xml_sidecar(img) -> Path:
    """`Snap-21365.jpg` → `Snap-21365.jpg_metadata.xml` (ZEN 이 만든다)."""
    img = Path(img)
    return img.with_name(img.name + "_metadata.xml")


def scale_sidecar(img) -> Path:
    """`..._focused.jpg` → `..._focused.jpg_scale.json` (우리가 만든다)."""
    img = Path(img)
    return img.with_name(img.name + "_scale.json")


def _read_text(path: Path):
    try:
        return path.read_text(encoding="utf-8-sig", errors="ignore")
    except OSError:
        return None


def _to_float(s):
    try:
        return float(str(s).strip())
    except (TypeError, ValueError):
        return None


def _iter_local(root, name):
    """네임스페이스가 붙어 있어도 태그 이름으로 찾는다."""
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] == name:
            yield el


def _distances(text):
    """Scaling/Items/Distance 에서 축별 픽셀 크기(m)를 뽑는다."""
    out = {}
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        # 잘린 XML 이어도 값만 건지면 된다
        for axis, val in re.findall(
            r'<Distance[^>]*Id="([XY])"[^>]*>\s*<Value>([^<]+)</Value>', text
        ):
            v = _to_float(val)
            if v is not None:
                out.setdefault(axis.upper(), v)
        return out

    # Scaling 아래에 있는 것만 본다 — 다른 곳의 Distance 와 섞이지 않게.
    scopes = list(_iter_local(root, "Scaling")) or [root]
    for scope in scopes:
        for dist in _iter_local(scope, "Distance"):
            axis = (dist.attrib.get("Id") or "X").upper()
            node = next(_iter_local(dist, "Value"), None)
            v = _to_float(node.text if node is not None else dist.text)
            if v is not None:
                out.setdefault(axis, v)
    return out


def _one(text, tag):
    m = re.search(rf"<{tag}>([^<]*)</{tag}>", text)
    return m.group(1).strip() if m else None


def optics(text):
    """XML 의 `Scaling/AutoScaling` 에서 광학 경로를 읽는다.

    ZEN 은 여기에 배율을 만드는 요소를 다 적어 둔다:

        카메라 화소 ÷ (대물렌즈 × 옵토바 × 카메라어댑터) = µm/픽셀

    실제로 검산하면 `Scaling/Items/Distance` 와 소수점까지 맞는다(네 슬라이드 확인).
    """
    def f(tag):
        return _to_float(_one(text, tag))
    cam = _one(text, "CameraPixelDistance") or ""
    cell = _to_float(cam.split(",")[0]) if cam else None
    return {
        "objective": f("NominalMagnification"),
        "optovar": f("OptovarMagnification"),
        "adapter": f("CameraAdapterMagnification"),
        "camera_px_um": cell,
        "objective_name": _one(text, "ObjectiveName"),
    }


def _warn_if_xml_differs(xml, text):
    """XML 에 적힌 배율이 정한 값과 다르면 알린다. **값은 안 바꾼다.**"""
    d = _distances(text)
    m = d.get("X", next(iter(d.values()), None))        # 값은 미터 단위
    if m is None:
        _warn(f"noscaling:{xml.parent}",
              f"{xml.parent.name}: XML 에 픽셀 크기가 없다 — "
              f"{DEFAULT_UM_PER_PIXEL:.9f} µm/px 로 둔다")
        return
    um = m * 1e6
    if abs(um - DEFAULT_UM_PER_PIXEL) > DEFAULT_UM_PER_PIXEL * 1e-3:
        name = optics(text)["objective_name"] or "기록 없음"
        _warn(f"scalediff:{xml.parent}",
              f"{xml.parent.name}: XML 의 배율은 {um:.6g} µm/px 다 (대물 {name}). "
              f"배율은 늘 같으므로 {DEFAULT_UM_PER_PIXEL:.9f} 로 둔다. "
              f"정말 다르게 찍었다면 슬라이드 속성의 배율 칸이나 "
              f"--um-per-pixel 로 적을 것")


def read_timestamp(img):
    """AcquisitionDateAndTime. 사진마다 유일하게 의미 있게 달라지는 값이다."""
    text = _read_text(xml_sidecar(img))
    if text is None:
        return None
    m = re.search(r"<AcquisitionDateAndTime>(.*?)</AcquisitionDateAndTime>", text)
    if not m:
        return None
    try:
        return dt.datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
    except ValueError:
        return None


def scaling_for(img, default=DEFAULT_UM_PER_PIXEL):
    """이미지 하나의 µm/픽셀을 정한다. 원본 사진은 언제나 `default` 다.

    파생 이미지(XML 이 없고 사이드카가 있는 것)만 사이드카의 값을 쓴다.
    항상 dict 를 반환한다: `um_per_pixel`, `source`("sidecar"/"default"), `path`.
    슬라이드에 적은 배율(`um_per_pixel_override`)과 `--um-per-pixel` 은 부르는
    쪽이 이 함수보다 먼저 본다.
    """
    img = Path(img)
    fixed = {"um_per_pixel": default, "source": "default", "path": None}

    xml = xml_sidecar(img)
    text = _read_text(xml)
    if text is not None:
        _warn_if_xml_differs(xml, text)
        return fixed

    side = scale_sidecar(img)
    text = _read_text(side)
    if text is not None:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            data = {}
        v = _to_float(data.get("um_per_pixel"))
        if v is not None:
            return {"um_per_pixel": v, "source": "sidecar", "path": str(side)}
        _warn(f"badsidecar:{side}", f"{side.name}: um_per_pixel 을 읽지 못했다")
    return fixed


def write_scale_sidecar(img, um_per_pixel, **extra):
    """파생 이미지 옆에 픽셀 크기를 남긴다. 원본 XML 이 없는 합성본용."""
    path = scale_sidecar(img)
    payload = {"um_per_pixel": um_per_pixel, **extra}
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False),
                    encoding="utf-8")
    return path


class ScaleLog:
    """한 번의 실행에서 픽셀 크기가 섞이면 알린다.

    시료마다 배율이 다른 폴더를 한꺼번에 돌리면 계측값을 서로 비교할 수 없게
    되는데, 숫자만 봐서는 알아채기 어렵다. 값이 바뀌는 순간에 알린다.
    """

    def __init__(self):
        self.first = None       # (이름, µm/px)
        self.seen = set()

    def add(self, name, um_per_pixel):
        if self.first is None:
            self.first = (name, um_per_pixel)
            return
        ref_name, ref = self.first
        if abs(um_per_pixel - ref) <= ref * 1e-3:
            return
        key = round(um_per_pixel, 9)
        if key in self.seen:
            return
        self.seen.add(key)
        print(f"[scale] 경고: {name} 은 {um_per_pixel:.6f} µm/px 로 "
              f"{ref_name}({ref:.6f})와 다르다 — 촬영 조건이 섞였다. "
              "계측값을 한데 모아 비교하면 안 된다.", file=sys.stderr)
