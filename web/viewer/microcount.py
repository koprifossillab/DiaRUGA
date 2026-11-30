"""현미경 계수 — 사람이 현미경에서 시야 300개를 세어 적는 완형 각 수 (P37).

**뷰어의 셈과 완전히 별개다** (사용자 2026-11-29). 지금까지 뷰어에는 규조가
하나 이상 잡힌 시야만 올렸다. 그래서 뷰어의 셈(산출표 · 산출 대상 시야 · 보충
시야 · 목표 200/400 · 시야당 개체)으로는 **빈 시야가 빠진 면적**이 분모가 되고,
1 g 당 각 수(절대량)를 낼 수 없다. 이 값은 그 셈을 고치는 것이 아니라 **옆에
따로 앉는다** — P36 의 목표·끊기·보충 시야 어느 것도 이 수를 안 보고, 이 수도
그것들을 안 본다.

## 세는 규칙

- **완형만 센다. 파편은 넣지 않는다** (사용자 11-29)
- **"완형" 의 기준은 박영숙 외(2011, GC03-C1)와 같다** (사용자 11-30) — 중심목은 중심부를
  포함해 ½ 이상, 우상목은 축부를 포함해 ⅔ 이상 보이면 1개체. 그래서 그 논문의 각 수와
  계수 규칙 보정 없이 바로 비교한다. 뷰어의 「파편」 분류와는 다른 기준이다 — 뷰어 파편
  비율로 이 수를 늘리지 않는다
- **센 시야 수는 빈 시야(각 0 개)까지 포함한다.** 각이 보이는 곳만 고르면
  분모가 작아져 절대량이 부푼다
- 시야 수는 기본 300 이다(고정 시야 계수). 그보다 적게 셌으면 그 수를 적는다

## 절대량 식 (Scherer 1994 의 random settling 식)

    1 g 당 각 수 = (A × B) ÷ (C × D) ÷ E

    A 센 각 수 · B 침강 용기 바닥 면적 · C 센 시야 수 · D 시야 하나의 면적
    E 슬라이드에 올라간 건조 시료 무게 (g)

B 는 **커버글라스가 아니라 비커 바닥 전체**다 — 분취한 현탁액은 비커 바닥 전체에
고르게 가라앉고, 커버글라스는 그 일부를 받을 뿐이다.

## 처리 조건은 상수다 (사용자 11-29)

시료마다 같은 처리를 하므로 칸에 두지 않는다. 처리가 달라지면 **이 파일을 고친다.**
상수를 바꾸면 이미 적은 수의 1 g 당 값이 모두 다시 계산된다 — 저장하지 않으므로
어긋날 데가 없다(`tally` 머리말과 같은 이유).
"""

import math

# 건조 시료 2 g → 처리 후 현탁액 60 mL → 그중 250 µL 를 비커에 넣어 가라앉힌다.
# **1 g → 30 mL 병으로 처리해도 농도가 같다** — 250 µL 에 든 시료가 둘 다
# 2 × 0.25 / 60 = 1 × 0.25 / 30 = 0.00833 g 이다. 그래서 표준 하나로 둔다.
DRY_WEIGHT_G = 2.0
SUSPENSION_ML = 60.0
ALIQUOT_ML = 0.25

# 침강 비커(500 mL) 의 **안쪽** 바닥 지름. 11-29 에 어림으로 80 mm 를 넣었고(500 mL 저형
# 비커의 바깥 지름이 85 mm 안팎), **11-30 에 사용자가 비커를 보고 80 mm 로 확정했다.**
# 1 g 당 값이 지름의 제곱에 비례하므로 2 mm 만 틀려도 5% 어긋난다 — 비커를 바꾸면 고친다.
BEAKER_INNER_DIAMETER_MM = 80.0
BEAKER_DIAMETER_PROVISIONAL = False

# 시야 하나 — 접안렌즈(PI 10x/25) 로 본 원형 시야. 지름 = FN ÷ (대물 × 옵토바).
#
# **옵토바는 메타데이터를 따른다 — 1.6x** (사용자 2026-11-30). ZEN XML 에 Optovar 1.6x 가
# 적혀 있고(devlog 001 §2.1 · ZEN 의 "접안 기준 640x"), 사진의 배율 0.1126 µm/px 도 그 값으로
# 계산된다 — 4.54 µm ÷ (40 × 1.6 × 0.63). 규조 크기가 이 배율에 맞는다는 경험이 1.6x 가
# 광로에 걸려 있었다는 근거다. 그래서 시야 지름 25 ÷ 64 = 0.391 mm · 넓이 0.120 mm².
# 1.0x 로 두었던 앞 판(`v0.43.x`)보다 1 g 당 값이 2.56 배다. 대물마이크로미터로 접안 시야
# 지름을 재 보면 확인된다(1.6x 면 약 391 µm · 1.0x 면 약 625 µm) — 다르게 나오면 이 수를 고친다.
#
# **뷰어의 시야(카메라 한 장)도 이 넓이로 친다** (사용자 2026-11-30). 카메라 사진은
# 접안 시야 가운데의 사각형이라 넓이만 보면 0.077 mm²(2752 × 2208 px × 0.1126 µm/px)다.
# 그러나 실관찰에서는 카메라 시야에서 잡힌 개체를 접안 시야에서도 같은 1개체로 잡고,
# 두 셈이 거의 같게 나온다 — 자료는 실관찰을 기준으로 만든다. 그래서 **뷰어 셈을
# 1 g 당으로 바꿀 때도 시야 하나 = 이 넓이**로 한다. 사진 넓이를 쓰지 않는다.
# `260731_rs23-gc03_369cm` 도 같다 — XML 이 100x 로 잘못 적었고 실제로는 40x 다(015 ·
# 사용자 11-30 확정. 프레임 412장의 배율도 그날 0.1126 으로 고쳤다).
EYEPIECE_FN_MM = 25.0
OBJECTIVE_MAG = 40.0
OPTOVAR = 1.6

DEFAULT_FIELDS = 300
# 이 수보다 적게 세면 화면이 "적음" 을 붙인다. 무작위로 흩어진 것을 셀 때의
# 상대 오차는 대략 1/√A (포아송) — 30 개면 ±18% 다.
LOW_VALVES = 30


def fov_area_mm2() -> float:
    d = EYEPIECE_FN_MM / (OBJECTIVE_MAG * OPTOVAR)
    return math.pi * (d / 2) ** 2


def beaker_area_mm2() -> float:
    return math.pi * (BEAKER_INNER_DIAMETER_MM / 2) ** 2


def settled_g() -> float:
    """슬라이드(비커 하나)에 올라간 건조 시료 무게."""
    return DRY_WEIGHT_G * ALIQUOT_ML / SUSPENSION_ML


def valves_per_g(valves, fields):
    """1 g 당 각 수. **안 적었으면(None) None** — 0 개를 센 것과 다르다."""
    if valves is None or not fields:
        return None
    return valves * beaker_area_mm2() / (fields * fov_area_mm2()) / settled_g()


def rel_err_pct(valves):
    """포아송 상대 오차 % (1/√A). 0 개면 정할 수 없어 None."""
    if not valves:
        return None
    return 100.0 / math.sqrt(valves)


def column(slides) -> dict:
    """산출표 열 하나(관찰 하나 이상)의 현미경 계수.

    **적은 관찰만 더한다** — 각 수와 시야 수를 따로 더한 뒤 나눈다(관찰마다의
    1 g 당 값을 평균하지 않는다). 몇 개가 비었는지는 `n_entered` 가 말한다 —
    하나라도 비면 화면이 그것을 적는다(일부만 더한 수를 다 센 수로 읽지 않게).
    """
    entered = [s for s in slides if s.mc_valves is not None]
    if not entered:
        return {"n_entered": 0, "n_obs": len(slides), "valves": None,
                "fields": None, "vpg": None, "err_pct": None, "low": False}
    a = sum(s.mc_valves for s in entered)
    c = sum(s.mc_fields or 0 for s in entered)
    err = rel_err_pct(a)
    return {"n_entered": len(entered), "n_obs": len(slides), "valves": a,
            "fields": c, "vpg": valves_per_g(a, c),
            "err_pct": round(err, 1) if err is not None else None,
            "low": a < LOW_VALVES}


def constants() -> dict:
    """화면에 적어 둘 처리 조건 — 무엇을 가정하고 계산했는지 숫자 옆에서 읽혀야 한다."""
    return {"dry_g": DRY_WEIGHT_G, "susp_ml": SUSPENSION_ML,
            "aliquot_ul": ALIQUOT_ML * 1000, "settled_g": round(settled_g(), 5),
            "beaker_mm": BEAKER_INNER_DIAMETER_MM,
            "beaker_provisional": BEAKER_DIAMETER_PROVISIONAL,
            "fov_mm2": round(fov_area_mm2(), 4), "fn": EYEPIECE_FN_MM,
            "obj": OBJECTIVE_MAG, "optovar": OPTOVAR,
            "default_fields": DEFAULT_FIELDS}


def fmt_vpg(v) -> str:
    """`1.23×10⁶` 꼴 — 논문의 표기(valves/g)와 같게."""
    if v is None:
        return ""
    if v == 0:
        return "0"
    e = int(math.floor(math.log10(abs(v))))
    return f"{v / 10 ** e:.2f}×10{sup(e)}"


def sup(e: int) -> str:
    """지수를 윗첨자로 — `6` → `⁶`."""
    return str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
