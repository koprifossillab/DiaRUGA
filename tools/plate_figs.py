"""도판의 그림 번호 ↔ 학명. **사람이 원문을 읽은 기록이다** (P20 · 논문 도판).

`render_verify.VERIFIED` 와 같은 자리다 — 도구가 다시 계산하지 않고 값을 그대로
들고 있다. 근거는 각 논문의 도판 캡션 쪽이고 `SOURCE` 에 쪽을 적어 두었다.

**학명은 캡션에 찍힌 그대로다.** 고쳐 쓰지 않는다 — `Stepanodiscus` 는 원문이
그렇게 찍혀 있다(보통은 *Stephanodiscus*). 현재 통용명은 AlgaeBase 대조표가
말한다(사용자 2026-08-26).

**`sp. nov.`·`var. nov.`·`fo. nov.` 는 그 논문이 세운 이름이다** — 도감 셋에
없을 가능성이 높고, 사용자가 "논문에서만 언급되는 종" 이라고 한 것이 이것이다.
"""

import json as _json
import re as _re
from pathlib import Path as _Path


def _load_ak85_captions():
    """1985 는 그림 600개라 손으로 못 옮긴다 — 텍스트 레이어를 정규식으로
    긁어 부록 38종과 대조까지 마친 결과를 `tools/parse_dsdp87_captions.py`
    가 냈다. **그림 번호가 `1a`·`5A` 처럼 글자를 달고 온다** — 부분 라벨은
    문자열로, 나머지는 정수로 남긴다(다른 논문과 같은 자리를 쓰려고)."""
    raw = _json.loads((_Path(__file__).resolve().parent
                        / "data/ak85_captions.json").read_text(encoding="utf-8"))
    out = {}
    for plate, figs in raw.items():
        out[int(plate)] = {
            (int(fig) if fig.isdigit() else fig): name
            for fig, name in figs.items()
        }
    # Plate 46 는 "6-8, 12. Rouxia cf. peragalli Brun and Héribaud" 구간을
    # 파서가 놓쳤다 — `peragalli` 앞의 "cf." 뒤 저자 인용이 규칙과 안 맞아서다.
    # 부록에 없는 비교종이라 검산에 안 걸려 나중에야 눈에 띄었다. 손으로 채운다
    out[46].update({k: "Rouxia cf. peragalli Brun and Héribaud" for k in (6, 7, 8, 12)})
    # Plate 22·15·44 는 PM 의 상자와 번호를 대조하다 드러났다(365) — 22 는 캡션의
    # 번호(`1-2, 5A-B, 8`)가 학명 꼬리에 붙어 그 다섯 자리가 빠졌고, 15 는 닫는
    # 괄호 뒤의 `12, 14-15, …` 를, 44 는 첫 그림을 놓쳤다. 캡션을 보고 채운다
    nk = "Neodenticula kamtschatica (Zabelina) Akiba and Yanagisawa n. comb"
    out[22] = {k: nk for k in (*out[22], 1, 2, "5a", "5b", 8)}
    out[15].update({k: "Denticulopsis dimorpha (Schrader) Simonsen"
                    for k in (12, 14, 15, 17, 24, 25)})
    out[44][1] = "Rhizosolenia barboi Brun"
    # 학명 뒤의 그림 설명(`, (1-3) girdle view …`)도 함께 붙어 온 다섯 종이 있다
    for figs in out.values():
        for k, name in figs.items():
            figs[k] = _re.sub(r",? \(\d[^)]*\) .*$", "", name)
    return out


# 논문마다 (도판 번호 → (캡션 쪽, 도판 쪽))
SOURCE = {
    "1936_skvortzov_ampen_neogene": {
        1: (40, 41), 2: (43, 44), 3: (46, 47), 4: (49, 50),
    },
    # **캡션 쪽이 없다** — 기재문 안의 `Pl. 1, fig. 1 ; Pl. 2, fig. 4, 7` 줄이
    # 자리를 말한다. 그래서 캡션 쪽 자리를 `None` 으로 둔다
    "1993_lee_chaetoceros_yeonil": {
        1: (None, 12), 2: (None, 16), 3: (None, 24),
    },
    # **캡션 목록이 도판 바로 앞 쪽 아래에 있다** — 기재문의 `[Plate 2, Fig. 7]`
    # 을 긁을 필요가 없었다. 목록 쪽을 먼저 찾을 것
    "1992_lee_galmal_quaternary_flora": {
        1: (8, 9), 2: (12, 13), 3: (16, 17), 4: (18, 19),
    },
    # **캡션이 쪽이 아니라 절이다** — "Explanation of Plates" 가 본문 뒤에
    # 문장으로 붙어 있다(`parse_dsdp87_captions.py`). PDF 쪽 = 도판 번호 + 19
    # (Plate 1 = PDF p.20 … Plate 52 = PDF p.71, 직접 재서 확인했다)
    # **도판이 52장이 아니라 53장이다** — 원문이 "Plate 44" 뒤에 마침표를
    # 빠뜨려 한동안 못 읽었다(캡션 파서 쪽에서 고쳤다). 쪽 옵셋(도판번호+19)은
    # 44번을 포함해 끝까지 그대로 간다 — 53번이 이 논문의 마지막 쪽(72)이다
    "1985_akiba_yanagisawa_dsdp87_zonal_markers": {
        n: (None, n + 19) for n in range(1, 54)
    },
    # **캡션이 도판과 한 쪽에 있다** — 도판 자체가 마지막 쪽(PDF p.13, 본문
    # 쪽번호 357) 아래에 붙어 있어 따로 캡션 쪽이 없다. 그림 번호도 숫자가
    # 아니라 글자(A–T)다 — Fig 라벨이 도판 위에 이미 인쇄돼 있어 그대로 쓴다
    "2017_yun_ulleung_basin": {
        1: (13, 13),
    },
    # **캡션 쪽이 도판 쪽 바로 앞이다** — "PLATE 1" 목록이 p11(쪽번호 36)
    # 뒤쪽 절반에 있고, 도판 자체는 p12(쪽번호 37)다. 텍스트 레이어가 없어
    # (Diadiction README 의 "텍스트 레이어는 셋뿐" 표) 렌더해서 읽었다
    "1994_lee_namyangman_tidal_flat": {
        1: (11, 12),
    },
    # 텍스트 레이어가 없다(1994 와 같은 사정). PLATE 1 캡션은 PLATE 1 도판
    # 바로 앞 쪽(같은 인쇄 쪽 하단), PLATE 2 캡션도 마찬가지로 자기 도판
    # 바로 앞 쪽에 있다 — 도판·캡션이 번갈아 온다(1994 와 다른 배치)
    "1993_bae_lee_south_sea_surface": {
        1: (12, 13), 2: (14, 15),
    },
    # 남극 · 텍스트 레이어 없음. 여기는 **캡션이 도판 뒤에 온다**(1993 남해와
    # 반대 방향) — p10 도판1 → p11 캡션1 → p12 도판2 → p13 캡션2
    "2001_park_bransfield_paleoenv": {
        1: (11, 10), 2: (13, 12),
    },
    # 텍스트 레이어 없음. **두 판의 캡션이 한 쪽(p11)에 같이 있다** — Plate I·II
    # 목록이 위아래로 이어 실렸다. 도판은 p13(Plate I)·p14(Plate II)
    "1975_lee_pohang_gampo_neogene": {
        1: (11, 13), 2: (11, 14),
    },
    # 목록형 캡션이 각자 도판 바로 뒤 쪽에 있다(도판→캡션→3쪽 본문→도판…
    # 이 세 번 반복). 셋 다 그림 수가 캡션 개수와 맞는다(27·22·18)
    "1986_lee_se_korea_neogene": {
        1: (11, 10), 2: (15, 14), 3: (19, 18),
    },
    # **OCR 서버 초안 → 렌더 대조로 확정**(175 · P22 의 잔여 둘). 캡션이
    # 도판 바로 뒤 쪽에 있다 — 1986 과 같은 배치, 다섯 판이 다 반복된다
    "1996_lee_bransfield_cores": {
        1: (10, 11), 2: (12, 13), 3: (14, 15), 4: (16, 17), 5: (18, 19),
    },
    # **P22 마지막 하나 — OCR 서버 초안 → 렌더 대조**(177). 캡션이 도판 바로
    # 뒤 쪽에 있다 — 1996·2001 과 같은 배치, 다섯 판이 다 반복된다. 175 에서
    # Plate I 은 이미 대조했고, 177 에서 II~V 를 마저 200dpi 렌더로 대조했다
    "1991_lee_yeonil_biostratigraphy": {
        1: (16, 15), 2: (18, 17), 3: (20, 19), 4: (22, 21), 5: (24, 23),
    },
    # **P22 밖 — 남극 마이오세 층서 종 한 벌**(207). Censarek 2002 박사논문
    # (Ber. Polarforsch. 430) 2장. 캡션이 도판 바로 앞 쪽에 있다(1936 과 같은
    # 배치). **1비트 JBIG2 스캔이라** 작은 개체(Plate 2·3)는 망점이 거칠다 —
    # 8비트 원판(Censarek & Gersonde 2002, Mar. Micropaleo. 45)이 오면 바꾼다
    "2002_censarek_so_miocene_thesis": {
        1: (72, 73), 2: (74, 75), 3: (76, 77), 4: (78, 79), 5: (80, 81),
    },
    # Zielinski et al. 2002 (Mar. Micropaleo. 46:127-137). 도판 한 장, 캡션이
    # 같은 쪽 아래에 있다(2017 과 같은 배치). 8비트 회색조라 깨끗하다
    "2002_zielinski_rouxia_lod": {
        1: (5, 5),
    },
    # Gersonde & Burckle 1990 (Proc. ODP Sci. Results 113, ch.43 · pp.761–789).
    # 도판 다섯이 마지막 다섯 쪽(pdf 25~29)이고 **캡션이 각 도판 아래 같은
    # 쪽에 있다**(2017·Zielinski 와 같은 배치). 사진 격자·8비트 회색조라
    # 깨끗한데 텍스트 레이어는 ABBYY OCR 이라 캡션 다섯을 220dpi 로 렌더해
    # 대조했다 — `clementia` 를 `dementia` 로 읽은 것 하나를 잡았다(209)
    "1990_gersonde_burckle_odp113_weddell": {
        1: (25, 25), 2: (26, 26), 3: (27, 27), 4: (28, 28), 5: (29, 29),
    },
    # Iwai & Winter 2002 (Proc. ODP Sci. Results 178, ch.35 · Data Report ·
    # doi:10.2973/odp.proc.sr.178.235.2002). 도판 33장이 pdf 25~57 쪽이고
    # **캡션이 각 도판 위 같은 쪽에 있다**(1990 과 같은 배치, 위아래만 반대).
    # 디지털 원본이라 판마다 이미지 한 장(158 ppi)이 들었다 — 그림 하나하나는
    # 상자 검출로 가른다 (P38 3단계의 첫 편)
    "2002_iwai_winter_odp178_peninsula_taxonomy": {
        n: (n + 24, n + 24) for n in range(1, 34)
    },
    # P38 둘째 편. 120 ch.38 — 캡션이 도판 아래 같은 쪽에 있다. Plate 1 이 pdf p.33
    "1992_harwood_maruyama_odp120_kerguelen": {
        n: (n + 32, n + 32) for n in range(1, 20)
    },
    # P38 셋째 편. 119 ch.29 — 캡션이 도판 아래 같은 쪽에 있다. Plate 1 이 pdf p.46
    "1991_baldauf_barron_odp119_kerguelen_prydz": {
        n: (n + 45, n + 45) for n in range(1, 8)
    },
    # P38 넷째 편. 113 ch.44 — 캡션이 도판 아래 같은 쪽에 있다. Plate 1 이 pdf p.7
    "1990_gersonde_odp113_taxonomy": {
        n: (n + 6, n + 6) for n in range(1, 7)
    },
    # P38 · 113 ch.25 — 백악기 규조 영양세포(Gersonde & Harwood). 캡션이 도판 아래
    # 같은 쪽에 있다. Plate 1 이 pdf p.20
    "1990_gersonde_harwood_odp113_cretaceous_vegetative": {
        n: (n + 19, n + 19) for n in range(1, 20)
    },
    # P38 · 113 ch.26 — 백악기 휴면포자·황금조 낭포(Harwood & Gersonde). Plate 1 이 pdf p.13
    "1990_harwood_gersonde_odp113_cretaceous_resting_spores": {
        n: (n + 12, n + 12) for n in range(1, 12)
    },
    # P38 다섯째 편. 114 ch.5 — 캡션이 도판 아래 같은 쪽에 있다. Plate 1 이 pdf p.23
    "1991_fenner_odp114_pliocene_quaternary": {
        n: (n + 22, n + 22) for n in range(1, 4)
    },
    # P38 여섯째 편. DSDP 35 ch.36 — 캡션은 짝수 쪽(Plate 1 이 pdf p.38), 도판은
    # 다음 홀수 쪽이다
    "1976_schrader_dsdp35_southern_pacific": {
        n: (36 + 2 * n, 37 + 2 * n) for n in range(1, 16)
    },
    # P38 여덟째 편. 183 ch.9 — 디지털 권, 캡션이 도판 위에 같이 있다. Plate P4 는
    # 화산유리 SEM 이라 뺐다
    "2003_bohaty_odp183_kerguelen_neogene": {
        n: (n + 49, n + 49) for n in range(1, 4)
    },
    # P38 일곱째 편. DSDP 71 ch.25 — 캡션이 도판 아래에 같이 있다
    "1983_ciesielski_dsdp71_subantarctic": {
        n: (n + 24, n + 24) for n in range(1, 8)
    },
    # P38 · 114 ch.6 (Fenner 1991 팔레오세) — 273 과 같은 권, 캡션이 도판 아래 같은 쪽.
    # Plate 1 이 pdf p.22
    "1991_fenner_odp114_paleocene": {
        n: (n + 21, n + 21) for n in range(1, 12)
    },
    # P38 · 183 ch.6 (Arney 외 2003 · Site 1140) — 디지털 권, 캡션이 도판 위. Plate P1 이 pdf p.18
    "2003_arney_odp183_kerguelen_oligocene_miocene": {
        n: (n + 17, n + 17) for n in range(1, 5)
    },
    # P38 아홉째 편. DSDP 28 ch.12 — 274 처럼 캡션은 짝수 쪽(Plate 1 이 pdf p.26),
    # 도판은 다음 홀수 쪽이다
    "1975_mccollum_dsdp28_southern_ocean": {
        n: (24 + 2 * n, 25 + 2 * n) for n in range(1, 17)
    },
    # P38 DSDP 71 ch.23·24 (Gombos 1983 · Gombos & Ciesielski 1983) — 275 와 같은 권,
    # 캡션이 도판 아래에 같이 있다. ch.24 의 Plate 26 은 Rocella 가 모인 시야(×200)
    # 두 장이라 뺐다 — 낱개 그림이 아니다
    "1983_gombos_dsdp71_middle_eocene": {
        n: (n + 9, n + 9) for n in range(1, 9)
    },
    "1983_gombos_ciesielski_dsdp71_eocene_miocene": {
        n: (n + 26, n + 26) for n in range(1, 26)
    },
    # P38 · DSDP 35 ch.36 부록 III (Fenner, Schrader & Wienigk 1976 · 표층 플랑크톤).
    # 캡션은 짝수 쪽(Plate 1 이 pdf p.30), 도판은 다음 홀수 쪽이다
    "1976_fenner_dsdp35_plankton_southpacific": {
        n: (28 + 2 * n, 29 + 2 * n) for n in range(1, 15)
    },
    # P38 · DSDP 35 ch.36 부록 IV (Hajós 1976 · DSDP 29 상부 에오세~하부 올리고세).
    # 캡션 짝수 쪽(Plate 1 이 pdf p.18)·도판 홀수 쪽. Plate 18 은 archaeomonad·
    # 규질편모조류·해면 골편뿐이라 뺐다
    "1976_hajos_dsdp35_tasman_eocene": {
        n: (16 + 2 * n, 17 + 2 * n) for n in range(1, 26) if n != 18
    },
    # P38 아홉째 편. DSDP 29 ch.26 Hajós 1975 — 캡션이 따로 한 쪽에 있고 도판이 다음
    # 쪽(들)에 온다. 짝수·홀수가 섞여 표로 적는다. 14~17·39·40 은 규조가 아니라 뺐다
    "1975_hajos_dsdp29_cretaceous": {
        1: (30, 31),
        2: (32, 33),
        3: (32, 34),
        4: (35, 36),
        5: (37, 38),
        6: (39, 40),
        7: (41, 42),
        8: (43, 44),
        9: (43, 45),
        10: (46, 47),
        11: (48, 49),
        12: (50, 51),
        13: (52, 53),
        18: (59, 61),
        19: (62, 63),
        20: (62, 64),
        21: (65, 66),
        22: (67, 68),
        23: (69, 70),
        24: (69, 71),
        25: (72, 73),
        26: (74, 75),
        27: (76, 77),
        28: (78, 79),
        29: (78, 80),
        30: (81, 82),
        31: (81, 83),
        32: (84, 85),
        33: (84, 86),
        34: (87, 88),
        35: (87, 89),
        36: (90, 91),
        37: (90, 92),
        38: (93, 94),
    },
    # P38 · 119 ch.36 Fryxell 1991 (Eucampia antarctica 겨울·여름 단계) — 캡션이 도판
    # 아래에 같이 있다(pdf p.8~11). Figure 1~4 는 크기 분포 막대그래프라 뺐다
    "1991_fryxell_odp119_eucampia": {
        n: (n + 7, n + 7) for n in range(1, 5)
    },
    # P38 B 묶음. DSDP 87 ch.6 Akiba 1986 — 캡션이 도판 아래에 같이 있다(pdf p.60~89)
    "1986_akiba_dsdp87_north_pacific": {
        n: (n + 59, n + 59) for n in range(1, 31)
    },
    # P38 DSDP 36 ch.11 (Gombos 1977 · 포클랜드 고원) — 277 처럼 캡션은 짝수 쪽
    # (Plate 1 이 pdf p.30), 도판은 다음 홀수 쪽이다. Plate 41 은 퇴적물 시야
    # (×300) 두 장이라 뺐다 — 낱개 그림이 아니다
    "1977_gombos_dsdp36_falkland": {
        n: (28 + 2 * n, 29 + 2 * n) for n in range(1, 43) if n != 41
    },
    # P38 B 묶음. DSDP 19 ch.30 (Koizumi 1973 · 북태평양·베링해) — 274 처럼 캡션은 짝수
    # 쪽(Plate 1 이 pdf p.36), 도판은 다음 홀수 쪽이다
    "1973_koizumi_dsdp19_north_pacific": {
        n: (34 + 2 * n, 35 + 2 * n) for n in range(1, 9)
    },
    # P38 B 묶음. DSDP 18 ch.17 (Schrader 1973 · 북동태평양) — 캡션 짝수 쪽
    # (Plate 1 이 pdf p.74), 도판 다음 홀수 쪽
    "1973_schrader_dsdp18_northeast_pacific": {
        n: (72 + 2 * n, 73 + 2 * n) for n in range(1, 27)
    },
    # P38 C 묶음. DSDP 39 ch.1 Fenner 1977 — 274 처럼 캡션은 짝수 쪽(Plate 1 이 pdf p.60),
    # 도판은 다음 홀수 쪽이다
    "1977_fenner_dsdp39_atlantic": {
        n: (58 + 2 * n, 59 + 2 * n) for n in range(1, 38)
    },
    # P38 C 묶음. DSDP 38 ch.30 (Schrader & Fenner 1976 · 노르웨이해) — 캡션 짝수 쪽
    # (Plate 1 이 pdf p.90), 도판 다음 홀수 쪽. 45판
    "1976_schrader_fenner_dsdp38_norwegian_sea": {
        n: (88 + 2 * n, 89 + 2 * n) for n in range(1, 46)
    },
}

# 논문 → 도판 → {그림 번호: 캡션에 찍힌 학명}
CAPTIONS = {
 "1936_skvortzov_ampen_neogene": {
  1: {
   1: "Melosira ambigua (Grun.) O. Mull. status B.",
   2: "Melosira ambigua (Grun.) O. Mull. status B.",
   3: "Melosira distans (Ehr.) Kutz.",
   4: "Melosira varians C. A. Ag. Auxospore",
   5: "Tetracyclus emarginatus (Ehr.) W. Smith",
   6: "Diatoma anceps (Ehr.) Grun.",
   7: "Stepanodiscus carconensis Grun.?",
   8: "Melosira granulata (Ehr.) Ralfs status y.",
   9: "Melosira varians C. A. Ag. Auxospore",
   10: "Tetracyclus emarginatus (Ehr.) W. Smith",
   11: "Synedra Vaucheriae Kutz. var. truncata (Grev.) Grun.",
   12: "Eunotia monodon Ehr. var. koreana var. nov. fo. undulata fo. nov.",
   13: "Eunotia monodon Ehr. var. koreana var. nov.",
   14: "Eunotia monodon Ehr. var. koreana var. nov.",
   15: "Eunotia kocheliensis O. Mull.",
   16: "Melosira varians C. A. Ag. Auxospore",
   17: "Tetracyclus emarginatus (Ehr.) W. Smith",
   18: "Gomphonema vastum Hust. var. elongata Skv.",
   19: "Eunotia monodon Ehr. var. koreana var. nov.?",
   20: "Eunotia monodon Ehr. var. koreana var. nov.",
   21: "Synedra Vaucheriae Kutz. var. truncata (Grev.) Grun.",
   22: "Achnanthes koreana sp. nov.",
   23: "Eunotia monodon Ehr. var. koreana var. nov. fo. undulata fo. nov.",
   24: "Eunotia monodon Ehr. var. koreana var. nov. fo. undulata fo. nov.",
   25: "Eunotia monodon Ehr. var. asiatica var. nov.",
   26: "Melosira varians C. A. Ag. Auxospore",
   27: "Navicula mutica Kutz. var. fossilis var. nov.",
   28: "Navicula mutica Kutz. var. Chonii (Hilse) Grun. forma",
   29: "Gomphonema lanceolatum Ehr. var. insignis (Greg.) Cleve",
   30: "Eunotia monodon Ehr. var. koreana var. nov.",
   31: "Eunotia praerupta Ehr.",
   32: "Eunotia holoturia sp. nov.",
   33: "Eunotia monodon Ehr. var. koreana var. nov.",
   34: "Eunotia holoturia sp. nov.",
   35: "Eunotia monodon Ehr. var. asiatica var. nov.",
   36: "Eunotia pectinalis (Kutz.) Rabh.",
   37: "Eunotia praerupta Ehr.",
  },
  2: {
   1: "Navicula koreana sp. nov.",
   2: "Stauroneis signata (Meister) Skv. nov. com.",
   3: "Eunotia tropica Hust.",
   4: "Eunotia monodon Ehr. var. major (W. Smith) Hust. fo. bidens (W. Smith)",
   5: "Eunotia praerupta Ehr. var. bidens Grun.",
   6: "Eunotia praerupta Ehr. var. bidens Grun.",
   7: "Eunotia monodon Ehr. var. asiatica var. nov.",
   8: "Eunotia praerupta Ehr. var. bidens Grun.",
   9: "Eunotia gracilis (Ehr.) Rabh.",
   10: "Eunotia monodon Ehr. var. major (W. Smith) Hust.",
   11: "Eunotia praerupta Ehr. var. bidens Grun.",
   12: "Eunotia praerupta Ehr.",
   13: "Fragilaria Harrissonii W. Smith var. dubia Grun.",
   14: "Fragilaria virescens Ralfs",
   15: "Eunotia monodon Ehr. var. major (W. Smith) Hust. fo. bidens (W. Smith)",
   16: "Gomphonema parvulum (Kutz.) Grun. var. micropus (Kutz.) Cleve",
   17: "Eunotia praerupta Ehr.",
   18: "Eunotia holoturia sp. nov.",
   19: "Navicula soodensis Krasske.",
  },
  3: {
   1: "Eunotia monodon Ehr. var. asiatica var. nov.",
   2: "Stauroneis javanica Grun.",
   3: "Pinnularia koreana sp. nov.",
   4: "Pinnularia cardinalis (Ehr.) W. Smith",
   5: "Pinnularia distinguenda Cleve fo. angustior fo. nov.",
   6: "Achnanthes inflata Kutz.",
   7: "Pinnularia acrosphaeria Breb.",
   8: "Navicula mutica Kutz. var. fossilis var. nov.",
   9: "Pinnularia isostauron (Ehr?) Grun. var. koreana var. nov.",
   10: "Pinnularia brevicostata Cleve",
   11: "Pinnularia cardinalis (Ehr.) W. Smith",
   12: "Pinnularia appendiculata (Ag.) Cleve var. paeninsulae-koreana var. nov.",
  },
  4: {
   1: "Pinnularia brevicostata Cleve",
   2: "Pinnularia gentilis (Donk.) Cleve var. neogenica var. nov.",
   3: "Nitzschia plana Smith",
   4: "Pinnularia stomatophora Grun.",
   5: "Pinnularia nobilis Ehr. var. parallela var. nov.",
   6: "Pinnularia brevicostata Cleve",
   7: "Pinnularia brevicostata Cleve",
   8: "Pinnularia gibba Ehr. var. linearis Hust.",
   9: "Hantzschia amphioxys (Ehr.) Grun. var. xerophila Grun.",
   10: "Gomphonema constrictum Ehr. with anomal striae",
   11: "Pinnularia episcopalis Cleve fo. neogena fo. nov.",
  },
 },
 # 1993 Chaetoceros — **기재문에서 모았다**(pdf 9~23의 가운데 정렬 줄).
 # 캡션 쪽이 없어서 `종명 줄 + 바로 아래 Pl. 줄` 을 짝지었다.
 # **한 종이 도판 여럿에 나오고 한 도판에 그림 여럿을 갖는다.**
 # `?` 가 붙은 것은 원문이 동정을 의심한 자리다(fig 12·22·24).
 "1993_lee_chaetoceros_yeonil": {
  1: {
   1: "Chaetoceros lauderi Ralfs in Lauder, 1864",
   2: "Chaetoceros subsecundus (Grunow) Hustedt, 1930",
   3: "Chaetoceros subsecundus (Grunow) Hustedt, 1930",
   4: "Chaetoceros subsecundus (Grunow) Hustedt, 1930",
   5: "Chaetoceros compressus Lauder, 1864",
   7: "Chaetoceros amanita Cleve-Euler, 1915",
   9: "Chaetoceros amanita Cleve-Euler, 1915",
   10: "Chaetoceros sp. B",
   6: "Chaetoceros coronatus Gran., 1897",
   8: "Chaetoceros costatus Pavillard, 1911",
   11: "Chaetoceros furcellatus Bail., 1873",
   12: "Chaetoceros costatus Pavillard, 1911",
   13: "Chaetoceros cinctus Gran, 1897",
   15: "Dossetia sp.",
   16: "Stephanopyxis lineata (Ehrenberg) Forti, 1912",
   19: "Pterotheca carinifera (Grunow) Forti, 1909",
   21: "Chaetoceros sp. A",
   24: "Xanthiopyxis acrolopha Forti, 1912",
  },
  2: {
   1: "Goniothecium rogersii Ehrenberg, 1843",
   2: "Stephanogonia hanzawae Kanaya, 1959",
   5: "Chaetoceros dicladia Castracane, 1886",
   6: "Chaetoceros dicladia Castracane, 1886",
   10: "Liradiscus asperulus Andrews, 1976",
   13: "Liradiscus bipolaris Lohman, 1948",
   18: "Cladogramma californicium Ehrenberg, 1854",
   19: "Dossetia sp.",
   27: "Chaetoceros dicladia Castracane, 1886",
   3: "Stephanogonia hanzawae Kanaya, 1959",
   4: "Chaetoceros lauderi Ralfs in Lauder, 1864",
   7: "Chaetoceros lauderi Ralfs in Lauder, 1864",
   8: "Stephanogonia hanzawae Kanaya, 1959",
   9: "Pseudopyxilla americana (Ehr.) Forti, 1909",
   12: "Xanthiopyxis ovalis Lohman, 1938",
   14: "Xanthiopyxis sp. A",
   16: "Goniothecium tenue Brun, 1894",
   17: "Pterotheca carinifera (Grunow) Forti, 1909",
   20: "Stephanopyxis corona (Ehrenberg) Grunow, 1882",
   23: "Liradiscus ovalis Greville, 1865a",
   24: "Goniothecium tenue Brun, 1894",
   25: "Liradiscus ovalis Greville, 1865a",
  },
  3: {
   1: "Stephanogonia actinoptychus (Ehr.) Grunow, 1882",
   2: "Goniothecium odontella Ehrenberg, 1854",
   3: "Stephanopyxis corona (Ehrenberg) Grunow, 1882",
   4: "Pterotheca danica Grunow",
   5: "Chaetoceros sp. C",
   6: "Chaetoceros sp. C",
   8: "Chaetoceros compressus Lauder, 1864",
   9: "Goniothecium rogersii Ehrenberg, 1843",
   10: "Pterotheca carinifera (Grunow) Forti, 1909",
   11: "Chaetoceros vanheurecki Gran, 1897",
   12: "Chaetoceros seiracanthus Gran, 1897",
   15: "Chaetoceros coronatus Gran., 1897",
   16: "Liradiscus bipolaris Lohman, 1948",
   18: "Chaetoceros subsecundus (Grunow) Hustedt, 1930",
   19: "Dossetia sp.",
   22: "Xanthiopyxis globosa Ehrenberg, 1845",
   26: "Goniothecium odontella Ehrenberg, 1854",
   28: "Chaetoceros lorenzianus Grunow, 1863",
   29: "Chaetoceros dicladia Castracane, 1886",
  },
 },
 # 1992 철원 갈말면 제4기 규조토 — 도판 앞 쪽의 `Plate N` 목록에서 옮겼다.
 # **A-I ~ A-V 는 시료 이름이다**(그 그림이 어느 시료에서 나왔나) — 여기서는
 # 이름만 든다. 출현 기록 층으로 갈 값이라 도판 표에 섞지 않는다
 "1992_lee_galmal_quaternary_flora": {
  1: {
   1: "Achnanthes lanceolata (Breb.) Grun. var. dibia Grunow",
   2: "Achnanthes lanceolata (Breb.) Grun. var. omissa Reimer",
   3: "Cyclotella meneghiniana Kutzing",
   4: "Cyclotella stelligrta Cleve and Grunow",
   5: "Cocconeis plancentula (Ehr.) var. euglypta (Ehr.) Cleve",
   6: "Coscinodiscus lacustris Geunow",
   7: "Cocconeis fluviatillis Wallace",
   8: "Amphora pediculus (Kutz.) Grunow",
   9: "Cyclotella sp.",
   10: "Cyclotella comta (Ehr.) Kutzing",
   11: "Cymbella sp. A",
   12: "Cymbella minuta Hilse ex Rabh.",
   13: "Cymbella sinuata Gregory",
   14: "Caloneis sp.",
   15: "Diploneis ovalis (Hilse) Cleve",
   16: "Cymbella sp. B",
   17: "Cymbella hebridica Grunow ex Cleve",
   18: "Cymbella sp. C",
   19: "Cymbella cymbiformis var. nonpunctata Font.",
   20: "Cymbella leptoceros (Ehr.) Grunow",
   21: "Diploneis oblongella (Naeg. ex Kutzing) Ross",
   22: "Diploneis elliptica (Kutz.) Cleve",
   23: "Cymbella turmida (Breb.) Van Heurck",
  },
  2: {
   1: "Diploneis sp.",
   2: "Fragilaria construens var. binodis (Ehr.) Grunow",
   3: "Fragilaria construens (Ehr.) Grunow",
   4: "Fragilaria construens var. venter (Ehr.) Grunow",
   5: "Fragilaria pinnate var. elliptical Schumann",
   6: "Fragilaria pinnate var. minutissima Grunow",
   7: "Fragilaria sp. A",
   8: "Eunotia monodon var. koreana Skvortzov",
   9: "Fragilaria pinnate var. parallel Mayer",
   10: "Gomphonema acuminatum var. coronata (Ehr.) W. Smith",
   11: "Fragilaria pinnate var. parallel Mayer",
   12: "Fragilaria striatula Lyngbye",
   13: "Gomphonema brasiliense Grunow",
   14: "Epithemia sorex Kutzing",
   15: "Gomphonema truncatum Ehrenberg",
   16: "Gomphonema parvulum Kutzing",
   17: "Cocconeis sp. aff. Cocconeis costata Gregory",
   18: "Feagilaria sp. B",
   19: "Gomphonema parvulum Kutzing",
   20: "Gomphonema clevei Fricke",
   21: "Gomphonema acuminatum var. pusilla Grunow",
   22: "Gomphonema sphaerophorum Ehrenberg",
   23: "Gomphonema subtile var. sagitta (Schum.) Cleve",
   24: "Fragilaria vaucheria var. capitellata Peters",
  },
  3: {
   1: "Melosira granulata (Ehr.) Ralfs",
   2: "Melosira granulata var. angustissima Muller",
   3: "Melosira varians Agadh",
   4: "Navicula sp. B",
   5: "Navicula latens Krasske",
   6: "Navicula mourneis Patrick",
   7: "Nitzschia amphibia Grunow",
   8: "Navicula gottlandica Grunow",
   9: "Nitzschia amphibia Grunow",
   10: "Navicula amohibole Cleve",
   11: "Navicula psedoscutiformis Hustedt",
   12: "Synedra parastica (W. Smith) Hustedt",
   13: "Nitzschia frustulum (Kutz.) Grunow",
   14: "Nitzschia palea (Kutz.) W. Smith",
   15: "Nitzschia amphibia Grunow",
   16: "Gomphonema sp.",
   17: "Navivla radiosa var. tenella (Breb. ex Kutzing) Grunow",
   18: "Pinnularia sp. A",
   19: "Synedra sp. B",
   20: "Pinnularia sp. B",
   21: "Surirella sp.",
   22: "Navicula laterostrata Hustedt",
   23: "Navicula pupula fo. rectangularis (Greg.) Grunow",
  },
  4: {
   1: "Synedra arcus Kutzing",
   2: "Tabularia fenestrata (Lynb.) Kutzing",
   3: "Stauroneis sp.",
   4: "Synedra sp. A",
   5: "Nitzschia sp.",
   6: "Pleurosigma salinarum Grunow",
   7: "Fragilaria vaucheria var. capitellata Peters",
   8: "Gomphonema affine var. insigne (Greg.) Andrew",
   9: "Navicula sp. A",
  },
 },
 # 1985 Akiba & Yanagisawa — 캡션 절을 정규식으로 긁은 것(부록 38종 검산 마침).
 # `tools/data/ak85_captions.json` 을 만드는 도구는 `tools/parse_dsdp87_captions.py`
 "1985_akiba_yanagisawa_dsdp87_zonal_markers": _load_ak85_captions(),
 # 2017 울릉분지 — 도판 밑 문장형 캡션에서 그대로 옮겼다("Figs A-C. …").
 # 그림 번호가 글자라 `figtag` 가 그대로 파일 이름에 쓴다
 "2017_yun_ulleung_basin": {
  1: {
   "A": "Coscinodiscus asteromphalus",
   "B": "Coscinodiscus asteromphalus",
   "C": "Coscinodiscus asteromphalus",
   "D": "C. centralis",
   "E": "C. centralis",
   "F": "Actinoptychus senarius",
   "G": "Actinoptychus senarius",
   "H": "Actinocyclus curvatulus",
   "I": "A. octonarius",
   "J": "A. octonarius",
   "K": "Cyclotella sp.",
   "L": "Thalassiosira curviseriata",
   "M": "T. eccentrica",
   "N": "T. mala",
   "O": "Paralia sulcata",
   "P": "Paralia sulcata",
   "Q": "Paralia sulcata",
   "R": "Navicula sp.",
   "S": "Thalassionema faruenfeldii",
   "T": "Th. Nitzschioides",
  },
 },
 # 1994 남양만 — "PLATE 1" 목록(p11)에서 그대로 옮겼다. 원문이 각주에
 # 시료·깊이(VC-8/VC-10/VC-Y1, cm)를 함께 적어 뒀지만 그것은 출현 기록
 # 쪽 일이라 여기 이름에는 안 섞는다(`devlog/20260828_170` 에 표로 남겼다).
 # **Fig 7·27 은 원문 철자가 다르다**(weissflogii vs weissflogia) — 고치지 않았다
 "1994_lee_namyangman_tidal_flat": {
  1: {
   1: "Cyclotella striata",
   2: "Cyclotella striata",
   3: "Podosira stelliger",
   4: "Actinocyclus ehrenbergii",
   5: "Coscinodiscus nitidus",
   6: "Thalassiosira eccentrica",
   7: "Diploneis weissflogii",
   8: "Paralia sulcata",
   9: "Paralia sulcata",
   10: "Actinocyclus curvatulus",
   11: "Actinoptychus undulatus (=A. senarius)",
   12: "Triceratium dubium",
   13: "Paralia sulcata (girdle view)",
   14: "Thalassiosira oestrupii",
   15: "Surirella fastuosa var. recedens",
   16: "Tryblioptychus cocconeiformis",
   17: "Actinoptychus splendens",
   18: "Grammatophora marina",
   19: "Thalassiosira lineata",
   20: "Nitzschia sigmaformis",
   21: "Trachyneis aspera",
   22: "Thalassionema nitzschioides",
   23: "Thalassionema nitzschioides",
   24: "Nitzschia granulata",
   25: "Delphineis surirella (=Rhaponeis surirella)",
   26: "Rhaponeis amphiceros",
   27: "Cymatotheca weissflogia",
   28: "Actinocyclus ehrenbergii var. tenella",
   29: "Thalassiosira decipiens",
   30: "Nitzschia punctata",
   31: "Epithemia turgida",
  },
 },
 # 1993 남해(Bae·Lee) — 두 판 다 자기 도판 바로 앞 쪽 캡션에서 그대로
 # 옮겼다. **Fig2 는 `Actinocyclus splendens`, Fig19 는 `Actinoptychus
 # splendens`다** — 같은 논문 안에서 속이 다르게 찍혔다(오식으로 보이나
 # 원문 그대로 둘 다 남긴다). 괄호 앞 공백도 원문 그대로다(`Podosira`
 # 는 공백 없이, `Delphineis`·`Coscinodiscus oculus - iridis` 는 있다)
 "1993_bae_lee_south_sea_surface": {
  1: {
   1: "Coscinodiscus oculus - iridis",
   2: "Thalassiosira eccentrica",
   3: "Thalassiosira sp. A",
   4: "Coscinodiscus nitidus",
   5: "Cyclotella striata",
   6: "Paralia sulcata",
   7: "Podosira sp. A(= P. stelliger ?)",
   8: "Aulidiscus caelatus",
   9: "Thalassiosira oestrupii",
   10: "Triceratium favus",
   11: "Paralia sulcata(girdle view)",
   12: "Biddulphia pulchella",
   13: "Thalassiosira lineata",
   14: "Paralia sulcata",
   15: "Nitzschia cocconeiformis",
   16: "Surirella fastuosa var. recedens",
   17: "Cocconeis scutellum",
   18: "Thalassionema nitzschioides",
   19: "Trachyneis aspera",
   20: "Nitzschia sigma",
  },
  2: {
   1: "Actinoptychus undulatus",
   2: "Actinocyclus splendens",
   3: "Actinocyclus ehrenbergii",
   4: "Diploneis bombus",
   5: "Tryblioptychus cocconeiformis",
   6: "Rhaphoneis amphiceros",
   7: "Grammatophora marina",
   8: "Actinocyclus ehrenbergii",
   9: "Nitzschia granulata",
   10: "Nitzschia granulata",
   11: "Delphineis surirella (=Rhaphoneis surirella)",
   12: "Arachnoidiscus ehrenbergii",
   13: "Nitzschia cocconeiformis",
   14: "Nitzschia granulata",
   15: "Actinocyclus ehrenbergii",
   16: "Actinocyclus ehrenbergii",
   17: "Cyclotella striata",
   18: "Coscinodiscus oculus - iridis",
   19: "Actinoptychus splendens",
   20: "Actinoptychus undulatus",
  },
 },
 # 2001 브랜스필드(Bak/Park 외) — 남극, 도판 밑에 문장형이 아니라 번호
 # 목록형 캡션이 붙는다(1936 류와 다르다). 원문에 시추공(GC98-08)·깊이·
 # SEM 배율이 함께 있지만 이름에는 안 섞는다(devlog 170 의 1994 와 같은 자리
 # — 나중에 Occurrence 로 갈 값이라 devlog 표로만 남긴다)
 "2001_park_bransfield_paleoenv": {
  1: {
   1: "Actinocyclus actinochilus (Ehrenberg) Simonsen",
   2: "Asterompharus hookeri Ehrenberg",
   3: "Chaetoceros resting spores",
   4: "Chaetoceros resting spores",
   5: "Cocconeis costata Gregory",
   6: "C. fasciolata (Ehrenberg) Brown",
   7: "Actinocyclus ingens Rattray",
   8: "Asterompharus palvulus Karsten",
   9: "Coscinodiscus furcatus Karsten",
   10: "Fragilariopsis seperanda Hustedt",
   11: "Coscinodiscus asteromphalus Ehrenberg",
   12: "Melosira sol (Ehrenberg) Kutzing",
   13: "Thalassiosira elliptipora Donahue",
   14: "Porosira gracilis (Grunow) Jorgensen",
   15: "Eucampia antarctica (Castracane) Mangin",
   16: "Thalassiosira lentignosa Karsten",
   17: "T. eccentrica (Ehrenberg) Cleve",
   18: "T. gracilis (Karsten) Hustedt",
   19: "T. antarctica Comber",
   20: "Actinocyclus actinochilus (Ehrenberg) Simonsen",
   21: "Licomphora abbreviata Agardh",
   22: "Odontella weissflogii (Janisch) Grunow",
   23: "Dactyliosolen antarcticus Castracane",
   24: "Actinocyclus curvatulus Janisch",
   25: "Fragilariopsis ritscheri Hustedt",
   26: "Rhizosolenia hebetata f. bidens Heiden",
   27: "Fragilariopsis sublineata (Van Heurck) Hasle",
   28: "F. obliquecostata (Van Heurck) Hasle",
   29: "Thalassiothrix longissima Cleve and Grunow",
   30: "Acanthes brevipes var. angustata (Cleve) Grunow",
   31: "Gomphonema intricatum Kutzing",
   32: "Cocconeis fasciolata (Ehrenberg) Brown",
  },
  2: {
   1: "Thalassiosira antarctica Comber",
   2: "Actinocyclus actinochilus (Ehrenberg) Simonsen",
   3: "Thalassiosira eccentrica (Ehr.) Cleve",
   4: "Actinocyclus octonarius",
   5: "Porosira glacialis (Grunow) Jorgensen",
   6: "Coscinodiscus furcatus Karsten",
   7: "Fragilariopsis lineata Hasle",
   8: "F. kerguelensis (O'Meara) Hustedt",
   9: "F. cylindrus (Grunow) Krieger",
   10: "F. curta (V. Heurck) Hasle",
   11: "F. ritscheri Hustedt",
   12: "Rhizosolenia styliformis Brightwell",
   13: "Navicula directa Smith",
  },
 },
 # 1975 포항·감포(Lee) — 목록형 캡션(p11, 두 판이 한 쪽에 같이 있다).
 # 표본번호(KUDG-…)·시료·지층·지름·배율이 함께 있지만 이름만 옮긴다
 "1975_lee_pohang_gampo_neogene": {
  1: {
   1: "Actinocyclus ingens Rattray",
   2: "Actinocyclus ingens Rattray",
   3: "Coscinodiscus vetustissimus Pant.",
   4: "Coscinodiscus oculus-iridis Ehr.",
   5: "Coscinodiscus marginatus Ehr.",
   6: "Actinocyclus curvatulus Jan.",
   7: "Coscinodiscus curvatulus Grun.",
   8: "Melosira sulcata (Ehr.) Kütz.",
   9: "Coscinodiscus papillosus Hajós",
   10: "Actinoptychus senarius Ehr.",
   11: "Chaetoceros sp.",
   12: "Coscinodiscus argus Ehr.",
  },
  2: {
   1: "Xanthiopyxis ovalis Lohm.",
   2: "Stephanopyxis turris Ralfs",
   3: "Stephanopyxis cfr. ferox (Grev.) Ralfs",
   4: "Melosira islandica O Müll.",
   5: "Stephanogonia hanzawae Kanaya",
   6: "Fragilaria bituminosa var. curta Pant.",
   7: "Fragilaria bituminosa var. minor Pant.",
   8: "Fragilaria bituminosa var. elongata Pant.",
   9: "Thalassiothrix longissima Cleve & Grun.",
   10: "Thalassionema nitzschioides Grun.",
   11: "Grammatophora strict var. fossilis Grun.",
   12: "Dictyocha crux Ehr.",
   13: "Denticula lauta Bail.",
   14: "Denticula hustedtii Simonsen & Kanaya",
   15: "Biddulphia areolata Hajós",
   16: "Liradiscus bipolaris Lohm.",
   17: "Coscinodiscus lineatus Ehr.",
  },
 },
 # 1986 남한 신제3기(Lee) — 목록형 캡션, 세 판 각자 바로 뒤 쪽에서 옮겼다.
 # 표본번호(RC12-381/383, 피스톤코어)·지름·배율이 함께 있지만 이름만 든다
 "1986_lee_se_korea_neogene": {
  1: {
   1: "Coscinodiscus oculus-iridis Ehrenberg",
   2: "Coscinodiscus marginatus var. fossilis Jouse",
   3: "Coscinodiscus marginatus Ehrenberg",
   4: "Coscinodiscus obscurus Schmidt",
   5: "Thalassiosira antiqua (Grun.) Cleve-Euler",
   6: "Actinocyclus curvatulus Janish in Schmidt",
   7: "Coscinodiscus pilicatus Grunow",
   8: "Thalassiosira eccentricus var. leasareolatus Kanaya",
   9: "Thalassiosira convexa Mukhina",
   10: "Coscinodiscus temperei Brun.",
   11: "Caldogramma california Ehrenberg",
   12: "Coscinodiscus tabularis? Grunow",
   13: "Thalassiosira oestrupii (Osterfeld) Proskina-Lavrenko",
   14: "Stephanopyxis schenckii Kayna",
   15: "Stephanopyxis horridus Koizumi",
   16: "Thalassiosira plicata Schrader",
   17: "Xanthiopyxis ovalis Lohman",
   18: "Hemidiscus simplicissimus Hanna and Grant",
   19: "Coscinodiscus endoi Kanaya",
   20: "Triceratium condercorum Brig.",
   21: "Goniothecium odontella Ehrenberg",
   22: "Nitzschia porteri Frenguelli",
   23: "Denticulopsis kamtschatica (Zabelina) Simonsen",
   24: "Denticulopsis hustedtii (Simonsen and Kanaya) Simonsen",
   25: "Denticulopsis hustedtii (Simonsen and Kanaya) Simonsen",
   26: "Goniothecium tenue Brun.",
   27: "Thalassiothrix longissima Cleve and Grunow",
  },
  2: {
   1: "Actinocylcus ingens (undulated type) Rattray",
   2: "Actinocyclus ingens (flaty type) Rattray",
   3: "Coscinodiscus vetustissima Pantocsek",
   4: "Coscinodiscus lineatus Ehrenberg",
   5: "Actinoptychus undulatus (Bail.) Ralfs",
   6: "Actinocyclus ehrenbergi Ralfs in Pritchard",
   7: "Stephanopyxis corona (Ehr.) Grunow",
   8: "Actinocyclus ehrenbergi var. tenella (Breb.) Hustedt",
   9: "Coscinodiscus stellaris Roper",
   10: "Melosira clavigera Grunow",
   11: "Stephanopyxis lineatus (Ehr.) Forti",
   12: "Melosira sulcata Kutzing",
   13: "Stephanogonia hanzawae Kanaya",
   14: "Coscinodiscus nodulifer Schmidt",
   15: "Coscinodiscus perferatus Ehrenberg",
   16: "Stephanopyxis turris Ralfs",
   17: "Liradiscus asperalus Andrew",
   18: "Denticulopsis praedimorpha Akiba",
   19: "Coscinodiscus lewisianus Greville",
   20: "Liradiscus biopolaris Lohman",
   21: "Denticulopsis hustedtii (Kanaya and Simonsen) Simonsen",
   22: "Denticulopsis lauta (Bailey) Simonsen",
  },
  3: {
   1: "Mastogloria splendida (Gregory) Cleve",
   2: "Craspedodiscus rhombicus Grunow",
   3: "Asteromphalus hungarica Pantocsek",
   4: "Thalassiosira nordenskioeldii Cleve",
   5: "Rhaphoneis amphiceros (Ehr.) Ehrenberg",
   6: "Mediaria splendida Sheshukova-Poretskaya",
   7: "Biddulphia areolata Hajos",
   8: "Goniothecium odontella Ehrenberg",
   9: "Diploneis major Cleve",
   10: "Diploneis crabro Ehrenberg",
   11: "Denticulopsis lauta (Bailey) Simonsen",
   12: "Nitzschia porteri Frenguelli",
   13: "Endictya oceanica Ehrenberg",
   14: "Rhizosolenia miocenica Schrader",
   15: "Nitzschia evenscene Schrader",
   16: "Synedra jouseana Sheshukova-Poretzkaya",
   17: "Grammatophora marina (Lynabye) Kutzing",
   18: "Entopya australis var. gigantea Greville",
  },
 },
 # 1996 브랜스필드 코어(남극) — **OCR 서버(175)로 초안을 뽑고 렌더 대조로
 # 고쳤다.** 문장형 캡션(`Fig. N. 학명, 시료-깊이`)이라 그대로 옮겼다.
 # OCR 이 조용히 정상화한 자리 다섯을 원문대로 되돌렸다 — pl1 fig3
 # `curvatus`→`curvatulus`, fig13 `Castracana`→`Castracane`, pl2 fig24
 # `broken`→`brocken`(원문 오식, 다른 자리는 유지됨), pl4 fig16
 # `Lyngby`→`Lyngbye`, pl5 fig3 `Castrcane`→`Castracane`·fig4
 # `actinochilus`→`actinochillus`(같은 종의 pl1 fig4 표기와 맞춘다 —
 # 원문이 실제로 그렇게 두 벌 다 찍혀 있다). 시료·깊이는 안 옮긴다
 # (1994·2001 과 같은 방침 — devlog 176 표로 남긴다)
 "1996_lee_bransfield_cores": {
  1: {
   1: "Thalassiosira lentiginosa (Janisch) Fryxell",
   2: "Thalassiosira lineata Jouse",
   3: "Actinocyclus curvatulus Jan. in A. Schmidt",
   4: "Actinocyclus actinochillus (Ehr.) Simonsen",
   5: "Schimperiella antarctica Karsten",
   6: "Eucampia balaustium Castracana",
   7: "Thalassiosira antarctica Comber",
   8: "Thalassiosira antarctica Comber",
   9: "Thalassiosira antarctica Comber",
   10: "Rhizosolenia hebetata f. bidens Heiden",
   11: "Asteromphalus palvulus Karsten",
   12: "Cocconeis fasciolata (Ehr.) Brown",
   13: "Corethron criophilum Castracane",
   14: "Stellarima stellaris (Roper) Hasle",
   15: "Cocconeis costata Gregory",
  },
  2: {
   1: "Thalassiosira eccentrica (Ehr.) Cleve",
   2: "Coscinodiscus tabularis ? Gran.",
   3: "Asteromphalus palvulus Karsten",
   4: "Amphora sp. (A. egregia ?)",
   5: "Nitzschia kerguelensis (O' Meara) Hasle",
   6: "Nitzschia kerguelensis (O'Meara) Hasle",
   7: "Nitzschia ritscheri (Hust.) Hasle",
   8: "Nitzschia obliquecostata (Van Heurck) Hasle",
   9: "Nitzschia lineata (Castracane) Hasle",
   10: "Nitzschia sublineata Hasle",
   11: "Cocconeis costata Gregory",
   12: "Nitzschia angulata (O'Meara) Hasle",
   13: "Nitzschia sublineata Hasle",
   14: "Nitzschia obliquecostata (Van Heurck) Hasle",
   15: "Grammatophora serpentina (Ralfs) Ehrenberg",
   16: "Nitzschia sublineata Hasle",
   17: "Syndra sp.",
   18: "Nitzschia separanda (Hust.) Hasle",
   19: "Nitzschia curta (Van Heurck) Hasle",
   20: "Nitzschia cylindrus (Grunow) Hasle",
   21: "Nitzschia separanda (Hust.) Hasle",
   22: "Nitzschia curta (Van Heurck) Hasle",
   23: "Rhizosolenia styliformis Brightwell",
   24: "Thalassiothrix longissima Cleve and Grunow",
  },
  3: {
   1: "Coscinodiscus asteromphalus Ehrenberg",
   2: "Actinocyclus octonarius Ehrenberg",
   3: "Actinocyclus octonarius var. tenella (Breb.) Hendey",
   4: "Thalassiosira gracilis (Karsten) Hustedt",
   5: "Melosira sol (Ehr.) Kutzing",
   6: "Fricker lewisiana ? (Grev.) Heiden in Schmidt",
   7: "Thalassiosira tumida (Janisch) Hasle",
   8: "Amphora ovalis (Kutz.) Kutzing",
   9: "Chaetoceros bulbosum (Ehr.) Heiden",
   10: "Actinocyclus ingens Rattray",
   11: "Navicula directa (Wm. Smith) Ralfs in Pritchard",
   12: "Nitzschia sp.",
   13: "Navicula praetexta (Ehr.) Gregory",
   14: "Rhizosolenia alata f. inermis (Castracane) Hustedt",
  },
  4: {
   1: "Thalassiosira sp. A",
   2: "Thalassiosira lentiginosa (Janisch) Fryxell",
   3: "Roperia tesselata (Roper) Grunow",
   4: "Coscinodiscus stellaris var. symbolophorus (Grun.) Jorgensen",
   5: "Thalassiosira antarctica Comber",
   6: "Dactyliosolen antarctica Castracane",
   7: "Stephanopyxis turris (Grev. & Arnott) Ralfs",
   8: "Actinocyclus karstenii Van Heurck",
   9: "Navicula peregrina (Ehr.) Kutzing",
   10: "Nitzschia barbieri M. Per.",
   11: "Achnanthes brevipes var. angustata (Grev.) Cleve",
   12: "Gomphonema intricatum Kutzing",
   13: "Licmophora decora Heiden and Kolbe",
   14: "Denticulopsis hustedtii ? Simonsen and Kanaya",
   15: "Achnanthes sp. ?",
   16: "Grammatophora marina (Lyngbye) Kutzing",
   17: "Thalassiosira elliptipora Donahue",
   18: "Nitzschia lineata (Castracane) Hasle",
   19: "Nitzschia curta (Van Heurck) Hasle",
   20: "Nitzschia cylindrus (Grunow) Hasle",
   21: "Denticulopsis sp.",
   22: "Nitzschia curta (Van Heurck) Hasle",
   23: "Grammatophora arcuata Ehrenberg",
   24: "Nitzschia angularis Smith",
  },
  5: {
   1: "Asteromphalus parvulus Karsten",
   2: "Cocconeis fasciolata (Ehr.) Brown",
   3: "Corethron criophilum Castracane",
   4: "Actinocyclus actinochillus (Ehr.) Simonsen",
   5: "Chaetoceros bulbosum (Ehr.) Heiden",
   6: "Cocconeis costata Gregory",
   7: "Eucampia balaustium Castracane",
   8: "Thalassiosira lentiginosa (Janisch) Fryxell",
   9: "Nitzschia kerguelensis (O'Meara) Hasle",
   10: "Nitzschia kerguelensis (O'Meara) Hasle",
   11: "Nitzschia lineata (Castracane) Hasle",
   12: "Nitzschia obliquecostata (Van Heurck) Hasle",
  },
 },
 # 1991 연일층군(생층서) — P22 여덟 편 중 가장 크다(119개). OCR 초안을
 # 200dpi 렌더로 판마다 전부 대조했다(177) — **119개 중 25개(21%)** 를
 # 원문대로 고쳤다. 1996(5.6%)보다 훨씬 높다. 시료·깊이는 안 옮긴다.
 # 원문 안에서 흔들리는 표기(Hanna/Hana, Ehr./Ehr,, Burkry/Burkey 등)는
 # 그대로 둔다 — 진짜로 원문이 그렇게 두 벌 찍혀 있다
 "1991_lee_yeonil_biostratigraphy": {
  1: {
   1: "Actinocyclus ingens var. ingens (Rat.) Whiting & Schrader",
   2: "Actinocyclus ingens var. planus Whiting & Schrader",
   3: "Coscinodiscus marginatus Ehrenberg",
   4: "Coscinodiscus nitidus Gregory",
   5: "Coscinodiscus symbolophorus Grunow",
   6: "Coscinodiscus obscurus Schmidt",
   7: "Stephanogonia hanzawae Kanaya",
   8: "Actinoptychus undulatus (Bail) Ralf",
   9: "Coscinodiscus endoi Kanaya",
   10: "Coscinodiscus svetustissimus Pantocsek",
   11: "Stephanopyxis lineata (Ehr.) Forti",
   12: "Actinocyclus tenellus (Brebisson) Andrew",
   13: "Coscinodiscus plicatus Grun.",
   14: "Actinocyclus curvatulus Janish in Schmidt",
   15: "Cladogramma californica Ehrenberg",
   16: "Coscinodiscus robustus var. incertatus Schmidt",
   17: "Actinocyclus ehrenbergii Ralf",
   18: "Coscinodiscus stellaris Roper",
   19: "Coscinodiscus oculus-iridis Ehr.",
  },
  2: {
   1: "Coscinodiscus oculus-iridis Ehr.",
   2: "Coscinodiscus lineatus Ehr.",
   3: "Actincyclus ehrenbergii Ralf in Pritchand",
   4: "Coscinodisous nodulifer Schmidt",
   5: "Melosira sol. (Ehr.) Kutzing",
   6: "Stictodiscus kittonianus Greville",
   7: "Actinocylus curvatulus Grunow",
   8: "Stephanopyxis corona (Ehr.) Grunow",
   9: "Coscinodiscus nodulifer",
   10: "Stephanopyxis schenkii Kanaya",
   11: "Coscinodiscus endoi Kanaya",
   12: "Paralia sulcata Kutzing",
   13: "Paralia sulcata Kutzing",
   14: "Actinocyclus ehrenbergii Ralfs in Pritchand",
   15: "Stephanogonia sp.",
   16: "Pseudoporosira westii (W.Sm) Shesh. et. Gleser",
   17: "Coscindiscus vetustissima Pantocsek",
  },
  3: {
   1: "Cocconeis curvirotunda Temp. & Brum.",
   2: "Mastogloria splendia (Greg.) Cleve",
   3: "Cocconeis scutellum Ehr.",
   4: "Navicula hennedyi W. Smith",
   5: "Navicula lyra Ehr.",
   6: "Craspedodiscus rhombicus Grunow",
   7: "Diploneis bombus Ehr.",
   8: "Diploneis major Cleve",
   9: "Stephanopyxis turris Ralfs",
   10: "Biddulphia tumoeyi (Bailey) Roper",
   11: "Goniothecium odontella.",
   12: "Liradiscus asperulus Andrew",
   13: "Liradiscus bipolaris Lohman",
   14: "Bidduliphia areolata Hajos",
   15: "Xanthiopyxis oblonga Ehr.",
   16: "Coscinodiscus lewisianus Greville",
   17: "Entopya australis var. gigantea Greville",
   18: "Rutilaria epsilon Greville",
  },
  4: {
   1: "Stephanogonia actinoptychus (Ehr.) Grun.",
   2: "Hermialus hungaricus Pant",
   3: "Stephanopyxis turris (Grev. and Arn.) Ralfs",
   4: "Entopya australis var. gigantea Greville",
   5: "Mediaria splendida Sheshuk",
   6: "Biddulphia aurita (Lyng.) Breb. and God.",
   7: "Xanthiopyxis ovalis Lohman",
   8: "Nitzschia porterei Frenguelli",
   9: "Grammatophora robusta Ehr.",
   10: "Rhizooslenia miocenica Schrader",
   11: "Hermialus polymorphus Grunow",
   12: "Rhaponeis amphiceros Ehr.",
   13: "Thalassionema nitzschioides H & M. Peragullo",
   # 원문이 fig14 를 두 줄로 겹쳐 찍었다(같은 학명·시료·깊이) — 인쇄 오류이지
   # 사진이 둘이 아니다. 그림 수(32)는 그대로다
   14: "Thalassionema nitzschiodes H & M. Peragullo",
   15: "Goniothecium tenus Brun.",
   16: "Rhizosolenia praebarboi Schrader",
   17: "Grammatophora marina (Lyng.) Kutzing",
   18: "Rhitzosolenia hebetata var. hiemialus Gran.",
   19: "Rhitzosolenia hebetata var. hiemialus Gran.",
   20: "Rhitzosolenia stiliformis Schrader",
   21: "Synedra jouseana Scheshuk",
   22: "Synedra jouseana Scheshuk",
   23: "Denticulopsis lauta (Bailey) Simonsen",
   24: "Denticulopsis hyaline (Schrader) Simonsen",
   25: "Denticulopsis praedimorpha Akiba",
   26: "Denticulopsis lauta (Bailey) Simonsen",
   27: "Denticulopsis hustedtii (Simonsen & Kanaya) Simonsen",
   28: "Denticulopsis hustedtii (Simonsen & Kanaya) Simonsen",
   29: "Campylodiscus clypeus Ehrenberg",
   30: "Triceratum condercorum Brightwell",
   31: "Thalassiothrix longissima Cl. & Brun.",
   32: "Rhizosolenia barboi (Brun.) Tempere & Peragallo",
  },
  5: {
   1: "Distephanus crux (Ehrenberg) Haeckel",
   2: "Distephanus crux (Eherenberg) haeckel",
   3: "Distephanus speculum (Ehrenberg) Haeckel",
   4: "Cannopilus hemisphaericus (Ehr.) Haeckel",
   5: "Cannopilus schulzii Deflandre",
   6: "Distephanus speculum (Ehrenberg) Haeckel",
   7: "Corbisema triacantha (Ehr,) Hanna",
   8: "Corbisema triacantha (Ehr.) Hana",
   9: "Corbisema triacantha (Ehr,) Hanna",
   10: "Dictyocha fibula Ehrenberg",
   11: "Cannopilus ichikawai Bachmann",
   12: "Cannoplus ichikawai Bachmann",
   13: "Cannopilus hemisphaericus (Ehr.) Haeckel",
   14: "Cannopilus quintus Burkry and Forster.",
   15: "Distephanus quinquangellus Burkey and Foster.",
   16: "Cannopilus quintus Burkey and Foster.",
   17: "Distephanus quinquangellus Burkey and Foster.",
   18: "Cannopilus schulzii Deflandre in Bachmann and Ichikawam",
   19: "Dictyocha mutabilis Deflander",
   20: "Distephanus speculum (Ehr.) Haeckel",
   21: "Mesocena apiculata (Schulz) Ling",
   22: "Distephanus longispinus (Schulz) Perch-Nielson",
   23: "Dictyocha ausonia Deflandre",
   24: "Ebriopsis antiqua (Schulz) Hovasse",
   25: "Ammodchium rectagulare (Schulz)",
   26: "Hermesium schulzii Hovasse",
   27: "Hermesium schulzii (Schulz) Hovasse",
   28: "Ebriopsis antiqua (Schulz) Hovasse",
   29: "Parathranium californicus",
   30: "Ebriopsis antiqua var. simplex",
   31: "Parathranium tenuipes Hovasse",
   32: "Ebria tripatia (Schumann) Lemmermann",
   33: "Dictyocha ausonia Deflandre",
  },
 },
 # **캡션은 원문(도판 앞 쪽)을 150dpi 로 렌더해 읽었다** — 텍스트 레이어는 OCR
 # 이라 `praecurfa`·`splendide`·`Thalassiofrix` 로 틀려 있었다. **원문 자체의
 # 흔들림은 그대로 둔다**: Plate 3 fig27 `Hemidiscus kastenii`(보통 karstenii),
 # Plate 5 fig15 `Thalassiotrix`(보통 Thalassiothrix). **Plate 5 는 원문이 fig4
 # 자리를 "6."으로 찍었다**(6 이 둘) — 도판의 4번 자리가 Rouxia peragalli 다
 "2002_censarek_so_miocene_thesis": {
  1: {
   1: "Actinocyclus ingens",
   2: "Asteromphalus kennettii",
   3: "Coscinodiscus rhombicus",
   4: "Actinocyclus ingens var. nodus",
   5: "Actinocyclus karstenii",
   6: "Actinocyclus ingens var. ovalis",
   7: "Azpeitia tabularis",
   8: "Actinocyclus ingens var. ovalis",
  },
  2: {
   **{k: "Denticulopsis praedimorpha" for k in range(1, 8)},
   **{k: "Denticulopsis dimorpha" for k in range(8, 12)},
   12: "Denticulopsis crassa",
   **{k: "Denticulopsis ovata" for k in range(13, 21)},
   **{k: "Denticulopsis simonsenii" for k in range(21, 25)},
   25: "Crucidenticula nicobarica", 26: "Crucidenticula nicobarica",
   **{k: "Nitzschia denticuloides" for k in range(27, 32)},
   32: "Denticulopsis maccollumii", 33: "Denticulopsis maccollumii",
   34: "Denticulopsis maccollumii",
   35: "Crucidenticula kanayae var. kanayae",
   36: "Crucidenticula kanayae var. kanayae",
   37: "Nitzschia grossepunctata", 38: "Nitzschia grossepunctata",
   39: "Nitzschia pseudokerguelensis",
  },
  3: {
   1: "Fragilariopsis reinholdii", 2: "Fragilariopsis reinholdii",
   3: "Fragilariopsis fossilis", 4: "Fragilariopsis fossilis",
   5: "Fragilariopsis lacrima", 6: "Fragilariopsis lacrima",
   7: "Fragilariopsis clementia", 8: "Fragilariopsis clementia",
   9: "Fragilariopsis aurica", 10: "Fragilariopsis aurica",
   11: "Fragilariopsis aurica", 12: "Fragilariopsis aurica",
   13: "Fragilariopsis donahuensis", 14: "Fragilariopsis donahuensis",
   15: "Fragilariopsis arcula", 16: "Fragilariopsis arcula",
   17: "Fragilariopsis arcula", 18: "Fragilariopsis arcula",
   19: "Fragilariopsis praecurta", 20: "Fragilariopsis praecurta",
   21: "Fragilariopsis praecurta",
   22: "Fragilariopsis praeinterfrigidaria",
   23: "Fragilariopsis praeinterfrigidaria",
   24: "Fragilariopsis cylindrica",
   25: "Fragilariopsis pusilla",
   26: "Fragilariopsis maleinterpretaria",
   27: "Hemidiscus kastenii",
  },
  4: {
   1: "Hemidiscus triangularus", 2: "Hemidiscus triangularus",
   3: "Hemidiscus triangularus", 4: "Hemidiscus triangularus",
   5: "Hemidiscus cuneiformis",
   6: "Thalassiosira fraga",
   7: "Thalassiosira spinosa",
   8: "Thalassiosira convexa var. aspinosa",
   9: "Thalassiosira convexa var. aspinosa",
   10: "Thalassiosira spumellaroides",
   11: "Thalassiosira inura", 12: "Thalassiosira inura",
  },
  5: {
   1: "Thalassiosira oliverana var. sparsa",
   2: "Thalassiosira oliverana var. sparsa",
   3: "Diploneis bombus",
   4: "Rouxia peragalli",
   5: "Mediaria splendida",
   6: "Thalassiosira praelineata", 7: "Thalassiosira praelineata",
   8: "Rouxia sp.1 Gersonde",
   9: "Thalassiosira oestrupii", 10: "Thalassiosira oestrupii",
   11: "Actinoptychus senarius",
   12: "Cavitatus jouseanus",
   13: "Thalassiosira sancettae", 14: "Thalassiosira sancettae",
   15: "Thalassiotrix miocenica",
  },
 },
 # 캡션이 도판 아래 같은 쪽에 있다. 1-7 과 8-14 로만 갈린다 — 그림마다 시료
 # (1094A-4H-3 14-15 cm 등)가 붙어 있는데 여기엔 안 싣는다(1994 와 같은 자리)
 "2002_zielinski_rouxia_lod": {
  1: {
   **{k: "Rouxia leventerae" for k in range(1, 8)},
   **{k: "Rouxia constricta" for k in range(8, 15)},
  },
 },
 # Gersonde & Burckle 1990 — 캡션을 렌더해 읽었다(OCR 은 `dementia`·
 # `Nitzschiapraecurta`·`Crucidenticulapunctata` 로 틀렸다). `sp. 1` 류는
 # 원문이 그렇게 세운 형태다 — 이름 없이 도판만 있다
 "1990_gersonde_burckle_odp113_weddell": {
  1: {
   **{k: "Nitzschia interfrigidaria" for k in (1, 2, 3)},
   **{k: "Nitzschia praeinterfrigidaria" for k in range(4, 11)},
   **{k: "Nitzschia barronii" for k in (11, 12, 13)},
   14: "Nitzschia lacrima", 15: "Nitzschia lacrima",
   **{k: "Nitzschia donahuensis" for k in (16, 17, 18)},
   19: "Nitzschia fossilis", 20: "Nitzschia fossilis",
   **{k: "Nitzschia praecurta" for k in range(21, 25)},
   25: "Nitzschia arcula", 26: "Nitzschia arcula",
   27: "Nitzschia cylindrica",
  },
  2: {
   1: "Nitzschia reinholdii",
   2: "Nitzschia pseudokerguelensis",
   **{k: "Nitzschia grossepunctata" for k in range(3, 7)},
   7: "Nitzschia denticuloides", 8: "Nitzschia denticuloides",
   9: "Nitzschia efferans",
   **{k: "Nitzschia aurica" for k in (10, 11, 12)},
   **{k: "Nitzschia maleinterpretaria" for k in range(13, 17)},
   **{k: "Nitzschia pusilla" for k in (17, 18, 19)},
   20: "Nitzschia claviceps", 21: "Nitzschia claviceps",
   22: "Nitzschia clementia", 23: "Nitzschia clementia",
  },
  3: {
   1: "Thalassiosira kolbei",
   2: "Thalassiosira convexa var. aspinosa", 3: "Thalassiosira convexa var. aspinosa",
   4: "Thalassiosira miocenica", 5: "Thalassiosira miocenica",
   6: "Rhizosolenia costata",
   7: "Thalassiosira spumellaroides",
   8: "Thalassiosira majuramica-torokina group",
   9: "Thalassiosira fraga", 10: "Thalassiosira fraga",
   11: "Crucidenticula kanayae", 12: "Crucidenticula kanayae",
   13: "Thalassiosira oestrupii", 14: "Thalassiosira oestrupii",
   **{k: "Thalassiosira inura" for k in (15, 16, 17)},
   18: "Crucidenticula nicobarica", 19: "Crucidenticula nicobarica",
  },
  4: {
   1: "Thalassiosira complicata", 2: "Thalassiosira complicata",
   3: "Thalassiosira spinosa", 4: "Thalassiosira spinosa",
   5: "Hemidiscus sp. 1", 6: "Hemidiscus sp. 2", 7: "Hemidiscus sp. 3",
   8: "Katathiraia aspera",
   9: "Crucidenticula punctata",
   **{k: "Denticulopsis dimorpha" for k in (10, 11, 12)},
   13: "Cosmiodiscus intersectus",
   14: "Mediaria splendida",
   15: "Rouxia sp. 1",
   16: "Rouxia naviculoides",
  },
  5: {
   1: "Rouxia sp. 3",
   2: "Rouxia heteropolara",
   3: "Rouxia sp. 2",
   4: "Actinocyclus ingens var. ovalis",
   5: "Raphidodiscus marylandicus",
   6: "Asteromphalus kennettii",
   **{k: "Denticulopsis maccollumii" for k in (7, 8, 9)},
   **{k: "Denticulopsis hustedtii" for k in range(10, 14)},
   14: "Thalassiosira inura",
  },
 },
 # Iwai & Winter 2002 (Proc. ODP Sci. Results 178, ch.35) — **디지털 원본 텍스트
 # 레이어라 OCR 오류가 없다**(쪽마다 pdftotext 로 뽑아 옮겼다 · P38). 원문 표기
 # 그대로다 — `hiemalris`(보통은 *hiemalis*) · `marujanica`(보통은 *marujamica*)
 # 는 원문이 그렇게 찍혀 있다. `2a, 2b` 처럼 꼬리가 붙은 것은 한 개체의 초점
 # 면이 다른 두 장이라 같은 그림 번호다(크롭만 갈린다)
 "2002_iwai_winter_odp178_peninsula_taxonomy": {
  1: {
   **{k: "Denticulopsis simonsenii" for k in range(1, 7)},
   7: "Denticulopsis vulgaris", 8: "Denticulopsis vulgaris",
   9: "Denticulopsis hustedtii", 13: "Denticulopsis hustedtii", 14: "Denticulopsis hustedtii",
   10: "Denticulopsis praehyalina",
   11: "Crucidenticula sp. cf. Crucidenticula var. pacifica",
   12: "Crucidenticula sp. cf. Crucidenticula var. pacifica",
   **{k: "Denticulopsis crassa" for k in range(15, 19)},
   19: "Denticulopsis dimorpha var. areolata",
   20: "Denticulopsis ovata",
  },
  2: {
   **{k: "Denticulopsis sp. cf. Denticulopsis delicata" for k in range(1, 5)},
   5: "Nitzschia cylindrica", 6: "Nitzschia cylindrica",
   7: "Nitzschia pliocena",
   8: "Nitzschia sp. cf. Nitzschia pliocena",
   **{k: "Denticulopsis delicata" for k in range(9, 17)},
   17: "Nitzschia cf. Nitzschia marina",
  },
  3: {
   **{k: "Fragilariopsis kerguelensis" for k in (1, 2, 3)},
   4: "Fragilariopsis sp. aff. Fragilariopsis kerguelensis",
   5: "Nitzschia spp.",
   6: "Nitzschia angulata",
   7: "Fragilariopsis sp. aff. Fragilariopsis barronii",
   8: "Nitzschia sp. A sensu Gersonde, 1991",
   9: "Nitzschia spp.",
   10: "Denticulopsis maccollumii",
   11: "Fragilariopsis cf. Fragilariopsis praeinterfrigidaria",
   12: "Fragilariopsis cf. Fragilariopsis praeinterfrigidaria",
   **{k: "Fragilariopsis praeinterfrigidaria" for k in (13, 14, 15)},
   16: "Fragilariopsis interfrigidaria s.s.",
   17: "Fragilariopsis interfrigidaria (coarse punctation)",
   **{k: "Fragilariopsis weaveri" for k in (18, 19, 20)},
  },
  4: {
   1: "Nitzschia clementia", 2: "Nitzschia clementia",
   3: "Fragilariopsis lacrima",
   4: "Nitzschia spp.",
   **{k: "Fragilariopsis pseudonana" for k in (5, 6, 7)},
   8: "Nitzschia cf. Fragilariopsis arcula",
   **{k: "Nitzschia spp." for k in (9, 10, 11)},
   12: "Fragilariopsis sp. aff. Fragilariopsis barronii 2",
   13: "Fragilariopsis sp. aff. Fragilariopsis barronii 2",
   **{k: "Nitzschia spp." for k in (14, 15, 16, 17)},
   18: "Nitzschia januaria",
   **{k: "Fragilariopsis praecurta" for k in range(19, 24)},
   24: "Fragilariopsis cf. Fragilariopsis praecurta",
   **{k: "Fragilariopsis aurica" for k in range(25, 29)},
  },
  5: {
   1: "Rouxia naviculoides", 2: "Rouxia naviculoides",
   **{k: "Rouxia peragalli" for k in range(3, 8)},
   8: "Rouxia diploneides",
   9: "Rouxia isopolica",
   10: "Rouxia heteropolara var. A of Harwood and Maruyama, 1992",
   11: "Rouxia heteropolara var. A of Harwood and Maruyama, 1992",
   12: "Rouxia naviculoides?",
   13: "Rouxia californica", 14: "Rouxia californica",
   15: "Thalassionema nitzschioides var. parvum",
   16: "Thalassionema nitzschioides var. parvum",
   17: "Synedra? sp.",
   18: "Thalassionema nitzschioides",
   19: "Thalassiothrix antarctica",
   20: "Thalassiothrix frauenfeldii",
   21: "Proboscia alata",
   22: "Chaetoceros sp. A of Harwood and Maruyama, 1992",
   23: "Proboscia praebarboi",
   24: "Gen. et sp. indet. 317",
  },
  6: {
   **{k: "Grammatophora sp." for k in (1, 2, 3, 4)},
   5: "Achnanthes sp.",
   6: "Amphora sp.", 7: "Amphora sp.",
   8: "Gen. et sp. indet. B of Harwood et al., 2000",
   9: "Delphineis spp.", 10: "Delphineis spp.",
   11: "Cocconeis californica",
   12: "Cocconeis sp. cf. Cocconeis californica",
   13: "Cocconeis sp.", 14: "Cocconeis sp.",
   15: "Cocconeis aff. costata",
   16: "Cocconeis costata",
   17: "Diploneis sp.",
   # **캡션과 도판의 번호가 18 뒤에서 하나 밀렸다.** 도판에는 그림이 22개
   # 인쇄돼 있는데 캡션은 21까지만 적고 19 를 두 번 썼다("15, 19. Cocconeis
   # aff. costata" · "19. Cocconeis aff. fasciolata"). 도판의 15 와 19 는 같은
   # 모양(굵은 늑골 + 점열)이라 앞의 것이 맞고, 뒤의 셋은 모양으로 짚었다 —
   # 20 은 늑골 사이가 넓은 fasciolata 꼴, 21 은 가는 방사 점열의 큰 타원,
   # 22 는 긴 피침꼴이다. **원문이 말한 것이 아니라 읽은 것이다** (P38)
   18: "Rhabdonema spp.", 22: "Rhabdonema spp.",
   19: "Cocconeis aff. costata",
   20: "Cocconeis aff. fasciolata",
   21: "Cocconeis? sp.",
  },
  7: {
   **{k: "Rhizosolenia styliformis" for k in (1, 2, 3)},
   4: "Rhizosolenia hebetata f. hiemalris", 5: "Rhizosolenia hebetata f. hiemalris",
   6: "Rhizosolenia setigera",
   7: "Rhizosolenia minima",
   8: "Rhizosolenia sp. D of Harwood and Maruyama, 1992",
   9: "Rhizosolenia sp. aff. Rhizosolenia hebetata f. bidens",
   10: "Rhizosolenia costata var. A of Harwood and Maruyama, 1992",
   11: "Rhizosolenia costata",
   12: "Eucampia antarctica",
   13: "Corethron sp.",
   14: "Dactyliosolen antarcticus",
  },
  8: {
   1: "Thalassiosira sp.",
   2: "Gen. et sp. indet.",
   3: "Stephanogonia spp.", 4: "Stephanogonia spp.",
   5: "Melosira omma", 6: "Melosira omma",
   7: "Paralia sulcata",
   8: "Melosira? sp.",
  },
  9: {
   1: "Stephanopyxis spp.", 2: "Stephanopyxis spp.", 4: "Stephanopyxis spp.",
   3: "Stephanopyxis superba",
  },
  10: {
   1: "Thalassiosira torokina",
   2: "Thalassiosira? sp.",
   3: "Coscinodiscus? sp.",
   4: "Stellarima microtrias",
  },
  11: {
   **{k: "Thalassiosira complicata" for k in (1, 2, 3, 4, 6, 7, 8, 9)},
   5: "Thalassiosira sp. cf. Thalassiosira complicata",
  },
  12: {
   1: "Thalassiosira complicata",
   2: "Thalassiosira inura s.s.", 3: "Thalassiosira inura s.s.",
   4: "Thalassiosira sp. cf. Thalassiosira gracilis",
   5: "Thalassiosira sp. 1 aff. Thalassiosira inura",
   6: "Thalassiosira sp. 1 aff. Thalassiosira inura",
   **{k: "Thalassiosira oliverana–Thalassiosira inura group" for k in (7, 8, 9, 10)},
  },
  13: {
   **{k: "Thalassiosira sp. 2 aff. Thalassiosira inura" for k in (1, 2, 3, 4)},
  },
  14: {
   1: "Thalassiosira oliverana s.s.", 2: "Thalassiosira oliverana s.s.",
   3: "Stellarima spp.",
   4: "Thalassiosira oliverana var. sparsa",
   5: "Thalassiosira sp. cf. Thalassiosira oliverana",
   6: "Thalassiosira sp. cf. Thalassiosira oliverana var. sparsa",
   7: "Thalassiosira sp. cf. Thalassiosira oliverana var. sparsa",
   8: "Thalassiosira sp. 1 aff. Thalassiosira inura",
   9: "Thalassiosira sp. 1 aff. Thalassiosira inura",
   10: "Thalassiosira sp. aff. Thalassiosira oliverana",
   11: "Thalassiosira? sp.",
  },
  15: {
   1: "Thalassiosira vulnifica",
   2: "Thalassiosira mahoodii",
   3: "Actinocyclus ingens s.s.",
   4: "Thalassiosira striata",
   5: "Actinocyclus ingens var. ovalis",
   6: "Thalassiosira torokina", 7: "Thalassiosira torokina",
  },
  16: {
   **{k: "Thalassiosira oestrupii" for k in (1, 2, 3, 4, 5, 6, 7, 10)},
   8: "Thalassiosira tetraoestrupii", 9: "Thalassiosira tetraoestrupii",
   11: "Thalassiosira spp.", 12: "Thalassiosira spp.", 14: "Thalassiosira spp.",
   13: "Thalassiosira cf. Thalassiosira lambimarginata",
  },
  17: {
   1: "Thalassiosira aff. trifulta", 2: "Thalassiosira aff. trifulta",
   **{k: "Thalassiosira spp." for k in (3, 4, 5, 6, 7, 8)},
   9: "Thalassiosira nativa", 10: "Thalassiosira nativa",
   11: "Thalassiosira baldaufii?",
   12: "Thalassiosira aff. trifulta group", 13: "Thalassiosira aff. trifulta group",
   **{k: "Thalassiosira spp." for k in (14, 15, 16, 17, 18, 19)},
   20: "Actinocyclus sp.",
   21: "Thalassiosira sp. g of Fenner et al., 1976",
   22: "Thalassiosira sp. g of Fenner et al., 1976",
  },
  18: {
   1: "Thalassiosira spp.", 2: "Thalassiosira spp.",
   3: "Porosira? spp.",
   4: "Thalassiosira spp.",
   **{k: "Thalassiosira sp. aff Thalassiosira marujanica of Akiba, 1986" for k in (5, 6, 8)},
   7: "Thalassiosira spp.",
   9: "Porosira? spp.",
  },
  19: {
   **{k: "Thalassiosira aff. trifulta group" for k in (1, 2, 3, 4, 5, 6, 8)},
   7: "Thalassiosira praenidulus",
  },
  20: {
   1: "Thalassiosira lentiginosa", 4: "Thalassiosira lentiginosa",
   2: "Thalassiosira lentiginosa var. ovalis",
   3: "Actinocyclus octonarius",
   **{k: "Actinocyclus karstenii" for k in (5, 6, 7, 8)},
  },
  21: {
   1: "Azpeitia nodulifera", 3: "Azpeitia nodulifera",
   2: "Hemidiscus cuneiformis",
   4: "Azpeitia tabularis",
   5: "Hemidiscus karstenii",
   6: "Azpeitia endoi", 7: "Azpeitia endoi",
   8: "Actinocyclus actinochilus",
   9: "Actinocyclus sp. cf. Actinocyclus octonarius",
  },
  22: {
   1: "Coscinodiscus sp. cf. Coscinodiscus radiatus",
   2: "Thalassiosira sp. 2.105",
   3: "Coscinodiscus elegans",
   4: "Coscinodiscus sp. A sensu Akiba, 1986",
   5: "Thalassiosira spp.",
   6: "Thalassiosira sp. cf. Thalassiosira gersondei",
   7: "Thalassiosira gersondei",
   8: "Thalassiosira spp.",
  },
  23: {
   1: "Schimperiella antarctica", 2: "Schimperiella antarctica",
   3: "Stellarima spp.", 4: "Stellarima spp.",
   5: "Coscinodiscus spp.",
   6: "Chaetoceros spp.", 7: "Chaetoceros spp.",
  },
  24: {
   1: "Thalassiosira antarctica",
   2: "Thalassiosira gracilis",
   3: "Fragilariopsis kerguelensis",
   4: "Thalassiosira lentiginosa",
   5: "Stellarima spp.",
   6: "Thalassiosira torokina",
   7: "Thalassiosira spp.",
   8: "Actinocyclus karstenii",
   9: "Thalassiothrix antarctica",
  },
  25: {
   1: "Fragilariopsis kerguelensis",
   2: "Fragilariopsis aurica",
   3: "Fragilariopsis barronii",
   4: "Nitzschia cf. Nitzschia reinholdii",
   5: "Nitzschia spp.",
   **{k: "Fragilariopsis interfrigidaria" for k in (6, 7, 8)},
   9: "Rouxia spp.", 10: "Rouxia spp.",
   11: "Stephanopyxis grunowii",
   12: "Rhizosolenia hebetata f. hiemalris",
   13: "Rhizosolenia sp. C of Harwood and Maruyama, 1992",
   **{k: "Stephanopyxis spp." for k in (14, 15, 16)},
   17: "Paralia sulcata",
  },
  26: {
   1: "Actinocyclus karstenii",
   2: "Actinocyclus actinochilus",
   3: "Thalassiosira sp. cf. Thalassiosira complicata",
   4: "Thalassiosira spp.",
   5: "Actinocyclus spp.",
   6: "Thalassiosira sp. aff. Thalassiosira oestrupii",
   7: "Thalassiosira oliverana var. sparsa",
   8: "Thalassiosira inura", 9: "Thalassiosira inura",
  },
  27: {
   1: "Thalassiosira oliverana group?",
   2: "Thalassiosira striata",
   3: "Thalassiosira cf. Thalassiosira inura",
   4: "Thalassiosira vulnifica",
   5: "Actinocyclus karstenii",
   6: "Eucampia antarctica",
   7: "Thalassiosira tetraoestrupii",
   8: "Thalassiosira oestrupii",
   9: "Actinocyclus karstenii",
   10: "Chaetoceros sp.",
   11: "Navicula sp.",
   12: "Cocconeis sp. cf. Cocconeis californica",
  },
  28: {
   1: "Denticulopsis simonsenii", 2: "Denticulopsis simonsenii",
   **{k: "Denticulopsis delicata" for k in (3, 4, 5)},
   6: "Nitzschia spp.",
   7: "Fragilariopsis aurica",
   8: "Fragilariopsis praecurta",
   9: "Nitzschia pusilla",
   10: "Fragilariopsis arcula?",
   11: "Nitzschia aff. angulata",
   12: "Nitzschia sp.",
   13: "Nitzschia sp. cf. Nitzschia reinholdii",
   14: "Fragilariopsis sp. cf. Fragilariopsis grossepunctata",
   15: "Rouxia californica",
   16: "Thalassiothrix antarctica",
   17: "Gen. et sp. indet.",
   18: "Rhizosolenia styliformis", 19: "Rhizosolenia styliformis",
   20: "Gen. et. sp. indet.",
   21: "Basilicostephanus? sp.",
   **{k: "Chaetoceros spp." for k in range(22, 29)},
  },
  29: {
   # 원문이 4 를 두 번 적었다 — "1, 4. Actinocyclus ingens s.s." 와
   # "4. Actinocyclus sp.". 도판의 4 는 조각이라 모양으로 못 가른다 — 둘 다
   # Actinocyclus 이니 **속까지만 말하는 쪽**(`sp.`)을 붙였다 (P38)
   1: "Actinocyclus ingens s.s.",
   2: "Actinocyclus? sp.",
   3: "Azpeitia nodulifera",
   4: "Actinocyclus sp.",
   5: "Thalassiosira spp.",
   6: "Stephanopyxis sp.",
   7: "Hyalodiscus sp.",
   8: "Delphineis sp.",
   9: "Paralia sulcata",
   10: "Gen. et sp. indet.",
   11: "Porosira spp.",
   12: "Cocconeis sp. aff. Cocconeis costata",
  },
  30: {
   1: "Gen. et sp. indet.",
   2: "Coscinodiscus marginatus",
   **{k: "Thalassiosira aff. trifulta group" for k in (3, 4, 9)},
   5: "Porosira sp.", 10: "Porosira sp.",
   6: "Gen. et sp. indet.",
   7: "Thalassiosira? spp.",
   8: "Thalassiosira spp.",
   11: "Thalassiosira spp.", 12: "Thalassiosira spp.",
  },
  31: {
   1: "Stephanopyxis sp.",
   2: "Stephanopyxis turris",
   3: "Stephanogonia sp.",
   4: "Stellarima spp.",
   5: "Coscinodiscus marginatus",
   6: "Melosira omma",
  },
  32: {
   1: "Odontella sp.",
   2: "Paralia sulcata",
   3: "Trinacria sp.",
   4: "Rhizosolenia hebetata f. hiemalris",
   5: "Rhizosolenia setigera",
   6: "Corethron sp.", 7: "Corethron sp.",
  },
  33: {
   1: "Actinocyclus sp. cf. Actinocyclus actinochilus",
   2: "Actinocyclus sp. cf. Actinocyclus octonarius",
   3: "Hemidiscus? sp.",
   4: "Thalassiosira spp.", 5: "Thalassiosira spp.",
   6: "Azpeitia gombosii?",
   7: "Actinocyclus sp. aff. octonarius",
   8: "Thalassiosira oliverana s.s.",
   9: "Thalassiosira sp. cf. Thalassiosira oliverana var. sparsa",
  },
 },
 # 1992 Harwood & Maruyama (P38 둘째 편) — 원문 그대로. 텍스트 레이어가 OCR 이라
 # `?` 가 `l`·`'}` 로, `/` 가 `l` 로 깨져 있어 캡션을 렌더해 읽었다(Plate 3·4·12·
 # 14·16·17·18). 원문 오식은 그대로 둔다
 "1992_harwood_maruyama_odp120_kerguelen": {
  # Plate 1 의 10·11 은 "처트 조각에 든 Paralia sulcata var. crenulata 군집" —
  # 개체가 아니라 퇴적물 사진이라 적지 않는다(상자는 ASSIGN 에서 None)
  1: {**{k: "Triceratium polymorphus n. sp." for k in (1, 2, 3)},
   4: "Cestodiscus pulchellus var. novazealandica",
   5: "Cestodiscus sp.",
   6: "Triceratium castelliferum",
   7: "Asterolampra vulgaris var. cellulosa",
   8: "Brightwellia coronata",
   9: "Paralia sulcata var. crenulata"},
  2: {1: "Genus et species indet. #2", 2: "Genus et species indet. #2",
   **{k: "Genus et species indet. #3" for k in (3, 4, 5)},
   6: "Stephanopyxis ornata",
   7: "Pterotheca sp.",
   8: "Rhizosolenia sp. A",
   9: "Pseudopyxilla baltica", 10: "Pseudopyxilla baltica",
   11: "Baxteriopsis brunii",
   12: "Navicula udintsevii",
   **{k: "Thalassiosira bukryi ?" for k in (13, 14, 15, 16)},
   17: "Asterolampra vulgaris var. hyalina"},
  3: {1: "Azpeitia gombosi n. sp.", 2: "Azpeitia gombosi n. sp.",
   3: "Azpeitia oligocenica",
   4: "Cestodiscus reticulatus",
   5: "Rhizosolenia oligocaenica",
   6: "Cestodiscus pulchellus?", 7: "Cestodiscus pulchellus?",
   8: "Coscinodiscus lewisianus var. robustus", 9: "Coscinodiscus lewisianus var. robustus",
   10: "Kozloviella minor", 11: "Kozloviella minor",
   **{k: "Coscinodiscus lewisianus var. levis n. comb." for k in (12, 13, 14, 15)},
   16: "Coscinodiscus rhombicus", 17: "Coscinodiscus rhombicus"},
  # 4 는 "1-5. Rocella praenitida" 안에서 "(4) Rocella praenitida?" 로 따로 짚었다
  4: {1: "Rocella praenitida", 2: "Rocella praenitida", 3: "Rocella praenitida",
   4: "Rocella praenitida?", 5: "Rocella praenitida",
   6: "Rocella semigelida?", 7: "Rocella semigelida?",
   **{k: "Rocella vigilans var. A" for k in (8, 9, 10, 11, 12)},
   13: "Rocella vigilans var. B", 14: "Rocella vigilans var. B",
   15: "Lisitzinia ornata",
   16: "Asterolampra tela",
   17: "Asteromphalus oligocenicus",
   18: "Asteromphalus symmetricus",
   19: "Nitzschia evenescens"},
  5: {1: "Asteromphalus inaequabilis", 2: "Asteromphalus inaequabilis",
   3: "Asteromphalus sp. A", 4: "Asteromphalus sp. A",
   5: "Asteromphalus oligocenicus",
   **{k: "Thalassiosira praelineata" for k in (6, 7, 8, 9)},
   10: "Denticula norwegia",
   11: "Hemiaulus sp. A",
   12: "Actinocyclus sp. A",
   13: "Genus et sp. indet. #1",
   14: "Thalassiosira inura",
   15: "Corethron criophilum",
   16: "Nitzschia sp. A, Harwood et al. (1989)"},
  6: {**{k: "Denticulopsis meridionalis n. sp." for k in (1, 2, 3, 4)},
   **{k: "Denticulopsis dimorpha" for k in (5, 6, 7)},
   **{k: "Denticulopsis praedimorpha" for k in (8, 9, 10, 12, 14, 15, 16, 17)},
   **{k: "Denticulopsis cf. praedimorpha" for k in (11, 18, 19, 20)},
   13: "Coscinodiscus lewisianus",
   21: "Nitzschia maleinterpretaria",
   22: "Denticulopsis maccollumii"},
  7: {**{k: "Denticulopsis meridionalis n. sp." for k in (1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13)},
   5: "Denticulopsis hustedtii var. ovata",
   10: "Denticulopsis dimorpha",
   14: "Denticulopsis hustedtii",
   15: "Crucidenticula kanayae",
   16: "Nitzschia sp. 17",
   17: "Denticulopsis maccollumii"},
  8: {**{k: "Denticulopsis hustedtii" for k in (1, 2, 3, 16)},
   **{k: "Denticulopsis hustedtii var. ovata" for k in (4, 9, 11, 14, 15)},
   **{k: "Nitzschia denticuloides" for k in (5, 6, 7, 8, 17)},
   10: "Actinocyclus ingens",
   12: "Coscinodiscus rhombicus", 13: "Coscinodiscus rhombicus"},
  9: {**{k: "Denticulopsis meridionalis n. sp." for k in (1, 2, 3, 4, 10, 11, 12, 13, 14)},
   **{k: "Denticulopsis dimorpha" for k in (5, 6, 7, 8, 9, 15, 16, 17, 18, 22, 23)},
   **{k: "Denticulopsis hustedtii" for k in (19, 20, 21)},
   **{k: "Nitzschia denticuloides" for k in (24, 25, 26)},
   27: "Denticulopsis maccollumii"},
  10: {1: "Nitzschia denticuloides",
   2: "Nitzschia grossepunctata",
   3: "Denticulopsis hustedtii", 13: "Denticulopsis hustedtii",
   4: "Denticulopsis hyalina",
   5: "Denticulopsis dimorpha", 6: "Denticulopsis dimorpha", 12: "Denticulopsis dimorpha",
   7: "Denticulopsis meridionalis n. sp.",
   **{k: "Denticulopsis hustedtii var. aspera var. nov." for k in (8, 9, 10, 11, 15, 16)},
   14: "Denticulopsis dimorpha",
   17: "Denticulopsis cf. hustedtii"},
  11: {1: "Coscinodiscus rhombicus",
   2: "Hemidiscus ovalis n. comb.",
   3: "Asteromphalus kennettii",
   4: "Actinocyclus ingens", 6: "Actinocyclus ingens",
   5: "Azpeitia endoi",
   7: "Rhizosolenia hebetata f. hiemalis",
   8: "Synedra jouseana", 9: "Synedra jouseana",
   10: "Thalassiosira fraga",
   11: "Hemidiscus cuneiformis",
   12: "Thalassiothrix longissima",
   13: "Simonseniella barboi"},
  # 15 는 "13-15. Actinocyclus sp. C" 안에서 "(15) A. actinochilus?" 로 따로 짚었다
  12: {1: "Hemidiscus ovalis", 2: "Hemidiscus ovalis", 3: "Hemidiscus ovalis",
   4: "Actinocyclus ingens var. A", 5: "Actinocyclus ingens var. A",
   6: "Hemidiscus sp. 1 Gersonde",
   7: "Hemidiscus sp. 2 Gersonde",
   8: "Actinocyclus ingens",
   **{k: "Actinocyclus sp. cf. A. actinochilus" for k in (9, 10, 11)},
   12: "Actinocyclus curvatulus",
   13: "Actinocyclus sp. C", 14: "Actinocyclus sp. C",
   15: "A. actinochilus?",
   16: "Actinocyclus dimorphus? n. comb."},
  13: {**{k: "Actinocyclus karstenii" for k in (1, 2, 6, 7, 8, 10, 11, 13)},
   **{k: "Actinocyclus dimorphus n. comb." for k in (3, 4, 5)},
   9: "Actinocyclus sp. B", 12: "Actinocyclus sp. B",
   14: "Actinocyclus fasciculatus n. sp.", 15: "Actinocyclus fasciculatus n. sp."},
  # 원문이 16 을 두 번 적었다 — "8-10, 16. T. insigna/inura transitional forms?"
  # 와 "12-14, 16. T. inura". 시료 목록은 앞쪽에만 (10, 16) 으로 16 을 둔다 —
  # 그쪽을 따른다. 17 은 "(17) Thalassiosira oliverana (?)" 로 따로 짚었다
  14: {**{k: "Thalassiosira oliverana" for k in (1, 2, 6, 7, 11)},
   17: "Thalassiosira oliverana (?)",
   **{k: "Thalassiosira insigna n. comb." for k in (3, 4, 5)},
   **{k: "Thalassiosira insigna/inura transitional forms?" for k in (8, 9, 10, 16)},
   **{k: "Thalassiosira inura" for k in (12, 13, 14)},
   15: "Thalassiosira complicata",
   **{k: "Thalassiosira complicata" for k in (18, 19, 20)},
   21: "Thalassiosira complicata?"},
  15: {1: "Thalassiosira vulnifica",
   2: "Thalassiosira webbi", 3: "Thalassiosira webbi",
   **{k: "Thalassiosira fasciculata" for k in (4, 5, 6)},
   **{k: "Thalassiosira striata" for k in (7, 8, 9)}},
  16: {**{k: "Thalassiosira ritscherii" for k in (1, 2, 3)},
   4: "Thalassiosira sp. A",
   **{k: "Thalassiosira oestrupii" for k in (5, 6, 7)},
   **{k: "Thalassiosira sp. C" for k in (8, 9, 10)},
   11: "Porosira sp.",
   12: "Thalassiosira elliptipora",
   13: "Thalassiosira oliverana var. sparsa var. nov.",
   14: "Thalassiosira striata var."},
  17: {**{k: "Nitzschia curta" for k in (1, 2, 3, 4)},
   **{k: "Synedra sp. 1 and 2 of Brady (1979)" for k in (5, 6, 7, 8)},
   9: "Navicula wisei n. sp.", 10: "Navicula wisei n. sp.",
   11: "Rouxia sp. A.",
   12: "Rouxia diploneides",
   13: "Rouxia isopolica",
   **{k: "Rouxia heteropolara var. A" for k in (14, 15, 16, 17)},
   18: "Nitzschia clementia",
   19: "Actinocyclus dimorphus?", 20: "Actinocyclus dimorphus?",
   **{k: "Nitzschia aurica" for k in (21, 22, 23)},
   24: "Rouxia antarctica",
   25: "Nitzschia praecurta", 26: "Nitzschia praecurta",
   27: "Nitzschia barronii", 28: "Nitzschia barronii",
   29: "Actinocyclus maccollumi n. sp."},
  18: {1: "Rhizosolenia costata", 2: "Rhizosolenia costata",
   3: "Rhizosolenia costata var. A", 4: "Rhizosolenia costata var. A",
   5: "Rhizosolenia sp. C", 6: "Rhizosolenia sp. C",
   **{k: "Rhizosolenia sp. D" for k in (7, 8, 9, 10)},
   **{k: "Chaetoceros (Dicladia) lorenzianus" for k in (11, 18, 19)},
   12: "Dactyliosolen antarcticus",
   13: "Rhizosolenia sp. B", 14: "Rhizosolenia sp. B",
   15: "Rhizosolenia alata group", 17: "Rhizosolenia alata group",
   16: "Rhizosolenia sp. A, Harwood et al. (1989b)",
   20: "Rhizosolenia styliformis"},
  19: {1: "Asteromphalus parvulus", 2: "Asteromphalus parvulus",
   3: "Asteromphalus concavus n. sp.", 4: "Asteromphalus concavus n. sp.",
   **{k: "Thalassiosira sp. B" for k in (5, 6, 7)},
   8: "Thalassiosira lentiginosa",
   **{k: "Chaetoceros sp. A" for k in (9, 10, 11)},
   **{k: "Corethron criophilum" for k in (12, 13, 14, 15)}},
 },
 # 1976 Schrader (P38 여섯째 편 · DSDP 35 ch.36) — 캡션은 짝수 쪽, 도판은 다음 홀수 쪽.
 # 텍스트 레이어를 배치 보존(`pdftotext -layout`)으로 긁고 저자명을 뗐다. OCR 오식
 # 넷은 렌더해 읽고 고쳤다 — `ported`→`porteri` · `califomica`→`californica` ·
 # `Cosciµodiscus`→`Coscinodiscus` · `Macrora Stella`→`stella`. Plate 13 의 4 는
 # 원문이 `4a`·`4b` 로 나눠 적었다
 "1976_schrader_dsdp35_southern_pacific": {
  1: {1: "Synedra miocenica sp. nov.", 2: "Thalassiothrix primitiva sp. nov.", 3: "Thalassiothrix primitiva sp. nov.", 4: "Thalassiothrix primitiva sp. nov.", 5: "Thalassiothrix longissima", 6: "Thalassiothrix longissima", 7: "Thalassiothrix frauenfeldii", 8: "Thalassiothrix frauenfeldii", 9: "Thalassiothrix frauenfeldii", 10: "Thalassiothrix frauenfeldii", 11: "Synedra jouseana", 12: "Synedra jouseana", 13: "Synedra jouseana", 14: "Thalassionema hirosakiensis", 15: "Thalassionema hirosakiensis", 16: "Thalassionema hirosakiensis", 17: "Thalassiothrix longissima"},
  2: {1: "Nitzschia efferans sp. nov.", 2: "Nitzschia claviceps sp. nov.", 3: "Nitzschia efferans sp. nov.", 4: "Nitzschia claviceps sp. nov.", 5: "Nitzschia efferans sp. nov.", 6: "Nitzschia efferans sp. nov.", 7: "Nitzschia efferans sp. nov.", 8: "Nitzschia sp. 14", 9: "Nitzschia maleinterpretaria sp. nov.", 10: "Nitzschia sp. 17", 11: "Nitzschia maleinterpretaria sp. nov.", 12: "Nitzschia maleinterpretaria sp. nov.", 13: "Nitzschia maleinterpretaria sp. nov.", 14: "Nitzschia maleinterpretaria sp. nov.", 15: "Nitzschia maleinterpretaria sp. nov.", 16: "Nitzschia maleinterpretaria sp. nov.", 17: "Nitzschia maleinterpretaria sp. nov.", 18: "Nitzschia maleinterpretaria sp. nov.", 19: "Nitzschia maleinterpretaria sp. nov.", 20: "Nitzschia pusilla sp. nov.", 21: "Nitzschia maleinterpretaria sp. nov.", 22: "Nitzschia evenescens sp. nov.", 23: "Nitzschia evenescens sp. nov.", 24: "Nitzschia maleinterpretaria sp. nov.", 25: "Nitzschia januaria sp. nov.", 26: "Nitzschia januaria sp. nov.", 27: "Nitzschia januaria sp. nov.", 28: "Nitzschia januaria sp. nov.", 29: "Nitzschia januaria sp. nov.", 30: "Nitzschia donahuensis sp. nov.", 31: "Nitzschia sicula var. rostrata", 32: "Nitzschia aff. porteri", 33: "Nitzschia porteri", 34: "Nitzschia porteri", 35: "Nitzschia porteri", 36: "Nitzschia sp. 14", 37: "Nitzschia sp. 16"},
  3: {1: "Nitzschia grossepunctata sp. nov.", 2: "Nitzschia grossepunctata sp. nov.", 3: "Nitzschia grossepunctata sp. nov.", 4: "Nitzschia grossepunctata sp. nov.", 5: "Nitzschia interfrigidaria", 6: "Nitzschia interfrigidaria", 7: "Nitzschia denticuloides sp. nov.", 8: "Nitzschia denticuloides sp. nov.", 9: "Denticula antarctica", 10: "Nitzschia denticuloides sp. nov.", 11: "Denticula antarctica", 12: "Nitzschia denticuloides sp. nov.", 13: "Nitzschia sp. 17", 14: "Nitzschia sp. 17", 15: "Nitzschia sp. 17", 16: "Denticula aff. antarctica", 17: "Nitzschia sp. 17", 18: "Nitzschia denticuloides sp. nov.", 19: "Nitzschia denticuloides sp. nov.", 20: "Nitzschia denticuloides sp. nov.", 21: "Nitzschia denticuloides sp. nov.", 22: "Nitzschia denticuloides sp. nov.", 23: "Nitzschia denticuloides sp. nov.", 24: "Nitzschia denticuloides sp. nov."},
  4: {1: "Denticula aff. antarctica", 2: "Denticula hustedtii", 3: "Denticula antarctica", 4: "Denticula hustedtii", 5: "Denticula hustedtii var. ovata var. nov.", 6: "Denticula hustedtii var. ovata var. nov.", 7: "Denticula lauta var. ovata var. nov.", 8: "Denticula hustedtii", 9: "Denticula hustedtii", 10: "Denticula lauta", 11: "Denticula lauta", 12: "Denticula hustedtii var. ovata var. nov.", 13: "Denticula lauta", 14: "Denticula hustedtii var. ovata var. nov.", 15: "Denticula hustedtii var. ovata var. nov.", 16: "Denticula punctata", 17: "Denticula hyalina", 18: "Denticula aff. kamtschatica", 19: "Denticula nicobarica", 20: "Denticula nicobarica", 21: "Denticula nicobarica", 22: "Denticula antarctica", 23: "Denticula antarctica", 24: "Denticula hyalina", 25: "Denticula antarctica", 26: "Denticula sp. 1", 27: "Denticula dimorpha", 28: "Denticula lauta", 29: "Denticula dimorpha", 30: "Denticula dimorpha", 31: "Denticula dimorpha", 32: "Denticula dimorpha"},
  5: {1: "Rouxia antarctica", 2: "Rouxia antarctica", 3: "Rouxia antarctica", 4: "Rouxia antarctica", 5: "Rouxia antarctica", 6: "Rouxia antarctica", 7: "Rouxia antarctica", 8: "Rouxia antarctica", 9: "Rouxia isopolica sp. nov.", 10: "Navicula sp. 1", 11: "Rouxia sp. 2", 12: "Rouxia sp. 2", 13: "Rouxia naviculoides", 14: "Rouxia isopolica sp. nov.", 15: "Rouxia isopolica sp. nov.", 16: "Genus et species indet.", 17: "Cestodiscus sp. 1", 18: "Rouxia naviculoides", 19: "Raphidodiscus marylandicus", 20: "Rouxia isopolica sp. nov.", 21: "Rouxia californica", 22: "Bogorovia veniamini", 23: "Bogorovia veniamini"},
  6: {1: "Thalassiosira spumellaroides sp. nov.", 2: "Thalassiosira spumellaroides sp. nov.", 3: "Thalassiosira spinosa var. aspinosa var. nov.", 4: "Coscinodiscus ruboides sp. nov.", 5: "Thalassiosira spinosa sp. nov.", 6: "Thalassiosira spinosa sp. nov.", 7: "Thalassiosira spinosa sp. nov.", 8: "Coscinodiscus ruboides sp. nov.", 9: "Coscinodiscus sp. 4"},
  7: {1: "Coscinodiscus symbolophorus group 1", 2: "Coscinodiscus symbolophorus group 2", 3: "Coscinodiscus symbolophorus group 3"},
  8: {1: "Asteromphalus sp. 2", 2: "Asterolampra sp. 2", 3: "Asteromphalus parvulus", 4: "Asteromphalus sp. 3", 5: "Asteromphalus aff. hyalinus", 6: "Asteromphalus parvulus", 7: "Asteromphalus hyalinus"},
  9: {1: "Rhizosolenia hebetata f. hiemalis-spinosa", 2: "Rhizosolenia hebetata f. hiemalis-spinosa", 3: "Rhizosolenia hebetata f. hiemalis", 4: "Rhizosolenia styliformis", 5: "Rhizosolenia sp. 1", 6: "Rhizosolenia sp. 2", 7: "Rhizosolenia oligocaenica sp. nov.", 8: "Chaetoceros sp. bristle", 9: "Chaetoceros sp. bristle", 10: "Rhizosolenia alata", 11: "Rhizosolenia barboi", 12: "Rhizosolenia barboi", 13: "Rhizosolenia barboi", 14: "Rhizosolenia praebarboi"},
  10: {1: "Coscinodiscus symbolophorus group 4", 2: "Cestodiscus robustus", 3: "Coscinodiscus aff. marginatus", 4: "Coscinodiscus symbolophorus group 5", 5: "Coscinodiscus symbolophorus group 6"},
  11: {1: "Coscinodiscus deformans sp. nov.", 2: "Coscinodiscus deformans sp. nov.", 3: "Coscinodiscus nodulifer", 4: "Coscinodiscus endoi", 5: "Coscinodiscus tabularis", 6: "Actinocyclus aff. ingens", 7: "Actinocyclus aff. ingens", 8: "Coscinodiscus endoi", 9: "Coscinodiscus endoi", 10: "Coscinodiscus endoi", 11: "Coscinodiscus vetustissimus", 12: "Coscinodiscus endoi"},
  12: {1: "Cestodiscus sp. 4", 2: "Coscinodiscus marginatus", 3: "Cestodiscus sp. 5", 4: "Cestodiscus sp. 6", 5: "Coscinodiscus vigilans", 6: "Cestodiscus sp. 1", 7: "Cestodiscus sp. 2", 8: "Thalassiosira nativa", 9: "Thalassiosira nativa", 10: "Thalassiosira nativa", 11: "Thalassiosira nativa", 12: "Thalassiosira sp. 8", 13: "Cosmiodiscus intersectus", 14: "Genus et species indet.", 15: "Cestodiscus sp. 3"},
  13: {1: "Coscinodiscus aff. lineatus", 2: "Coscinodiscus aff. lineatus", 3: "Cestodiscus sp. 7", '4a': "Thalassiosira sp. 9", '4b': "Thalassiosira sp. 9", 5: "Cestodiscus pulchellus", 6: "Cestodiscus sp. 8", 7: 'Stephanopyxis "turris"', 8: "Actinocyclus ingens"},
  14: {1: "Bruniopsis mirabilis", 2: "Hemidiscus karstenii", 3: "Coscinodiscus lewisianus", 4: "Xanthiopyxis oblonga", 5: "Goniothecium odontella", 6: "Goniothecium odontella", 7: "Eucampia balaustium", 8: "Hemiaulus sp. 5", 9: "Genus et species indet.", 10: "Pterotheca sp. 1", 11: "Macrora stella", 12: "Macrora stella", 13: "Rhaphoneis sp. 1", 14: "Genus et species indet.", 15: "Trinacria excavata"},
  15: {1: "Rhizosolenia minima sp. nov.", 2: "Rhizosolenia minima sp. nov.", 3: "Rhizosolenia minima sp. nov.", 4: "Rouxia elongata sp. nov.", 5: "Rouxia elongata sp. nov.", 6: "Thalassiosira sp. 10", 7: "Thalassiosira sp. 10", 8: "Thalassiosira sp. 10", 9: "Thalassiosira convexa var. aspinosa", 10: "Thalassiosira convexa var. aspinosa", 11: "Thalassiosira sp. 9", 12: "Thalassiosira sp. 9", 13: "Nitzschia pseudokerguelensis sp. nov.", 14: "Nitzschia pseudokerguelensis sp. nov.", 15: "Nitzschia pseudokerguelensis sp. nov.", 16: "Raphidodiscus marylandicus", 17: "Hemidiscus karstenii", 18: "Hemidiscus karstenii", 19: "Nitzschia sp. 18", 20: "Nitzschia sp. 19", 21: "Nitzschia curta", 22: "Nitzschia denticuloides sp. nov.", 23: "Nitzschia curta", 24: "Nitzschia curta"},
 },
 # 1991 Fenner (P38 다섯째 편) — 원문 그대로. Plate 1 의 `kolbei` 두 꼴(볼록·납작)은
 # 원문이 유형으로 적은 것이라 이름에 넣지 않는다. Plate 2·3 은 SEM
 # 1975 McCollum (P38 아홉째 편 · DSDP 28 ch.12) — 캡션 쪽을 렌더해 읽었다(텍스트 레이어가
 # Plate 11·12·14·15·16 의 첫 그림 번호를 놓친다). 이름은 원문 철자 그대로다 —
 # `Asteromlampra`·`Actinopthycus`·`vetutissimus`·`polymorphorus`·`Pyrogodiscus`·
 # `Sticodiscus`·`antarctia`·`inermes` 는 인쇄가 그렇다. 변종 약자 `v.` 만 `var.` 로
 # 폈다(파서의 INFRA 가 `v.` 를 모른다 — Plate 6 의 1~3 · Plate 11 의 1~3)
 "1975_mccollum_dsdp28_southern_ocean": {
  1: {1: 'Actinocyclus diviscus', 2: 'Actinocyclus diviscus', 3: 'Actinopthycus undulatus', 4: 'Actinopthycus undulatus', 5: 'Actinopthycus undulatus', 6: 'Actinopthycus undulatus'},
  2: {1: 'Asteromlampra affinis', 2: 'Asteromlampra affinis', 3: 'Asteromlampra vulgaris', 4: 'Asteromlampra vulgaris', 5: 'Aulacodiscus brownii', 6: 'Aulacodiscus brownii'},
  3: {1: 'Cestodiscus sp.', 2: 'Cestodiscus sp.', 3: 'Biddulphia angulata?', 4: 'Biddulphia angulata?', 5: 'Biddulphia angulata?'},
  4: {1: 'Coscinodiscus apiculatus', 2: 'Coscinodiscus apiculatus', 3: 'Coscinodiscus flexosus', 4: 'Coscinodiscus flexosus', 5: 'Coscinodiscus endoi', 6: 'Coscinodiscus endoi', 7: 'Coscinodiscus kolbei', 8: 'Coscinodiscus kolbei', 9: 'Coscinodiscus kolbei'},
  5: {1: 'Coscinodiscus lentiginosus', 2: 'Coscinodiscus lewisianus', 3: 'Coscinodiscus lewisianus', 4: 'Coscinodiscus lewisianus', 5: 'Coscinodiscus praelineatus', 6: 'Coscinodiscus obovatus', 7: 'Coscinodiscus nodulifer', 8: 'Coscinodiscus nodulifer'},
  6: {1: 'Coscinodiscus stellaris var. symbolophorus', 2: 'Coscinodiscus stellaris var. symbolophorus', 3: 'Coscinodiscus stellaris var. symbolophorus', 4: 'Coscinodiscus vetutissimus', 5: 'Coscinodiscus vetutissimus', 6: 'Coscinodiscus vetutissimus', 7: 'Coscinodiscus vetutissimus'},
  7: {1: 'Coscinodiscus sp. 3', 2: 'Coscinodiscus sp. 3', 3: 'Coscinodiscus sp. 3', 4: 'Coscinodiscus sp. 3'},
  8: {1: 'Coscinodiscus sp. 2', 2: 'Coscinodiscus sp. 2', 3: 'Coscinodiscus sp. 1', 4: 'Cosmiodiscus intersectus', 5: 'Cosmiodiscus insignis', 6: 'Denticula antarctica', 7: 'Denticula antarctica', 8: 'Denticula antarctica', 9: 'Denticula antarctica', 10: 'Denticula antarctica'},
  9: {1: 'Hemiaulus polymorphorus', 2: 'Hemiaulus sp.', 3: 'Hemidiscus karstenii', 4: 'Hemidiscus karstenii', 5: 'Liradiscus sp.', 6: 'Liradiscus sp.', 7: 'Nitzschia interfrigidaria', 8: 'Nitzschia interfrigidaria', 9: 'Nitzschia interfrigidaria'},
  10: {1: 'Nitzschia praeinterfrigidaria', 2: 'Pseudopyxilla americana', 3: 'Pseudopyxilla americana', 4: 'Pterotheca carinifera', 5: 'Pyrogodiscus sp.', 6: 'Pyrogodiscus sp.', 7: 'Pyrogodiscus sp.', 8: 'Pterotheca sp. 1', 9: 'Pterotheca sp. 1', 10: 'Pterotheca sp. 2', 11: 'Pseudopyxilla americana'},
  11: {1: 'Pyxilla johnsoniana var. corniculum', 2: 'Pyxilla johnsoniana var. corniculum', 3: 'Pyxilla johnsoniana var. corniculum', 4: 'Pyxilla prolungata', 5: 'Pyxilla prolungata', 6: 'Pyxilla prolungata', 7: 'Pyxilla reticulata', 8: 'Rhaphidodiscus marylandicus', 9: 'Rhaphoneis sp.', 10: 'Rhaphoneis sp.', 11: 'Rouxia diploneides', 12: 'Rouxia diploneides', 13: 'Rhizosolenia barboi', 14: 'Rouxia naviculoides', 15: 'Rouxia naviculoides'},
  12: {1: 'Rouxia peragalli', 2: 'Rouxia peragalli', 3: 'Rouxia antarctia', 4: 'Stephanopyxis turris', 5: 'Stephanopyxis inermes', 6: 'Stephanogonia hanzawae', 7: 'Stephanopyxis appendiculata', 8: 'Stephanopyxis antiqua', 9: 'Stephanopyxis grunowii', 10: 'Stephanopyxis grunowii', 11: 'Stephanopyxis barbadiensis', 12: 'Stephanopyxis barbadiensis', 13: 'Stephanopyxis barbadiensis', 14: 'Stephanopyxis barbadiensis'},
  13: {1: 'Sticodiscus hardmanianus', 2: 'Sticodiscus hardmanianus', 3: 'Sticodiscus hardmanianus', 4: 'Sticodiscus hardmanianus', 5: 'Synedra jouseana', 6: 'Thalassionema elegans'},
  14: {1: 'Thalassiosira antarctica?', 2: 'Thalassiosira antarctica?', 3: 'Thalassiosira gracilis', 4: 'Triceratium sp.', 5: 'Triceratium sp.', 6: 'Triceratium coscinoides', 7: 'Triceratium coscinoides', 8: 'Triceratium inelegans?', 9: 'Triceratium inelegans?', 10: 'Triceratium pulvinar'},
  15: {1: 'Trinacria excavata', 2: 'Trinacria excavata', 3: 'Trinacria pileolus', 4: 'Xanthiopyxis acrolophra', 5: 'Xanthiopyxis acrolophra', 6: 'Xanthiopyxis globosa', 7: 'Xanthiopyxis globosa', 8: 'Xanthiopyxis globosa', 9: 'Xanthiopyxis globosa'},
  16: {1: 'Coscinodiscus bullatus', 2: 'Coscinodiscus marginatus', 3: 'Coscinodiscus marginatus', 4: 'Nitzschia reinholdii', 5: 'Nitzschia reinholdii', 6: 'Pterotheca carinifera', 7: 'Pterotheca carinifera', 8: 'Eucampia balaustium', 9: 'Eucampia balaustium', 10: 'Coscinodiscus elliptipora'},
 },
 # 2003 Bohaty 외 (P38 여덟째 편 · 183 ch.9) — 텍스트 레이어(디지털)를 저자명 빼고 옮겼다.
 # Plate P1 의 6 은 원문이 "Thalassiosira sp. cf. T. eccentrica" 다 — 약자를 펴서
 # `cf.` 만 남겼다. Plate P2 의 13 은 원문이 "“early” form" 을 덧붙였다(이름에 안 넣었다)
 "2003_bohaty_odp183_kerguelen_neogene": {
  1: {1: 'Thalassiosira bipora', 2: 'Actinocyclus ingens var. ovalis', 3: 'Actinocyclus ingens var. ovalis', 4: 'Thalassiosira insigna', 5: 'Thalassiosira sp. 1', 6: 'Thalassiosira cf. eccentrica', 7: 'Actinocyclus ingens var. 1', 8: 'Actinocyclus ingens var. 2', 9: 'Actinocyclus ingens var. 2', 10: 'Azpeitia harwoodii n. sp.', 11: 'Actinocyclus dimorphus', 12: 'Actinocyclus ingens var. 1'},
  2: {1: 'Fragilariopsis heardensis n. sp.', 2: 'Fragilariopsis heardensis n. sp.', 3: 'Fragilariopsis heardensis n. sp.', 4: 'Fragilariopsis heardensis n. sp.', 5: 'Fragilariopsis heardensis n. sp.', 6: 'Fragilariopsis heardensis n. sp.', 7: 'Fragilariopsis heardensis n. sp.', 8: 'Fragilariopsis clementia', 9: 'Fragilariopsis clementia', 10: 'Fragilariopsis lacrima', 11: 'Fragilariopsis lacrima', 12: 'Synedropsis sp. B', 13: 'Fragilariopsis kerguelensis', 14: 'Rouxia sp. 1', 15: 'Fragilariopsis interfrigidaria', 16: 'Fragilariopsis interfrigidaria', 17: 'Fragilariopsis interfrigidaria', 18: 'Fragilariopsis interfrigidaria', 19: 'Entopyla sp.'},
  3: {1: 'Azpeitia harwoodii n. sp.', 2: 'Azpeitia harwoodii n. sp.', 3: 'Azpeitia harwoodii n. sp.', 4: 'Azpeitia harwoodii n. sp.', 5: 'Azpeitia harwoodii n. sp.', 6: 'Azpeitia harwoodii n. sp.', 7: 'Rouxia sp. 1', 8: 'Rouxia sp. 1', 9: 'Fragilariopsis heardensis n. sp.', 10: 'Azpeitia harwoodii n. sp.', 11: 'Azpeitia harwoodii n. sp.', 12: 'Azpeitia harwoodii n. sp.', 13: 'Azpeitia harwoodii n. sp.'},
 },
 # 1983 Gombos (DSDP 71 ch.23 · 남대서양 중기 에오세) — 텍스트 레이어(디지털 조판에
 # 가깝다)를 저자명 빼고 옮겼다. `n.f.`·`n. sp.` 꼬리는 원문대로. Plate 7·8 의
 # `Genus and species uncertain` 은 원문이 incertae sedis 로 둔 규조다
 "1983_gombos_dsdp71_middle_eocene": {
  1: {1: 'Asterolampra affinis', 2: 'Asterolampra grevillei', 3: 'Asterolampra sp.', 4: 'Asterolampra uraster', 5: 'Asterolampra uraster', 6: 'Asterolampra uraster', 7: 'Asterolampra uraster', 8: 'Asterolampra uraster', 9: 'Asterolampra distincta', 10: 'Asterolampra distincta', 11: 'Odontotropis sp.', 12: 'Triceratium cf. T. russlandicum'},
  2: {1: 'Coscinodiscus oligocenicus s.l.', 2: 'Coscinodiscus oligocenicus s.l.', 3: 'Coscinodiscus oligocenicus s.l.', 4: 'Coscinodiscus oligocenicus s.l.', 5: 'Bergonia angelica', 6: 'Bergonia angelica', 7: 'Bergonia angelica', 8: 'Bergonia angelica', 9: 'Triceratium cf. T. russlandicum', 10: 'Pseudotriceratium chenevieri', 11: 'Pseudotriceratium chenevieri', 12: 'Pseudotriceratium chenevieri'},
  3: {1: 'Craspedodiscus moelleri', 2: 'Craspedodiscus moelleri', 3: 'Craspedodiscus moelleri', 4: 'Craspedodiscus moelleri', 5: 'Brightwellia imperfecta', 6: 'Craspedodiscus splendidus', 7: 'Craspedodiscus splendidus', 8: 'Rhizosolenia sp.', 9: 'Pterotheca danica', 10: 'Rylandsia biradiata'},
  4: {1: 'Hemiaulus vitreus n. sp.', 2: 'Hemiaulus vitreus n. sp.', 3: 'Hemiaulus vitreus n. sp.', 4: 'Hemiaulus vitreus n. sp.', 5: 'Trinacria excavata f. inflata n.f.', 6: 'Trinacria excavata f. inflata n.f.', 7: 'Trinacria excavata f. inflata n.f.', 8: 'Trinacria excavata f. inflata n.f.', 9: 'Trinacria excavata f. inflata n.f.', 10: 'Trinacria excavata f. inflata n.f.', 11: 'Trinacria excavata f. tetragona', 12: 'Praecymatosira monomembranacea', 13: 'Praecymatosira monomembranacea', 14: 'Coscinodiscus marginatus'},
  5: {1: 'Tubaformis unicornis n. sp.', 2: 'Tubaformis unicornis n. sp.', 3: 'Tubaformis unicornis n. sp.', 4: 'Tubaformis unicornis n. sp.', 5: 'Tubaformis unicornis n. sp.', 6: 'Tubaformis unicornis n. sp.'},
  6: {1: 'Tubaformis unicornis n. sp.', 2: 'Tubaformis unicornis n. sp.'},
  7: {1: 'Genus and species uncertain #1', 2: 'Genus and species uncertain #1', 3: 'Genus and species uncertain #1', 4: 'Genus and species uncertain #1', 5: 'Genus and species uncertain #1', 6: 'Genus and species uncertain #1'},
  8: {1: 'Genus and species uncertain #2', 2: 'Genus and species uncertain #2', 3: 'Genus and species uncertain #2', 4: 'Genus and species uncertain #2', 5: 'Genus and species uncertain #2'},
 },
 # 1983 Gombos & Ciesielski (DSDP 71 ch.24 · 남서대서양 후기 에오세~전기 마이오세).
 # p27(Plate 1)·p51(Plate 25)은 텍스트 레이어가 없어 렌더해 읽었다. Plate 14 의
 # 캡션 "9-11. Triceratium unguiculatum" 은 그림이 12까지이고 시료 목록도 (12)까지라
 # 9~12 로 읽었다. Plate 13 의 9 는 원문 "Pterotheca danica (elongate variety)" —
 # 꼴 이름이라 종 이름만 남겼다(273 의 kolbei 꼴과 같은 처리). Plate 24 의 9 는
 # "(fragment)" 를 뺐다. Plate 15 의 4~6 은 원문이 "f. quadrata n.f." 만 적었다
 "1983_gombos_ciesielski_dsdp71_eocene_miocene": {
  1: {1: 'Asterolampra vulgaris', 2: 'Asterolampra vulgaris', 3: 'Asterolampra vulgaris v. hyalina n.v.', 4: 'Asterolampra gradiata n. sp.', 5: 'Asterolampra gradiata n. sp.', 6: 'Asterolampra gradiata n. sp.', 7: 'Asterolampra marylandica', 8: 'Asterolampra acutiloba', 9: 'Asterolampra vulgaris v. hyalina n.v.'},
  2: {1: 'Asterolampra schmidtii', 2: 'Asterolampra schmidtii', 3: 'Asterolampra schmidtii', 4: 'Asterolampra punctifera', 5: 'Asterolampra punctifera', 6: 'Asterolampra punctifera', 7: 'Asterolampra punctifera', 8: 'Asterolampra punctifera'},
  3: {1: 'Asterolampra tela n. sp.', 2: 'Asterolampra tela n. sp.', 3: 'Asterolampra tela n. sp.', 4: 'Asterolampra tela n. sp.'},
  4: {1: 'Coscinodiscus superbus s.l.', 2: 'Coscinodiscus superbus s.l.', 3: 'Coscinodiscus superbus s.l.', 4: 'Coscinodiscus superbus s.l.', 5: 'Coscinodiscus superbus s.l.', 6: 'Coscinodiscus superbus s.l.', 7: 'Coscinodiscus superbus s.l.', 8: 'Coscinodiscus superbus s.l.', 9: 'Asterolampra schmidtii', 10: 'Asterolampra schmidtii', 11: 'Podosira polita'},
  5: {1: 'Skeletonema barbadensis', 2: 'Skeletonema barbadensis', 3: 'Skeletonema barbadensis', 4: 'Skeletonema barbadensis', 5: 'Asteromphalus oligocenicus', 6: 'Asteromphalus oligocenicus', 7: 'Asteromphalus oligocenicus', 8: 'Asterolampra punctifera', 9: 'Asterolampra punctifera', 10: 'Asterolampra punctifera', 11: 'Asteromphalus symmetricus'},
  6: {1: 'Rocella gelida', 2: 'Rocella gelida', 3: 'Rocella gelida', 4: 'Rocella gelida', 5: 'Rocella gelida', 6: 'Rocella gelida', 7: 'Rocella vigilans', 8: 'Rocella vigilans', 9: 'Rocella vigilans', 10: 'Rocella vigilans'},
  7: {1: 'Thalassiosira hydra n. sp.', 2: 'Thalassiosira hydra n. sp.', 3: 'Thalassiosira hydra n. sp.', 4: 'Thalassiosira hydra n. sp.', 5: 'Thalassiosira hydra n. sp.', 6: 'Thalassiosira hydra n. sp.', 7: 'Rylandsia inaequiradiata', 8: 'Rylandsia inaequiradiata', 9: 'Rylandsia inaequiradiata'},
  8: {1: 'Hemiaulus pacificus n. comb.', 2: 'Hemiaulus pacificus n. comb.', 3: 'Hemiaulus pacificus n. comb.', 4: 'Cestodiscus sp.', 5: 'Cestodiscus sp.', 6: 'Cestodiscus sp.'},
  9: {1: 'Thalassiosira primalabiata n. sp.', 2: 'Thalassiosira primalabiata n. sp.', 3: 'Thalassiosira primalabiata n. sp.', 4: 'Thalassiosira primalabiata n. sp.', 5: 'Thalassiosira primalabiata n. sp.', 6: 'Thalassiosira primalabiata n. sp.', 7: 'Thalassiosira primalabiata n. sp.', 8: 'Thalassiosira primalabiata n. sp.'},
  10: {1: 'Stephanopyxis hyalomarginata', 2: 'Stephanopyxis hyalomarginata', 3: 'Stephanopyxis hyalomarginata', 4: 'Stephanopyxis hyalomarginata', 5: 'Stephanopyxis hyalomarginata', 6: 'Stephanopyxis hyalomarginata', 7: 'Stephanopyxis superba', 8: 'Stephanopyxis eocaenica', 9: 'Stephanopyxis eocaenica', 10: 'Stephanopyxis eocaenica', 11: 'Stephanopyxis eocaenica'},
  11: {1: 'Rhizosolenia gravida n. sp.', 2: 'Rhizosolenia gravida n. sp.', 3: 'Rhizosolenia gravida n. sp.', 4: 'Rhizosolenia gravida n. sp.', 5: 'Rhizosolenia gravida n. sp.', 6: 'Rhizosolenia gravida n. sp.', 7: 'Rhizosolenia gravida n. sp.'},
  12: {1: 'Pyxilla prolongata s.l.', 2: 'Pyxilla prolongata s.l.', 3: 'Pyxilla prolongata s.l.', 4: 'Pyxilla prolongata s.l.', 5: 'Pyxilla prolongata s.l.', 6: 'Pyrgupyxis eocena', 7: 'Pyrgupyxis eocena'},
  13: {1: 'Pterotheca danica', 2: 'Pterotheca danica', 3: 'Pterotheca danica', 4: 'Pterotheca spada', 5: 'Pterotheca spada', 6: 'Pterotheca major', 7: 'Pterotheca major', 8: 'Pterotheca major', 9: 'Pterotheca danica'},
  14: {1: 'Coscinodiscus rhombicus', 2: 'Coscinodiscus rhombicus', 3: 'Coscinodiscus rhombicus', 4: 'Coscinodiscus rhombicus', 5: 'Coscinodiscus rhombicus', 6: 'Goniothecium odontella', 7: 'Goniothecium odontella', 8: 'Goniothecium odontella', 9: 'Triceratium unguiculatum s.l.', 10: 'Triceratium unguiculatum s.l.', 11: 'Triceratium unguiculatum s.l.', 12: 'Triceratium unguiculatum s.l.'},
  15: {1: 'Triceratium groningensis', 2: 'Triceratium groningensis', 3: 'Triceratium groningensis', 4: 'Triceratium groningensis f. quadrata n.f.', 5: 'Triceratium groningensis f. quadrata n.f.', 6: 'Triceratium groningensis f. quadrata n.f.'},
  16: {1: 'Triceratium unguiculatum s.l.', 2: 'Triceratium unguiculatum s.l.', 3: 'Triceratium unguiculatum s.l.', 4: 'Triceratium unguiculatum s.l.'},
  17: {1: 'Pseudotriceratium radiosoreticulatum', 2: 'Pseudotriceratium radiosoreticulatum', 3: 'Pseudotriceratium radiosoreticulatum', 4: 'Pseudotriceratium chenevieri', 5: 'Triceratium macroporum', 6: 'Triceratium macroporum', 7: 'Trinacria simulacrum', 8: 'Trinacria excavata'},
  18: {1: 'Lisitzinia ornata', 2: 'Lisitzinia ornata', 3: 'Lisitzinia ornata', 4: 'Lisitzinia ornata'},
  19: {1: 'Hemiaulus taurus n. sp.', 2: 'Hemiaulus taurus n. sp.', 3: 'Hemiaulus taurus n. sp.', 4: 'Hemiaulus taurus n. sp.', 5: 'Hemiaulus taurus n. sp.', 6: 'Hemiaulus taurus n. sp.', 7: 'Hemiaulus taurus n. sp.', 8: 'Hemiaulus taurus n. sp.'},
  20: {1: 'Hemiaulus caracteristicus', 2: 'Hemiaulus caracteristicus', 3: 'Hemiaulus caracteristicus', 4: 'Hemiaulus caracteristicus', 5: 'Hemiaulus caracteristicus', 6: 'Hemiaulus incisus', 7: 'Hemiaulus sp.', 8: 'Hemiaulus sp.', 9: 'Hemiaulus sp.'},
  21: {1: 'Hemiaulus reflexispinosus', 2: 'Hemiaulus reflexispinosus', 3: 'Hemiaulus reflexispinosus', 4: 'Skeletonema barbadensis', 5: 'Baxteria brunii', 6: 'Baxteria brunii', 7: 'Baxteria brunii', 8: 'Navicula udintsevii', 9: 'Grammatophora sp.', 10: 'Sceptroneis pesplanus', 11: 'Rouxia granda', 12: 'Rouxia obesa', 13: 'Rouxia hannae'},
  22: {1: 'Kozloviella minor', 2: 'Hyalodiscus sp.', 3: 'Stictodiscus novaezealandica', 4: 'Coscinodiscus praenitidus', 5: 'Coscinodiscus praenitidus', 6: 'Rocella schraderi', 7: 'Stictodiscus sp.', 8: 'Stictodiscus sp.', 9: 'Goniothecium odontella'},
  23: {1: 'Brightwellia spiralis', 2: 'Brightwellia spiralis', 3: 'Brightwellia spiralis', 4: 'Coscinodiscus bulliens', 5: 'Coscinodiscus bulliens v. 1', 6: 'Coscinodiscus excavatus v. tuberosa'},
  24: {1: 'Rossiella sp.', 2: 'Rossiella sp.', 3: 'Synedra jouseana', 4: 'Synedra jouseana', 5: 'Synedra jouseana', 6: 'Synedra jouseana', 7: 'Synedra jouseana', 8: 'Sceptroneis ligulatus', 9: 'Pleurosigma sp.', 10: 'Rhizosolenia praebarboi'},
  25: {1: 'Genus and species uncertain #1', 2: 'Genus and species uncertain #1', 3: 'Genus and species uncertain #1', 4: 'Genus and species uncertain #1', 5: 'Genus and species uncertain #2', 6: 'Genus and species uncertain #2', 7: 'Genus and species uncertain #2', 8: 'Genus and species uncertain #3', 9: 'Genus and species uncertain #3'},
 },
 # 1977 Gombos (P38 · DSDP 36 ch.11 · 포클랜드 고원·말비나스 외분지) — 텍스트 레이어가
 # 깨끗해 저자명만 빼고 옮겼다. Plate 1 의 "Figures 1-6 Eucampia balaustium" 은
 # 시료 목록이 1~5 이고 6 은 바로 아래 Bogorovia 의 것이라 1~5 로 읽었다.
 # `(?)` 는 이름 끝 `?` 로(270 과 같다). Plate 15 의 4~6 `"artifacts"` 와
 # 변종 `v.`·`n.v.` 꼬리는 원문대로(278·279 뒤로 파서가 읽는다)
 "1977_gombos_dsdp36_falkland": {
  1: {1: 'Eucampia balaustium', 2: 'Eucampia balaustium', 3: 'Eucampia balaustium', 4: 'Eucampia balaustium', 5: 'Eucampia balaustium', 6: 'Bogorovia veniamini', 7: 'Bogorovia veniamini', 8: 'Charcotia actinochilus'},
  2: {1: 'Actinocyclus ingens?', 2: 'Actinocyclus ingens?', 3: 'Genus et species indet. D', 4: 'Genus et species indet. D', 5: 'Stephanopyxis turris', 6: 'Coscinodiscus endoi', 7: 'Coscinodiscus endoi'},
  3: {1: 'Coscinodiscus elliptopora', 2: 'Coscinodiscus elliptopora', 3: 'Coscinodiscus elliptopora', 4: 'Coscinodiscus lentiginosus', 5: 'Coscinodiscus lentiginosus', 6: 'Coscinodiscus elliptopora'},
  4: {1: 'Coscinodiscus vulnificus n. sp.', 2: 'Coscinodiscus vulnificus n. sp.', 3: 'Coscinodiscus vulnificus n. sp.', 4: 'Cosmiodiscus insignis', 5: 'Cosmiodiscus insignis', 6: 'Thalassiosira nordenskioldii', 7: 'Thalassiosira nordenskioldii', 8: 'Hemidiscus karstenii'},
  5: {1: 'Thalassiosira cf. oestrupii', 2: 'Thalassiosira cf. oestrupii', 3: 'Coscinodiscus endoi', 4: 'Thalassiosira cf. burckliana', 5: 'Coscinodiscus marginatus', 6: 'Cocconeis sp.', 7: 'Cocconeis sp.', 8: 'Cestodiscus ? sp.'},
  6: {1: 'Arachnoidiscus cf. ehrenbergii', 2: 'Chaetoceros sp. B', 3: 'Coscinodiscus kolbei', 4: 'Bruniopsis mirabilis'},
  7: {1: 'Nitzschia praeinterfrigidaria', 2: 'Nitzschia praeinterfrigidaria', 3: 'Nitzschia interfrigidaria', 4: 'Nitzschia cylindrica', 5: 'Nitzschia cylindrica', 6: 'Nitzschia cf. efferans', 7: 'Nitzschia sp. A', 8: 'Nitzschia sp. A', 9: 'Nitzschia sp. B', 10: 'Rouxia naviculoides', 11: 'Rouxia naviculoides', 12: 'Rouxia antarctica', 13: 'Rouxia californica', 14: 'Rouxia heteropolara', 15: 'Rouxia heteropolara'},
  8: {1: 'Denticula hustedtii', 2: 'Denticula hustedtii', 3: 'Denticula hustedtii', 4: 'Denticula hustedtii', 5: 'Denticula hustedtii?', 6: 'Denticula lauta', 7: 'Denticula lauta', 8: 'Denticula nicobarica', 9: 'Denticula cf. dimorpha', 10: 'Denticula cf. dimorpha', 11: 'Denticula dimorpha', 12: 'Denticula lauta', 13: 'Nitzschia kerguelensis', 14: 'Nitzschia kerguelensis', 15: 'Nitzschia pliocena', 16: 'Nitzschia separanda', 17: 'Nitzschia fossilis', 18: 'Nitzschia clementei n. sp.', 19: 'Nitzschia clementei n. sp.', 20: 'Nitzschia clementei n. sp.', 21: 'Nitzschia cf. efferans'},
  9: {1: 'Rouxia heteropolara', 2: 'Nitzschia kerguelensis', 3: 'Coscinodiscus elliptopora'},
  10: {1: 'Genus et species indet. D', 2: 'Genus et species indet. D', 3: 'Genus et species indet. D'},
  11: {1: 'Eucampia balaustium'},
  12: {1: 'Bogorovia veniamini', 2: 'Bogorovia veniamini', 3: 'Bogorovia veniamini', 4: 'Bogorovia veniamini', 5: 'Synedra jouseana', 6: 'Synedra jouseana v. A', 7: 'Synedra jouseana', 8: 'Genus et species indet. C', 9: 'Denticula cf. antarctica', 10: 'Denticula cf. antarctica'},
  13: {1: 'Sceptroneis caduceus', 2: 'Sceptroneis caduceus', 3: 'Sceptroneis grunowii', 4: 'Sceptroneis grunowii', 5: 'Sceptroneis sp.', 6: 'Sceptroneis sp. A', 7: 'Sceptroneis sp. B', 8: 'Sceptroneis sp. B', 9: 'Nitzschia denticuloides', 10: 'Nitzschia denticuloides', 11: 'Nitzschia denticuloides'},
  14: {1: 'Rhaphoneis aff. belgica', 2: 'Rhaphoneis aff. belgica', 3: 'Rhaphoneis aff. belgica', 4: 'Rhaphoneis aff. belgica', 5: 'Rhaphoneis cf. amphiceros v. elongata', 6: 'Rhaphoneis aff. belgica', 7: 'Rhaphoneis sp. B', 8: 'Rhaphoneis sp. A', 9: 'Grammatophora sp.'},
  15: {1: 'Hemiaulus polymorphus', 2: 'Hemiaulus polymorphus', 3: 'Hemiaulus incisus', 4: 'Hemiaulus "artifacts"', 5: 'Hemiaulus "artifacts"', 6: 'Hemiaulus "artifacts"', 7: 'Hemiaulus clavinger'},
  16: {1: 'Hemiaulus incurvus', 2: 'Hemiaulus incurvus', 3: 'Hemiaulus incurvus', 4: 'Hemiaulus incurvus', 5: 'Hemiaulus incurvus', 6: 'Hemiaulus incurvus', 7: 'Hemiaulus incurvus'},
  17: {1: 'Hemiaulus incurvus', 2: 'Hemiaulus incurvus', 3: 'Hemiaulus incurvus', 4: 'Hemiaulus cf. ambiguus', 5: 'Hemiaulus subacutus', 6: 'Hemiaulus subacutus', 7: 'Hemiaulus subacutus', 8: 'Hemiaulus subacutus'},
  18: {1: 'Hemiaulus polymorphus', 2: 'Hemiaulus polymorphus', 3: 'Hemiaulus polymorphus', 4: 'Hemiaulus polymorphus', 5: 'Hemiaulus polycystinorum'},
  19: {1: 'Hemiaulus sp. A', 2: 'Hemiaulus sp. A', 3: 'Hemiaulus sp. B', 4: 'Hemiaulus disimilis', 5: 'Hemiaulus ? sp. C', 6: 'Hemiaulus elegans', 7: 'Hemiaulus elegans'},
  20: {1: 'Hemiaulus sp. D', 2: 'Hemiaulus sp. D', 3: 'Hemiaulus altus', 4: 'Hemiaulus altus', 5: 'Hemiaulus inaequilaterus n. sp.', 6: 'Hemiaulus inaequilaterus n. sp.', 7: 'Hemiaulus inaequilaterus n. sp.'},
  21: {1: 'Pyrgupyxis prolongata', 2: 'Pyrgupyxis prolongata', 3: 'Pyrgupyxis prolongata', 4: 'Pyrgupyxis prolongata', 5: 'Pyrgupyxis prolongata', 6: 'Pyrgupyxis prolongata', 7: 'Pyrgupyxis prolongata', 8: 'Pyrgupyxis johnsoniana v. corniculum', 9: 'Pyrgupyxis johnsoniana v. corniculum', 10: 'Pyrgupyxis johnsoniana v. corniculum', 11: 'Pyrgupyxis sp. B'},
  22: {1: 'Pyrgupyxis sp. A', 2: 'Pyrgupyxis sp. A', 3: 'Pyrgupyxis cf. johnsoniana', 4: 'Pyrgupyxis johnsoniana', 5: 'Pyrgupyxis johnsoniana', 6: 'Pyrgupyxis eocena', 7: 'Pyrgupyxis eocena', 8: 'Pyrgupyxis johnsoniana', 9: 'Pyrgupyxis sp. B', 10: 'Pyrgupyxis sp. B', 11: 'Pyrgupyxis prolongata'},
  23: {1: 'Pterotheca aculeifera', 2: 'Pterotheca aculeifera', 3: 'Pterotheca sp. A', 4: 'Pterotheca sp. A', 5: 'Pterotheca danica', 6: 'Rhizosolenia sp. A', 7: 'Rhizosolenia sp. B'},
  24: {1: 'Chaetoceros sp. A', 2: 'Chaetoceros sp. A', 3: 'Chaetoceros sp. A', 4: 'Chaetoceros sp. A', 5: 'Chaetoceros sp. A', 6: 'Chaetoceros sp. A'},
  25: {1: 'Asterolampra vulgaris', 2: 'Asterolampra insignis', 3: 'Asterolampra vulgaris', 4: 'Asterolampra insignis', 5: 'Asterolampra vulgaris', 6: 'Stictodiscus californicus v. nitida', 7: 'Stictodiscus californicus v. nitida'},
  26: {1: 'Actinoptychus undulatus s.l.', 2: 'Actinoptychus undulatus s.l.', 3: 'Actinoptychus undulatus s.l.', 4: 'Arachnoidiscus cf. ehrenbergii', 5: 'Melosira architecturalis', 6: 'Melosira architecturalis', 7: 'Melosira architecturalis'},
  27: {1: 'Stephanopyxis ? sp.', 2: 'Coscinodiscus cf. vetutissimus', 3: 'Brightwellia pulchra', 4: 'Brightwellia pulchra', 5: 'Stephanopyxis cf. simonseni', 6: 'Craspedodiscus molleri'},
  28: {1: 'Stephanopyxis sp. A', 2: 'Stephanopyxis sp. A', 3: 'Stephanopyxis grunowii', 4: 'Stephanopyxis grunowii', 5: 'Stephanopyxis grunowii', 6: 'Stephanopyxis cf. schenckii'},
  29: {1: 'Stephanopyxis superba', 2: 'Stephanopyxis superba', 3: 'Stephanopyxis superba', 4: 'Stephanopyxis superba', 5: 'Stephanopyxis cf. grunowii'},
  30: {1: 'Stephanopyxis superba v. bispinosa n.v.', 2: 'Stephanopyxis superba v. bispinosa n.v.', 3: 'Stephanopyxis superba v. trispinosa n.v.', 4: 'Stephanopyxis superba v. trispinosa n.v.', 5: 'Stephanopyxis superba v. trispinosa n.v.', 6: 'Stephanopyxis superba v. trispinosa n.v.', 7: 'Stephanopyxis cf. hyalomarginata', 8: 'Stephanopyxis superba v. bispinosa n.v.', 9: 'Stephanopyxis superba v. trispinosa n.v.'},
  31: {1: 'Stephanopyxis grunowii', 2: 'Stephanopyxis grunowii', 3: 'Stephanopyxis eocenica', 4: 'Stephanopyxis eocenica', 5: 'Stephanopyxis cf. eocenica', 6: 'Stephanopyxis hyalomarginata', 7: 'Stephanopyxis grunowii'},
  32: {1: 'Stephanopyxis grunowii', 2: 'Stephanopyxis grunowii', 3: 'Stephanopyxis grunowii'},
  33: {1: 'Triceratium unguiculatum', 2: 'Triceratium cf. pulvinar', 3: 'Triceratium unguiculatum'},
  34: {1: 'Triceratium unguiculatum', 2: 'Triceratium unguiculatum', 3: 'Triceratium unguiculatum', 4: 'Triceratium unguiculatum', 5: 'Triceratium unguiculatum', 6: 'Triceratium unguiculatum'},
  35: {1: 'Trinacria simulacrum', 2: 'Trinacria simulacrum', 3: 'Trinacria simulacrum', 4: 'Trinacria simulacrum'},
  36: {1: 'Trinacria simulacrum', 2: 'Trinacria simulacrum', 3: 'Trinacria simulacrum', 4: 'Trinacria simulacrum'},
  37: {1: 'Triceratium cf. tessellatum', 2: 'Triceratium cf. tessellatum', 3: 'Trinacria pileolus', 4: 'Trinacria pileolus', 5: 'Triceratium abyssorum', 6: 'Trinacria excavata'},
  38: {1: 'Trinacria cf. pileolus', 2: 'Triceratium crenulatum', 3: 'Trinacria aries', 4: 'Trinacria aries', 5: 'Triceratium gracillium', 6: 'Trinacria aries'},
  39: {1: 'Odontotropis klavsenii', 2: 'Odontotropis klavsenii', 3: 'Odontotropis klavsenii', 4: 'Odontotropis klavsenii'},
  40: {1: 'Goniothecium odontella', 2: 'Genus et species indet. B', 3: 'Genus et species indet. B', 4: 'Genus et species indet. A', 5: 'Coscinodiscus vigilans', 6: 'Coscinodiscus vigilans', 7: 'Pseudorutilaria monile', 8: 'Genus et species indet. A', 9: 'Eunotia cf. monodon', 10: 'Pterotheca ?'},
  42: {1: 'Coscinodiscus vulnificus n. sp.', 2: 'Coscinodiscus vulnificus n. sp.'},
 },
 # 1983 Ciesielski (P38 일곱째 편 · DSDP 71 ch.25) — 텍스트 레이어(ABBYY)를 저자명 빼고
 # 옮겼다. 깨진 셋(`trianguia` · `/m>mscM/wm` · Plate 4 의 줄 순서)은 렌더해 읽었다.
 # Plate 2 의 13~16 은 원문이 "(transitional to N. interfrigidaria)" 를 덧붙였다 —
 # 약자가 든 괄호라 이름에 안 넣었다. Plate 7 의 1 은 큰 조각·작은 조각이 든 시야다
 "1983_ciesielski_dsdp71_subantarctic": {
  1: {1: 'Nitzschia weaveri n. sp.', 2: 'Nitzschia weaveri n. sp.', 3: 'Nitzschia weaveri n. sp.', 4: 'Nitzschia weaveri n. sp.', 5: 'Nitzschia weaveri n. sp.', 6: 'Nitzschia weaveri n. sp.', 7: 'Nitzschia weaveri n. sp.', 8: 'Nitzschia weaveri n. sp.', 9: 'Nitzschia weaveri n. sp.', 10: 'Nitzschia weaveri n. sp.', 11: 'Nitzschia interfrigidaria', 12: 'Nitzschia interfrigidaria', 13: 'Nitzschia interfrigidaria', 14: 'Nitzschia interfrigidaria', 15: 'Nitzschia interfrigidaria', 16: 'Nitzschia interfrigidaria', 17: 'Nitzschia interfrigidaria', 18: 'Nitzschia interfrigidaria'},
  2: {1: 'Nitzschia praeinterfrigidaria', 2: 'Nitzschia praeinterfrigidaria', 3: 'Nitzschia praeinterfrigidaria', 4: 'Nitzschia praeinterfrigidaria', 5: 'Nitzschia praeinterfrigidaria', 6: 'Nitzschia praeinterfrigidaria', 7: 'Nitzschia praeinterfrigidaria', 8: 'Nitzschia praeinterfrigidaria', 9: 'Nitzschia miocenica', 10: 'Nitzschia miocenica', 11: 'Nitzschia miocenica', 12: 'Nitzschia miocenica', 13: 'Nitzschia praeinterfrigidaria', 14: 'Nitzschia praeinterfrigidaria', 15: 'Nitzschia praeinterfrigidaria', 16: 'Nitzschia praeinterfrigidaria', 17: 'Rouxia sp. 1', 18: 'Rouxia sp. 1', 19: 'Rouxia sp. 1', 20: 'Rouxia sp. 1', 21: 'Rouxia sp. 2', 22: 'Rouxia sp. 2'},
  3: {1: 'Nitzschia cf. praeinterfrigidaria', 2: 'Nitzschia cf. praeinterfrigidaria', 3: 'Nitzschia cf. praeinterfrigidaria', 4: 'Nitzschia cf. praeinterfrigidaria', 5: 'Nitzschia praeinterfrigidaria', 6: 'Hemidiscus karstenii f. 1'},
  4: {1: 'Hemidiscus karstenii f. 1', 2: 'Hemidiscus karstenii f. 1', 3: 'Hemidiscus karstenii f. 1', 4: 'Hemidiscus karstenii f. 1', 5: 'Hemidiscus karstenii f. 1', 6: 'Coscinodiscus lentiginosus f. obovatus n. subsp.', 7: 'Coscinodiscus lentiginosus f. obovatus n. subsp.', 8: 'Coscinodiscus lentiginosus f. obovatus n. subsp.'},
  5: {1: 'Cosmiodiscus insignis f. triangula', 2: 'Cosmiodiscus insignis f. triangula', 3: 'Cosmiodiscus insignis f. triangula', 4: 'Cosmiodiscus insignis f. triangula', 5: 'Cosmiodiscus insignis f. triangula', 6: 'Cosmiodiscus insignis f. triangula', 7: 'Cosmiodiscus insignis f. triangula', 8: 'Cosmiodiscus insignis f. triangula', 9: 'Cosmiodiscus insignis f. triangula', 10: 'Cosmiodiscus insignis f. triangula'},
  6: {1: 'Asteromphalus sp. 1', 2: 'Asteromphalus sp. 1', 3: 'Lithodesmium cf. minusculum', 4: 'Lithodesmium cf. minusculum', 5: 'Asteromphalus sp. 2', 6: 'Asteromphalus sp. 1', 7: 'Coscinodiscus vulnificus', 8: 'Coscinodiscus vulnificus', 9: 'Asteromphalus sp. 1'},
  7: {1: 'Brunia mirabilis', 2: 'Brunia mirabilis', 3: 'Thalassiosira torokina', 4: 'Thalassiosira torokina', 5: 'Thalassiosira torokina', 6: 'Thalassiosira torokina'},
 },
 # 1991 Fenner 팔레오세 (P38 · 114 ch.6) — 텍스트 레이어(OCR)를 렌더로 대조해 옮겼다.
 # `Hemiaulusl` 은 `Hemiaulus?`(원문의 속 의심 표시)다. 저자명·`sensu Gombos (1976)`·
 # `Fenner (1977)`·`Harwood (1988)` 같은 인용은 뺐다. Plate 11 의 27 은 Grunowiella
 # 껍데기가 뭉친 분립(pellet)이라 낱개 그림이 아니어서 뺐다
 "1991_fenner_odp114_paleocene": {
  1: {1: 'Rhizosolenia hebetata var.', 2: 'Hemiaulus? fragilis', 3: 'Pseudopodosira bella', 4: 'Rhizosolenia cretacea', 5: 'Hemiaulus? ciesielskii sp. nov.', 6: 'Hemiaulus? ciesielskii sp. nov.', 7: 'Triceratium gombosii sp. nov.', 8: 'Rhizosolenia hebetata var.', 9: 'Rhizosolenia cretacea', 10: 'Hemiaulus affinis', 11: 'Hemiaulus? oonkii sp. nov.', 12: 'Hemiaulus? oonkii sp. nov.', 13: 'Hemiaulus? oonkii sp. nov.', 14: 'Hemiaulus? oonkii sp. nov.'},
  2: {1: 'Hemiaulus? beatus sp. nov.', 2: 'Hemiaulus? beatus sp. nov.', 3: 'Hemiaulus? beatus sp. nov.', 4: 'Hemiaulus? velatus sp. nov.', 5: 'Hemiaulus? velatus sp. nov.', 6: 'Hemiaulus? velatus sp. nov.', 7: 'Hemiaulus? velatus sp. nov.', 8: 'Hemiaulus? velatus sp. nov.', 9: 'Hemiaulus? sp.', 10: 'Pterotheca sp. 1', 11: 'Hemiaulus? velatus sp. nov.', 12: 'Hemiaulus sp. 3', 13: 'Pterotheca evermanni', 14: 'Hemiaulus sp.'},
  3: {1: 'Hemiaulus sp.', 2: 'Genus et species indet. 1', 3: 'Hemiaulus aff. grassus', 4: 'Hemiaulus aff. grassus', 5: 'Hemiaulus aff. grassus', 6: 'Hemiaulus aff. grassus', 7: 'Hemiaulus sp.'},
  4: {1: 'Hemiaulus sp. 5', 2: 'Sphynctolethus hemiauloides', 3: 'Hemiaulus altus', 4: 'Sphynctolethus hemiauloides', 5: 'Hemiaulus elegans var. intermedia', 6: 'Hemiaulus sp.', 7: 'Hemiaulus elegans var. intermedia', 8: 'Hemiaulus sp. 5', 9: 'Hemiaulus sp. 5', 10: 'Hemiaulus sp. F'},
  5: {1: 'Xanthiopyxis aff. structuralis', 2: 'Xanthiopyxis sp.', 3: 'Triceratium sp.', 4: 'Hemiaulus sp.', 5: 'Hemiaulus inaequilaterus', 6: 'Hemiaulus inaequilaterus', 7: 'Hemiaulus inaequilaterus', 8: 'Hemiaulus inaequilaterus', 9: 'Hemiaulus inaequilaterus'},
  6: {1: 'Genus et species indet.', 2: 'Genus et species indet.', 3: 'Hemiaulus? conicus sp. nov.', 4: 'Hemiaulus? conicus sp. nov.', 5: 'Hemiaulus? conicus sp. nov.', 6: 'Hemiaulus? conicus sp. nov.', 7: 'Hemiaulus kristoffersenii sp. nov.', 8: 'Hemiaulus sp. 2', 9: 'Hemiaulus sp. 2', 10: 'Genus et species indet.', 11: 'Hemiaulus? conicus sp. nov.', 12: 'Hemiaulus sp.', 13: 'Hemiaulus kristoffersenii sp. nov.'},
  7: {1: 'Pterotheca sp.', 2: 'Pterotheca sp.', 3: 'Hemiaulus inaequilaterus var.', 4: 'Hemiaulus inaequilaterus var.?', 5: 'Hemiaulus sp. 1', 6: 'Hemiaulus sp.', 7: 'Pseudostictodiscus picus', 8: 'Trinacria senta', 9: 'Hemiaulus peripterus', 10: 'Hemiaulus inaequilaterus var.', 11: 'Hemiaulus sp. 1', 12: 'Hemiaulus sp. 1'},
  8: {1: 'Hemiaulus aff. speciosus', 2: 'Hemiaulus aff. speciosus', 3: 'Hemiaulus aff. speciosus', 4: 'Xanthiopyxis sp. 2', 5: 'Hemiaulus subacutus', 6: 'Hemiaulus subacutus', 7: 'Pterotheca kittoniana', 8: 'Hemiaulus polymorphus var. charkovianus', 9: 'Hemiaulus polymorphus var. charkovianus', 10: 'Hemiaulus polymorphus var. charkovianus', 11: 'Hemiaulus rossicus', 12: 'Hemiaulus rossicus', 13: 'Hemiaulus rossicus', 14: 'Hemiaulus rossicus'},
  9: {1: 'Triceratium gombosii', 2: 'Triceratium gombosii', 3: 'Pseudopyxilla tempereana', 4: 'Pseudopyxilla sp.', 5: 'Eunotogramma sp.', 6: 'Coscinodiscus bulliens', 7: 'Triceratium mirabile', 8: 'Triceratium mirabile', 9: 'Triceratium mirabile', 10: 'Triceratium mirabile', 11: 'Trinacria deciusii', 12: 'Trinacria deciusii', 13: 'Trinacria deciusii', 14: 'Trinacria deciusii', 15: 'Trinacria deciusii', 16: 'Trinacria deciusii', 17: 'Triceratium schulzii', 18: 'Triceratium schulzii', 19: 'Triceratium schulzii', 20: 'Triceratium schulzii', 21: 'Triceratium schulzii'},
  10: {1: 'Stephanopyxis discrepans', 2: 'Stephanopyxis sp. 2', 3: 'Stephanopyxis sp. 1', 4: 'Genus et species indet.', 5: 'Stephanopyxis marginata', 6: 'Stephanopyxis schulzii', 7: 'Stephanopyxis turris var.', 8: 'Hemiaulus sp.', 9: 'Hemiaulus incisus', 10: 'Hemiaulus nocchiae sp. nov.', 11: 'Hemiaulus nocchiae sp. nov.'},
  11: {1: 'Grunowiella palaeocaenica var. palaeocaenica', 2: 'Grunowiella palaeocaenica var. palaeocaenica', 3: 'Grunowiella palaeocaenica var. palaeocaenica', 4: 'Grunowiella palaeocaenica var. palaeocaenica', 5: 'Grunowiella sp.', 6: 'Grunowiella sp.', 7: 'Grunowiella sp.', 8: 'Sceptroneis sp.', 9: 'Sceptroneis sp. 1', 10: 'Sceptroneis sp. 1', 11: 'Grunowiella palaeocaenica var. alternans var. nov.', 12: 'Grunowiella gemmata var.', 13: 'Grunowiella gemmata', 14: 'Trochosira radiata', 15: 'Trochosira trochlea', 16: 'Trochosira radiata', 17: 'Trochosira radiata', 18: 'Trochosira marginata', 19: 'Trochosira aff. mirabilis', 20: 'Trochosira aff. mirabilis', 21: 'Trochosira sp.', 22: 'Trochosira aff. gracillima', 23: 'Hyalodiscus sp.', 24: 'Grunowiella sp.', 25: 'Trochosira aff. gracillima', 26: 'Coscinodiscus cruxii sp. nov.'},
 },
 # 2003 Arney 외 (P38 · 183 ch.6) — 디지털 텍스트 레이어. 철자는 인쇄 그대로
 # (`Dactyliozolen`). Plate P2 의 2·3 은 원문이 "Stephanopyxis turris group" —
 # `group` 은 이름에 안 넣었다. 12 는 "Hemiaulus sp. aff. H. giganteus" 를 줄였다
 "2003_arney_odp183_kerguelen_oligocene_miocene": {
  1: {1: 'Coscinodiscus marginatus', 2: 'Dactyliozolen antarcticus', 3: 'Triceratium macroporum', 4: 'Actinoptychus bipunctatus', 5: 'Paralia sulcata', 6: 'Actinocyclus ingens', 7: 'Stephanopyxis turris', 8: 'Stephanopyxis turris', 9: 'Denticulopsis maccollumii', 10: 'Denticulopsis hustedtii', 11: 'Denticulopsis hustedtii', 12: 'Stephanogonia hanzawae', 13: 'Crucidenticula nicobarica', 14: 'Nitzschia kerguelensis', 15: 'Araniscus lewisianus'},
  2: {1: 'Cavitatus jouseanus', 2: 'Stephanopyxis turris', 3: 'Stephanopyxis turris', 4: 'Hemiaulus polycystinorum', 5: 'Hemiaulus pungens', 6: 'Hemiaulus pungens', 7: 'Hemiaulus inaequilaterus', 8: 'Sceptroneis mayenica', 9: 'Stephanopyxis turris var. trispinosus', 10: 'Stephanopyxis turris var. trispinosus', 11: 'Coscinodiscus rhombicus', 12: 'Hemiaulus aff. giganteus'},
  3: {1: 'Coscinodiscus decrescens', 2: 'Actinocyclus octonarius', 3: 'Coscinodiscus asteromphalus', 4: 'Thalassiosira sp.', 5: 'Azpeitia endoi'},
  4: {1: 'Asteromphalus oligocenicus', 2: 'Stephanopyxis turris', 3: 'Stephanopyxis turris', 4: 'Stephanopyxis barbadensis', 5: 'Rocella praenitida', 6: 'Rocella vigilans var. a', 7: 'Pseudorocella barbadensis', 8: 'Pseudotriceratium chenevieri'},
 },
 "1991_fenner_odp114_pliocene_quaternary": {
  1: {1: "Thalassiosira kolbei", 2: "Hemidiscus karstenii", 3: "Thalassiosira elliptipora",
   4: "Thalassiosira kolbei"},
  2: {1: "Actinocyclus ingens f. planus", 2: "Actinocyclus ingens f. planus",
   3: "Thalassiosira kolbei", 4: "Thalassiosira kolbei"},
  3: {1: "Simonseniella barboi", 2: "Thalassiosira elliptipora", 3: "Simonseniella barboi",
   4: "Nitzschia weaveri", 5: "Thalassiosira vulnifica"},
 },
 # 1990 Gersonde (P38 넷째 편) — 원문 그대로, 저자명은 뺀다. 새 이름 꼬리
 # (`sp. nov.`·`var. nov.`·`stat. nov.`·`comb. nov.`)는 원문 그대로 남긴다.
 # Plate 3·4·5 는 SEM 이 섞였다(5 의 4·7 만 LM). Plate 1 의 2 는 원문이 꼬리 없이
 # `Thalassiosira kolbei` 라 적었다 — 새 조합은 Plate 5 에서만 `comb. nov.` 를 단다
 "1990_gersonde_odp113_taxonomy": {
  1: {**{k: "Actinocyclus ingens" for k in (1, 3, 4, 5)}, 2: "Thalassiosira kolbei",
   6: "Actinocyclus ingens var. nodus stat. nov.", 7: "Actinocyclus ingens var. ovalis var. nov."},
  2: {1: "Asteromphalus kennettii sp. nov.", 2: "Thalassiosira convexa var. aspinosa", 5: "Thalassiosira convexa var. aspinosa", 3: "Thalassiosira fraga", 4: "Asteromphalus inaequabilis sp. nov."},
  3: {**{k: "Actinocyclus ingens var. ovalis var. nov." for k in (1, 2, 3)}, **{k: "Actinocyclus ingens var. nodus stat. nov." for k in (4, 5, 6, 7)},
   8: "Actinocyclus ingens", 9: "Actinocyclus ingens"},
  4: {1: "Actinocyclus ingens", **{k: "Thalassiosira convexa var. aspinosa" for k in (2, 3, 4)}, 5: "Thalassiosira fraga", 6: "Thalassiosira fraga"},
  5: {1: "Thalassiosira fraga", 2: "Thalassiosira fraga", **{k: "Thalassiosira kolbei comb. nov." for k in (3, 5, 6)},
   4: "Actinocyclus ingens var. ovalis var. nov.", 7: "Actinocyclus ingens var. ovalis var. nov.", 8: "Thalassiosira spumellaroides", 9: "Thalassiosira spumellaroides"},
  6: {**{k: "Actinocyclus ingens var. ovalis var. nov." for k in (1, 4, 5)}, 2: "Asteromphalus kennettii sp. nov.", 3: "Asteromphalus inaequabilis sp. nov."},
 },
 # 1990 Gersonde & Harwood (113 ch.25 · 백악기 영양세포) — 원문 그대로, 저자명은 뺀다.
 # 텍스트 레이어(ABBYY)가 깨끗했다. `Gladiusperfectus`·`Rhynchopyxissiphonoides` 처럼 붙은
 # 낱말과 Plate 18 의 `IMicroorbis`(= `?Microorbis`)는 렌더해 바로잡았다.
 # Plate 10 fig.1 은 원문이 "Kerkis pseudoseptal plate" — 종을 안 적어 `Kerkis sp.` 로 둔다
 "1990_gersonde_harwood_odp113_cretaceous_vegetative": {
  1: {1: 'Praethalassiosiropsis hasleae sp. nov.', 2: 'Praethalassiosiropsis hasleae sp. nov.', 3: 'Praethalassiosiropsis hasleae sp. nov.', 4: 'Praethalassiosiropsis hasleae sp. nov.', 5: 'Praethalassiosiropsis hasleae sp. nov.', 6: 'Praethalassiosiropsis hasleae sp. nov.', 7: 'Praethalassiosiropsis hasleae sp. nov.', 8: 'Praethalassiosiropsis hasleae sp. nov.', 9: 'Praethalassiosiropsis hasleae sp. nov.'},
  2: {1: 'Praethalassiosiropsis hasleae sp. nov.', 2: 'Praethalassiosiropsis hasleae sp. nov.', 3: 'Rhynchopyxis siphonoides sp. nov.', 4: 'Rhynchopyxis siphonoides sp. nov.', 5: 'Rhynchopyxis siphonoides sp. nov.', 6: 'Rhynchopyxis siphonoides sp. nov.', 7: 'Microorbis convexus sp. nov.', 8: 'Microorbis convexus sp. nov.', 9: 'Microorbis undulatus sp. nov.', 10: 'Microorbis undulatus sp. nov.', 11: 'Basilicostephanus mirabilis sp. nov.', 12: 'Basilicostephanus mirabilis sp. nov.'},
  3: {1: 'Rhynchopyxis siphonoides sp. nov.', 2: 'Rhynchopyxis siphonoides sp. nov.', 3: 'Rhynchopyxis siphonoides sp. nov.', 4: 'Basilicostephanus ornatus sp. nov.', 5: 'Basilicostephanus mirabilis sp. nov.', 6: 'Kerkis bispinosa sp. nov.', 7: 'Basilicostephanus mirabilis sp. nov.', 8: 'Basilicostephanus mirabilis sp. nov.', 9: 'Kerkis bispinosa sp. nov.'},
  4: {1: 'Ancylopyrgus reticulatus sp. nov.', 2: 'Ancylopyrgus reticulatus sp. nov.', 3: 'Ancylopyrgus reticulatus sp. nov.', 4: 'Ancylopyrgus reticulatus sp. nov.', 5: 'Basilicostephanus ornatus sp. nov.', 6: 'Basilicostephanus ornatus sp. nov.', 7: 'Basilicostephanus ornatus sp. nov.', 8: 'Basilicostephanus ornatus sp. nov.', 9: 'Basilicostephanus ornatus sp. nov.', 10: 'Basilicostephanus ornatus sp. nov.', 11: 'Basilicostephanus ornatus sp. nov.', 12: 'Basilicostephanus ornatus sp. nov.', 13: 'Basilicostephanus mirabilis sp. nov.', 14: 'Basilicostephanus mirabilis sp. nov.', 15: 'Basilicostephanus ornatus sp. nov.', 16: 'Basilicostephanus ornatus sp. nov.', 17: 'Basilicostephanus ornatus sp. nov.', 18: 'Gladius perfectus sp. nov.', 19: 'Ancylopyrgus reticulatus var. elongatus var. nov.', 20: 'Ancylopyrgus reticulatus var. elongatus var. nov.', 21: 'Basilicostephanus mirabilis sp. nov.', 22: 'Basilicostephanus mirabilis sp. nov.', 23: 'Ancylopyrgus reticulatus var. elongatus var. nov.', 24: 'Ancylopyrgus reticulatus var. elongatus var. nov.'},
  5: {1: 'Basilicostephanus ornatus sp. nov.', 2: 'Basilicostephanus ornatus sp. nov.', 3: 'Basilicostephanus ornatus sp. nov.', 4: 'Basilicostephanus ornatus sp. nov.', 5: 'Basilicostephanus ornatus sp. nov.', 6: 'Basilicostephanus ornatus sp. nov.', 7: 'Basilicostephanus ornatus sp. nov.', 8: 'Basilicostephanus ornatus sp. nov.'},
  6: {1: 'Ancylopyrgus reticulatus sp. nov.', 2: 'Ancylopyrgus reticulatus var. elongatus var. nov.', 3: 'Ancylopyrgus reticulatus sp. nov.', 4: 'Ancylopyrgus reticulatus sp. nov.', 5: 'Ancylopyrgus reticulatus sp. nov.', 6: 'Ancylopyrgus reticulatus sp. nov.', 7: 'Ancylopyrgus reticulatus sp. nov.'},
  7: {1: 'Gladius antiquus', 2: 'Gladius antiquus', 3: 'Gladius antiquus var. tenuis var. nov.', 4: 'Gladius antiquus var. tenuis var. nov.', 5: 'Gladius trispinosus sp. nov.', 6: 'Gladius trispinosus sp. nov.', 7: 'Gladius trispinosus var. tenuis var. nov.', 8: 'Gladius trispinosus var. tenuis var. nov.', 9: 'Gladius antiquus var. nodosus var. nov.', 10: 'Gladius antiquus var. tenuis var. nov.', 11: 'Gladius antiquus var. tenuis var. nov.', 12: 'Gladius rhizophorus sp. nov.', 13: 'Gladius rhizophorus sp. nov.', 14: 'Gladius rhizophorus sp. nov.', 15: 'Gladius antiquus var. tenuis var. nov.'},
  8: {1: 'Gladius antiquus', 2: 'Gladius antiquus', 3: 'Gladius antiquus var. tenuis var. nov.', 4: 'Gladius antiquus var. tenuis var. nov.', 5: 'Gladius antiquus', 6: 'Gladius antiquus', 7: 'Gladius antiquus var. tenuis var. nov.'},
  9: {1: 'Gladius trispinosus sp. nov.', 2: 'Gladius trispinosus sp. nov.', 3: 'Gladius trispinosus var. tenuis var. nov.', 4: 'Gladius trispinosus var. tenuis var. nov.', 5: 'Gladius rhizophorus sp. nov.', 6: 'Gladius rhizophorus sp. nov.', 7: 'Gladius rhizophorus sp. nov.'},
  10: {1: 'Kerkis sp.', 2: 'Archepyrgus melosiroides sp. nov.', 3: 'Archepyrgus melosiroides sp. nov.', 4: 'Archepyrgus melosiroides sp. nov.', 5: 'Archepyrgus melosiroides sp. nov.', 6: 'Archepyrgus melosiroides sp. nov.', 7: 'Kerkis bispinosa sp. nov.', 8: 'Kerkis sp.', 9: 'Kerkis sp.', 10: 'Gladiopsis lagenoides sp. nov.', 11: 'Gladiopsis lagenoides sp. nov.', 12: 'Gladiopsis modica sp. nov.', 13: 'Gladiopsis modica sp. nov.', 14: 'Archepyrgus melosiroides sp. nov.', 15: 'Archepyrgus melosiroides sp. nov.', 16: 'Kerkis bispinosa sp. nov.'},
  11: {1: 'Gladiopsis modica sp. nov.', 2: 'Gladiopsis modica sp. nov.', 3: 'Gladiopsis modica sp. nov.', 4: 'Gladiopsis aff. modica', 5: 'Gladiopsis aff. modica', 6: 'Gladiopsis lagenoides sp. nov.', 7: 'Gladiopsis lagenoides sp. nov.', 8: 'Gladiopsis lagenoides sp. nov.'},
  12: {1: 'Amblypyrgus campanellus sp. nov.', 2: 'Amblypyrgus campanellus sp. nov.', 3: 'Amblypyrgus campanellus sp. nov.', 4: 'Amblypyrgus campanellus sp. nov.', 5: 'Amblypyrgus campanellus sp. nov.', 6: 'Amblypyrgus campanellus sp. nov.', 7: 'Amblypyrgus campanellus sp. nov.', 8: 'Amblypyrgus campanellus sp. nov.', 9: 'Amblypyrgus campanellus sp. nov.'},
  13: {1: 'Archepyrgus melosiroides sp. nov.', 2: 'Archepyrgus melosiroides sp. nov.', 3: 'Archepyrgus melosiroides sp. nov.', 4: 'Archepyrgus melosiroides sp. nov.', 5: 'Archepyrgus melosiroides sp. nov.', 6: 'Archepyrgus melosiroides sp. nov.', 7: 'Archepyrgus melosiroides sp. nov.', 8: 'Archepyrgus melosiroides sp. nov.'},
  14: {1: 'Trochus elegantulus sp. nov.', 2: 'Trochus elegantulus sp. nov.', 3: 'Microorbis convexus sp. nov.', 4: 'Trochus elegantulus sp. nov.', 5: 'Microorbis undulatus sp. nov.', 6: 'Microorbis convexus sp. nov.', 7: 'Trochus elegantulus sp. nov.', 8: 'Microorbis undulatus sp. nov.', 9: 'Microorbis convexus sp. nov.'},
  15: {1: 'Trochus elegantulus sp. nov.', 2: 'Trochus elegantulus sp. nov.', 3: 'Gladius perfectus sp. nov.', 4: 'Amblypyrgus campanellus sp. nov.', 5: 'Amblypyrgus campanellus sp. nov.', 6: 'Gladius antiquus', 7: 'Gladius antiquus', 8: 'Gladius perfectus sp. nov.', 9: 'Amblypyrgus campanellus sp. nov.', 10: 'Amblypyrgus campanellus sp. nov.', 11: 'Trochus elegantulus sp. nov.', 12: 'Amblypyrgus campanellus sp. nov.', 13: 'Amblypyrgus campanellus sp. nov.'},
  16: {1: 'Kreagra tripartita sp. nov.', 2: 'Kreagra forfex f. serrata n. f.', 3: 'Kreagra forfex sp. nov.', 4: 'Kreagra forfex sp. nov.', 5: 'Kreagra forfex sp. nov.', 6: 'Kreagra bifalcata sp. nov.', 7: 'Kreagra sp. A', 8: 'Kreagra forfex sp. nov.', 9: 'Kreagra forfex sp. nov.', 10: 'Kreagra forfex sp. nov.', 11: 'Kreagra forfex sp. nov.'},
  17: {1: 'Rhynchopyxis siphonoides sp. nov.', 2: 'Gladius trispinosus var. tenuis var. nov.', 3: 'Gladius trispinosus var. tenuis var. nov.', 4: 'Gladius trispinosus var. tenuis var. nov.', 5: 'Ancylopyrgus reticulatus sp. nov.', 6: 'Ancylopyrgus reticulatus sp. nov.', 7: 'Gladiopsis modica sp. nov.', 8: 'Gladiopsis modica sp. nov.', 9: 'Bilingua rossii sp. nov.', 10: 'Gladius trispinosus sp. nov.', 11: 'Gladius trispinosus sp. nov.', 12: 'Gladius antiquus'},
  18: {1: '?Microorbis convexus', 2: '?Microorbis convexus', 3: '?Microorbis convexus', 4: '?Microorbis convexus', 5: 'Bilingua rossii sp. nov.', 6: 'Bilingua rossii sp. nov.', 7: 'Bilingua rossii sp. nov.', 8: '?Microorbis convexus', 9: 'Bilingua rossii sp. nov.'},
  19: {1: 'Gladius trispinosus var. tenuis var. nov.', 2: 'Gladius trispinosus var. tenuis var. nov.', 3: 'Amblypyrgus campanellus sp. nov.', 4: 'Amblypyrgus campanellus sp. nov.', 5: 'Microorbis convexus sp. nov.', 6: 'Microorbis convexus sp. nov.', 7: 'Basilicostephanus mirabilis sp. nov.', 8: 'Basilicostephanus mirabilis sp. nov.', 9: 'Gladius trispinosus sp. nov.', 10: 'Gladius trispinosus sp. nov.', 11: 'Gladius perfectus sp. nov.', 12: 'Gladius perfectus sp. nov.', 13: 'Gladius perfectus sp. nov.'},
 },
 # 1990 Harwood & Gersonde (113 ch.26 · 백악기 휴면포자) — **규조만 싣는다.** Plate 9 의
 # 5·7~15 와 Plate 10 전부는 황금조 낭포(*Archaeomonas* spp.)와 내골격 와편모조
 # (*Carduifolia toxon*)라 뺐다 — 자르지도 않는다
 "1990_harwood_gersonde_odp113_cretaceous_resting_spores": {
  1: {1: 'Cypellachaetes intricatus n. sp.', 2: 'Cypellachaetes intricatus n. sp.', 3: 'Cypellachaetes intricatus n. sp.', 4: 'Cypellachaetes intricatus n. sp.', 5: 'Calyptosporium perexiguum n. sp.', 6: 'Pseudopyxilla spp.', 7: 'Pseudopyxilla spp.', 8: 'Pseudopyxilla systena n. sp.', 9: 'Pseudopyxilla systena n. sp.', 10: 'Pseudopyxilla furcata n. sp.', 11: 'Pseudopyxilla furcata n. sp.', 12: 'Pseudopyxilla furcata n. sp.', 13: 'Pseudopyxilla furcata n. sp.', 14: 'Pseudopyxilla furcata n. sp.', 15: 'Pseudopyxilla furcata n. sp.'},
  2: {1: 'Dasyangea dactylethra n. sp.', 2: 'Dasyangea dactylethra n. sp.', 3: 'Dasyangea dactylethra n. sp.', 4: 'Dasyangea dactylethra n. sp.', 5: 'Dasyangea dactylethra n. sp.', 6: 'Dasyangea dactylethra n. sp.', 7: 'Dasyangea dactylethra n. sp.', 8: 'Calyptosporium maximum n. sp.', 9: 'Meristosolen cylindratus n. sp.', 10: 'Meristosolen cylindratus n. sp.', 11: 'Calyptosporium galeolum n. sp.', 12: 'Calyptosporium galeolum n. sp.', 13: 'Calyptosporium galeolum n. sp.', 14: 'Calyptosporium galeolum n. sp.', 15: 'Calyptosporium galeolum n. sp.', 16: 'Calyptosporium galeolum n. sp.'},
  3: {1: 'Crossophialus paterus n. sp.', 2: 'Crossophialus paterus n. sp.', 3: 'Crossophialus paterus n. sp.', 4: 'Crossophialus gyroscolus n. sp.', 5: 'Crossophialus gyroscolus n. sp.', 6: 'Crossophialus gyroscolus n. sp.', 7: 'Crossophialus glabrus n. sp.', 8: 'Calyptosporium effalum n. sp.', 9: 'Crossophialus glabrus n. sp.'},
  4: {1: 'Hyalotrochus radiatus n. sp.', 2: 'Hyalotrochus radiatus n. sp.', 3: 'Hyalotrochus radiatus n. sp.', 4: 'Hyalotrochus radiatus n. sp.', 5: 'Hyalotrochus incompositus n. sp.', 6: 'Hyalotrochus incompositus n. sp.', 7: 'Hyalotrochus incompositus n. sp.', 8: 'Hyalotrochus incompositus n. sp.', 9: 'Hyalotrochus incompositus n. sp.', 10: 'Hyalotrochus incompositus n. sp.', 11: 'Calyptosporium lentiginosum n. sp.', 12: 'Calyptosporium lentiginosum n. sp.', 13: 'Calyptosporium lentiginosum n. sp.'},
  5: {1: 'Calyptosporium exasperatum n. sp.', 2: 'Calyptosporium exasperatum n. sp.', 3: 'Calyptosporium exasperatum n. sp.', 4: 'Calyptosporium exasperatum n. sp.', 5: 'Calyptosporium exasperatum n. sp.', 6: 'Calyptosporium exasperatum n. sp.', 7: 'Calyptosporium exasperatum n. sp.', 8: 'Calyptosporium exasperatum n. sp.', 9: 'Calyptosporium exasperatum n. sp.', 10: 'Calyptosporium exasperatum n. sp.', 11: 'Calyptosporium exasperatum n. sp.'},
  6: {1: 'Calyptosporium carinatum n. sp.', 2: 'Calyptosporium carinatum n. sp.', 3: 'Calyptosporium carinatum n. sp.', 4: 'Calyptosporium carinatum n. sp.', 5: 'Calyptosporium carinatum n. sp.', 6: 'Calyptosporium carinatum n. sp.', 7: 'Calyptosporium carinatum n. sp.', 8: 'Calyptosporium cyclacaenum n. sp.', 9: 'Calyptosporium cyclacaenum n. sp.', 10: 'Calyptosporium cyclacaenum n. sp.', 11: 'Calyptosporium cyclacaenum n. sp.', 12: 'Calyptosporium cyclacaenum n. sp.'},
  7: {1: 'Calyptosporium effalum n. sp.', 2: 'Calyptosporium effalum n. sp.', 3: 'Calyptosporium effalum n. sp.', 4: 'Calyptosporium effalum n. sp.', 5: 'Calyptosporium effalum n. sp.', 6: 'Calyptosporium effalum n. sp.', 7: 'Calyptosporium effalum n. sp.', 8: 'Calyptosporium effalum n. sp.'},
  8: {1: 'Calyptosporium maximum n. sp.', 2: 'Calyptosporium maximum n. sp.', 3: 'Calyptosporium maximum n. sp.', 4: 'Calyptosporium maximum n. sp.', 5: 'Calyptosporium maximum n. sp.', 6: 'Calyptosporium maximum n. sp.', 7: 'Calyptosporium maximum n. sp.', 8: 'Calyptosporium maximum n. sp.'},
  9: {1: 'Calyptosporium pustulatum n. sp.', 2: 'Calyptosporium pustulatum n. sp.', 3: 'Calyptosporium pustulatum n. sp.', 4: 'Calyptosporium spp.', 6: 'Calyptosporium pustulatum n. sp.'},
  11: {1: 'Calyptosporium lentiginosum n. sp.', 2: 'Calyptosporium lentiginosum n. sp.', 3: 'Calyptosporium lentiginosum n. sp.', 4: 'Hyalotrochus sp.', 5: 'Hyalotrochus sp.', 6: 'Hyalotrochus sp.', 7: 'Hyalotrochus radiatus n. sp.', 8: 'Hyalotrochus radiatus n. sp.'},
 },
 # 1991 Baldauf & Barron (P38 셋째 편) — 원문 그대로, 저자명은 앞선 편들처럼 뺀다.
 # 텍스트 레이어가 OCR 이라(`fiyxellae`·`Barren`·Plate 1 의 `7.` 이 `1.` 로) 캡션을
 # 렌더해 읽었다. Plate 3·4 는 SEM(겉모습·부분 확대)이다
 "1991_baldauf_barron_odp119_kerguelen_prydz": {
  1: {**{k: "Actinocyclus fryxellae n. sp." for k in (1, 2, 4)},
   **{k: "Thalassiosira sp. 1 sensu Barron 1980" for k in (3, 5, 6)},
   7: "Actinocyclus sp. cf. Actinocyclus tsugaruensis"},
  2: {1: "Thalassiosira gersondei n. sp.", 2: "Thalassiosira gersondei n. sp.",
   **{k: "Thalassiosira mahoodii n. sp." for k in (3, 4, 5)}},
  3: {**{k: "Thalassiosira gersondei n. sp." for k in (1, 3, 5, 6)},
   2: "Thalassiosira mahoodii n. sp.", 4: "Thalassiosira mahoodii n. sp."},
  4: {k: "Thalassiosira mahoodii n. sp." for k in range(1, 7)},
  5: {1: "Actinocyclus ingens var. ovalis",
   2: "Actinocyclus ingens",
   3: "Thalassiosira sp. cf. Thalassiosira mahoodii",
   4: "Thalassiosira gersondei n. sp.",
   5: "Actinocyclus sp. cf. A. ochotensis",
   6: "Rouxia californica",
   7: "Rouxia peragalli variety", 8: "Rouxia peragalli variety",
   9: "Nitzschia praecylindrus",
   10: "Nitzschia januaria"},
  6: {1: "Thalassiosira torokina", 4: "Thalassiosira torokina",
   2: "Thalassiosira miocenica",
   3: "Cosmiodiscus intersectus", 6: "Cosmiodiscus intersectus",
   5: "Thalassiosira nativa sensu Schrader, 1973",
   7: "Thalassiosira jacksonii",
   8: "Thalassiosira burckliana",
   9: "Thalassiosira inura"},
  7: {1: "Denticulopsis hustedtii",
   2: "Nitzschia denticuloides",
   3: "Denticulopsis lauta",
   4: "Denticulopsis dimorpha",
   5: "Nitzschia weaveri",
   6: "Nitzschia donahuensis",
   7: "Rhizosolenia hebetata f. hiemalis",
   8: "Crucidenticula nicobarica",
   9: "Denticulopsis praedimorpha",
   10: "Nitzschia cylindrica",
   11: "Nitzschia marina",
   12: "Nitzschia praeinterfrigidaria",
   13: "Nitzschia miocenica",
   14: "Nitzschia barronii",
   15: "Nitzschia praecurta"},
 },
 # DSDP 35 부록 III (Fenner 외 1976) — 텍스트 레이어(배치 보존)를 저자명 빼고 옮겼다.
 # 원문의 꼴 표시(Plate 9 의 oestrupii `type 1`·`type 2`, poroseriata `weakly`·
 # `strongly silicified`, Plate 14 의 `aberrant form`)는 이름에 안 넣었다(273 과 같다).
 # OCR 오식 `Thalssiosira`·`var.jousë`·`lla/lib` 를 고쳤다. Plate 11 의 14 는 원문이
 # `Amphora 1 (aff. biarcuata …)` — 15 의 `Amphora sp. 2` 와 맞춰 `sp. 1` 로 적었다
 "1976_fenner_dsdp35_plankton_southpacific": {
  1: {1: 'Nitzschia separanda', 2: 'Nitzschia separanda', 3: 'Nitzschia separanda', 4: 'Nitzschia separanda', 5: 'Nitzschia separanda', 6: 'Nitzschia separanda', 7: 'Nitzschia separanda', 8: 'Nitzschia separanda', 9: 'Nitzschia separanda', 10: 'Nitzschia separanda', 11: 'Nitzschia separanda', 12: 'Nitzschia separanda', 13: 'Nitzschia separanda', 14: 'Nitzschia separanda', 15: 'Nitzschia separanda', 16: 'Nitzschia separanda', 17: 'Nitzschia angulata', 18: 'Nitzschia angulata', 19: 'Nitzschia angulata', 20: 'Nitzschia angulata', 21: 'Nitzschia angulata', 22: 'Nitzschia angulata', 23: 'Nitzschia angulata', 24: 'Nitzschia angulata', 25: 'Nitzschia angulata', 26: 'Nitzschia angulata', 27: 'Nitzschia angulata', 28: 'Nitzschia angulata', 29: 'Nitzschia angulata', 30: 'Nitzschia angulata', 31: 'Nitzschia angulata', 32: 'Nitzschia angulata', 33: 'Nitzschia angulata', 34: 'Nitzschia angulata', 35: 'Nitzschia angulata', 36: 'Nitzschia angulata', 37: 'Nitzschia angulata', 38: 'Nitzschia angulata', 39: 'Nitzschia angulata'},
  2: {1: 'Nitzschia grunowii', 2: 'Nitzschia grunowii', 3: 'Nitzschia grunowii', 4: 'Nitzschia grunowii', 5: 'Nitzschia grunowii', 6: 'Nitzschia pseudonana', 7: 'Nitzschia pseudonana', 8: 'Nitzschia pseudonana', 9: 'Nitzschia pseudonana', 10: 'Nitzschia pseudonana', '11a': 'Nitzschia pseudonana', '11b': 'Nitzschia pseudonana', 12: 'Nitzschia peragallii', 13: 'Nitzschia peragallii', 14: 'Nitzschia peragallii', 15: 'Nitzschia obliquecostata', 16: 'Nitzschia obliquecostata', 17: 'Nitzschia obliquecostata', 18: 'Nitzschia obliquecostata', 19: 'Nitzschia kerguelensis', 20: 'Nitzschia kerguelensis', 21: 'Nitzschia kerguelensis', 22: 'Nitzschia kerguelensis', 23: 'Nitzschia kerguelensis', 24: 'Nitzschia kerguelensis', 25: 'Nitzschia kerguelensis', 26: 'Nitzschia kerguelensis', 27: 'Nitzschia kerguelensis', 28: 'Nitzschia kerguelensis', 29: 'Nitzschia kerguelensis', 30: 'Nitzschia kerguelensis'},
  3: {1: 'Nitzschia ritscheri', 2: 'Nitzschia ritscheri', 3: 'Nitzschia ritscheri', 4: 'Nitzschia ritscheri', 5: 'Nitzschia ritscheri', 6: 'Nitzschia ritscheri', 7: 'Nitzschia ritscheri', 8: 'Nitzschia ritscheri', 9: 'Nitzschia ritscheri', 10: 'Nitzschia ritscheri', 11: 'Nitzschia ritscheri', 12: 'Nitzschia ritscheri', 13: 'Nitzschia sicula var. rostrata', 14: 'Nitzschia sicula var. rostrata', 15: 'Nitzschia sicula var. bicuneata', 16: 'Nitzschia kolaczeckii', 17: 'Nitzschia fraudulenta', 18: 'Nitzschia pungens', 19: 'Nitzschia seriata', 20: 'Nitzschia seriata', 21: 'Nitzschia heimii', 22: 'Nitzschia heimii', 23: 'Nitzschia heimii', 24: 'Nitzschia lineola', 25: 'Nitzschia lineola', 26: 'Nitzschia lineola', 27: 'Nitzschia bicapitata', 28: 'Nitzschia bicapitata', 29: 'Nitzschia bicapitata'},
  4: {1: 'Nitzschia turgiduloides', 2: 'Nitzschia turgiduloides', 3: 'Nitzschia turgiduloides', 4: 'Nitzschia turgidula', 5: 'Nitzschia curta', 6: 'Nitzschia curta', 7: 'Nitzschia curta', 8: 'Nitzschia curta', 9: 'Nitzschia curta', 10: 'Nitzschia cylindrus', 11: 'Nitzschia cylindrus', 12: 'Nitzschia cylindrus', 13: 'Nitzschia cylindrus', 14: 'Nitzschia cylindrus', 15: 'Nitzschia cylindrus', 16: 'Nitzschia vanheurckii', 17: 'Asteromphalus hyalinus', 18: 'Asteromphalus hyalinus', 19: 'Asteromphalus hyalinus', 20: 'Asteromphalus parvulus', 21: 'Asteromphalus parvulus', 22: 'Asteromphalus heptactis', 23: 'Asteromphalus heptactis', 24: 'Asteromphalus hookeri'},
  5: {1: 'Actinocyclus ehrenbergii', 2: 'Actinocyclus ehrenbergii', 3: 'Actinocyclus ehrenbergii var. tenella', 4: 'Actinocyclus ehrenbergii var. tenella', 5: 'Charcotia actinochilus', 6: 'Lithodesmium undulatum', 7: 'Eucampia balaustium', 8: 'Eucampia balaustium', 9: 'Eucampia balaustium', 10: 'Actinocyclus ehrenbergii'},
  6: {1: 'Actinocyclus curvatulus', 2: 'Actinocyclus curvatulus', 3: 'Coscinodiscus curvatulus', 4: 'Coscinodiscus curvatulus', 5: 'Coscinodiscus curvatulus', 6: 'Coscinodiscus curvatulus', 7: 'Coscinodiscus curvatulus', 8: 'Coscinodiscus curvatulus', 9: 'Coscinodiscus curvatulus', 10: 'Coscinodiscus curvatulus', 11: 'Coscinodiscus bullatus', 12: 'Coscinodiscus bullatus', 13: 'Coscinodiscus bullatus', 14: 'Coscinodiscus bullatus'},
  7: {1: 'Coscinodiscus radiatus', 2: 'Coscinodiscus kützingi', 3: 'Coscinodiscus lineatus', 4: 'Coscinodiscus lentiginosus', 5: 'Coscinodiscus lentiginosus', 6: 'Coscinodiscus lentiginosus', 7: 'Coscinodiscus crenulatus', 8: 'Coscinodiscus tabularis var. egregius', 9: 'Coscinodiscus tabularis var. egregius', 10: 'Coscinodiscus tabularis', 11: 'Coscinodiscus tabularis', 12: 'Coscinodiscus tabularis', 13: 'Coscinodiscus tabularis', 14: 'Coscinodiscus stellaris var. symbolophorus'},
  8: {1: 'Thalassiosira sp. f', 2: 'Thalassiosira sp. f', 3: 'Thalassiosira sp. g', 4: 'Thalassiosira sp. g', 5: 'Thalassiosira gravida', 6: 'Thalassiosira sp. e', 7: 'Thalassiosira sp. e', 8: 'Thalassiosira sp. d', 9: 'Thalassiosira sp. d', 10: 'Thalassiosira sp. c', 11: 'Thalassiosira sp. c', 12: 'Thalassiosira sp. b', 13: 'Thalassiosira sp. b', 14: 'Thalassiosira sp. b', 15: 'Thalassiosira sp. a', 16: 'Thalassiosira sp. a', 17: 'Thalassiosira sp. a'},
  9: {1: 'Thalassiosira oestrupii', 2: 'Thalassiosira oestrupii', 3: 'Thalassiosira oestrupii', 4: 'Thalassiosira oestrupii', 5: 'Thalassiosira oestrupii', 6: 'Thalassiosira oestrupii', 7: 'Thalassiosira oestrupii', 8: 'Thalassiosira oestrupii', 9: 'Thalassiosira oestrupii', 10: 'Thalassiosira oestrupii', 11: 'Thalassiosira oestrupii', 12: 'Thalassiosira gracilis', 13: 'Thalassiosira gracilis', 14: 'Thalassiosira gracilis', 15: 'Thalassiosira gracilis', 16: 'Thalassiosira gracilis', 17: 'Thalassiosira gracilis', 18: 'Thalassiosira gracilis', 19: 'Thalassiosira gracilis', 20: 'Thalassiosira gracilis', 21: 'Thalassiosira delicatula', 22: 'Thalassiosira delicatula', 23: 'Thalassiosira delicatula', 24: 'Thalassiosira delicatula', 25: 'Thalassiosira delicatula', 26: 'Thalassiosira poroseriata', 27: 'Thalassiosira poroseriata', 28: 'Thalassiosira poroseriata', 29: 'Thalassiosira poroseriata', 30: 'Thalassiosira poroseriata', 31: 'Thalassiosira poroseriata', 32: 'Thalassiosira poroseriata', 33: 'Thalassiosira poroseriata'},
  10: {1: 'Thalassiosira eccentrica', 2: 'Thalassiosira eccentrica', 3: 'Thalassiosira eccentrica var. jousei', 4: 'Thalassiosira eccentrica', 5: 'Thalassiosira eccentrica', 6: 'Thalassiosira tumida', 7: 'Thalassiosira tumida'},
  11: {1: 'Thalassiosira symmetrica', 2: 'Thalassiosira symmetrica', 3: 'Thalassiosira symmetrica', 4: 'Thalassiosira decipiens', 5: 'Thalassiosira decipiens', 6: 'Thalassiosira decipiens', 7: 'Thalassiosira eccentrica var. jousei', 8: 'Thalassiosira lineata', 9: 'Thalassiosira lineata', 10: 'Thalassiosira lineata', 11: 'Dactyliosolen antarcticus', 12: 'Cocconeis costata var. antarctica', 13: 'Cocconeis aff. placentula', 14: 'Amphora sp. 1', 15: 'Amphora sp. 2', 16: 'Biddulphia longicruris', 17: 'Hemidiscus cuneiformis', 18: 'Biddulphia sp.'},
  12: {1: 'Roperia tesselata', 2: 'Roperia tesselata', 3: 'Roperia tesselata', 4: 'Roperia tesselata', 5: 'Roperia tesselata', 6: 'Roperia tesselata', 7: 'Roperia tesselata', 8: 'Roperia tesselata', 9: 'Roperia tesselata', 10: 'Roperia tesselata', 11: 'Roperia tesselata', 12: 'Roperia tesselata', 13: 'Roperia tesselata', 14: 'Roperia tesselata'},
  13: {1: 'Rhizosolenia alata', 2: 'Rhizosolenia alata f. inermis', 3: 'Rhizosolenia styliformis', 4: 'Rhizosolenia styliformis', 5: 'Rhizosolenia styliformis', 6: 'Rhizosolenia hebetata f. semispina', 7: 'Rhizosolenia hebetata f. semispina', 8: 'Rhizosolenia hebetata f. bidens', 9: 'Rhizosolenia styliformis', 10: 'Rhizosolenia hebetata f. hiemalis', 11: 'Rhizosolenia hebetata f. hiemalis', 12: 'Rhizosolenia hebetata f. hiemalis', 13: 'Rhizosolenia bergonii'},
  14: {1: 'Schimperiella antarctica', 2: 'Schimperiella antarctica', 3: 'Schimperiella antarctica', 4: 'Schimperiella antarctica', 5: 'Schimperiella antarctica', 6: 'Pleurosigma directum', 7: 'Navicula directa', 8: 'Tropidoneis antarctica', 9: 'Navicula trompii', 10: 'Thalassionema nitzschioides var. parva', 11: 'Thalassionema nitzschioides', 12: 'Pseudoeunotia doliolus', 13: 'Trachyneis aspera'},
 },
 # DSDP 35 부록 IV (Hajós 1976) — 저자명 빼고 옮겼다. Plate 25 의 3·4 는 원문이 `?Hercotheca`(OCR
 # `IHercotheca`) — 앞의 `?` 를 떼어 `Hercotheca inermis` 로 적었다. `magnifica`(OCR
 # `magnißca`)는 렌더해 읽었다. Plate 18 은 SOURCE 에서 뺐고, Plate 25 의
 # 15~19(archaeomonad·규질편모조류)는 캡션에 안 적는다 — ASSIGN 이 None 으로 버린다
 "1976_hajos_dsdp35_tasman_eocene": {
  1: {1: 'Melosira oamaruensis', 2: 'Melosira oamaruensis', 3: 'Melosira clavigera', 4: 'Melosira clavigera', 5: 'Melosira architecturalis', 6: 'Melosira architecturalis', 7: 'Pseudopodosira marginata n. sp.', 8: 'Pseudopodosira marginata n. sp.', 9: 'Pseudopodosira corolla n. comb.', 10: 'Pseudopodosira corolla n. comb.', 11: 'Stephanopyxis superba', 12: 'Stephanopyxis superba', 13: 'Stephanopyxis superba'},
  2: {1: 'Melosira oamaruensis', 2: 'Melosira oamaruensis', 3: 'Melosira clavigera', 4: 'Melosira clavigera', 5: 'Stephanopyxis marginata', 6: 'Stephanopyxis marginata', 7: 'Podosira sp.', 8: 'Podosira sp.'},
  3: {1: 'Stephanopyxis megapora', 2: 'Stephanopyxis megapora', 3: 'Stephanopyxis grunowii', 4: 'Stephanopyxis grunowii', 5: 'Stephanopyxis marginata', 6: 'Stephanopyxis marginata', 7: 'Stephanopyxis cf. ferox', 8: 'Stephanopyxis turris var. arctica', 9: 'Stephanopyxis turris var. arctica'},
  4: {1: 'Stephanopyxis grunowii', 2: 'Stephanopyxis grunowii', 3: 'Stephanopyxis eocaenicus n. sp.', 4: 'Stephanopyxis eocaenicus n. sp.', 5: 'Endictya robusta', 6: 'Endictya robusta', 7: 'Endictya robusta', 8: 'Coscinodiscus radiatus var. nodulifer', 9: 'Coscinodiscus radiatus var. nodulifer', 10: 'Coscinodiscus oculusiridis var. borealis', 11: 'Coscinodiscus oculusiridis var. borealis', 12: 'Coscinodiscus cf. radiatus', 13: 'Coscinodiscus cf. radiatus', 14: 'Coscinodiscus cf. radiatus'},
  5: {1: 'Stephanopyxis cf. antiqua', 2: 'Stephanopyxis cf. antiqua', 3: 'Coscinodiscus cf. radiatus', 4: 'Coscinodiscus cf. radiatus', 5: 'Coscinodiscus cf. radiatus', 6: 'Stephanopyxis cf. antiqua', 7: 'Stephanopyxis cf. antiqua', 8: 'Stephanopyxis cf. antiqua'},
  6: {1: 'Coscinodiscus symbolophorus var. oamaruensis', 2: 'Coscinodiscus symbolophorus var. oamaruensis', 3: 'Coscinodiscus radiatus var. nodulifer', 4: 'Coscinodiscus radiatus var. nodulifer', 5: 'Coscinodiscus bulliens', 6: 'Coscinodiscus bulliens'},
  7: {1: 'Coscinodiscus spiralis n. sp.', 2: 'Coscinodiscus spiralis n. sp.', 3: 'Coscinodiscus spiralis n. sp.', 4: 'Coscinodiscus denarius', 5: 'Coscinodiscus denarius'},
  8: {1: 'Arachnoidiscus schmidti n. sp.', 2: 'Arachnoidiscus schmidti n. sp.', 3: 'Auliscus gleseri n. sp.', 4: 'Auliscus gleseri n. sp.', 5: 'Auliscus gleseri n. sp.', 6: 'Corona magnifica', 7: 'Corona magnifica'},
  9: {1: 'Arachnoidiscus indicus', 2: 'Arachnoidiscus indicus', 3: 'Aulacodiscus rattrayii', 4: 'Actinocyclus octonarius var.?', 5: 'Chaetoceros sp.', 6: 'Actinoptychus splendens'},
  10: {1: 'Coscinodiscus symbolophorus var. oamaruensis', 2: 'Arachnoidiscus russicus', 3: 'Arachnoidiscus russicus', 4: 'Stictodiscus grovei', 5: 'Stictodiscus grovei', 6: 'Stictodiscus grovei', 7: 'Auliscus oamaruensis'},
  11: {1: 'Muelleriopsis limbata', 2: 'Muelleriopsis limbata', 3: 'Muelleriopsis limbata', 4: 'Muelleriopsis limbata', 5: 'Xanthiopyxis panduraeformis', 6: 'Xanthiopyxis cf. acrolopha'},
  12: {1: 'Rhizosolenia sp.', 2: 'Triceratium oamaruense', 3: 'Triceratium oamaruense', 4: 'Triceratium castellatum var.?', 5: 'Triceratium castellatum var.?', 6: 'Triceratium oamaruense var. sparsim-punctata', 7: 'Triceratium oamaruense var. sparsim-punctata', 8: 'Triceratium pulvinar', 9: 'Triceratium pulvinar'},
  13: {1: 'Triceratium crenulatum', 2: 'Triceratium crenulatum', 3: 'Triceratium pulvinar', 4: 'Triceratium pulvinar', 5: 'Biddulphia rigida', 6: 'Biddulphia rigida', 7: 'Triceratium morlandii', 8: 'Triceratium morlandii'},
  14: {1: 'Triceratium pulvinar', 2: 'Triceratium pulvinar', 3: 'Triceratium pulvinar', 4: 'Triceratium pulvinar', 5: 'Triceratium pulvinar', 6: 'Triceratium pulvinar', 7: 'Triceratium pulvinar', 8: 'Triceratium pulvinar', 9: 'Trinacria excavata', 10: 'Pseudorutilaria monile', 11: 'Pseudorutilaria monile', 12: 'Pseudorutilaria monile', 13: 'Cerataulina praebergoni n. sp.'},
  15: {1: 'Trinacria simulacrum', 2: 'Trinacria simulacrum', 3: 'Trinacria simulacrum', 4: 'Trinacria simulacrum', 5: 'Cerataulina praebergoni n. sp.', 6: 'Cerataulina praebergoni n. sp.', 7: 'Cerataulina praebergoni n. sp.', 8: 'Trinacria excavata', 9: 'Trinacria excavata', 10: 'Hemiaulus caracteristicus n. sp.', 11: 'Hemiaulus polymorphus var.?', 12: 'Hemiaulus polymorphus var.?'},
  16: {1: 'Pyrgupyxis gracilis var. saratoviana', 2: 'Pyrgupyxis gracilis var. saratoviana', 3: 'Pyrgupyxis gracilis var. saratoviana', 4: 'Pyrgupyxis gracilis var. saratoviana', 5: 'Pyrgupyxis gracilis var. saratoviana', 6: 'Pterotheca aculeifera', 7: 'Pterotheca aculeifera', 8: 'Pterotheca aculeifera', 9: 'Pyrgupyxis johnsoniana', 10: 'Pyrgupyxis johnsoniana', 11: 'Pyrgupyxis johnsoniana', 12: 'Pterotheca danica', 13: 'Pterotheca danica', 14: 'Pterotheca danica', 15: 'Pterotheca danica', 16: 'Pyrgupyxis johnsoniana'},
  17: {1: 'Liradiscus ovalis', 2: 'Liradiscus ovalis', 3: 'Poretzkia? sp.', 4: 'Xanthiopyxis acrolopha', 5: 'Acanthodiscus rugosus', 6: 'Acanthodiscus rugosus', 7: 'Stephanogonia cf. polyacantha', 8: 'Stephanogonia cf. polyacantha', 9: 'Xanthiopyxis panduraeformis', 10: 'Xanthiopyxis cf. acrolopha', 11: 'Xanthiopyxis oblonga', 12: 'Xanthiopyxis cf. acrolopha', 13: 'Goniothecium odontella'},
  19: {1: 'Endictya robusta', 2: 'Endictya robusta', 3: 'Stephanopyxis oligocaenica n. sp.', 4: 'Stephanopyxis oligocaenica n. sp.', 5: 'Stephanopyxis oamaruensis n. sp.', 6: 'Stephanopyxis oamaruensis n. sp.', 7: 'Stephanopyxis oamaruensis n. sp.', 8: 'Stephanopyxis oamaruensis n. sp.', 9: 'Stephanopyxis sp.', 10: 'Stephanopyxis sp.', 11: 'Stephanopyxis hyalomarginata n. sp.', 12: 'Stephanopyxis hyalomarginata n. sp.'},
  20: {1: 'Stephanopyxis longispinosa n. sp.', 2: 'Stephanopyxis longispinosa n. sp.', 3: 'Stephanopyxis longispinosa n. sp.', 4: 'Stephanopyxis inordinata n. sp.', 5: 'Stephanopyxis inordinata n. sp.', 6: 'Coscinodiscus tuberculatus', 7: 'Coscinodiscus tuberculatus', 8: 'Coscinodiscus tuberculatus', 9: 'Coscinodiscus marginatus', 10: 'Coscinodiscus marginatus', 11: 'Coscinodiscus symbolophorus', 12: 'Coscinodiscus symbolophorus', 13: 'Coscinodiscus cf. moelleri var. macroporus', 14: 'Coscinodiscus cf. moelleri var. macroporus', 15: 'Coscinodiscus symbolophorus var. oamaruensis'},
  21: {1: 'Stictodiscus nitidus', 2: 'Stictodiscus nitidus', 3: 'Liradiscus sp.', 4: 'Liradiscus sp.', 5: 'Xanthiopyxis cf. acrolopha', 6: 'Asterolampra schmidti n. sp.', 7: 'Triceratium arcticum', 8: 'Rhizosolenia interposita n. sp.', 9: 'Triceratium chenevieri', 10: 'Triceratium chenevieri', 11: 'Triceratium pulvinar', 12: 'Triceratium pulvinar'},
  22: {1: 'Cerataulus pacificus n. sp.', 2: 'Cerataulus pacificus n. sp.', 3: 'Cerataulus pacificus n. sp.', 4: 'Cerataulus pacificus n. sp.', 5: 'Cerataulus pacificus n. sp.', 6: 'Cerataulus pacificus n. sp.', 7: 'Biddulphia fimbriata', 8: 'Biddulphia fimbriata'},
  23: {1: 'Trinacria excavata', 2: 'Hemiaulus polymorphus', 3: 'Hemiaulus polymorphus', 4: 'Hemiaulus incisus n. sp.', 5: 'Hemiaulus incisus n. sp.', 6: 'Hemiaulus incisus n. sp.', 7: 'Hemiaulus incisus n. sp.', 8: 'Hemiaulus incisus n. sp.', 9: 'Hemiaulus incisus n. sp.'},
  24: {1: 'Pyrgupyxis johnsoniana var. intermedia', 2: 'Pyrgupyxis johnsoniana var. intermedia', 3: 'Pyrgupyxis eocena', 4: 'Pyrgupyxis eocena', 5: 'Pyrgupyxis eocena', 6: 'Pyrgupyxis johnsoniana', 7: 'Pyrgupyxis johnsoniana', 8: 'Pyrgupyxis eocena', 9: 'Pyrgupyxis eocena', 10: 'Pyrgupyxis johnsoniana', 11: 'Pyrgupyxis johnsoniana', 12: 'Pyrgupyxis johnsoniana'},
  25: {1: 'Goniothecium odontella', 2: 'Goniothecium odontella', 3: 'Hercotheca inermis', 4: 'Hercotheca inermis', 5: 'Kisseleviella carina', 6: 'Kisseleviella carina', 7: 'Kisseleviella carina', 8: 'Kisseleviella carina', 9: 'Kisseleviella carina', 10: 'Rouxia rouxioides n. comb.', 11: 'Rouxia rouxioides n. comb.', 12: 'Rouxia rouxioides n. comb.', 13: 'Rouxia rouxioides n. comb.', 14: 'Kisseleviella carina'},
 },
# 1975 Hajós (P38 아홉째 편 · DSDP 29 ch.26) — 텍스트 레이어를 저자명 빼고 옮겼다.
# OCR 깨짐은 렌더해 읽었다(`anissimowü`·`grand`·`womardti`·`Sceptroneispraecaducean`).
# 원문 `Rhisosolenia`(Plate 7)는 Plate 31 의 `Rhizosolenia` 로 맞췄다. 의문부 `?` 는
# 원문대로 이름 앞에 둔다 — 280 의 파서 고침으로 `unreadable` 이 되고 속 칸은 `?` 를 뗀다.
# Plate 21·23·32 는 도판 머리의 학명 하나가 그림 전부에 걸린다. Plate 27 의 1·2
# (Epithelion)는 규조가 아니라 뺐다. Plate 19 의 5("Unidentified lid of a permanent
# diatom-spore")는 `Genus et species indet.` 로 적었다
 "1975_hajos_dsdp29_cretaceous": {
  1: {1: 'Melosira patera', 2: 'Melosira patera', 3: 'Pseudopodosira westii', 4: 'Pseudopodosira westii', 5: 'Skeletonema punctatum', 6: 'Skeletonema punctatum', 7: 'Horodiscus rugosus n. sp.', 8: 'Horodiscus rugosus n. sp.', 9: 'Melosira vetustissima n. sp.', 10: 'Melosira vetustissima n. sp.', 11: 'Melosira vetustissima n. sp.', 12: 'Melosira vetustissima n. sp.', 13: 'Stephanopyxis turris var. intermedia', 14: 'Stephanopyxis turris var. intermedia', 15: 'Stephanopyxis turris var. intermedia', 16: 'Pyxidicula minuta', 17: 'Pyxidicula minuta', 18: 'Pyxidicula minuta'},
  2: {1: 'Skeletonema subantarctica n. sp.', 2: 'Stephanopyxis lavrenkoi', 3: 'Stephanopyxis lavrenkoi', 4: 'Stephanopyxis lavrenkoi', 5: 'Stephanopyxis discrepans', 6: 'Stephanopyxis discrepans', 7: 'Stephanopyxis simonseni n. sp.', 8: 'Stephanopyxis simonseni n. sp.', 9: 'Stephanopyxis hannai n. sp.', 10: 'Stephanopyxis hannai n. sp.', 11: 'Stephanopyxis superba', 12: 'Stephanopyxis superba'},
  3: {1: 'Coscinodiscus lineatus f. fossilis', 2: 'Coscinodiscus lineatus f. fossilis', 3: 'Coscinodiscus lineatus f. fossilis', 4: 'Coscinodiscus ildicoi n. sp.', 5: 'Coscinodiscus ildicoi n. sp.', 6: 'Coscinodiscus morenoensis', 7: 'Coscinodiscus morenoensis'},
  4: {1: 'Coscinodiscus circumspectus', 2: 'Coscinodiscus morenoensis', 3: 'Ethmodiscus sp.', 4: 'Ethmodiscus sp.', 5: 'Poretzkia circularis', 6: 'Poretzkia circularis', 7: 'Cladogramma simplex n. sp.', 8: 'Cladogramma simplex n. sp.', 9: 'Cladogramma jordanii', 10: 'Cladogramma jordanii', 11: 'Cladogramma jordanii', 12: 'Xanthiopyxis sp. 2', 13: 'Xanthiopyxis sp. 1', 14: 'Rattrayella antiqua n. sp.', 15: 'Rattrayella antiqua n. sp.', 16: 'Xanthiopyxis granti', 17: 'Xanthiopyxis granti'},
  5: {1: 'Chasea bicornis', 2: 'Chasea bicornis', 3: 'Chasea bicornis', 4: 'Chasea ornata n. sp.', 5: 'Chasea ornata n. sp.', 6: 'Biddulphia cretacea n. sp.', 7: 'Biddulphia cretacea n. sp.', 8: 'Biddulphia sparsepunctata n. sp.', 9: 'Biddulphia sparsepunctata n. sp.', 10: 'Hemiaulus danicus', 11: 'Hemiaulus danicus', 12: 'Pseudostictodiscus sp.', 13: 'Huttonia antiqua n. sp.', 14: 'Huttonia antiqua n. sp.', 15: 'Huttonia punctata n. sp.', 16: 'Huttonia punctata n. sp.', 17: 'Hemiaulus altus n. sp.', 18: 'Hemiaulus altus n. sp.', 19: 'Hemiaulus altus n. sp.', 20: 'Hemiaulus gleseri n. sp.', 21: 'Hemiaulus echinulatus', 22: 'Hemiaulus echinulatus', 23: 'Actinoptychus packi', 24: 'Actinoptychus packi'},
  6: {1: 'Hemiaulus polycystinorum var. brevicornis', 2: 'Hemiaulus polycystinorum var. brevicornis', 3: 'Hemiaulus polycystinorum var. brevicornis', 4: 'Hemiaulus polycystinorum', 5: 'Hemiaulus polycystinorum', 6: 'Hemiaulus polycystinorum', 7: 'Hemiaulus polycystinorum', 8: 'Hemiaulus curvatulus', 9: 'Hemiaulus polymorphus', 10: 'Hemiaulus kondai n. sp.', 11: 'Hemiaulus kondai n. sp.', 12: 'Hemiaulus prae-elegans', 13: 'Hemiaulus prae-elegans', 14: 'Hemiaulus prae-elegans'},
  7: {1: 'Rhizosolenia cretacea n. sp.', 2: 'Hemiaulus schmidti n. sp.', 3: 'Hemiaulus schmidti n. sp.', 4: 'Hemiaulus schmidti n. sp.', 5: 'Hemiaulus schmidti n. sp.', 6: 'Hemiaulus gleseri n. sp.', 7: 'Hemiaulus gleseri n. sp.', 8: 'Hemiaulus andrewsi n. sp.', 9: 'Triceratium kuepperi n. sp.', 10: 'Triceratium kuepperi n. sp.', 11: 'Triceratium kennetti n. sp.', 12: 'Triceratium kennetti n. sp.', 13: 'Triceratium kennetti n. sp.', 14: 'Triceratium kennetti n. sp.', 15: 'Triceratium kennetti n. sp.'},
  8: {1: 'Triceratium schulzii', 2: 'Triceratium schulzii', 3: 'Triceratium sectum', 4: 'Triceratium sectum', 5: 'Triceratium praetenue', 6: 'Triceratium praetenue', 7: 'Triceratium dignum', 8: 'Triceratium dignum', 9: 'Triceratium arietinum', 10: 'Triceratium arietinum', 11: 'Triceratium cristatum', 12: 'Triceratium cristatum', 13: 'Triceratium edgari n. sp.', 14: 'Triceratium edgari n. sp.', 15: 'Triceratium gratum', 16: 'Triceratium gratum'},
  9: {1: 'Triceratium occultum', 2: 'Triceratium occultum', 3: 'Triceratium nobile', 4: 'Triceratium idoneum', 5: 'Trinacria tristictia', 6: 'Trinacria tristictia', 7: 'Trinacria pileolus', 8: 'Trinacria pileolus', 9: 'Trinacria aries', 10: 'Trinacria aries', 11: 'Trinacria aries'},
  10: {1: 'Trinacria excavata', 2: 'Trinacria anissimowii', 3: 'Cerataulina cretacea n. sp.', 4: 'Cerataulina cretacea n. sp.', 5: 'Trinacria insipiens', 6: 'Trinacria insipiens', 7: 'Trinacria princeps', 8: 'Trinacria princeps', 9: 'Kentrodiscus armatus n. sp.', 10: 'Kentrodiscus aculeatus', 11: 'Goniothecium odontella', 12: 'Goniothecium odontella'},
  11: {1: 'Gladius pacificus n. sp.', 2: 'Gladius pacificus n. sp.', 3: 'Gladius pacificus f. minor n. f.', 4: 'Gladius pacificus f. minor n. f.', 5: 'Gladius speciosus', 6: 'Gladius speciosus', 7: 'Gladius jouseanus n. sp.', 8: 'Gladius jouseanus n. sp.', 9: 'Gladius jouseanus n. sp.', 10: 'Gladius jouseanus n. sp.', 11: 'Gladius jouseanus n. sp.', 12: 'Gladius jouseanus n. sp.', 13: 'Gladius maximus n. sp.', 14: 'Sceptroneis grunowii', 15: 'Sceptroneis grunowii', 16: 'Sceptroneis grunowii'},
  12: {1: 'Pseudopyxilla russica', 2: 'Pseudopyxilla russica', 3: 'Pseudopyxilla americana', 4: 'Pseudopyxilla jouseae n. sp.', 5: 'Pseudopyxilla jouseae n. sp.', 6: 'Pterotheca cf. aculeifera', 7: 'Pterotheca capreolus n. comb.', 8: 'Pterotheca crucifera', 9: 'Pterotheca crucifera', 10: 'Pterotheca aculeata n. sp.', 11: 'Pterotheca aculeata n. sp.', 12: 'Pterotheca (Micrampulla) parvula n. comb.', 13: 'Pterotheca (Micrampulla) parvula n. comb.', 14: 'Pterotheca (Micrampulla) parvula n. comb.', 15: 'Pterotheca (Micrampulla) parvula n. comb.', 16: 'Pterotheca cretacea n. sp.', 17: 'Pterotheca cretacea n. sp.', 18: 'Pterotheca cretacea n. sp.', 19: 'Kentrodiscus armatus n. sp.', 20: 'Kentrodiscus armatus n. sp.', 21: 'Pterotheca cretacea n. sp.', 22: 'Pterotheca crucifera'},
  13: {1: 'Acanthodiscus antarcticus n. sp.', 2: 'Acanthodiscus antarcticus n. sp.', 3: 'Acanthodiscus antarcticus n. sp.', 4: 'Acanthodiscus antarcticus n. sp.', 5: 'Acanthodiscus antarcticus n. sp.', 6: 'Acanthodiscus antarcticus n. sp.', 7: 'Acanthodiscus ornatus n. sp.', 8: 'Acanthodiscus convexus n. sp.', 9: 'Acanthodiscus ornatus n. sp.', 10: 'Acanthodiscus ornatus n. sp.', 11: 'Pyrgodiscus sinuatus n. sp.', 12: 'Longinata acuta n. sp.', 13: 'Sceptroneis praecaducea n. sp.', 14: 'Sceptroneis praecaducea n. sp.', 15: 'Incisoria punctata n. sp.', 16: 'Incisoria punctata n. sp.', 17: 'Sceptroneis sp.', 18: 'Sceptroneis sp.', 19: 'Eunotogramma fueloepi n. sp.', 20: 'Incisoria inordinata n. sp.', 21: 'Incisoria inordinata n. sp.', 22: 'Incisoria lanceolata n. sp.', 23: 'Anaulus incisus n. sp.', 24: 'Helminthopsis wornardti n. sp.', 25: 'Incisoria lanceolata n. sp.', 26: 'Anaulus subantarcticus n. sp.'},
  18: {1: 'Melosira vetustissima n. sp.', 2: 'Melosira vetustissima n. sp.', 3: 'Pyrgodiscus sinuatus n. sp.', 4: 'Pyrgodiscus sinuatus n. sp.', 5: 'Pyrgodiscus triangulatus n. sp.', 6: 'Pyrgodiscus triangulatus n. sp.'},
  19: {1: 'Pseudopodosira westii', 2: 'Pseudopodosira westii', 3: 'Pseudopodosira sp.', 4: 'Pseudopodosira westii', 5: 'Genus et species indet.', 6: 'Benetorus fantasmus'},
  20: {1: 'Skeletonema punctatum', 2: 'Skeletonema punctatum', 3: 'Skeletonema sp.', 4: 'Skeletonema alternans n. sp.', 5: 'Melosira sp.', 6: 'Cladogramma jordani'},
  21: {1: 'Stephanopyxis sp.', 2: 'Stephanopyxis sp.', 3: 'Stephanopyxis sp.', 4: 'Stephanopyxis sp.', 5: 'Stephanopyxis sp.', 6: 'Stephanopyxis sp.'},
  22: {1: 'Stephanopyxis weyprechtii n. comb.', 2: 'Stephanopyxis weyprechtii n. comb.', 3: 'Stephanopyxis sp.', 4: 'Stephanopyxis turris', 5: 'Stephanopyxis cf. weyprechtii', 6: 'Stephanopyxis megapora'},
  23: {1: 'Stephanopyxis turris', 2: 'Stephanopyxis turris', 3: 'Stephanopyxis turris', 4: 'Stephanopyxis turris', 5: 'Stephanopyxis turris', 6: 'Stephanopyxis turris'},
  24: {1: 'Coscinodiscus morenoensis', 2: 'Coscinodiscus morenoensis', 3: 'Coscinodiscus morenoensis', 4: 'Coscinodiscus sp.', 5: '?Coscinodiscus sp.', 6: 'Coscinodiscus sp.'},
  25: {1: 'Coscinodiscus morenoensis', 2: 'Coscinodiscus morenoensis', 3: 'Coscinodiscus morenoensis', 4: 'Coscinodiscus morenoensis', 5: 'Coscinodiscus morenoensis', 6: '?Coscinodiscus sp.'},
  26: {1: 'Pterotheca cretacea n. sp.', 2: 'Gladius pacificus n. sp.', 3: 'Gladius speciosus', 4: 'Xanthiopyxis granti', 5: 'Xanthiopyxis granti'},
  27: {3: 'Chasea bicornis', 4: 'Chasea ornata n. sp.', 5: 'Chasea bicornis', 6: 'Chasea bicornis', 7: 'Pterotheca crucifera', 8: '?Chasea bicornis', 9: 'Pseudopyxilla russica'},
  28: {1: 'Pterotheca cf. aculeifera', 2: 'Pterotheca aculeifera', 3: 'Pterotheca crucifera', 4: 'Acanthodiscus ornatus n. sp.', 5: 'Cladogramma simplex n. sp.', 6: 'Acanthodiscus convexus n. sp.'},
  29: {1: 'Actinoptychus packi', 2: 'Actinoptychus packi', 3: 'Actinoptychus packi', 4: 'Actinoptychus packi', 5: 'Hemiaulus sporalis', 6: 'Hemiaulus sporalis'},
  30: {1: 'Actinoptychus packi', 2: 'Actinoptychus packi', 3: 'Actinoptychus packi', 4: 'Actinoptychus packi', 5: 'Stephanopyxis turris', 6: 'Stephanopyxis sp.'},
  31: {1: 'Huttonia antiqua n. sp.', 2: 'Huttonia antiqua n. sp.', 3: 'Huttonia antiqua n. sp.', 4: 'Rhizosolenia cretacea n. sp.', 5: 'Rhizosolenia cretacea n. sp.', 6: 'Rhizosolenia cretacea n. sp.'},
  32: {1: 'Triceratium kennetti n. sp.', 2: 'Triceratium kennetti n. sp.', 3: 'Triceratium kennetti n. sp.', 4: 'Triceratium kennetti n. sp.', 5: 'Triceratium kennetti n. sp.', 6: 'Triceratium kennetti n. sp.'},
  33: {1: 'Triceratium kuepperi n. sp.', 2: 'Triceratium schulzii', 3: 'Trinacria sp.', 4: 'Trinacria sp.', 5: 'Trinacria aries', 6: 'Triceratium idoneum'},
  34: {1: 'Biddulphia cretacea n. sp.', 2: 'Biddulphia cretacea n. sp.', 3: 'Hemiaulus polycystinorum', 4: 'Hemiaulus cf. polymorphus', 5: '?Hemiaulus sp.', 6: '?Hemiaulus sp.', 7: '?Biddulphia vel Hemiaulus sp.'},
  35: {1: 'Hemiaulus sp.', 2: 'Hemiaulus polycystinorum', 3: 'Hemiaulus polycystinorum', 4: 'Hemiaulus polycystinorum', 5: 'Hemiaulus polycystinorum', 6: 'Hemiaulus polymorphus', 7: 'Xanthiopyxis granti'},
  36: {1: 'Sceptroneis praecaducea n. sp.', 2: 'Sceptroneis praecaducea n. sp.', 3: 'Sceptroneis praecaducea n. sp.', 4: 'Sceptroneis praecaducea n. sp.', 5: 'Incisoria lanceolata n. sp.', 6: 'Incisoria punctata n. sp.'},
  37: {1: 'Pterotheca (Micrampulla) parvula n. comb.', 2: 'Pterotheca (Micrampulla) parvula n. comb.', 3: 'Pterotheca (Micrampulla) parvula n. comb.', 4: 'Pterotheca (Micrampulla) parvula n. comb.'},
  38: {1: '?Coscinodiscus lineatus f. fossilis', 2: 'Genus et species indet.', 3: '?Coscinodiscus sp.', 4: 'Genus et species indet.', 5: 'Rattrayella antiqua n. sp.', 6: 'Genus et species indet.'},
 },
 # 1991 Fryxell (P38 · 119 ch.36) — 텍스트 레이어(스캔 OCR 이지만 깨끗하다)를 옮겼다.
 # 그림은 모두 SEM 이고 이름은 두 변종뿐이다. 2A·2B 는 한 개체의 전체와 확대라
 # 번호 2 하나에 이름을 두고 ASSIGN 에서 꼬리 a·b 로 가른다
 "1991_fryxell_odp119_eucampia": {
  1: {1: 'Eucampia antarctica var. antarctica', 2: 'Eucampia antarctica var. antarctica', 3: 'Eucampia antarctica var. antarctica', 4: 'Eucampia antarctica var. antarctica'},
  2: {1: 'Eucampia antarctica var. antarctica', 2: 'Eucampia antarctica var. antarctica', 3: 'Eucampia antarctica var. recta', 4: 'Eucampia antarctica var. recta'},
  3: {1: 'Eucampia antarctica var. antarctica', 2: 'Eucampia antarctica var. antarctica', 3: 'Eucampia antarctica var. antarctica', 4: 'Eucampia antarctica var. antarctica', 5: 'Eucampia antarctica var. antarctica'},
  4: {1: 'Eucampia antarctica var. antarctica', 2: 'Eucampia antarctica var. antarctica', 3: 'Eucampia antarctica var. antarctica', 4: 'Eucampia antarctica var. recta', 5: 'Eucampia antarctica var. recta'},
 },
# 1986 Akiba (P38 B 묶음 · DSDP 87 ch.6) — 텍스트 레이어(깨끗하다)를 저자명 빼고 옮겼다.
# OCR 깨짐 `manifβsta`·`Planktoniβlla`·`βccentrica`·`nordenskioeldn`·`reynoldsü` 와 붙은 낱말
# (`Thalassiosirapraenidulus` 등)을 고쳤다. 새 이름 꼬리 `n. sp.`·`n. comb.` 는 남긴다.
# 꼴 설명("Quaternary type"·"short form"·"resting spores"·"s.l.")은 이름에 안 넣는다.
# Plate 29 의 3 은 원문 캡션에 없다(인쇄 누락) — ASSIGN 에서 버린다
 "1986_akiba_dsdp87_north_pacific": {
  1: {1: 'Coscinodiscus marginatus', 2: 'Coscinodiscus marginatus', 3: 'Coscinodiscus marginatus', 4: 'Coscinodiscus marginatus', 5: 'Coscinodiscus cf. radiatus', 6: 'Coscinodiscus cf. radiatus'},
  2: {1: 'Coscinodiscus symbolophorus', 2: 'Coscinodiscus endoi', 3: 'Coscinodiscus tabularis', 4: 'Coscinodiscus tabularis', 5: 'Coscinodiscus crenulatus', 6: 'Coscinodiscus nodulifer', 7: 'Coscinodiscus nodulifer', 8: 'Coscinodiscus wailesii'},
  3: {1: 'Coscinodiscus sp. A', 2: 'Coscinodiscus sp. A', 3: 'Coscinodiscus sp. A', 4: 'Coscinodiscus sp. A', 5: 'Coscinodiscus sp. A', 6: 'Coscinodiscus nodulifer'},
  4: {1: 'Bacterosira fragilis', 2: 'Bacterosira fragilis', 3: 'Bacterosira fragilis', 4: 'Bacterosira fragilis', 5: 'Pseudopodosira elegans', 6: 'Pseudopodosira elegans', 7: 'Pseudopodosira elegans', 8: 'Cyclotella striata', 9: 'Cyclotella striata', 10: 'Cyclotella striata', 11: 'Melosira albicans', 12: 'Melosira albicans', 13: 'Stephanopyxis dimorpha'},
  5: {1: 'Thalassiosira urahoroensis n. sp.', 2: 'Thalassiosira urahoroensis n. sp.', 3: 'Thalassiosira urahoroensis n. sp.', 4: 'Thalassiosira urahoroensis n. sp.', 5: 'Thalassiosira urahoroensis n. sp.', 6: 'Thalassiosira urahoroensis n. sp.', 7: 'Thalassiosira praenidulus n. sp.', 8: 'Thalassiosira nordenskioeldii', 9: 'Thalassiosira hyalina'},
  6: {1: 'Thalassiosira praenidulus n. sp.', 2: 'Thalassiosira praenidulus n. sp.', 3: 'Thalassiosira praenidulus n. sp.', 4: 'Thalassiosira nidulus', 5: 'Thalassiosira nidulus', 6: 'Thalassiosira nidulus', 7: 'Thalassiosira nidulus', 8: 'Thalassiosira jouseae n. sp.', 9: 'Thalassiosira jouseae n. sp.', 10: 'Thalassiosira jouseae n. sp.'},
  7: {1: 'Thalassiosira sancettae n. sp.', 2: 'Thalassiosira sancettae n. sp.', 3: 'Thalassiosira sancettae n. sp.', 4: 'Thalassiosira temperei', 5: 'Thalassiosira yabei', 6: 'Thalassiosira yabei'},
  8: {1: 'Thalassiosira convexa', 2: 'Thalassiosira miocenica', 3: 'Thalassiosira miocenica', 4: 'Thalassiosira cf. miocenica', 5: 'Thalassiosira cf. praeconvexa', 6: 'Thalassiosira aff. zabelinae', 7: 'Thalassiosira aff. zabelinae', 8: 'Thalassiosira cf. fraga', 9: 'Thalassiosira aff. zabelinae', 10: 'Thalassiosira aff. zabelinae', 11: 'Thalassiosira zabelinae', 12: 'Thalassiosira fraga', 13: 'Thalassiosira fraga'},
  9: {1: 'Thalassiosira manifesta', 2: 'Thalassiosira manifesta', 3: 'Thalassiosira manifesta', 4: 'Thalassiosira undulosa', 5: 'Thalassiosira punctata', 6: 'Thalassiosira punctata'},
  10: {1: 'Thalassiosira gravida', 2: 'Thalassiosira gravida', 3: 'Thalassiosira gravida', 4: 'Thalassiosira gravida', 5: 'Thalassiosira trifulta', 6: 'Thalassiosira trifulta', 7: 'Thalassiosira trifulta'},
  11: {1: 'Thalassiosira cf. jacksonii', 2: 'Thalassiosira jacksonii', 3: 'Thalassiosira sp. E', 4: 'Thalassiosira sp. E', 5: 'Thalassiosira cf. jacksonii', 6: 'Thalassiosira sp. B', 7: 'Thalassiosira sp. C', 8: 'Thalassiosira sp. D', 9: 'Thalassiosira sp. B'},
  12: {1: 'Thalassiosira antiqua', 2: 'Thalassiosira sp. F', 3: 'Thalassiosira antiqua', 4: 'Thalassiosira antiqua', 5: 'Thalassiosira burckliana', 6: 'Thalassiosira singularis', 7: 'Thalassiosira singularis', 8: 'Thalassiosira singularis'},
  13: {1: 'Thalassiosira marujamica', 2: 'Thalassiosira marujamica', 3: 'Thalassiosira marujamica', 4: 'Thalassiosira marujamica', 5: 'Thalassiosira marujamica', 6: 'Thalassiosira marujamica', 7: 'Thalassiosira marujamica', 8: 'Thalassiosira umaoiensis n. sp.', 9: 'Thalassiosira umaoiensis n. sp.', 10: 'Thalassiosira umaoiensis n. sp.', 11: 'Thalassiosira umaoiensis n. sp.'},
  14: {1: 'Thalassiosira oestrupii', 2: 'Thalassiosira oestrupii', 3: 'Thalassiosira oestrupii', 4: 'Thalassiosira oestrupii', 5: 'Thalassiosira oestrupii', 6: 'Thalassiosira oestrupii', 7: 'Thalassiosira lineata', 8: 'Planktoniella sol', 9: 'Thalassiosira lineata', 10: 'Thalassiosira cf. eccentrica', 11: 'Thalassiosira cf. eccentrica', 12: 'Thalassiosira leptopus', 13: 'Thalassiosira eccentrica'},
  15: {1: 'Thalassiosira sp.', 2: 'Thalassiosira aff. eccentrica', 3: 'Thalassiosira aff. marujamica', 4: 'Thalassiosira aff. marujamica', 5: 'Thalassiosira cf. decipiens', 6: 'Thalassiosira cf. decipiens', 7: 'Thalassiosira ? sp.', 8: 'Asterolampra acutiloba'},
  16: {1: 'Hemidiscus ovalis', 2: 'Hemidiscus ovalis', 3: 'Hemidiscus cuneiformis', 4: 'Hemidiscus cuneiformis', 5: 'Actinocyclus ellipticus', 6: 'Actinocyclus ingens', 7: 'Roperia tesselata', 8: 'Actinocyclus sp. A', 9: 'Actinocyclus ingens', 10: 'Actinocyclus ellipticus f. lanceolata', 11: 'Actinocyclus ellipticus var. elongatus'},
  17: {1: 'Cosmiodiscus insignis', 2: 'Odontella aurita', 3: 'Odontella aurita', 4: 'Chaetoceros spp.', 5: 'Chaetoceros spp.', 6: 'Chaetoceros spp.', 7: 'Genus et species indet. sp. 2', 8: 'Rhizosolenia sp. A', 9: 'Rhizosolenia sp. A', 10: 'Rhizosolenia cf. hebetata f. hiemalis', 11: 'Rhizosolenia cf. hebetata f. hiemalis', 12: 'Lithodesmium reynoldsii', 13: 'Chaetoceros spp.', 14: 'Rhizosolenia sp.', 15: 'Rhizosolenia sp.', 16: 'Rhizosolenia sp.'},
  18: {1: 'Rhizosolenia praebarboi', 2: 'Rhizosolenia barboi', 3: 'Rhizosolenia curvirostris', 4: 'Rhizosolenia styliformis', 5: 'Rhizosolenia setigera', 6: 'Rhizosolenia alata', 7: 'Rhizosolenia miocenica', 8: 'Rhizosolenia cf. hebetata f. semispina', 9: 'Rhizosolenia hebetata f. hiemalis', 10: 'Rhizosolenia hebetata f. hiemalis', 11: 'Rhizosolenia sp. A'},
  19: {1: 'Ikebea tenuis n. comb.', 2: 'Ikebea tenuis n. comb.', 3: 'Ikebea tenuis n. comb.', 4: 'Ikebea tenuis n. comb.', 5: 'Ikebea tenuis n. comb.', 6: 'Rossiella praepaleacea', 7: 'Rossiella tatsunokuchiensis', 8: 'Rossiella tatsunokuchiensis', 9: 'Rossiella tatsunokuchiensis', 10: 'Rossiella cf. tatsunokuchiensis', 11: 'Rossiella cf. tatsunokuchiensis', 12: 'Rossiella cf. tatsunokuchiensis', 13: 'Kisseleviella ezoensis n. sp.', 14: 'Kisseleviella ezoensis n. sp.', 15: 'Kisseleviella ezoensis n. sp.', 16: 'Kisseleviella ezoensis n. sp.', 17: 'Kisseleviella carina', 18: 'Kisseleviella carina', 19: 'Cymatosira debyi', 20: 'Cymatosira debyi'},
  20: {1: 'Delphineis kippae', 2: 'Delphineis surirella', 3: 'Delphineis surirella', 4: 'Delphineis cf. angustata', 5: 'Delphineis cf. angustata', 6: 'Delphineis cf. angustata', 7: 'Delphineis cf. angustata', 8: 'Rhaphoneis cf. ischaboensis', 9: 'Rhaphoneis cf. ischaboensis', 10: 'Rhaphoneis cf. ischaboensis', 11: 'Rhaphoneis cf. ischaboensis', 12: 'Delphineis simonsenii n. comb.', 13: 'Delphineis simonsenii n. comb.', 14: 'Neodelphineis pelagica', 15: 'Neodelphineis pelagica', 16: 'Delphineis sheshukovae n. sp.', 17: 'Delphineis sheshukovae n. sp.', 18: 'Rhaphoneis cf. sachalinensis', 19: 'Rhaphoneis amphiceros'},
  21: {1: 'Thalassionema hirosakiensis', 2: 'Thalassionema hirosakiensis', 3: 'Thalassionema hirosakiensis', 4: 'Thalassiothrix robusta n. comb.', 5: 'Rouxia californica', 6: 'Rouxia californica', 7: 'Synedra miocenica', 8: 'Synedra jouseana f. linearis', 9: 'Synedra jouseana', 10: 'Rouxia cf. diploneides', 11: 'Thalassionema nitzschioides', 12: 'Thalassionema bacillaris', 13: 'Thalassionema schraderi', 14: 'Thalassionema schraderi', 15: 'Thalassionema schraderi', 16: 'Thalassionema schraderi', 17: 'Rouxia cf. peragalli', 18: 'Thalassiothrix longissima', 19: 'Thalassionema cf. nitzschioides'},
  22: {1: 'Pseudoeunotia doliolus', 2: 'Pseudoeunotia doliolus', 3: 'Nitzschia cf. fossilis', 4: 'Nitzschia reinholdii', 5: 'Nitzschia reinholdii', 6: 'Nitzschia fossilis', 7: 'Nitzschia fossilis', 8: 'Nitzschia fossilis', 9: 'Nitzschia cf. cylindrica', 10: 'Nitzschia sp.', 11: 'Nitzschia sp.', 12: 'Nitzschia marina'},
  23: {1: 'Nitzschia umaoiensis n. sp.', 2: 'Nitzschia umaoiensis n. sp.', 3: 'Nitzschia heteropolica', 4: 'Nitzschia jouseae', 5: 'Nitzschia jouseae', 6: 'Nitzschia pliocena', 7: 'Nitzschia pliocena', 8: 'Nitzschia pliocena', 9: 'Nitzschia pliocena', 10: 'Nitzschia miocenica', 11: 'Nitzschia jouseae', 12: 'Nitzschia cf. cylindrica', 13: 'Nitzschia cf. cylindrica', 14: 'Nitzschia miocenica'},
  24: {1: 'Nitzschia cf. seriata', 2: 'Nitzschia interruptestriata', 3: 'Nitzschia capuluspalae', 4: 'Nitzschia cf. sicula', 5: 'Nitzschia kolaczekii', 6: 'Nitzschia sp. 1 group', 7: 'Nitzschia sp. 1 group', 8: 'Nitzschia sp. 1 group', 9: 'Nitzschia sp. 1 group', 10: 'Nitzschia sp. 1 group', 11: 'Nitzschia sp. 1 group', 12: 'Nitzschia cf. challengeri', 13: 'Nitzschia cf. rolandii', 14: 'Nitzschia cf. extincta', 15: 'Nitzschia cf. extincta', 16: 'Nitzschia cf. extincta', 17: 'Genus et species indet. sp. 1', 18: 'Genus et species indet. sp. 1', 19: 'Nitzschia grunowii', 20: 'Nitzschia grunowii', 21: 'Nitzschia grunowii'},
  25: {1: 'Nitzschia rolandii', 2: 'Nitzschia rolandii', 3: 'Nitzschia rolandii', 4: 'Nitzschia rolandii', 5: 'Nitzschia rolandii', 6: 'Nitzschia rolandii', 7: 'Neodenticula kamtschatica', 8: 'Neodenticula kamtschatica', 9: 'Neodenticula kamtschatica', 10: 'Neodenticula kamtschatica', 11: 'Neodenticula kamtschatica', 12: 'Neodenticula kamtschatica', 13: 'Neodenticula kamtschatica', 14: 'Neodenticula kamtschatica', 15: 'Neodenticula kamtschatica', 16: 'Neodenticula kamtschatica', 17: 'Neodenticula kamtschatica', 18: 'Neodenticula kamtschatica', 19: 'Neodenticula kamtschatica', 20: 'Neodenticula kamtschatica', 21: 'Neodenticula kamtschatica', 22: 'Neodenticula kamtschatica', 23: 'Neodenticula kamtschatica', 24: 'Neodenticula kamtschatica', 25: 'Neodenticula kamtschatica', 26: 'Neodenticula kamtschatica', 27: 'Neodenticula kamtschatica', 28: 'Neodenticula seminae', 29: 'Neodenticula seminae', 30: 'Neodenticula seminae', 31: 'Neodenticula seminae', 32: 'Neodenticula seminae'},
  26: {1: 'Crucidenticula nicobarica', 2: 'Crucidenticula nicobarica', 3: 'Crucidenticula nicobarica', 4: 'Crucidenticula nicobarica', 5: 'Crucidenticula cf. kanayae', 6: 'Crucidenticula cf. kanayae', 7: 'Crucidenticula paranicobarica', 8: 'Denticulopsis praedimorpha', 9: 'Denticulopsis dimorpha', 10: 'Denticulopsis praelauta n. sp.', 11: 'Denticulopsis praelauta n. sp.', 12: 'Denticulopsis praelauta n. sp.', 13: 'Denticulopsis praelauta n. sp.', 14: 'Denticulopsis praelauta n. sp.', 15: 'Denticulopsis lauta', 16: 'Denticulopsis lauta', 17: 'Denticulopsis lauta', 18: 'Denticulopsis lauta', 19: 'Denticulopsis lauta', 20: 'Denticulopsis hyalina', 21: 'Denticulopsis hyalina', 22: 'Denticulopsis hyalina', 23: 'Denticulopsis hyalina', 24: 'Denticulopsis hyalina', 25: 'Denticulopsis hyalina', 26: 'Denticulopsis miocenica', 27: 'Denticulopsis miocenica'},
  27: {1: 'Denticulopsis dimorpha', 2: 'Denticulopsis dimorpha', 3: 'Denticulopsis dimorpha', 4: 'Denticulopsis dimorpha', 5: 'Denticulopsis dimorpha', 6: 'Denticulopsis dimorpha', 7: 'Denticulopsis dimorpha', 8: 'Denticulopsis dimorpha', 9: 'Denticulopsis dimorpha', 10: 'Denticulopsis dimorpha', 11: 'Denticulopsis dimorpha', 12: 'Denticulopsis dimorpha', 13: 'Denticulopsis dimorpha', 14: 'Denticulopsis praedimorpha', 15: 'Denticulopsis praedimorpha', 16: 'Denticulopsis praedimorpha', 17: 'Denticulopsis praedimorpha', 18: 'Denticulopsis praedimorpha', 19: 'Denticulopsis praedimorpha', 20: 'Denticulopsis praedimorpha', 21: 'Denticulopsis praedimorpha', 22: 'Denticulopsis praedimorpha', 23: 'Denticulopsis praedimorpha', 24: 'Denticulopsis praedimorpha', 25: 'Denticulopsis praedimorpha', 26: 'Denticulopsis praedimorpha'},
  28: {1: 'Denticulopsis katayamae', 2: 'Denticulopsis katayamae', 3: 'Denticulopsis katayamae', 4: 'Denticulopsis katayamae', 5: 'Denticulopsis hustedtii', 6: 'Denticulopsis hustedtii', 7: 'Denticulopsis hustedtii', 8: 'Denticulopsis hustedtii', 9: 'Denticulopsis hustedtii', 10: 'Denticulopsis hustedtii', 11: 'Denticulopsis hustedtii', 12: 'Denticulopsis hustedtii', 13: 'Denticulopsis hustedtii', 14: 'Denticulopsis hustedtii', 15: 'Denticulopsis hustedtii', 16: 'Denticulopsis hustedtii', 17: 'Denticulopsis hustedtii', 18: 'Denticulopsis hustedtii'},
  29: {1: 'Actinoptychus vulgaris', 2: 'Actinoptychus senarius', 4: 'Paralia sulcata', 5: 'Paralia sulcata', 6: 'Aulacosira granulata', 7: 'Aulacosira granulata', 8: 'Aulacosira granulata', 9: 'Aulacosira granulata', 10: 'Grammatophora angulosa', 11: 'Grammatophora arcuata', 12: 'Grammatophora hamulifera', 13: 'Triceratium alternans', 14: 'Triceratium alternans', 15: 'Hyalodiscus obsoletus', 16: 'Grammatophora cf. oceanica', 17: 'Grammatophora cf. oceanica'},
  30: {1: 'Cocconeis costata', 2: 'Cocconeis cf. scutellum', 3: 'Cocconeis scutellum', 4: 'Cocconeis sp.', 5: 'Diploneis cf. bombus', 6: 'Cocconeis antiqua', 7: 'Amphora costata', 8: 'Diploneis smithii', 9: 'Achnanthes groenlandica', 10: 'Achnanthes groenlandica', 11: 'Cocconeis scutellum', 12: 'Plagiogramma staurophorum', 13: 'Diploneis bombus'},
 },
 # 1973 Koizumi (P38 B 묶음 · DSDP 19 ch.30) — 텍스트 레이어를 저자명 빼고 옮겼다.
 # `forma` 는 `f.` 로 줄였다(파서가 읽는 꼴). 인쇄 철자 `leasareolatus`·`nordenskiöldi`·
 # `Jouseana`(→ 소문자)는 렌더해 확인하고 그대로 두었다
 "1973_koizumi_dsdp19_north_pacific": {
  1: {**{k: "Actinocyclus curvatulus" for k in range(1, 7)},
      **{k: "Actinocyclus divisus" for k in range(7, 13)},
      13: "Actinocyclus ingens", 14: "Actinocyclus ingens"},
  2: {1: "Actinocyclus ingens", 2: "Actinocyclus ingens",
      **{k: "Actinocyclus ochotensis" for k in range(3, 8)},
      8: "Actinocyclus oculatus", 9: "Actinocyclus oculatus",
      10: "Coscinodiscus endoi",
      11: "Coscinodiscus excentricus", 12: "Coscinodiscus excentricus",
      **{k: "Coscinodiscus excentricus var. fasciculata" for k in range(13, 17)}},
  3: {**{k: "Coscinodiscus excentricus var. jousei" for k in range(1, 7)},
      **{k: "Coscinodiscus excentricus var. leasareolatus" for k in range(7, 12)},
      **{k: "Coscinodiscus marginatus f. fossilis" for k in range(12, 15)}},
  4: {**{k: "Coscinodiscus pustulatus" for k in range(1, 5)},
      5: "Coscinodiscus stellaris var. symbolophora", 6: "Coscinodiscus stellaris var. symbolophora",
      **{k: "Cosmiodiscus insignis" for k in range(7, 12)},
      12: "Cosmiodiscus intersectus", 13: "Cosmiodiscus intersectus",
      14: "Pseudopodosira elegans",
      **{k: "Porosira glacialis" for k in range(15, 19)}},
  5: {**{k: "Denticula seminae" for k in range(1, 14)},
      **{k: "Denticula kamtschatica" for k in range(14, 18)},
      **{k: "Denticula hustedtii" for k in range(18, 24)},
      **{k: "Denticula lauta" for k in range(24, 29)},
      **{k: "Rhizosolenia curvirostris" for k in range(29, 32)},
      **{k: "Rhizosolenia curvirostris var. inermis" for k in range(32, 35)},
      35: "Rhizosolenia hebetata f. hiemalis",
      36: "Rhizosolenia sp. a", 37: "Rhizosolenia sp. c", 38: "Rhizosolenia sp. c",
      39: "Rhizosolenia sp. e", 40: "Rhizosolenia sp. 2", 41: "Rhizosolenia sp. 2"},
  6: {**{k: "Stephanopyxis horridus" for k in range(1, 5)},
      **{k: "Stephanopyxis inermis" for k in range(5, 11)},
      11: "Stephanopyxis schenckii", 12: "Stephanopyxis schenckii",
      **{k: "Stephanopyxis turris" for k in range(13, 17)},
      17: "Synedra jouseana"},
  7: {1: "Fragilariopsis cylindrus", 2: "Fragilariopsis cylindrus",
      3: "Kisseleviella carina", 4: "Kisseleviella carina",
      5: "Mediaria splendida", 6: "Mediaria splendida",
      7: "Goniothecium tenue", 8: "Goniothecium tenue", 9: "Goniothecium tenue",
      10: "Rouxia peragalli", 11: "Rouxia peragalli f. californica",
      12: "Thalassiosira antiqua",
      13: "Thalassiosira convexa", 14: "Thalassiosira convexa", 15: "Thalassiosira convexa",
      **{k: "Thalassiosira decipiens" for k in range(16, 19)},
      19: "Thalassiosira gravida", 20: "Thalassiosira gravida", 21: "Thalassiosira gravida",
      **{k: "Thalassiosira gravida f. fossilis" for k in range(22, 25)},
      25: "Thalassiosira nidulus", 26: "Thalassiosira nidulus",
      27: "Thalassiosira oestrupi",
      28: "Thalassiosira lineata", 29: "Thalassiosira lineata"},
  8: {1: "Thalassiosira hyalina", 2: "Thalassiosira hyalina",
      3: "Thalassiosira kryophila", 4: "Thalassiosira nordenskiöldi",
      5: "Thalassiosira undulosa", 6: "Thalassiosira undulosa",
      7: "Thalassiosira punctata", 8: "Thalassiosira punctata", 9: "Thalassiosira punctata",
      **{k: "Thalassiosira zabelinae" for k in range(10, 13)},
      **{k: "Thalassiosira usatschevii" for k in range(13, 16)},
      16: "Thalassiothrix longissima"},
 },
# P38 B 묶음. DSDP 18 ch.17 (Schrader 1973 · 북동태평양 Site 173·178·181·182) —
# 머리줄만 옮긴다. `nov. spec.` 는 `n. sp.`, `nov. forma` 는 `n. f.`, `forma` 는 `f.`,
# `spec. N`·`species N` 은 `sp. N`, `Gen. et spec. indet.` 은 `Gen. et sp. indet.` 로 썼다.
# `(type)`·`(lower valve)`·`(spore)`·`(bristle)`·`(aberrant)` 같은 덧말은 옮기지 않는다.
# 인쇄 철자는 그대로 — `praealate`(Pl.10 fig13) · `Actiniptychus`(Pl.22 fig11) ·
# `suneiformis`(Pl.24 fig14) · `tesselata` 를 렌더해 확인했다. OCR 이 깬 것
# (`turns`→turris · `califomica`→californica · `ported`→porteri · `Stella`→stella ·
# `iaponicum`→japonicum · `Mehsira`→Melosira · `antiquum~`)은 렌더대로 고쳤다
 "1973_schrader_dsdp18_northeast_pacific": {
  1: {**{k: "Denticula seminae" for k in range(1, 12)},
      **{k: "Denticula hyalina n. sp." for k in range(12, 23)},
      23: "Denticula punctata f. hustedtii n. f.",
      24: "Denticula punctata f. hustedtii n. f.",
      **{k: "Denticula punctata n. sp." for k in range(25, 31)},
      **{k: "Denticula nicobarica" for k in range(31, 36)},
      36: "Denticula seminae",
      **{k: "Denticula dimorpha n. sp." for k in range(37, 47)},
      47: "Denticula seminae"},
  2: {**{k: "Denticula kamtschatica" for k in range(1, 14)},
      **{k: "Denticula lauta" for k in range(14, 26)},
      **{k: "Denticula miocenica n. sp." for k in range(26, 29)},
      **{k: "Denticula hustedtii" for k in range(29, 35)},
      35: "Denticula lauta",
      **{k: "Denticula hustedtii" for k in range(36, 48)}},
  3: {**{k: "Coscinodiscus praepaleaceus n. sp." for k in range(1, 10)},
      **{k: "Coscinodiscus paleaceus" for k in range(10, 13)},
      13: "Mediaria splendida f. tenera",
      14: "Mediaria splendida",
      15: "Mediaria splendida",
      16: "Denticula punctata n. sp.",
      17: "Denticula punctata n. sp.",
      **{k: "Rouxia californica" for k in range(18, 21)},
      21: "Rouxia yabei",
      22: "Rouxia cf. californica",
      23: "Rouxia yabei",
      24: "Rouxia diploneides n. sp.",
      25: "Rouxia diploneides n. sp.",
      26: "Rouxia californica",
      **{k: "Rouxia naviculoides n. sp." for k in range(27, 33)}},
  4: {**{k: "Pseudoeunotia doliolus" for k in range(1, 9)},
      **{k: "Nitzschia fossilis" for k in range(9, 12)},
      **{k: "Nitzschia reinholdii" for k in range(12, 17)},
      **{k: "Nitzschia marina" for k in range(17, 20)},
      20: "Nitzschia jouseae",
      21: "Nitzschia jouseae",
      22: "Nitzschia jouseae?",
      23: "Nitzschia jouseae?",
      24: "Nitzschia fossilis",
      25: "Nitzschia fossilis"},
  5: {**{k: "Nitzschia reinholdii" for k in range(1, 10)},
      **{k: "Nitzschia challengeri n. sp." for k in range(10, 13)},
      13: "Nitzschia challengeri?",
      14: "Nitzschia challengeri n. sp.",
      15: "Nitzschia californica n. sp.",
      **{k: "Nitzschia sp. 2" for k in range(16, 19)},
      19: "Nitzschia praefossilis n. sp.",
      20: "Nitzschia praereinholdii n. sp.",
      21: "Nitzschia praefossilis n. sp.",
      22: "Nitzschia praefossilis n. sp.",
      **{k: "Nitzschia praereinholdii n. sp." for k in range(23, 27)},
      27: "Nitzschia cylindrica",
      28: "Nitzschia cylindrica?",
      29: "Nitzschia cylindrica?",
      30: "Denticula seminae f. fossilis",
      31: "Nitzschia rolandii n. sp.",
      32: "Nitzschia cylindrica",
      33: "Nitzschia cylindrica",
      34: "Nitzschia challengeri n. sp.",
      35: "Nitzschia porteri",
      36: "Nitzschia porteri",
      37: "Denticula seminae f. fossilis",
      38: "Denticula seminae f. fossilis",
      **{k: "Nitzschia porteri?" for k in range(39, 42)},
      42: "Nitzschia rolandii n. sp.",
      43: "Nitzschia porteri",
      44: "Nitzschia porteri"},
  6: {**{k: "Coscinodiscus yabei" for k in range(1, 7)},
      **{k: "Gen. et sp. indet." for k in range(7, 10)},
      10: "Coscinodiscus temperei f. aspinosa",
      11: "Coscinodiscus miocenicus n. sp.",
      12: "Coscinodiscus miocenicus n. sp.",
      13: "Coscinodiscus flexuosus",
      14: "Coscinodiscus temperei f. aspinosa",
      15: "Coscinodiscus yabei?",
      16: "Coscinodiscus praeyabei n. sp.",
      17: "Coscinodiscus temperei f. aspinosa",
      18: "Coscinodiscus temperei",
      19: "Coscinodiscus temperei",
      **{k: "Gen. et sp. indet." for k in range(20, 23)},
      23: "Coscinodiscus plicatus",
      24: "Coscinodiscus lacustris?"},
  7: {**{k: "Coscinodiscus temperei" for k in range(1, 6)},
      6: "Coscinodiscus flexuosus?",
      7: "Coscinodiscus flexuosus?",
      8: "Coscinodiscus temperei",
      9: "Coscinodiscus temperei",
      **{k: "Coscinodiscus flexuosus" for k in range(10, 14)},
      14: "Coscinodiscus endoi",
      15: "Coscinodiscus flexuosus",
      16: "Coscinodiscus flexuosus",
      **{k: "Coscinodiscus praeyabei n. sp." for k in range(17, 21)},
      21: "Coscinodiscus endoi",
      22: "Coscinodiscus praeyabei n. sp.",
      23: "Coscinodiscus praeyabei n. sp."},
  8: {**{k: "Coscinodiscus lewisianus" for k in range(1, 7)},
      **{k: "Actinocyclus ellipticus" for k in range(7, 10)},
      10: "Coscinodiscus lewisianus",
      11: "Actinocyclus ellipticus?",
      **{k: "Actinocyclus ellipticus" for k in range(12, 15)},
      15: "Coscinodiscus lewisianus",
      16: "Actinocyclus ellipticus",
      17: "Actinocyclus ellipticus"},
  9: {**{k: "Rhizosolenia bergonii" for k in range(1, 6)},
      6: "Rhizosolenia praebergonii n. sp.",
      7: "Rhizosolenia cf. bergonii",
      8: "Rhizosolenia cf. bergonii",
      9: "Rhizosolenia styliformis?",
      10: "Rhizosolenia bergonii",
      11: "Rhizosolenia hebetata f. hiemalis",
      12: "Rhizosolenia cf. bergonii",
      **{k: "Rhizosolenia hebetata f. hiemalis" for k in range(13, 18)},
      18: "Rhizosolenia sp. 1",
      **{k: "Rhizosolenia hebetata f. hiemalis" for k in range(19, 22)},
      22: "Rhizosolenia bergonii",
      23: "Rhizosolenia bergonii",
      24: "Rhizosolenia hebetata f. hiemalis",
      25: "Rhizosolenia hebetata f. hiemalis"},
  10: {1: "Rhizosolenia styliformis",
      **{k: "Rhizosolenia miocenica n. sp." for k in range(2, 7)},
      7: "Rhizosolenia praebergonii",
      8: "Rhizosolenia sp. 4",
      **{k: "Rhizosolenia miocenica n. sp." for k in range(9, 12)},
      12: "Rhizosolenia alata",
      13: "Rhizosolenia praealate n. sp.",
      **{k: "Rhizosolenia cf. alata" for k in range(14, 18)},
      **{k: "Rhizosolenia styliformis" for k in range(18, 22)},
      22: "Pseudopyxilla americana",
      23: "Rhizosolenia cf. alata",
      24: "Rhizosolenia bergonii",
      25: "Rhizosolenia sp. 2",
      26: "Rhizosolenia sp. 3",
      27: "Rhizosolenia sp. 3",
      28: "Chaetoceros sp.",
      29: "Rhizosolenia bergonii"},
  11: {**{k: "Thalassiosira nidulus" for k in range(1, 8)},
      8: "Thalassiosira decipiens",
      9: "Thalassiosira decipiens",
      **{k: "Thalassiosira praeconvexa" for k in range(10, 16)},
      **{k: "Thalassiosira oestrupii" for k in range(16, 23)},
      23: "Thalassiosira nativa",
      24: "Thalassiosira nativa",
      25: "Thalassiosira antiqua",
      **{k: "Thalassiosira oestrupii" for k in range(26, 34)},
      34: "Thalassiosira decipiens?",
      35: "Thalassiosira decipiens?",
      36: "Thalassiosira oestrupii",
      37: "Thalassiosira convexa",
      38: "Thalassiosira convexa",
      **{k: "Thalassiosira oestrupii" for k in range(39, 42)},
      42: "?Thalassiosira cf. oestrupii",
      **{k: "Thalassiosira oestrupii" for k in range(43, 46)}},
  12: {**{k: "Gen. et sp. indet." for k in range(1, 7)},
      7: "Lithodesmium minusculum?",
      8: "Triceratium cinnamomeum",
      9: "Triceratium condecorum?",
      10: "Rhabdonema japonicum",
      11: "Lithodesmium californicum",
      12: "Triceratium sp. 1",
      13: "Trochosira concava?",
      14: "Trochosira concava?",
      15: "Lithodesmium minusculum",
      16: "Triceratium sp. 1",
      17: "Lithodesmium minusculum",
      18: "Trochosira spinosa",
      19: "Trochosira spinosa",
      20: "Lithodesmium californicum",
      **{k: "Macrora stella" for k in range(21, 25)}},
  13: {**{k: "Biddulphia aurita" for k in range(1, 4)},
      **{k: "Hemiaulus cf. polymorphus" for k in range(4, 8)},
      **{k: "Hemiaulus sp. 1" for k in range(8, 11)},
      11: "Hemiaulus sp. 2",
      12: "Hemiaulus sp. 3",
      13: "?Hemiaulus sp. 4",
      14: "?Hemiaulus sp. 4",
      15: "Biddulphia calamus",
      16: "Bruniopsis mirabilis",
      17: "Cladogramma dubium",
      18: "Cladogramma dubium",
      19: "Stephanodiscus astreae var. minutula",
      20: "Stephanodiscus astreae var. minutula",
      21: "Cladogramma dubium"},
  14: {1: "Thalassiosira zabelinae",
      2: "Thalassiosira zabelinae",
      **{k: "Thalassiosira gravida" for k in range(3, 9)},
      **{k: "Thalassiosira nordenskioeldii" for k in range(9, 13)},
      13: "Thalassiosira pacifica?",
      14: "Thalassiosira pacifica?",
      15: "Thalassiosira sp. 1",
      16: "Thalassiosira sp. 1",
      17: "Thalassiosira sp. 2",
      18: "Thalassiosira sp. 2",
      19: "Thalassiosira sp. 3",
      20: "Thalassiosira sp. 3",
      21: "Thalassiosira sp. 4"},
  15: {**{k: "Stephanopyxis turris" for k in range(1, 8)},
      8: "Stephanopyxis kulmii n. sp.",
      **{k: "Stephanopyxis dimorpha n. sp." for k in range(9, 12)},
      12: "Stephanopyxis kulmii n. sp.",
      **{k: "Stephanopyxis californica n. sp." for k in range(13, 19)},
      19: "Stephanopyxis dimorpha n. sp.",
      20: "Stephanopyxis dimorpha n. sp."},
  16: {**{k: "Stephanopyxis dimorpha n. sp." for k in range(1, 4)},
      4: "Stephanopyxis kulmii n. sp.",
      5: "Thalassiosira cf. excentrica",
      6: "Thalassiosira cf. excentrica",
      7: "Bacterosira fragilis",
      **{k: "Stephanopyxis dimorpha n. sp." for k in range(8, 12)},
      12: "Thalassiosira decipiens?",
      13: "Stephanopyxis californica n. sp.",
      14: "Thalassiosira oestrupii"},
  17: {**{k: "Dicladia pylea" for k in range(1, 4)},
      4: "Chaetoceros subsecundus",
      **{k: "Chaetoceros sp." for k in range(5, 8)},
      8: "Chaetoceros subsecundus",
      **{k: "Chaetoceros sp." for k in range(9, 12)},
      12: "Chaetoceros debilis",
      13: "Chaetoceros debilis",
      14: "Chaetoceros sp.",
      15: "Chaetoceros cinctus",
      16: "Thalassiosira sp. 5",
      17: "Thalassiosira sp. 5",
      18: "Thalassiosira oestrupii",
      19: "Thalassiosira oestrupii",
      20: "Thalassiosira punctata",
      **{k: "Thalassiosira sp. 6" for k in range(21, 24)},
      24: "Thalassiosira oestrupii",
      25: "Thalassiosira oestrupii"},
  18: {**{k: "Actinocyclus ingens" for k in range(1, 5)},
      5: "Actinocyclus oculatus",
      6: "Actinocyclus oculatus",
      7: "Actinocyclus ingens",
      8: "Actinocyclus ochotensis",
      **{k: "Actinocyclus oculatus" for k in range(9, 15)},
      15: "Actinocyclus ochotensis?",
      16: "Actinocyclus oculatus",
      17: "Actinocyclus ochotensis",
      18: "Actinocyclus oculatus"},
  19: {1: "Actinocyclus ehrenbergii",
      2: "Actinocyclus curvatulus",
      3: "Roperia tesselata",
      4: "Roperia tesselata",
      5: "Actinocyclus oculatus",
      6: "Actinocyclus ochotensis",
      7: "Actinocyclus cubitus",
      8: "Roperia tesselata",
      9: "Roperia tesselata"},
  20: {1: "Coscinodiscus endoi",
      2: "Coscinodiscus endoi",
      3: "Coscinodiscus tabularis var. egregius",
      4: "Coscinodiscus tabularis var. egregius",
      5: "Coscinodiscus antiquum",
      6: "Craspedodiscus coscinodiscus",
      7: "Coscinodiscus marginatus",
      8: "Gen. et sp. indet.",
      9: "Melosira sulcata",
      10: "Coscinodiscus marginatus",
      11: "Endictya oceanica",
      12: "Coscinodiscus marginatus f. fossilis",
      13: "Coscinodiscus marginatus f. fossilis"},
  21: {1: "Asteromphalus robustus",
      2: "Asterolampra marylandica",
      3: "Asterolampra grevillei",
      4: "Asteromphalus robustus",
      5: "Asteromphalus robustus",
      6: "Asteromphalus hookeri",
      7: "Asteromphalus cf. robustus",
      8: "Asterolampra sp. 1"},
  22: {1: "Actinoptychus splendens",
      2: "Coscinodiscus vetustissimus",
      3: "Coscinodiscus stellaris",
      4: "Actinoptychus undulatus",
      5: "Actinoptychus undulatus",
      6: "Glyphodiscus stellatus",
      7: "Raphidodiscus marylandicus",
      8: "Coscinodiscus symbolophorus",
      9: "Coscinodiscus symbolophorus",
      10: "Actinoptychus cf. splendens",
      11: "Actiniptychus cf. splendens",
      12: "Actinoptychus undulatus",
      13: "Actinoptychus cf. splendens",
      14: "Actinoptychus cf. splendens",
      15: "Actinoptychus undulatus",
      16: "Actinoptychus splendens",
      17: "Actinoptychus cf. undulatus?"},
  23: {1: "Thalassionema nitzschioides",
      **{k: "Thalassiothrix miocenica n. sp." for k in range(2, 6)},
      6: "Thalassionema nitzschioides",
      7: "Thalassiothrix longissima",
      **{k: "Thalassionema nitzschioides" for k in range(8, 11)},
      11: "Thalassionema claviformis n. sp.",
      12: "Thalassionema nitzschioides",
      13: "Thalassionema nitzschioides",
      14: "Thalassionema lineatum",
      15: "Thalassionema claviformis n. sp.",
      16: "Thalassionema nitzschioides",
      17: "Thalassiothrix longissima",
      18: "Thalassiothrix longissima",
      19: "Thalassionema nitzschioides",
      20: "Rhaphoneis sachalinensis",
      **{k: "Synedra jouseana" for k in range(21, 24)},
      24: "Thalassionema robusta n. sp.",
      25: "Synedra jouseana",
      **{k: "Thalassionema antiqua n. sp." for k in range(26, 31)},
      **{k: "Thalassionema hirosakiensis n. comb." for k in range(31, 34)},
      34: "Thalassionema nitzschioides",
      **{k: "Thalassionema robusta n. sp." for k in range(35, 38)},
      38: "Synedra jouseana"},
  24: {**{k: "Rhizosolenia praebarboi n. sp." for k in range(1, 4)},
      4: "Rhizosolenia barboi",
      5: "Rhizosolenia curvirostris",
      6: "Rhizosolenia curvirostris",
      7: "Rhizosolenia barboi",
      8: "Rhizosolenia curvirostris",
      9: "Rhizosolenia curvirostris",
      10: "Stephanopyxis dimorpha n. sp.",
      11: "Cladogramma dubium",
      12: "Hemidiscus simplicissimus",
      13: "Hemidiscus simplicissimus",
      14: "Hemidiscus suneiformis",
      15: "Actinocyclus ellipticus var. moronensis?"},
  25: {1: "Rhaphoneis miocenica n. sp.",
      2: "Rhaphoneis amphiceros",
      3: "Rhaphoneis amphiceros",
      4: "Rhaphoneis surirella",
      5: "Rhaphoneis sachalinensis",
      6: "Rhaphoneis surirella",
      7: "Rhaphoneis sachalinensis",
      8: "Rhaphoneis sachalinensis",
      9: "Rhaphoneis cocconeides n. sp.",
      10: "Rhaphoneis cocconeides n. sp.",
      11: "Rhaphoneis miocenica n. sp.",
      12: "Rhaphoneis surirella",
      13: "Rhaphoneis margaritalimbata",
      **{k: "Rhaphoneis sachalinensis" for k in range(14, 17)},
      17: "Thalassiosira excentrica",
      18: "Thalassiosira pacifica",
      19: "Thalassiosira antiqua",
      20: "Thalassiosira pacifica",
      21: "Thalassiosira pacifica",
      22: "Nitzschia granulata var. hispanica",
      23: "Lithodesmium pliocenicum n. sp."},
  26: {1: "Nitzschia heteropolica n. sp.",
      2: "Nitzschia heteropolica n. sp.",
      3: "Nitzschia rolandii n. sp.",
      4: "Nitzschia rolandii n. sp.",
      5: "Nitzschia invisa n. sp.",
      6: "Nitzschia californica n. sp.",
      7: "Coscinodiscus stellaris",
      8: "Cymatogonia amblyoceras",
      9: "Rhaphoneis angularis",
      10: "Rhaphoneis angularis",
      11: "Pyxilla johnsoniana",
      12: "Hemiaulus sp. 3"},
 },
 # 1977 Fenner (P38 C · DSDP 39 ch.1) — 텍스트 레이어에서 저자·연도를 떼고 옮겼다.
 # OCR 이 `?` 를 `P.`·`l` 로 깬 자리(`gorbunowiP.`·`weissiP.`·`elegansl`·`oblongal`·
 # `schulziP.`·`Thalassiosirai`)와 `danger`(→ claviger)는 렌더해 읽었다. 같은 논문의
 # 다른 자리와 어긋난 인쇄 오식(`Cosinodiscus`·`ploymorphus`·`kittonia`)은 맞췄다.
 # `Liostephania stage of …` 는 그 속(Asterolampra·Asteromphalus·C. tabularis)으로,
 # 모르는 종이면 indet. 로 적었다. Plate 33 의 9~12(Archaeomonadaceae)는 규조가 아니라 뺐다
 "1977_fenner_dsdp39_atlantic": {
  1: {1: 'Hemidiscus cuneiformis', 2: 'Genus and species indet.', 3: 'Hemidiscus karstenii', 4: 'Stictodiscus sp.', 5: 'Stictodiscus sp.', 6: 'Coscinodiscus praenitidus', 7: 'Stictodiscus sp. 1', 8: 'Coscinodiscus lentiginosus', 9: 'Coscinodiscus praenitidus', 10: 'Pseudostictodiscus picus', 11: 'Coscinodiscus lentiginosus', 12: 'Coscinodiscus lentiginosus', 13: 'Coscinodiscus lentiginosus', 14: 'Stictodiscus californicus var. nitida', 15: 'Coscinodiscus praenitidus'},
  2: {1: 'Kozloviella sp.', 2: 'Coscinodiscus bulliens', 3: 'Coscinodiscus bulliens', 4: 'Brightwellia hyperborea', 5: 'Brightwellia coronata'},
  3: {1: 'Brightwellia coronata', 2: 'Coscinodiscus sp. 6', 3: 'Coscinodiscus praenitidus', 4: 'Glyphodiscus sp.', 5: 'Stictodiscus californicus var. nitida', 6: 'Coscinodiscus sp. 7', 7: 'Thalassiosira? sp. 1', 8: 'Thalassiosira? sp. 1', 9: 'Coscinodiscus sp. 7', 10: 'Melosira sulcata'},
  4: {1: 'Coscinodiscus demergitus n. sp.', 2: 'Coscinodiscus demergitus n. sp.', 3: 'Coscinodiscus demergitus n. sp.', 4: 'Coscinodiscus aff. tabularis', 5: 'Coscinodiscus oligocenicus', 6: 'Coscinodiscus oligocenicus', 7: 'Coscinodiscus oligocenicus', 8: 'Coscinodiscus oligocenicus', 9: 'Coscinodiscus oligocenicus', 10: 'Coscinodiscus oligocenicus', 11: 'Genus and species indet. 2', 12: 'Melosira concentrica'},
  5: {1: 'Thalassiosira eccentrica var. leasareolatus', 2: 'Coscinodiscus sp. 3', 3: 'Coscinodiscus sp. 8', 4: 'Coscinodiscus sp. 8', 5: 'Genus and species indet.', 6: 'Coscinodiscus sp. 4', 7: 'Coscinodiscus vetustissimus'},
  6: {1: 'Coscinodiscus sp. 2', 2: 'Coscinodiscus sp. 2', 3: 'Stephanopyxis inordinata', 4: 'Stephanopyxis inordinata', 5: 'Coscinodiscus gorbunowii?', 6: 'Coscinodiscus sp. 5', 7: 'Coscinodiscus sp. 1', 8: 'Coscinodiscus sp. 1', 9: 'Actinoptychus undulatus', 10: 'Melosira sulcata', 11: 'Melosira sulcata'},
  7: {1: 'Coscinodiscus heteroporus', 2: 'Coscinodiscus heteroporus', 3: 'Coscinodiscus apiculatus', 4: 'Coscinodiscus decrescens', 5: 'Coscinodiscus sp.', 6: 'Coscinodiscus radiatus', 7: 'Melosira sp. 1', 8: 'Melosira sp. 1', 9: 'Melosira sp. 1'},
  8: {1: 'Coscinodiscus heteroporus', 2: 'Coscinodiscus aff. radiatus', 3: 'Coscinodiscus marginatus', 4: 'Coscinodiscus subtilis', 5: 'Coscinodiscus subtilis', 6: 'Coscinodiscus subtilis', 7: 'Coscinodiscus marginatus'},
  9: {1: 'Coscinodiscus perforatus', 2: 'Pterotheca kittoniana var. kamtschatika', 3: 'Craspedodiscus aff. elegans', 4: 'Thalassiosira sp.', 5: 'Pterotheca kittoniana var. kamtschatika', 6: 'Coscinodiscus perforatus', 7: 'Coscinodiscus lentiginosus', 8: 'Coscinodiscus lentiginosus', 9: 'Coscinodiscus curvatulus'},
  10: {1: 'Actinocyclus sp.', 2: 'Pseudopodosira bella', 3: 'Pseudopodosira bella', 4: 'Pseudopodosira aspera', 5: 'Pseudopodosira aspera', 6: 'Pseudopodosira bella', 7: 'Pseudopodosira bella', 8: 'Pseudopodosira bella', 9: 'Pseudopodosira sp.', 10: 'Coscinodiscus sellatus', 11: 'Coscinodiscus excavatus var. tuberosa', 12: 'Coscinodiscus excavatus var. tuberosa', 13: 'Coscinodiscus excavatus var. semilunaris', 14: 'Coscinodiscus excavatus var. semilunaris'},
  11: {1: 'Coscinodiscus excavatus var. tuberosa n. var.', 2: 'Coscinodiscus excavatus var. tuberosa n. var.', 3: 'Coscinodiscus excavatus var. tuberosa n. var.', 4: 'Coscinodiscus excavatus var. quadriocellata', 5: 'Schimperiella antarctica', 6: 'Hyalodiscus elegans', 7: 'Hyalodiscus elegans'},
  12: {1: 'Stephanopyxis superba', 2: 'Stephanopyxis punctata', 3: 'Pterotheca sp.', 4: 'Pterotheca sp. 4', 5: 'Pterotheca gracillima n. sp.', 6: 'Pterotheca gracillima n. sp.', 7: 'Stephanopyxis turris', 8: 'Stephanopyxis turris', 9: 'Stephanopyxis turris', 10: 'Stephanopyxis grunowii', 11: 'Stephanopyxis marginata', 12: 'Stephanopyxis corona', 13: 'Stephanopyxis grunowii'},
  13: {1: 'Coscinodiscus superbus', 2: 'Coscinodiscus superbus', 3: 'Coscinodiscus superbus', 4: 'Coscinodiscus superbus', 5: 'Coscinodiscus superbus', 6: 'Melosira sulcata', 7: 'Stephanogonia horridus', 8: 'Stephanogonia horridus', 9: 'Stephanogonia horridus'},
  14: {1: 'Coscinodiscus superbus', 2: 'Coscinodiscus superbus', 3: 'Coscinodiscus superbus', 4: 'Coscinodiscus superbus', 5: 'Hyalodiscus elegans', 6: 'Melosira westii', 7: 'Melosira sulcata', 8: 'Skelettonema stylifera', 9: 'Pseudopyxilla dubia'},
  15: {1: 'Actinoptychus splendens', 2: 'Glyphodiscus dubiosus', 3: 'Glyphodiscus dubiosus', 4: 'Actinocyclus ingens', 5: 'Aulacodiscus sp. 1', 6: 'Stephanogonia reticulata', 7: 'Podosira polita', 8: 'Podosira polita', 9: 'Auliscus sp.', 10: 'Stephanogonia reticulata', 11: 'Melosira westii'},
  16: {1: 'Actinoptychus intermedius', 2: 'Actinoptychus intermedius', 3: 'Rylandsia sp.', 4: 'Rylandsia biradiata', 5: 'Asterolampra sp.', 6: 'Asterolampra acutiloba', 7: 'Melosira architecturalis', 8: 'Melosira architecturalis', 9: 'Melosira architecturalis', 10: 'Melosira architecturalis', 11: 'Melosira architecturalis', 12: 'Melosira architecturalis', 13: 'Melosira sulcata', 14: 'Melosira sulcata', 15: 'Melosira sulcata', 16: 'Melosira sulcata', 17: 'Melosira sulcata', 18: 'Melosira subornata', 19: 'Genus and species indet. (Liostephania stage)'},
  17: {1: 'Pseudopyxilla dubia', 2: 'Pseudopyxilla dubia', 3: 'Pseudopyxilla dubia', 4: 'Pseudopyxilla dubia', 5: 'Pseudopyxilla dubia', 6: 'Pseudopyxilla dubia', 7: 'Pseudopyxilla sp.', 8: 'Pterotheca aculeifera', 9: 'Pterotheca aculeifera', 10: 'Pterotheca aculeifera', 11: 'Pterotheca aculeifera', 12: 'Pterotheca aculeifera', 13: 'Pterotheca aculeifera', 14: 'Pterotheca aculeifera', 15: 'Pterotheca aculeifera', 16: 'Pterotheca aculeifera', 17: 'Pterotheca aculeifera', 18: 'Pterotheca aculeifera', 19: 'Pterotheca aculeifera', 20: 'Pterotheca aculeifera', 21: 'Pterotheca aculeifera', 22: 'Pterotheca uralica', 23: 'Pterotheca sp. 1', 24: 'Asteromphalus aff. robustus'},
  18: {1: 'Coscinodiscus tabularis', 2: 'Genus and species indet. (Liostephania stage)', 3: 'Asterolampra aff. grevillei', 4: 'Asterolampra sp.', 5: 'Asteromphalus sp.', 6: 'Genus and species indet.', 7: 'Genus and species indet. (Liostephania stage)', 8: 'Asterolampra sp.', 9: 'Pseudopodosira elegans?', 10: 'Asteromphalus sp.', 11: 'Melosira westii', 12: 'Asterolampra sp.', 13: 'Asteromphalus sp.'},
  19: {1: 'Pyrgupyxis gracilis', 2: 'Pyrgupyxis gracilis', 3: 'Pyrgupyxis gracilis', 4: 'Pyrgupyxis gracilis var. saratoviana', 5: 'Pyrgupyxis gracilis var. saratoviana', 6: 'Pyrgupyxis gracilis var. saratoviana', 7: 'Pyrgupyxis gracilis var. saratoviana', 8: 'Pyrgupyxis prolongata', 9: 'Pyrgupyxis sp.', 10: 'Thalassionema nitzschioides var. parva', 11: 'Pyrgupyxis johnsoniana', 12: 'Pyrgupyxis gracilis var. buccinalis', 13: 'Pyrgupyxis gracilis var. buccinalis', 14: 'Pyrgupyxis sp. 1', 15: 'Pyrgupyxis sp. 1', 16: 'Pyrgupyxis sp. 1', 17: 'Pyrgupyxis sp. 2', 18: 'Pyrgupyxis gracilis var. buccinalis'},
  20: {1: 'Pyrgupyxis johnsoniana', 2: 'Pyrgupyxis caput-avis', 3: 'Pyrgupyxis caput-avis', 4: 'Hemiaulus echinulatus?', 5: 'Hemiaulus exiguus', 6: 'Hemiaulus sp.', 7: 'Thalassionema hirosakiensis', 8: 'Thalassionema nitzschioides var. parva', 9: 'Rhizosolenia sp. 1', 10: 'Rhizosolenia hebetata var. subacuta', 11: 'Rhizosolenia hebetata var. subacuta', 12: 'Rhizosolenia sp. e', 13: 'Rhizosolenia sp.', 14: 'Monobranchia sp.', 15: 'Monobranchia simplex', 16: 'Monobranchia unicornuta', 17: 'Pyrgupyxis caput-avis var. gracilis', 18: 'Pyrgupyxis johnsoniana', 19: 'Monobranchia sp. 1'},
  21: {1: 'Hemiaulus bipons', 2: 'Hemiaulus proteus?', 3: 'Hemiaulus proteus', 4: 'Hemiaulus proteus', 5: 'Hemiaulus sp.', 6: 'Hemiaulus weissii', 7: 'Hemiaulus weissii', 8: 'Hemiaulus weissii', 9: 'Hemiaulus weissii?', 10: 'Hemiaulus weissii', 11: 'Hemiaulus polymorphus', 12: 'Hemiaulus sp. 7', 13: 'Hemiaulus polycystinorum', 14: 'Hemiaulus polycystinorum', 15: 'Hemiaulus aff. weissii', 16: 'Hemiaulus aff. hostilis', 17: 'Hemiaulus aff. hostilis'},
  22: {1: 'Pseudorocella barbadensis', 2: 'Pseudorocella barbadensis', 3: 'Pseudorocella barbadensis', 4: 'Hemiaulus polycystinorum', 5: 'Hemiaulus polycystinorum', 6: 'Hemiaulus mucronatus', 7: 'Hemiaulus polycystinorum', 8: 'Hemiaulus polycystinorum', 9: 'Hemiaulus polycystinorum', 10: 'Hemiaulus polycystinorum', 11: 'Hemiaulus crenatus', 12: 'Hemiaulus crenatus', 13: 'Hemiaulus polymorphus', 14: 'Hemiaulus polycystinorum var. dissona n. var.', 15: 'Hemiaulus polycystinorum var. dissona n. var.', 16: 'Hemiaulus polycystinorum var. dissona n. var.'},
  23: {1: 'Hemiaulus polycystinorum', 2: 'Hemiaulus polycystinorum', 3: 'Hemiaulus polycystinorum', 4: 'Hemiaulus polycystinorum', 5: 'Hemiaulus polycystinorum var. mesolepta', 6: 'Hemiaulus polycystinorum var. mesolepta', 7: 'Hemiaulus polycystinorum var. mesolepta', 8: 'Hemiaulus polycystinorum var. mesolepta', 9: 'Hemiaulus polycystinorum var. mesolepta', 10: 'Hemiaulus polymorphus', 11: 'Hemiaulus polymorphus', 12: 'Hemiaulus sp. 1', 13: 'Pseudorocella barbadensis', 14: 'Pseudorocella barbadensis', 15: 'Pseudorocella barbadensis', 16: 'Pseudorocella barbadensis'},
  24: {1: 'Xanthiopyxis structuralis n. sp.', 2: 'Xanthiopyxis structuralis n. sp.', 3: 'Xanthiopyxis structuralis n. sp.', 4: 'Xanthiopyxis structuralis n. sp.', 5: 'Xanthiopyxis structuralis n. sp.', 6: 'Hemiaulus sp. 3', 7: 'Hemiaulus polycystinorum var. mesolepta', 8: 'Hemiaulus subacutus', 9: 'Hemiaulus sp. 7', 10: 'Hemiaulus sp.', 11: 'Riedelia longicornis', 12: 'Hemiaulus sp. 6', 13: 'Hemiaulus mucronatus', 14: 'Hemiaulus subacutus', 15: 'Hemiaulus altus', 16: 'Trinacria pileolus', 17: 'Trinacria pileolus', 18: 'Riedelia longicornis'},
  25: {1: 'Genus and species indet. (A)', 2: 'Riedelia tenuicornis', 3: 'Riedelia altar', 4: 'Genus and species indet. (A)', 5: 'Hemiaulus sp. 2', 6: 'Hemiaulus incisus', 7: 'Genus and species indet.', 8: 'Hemiaulus incisus', 9: 'Riedelia tenuicornis', 10: 'Genus and species indet. (A)', 11: 'Riedelia claviger', 12: 'Hemiaulus klushnikovii', 13: 'Riedelia altar', 14: 'Hemiaulus klushnikovii', 15: 'Hemiaulus klushnikovii'},
  26: {1: 'Riedelia alata', 2: 'Riedelia alata', 3: 'Riedelia sublevata n. sp.', 4: 'Riedelia sublevata n. sp.', 5: 'Riedelia sublevata n. sp.', 6: 'Pseudorutilaria monomembranacea', 7: 'Goniothecium odontella', 8: 'Pseudorutilaria monomembranacea', 9: 'Ploiaria petasiformis', 10: 'Riedelia sp. 1', 11: 'Hemiaulus weissflogii', 12: 'Riedelia borealis', 13: 'Campylosira sp.', 14: 'Campylosira sp.', 15: 'Riedelia sublevata n. sp.', 16: 'Sceptroneis pesplanus', 17: 'Hemiaulus? stabilus n. sp.', 18: 'Riedelia borealis'},
  27: {1: 'Goniothecium odontella', 2: 'Trinacria subcapitata', 3: 'Eunotogramma weissii var. producta', 4: 'Eunotogramma weissii var. producta', 5: 'Eunotogramma weissii var. producta', 6: 'Triceratium delicatum', 7: 'Trinacria subcapitata', 8: 'Trinacria subcapitata', 9: 'Trinacria excavata f. tetragona', 10: 'Trinacria excavata f. tetragona', 11: 'Trinacria excavata f. tetragona', 12: 'Eucampia balaustium', 13: 'Eucampia balaustium', 14: 'Eucampia balaustium', 15: 'Eucampia balaustium', 16: 'Sceptroneis pesplanus'},
  28: {1: 'Triceratium groningensis', 2: 'Triceratium groningensis', 3: 'Pseudodimerogramma sp. 1', 4: 'Pseudodimerogramma sp. 1', 5: 'Triceratium sp.', 6: 'Stictodiscus parallelus', 7: 'Triceratium condecorum', 8: 'Triceratium seychellense', 9: 'Pseudodimerogramma sp. 1', 10: 'Pseudodimerogramma sp. 1', 11: 'Triceratium sp. 1'},
  29: {1: 'Triceratium condecorum', 2: 'Trinacria simulacrum', 3: 'Raphoneis sp. 1', 4: 'Sceptroneis sp. 1', 5: 'Triceratium indefinitum', 6: 'Raphoneis angustata', 7: 'Triceratium indefinitum', 8: 'Eunotogramma productum', 9: 'Triceratium castelliferum'},
  30: {1: 'Triceratium schulzii', 2: 'Triceratium schulzii', 3: 'Triceratium schulzii', 4: 'Triceratium schulzii', 5: 'Triceratium schulzii', 6: 'Triceratium schulzii', 7: 'Triceratium schulzii', 8: 'Triceratium schulzii', 9: 'Triceratium schulzii', 10: 'Triceratium schulzii', 11: 'Triceratium schulzii', 12: 'Triceratium barbadense', 13: 'Triceratium barbadense', 14: 'Triceratium barbadense', 15: 'Triceratium schulzii var. quadrilobata n. var.', 16: 'Triceratium schulzii var. quadrilobata n. var.', 17: 'Triceratium schulzii var. quadrilobata n. var.', 18: 'Triceratium schulzii var. quadrilobata n. var.', 19: 'Triceratium schulzii var. quadrilobata n. var.', 20: 'Triceratium schulzii var. quadrilobata n. var.', 21: 'Triceratium inconspicuum', 22: 'Triceratium inconspicuum', 23: 'Triceratium inconspicuum var. trilobata n. var.', 24: 'Triceratium inconspicuum var. trilobata n. var.', 25: 'Triceratium inconspicuum var. trilobata n. var.', 26: 'Triceratium inconspicuum var. trilobata n. var.', 27: 'Triceratium brachiatum', 28: 'Triceratium brachiatum', 29: 'Triceratium brachiatum', 30: 'Triceratium brachiatum', 31: 'Triceratium brachiatum'},
  31: {1: 'Triceratium acutangulum', 2: 'Trinacria simulacrum', 3: 'Biddulphia tridens', 4: 'Biddulphia tridens', 5: 'Biddulphia tridens', 6: 'Peponia sp. 1', 7: 'Eunotogramma variabile', 8: 'Sceptroneis ligulatus n. sp.', 9: 'Sceptroneis ligulatus n. sp.', 10: 'Sceptroneis ligulatus n. sp.', 11: 'Biddulphia tridens', 12: 'Biddulphia tridens', 13: 'Hemiaulus ornithocephalus', 14: 'Hemiaulus ornithocephalus', 15: 'Eunotogramma variabile', 16: 'Eunotogramma variabile'},
  32: {1: 'Biddulphia weissflogii', 2: 'Cymatosira sp. 1', 3: 'Cymatosira sp. 1', 4: 'Cymatosira sp. 1', 5: 'Cymatosira sp. 1', 6: 'Rutilariopsis sp.', 7: 'Cymatonitzschia aff. marina', 8: 'Sceptroneis tenue', 9: 'Baxteria formosa', 10: 'Cymatosira sp. 2', 11: 'Cymatosira aff. debyi', 12: 'Genus and species indet.', 13: 'Cymatosira sp. 4', 14: 'Cymatosira sp. 3', 15: 'Rutilariopsis sp.', 16: 'Rutilariopsis sp. 1', 17: 'Cymatosira sp. 4', 18: 'Cymatosira sp. 5', 19: 'Rutilariopsis? sp.', 20: 'Kisseleviella aff. carina', 21: 'Denticula hustedtii', 22: 'Nitzschia aff. miocenica', 23: 'Nitzschia aff. miocenica', 24: 'Nitzschia sp. 2', 25: 'Nitzschia sp. 1', 26: 'Nitzschia sp.', 27: 'Nitzschia panduraeformis', 28: 'Nitzschia panduraeformis', 29: 'Nitzschia panduraeformis', 30: 'Rutilariopsis ventricosa n. comb.', 31: 'Rutilariopsis ventricosa n. comb.'},
  33: {1: 'Rouxia sp. 1', 2: 'Navicula sp. 2', 3: 'Diploneis sp.', 4: 'Campyloneis grevillei', 5: 'Thalassionema nitzschioides var. parva', 6: 'Navicula sp. 1', 7: 'Eunotogramma variabile', 8: 'Genus and species indet.', 13: 'Mastogloia splendida', 14: 'Mastogloia splendida', 15: 'Thalassiothrix longissima', 16: 'Thalassiothrix longissima', 17: 'Thalassiothrix longissima', 18: 'Thalassiothrix longissima', 19: 'Thalassiothrix longissima', 20: 'Thalassiothrix longissima', 21: 'Thalassionema robusta', 22: 'Thalassionema robusta', 23: 'Synedra miocenica'},
  34: {1: 'Cladogramma? cebuense', 2: 'Cladogramma? cebuense', 3: 'Ceratophora sp.', 4: 'Ceratophora sp.', 5: 'Ceratophora sp.', 6: 'Ceratophora sp.', 7: 'Chaetoceros sp.', 8: 'Chaetoceros sp. 1', 9: 'Chaetoceros sp. 2', 10: 'Chaetoceros sp.', 11: 'Xanthiopyxis sp. B', 12: 'Xanthiopyxis sp. 1', 13: 'Xanthiopyxis sp. A', 14: 'Xanthiopyxis sp. A', 15: 'Xanthiopyxis umbonata', 16: 'Genus and species indet. (1)', 17: 'Genus and species indet. (1)', 18: 'Genus and species indet. (1)', 19: 'Genus and species indet. (4)', 20: 'Dicladia sp. 2', 21: 'Dicladia sp. 2', 22: 'Dicladia sp. 1', 23: 'Genus and species indet. (resting spore)', 24: 'Liradiscus ovalis', 25: 'Liradiscus ovalis', 26: 'Chaetoceros sp.', 27: 'Genus and species indet. (resting spore)', 28: 'Genus and species indet. (resting spore)', 29: 'Chaetoceros sp.', 30: 'Chaetoceros sp.', 31: 'Genus and species indet.', 32: 'Genus and species indet. (resting spore)', 33: 'Genus and species indet. (resting spore)', 34: 'Stephanogonia striolata'},
  35: {1: 'Dicladia sp. 2', 2: 'Xanthiopyxis sp. 2', 3: 'Xanthiopyxis sp. 2', 4: 'Xanthiopyxis diaphana', 5: 'Xanthiopyxis diaphana', 6: 'Xanthiopyxis sp. 1', 7: 'Xanthiopyxis hirsuta', 8: 'Xanthiopyxis hirsuta', 9: 'Xanthiopyxis oblonga', 10: 'Xanthiopyxis sp. 3', 11: 'Xanthiopyxis sp. 3', 12: 'Xanthiopyxis sp. 3', 13: 'Xanthiopyxis sp. 3', 14: 'Xanthiopyxis sp. 3', 15: 'Xanthiopyxis sp. C', 16: 'Xanthiopyxis sp. C', 17: 'Xanthiopyxis sp.', 18: 'Xanthiopyxis oblonga?', 19: 'Xanthiopyxis sp. 4', 20: 'Xanthiopyxis ovalis', 21: 'Xanthiopyxis ovalis', 22: 'Xanthiopyxis ovalis', 23: 'Liradiscus bipolaris', 24: 'Liradiscus bipolaris', 25: 'Xanthiopyxis acrolopha', 26: 'Xanthiopyxis acrolopha'},
  36: {1: 'Xanthiopyxis hystrix', 2: 'Xanthiopyxis hystrix', 3: 'Xanthiopyxis sp. 4', 4: 'Xanthiopyxis sp. 4', 5: 'Xanthiopyxis sp. 5', 6: 'Xanthiopyxis sp. 5', 7: 'Chaetoceros panduraeformis', 8: 'Chaetoceros panduraeformis', 9: 'Xanthiopyxis sp. B', 10: 'Xanthiopyxis sp. B', 11: 'Xanthiopyxis sp.', 12: 'Chaetoceros panduraeformis', 13: 'Genus and species indet.', 14: 'Genus and species indet.', 15: 'Genus and species indet.', 16: 'Genus and species indet.'},
  37: {1: 'Xanthiopyxis globosa', 2: 'Xanthiopyxis globosa', 3: 'Triceratium schulzii?', 4: 'Genus and species indet. (resting spore)', 5: 'Genus and species indet. (resting spore)', 6: 'Craspedodiscus aff. elegans', 7: 'Riedelia sp.', 8: 'Chaetoceros sp.', 9: 'Genus and species indet. (resting spore)', 10: 'Stephanopyxis reticulata', 11: 'Stephanopyxis reticulata', 12: 'Liradiscus sp. 1', 13: 'Xanthiopyxis sp. b', 14: 'Xanthiopyxis sp. b', 15: 'Hemiaulus sp. 5', 16: 'Coscinodiscus excavatus var. quadriocellata', 17: 'Riedelia claviger', 18: 'Pyrgupyxis johnsoniana', 19: 'Pyrgupyxis gracilis var. saratoviana', 20: 'Pyrgupyxis gracilis var. saratoviana'},
 },
 # 1976 Schrader & Fenner (P38 C · DSDP 38 ch.30) — 캡션 텍스트 레이어(layout)를 저자명 빼고
 # 옮겼다. OCR `ported`·`tenuicomis`·`unicomitus`·`tetradadia`·`decoratüm` 은 렌더해 고쳤다.
 # 인쇄 철자 `nicobaria`·`occulus-iridis`·`Pteriptera`(P39)·`Periptera`(P6)·
 # `szurdokpuespo<ckiensis`(`<` 만 뗐다)는 그대로. 원문 `(?)` 는 이름 끝 `?`.
 # 휴면포자(`Resting spore`·`Chaetoceros (?)-Hemiaulus (?) resting spore`)는 미정,
 # `Chaetoceros spore`·`… bristle` 은 `Chaetoceros sp.`. Plate 25 의 36~41
 # (Archaeomonadaceae)은 규조가 아니라 뺐다
 "1976_schrader_fenner_dsdp38_norwegian_sea": {
  1: {1: 'Nitzschia aff. sublineata', 2: 'Nitzschia januaria', 3: 'Nitzschia pseudocylindrica n. sp.', 4: 'Nitzschia pseudocylindrica n. sp.', 5: 'Nitzschia pseudocylindrica n. sp.', 6: 'Nitzschia sp. 8', 7: 'Nitzschia sp. 8', 8: 'Nitzschia guttula n. sp.', 9: 'Nitzschia guttula n. sp.', 10: 'Nitzschia atlantica', 11: 'Nitzschia sp. b', 12: 'Nitzschia pseudocylindrica', 13: 'Nitzschia sp. c', 14: 'Nitzschia riedelia', 15: 'Nitzschia pseudocylindrica', 16: 'Nitzschia pseudocylindrica', 17: 'Nitzschia pseudocylindrica', 18: 'Nitzschia pseudocylindrica', 19: 'Nitzschia riedelia', 20: 'Nitzschia sp. a', 21: 'Nitzschia kanayensis?', 22: 'Nitzschia kanayensis', 23: 'Nitzschia kanayensis', 24: 'Nitzschia sp. d', 25: 'Nitzschia sp. e', 26: 'Nitzschia porteri', 27: 'Nitzschia aff. atlantica', 28: 'Nitzschia evenescens', 29: 'Nitzschia evenescens', 30: 'Nitzschia maleinterpretaria', 31: 'Nitzschia aff. maleinterpretaria', 32: 'Denticula nicobaria', 33: 'Denticula punctata', 34: 'Denticula lauta', 35: 'Denticula hustedtii', 36: 'Denticula hustedtii', 37: 'Denticula hustedtii', 38: 'Denticula norwegica n. sp.', 39: 'Denticula hyalina', 40: 'Denticula hustedtii', 41: 'Denticula hustedtii', 42: 'Denticula punctata', 43: 'Denticula punctata', 44: 'Denticula punctata var. hustedtii'},
  2: {1: 'Rhaphoneis elongata', 2: 'Rhaphoneis elongata', 3: 'Rhaphoneis elongata', 4: 'Rhaphoneis elongata', 5: 'Sceptroneis humuncia n. sp.', 6: 'Sceptroneis humuncia n. sp.', 7: 'Sceptroneis humuncia n. sp.', 8: 'Sceptroneis sp.', 9: 'Rhaphoneis amphiceros', 10: 'Rhaphoneis sp. 1', 11: 'Rhabdonema sp.', 12: 'Rhabdonema sp.', 13: 'Rhabdonema sp.', 14: 'Sceptroneis ossiformis n. sp.', 15: 'Sceptroneis ossiformis n. sp.', 16: 'Sceptroneis ossiformis n. sp.', 17: 'Sceptroneis ossiformis n. sp.'},
  3: {1: 'Sceptroneis tenue n. sp.', 2: 'Sceptroneis tenue n. sp.', 3: 'Sceptroneis tenue n. sp.', 4: 'Sceptroneis tenue n. sp.', 5: 'Pseudodimerogramma elliptica n. sp.', 6: 'Pseudodimerogramma oligocenica n. sp.', 7: 'Pseudodimerogramma oligocenica n. sp.', 8: 'Pseudodimerogramma oligocenica n. sp.', 9: 'Genus and species indet.', 10: 'Opephora gemmata', 11: 'Opephora gemmata', 12: 'Dimerogramma aff. dubium', 13: 'Pseudodimerogramma oligocenica n. sp.', 14: 'Pseudodimerogramma elegans n. sp.', 15: 'Dimerogramma aff. dubium', 16: 'Dimerogramma aff. dubium', 17: 'Dimerogramma aff. dubium', 18: 'Genus and species indet.', 19: 'Pseudodimerogramma elongata n. sp.', 20: 'Pseudodimerogramma elongata n. sp.', 21: 'Pseudodimerogramma filiformis n. sp.', 22: 'Pseudodimerogramma filiformis n. sp.'},
  4: {1: 'Sceptroneis propinqua n. sp.', 2: 'Sceptroneis propinqua n. sp.', 3: 'Sceptroneis propinqua n. sp.', 4: 'Sceptroneis propinqua n. sp.', 5: 'Sceptroneis propinqua n. sp.', 6: 'Sceptroneis propinqua n. sp.', 7: 'Sceptroneis propinqua n. sp.', 8: 'Sceptroneis propinqua n. sp.', 9: 'Sceptroneis sp.', 10: 'Genus and species indet.', 11: 'Sceptroneis aff. caducea', 12: 'Sceptroneis aff. caducea', 13: 'Sceptroneis aff. caducea', 14: 'Sceptroneis aff. caducea', 15: 'Sceptroneis aff. caducea', 16: 'Sceptroneis aff. caducea'},
  5: {1: 'Thalassiothrix miocenica', 2: 'Synedra miocenica', 3: 'Thalassionema hirosakiensis', 4: 'Thalassionema hirosakiensis', 5: 'Thalassionema lineatum', 6: 'Thalassionema hirosakiensis', 7: 'Thalassionema hirosakiensis', 8: 'Thalassionema nitzschioides', 9: 'Thalassionema lineatum', 10: 'Synedra pulchella', 11: 'Synedra pulchella', 12: 'Dimerogramma fossile', 13: 'Dimerogramma fossile', 14: 'Rhaphoneis robustata n. sp.', 15: 'Rhaphoneis parallelica n. sp.', 16: 'Rhaphoneis parallelica n. sp.', 17: 'Rhaphoneis parallelica n. sp.', 18: 'Rhaphoneis parallelica n. sp.', 19: 'Rhaphoneis parallelica n. sp.', 20: 'Rhaphoneis ossiformis n. sp.', 21: 'Pseudodimerogramma sp. 1', 22: 'Dimerogramma fossile', 23: 'Rhaphoneis margaritalimbata', 24: 'Rhaphoneis margaritalimbata', 25: 'Pleurosigma planktonica n. sp.'},
  6: {1: 'Goniothecium odontella', 2: 'Goniothecium odontella', 3: 'Goniothecium decoratum', 4: 'Goniothecium odontella', 5: 'Goniothecium decoratum', 6: 'Goniothecium tenue', 7: 'Goniothecium tenue', 8: 'Goniothecium tenue', 9: 'Goniothecium tenue', 10: 'Goniothecium tenue', 11: 'Chaetoceros sp. 2', 12: 'Periptera tetracladia', 13: 'Dicladia norwegica n. sp.', 14: 'Dicladia norwegica n. sp.', 15: 'Chaetoceros sp.', 16: 'Dicladia elliptica n. sp.'},
  7: {1: 'Rhizosolenia hebetata var. subacuta', 2: 'Rhizosolenia hebetata f. semispina', 3: 'Rhizosolenia hebetata var. subacuta', 4: 'Rhaphoneis amphiceros', 5: 'Rhabdonema sp.', 6: 'Dimerogramma furcigerum', 7: 'Rhaphoneis angulata n. sp.', 8: 'Rhizosolenia pokrovskajae', 9: 'Rhizosolenia pokrovskajae', 10: 'Rhizosolenia praebarboi', 11: 'Rhaphoneis wicomicoensis', 12: 'Rhaphoneis amphiceros', 13: 'Rhabdonema sp.', '14a': 'Rhaphoneis gemmifera', '14b': 'Rouxia isopolica', 15: 'Rouxia sp.', 16: 'Raphidodiscus marylandicus', 17: 'Rouxia granda n. sp.', 18: 'Rhaphoneis elliptica n. sp.', 19: 'Dimerogramma aff. fulvum', 20: 'Dimerogramma aff. fulvum', 21: 'Rhaphoneis amphiceros?'},
  8: {1: 'Cymatosira biharensis', 2: 'Cymatosira biharensis', 3: 'Cymatosira biharensis', 4: 'Cymatosira biharensis', 5: 'Cymatosira biharensis', 6: 'Cymatosira cornuta n. sp.', 7: 'Cymatosira biharensis', 8: 'Cymatosira lorenziana', 9: 'Cymatosira lorenziana', 10: 'Genus and species indet.', 11: 'Rutilaria areolata', 12: 'Rutilaria areolata', 13: 'Cymatosira sp.', 14: 'Cymatosira fossilis n. sp.', 15: 'Cymatosira fossilis n. sp.', 16: 'Cymatosira robusta n. sp.', 17: 'Cymatosira robusta n. sp.', 18: 'Mediaria splendida', 19: 'Cymatosira praecompacta n. sp.', 20: 'Cymatosira sp.', 21: 'Cymatosira fossilis n. sp.', 22: 'Cymatosira compacta n. sp.', 23: 'Cymatosira praecompacta n. sp.', 24: 'Cymatosira praecompacta n. sp.', 25: 'Cymatosira compacta n. sp.'},
  9: {1: 'Rhizosolenia bulbosa n. sp.', 2: 'Rhizosolenia bulbosa n. sp.', 3: 'Rhizosolenia hebetata var. volatis n. sp.', 4: 'Rhizosolenia norwegica n. sp.', 5: 'Rhizosolenia miocenica', 6: 'Pterotheca carinifera', 7: 'Pseudopyxilla americana', 8: 'Pseudopyxilla directa', 9: 'Pseudopyxilla directa', 10: 'Rhizosolenia norwegica n. sp.', 11: 'Rhizosolenia miocenica', 12: 'Rhizosolenia styliformis', 13: 'Rhizosolenia miocenica', 14: 'Rhizosolenia miocenica', 15: 'Rhizosolenia hebetata f. semispina', 16: 'Rhizosolenia praebarboi', 17: 'Rhizosolenia barboi'},
  10: {1: 'Hemiaulus sp.', 2: 'Hemiaulus sp.', 3: 'Hemiaulus sp.', 4: 'Hemiaulus sp.', 5: 'Hemiaulus malleolus', 6: 'Hemiaulus malleolus?', 7: 'Hemiaulus pungens', 8: 'Hemiaulus pungens', 9: 'Hemiaulus pungens', 10: 'Hemiaulus sp. a', 11: 'Hemiaulus danicus', 12: 'Hemiaulus danicus', 13: 'Hemiaulus sp.', 14: 'Hemiaulus malleolus', 15: 'Eucampia aff. balaustium', 16: 'Eucampia aff. balaustium', 17: 'Eucampia balaustium', 18: 'Eucampia balaustium', 19: 'Hemiaulus kittonii', 20: 'Hemiaulus polycystinorum', 21: 'Hemiaulus polycystinorum'},
  11: {1: 'Odontella septentrionala n. sp.', 2: 'Odontella septentrionala n. sp.', 3: 'Triceratium schulzii', 4: 'Triceratium tesselatum', 5: 'Lithodesmium rotunda n. sp.', 6: 'Triceratium inelegans?', 7: 'Pseudotriceratium chenevieri', 8: 'Pseudotriceratium chenevieri', 9: 'Pseudotriceratium chenevieri'},
  12: {1: 'Pterotheca reticulata', 2: 'Pterotheca reticulata', 3: 'Cladogramma dubium', 4: 'Stephanogonia horridus n. sp.', 5: 'Cladogramma dubium', 6: 'Stephanogonia horridus n. sp.', 7: 'Stephanogonia horridus n. sp.', 8: 'Stephanogonia horridus n. sp.', 9: 'Cladogramma dubium', 10: 'Stephanogonia hanzawae', 11: 'Pterotheca reticulata', 12: 'Stephanogonia hanzawae', 13: 'Pseudorocella barbadensis', 14: 'Pseudorocella barbadensis', 15: 'Chaetoceros dicladia', 16: 'Chaetoceros dicladia', 17: 'Melosira sulcata', 18: 'Trochosira spinosa', 19: 'Pseudopyxilla rossica', 20: 'Pseudopyxilla rossica', 21: 'Pseudopyxilla sp.', 22: 'Genus and species indet.', 23: 'Genus and species indet.', 24: 'Pseudopodosira simplex', 25: 'Pseudopodosira simplex'},
  13: {1: 'Stephanogonia sp.', 2: 'Stephanogonia sp.', 3: 'Stephanogonia sp.', 4: 'Stephanogonia sp.', 5: 'Stephanogonia hanzawae', 6: 'Cladogramma dubium', 7: 'Stephanogonia hanzawae', 8: 'Stephanogonia hanzawae', 9: 'Stephanogonia sp.', 10: 'Stephanogonia sp.', 11: 'Stictodiscus aff. kittonianus', 12: 'Genus and species indet.'},
  14: {1: 'Coscinodiscus aff. rothii', 2: 'Coscinodiscus nodulifer', 3: 'Coscinodiscus vetustissimus', 4: 'Coscinodiscus tuberculatus var. atlantica', 5: 'Coscinodiscus kützingii', 6: 'Coscinodiscus vigilans', 7: 'Coscinodiscus praenitidus n. sp.', 8: 'Coscinodiscus praenitidus n. sp.', 9: 'Coscinodiscus praenitidus n. sp.', 10: 'Melosira ornata', 11: 'Cestodiscus peplum', 12: 'Coscinodiscus praenitidus n. sp.', 13: 'Melosira architecturalis', 14: 'Coscinodiscus endoi', 15: 'Actinocyclus ehrenbergii var. tenella', 16: 'Actinocyclus ingens', 17: 'Actinocyclus ehrenbergii'},
  15: {1: 'Coscinodiscus bathyomphalus', 2: 'Coscinodiscus bathyomphalus', 3: 'Coscinodiscus miocenicus', 4: 'Genus and species indet.', 5: 'Coscinodiscus plicatus', 6: 'Coscinodiscus miocenicus', 7: 'Coscinodiscus cf. plicatus', 8: 'Coscinodiscus plicatus', 9: 'Coscinodiscus plicatus', 10: 'Coscinodiscus flexuosus', 11: 'Coscinodiscus plicatus', 12: 'Coscinodiscus plicatus', 13: 'Coscinodiscus plicatus'},
  16: {1: 'Porosira glacialis', 2: 'Porosira glacialis', 3: 'Porosira glacialis', 4: 'Porosira glacialis', 5: 'Thalassiosira gravida', 6: 'Thalassiosira gravida', 7: 'Thalassiosira sp. c', 8: 'Thalassiosira sp. c', 9: 'Thalassiosira fraga n. sp.', 10: 'Thalassiosira fraga n. sp.', 11: 'Thalassiosira fraga n. sp.', 12: 'Thalassiosira fraga n. sp.', 13: 'Porosira glacialis'},
  17: {1: 'Porosira glacialis', 2: 'Thalassiosira gravida', 3: 'Coscinodiscus norwegicus n. sp.', 4: 'Coscinodiscus norwegicus n. sp.', 5: 'Thalassiosira sp. b', 6: 'Thalassiosira oestrupii', 7: 'Thalassiosira oestrupii', 8: 'Coscinodiscus cf. plicatus', 9: 'Thalassiosira decipiens', 10: 'Thalassiosira sp. b', 11: 'Cestodiscus sp.', 12: 'Coscinodiscus subconcavus', 13: 'Thalassiosira nidulus', 14: 'Thalassiosira oestrupii', 15: 'Thalassiosira oestrupii', 16: 'Thalassiosira nidulus', 17: 'Thalassiosira sp. a'},
  18: {1: 'Thalassiosira aff. eccentrica', 2: 'Thalassiosira eccentrica', 3: 'Coscinodiscus lineatus', 4: 'Coscinodiscus lineatus', 5: 'Thalassiosira eccentrica', 6: 'Thalassiosira eccentrica', 7: 'Thalassiosira eccentrica', 8: 'Coscinodiscus lineatus?', 9: 'Thalassiosira eccentrica'},
  19: {1: 'Hyalodiscus aff. subtilis', 2: 'Hyalodiscus aff. subtilis', 3: 'Actinoptychus thumii', 4: 'Cestodiscus sp.', 5: 'Cestodiscus sp.', 6: 'Stephanopyxis hyalomarginata', 7: 'Stephanopyxis schenkii', 8: 'Stephanopyxis schenkii', 9: 'Stephanopyxis hyalomarginata', 10: 'Thalassiosira punctata'},
  20: {1: 'Coscinodiscus symbolophorus', 2: 'Odontella sp. a', 3: 'Stephanopyxis marginata', 4: 'Anaulus acutus', 5: 'Odontella cornuta', 6: 'Odontella aff. fimbriata', 7: 'Odontella calamus', 8: 'Stephanopyxis grunowii', 9: 'Genus and species indet.', 10: 'Thalassiosira irregulata n. sp.', 11: 'Thalassiosira irregulata n. sp.', 12: 'Thalassiosira irregulata n. sp.', 13: 'Thalassiosira aff. irregulata'},
  21: {1: 'Coscinodiscus rhombicus', 2: 'Coscinodiscus rhombicus', 3: 'Coscinodiscus rhombicus', 4: 'Coscinodiscus lewisianus', 5: 'Coscinodiscus rhombicus', 6: 'Coscinodiscus lewisianus?', 7: 'Asteromphalus symmetricus n. sp.', 8: 'Asteromphalus oligocenicus n. sp.', 9: 'Asteromphalus robustus?', 10: 'Asteromphalus symmetricus n. sp.', 11: 'Asteromphalus symmetricus n. sp.', 12: 'Asteromphalus symmetricus n. sp.', 13: 'Asteromphalus oligocenicus n. sp.', 14: 'Asteromphalus oligocenicus n. sp.', 15: 'Asterolampra insignis'},
  22: {1: 'Pseudorutilaria monomembranacea n. sp.', 2: 'Pseudorutilaria monomembranacea n. sp.', 3: 'Pseudorutilaria monomembranacea n. sp.', 4: 'Pseudorutilaria monomembranacea n. sp.', 5: 'Pseudorutilaria monomembranacea n. sp.', 6: 'Pseudorutilaria monomembranacea n. sp.', 7: 'Genus and species indet.', 8: 'Genus and species indet.', 9: 'Cymatosira sp.', 10: 'Cymatosira sp.', 11: 'Cymatosira coronata n. sp.', 12: 'Cymatosira sp.', 13: 'Cymatosira sp.', 14: 'Cymatosira cornuta n. sp.', 15: 'Cymatosira sp.', 16: 'Cymatosira lorenziana', 17: 'Sceptroneis pupa n. sp.', 18: 'Sceptroneis pupa n. sp.', 19: 'Sceptroneis pupa n. sp.', 20: 'Sceptroneis pupa n. sp.', 21: 'Sceptroneis pupa n. sp.', 22: 'Sceptroneis mayenica n. sp.', 23: 'Sceptroneis mayenica n. sp.', 24: 'Sceptroneis mayenica n. sp.', 25: 'Sceptroneis mayenica n. sp.', 26: 'Sceptroneis grunowii', 27: 'Sceptroneis grunowii', 28: 'Sceptroneis grunowii', 29: 'Sceptroneis vermiformis n. sp.', 30: 'Sceptroneis pesplanus n. sp.', 31: 'Sceptroneis pesplanus n. sp.', 32: 'Genus and species indet.', 33: 'Navicula udintsevii n. sp.', 34: 'Navicula bendaensis n. sp.', 35: 'Navicula bendaensis n. sp.', 36: 'Sceptroneis praecaducea', 37: 'Rhabdonema sp.', 38: 'Rouxia sp.', 39: 'Rouxia sp.', 40: 'Huttonia norwegica n. sp.', 41: 'Huttonia norwegica n. sp.', 42: 'Rhaphoneis elongata', 43: 'Rhaphoneis elongata'},
  23: {1: 'Sceptroneis mayenica n. sp.', 2: 'Sceptroneis mayenica n. sp.', 3: 'Sceptroneis mayenica n. sp.', 4: 'Sceptroneis mayenica n. sp.', 5: 'Rhabdonema sp.', 6: 'Rhaphoneis sp.', 7: 'Rhaphoneis parilis', 8: 'Sceptroneis grunowii', 9: 'Sceptroneis praecaducea', 10: 'Sceptroneis sp.', 11: 'Sceptroneis sp.', 12: 'Sceptroneis sp.', 13: 'Sceptroneis sp.', 14: 'Sceptroneis sp.', 15: 'Rhaphoneis amphiceros', 16: 'Rhaphoneis parilis', 17: 'Rhaphoneis amphiceros', 18: 'Rhaphoneis amphiceros', 19: 'Sceptroneis sp.', 20: 'Rhaphoneis amphiceros', 21: 'Sceptroneis praecaducea', 22: 'Rhabdonema sp.', 23: 'Rhabdonema sp.', 24: 'Rhaphoneis amphiceros', 25: 'Rhaphoneis parilis', 26: 'Rhaphoneis amphiceros', 27: 'Rhabdonema sp.', 28: 'Rhaphoneis angulata n. sp.', 29: 'Rhaphoneis angulata n. sp.', 30: 'Rhaphoneis angulata n. sp.', 31: 'Rhaphoneis angulata n. sp.', 32: 'Rhaphoneis aff. psammicola', 33: 'Rhaphoneis aff. psammicola', 34: 'Rhaphoneis aff. cocconeides', 35: 'Cymatosira lorenziana', 36: 'Rhaphoneis amphiceros', 37: 'Rhaphoneis amphiceros', 38: 'Rhaphoneis aff. surirella', 39: 'Genus and species indet.'},
  24: {1: 'Navicula udintsevii n. sp.', 2: 'Navicula udintsevii n. sp.', 3: 'Navicula sudora n. sp.', 4: 'Navicula bendaensis n. sp.', 5: 'Rouxia obesa n. sp.', 6: 'Rouxia obesa n. sp.', 7: 'Synedra sp. 1', 8: 'Synedra sp. 1', 9: 'Thalassionema aff. nitzschioides', 10: 'Thalassionema aff. nitzschioides', 11: 'Sceptroneis pupa n. sp.', 12: 'Sceptroneis pupa n. sp.', 13: 'Sceptroneis pupa n. sp.', 14: 'Sceptroneis tenue? n. sp.', 15: 'Sceptroneis tenue', 16: 'Sceptroneis tenue', 17: 'Sceptroneis humuncia n. sp.', 18: 'Sceptroneis sp.', 19: 'Sceptroneis facialis n. sp.', 20: 'Sceptroneis facialis n. sp.', 21: 'Sceptroneis sp.', 22: 'Sceptroneis tenue n. sp.', 23: 'Sceptroneis sp.', 24: 'Sceptroneis tenue n. sp.', 25: 'Sceptroneis humuncia n. sp.', 26: 'Sceptroneis humuncia var. tridens n. var.', 27: 'Sceptroneis talwanii n. sp.', 28: 'Sceptroneis talwanii n. sp.', 29: 'Sceptroneis talwanii n. sp.'},
  25: {1: 'Sceptroneis vermiformis n. sp.', 2: 'Sceptroneis vermiformis n. sp.', 3: 'Sceptroneis vermiformis n. sp.', 4: 'Sceptroneis vermiformis n. sp.', 5: 'Sceptroneis sp.', 6: 'Sceptroneis mayenica n. sp.', 7: 'Sceptroneis grunowii', 8: 'Sceptroneis mayenica n. sp.', 9: 'Sceptroneis grunowii', 10: 'Sceptroneis pesplanus n. sp.', 11: 'Sceptroneis pesplanus n. sp.', 12: 'Sceptroneis tenue n. sp.', 13: 'Sceptroneis praecaducea', 14: 'Cymatosira praecompacta n. sp.', 15: 'Cymatosira fossilis n. sp.', 16: 'Cymatosira coronata n. sp.', 17: 'Cymatosira coronata n. sp.', 18: 'Cymatosira coronata n. sp.', 19: 'Cymatosira coronata n. sp.', 20: 'Cymatosira coronata n. sp.', 21: 'Cymatosira coronata n. sp.', 22: 'Fragilaria voeringia n. sp.', 23: 'Fragilaria voeringia n. sp.', 24: 'Fragilaria voeringia n. sp.', 25: 'Cymatosira sp.', 26: 'Cymatosira sp.', 27: 'Cymatosira sp.', 28: 'Cymatosira fossilis n. sp.', 29: 'Cymatosira praecompacta n. sp.', 30: 'Cymatosira compacta n. sp.', 31: 'Cymatosira compacta n. sp.', 32: 'Cymatosira compacta n. sp.', 33: 'Cymatosira sp.', 34: 'Cymatosira sp.', 35: 'Cymatosira sp.', 42: 'Cymatosira ? sp.', 43: 'Cymatosira sp.', 44: 'Cymatosira sp.'},
  26: {1: 'Triceratium barbadense', 2: 'Triceratium barbadense', 3: 'Triceratium barbadense', 4: 'Triceratium barbadense', 5: 'Pseudotriceratium chenevieri', 6: 'Pseudotriceratium aff. chenevieri', 7: 'Triceratium acutangulum', 8: 'Pseudotriceratium aff. chenevieri', 9: 'Pseudotriceratium aff. chenevieri', 10: 'Triceratium sp. 1', 11: 'Triceratium sp. 1', 12: 'Triceratium latepes n. sp.'},
  27: {1: 'Triceratium sp. 1', 2: 'Triceratium cruciforme', 3: 'Triceratium tesselatum', 4: 'Pseudotriceratium aff. chenevieri', 5: 'Melosira sp.', 6: 'Coscinodiscus vigilans', 7: 'Triceratium sp. 3', 8: 'Coscinodiscus praenitidus n. sp.', 9: 'Melosira islandica', 10: 'Melosira islandica', 11: 'Cestodiscus muhinae', 12: 'Cestodiscus muhinae', 13: 'Pseudotriceratium aff. chenevieri', 14: 'Triceratium schulzii', 15: 'Triceratium schulzii'},
  28: {1: 'Asteromphalus oligocenicus n. sp.', 2: 'Asterolampra sp.', 3: 'Asterolampra punctifera', 4: 'Asterolampra punctifera', 5: 'Asterolampra sp.', 6: 'Asterolampra vulgaris', 7: 'Asterolampra vulgaris', 8: 'Asterolampra vulgaris', 9: 'Asterolampra praeacutiloba n. sp.', 10: 'Asterolampra praeacutiloba n. sp.', 11: 'Asterolampra praeacutiloba n. sp.', 12: 'Asterolampra vulgaris'},
  29: {1: 'Coscinodiscus oligocenicus', 2: 'Coscinodiscus oligocenicus', 3: 'Coscinodiscus tuberculatus var. atlantica', 4: 'Cestodiscus muhinae', 5: 'Coscinodiscus tuberculatus var. atlantica', 6: 'Coscinodiscus tuberculatus var. atlantica', 7: 'Melosira architecturalis', 8: 'Melosira architecturalis', 9: 'Trochosira coronata n. sp.', 10: 'Trochosira coronata n. sp.', 11: 'Trochosira coronata n. sp.', 12: 'Coscinodiscus tuberculatus var. atlantica', 13: 'Coscinodiscus tuberculatus var. atlantica'},
  30: {1: 'Stephanopyxis turris', 2: 'Stephanopyxis turris', 3: 'Stephanopyxis turris', 4: 'Stephanopyxis turris', 5: 'Stephanopyxis turris', 6: 'Stephanopyxis turris', 7: 'Stephanopyxis turris', 8: 'Stephanopyxis turris', 9: 'Stephanopyxis turris', 10: 'Stephanopyxis turris', 11: 'Stephanopyxis barbadensis', 12: 'Stephanopyxis sp.', 13: 'Stephanopyxis sp.', 14: 'Stephanopyxis turris', 15: 'Stephanopyxis barbadensis', 16: 'Stephanopyxis barbadensis?'},
  31: {1: 'Stephanopyxis turris var. arctica', 2: 'Stephanopyxis sp.', 3: 'Stephanopyxis grunowii', 4: 'Stephanopyxis aff. megapora', 5: 'Stephanopyxis spinosissima', 6: 'Stephanopyxis grossecellulata'},
  32: {1: 'Coscinodiscus asteromphalus var. princeps', 2: 'Coscinodiscus asteromphalus var. brightwellioides', 3: 'Coscinodiscus asteromphalus var. princeps', 4: 'Coscinodiscus sp. 2', 5: 'Coscinodiscus sp. 3', 6: 'Coscinodiscus sp.'},
  33: {1: 'Coscinodiscus aff. obscurus', 2: 'Coscinodiscus aff. occulus-iridis', 3: 'Coscinodiscus aff. argus', 4: 'Coscinodiscus aff. argus', 5: 'Coscinodiscus aff. radiatus', 6: 'Genus and species indet.'},
  34: {1: 'Coscinodiscus sp. 1', 2: 'Coscinodiscus asteromphalus', 3: 'Coscinodiscus asteromphalus', 4: 'Coscinodiscus occulus-iridis'},
  35: {1: 'Thalassiosira lusca n. sp.', 2: 'Thalassiosira lusca n. sp.', 3: 'Thalassiosira lusca n. sp.', 4: 'Thalassiosira dubiosa n. sp.', 5: 'Thalassiosira dubiosa n. sp.', 6: 'Thalassiosira dubiosa n. sp.', 7: 'Trochosira coronata n. sp.', 8: 'Trochosira coronata n. sp.', 9: 'Trochosira coronata n. sp.', 10: 'Trochosira coronata n. sp.', 11: 'Trochosira coronata n. sp.', 12: 'Trochosira coronata n. sp.', 13: 'Trochosira coronata n. sp.', 14: 'Melosira architecturalis', 15: 'Pterotheca sp.', 16: 'Pterotheca sp.', 17: 'Pterotheca sp.', 18: 'Pterotheca sp.', 19: 'Pterotheca sp.', 20: 'Trochosira coronata n. sp.', 21: 'Trochosira coronata n. sp.', 22: 'Coscinodiscus sp. 4', 23: 'Actinoptychus sp.', 24: 'Coscinodiscus praenitidus n. sp.', 25: 'Pseudostictodiscus picus', 26: 'Pseudostictodiscus picus', 27: 'Stictodiscus kittonianus', 28: 'Pseudostictodiscus picus'},
  36: {1: 'Thalassiosira mediaconvexa n. sp.', 2: 'Stictodiscus sp.', 3: 'Stictodiscus sp.', 4: 'Coscinodiscus aff. capensis', 5: 'Coscinodiscus praenitidus n. sp.', 6: 'Genus and species indet.', 7: 'Biddulphia sp.', 8: 'Coscinodiscus aff. capensis', 9: 'Pterotheca sp.', 10: 'Peponia barbadense', 11: 'Coscinodiscus oblongus', 12: 'Coscinodiscus oblongus', 13: 'Peponia barbadense'},
  37: {1: 'Goniothecium decoratum', 2: 'Goniothecium decoratum', 3: 'Goniothecium decoratum', 4: 'Goniothecium decoratum', 5: 'Goniothecium decoratum', 6: 'Goniothecium tenue var. structuralis', 7: 'Goniothecium tenue', 8: 'Goniothecium tenue var. structuralis', 9: 'Goniothecium tenue var. structuralis', 10: 'Goniothecium tenue', 11: 'Goniothecium decoratum', 12: 'Goniothecium decoratum', 13: 'Goniothecium decoratum', 14: 'Goniothecium decoratum', 15: 'Rutilaria epsilon', 16: 'Rutilaria areolata', 17: 'Stephanopyxis turris', 18: 'Stephanopyxis turris', 19: 'Stephanopyxis turris'},
  38: {1: 'Goniothecium loricatum n. sp.', 2: 'Chaetoceros sp.', 3: 'Pterotheca sp.', 4: 'Chaetoceros sp.', 5: 'Chaetoceros sp.', 6: 'Chaetoceros sp.', 7: 'Chaetoceros sp.', 8: 'Chaetoceros sp.', 9: 'Genus and species indet.', 10: 'Pterotheca reticulata', 11: 'Pterotheca reticulata', 12: 'Pterotheca reticulata', 13: 'Chaetoceros sp.', 14: 'Pterotheca reticulata', 15: 'Pterotheca reticulata', 16: 'Pterotheca reticulata', 17: 'Chaetoceros sp.', 18: 'Chaetoceros sp.', 19: 'Genus and species indet.', 20: 'Genus and species indet.', 21: 'Genus and species indet.', 22: 'Chaetoceros sp.'},
  39: {1: 'Stephanogonia sp. 1', 2: 'Stephanogonia sp. 1', 3: 'Genus and species indet.', 4: 'Stephanogonia sp.', 5: 'Pteriptera tetracladia', 6: 'Pteriptera tetracladia', 7: 'Pteriptera sp. 1', 8: 'Stephanogonia sp.', 9: 'Xanthiopyxis oblonga', 10: 'Xanthiopyxis oblonga', 11: 'Genus and species indet.'},
  40: {1: 'Xanthiopyxis ovalis', 2: 'Xanthiopyxis sp. A', 3: 'Xanthiopyxis sp. 1', 4: 'Xanthiopyxis papillosus', 5: 'Xanthiopyxis oblonga', 6: 'Xanthiopyxis sp.', 7: 'Xanthiopyxis sp. 1', 8: 'Xanthiopyxis sp.', 9: 'Chaetoceros sp.', 10: 'Liradiscus ovalis', 11: 'Xanthiopyxis papillosus', 12: 'Xanthiopyxis papillosus', 13: 'Xanthiopyxis sp.', 14: 'Xanthiopyxis sp.', 15: 'Xanthiopyxis globosa', 16: 'Genus and species indet.', 17: 'Xanthiopyxis globosa', 18: 'Hyalodiscus aff. szurdokpuespockiensis', 19: 'Hyalodiscus aff. szurdokpuespockiensis'},
  41: {1: 'Riedelia sp. 1', 2: 'Pyrgupyxis oligocaenica', 3: 'Pyrgupyxis oligocaenica', 4: 'Pterotheca spada', 5: 'Pterotheca spada', 6: 'Riedelia claviger', 7: 'Riedelia claviger', 8: 'Riedelia claviger', 9: 'Riedelia claviger', 10: 'Melosira goretzkii', 11: 'Rhizosolenia palliola n. sp.', 12: 'Pterotheca spada', 13: 'Pterotheca spada', 14: 'Rhizosolenia bergonii', 15: 'Monobrachia simplex n. sp.', 16: 'Monobrachia simplex n. sp.', 17: 'Rhizosolenia aff. minima', 18: 'Monobrachia simplex n. sp.', 19: 'Rhizosolenia massiva n. sp.', 20: 'Monobrachia simplex n. sp.'},
  42: {1: 'Riedelia tenuicornis n. comb.', 2: 'Monobrachia simplex', 3: 'Riedelia claviger', 4: 'Riedelia claviger', 5: 'Riedelia sp.', 6: 'Chaetoceros sp.', 7: 'Riedelia claviger', 8: 'Riedelia sp.', 9: 'Riedelia sp.', 10: 'Riedelia claviger', 11: 'Riedelia claviger', 12: 'Riedelia claviger', 13: 'Monobrachia unicornitus n. comb.', 14: 'Monobrachia unicornitus n. comb.', 15: 'Riedelia claviger'},
  43: {1: 'Pterotheca aculeifera', 2: 'Pterotheca aculeifera', 3: 'Pterotheca aculeifera', 4: 'Pterotheca aculeifera', 5: 'Pterotheca sp.', 6: 'Pterotheca sp.', 7: 'Pterotheca sp.', 8: 'Pterotheca sp.', 9: 'Hemiaulus pungens', 10: 'Hemiaulus curvatulus', 11: 'Hemiaulus curvatulus', 12: 'Pseudopyxilla carinifera', 13: 'Pterotheca sp.', 14: 'Pterotheca sp.', 15: 'Hemiaulus sp.', 16: 'Chasea ornata', 17: 'Pyrgupyxis oligocaenica', 18: 'Pyrgupyxis oligocaenica', 19: 'Pyrgupyxis oligocaenica', 20: 'Pyrgupyxis oligocaenica', 21: 'Pyrgupyxis oligocaenica', 22: 'Pyrgupyxis oligocaenica', 23: 'Pyrgupyxis aff. gracilis'},
  44: {1: 'Melosira goretzkii', 2: 'Pseudopyxilla rossica', 3: 'Pseudopyxilla baltica', 4: 'Pseudopyxilla rossica', 5: 'Pseudopyxilla rossica?', 6: 'Pseudopyxilla baltica', 7: 'Goniothecium coronatum n. sp.', 8: 'Pseudopyxilla sp.', 9: 'Pseudopyxilla baltica', 10: 'Goniothecium odontella var. danicum', 11: 'Goniothecium odontella var. danicum', 12: 'Pseudopyxilla directa', 13: 'Pseudopyxilla dubia', 14: 'Pseudopyxilla dubia'},
  45: {1: 'Genus and species indet.', 2: 'Stephanogonia sp.', 3: 'Stephanogonia sp.', 4: 'Hemiaulus hostilus', 5: 'Genus and species indet.', 6: 'Pterotheca reticulata', 7: 'Xanthiopyxis panduraeformis', 8: 'Xanthiopyxis sp.', 9: 'Xanthiopyxis sp.', 10: 'Xanthiopyxis sp.', 11: 'Genus and species indet.', 12: 'Genus and species indet.', 13: 'Genus and species indet.', 14: 'Genus and species indet.', 15: 'Genus and species indet.', 16: 'Genus and species indet.', 17: 'Xanthiopyxis sp.', 18: 'Synedra aff. ulna', 19: 'Synedra miocenica', 20: 'Synedra miocenica', 21: 'Synedra miocenica'},
 },
}


# **상자 순서 → Fig 번호.** `crop_plates.py --probe` 가 낸 대조 시트를 사람이
# 보고 적는다. `None` 은 그림이 아니다(제본 그림자·맞은편 쪽 글자).
# **기계가 번호를 읽게 하지 않는다** — 틀리면 예외가 안 나고 다른 종의 도판이 된다.
# **한 상자에 그림 둘이 닿아 있으면 자동 검출이 하나로 묶는다.** 그 자리는
# 자동 상자를 걷고(ASSIGN 에서 None) 사람이 잰 사각형을 따로 쓴다.
# 좌표는 `boxes()` 와 같은 자리(트림된 150dpi 이미지)다.
MANUAL_BOXES = {
    # 1991 Fenner 팔레오세 (P38 · 114 ch.6) — 감싸이거나 갈린 개체. 사각형이라 이웃이 들어온다
    ('1991_fenner_odp114_paleocene', 22): {1: (85, 150, 180, 580), 2: (180, 245, 285, 1105), 3: (255, 150, 410, 258), 4: (300, 150, 745, 975), 5: (475, 150, 1000, 1300), 6: (1135, 285, 1480, 1540), 7: (1225, 140, 1490, 420), 8: (85, 680, 165, 1060), 9: (695, 320, 1210, 775), 10: (95, 1135, 350, 1540), 11: (395, 765, 795, 1545), 12: (850, 725, 1145, 1540), 13: (1030, 520, 1205, 1340), 14: (1250, 570, 1380, 1240)},
    ('1991_fenner_odp114_paleocene', 23): {9: (1378, 120, 1450, 1550), 10: (870, 535, 980, 790)},
    ('1991_fenner_odp114_paleocene', 25): {1: (40, 180, 440, 935), 6: (245, 960, 380, 1225), 7: (1100, 880, 1290, 1240), 8: (40, 710, 580, 1590)},
    ('1991_fenner_odp114_paleocene', 26): {9: (985, 775, 1345, 1385)},
    ('1991_fenner_odp114_paleocene', 27): {4: (170, 110, 240, 1175), 11: (620, 690, 775, 1245)},
    ('1991_fenner_odp114_paleocene', 28): {1: (365, 160, 470, 650), 2: (495, 312, 585, 400), 3: (245, 160, 675, 850), 4: (700, 160, 1050, 655), 7: (770, 708, 965, 922), 8: (385, 900, 740, 1222), 9: (300, 845, 868, 1355)},
    ('1991_fenner_odp114_paleocene', 31): {5: (140, 740, 375, 968), 7: (488, 940, 782, 1255)},
    ('1991_fenner_odp114_paleocene', 32): {22: (1415, 872, 1485, 1000)},
    # 2003 Arney 외 — Plate P2 의 4~7 은 테두리 안에 모여 한 상자, P4 의 2 는 가시가 조각났다
    ('2003_arney_odp183_kerguelen_oligocene_miocene', 19): {4: (945, 465, 1155, 740), 5: (1155, 465, 1570, 648), 6: (980, 770, 1330, 1020), 7: (1415, 655, 1570, 1170)},
    ('2003_arney_odp183_kerguelen_oligocene_miocene', 21): {2: (834, 320, 1134, 804)},
    ("1992_lee_galmal_quaternary_flora", 9): {
        # PLATE 1 의 fig 12(사방으로 뻗은 것)와 fig 19(길쭉한 것)가 닿아서
        # grow=7 에서 한 상자가 됐다. grow=5 로 갈랐을 때의 상자를 그대로 썼다
        12: (116, 635, 224, 838),
        19: (118, 836, 244, 1335),
    },
    # Fig O 의 라벨(검은 동그라미)이 몸통과 흰 틈으로 떨어져 있어 자동 검출이
    # 둘로 쪼갰다(상자 15 = 몸통, 16 = 라벨). 둘을 합친 사각형을 손으로 썼다
    ("2017_yun_ulleung_basin", 13): {
        "O": (149, 913, 620, 1100),
    },
    # **31개 전부 손으로 쟀다** — 그림 크기가 30x150 부터 300x500 까지 널뛰고
    # (원판 사진 + 선그림 혼재), 촘촘히 붙어 있어 한 팽창값으로는 어떤
    # 그림은 안 갈리고 어떤 그림은 속의 성긴 무늬 때문에 조각나 버렸다
    # (`--probe` 로 몇 번을 돌려도 31 과 안 맞았다). 자동 검출을 아예
    # 안 쓰고(`ASSIGN` 을 전부 `None` 으로 둔다) 격자 눈금을 그은 사본에
    # 대고 1489×2071 원본 좌표를 하나씩 읽었다.
    ("1994_lee_namyangman_tidal_flat", 12): {
        1: (225, 388, 427, 595), 2: (485, 388, 657, 595),
        3: (730, 390, 940, 605), 4: (1000, 390, 1255, 645),
        5: (210, 655, 443, 898), 6: (452, 685, 745, 898),
        7: (760, 620, 900, 865), 8: (925, 675, 1080, 805),
        9: (1105, 675, 1270, 805), 10: (218, 940, 388, 1108),
        11: (420, 940, 600, 1108), 12: (628, 895, 898, 1108),
        13: (928, 883, 1078, 1028), 14: (1095, 855, 1265, 1030),
        15: (215, 1145, 365, 1395), 16: (420, 1125, 560, 1310),
        17: (630, 1105, 895, 1370), 18: (915, 1050, 990, 1370),
        19: (1010, 1065, 1255, 1315), 20: (215, 1395, 265, 1810),
        21: (290, 1420, 365, 1810), 22: (425, 1265, 475, 1510),
        23: (425, 1530, 475, 1810), 24: (525, 1365, 615, 1622),
        25: (510, 1365, 610, 1622), 26: (635, 1395, 755, 1615),
        27: (950, 1395, 1065, 1530), 28: (515, 1645, 675, 1815),
        29: (730, 1655, 885, 1815), 30: (950, 1590, 1065, 1820),
        31: (1065, 1350, 1250, 1840),
    },
    # 1993 남해 — 1994 만큼 빽빽하진 않지만 `--probe` 가 26개(그림 20개보다
    # 많다 — 번호 활자·스캔 잡티가 조각으로 잡혔다)를 냈고 그마저 몇 개는
    # 서로 다른 그림이 한 상자로 묶여 있었다. 손으로 재는 쪽이 더 빨랐다
    ("1993_bae_lee_south_sea_surface", 13): {
        1: (205, 440, 610, 810), 2: (640, 435, 1015, 805),
        3: (1045, 445, 1270, 660), 4: (195, 860, 470, 1095),
        5: (505, 820, 720, 1035), 6: (755, 840, 950, 1035),
        7: (965, 720, 1270, 1020), 8: (225, 1140, 450, 1340),
        9: (460, 1065, 710, 1310), 10: (725, 1060, 970, 1275),
        11: (985, 1050, 1175, 1265), 12: (210, 1340, 420, 1610),
        13: (460, 1315, 705, 1590), 14: (760, 1315, 950, 1520),
        15: (210, 1615, 365, 1870), 16: (405, 1595, 615, 1870),
        17: (660, 1575, 870, 1870), 18: (895, 1520, 980, 1800),
        19: (1040, 1305, 1110, 1790), 20: (1175, 1045, 1240, 1795),
    },
    ("1993_bae_lee_south_sea_surface", 15): {
        1: (210, 415, 490, 715), 2: (540, 400, 895, 750),
        3: (915, 415, 1280, 755), 4: (220, 755, 370, 1015),
        5: (410, 760, 590, 945), 6: (660, 800, 785, 1060),
        7: (855, 770, 945, 1130), 8: (1000, 745, 1280, 1000),
        9: (225, 1015, 365, 1215), 10: (410, 1100, 495, 1215),
        11: (520, 1100, 620, 1200), 12: (195, 1270, 495, 1565),
        13: (530, 1250, 710, 1550), 14: (755, 1195, 950, 1540),
        15: (1015, 1160, 1240, 1360), 16: (975, 1400, 1240, 1560),
        17: (195, 1600, 465, 1815), 18: (500, 1600, 755, 1835),
        19: (780, 1615, 970, 1820), 20: (1000, 1600, 1235, 1825),
    },
    # 2001 브랜스필드 — **검은 바탕**이라 자동 검출과 아예 안 맞는다.
    # `boxes()` 는 "짙은 화소 = 그림" 으로 본다(`thr` 아래가 그림) — 이
    # 도판은 배경이 검고 그림이 밝아 반대다. 판마다 갈 것도 없이 손으로 쟀다
    ("2001_park_bransfield_paleoenv", 10): {
        1: (210, 315, 500, 630), 2: (550, 325, 810, 590),
        3: (840, 335, 1055, 490), 4: (1065, 335, 1250, 610),
        5: (235, 680, 410, 940), 6: (430, 625, 545, 870),
        7: (585, 620, 810, 935), 8: (855, 535, 1000, 690),
        9: (830, 740, 1055, 980), 10: (1130, 610, 1205, 840),
        11: (1085, 900, 1300, 1015), 12: (240, 995, 445, 1230),
        13: (420, 900, 610, 1040), 14: (640, 900, 810, 1060),
        15: (865, 1015, 1040, 1190), 16: (1105, 1115, 1300, 1290),
        17: (215, 1240, 450, 1450), 18: (510, 1090, 600, 1170),
        19: (500, 1230, 610, 1360), 20: (445, 1365, 610, 1585),
        21: (705, 1080, 770, 1410), 22: (805, 1360, 895, 1500),
        23: (965, 1250, 1090, 1410), 24: (975, 1395, 1135, 1585),
        25: (1150, 1295, 1300, 1610), 26: (245, 1500, 410, 1860),
        27: (450, 1575, 560, 1860), 28: (600, 1515, 695, 1860),
        29: (715, 1415, 770, 1860), 30: (805, 1500, 895, 1860),
        31: (950, 1630, 1045, 1860), 32: (1110, 1615, 1280, 1860),
    },
    ("2001_park_bransfield_paleoenv", 12): {
        1: (200, 315, 560, 675), 2: (590, 315, 930, 675),
        3: (975, 325, 1290, 645), 4: (200, 730, 560, 1030),
        5: (590, 725, 930, 1040), 6: (975, 725, 1290, 1085),
        7: (245, 1125, 305, 1685), 8: (345, 1195, 440, 1670),
        9: (545, 1220, 620, 1650), 10: (700, 1175, 770, 1680),
        11: (840, 1210, 915, 1670), 12: (995, 1285, 1065, 1660),
        13: (1120, 1120, 1255, 1685),
    },
    # 1975 포항·감포 — 선그림이라 대비는 옅지만 도판마다 여백이 넉넉해
    # 자동 검출을 먼저 시도했다. 그런데 흐린 그림(Fig 1·2·4·5) 속의
    # 성긴 무늬가 조각나 13개(그림 12개인데)로 갈렸다 — 손으로 다시 쟀다
    ("1975_lee_pohang_gampo_neogene", 13): {
        1: (145, 300, 415, 595), 2: (480, 265, 800, 620),
        3: (840, 295, 1175, 710), 4: (115, 640, 420, 945),
        5: (400, 700, 890, 1230), 6: (925, 770, 1190, 1010),
        7: (165, 1015, 430, 1270), 8: (600, 1270, 750, 1420),
        9: (985, 1150, 1190, 1300), 10: (115, 1365, 495, 1680),
        11: (590, 1525, 820, 1680), 12: (915, 1350, 1205, 1610),
    },
    # Plate II — 9·10·11 은 처음에 잘못 재서(옆 그림 자리를 베꼈다) 원본을
    # 다시 대조해 바로잡았다 — 9(굵은 침상)·10(그 옆의 아주 흐린 침상,
    # 거의 안 보인다)·11(원형 무늬 있는 타원)이 서로 다른 상자다
    ("1975_lee_pohang_gampo_neogene", 14): {
        1: (195, 305, 495, 485), 2: (590, 315, 820, 530),
        3: (915, 315, 1185, 580), 4: (190, 565, 410, 1040),
        5: (435, 590, 635, 795), 6: (480, 825, 600, 1060),
        7: (665, 675, 855, 990), 8: (900, 690, 1170, 950),
        9: (170, 1045, 295, 1670), 10: (370, 1480, 425, 1660),
        11: (385, 1060, 470, 1395), 12: (565, 1090, 665, 1320),
        13: (775, 1055, 870, 1370), 14: (940, 1065, 1040, 1350),
        15: (535, 1415, 820, 1540), 16: (535, 1575, 830, 1680),
        17: (890, 1395, 1160, 1680),
    },
    # 1986 남한 신제3기 — 세 판 다 자동 검출이 안 먹혔다(그림 27·22·18개가
    # 44개 이상으로 쪼개졌다). 4사분면으로 나눠 격자 사본에 대고 잰 뒤
    # 겹침 검사(모든 쌍의 상자 겹침 넓이)로 전사 실수를 걸렀다 — 172·173
    # 에서 당한 것과 같은 실수를 이번엔 짚기 전에 코드로 잡았다
    ("1986_lee_se_korea_neogene", 10): {
        1: (130, 215, 500, 605), 2: (730, 215, 960, 600),
        3: (985, 225, 1365, 600), 4: (95, 655, 455, 1005),
        5: (490, 625, 710, 830), 6: (795, 640, 990, 830),
        7: (1020, 620, 1365, 950), 8: (140, 1050, 440, 1310),
        9: (425, 950, 635, 1110), 10: (650, 950, 865, 1140),
        11: (880, 890, 1045, 1055), 12: (160, 1390, 380, 1590),
        13: (400, 1300, 570, 1445), 14: (570, 1165, 780, 1400),
        15: (835, 1095, 1060, 1300), 16: (1075, 1030, 1325, 1245),
        17: (565, 1445, 780, 1590), 18: (835, 1390, 1030, 1540),
        19: (1055, 1320, 1220, 1505), 20: (150, 1610, 420, 1850),
        21: (405, 1500, 570, 1850), 22: (630, 1630, 710, 1850),
        23: (730, 1600, 820, 1850), 24: (860, 1575, 925, 1850),
        25: (980, 1565, 1050, 1850), 26: (1095, 1530, 1185, 1850),
        27: (1250, 1275, 1295, 1850),
    },
    ("1986_lee_se_korea_neogene", 14): {
        1: (115, 240, 490, 600), 2: (510, 260, 760, 495),
        3: (795, 240, 1080, 545), 4: (1110, 255, 1340, 480),
        5: (200, 640, 460, 950), 6: (470, 550, 760, 810),
        7: (795, 610, 1010, 810), 8: (1035, 540, 1365, 880),
        9: (145, 1000, 475, 1340), 10: (450, 910, 780, 1210),
        11: (810, 895, 1030, 1110), 12: (1065, 950, 1360, 1220),
        13: (175, 1400, 410, 1610), 14: (470, 1275, 700, 1470),
        15: (700, 1240, 1070, 1510), 16: (1095, 1215, 1360, 1510),
        17: (480, 1520, 740, 1650), 18: (875, 1525, 955, 1660),
        19: (165, 1685, 570, 1850), 20: (730, 1685, 945, 1850),
        21: (1030, 1530, 1110, 1850), 22: (1195, 1570, 1275, 1800),
    },
    ("1986_lee_se_korea_neogene", 18): {
        1: (145, 240, 525, 770), 2: (605, 295, 780, 710),
        3: (925, 240, 1225, 610), 4: (150, 820, 470, 1090),
        5: (480, 680, 685, 1020), 6: (730, 700, 870, 1100),
        7: (875, 725, 1325, 860), 8: (940, 920, 1290, 1100),
        9: (225, 1180, 370, 1460), 10: (445, 1095, 590, 1485),
        11: (640, 1140, 775, 1430), 12: (820, 1165, 890, 1365),
        13: (225, 1520, 445, 1800), 14: (530, 1515, 620, 1830),
        15: (730, 1390, 800, 1850), 16: (890, 1390, 965, 1850),
        17: (1025, 1320, 1115, 1820), 18: (1175, 1260, 1280, 1820),
    },
    # 1996 브랜스필드 Plate 4 — 24개 다 손으로 쟀다(자동은 24개가 28개로
    # 쪼개졌다). fig7 을 처음에 fig13 자리까지 늘려 잡아 겹쳤었다 — 겹침
    # 검사(174 의 방법)로 잡고 실제 크기(뭉친 성게가시 모양, 작다)로 고쳤다
    ("1996_lee_bransfield_cores", 17): {
        1: (205, 405, 505, 730), 2: (585, 395, 920, 720),
        3: (950, 390, 1300, 710), 4: (195, 780, 470, 1040),
        5: (510, 775, 740, 1015), 6: (765, 775, 950, 985),
        7: (745, 1020, 920, 1205), 8: (980, 775, 1300, 1040),
        9: (210, 1095, 270, 1425), 10: (320, 1095, 395, 1420),
        11: (440, 1060, 540, 1425), 12: (610, 1045, 690, 1400),
        13: (740, 1210, 810, 1425), 14: (885, 1175, 955, 1425),
        15: (1025, 1130, 1115, 1425), 16: (1165, 1130, 1250, 1425),
        17: (210, 1445, 600, 1860), 18: (630, 1540, 705, 1860),
        19: (745, 1465, 835, 1660), 20: (875, 1445, 960, 1660),
        21: (745, 1700, 835, 1860), 22: (875, 1690, 960, 1860),
        23: (990, 1625, 1150, 1860), 24: (1170, 1400, 1250, 1860),
    },
    # Plate 5 — 검은 바탕 SEM(2001 과 같은 사정 — 자동 검출 전제가 안
    # 맞는다). 여백이 넉넉해 12개를 손으로 재는 것이 더 빨랐다
    ("1996_lee_bransfield_cores", 19): {
        1: (210, 410, 570, 785), 2: (600, 410, 870, 785),
        3: (900, 405, 1250, 695), 4: (210, 810, 570, 1190),
        5: (600, 810, 920, 1125), 6: (980, 750, 1250, 1190),
        7: (210, 1225, 600, 1450), 8: (210, 1475, 600, 1855),
        9: (625, 1325, 800, 1855), 10: (825, 1325, 940, 1855),
        11: (965, 1375, 1085, 1855), 12: (1140, 1220, 1250, 1855),
    },
    # 1991 연일층군 — 판 다섯 다 자동 검출 결과를 안 쓴다(177). 눈으로 격자를
    # 대고 재서 좌표를 직접 짚었다 — Plate III~V 는 그림이 촘촘히 붙어 있어
    # 자동 상자가 온전한 그림 하나를 못 짚는 경우가 많았다(옆 그림과 합쳐지거나
    # 여러 조각으로 쪼개짐). Plate II 만 자동 검출을 대부분 그대로 쓴다(ASSIGN
    # 참고) — fig6 하나만 대비가 낮아 자동이 놓쳐 여기 손으로 보탰다
    ("1991_lee_yeonil_biostratigraphy", 15): {
        1: (140, 250, 460, 545), 2: (505, 290, 765, 545),
        3: (835, 255, 1293, 709), 4: (135, 560, 475, 1010),
        5: (480, 560, 915, 1015), 6: (135, 995, 470, 1315),
        7: (450, 955, 595, 1080), 8: (475, 1080, 750, 1305),
        9: (700, 1015, 910, 1175), 10: (915, 695, 1355, 1125),
        11: (135, 1295, 395, 1525), 12: (385, 1315, 610, 1535),
        13: (640, 1295, 890, 1525), 14: (865, 1155, 1060, 1310),
        15: (890, 1340, 1020, 1475), 16: (1080, 1175, 1315, 1425),
        17: (135, 1580, 465, 1855), 18: (495, 1560, 860, 1855),
        19: (920, 1485, 1355, 1855),
    },
    ("1991_lee_yeonil_biostratigraphy", 17): {
        6: (710, 550, 965, 805),
    },
    ("1991_lee_yeonil_biostratigraphy", 19): {
        1: (125, 205, 465, 610), 2: (475, 205, 775, 615),
        3: (795, 205, 1055, 585), 4: (1095, 190, 1305, 660),
        5: (135, 615, 395, 1090), 6: (400, 615, 640, 1085),
        7: (640, 585, 860, 1090), 8: (865, 590, 1080, 1055),
        9: (1100, 685, 1285, 900), 10: (135, 1085, 665, 1305),
        11: (115, 1295, 640, 1515), 12: (710, 1135, 965, 1280),
        13: (605, 1285, 1005, 1425), 14: (620, 1415, 1020, 1565),
        15: (190, 1590, 570, 1785), 16: (620, 1590, 1015, 1785),
        17: (1045, 1050, 1185, 1815), 18: (1190, 900, 1305, 1800),
    },
    ("1991_lee_yeonil_biostratigraphy", 21): {
        1: (135, 220, 330, 405), 2: (315, 205, 835, 445),
        3: (830, 215, 1110, 490), 4: (1100, 220, 1190, 755),
        5: (175, 320, 285, 915), 6: (260, 420, 535, 570),
        7: (280, 565, 500, 680), 8: (565, 520, 610, 715),
        9: (655, 480, 760, 1015), 10: (800, 440, 900, 750),
        11: (905, 525, 1135, 685), 12: (415, 740, 520, 935),
        13: (555, 775, 605, 1010), 14: (477, 1050, 550, 1353),
        15: (173, 1083, 270, 1357), 16: (280, 1057, 357, 1270),
        17: (387, 1100, 460, 1250), 18: (720, 710, 845, 1010),
        19: (890, 755, 975, 1020), 20: (903, 1050, 977, 1197),
        21: (993, 1050, 1077, 1290), 22: (570, 1083, 643, 1410),
        23: (673, 1100, 767, 1363), 24: (783, 1093, 867, 1383),
        25: (818, 1485, 885, 1612), 26: (817, 1383, 887, 1478),
        27: (907, 1370, 967, 1677), 28: (990, 1370, 1080, 1723),
        29: (200, 1395, 590, 1815), 30: (555, 1478, 850, 1805),
        31: (1220, 1050, 1310, 1350), 32: (1103, 1237, 1313, 1737),
    },
    ("1991_lee_yeonil_biostratigraphy", 23): {
        1: (117, 207, 373, 593), 2: (400, 180, 533, 447),
        3: (567, 180, 767, 460), 4: (125, 680, 380, 970),
        5: (373, 467, 587, 760), 6: (613, 513, 787, 713),
        7: (600, 713, 813, 927), 8: (380, 767, 580, 1000),
        9: (560, 1115, 695, 1250), 10: (665, 1045, 815, 1210),
        11: (395, 1095, 540, 1230), 12: (395, 1260, 545, 1400),
        13: (105, 1185, 365, 1430), 14: (570, 1250, 725, 1470),
        15: (673, 1237, 820, 1463), 16: (827, 1190, 980, 1437),
        17: (1000, 1150, 1180, 1437), 18: (117, 1417, 327, 1717),
        19: (337, 1370, 513, 1703), 20: (533, 1370, 650, 1723),
        21: (693, 1450, 860, 1737), 22: (867, 1417, 960, 1710),
        23: (963, 1463, 1173, 1737), 24: (895, 197, 1100, 423),
        25: (1120, 197, 1330, 393), 26: (895, 505, 1068, 705),
        27: (1090, 440, 1330, 673), 28: (780, 647, 1033, 873),
        29: (1080, 613, 1320, 847), 30: (950, 950, 1073, 1127),
        31: (1083, 900, 1307, 1117), 32: (720, 1130, 843, 1270),
        33: (1115, 1330, 1310, 1600),
    },
    # 2002 Censarek — **자동 검출이 이 논문에서는 먹혔다**(207). 1비트 스캔이라
    # 배경이 순백이고 그림끼리 떨어져 있어 상자 수가 그림 수와 거의 맞았다
    # (9/8·42/39·28/27·14/12·16/15 — 더 잡힌 것은 머리줄과 짝 그림이다).
    # 손으로 보탠 것은 둘뿐: Plate 2 fig3(작고 옅어 문턱을 못 넘었다)과 **한
    # 그림이 두 판인 자리**(초점을 달리한 같은 개체 — Plate 2 의 12·33·34,
    # Plate 4 의 7). 자동 상자가 판마다 하나씩 잡혀 `ASSIGN` 에서 `None` 으로
    # 걷고 여기서 둘을 합친 상자 하나로 자른다(한 그림 = 파일 하나)
    ("2002_censarek_so_miocene_thesis", 75): {
        3: (355, 553, 393, 637),
        12: (973, 529, 1138, 743),
        33: (291, 1555, 392, 1831),
        34: (435, 1602, 540, 1830),
    },
    ("2002_censarek_so_miocene_thesis", 79): {
        7: (243, 1193, 696, 1422),
    },
 # 1977 Fenner (P38 C) — 맞닿은 그림이 한 상자로 붙은 자리를 손으로 갈랐다
    ("1977_fenner_dsdp39_atlantic", 75): {4: (144, 935, 717, 1512), 5: (144, 1525, 625, 2002)},
    ("1977_fenner_dsdp39_atlantic", 79): {2: (794, 174, 941, 320)},
    ("1977_fenner_dsdp39_atlantic", 87): {9: (1345, 1445, 1442, 1800), 5: (1215, 1785, 1442, 2012)},
    ("1977_fenner_dsdp39_atlantic", 89): {8: (480, 1040, 958, 1345), 3: (955, 953, 1428, 1579)},
    ("1977_fenner_dsdp39_atlantic", 91): {5: (140, 695, 561, 1112), 6: (140, 1122, 500, 1485), 19: (832, 1086, 1098, 1345), 16: (875, 1348, 1200, 1672), 11: (1262, 1459, 1469, 1652), 18: (1014, 1662, 1469, 1997)},
    ("1977_fenner_dsdp39_atlantic", 93): {18: (126, 620, 423, 1430), 7: (126, 1438, 489, 2040), 19: (425, 627, 572, 1068), 2: (430, 1072, 605, 1512), 4: (497, 1490, 795, 2046)},
    ("1977_fenner_dsdp39_atlantic", 95): {12: (630, 1197, 865, 1432), 11: (140, 1420, 1009, 2025)},
    ("1977_fenner_dsdp39_atlantic", 97): {15: (799, 1335, 958, 1758), 16: (928, 1598, 1081, 2012)},
    ("1977_fenner_dsdp39_atlantic", 99): {2: (135, 180, 432, 1442), 3: (275, 180, 661, 1328)},
    ("1977_fenner_dsdp39_atlantic", 103): {3: (149, 1227, 379, 1388), 16: (640, 1700, 1446, 2046)},
    ("1977_fenner_dsdp39_atlantic", 109): {5: (690, 167, 1151, 772), 15: (688, 772, 1151, 2025)},
    ("1977_fenner_dsdp39_atlantic", 115): {4: (890, 556, 970, 880), 7: (750, 842, 1109, 1247)},
    ("1977_fenner_dsdp39_atlantic", 119): {26: (730, 1765, 915, 1925), 30: (711, 1925, 1034, 2045)},
    ("1977_fenner_dsdp39_atlantic", 121): {8: (1106, 775, 1223, 1114)},
    ("1977_fenner_dsdp39_atlantic", 123): {2: (655, 178, 805, 1153), 13: (622, 782, 688, 1142), 20: (661, 1143, 770, 1532), 27: (661, 1510, 912, 2049), 28: (958, 1404, 1210, 2023), 29: (1203, 1404, 1462, 2023)},
    ("1977_fenner_dsdp39_atlantic", 129): {2: (436, 169, 704, 890), 12: (381, 905, 814, 1100), 6: (1036, 707, 1205, 810), 7: (1076, 818, 1218, 1079), 8: (1245, 735, 1457, 1085), 19: (1245, 1092, 1457, 1523)},
    ("1977_fenner_dsdp39_atlantic", 133): {10: (148, 586, 430, 1052), 16: (143, 1014, 811, 2017), 17: (790, 1140, 1145, 2017), 12: (630, 680, 850, 768), 14: (630, 790, 851, 1076)},
}

# 1976 Fenner·Schrader·Wienigk (DSDP 35 부록 III) — 스캔 낱장, 그림이 붙은 자리가 많다 — 붙거나 조각나 손으로 잰 상자(200 dpi · margin 없음)
MANUAL_BOXES.update({
    ("1976_fenner_dsdp35_plankton_southpacific", 31): {17: (130, 750, 266, 1530), 31: (130, 1530, 266, 1949)},
    ("1976_fenner_dsdp35_plankton_southpacific", 33): {'11a': (1292, 310, 1352, 411), 18: (1268, 414, 1364, 1430)},
    ("1976_fenner_dsdp35_plankton_southpacific", 35): {4: (435, 165, 583, 748), 16: (429, 748, 583, 1694), 5: (600, 220, 735, 754), 11: (1336, 163, 1441, 468), 12: (1336, 468, 1441, 704), 15: (330, 853, 424, 1612), 17: (600, 985, 666, 1738), 18: (693, 946, 781, 1848), 19: (809, 952, 869, 1826), 20: (893, 809, 968, 1881), 21: (990, 721, 1072, 1925), 22: (1076, 715, 1150, 1947), 25: (1326, 814, 1380, 1931), 26: (1380, 704, 1436, 1986)},
    ("1976_fenner_dsdp35_plankton_southpacific", 37): {1: (182, 165, 253, 1028), 2: (255, 204, 288, 957)},
    ("1976_fenner_dsdp35_plankton_southpacific", 39): {1: (148, 143, 354, 1397), 2: (354, 154, 1138, 963), 3: (1155, 160, 1480, 495), 4: (1103, 495, 1496, 908), 5: (1111, 908, 1496, 1314), 6: (715, 946, 1040, 1282)},
    ("1976_fenner_dsdp35_plankton_southpacific", 41): {1: (165, 165, 897, 946), 2: (897, 165, 1458, 759), 4: (638, 913, 1010, 1304), 10: (765, 1282, 1010, 1551), 14: (179, 1661, 440, 1958), 13: (440, 1661, 704, 1958)},
    ("1976_fenner_dsdp35_plankton_southpacific", 43): {2: (671, 165, 1166, 671), 3: (1216, 165, 1430, 402), 4: (1177, 398, 1430, 666), 5: (1194, 660, 1430, 904), 11: (1160, 902, 1430, 1166), 12: (1072, 1166, 1430, 1529), 13: (1023, 1529, 1436, 1964), 6: (603, 649, 1067, 1138)},
    ("1976_fenner_dsdp35_plankton_southpacific", 45): {6: (556, 649, 1113, 1248), 7: (1062, 974, 1414, 1364), 10: (792, 1336, 1089, 1672), 11: (1103, 1348, 1408, 1678), 12: (163, 1557, 350, 1760), 13: (163, 1760, 319, 1931), 15: (517, 1529, 812, 1980), 16: (836, 1667, 1116, 1975), 17: (1128, 1672, 1414, 1980)},
    ("1976_fenner_dsdp35_plankton_southpacific", 47): {18: (603, 1084, 877, 1380), 16: (123, 1100, 350, 1380), 17: (350, 1100, 600, 1380), 19: (877, 1084, 1153, 1380), 20: (1155, 1062, 1450, 1386), 22: (479, 1358, 644, 1557), 23: (658, 1364, 814, 1557), 24: (831, 1364, 974, 1546), 25: (1058, 1375, 1219, 1568), 33: (1223, 1364, 1443, 1606), 27: (860, 1518, 1089, 1766), 31: (878, 1755, 1084, 1986), 32: (1065, 1579, 1450, 1986), 29: (402, 1722, 632, 1986), 30: (632, 1722, 875, 1986)},
    ("1976_fenner_dsdp35_plankton_southpacific", 49): {6: (147, 1090, 739, 1987), 5: (814, 697, 1434, 1323), 7: (814, 1323, 1434, 1943)},
    ("1976_fenner_dsdp35_plankton_southpacific", 51): {9: (940, 664, 1170, 929), 15: (1277, 874, 1421, 1493), 16: (155, 1421, 422, 1980)},
    ("1976_fenner_dsdp35_plankton_southpacific", 53): {1: (152, 204, 759, 853), 2: (695, 207, 1100, 644), 3: (1094, 207, 1417, 566), 5: (695, 649, 1056, 1050), 6: (1032, 616, 1422, 1050)},
    ("1976_fenner_dsdp35_plankton_southpacific", 55): {6: (1003, 215, 1113, 1040), 7: (1133, 187, 1252, 1040), 8: (1276, 187, 1414, 1067)},
    ("1976_fenner_dsdp35_plankton_southpacific", 57): {6: (144, 1144, 282, 1978)},
})

# P38 · DSDP 35 부록 IV (Hajós 1976). Plate 25 의 15~19 는 규조가 아니라 버린다 — 붙거나 조각나 손으로 잰 상자(200 dpi · margin 없음)
MANUAL_BOXES.update({
    ("1976_hajos_dsdp35_tasman_eocene", 23): {9: (833, 1321, 1487, 2031)},
    ("1976_hajos_dsdp35_tasman_eocene", 25): {10: (968, 897, 1480, 1414), 11: (968, 1425, 1480, 1936)},
    ("1976_hajos_dsdp35_tasman_eocene", 35): {5: (94, 1554, 810, 1965)},
    ("1976_hajos_dsdp35_tasman_eocene", 49): {6: (996, 198, 1116, 468), 7: (996, 475, 1116, 748)},
    ("1976_hajos_dsdp35_tasman_eocene", 51): {1: (105, 178, 488, 435), 3: (105, 438, 666, 1010)},
    ("1976_hajos_dsdp35_tasman_eocene", 67): {10: (664, 627, 799, 944), 12: (664, 944, 799, 1279)},
})

# 1991 Fryxell (P38 · 119 ch.36) — SEM 판, 전부 손 상자. 좌표는 200 dpi ·
# margin 0,0.07,0,<아래> 로 트림한 이미지 위다. 맞닿은 변은 pad(40)만큼 안으로
# 들여 잡았다. Plate 2 의 2B 는 1·2A·3 위에 얹힌 오린 사진이라 사각형에 이웃이 든다
MANUAL_BOXES.update({
    ("1991_fryxell_odp119_eucampia", 8): {1: (150, 145, 580, 795), '2a': (640, 145, 1090, 795), 3: (1150, 145, 1540, 795),
                 4: (150, 855, 775, 1525), '2b': (835, 855, 1540, 1525)},
    ("1991_fryxell_odp119_eucampia", 9): {1: (120, 130, 740, 800), '2a': (790, 130, 1490, 800), '2b': (460, 520, 1150, 1000),
                 3: (120, 830, 700, 1490), 4: (750, 960, 1490, 1490)},
    ("1991_fryxell_odp119_eucampia", 10): {1: (220, 125, 830, 890), 2: (885, 125, 1490, 890), 3: (210, 925, 605, 1500),
                  4: (650, 925, 880, 1500), 5: (925, 925, 1490, 1500)},
    ("1991_fryxell_odp119_eucampia", 11): {1: (140, 130, 770, 440), 3: (140, 470, 770, 920), 4: (140, 955, 770, 1525),
                  2: (800, 130, 1455, 790), 5: (800, 815, 1455, 1525)},
})

ASSIGN = {
 ("1936_skvortzov_ampen_neogene", 41): [
   None, 1, 2, 3, 5, 6, 4, 7, 8, 10, 11, 9, 14, 15, 13, 17, 18, 16, 20, 19,
   21, 22, 23, 24, 26, 29, 25, 28, 27, 30, 36, 37, 35, 34, 31, 33, 32, None],
 ("1936_skvortzov_ampen_neogene", 44): [
   None, 1, 2, 3, 4, 5, 9, 10, 11, 6, 8, 7, 12, 13, 18, 15, 14, 17, 19, 16, None],
 ("1936_skvortzov_ampen_neogene", 47): [1, 2, 3, 4, 5, 8, 6, 7, 10, 11, 12, 9, None],
 ("1936_skvortzov_ampen_neogene", 50): [2, 4, 5, 1, 3, 9, 8, 6, 7, 11, 10, None],
 # 1993 — 사진 타일이라 상자가 깨끗하다. 셋 다 그림 수와 상자 수가 맞았다
 ("1993_lee_chaetoceros_yeonil", 12): [
   1, 2, 3, 4, 6, 7, 8, 9, 5, 13, 11, 12, 10, 15, 14, 20, 16, 17, 18, 19,
   22, 21, 23, 24],
 ("1993_lee_chaetoceros_yeonil", 16): [
   1, 2, 3, 4, 5, 7, 8, 12, 9, 10, 11, 17, 13, 14, 15, 16, 18, 19, 20, 24,
   21, 22, 23, 28, 26, 27, 25],
 ("1993_lee_chaetoceros_yeonil", 24): [
   1, 2, 3, 10, 7, 4, 5, 9, 8, 6, 11, 12, 13, 14, 15, 16, 17, 20, 21, 18,
   19, 25, 22, 23, 24, 26, 27, 28, 29],
 # 1992 철원 — PLATE 1(p9). **fig 12·19 는 여기 없다** — 상자가 닿아서
 # `MANUAL_BOXES` 로 따로 잘랐다. 상자 17(가느다란 조각)은 어느 번호인지
 # 원문만으로 못 정해 `UNCROPPED` 로 넘긴다
 ("1992_lee_galmal_quaternary_flora", 9): [
   None, 1, 2, 3, 5, 6, 7, 14, 4, 8, 11, 9, 10, None, 13, 16, None, 17, 18,
   23, 15, 20, 21, 22],
 # PLATE 2(p13). **title 상자가 없다** — 목록이 1번 그림부터 시작한다.
 # idx11·25 는 그림이 아니다(fig10 목 부분의 조각 · 눈금자)
 ("1992_lee_galmal_quaternary_flora", 13): [
   1, 2, 3, 4, 5, 6, 7, 18, 9, 10, None, 8, 11, 12, 13, 14, 17, 15, 21, 16,
   23, 24, 22, 19, None, 20],
 # PLATE 3(p17). idx7 은 눈금자(폭 10px) — 그림이 아니다
 ("1992_lee_galmal_quaternary_flora", 17): [
   1, 2, 3, 4, 5, 6, None, 8, 10, 7, 11, 12, 23, 9, 17, 18, 19, 15, 14, 20,
   13, 21, 22, 16],
 # PLATE 4(p19) — 그림이 9개뿐이라 한 장씩 크다. idx10 은 눈금자, idx11·12 는
 # fig6·1 의 인쇄 번호 잉크가 valve 와 안 붙어서 따로 상자가 됐다 — 그림이 아니다
 ("1992_lee_galmal_quaternary_flora", 19): [
   1, 2, 5, 3, 4, 6, 7, 8, 9, None, None, None],
 # 1985 Plate 3(p22). "1a"·"1b" 는 한 그림의 두 부분 라벨이다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 22): [
   "1a", "1b", 2, 3, 4, 6, 5, 10, 7, 8, 9, 11],
 # Plate 1(p20). **번호 없는 동반 사진이 있다** — 인쇄된 숫자는 앵커 하나뿐이고
 # 옆에 붙은 사진은 번호가 안 찍힌다. 종 경계(1,2=ikebei · 3~8=kanayae ·
 # 9=nicobarica · 10~12=punctata)만 확실하고, **동반 사진의 정확한 번호는
 # 근사값이다**(`b` 접미사) — 종은 맞고 그림 번호는 대표값일 수 있다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 20): [
   1, "1b", 2, "2b",
   3, "3b", 4, "4b", "4c",
   5, "6", "6b", "6c", "6d", "6e", 7,
   8, "8b",
   10, "10b", 11, 12, "12b",
   9],
 # Plate 2(p21). 대부분 자기 번호가 다 찍혀 있다 — 1936 형에 가깝다. 상자
 # 정렬이 y 를 50 단위로 묶어 가로 순서가 살짝 어긋나 좌표로 다시 짚었다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 21): [
   8, 9, 1, 2, 3, 4, 5, 6, 7, 11, "11b", 19, 14, "14b",
   10, "10b", 12, 13, "13b", 20, 21, "21b", 15, 16, 17, "17b", 18],
 # Plate 4(p23). 도판 전체가 punctata 하나다. "1A-B" 는 자동 파서가 정규화한
 # 대문자 키와 맞춰 그대로 쓴다(plate3 는 소문자를 써도 바탕 숫자로 찾아진다)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 23): [
   "1A", "1B", 2, 3, 5, 8, 4, 6, 7, 9, "7b"],
 # Plate 5(p24). 도판 전체가 nicobarica 하나 · 상자 순서가 캡션 순서와
 # 그대로 맞아 짚을 것이 없었다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 24): [
   "1A", "1B", "2A", "2B", "3A", "3B",
   "4A", "4B", "5A", "5B", 8, 6, 7, 9],
 # Plate 6(p25). norwegica 하나 · 상자 9개가 캡션 1~9 와 그대로 맞는다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 25): [1,2,3,4,5,6,7,8,9],
 # Plate 7(p26). 44상자 · 캡션 번호가 전부 찍혀 있지만 상자 44개를 그림 29개에
 # 정확히 1:1로 되짚기엔 시간이 너무 든다. **종 경계(1~15=praelauta ·
 # 16~29=lauta, 25번째 상자에서 갈린다)만 확실히 하고** 나머지는 순번으로
 # 근사했다 — 정확한 그림 번호가 아니라 "이 종의 사진 중 하나" 로 읽는다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 26): (
   [f"1p{i:02d}" for i in range(1, 24)] + [f"16p{i:02d}" for i in range(1, 22)]),
 # Plate 8(p27). praelauta 하나 · 순서 그대로
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 27): [
   1, "2A", "2B", "3A", "3B", 4, 6, 8, 5, 7, 9],
 # Plate 9(p28). lauta 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 28): [
   1, 2, 3, "4A", 5, 6, "4B", 7, 9, 8],
 # Plate 10(p29). 32상자 · 종 경계 근사(hyalina/miocaenica) — Plate7 과 같은 방식
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 29): (
   [f"1p{i:02d}" for i in range(1, 23)] + [f"17p{i:02d}" for i in range(1, 11)]),
 # Plate 11(p30). hyalina 하나. 13번째 상자는 캡션 글자 얼룩이라 건너뛴다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 30): [
   "1A", "1B", 2, "3A", "3B", 4, 5, 6, 7, 8, 9, 10, None],
 # Plate 12(p31). hyalina(1-5)/miocaenica(6-9)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 31): [
   "1A", 4, 5, "1B", "6A", "6B", 8, 2, 3, 7, 9],
 # Plate 13(p32). **도판 전체가 praedimorpha 하나뿐이라** 정확한 그림 번호
 # 대조를 건너뛴다 — 어느 상자든 이름이 같다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 32): [
   f"1p{i:02d}" for i in range(1, 41)],
 # Plate 14(p33) praedimorpha 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 33): [f"1p{i:02d}" for i in range(1, 14)],
 # Plate 15(p34) dimorpha 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 34): [f"1p{i:02d}" for i in range(1, 38)],
 # Plate 16(p35) dimorpha 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 35): [f"1p{i:02d}" for i in range(1, 12)],
 # Plate 18(p37) hustedtii 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 37): [f"1p{i:02d}" for i in range(1, 12)],
 # Plate 17(p36). **처음에 1~10이 상자 순서와 그대로 맞을 거라 짚었다가
 # 몽타주로 확인해 보니 틀렸다** — 쌍이 공유하는 번호가 "(1,2)(3,4)(9,10)"
 # 순서가 아니라 "(1,2)=1·(3,4)=2·(9,10)=3·(5,6)=4·(7,8)=5" 로 자리가 바뀐다.
 # 넷을 직접 열어서 잡았다. **fig6(katayamae)의 정확한 자리는 못 찾았다** —
 # 나머지 26상자(11~36) 안 어딘가에 있을 텐데, 종 하나 차이라 hustedtii 로
 # 근사한 값 안에 섞여 있을 수 있다(다음에 이 도판을 다시 볼 사람에게 남긴다)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 36): (
   [1, "1b", 2, "2b", 4, "4b", 5, "5b", 3, "3b"]
   + [f"7p{i:02d}" for i in range(1, 27)]),
 # Plate 19(p38). hustedtii(1-5)/katayamae(6-9) — 종 경계로 근사(1,2,3,4 는
 # 상자와 그대로 맞아 확정, 5 는 아래 줄에 따로 있는 걸 확인했다)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 38): [
   1, 2, 3, 4, "6p1", "6p2", "6p3", "6p4",
   "6p5", 5, "6p6", "6p7"],
 # Plate 20(p39) katayamae 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 39): [f"2p{i:02d}" for i in range(1, 10)],
 # Plate 22(p41) kamtschatica 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 41): [f"3p{i:02d}" for i in range(1, 17)],
 # Plate 23(p42) koizumii 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 42): [f"1p{i:02d}" for i in range(1, 14)],
 # Plate 25(p44) Neodenticula sp. A 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 44): [f"3p{i:02d}" for i in range(1, 11)],
 # Plate 21(p40). 44상자 · 종 넷(rolandii 1-6·kamtschatica 7-21·koizumii 22-28·
 # sp.A 29-31) — 경계를 상자수 비례로 추정하고 경계만 확인한다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 40): (
   [f"1p{i:02d}" for i in range(1, 9)] + [f"7p{i:02d}" for i in range(1, 23)]
   + [f"22p{i:02d}" for i in range(1, 11)] + [f"29p{i:02d}" for i in range(1, 5)]),
 # Plate 24(p43). seminae(1-11)/spA(12-18)/koizumii(19) — 상자수 비례로 추정
 # **경계가 두 번 어긋났다** — 처음엔 너무 일찍(18), 다음엔 너무 늦게(22) 잡았다.
 # 21로 재조정했지만 이 도판은 마지막으로 재확인은 안 했다 — seminae/spA
 # 사이 한두 장이 반대 종으로 남아 있을 수 있다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 43): (
   [f"1p{i:02d}" for i in range(1, 22)] + [f"12p{i:02d}" for i in range(1, 9)]
   + [f"19p{i:02d}" for i in range(1, 4)]),
 # Plate 26(p45) seminae 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 45): [f"2p{i:02d}" for i in range(1, 13)],
 # Plate 28(p47) yabei 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 47): [f"1p{i:02d}" for i in range(1, 10)],
 # Plate 29(p48) grunowii 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 48): [f"1p{i:02d}" for i in range(1, 12)],
 # Plate 30(p49) grunowii 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 49): [f"1p{i:02d}" for i in range(1, 15)],
 # Plate 27(p46). 상자 6개 = 그림 6개, 정확히 1:1
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 46): [1, 2, 3, 4, 5, 6],
 # Plate 31(p50). 상자 8개 = 그림 8개
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 50): [1, 2, 3, 4, 5, 6, 7, 8],
 # Plate 32(p51) cf. brunii 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 51): [f"1p{i:02d}" for i in range(1, 12)],
 # Plate 33(p52) cf. brunii 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 52): [f"1p{i:02d}" for i in range(1, 8)],
 # Plate 35(p54) ingens 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 54): [f"1p{i:02d}" for i in range(1, 11)],
 # Plate 36(p55) carina 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 55): [f"1p{i:02d}" for i in range(1, 18)],
 # Plate 37(p56) carina 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 56): [f"1p{i:02d}" for i in range(1, 19)],
 # Plate 34(p53). ingens(1-7)/var.nodus(8-9) — 상자수 비례로 추정
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 53): (
   [f"1p{i:02d}" for i in range(1, 7)] + [f"8p{i:02d}" for i in range(1, 5)]),
 # Plate 43(p62) praebarboi 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 62): [f"1p{i:02d}" for i in range(1, 10)],
 # Plate 38(p57). ezoensis(1-9)/magnaareolata(10-18) — 상자수 비례 추정
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 57): (
   [f"1p{i:02d}" for i in range(1, 13)] + [f"10p{i:02d}" for i in range(1, 15)]),
 # Plate 39(p58). jouseae(1-6)/miocenica(7-15)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 58): (
   [f"1p{i:02d}" for i in range(1, 12)] + [f"7p{i:02d}" for i in range(1, 19)]),
 # Plate 40(p59). pliocena(1-7)/reinholdii(8-9)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 59): (
   [f"1p{i:02d}" for i in range(1, 11)] + [f"8p{i:02d}" for i in range(1, 5)]),
 # Plate 41(p60). 상자 6개 = 그림 6개
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 60): [1, 2, 3, 4, 5, 6],
 # Plate 42(p61). **길쭉한 표본들이 서로 겹쳐 있어** 상자 하나가 표본 여럿을
 # 삼켰다(9상자로 11그림). 종만 위치로 근사했다 — curvirostris(1,2) ·
 # barboi(3,4,5,7,10,11 중 다수) · interposita(6) · praebarboi(8,9).
 # **이 도판은 종 배정도 확신이 낮다** — 겹친 표본 사진이라 자리를 못 가른다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 61): [
   1, 2, 3, 6, 5, 4, 7, 8, 9],
 # Plate 44(p63) barboi 하나 — "Plate 44" 뒤 마침표 누락으로 처음엔 통째로
 # 안 잡히던 도판이다(파서 쪽에서 고쳤다)
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 63): [f"2p{i:02d}" for i in range(1, 10)],
 # Plate 45(p64) curvirostris 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 64): [f"1p{i:02d}" for i in range(1, 8)],
 # Plate 47(p66) Rouxia californica 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 66): [f"1p{i:02d}" for i in range(1, 16)],
 # Plate 49(p68) hirosakiensis 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 68): [f"1p{i:02d}" for i in range(1, 10)],
 # Plate 50(p69) schraderi 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 69): [f"1p{i:02d}" for i in range(1, 12)],
 # Plate 52(p71) antiqua 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 71): [f"1p{i:02d}" for i in range(1, 11)],
 # Plate 53(p72) fraga 하나
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 72): [f"2p{i:02d}" for i in range(1, 10)],
 # Plate 46(p65). 캡션에 6,7,8,12(Rouxia cf. peragalli)가 빠져 있어 위
 # `_load_ak85_captions` 에서 손으로 채웠다. 17번은 캡션에 아예 없다 —
 # 근처 16(Actinocyclus oculatus)의 동반 사진으로 본다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 65): [
   1, 2, 3, 4, 13, 5, 14, 15, 9, 10, 11, 16, 8, 6, 7, "12a", "12b"],
 # Plate 48(p67). 종이 여러 번 뒤섞인다(schraderi/hirosakiensis 를 오간다) —
 # 상자 순서를 그대로 그림 번호로 쓰고 경계만 확인한다
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 67): [
   1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, "16b"],
 # Plate 51(p70). 상자 10개 = 그림 10개
 ("1985_akiba_yanagisawa_dsdp87_zonal_markers", 70): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
 # 2017 울릉분지 Plate 1(p13). 상자 22개 — A-N·P·Q·R·S·T 는 자동으로 갈렸고,
 # O(15·16번)는 몸통·라벨이 갈라져 `MANUAL_BOXES` 로 뺐다. 19번은 O·P 사이
 # 여백에 낀 잡티(그림이 아니다)
 ("2017_yun_ulleung_basin", 13): [
   "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N",
   None, None, "P", "Q", None, "R", "S", "T"],
 # 1994 남양만 — 자동 검출을 안 쓴다(위 `MANUAL_BOXES` 설명 참고). `PARAMS`
 # 값으로 상자가 몇 개 잡히든 전부 버리는 자리라 개수만 맞춰 `None` 을 채운다
 ("1994_lee_namyangman_tidal_flat", 12): [None] * 6,
 # 1993 남해 — 마찬가지로 자동 검출 결과를 안 쓴다
 ("1993_bae_lee_south_sea_surface", 13): [None] * 26,
 ("1993_bae_lee_south_sea_surface", 15): [None] * 37,
 # 2001 브랜스필드 — 검은 바탕이라 기본값 그대로 도판 전체가 상자 하나로
 # 잡힌다(그것도 안 쓴다. 전부 `MANUAL_BOXES`)
 ("2001_park_bransfield_paleoenv", 10): [None] * 1,
 ("2001_park_bransfield_paleoenv", 12): [None] * 1,
 # 1975 포항·감포 — 마찬가지로 자동 검출 결과를 안 쓴다
 ("1975_lee_pohang_gampo_neogene", 13): [None] * 13,
 ("1975_lee_pohang_gampo_neogene", 14): [None] * 22,
 # 1986 남한 신제3기 — 세 판 다 자동 검출 결과를 안 쓴다
 ("1986_lee_se_korea_neogene", 10): [None] * 44,
 ("1986_lee_se_korea_neogene", 14): [None] * 65,
 ("1986_lee_se_korea_neogene", 18): [None] * 39,
 # 1996 브랜스필드 Plate 1 — 사진 격자라 자동 검출이 그림 수(15)를
 # 정확히 맞혔다. 순서만 인쇄 번호와 다르다(사분면을 훑는 순서라서) —
 # 상자마다 찍힌 숫자를 읽어 맞바꿨다
 ("1996_lee_bransfield_cores", 11): [
   1, 2, 3, 4, 5, 6, 10, 11, 7, 8, 9, 12, 15, 14, 13],
 # Plate 2 — 24개가 25개로 잡혔다(상자 22 는 잡티). fig6·7 이 한 열에
 # 위아래로 포개져 있어 처음엔 fig7 을 놓칠 뻔했다
 ("1996_lee_bransfield_cores", 13): [
   1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 7, 23, 18, 24, 16, 17, 13, 15,
   14, 19, None, 20, 21, 22],
 # Plate 3 — 14개가 15개로 잡혔다(상자 13 은 잡티, 스캔 얼룩 둘)
 ("1996_lee_bransfield_cores", 15): [
   1, 2, 3, 4, 7, 5, 6, 8, 9, 11, 12, 13, None, 14, 10],
 # Plate 4·5 는 전부 손으로 쟀다(위 `MANUAL_BOXES`) — 상자 수만 맞춘다
 ("1996_lee_bransfield_cores", 17): [None] * 28,
 ("1996_lee_bransfield_cores", 19): [None] * 14,
 # 1991 — Plate I·III·IV·V 는 전부 손으로 쟀다(위 `MANUAL_BOXES`), 상자 수만
 # 맞춘다. **Plate II 만 예외** — 자동 검출 17개가 그림 17개와 정확히 맞아
 # 대부분 그대로 썼다. 순서가 읽는 순서와 다르다(상자 6 은 fig9, 상자 9 는
 # fig7 처럼 인쇄 번호를 따라 짚었다) — 상자 4 는 fig5 가장자리의 잡티라 버렸다
 ("1991_lee_yeonil_biostratigraphy", 15): [None] * 23,
 ("1991_lee_yeonil_biostratigraphy", 17): [
   1, 2, 3, None, 5, 9, 4, 8, 7, 14, 10, 11, 13, 12, 17, 15, 16],
 ("1991_lee_yeonil_biostratigraphy", 19): [None] * 24,
 ("1991_lee_yeonil_biostratigraphy", 21): [None] * 41,
 ("1991_lee_yeonil_biostratigraphy", 23): [None] * 37,
 # 2002 Censarek — 자동 상자를 그대로 쓴다(위 `MANUAL_BOXES` 주석). 상자 1 은
 # 늘 머리줄이다. 순서가 인쇄 번호와 다른 자리는 인쇄 번호를 따라 짚었다
 ("2002_censarek_so_miocene_thesis", 73): [None, 2, 1, 3, 4, 5, 6, 7, 8],
 ("2002_censarek_so_miocene_thesis", 75): [
   None, 1, 2, 8, None, None, 9, 10, 4, 11,
   5, 6, 7, 20, 19, 13, 16, 17, 18, 14,
   15, 29, 25, 27, 28, 30, 21, 22, 23, 24,
   26, 31, 39, 32, 37, 35, None, None, 36, 38,
   None, None],
 ("2002_censarek_so_miocene_thesis", 77): [
   None, 1, 2, 3, 4, 5, 6, 7, 8, 14,
   13, 10, 11, 12, 9, 15, 21, 16, 17, 19,
   20, 18, 25, 22, 27, 24, 23, 26],
 ("2002_censarek_so_miocene_thesis", 79): [
   None, 1, 3, 2, 5, 4, 6, None, None, 8, 9, 10, 12, 11],
 ("2002_censarek_so_miocene_thesis", 81): [
   None, 15, 1, 2, 3, 4, 5, 6, 7, 8, 12, 9, 10, 11, 13, 14],
 # 2002 Zielinski — 8비트 사진 격자라 자동 상자 15개가 머리줄 + 그림 14개
 ("2002_zielinski_rouxia_lod", 5): [
   None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 13],
 # 1990 Gersonde & Burckle — 사진 격자. `None` 은 축척 막대(p26 23 · p29 14),
 # 그림의 조각(p25 18 · p26 24·25 는 fig 11 이 가로 띠로 둘로 갈렸다), 닿아서
 # 하나가 된 쌍(p27 2+3·4+5·16+17, p28 1+2·3+4) — 그것들은 `MANUAL_BOXES`
 ("1990_gersonde_burckle_odp113_weddell", 25): [
   1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 17, 18, 19, 16, 14, 15, None, 11, 12,
   26, 24, 25, 27, 13, 23, 21, 22],
 ("1990_gersonde_burckle_odp113_weddell", 26): [
   1, 2, 3, 4, 5, 6, 7, 8, 21, 15, 20, 13, 17, 18, 23, 10, 12, 22, 9, 14,
   16, 19, None, None, None],
 ("1990_gersonde_burckle_odp113_weddell", 27): [
   1, None, 6, None, 9, 8, 7, 12, 11, 10, 14, 19, 15, 18, 13, None],
 ("1990_gersonde_burckle_odp113_weddell", 28): [
   None, None, 7, 8, 6, 5, 9, 14, 15, 10, 13, 11, 12, 16],
 ("1990_gersonde_burckle_odp113_weddell", 29): [
   1, 3, 6, 2, 4, 5, 10, 11, 12, 13, 7, 8, 9, None, 14],
 # 2002 Iwai & Winter (P38) — 디지털 원본 사진 격자. **`2a`·`2b` 는 한 개체의
 # 초점 면이 다른 두 장**이라 상자가 따로 잡히면 꼬리를 달아 따로 자르고,
 # 붙어서 한 상자가 되면 그 상자를 그림 번호 하나로 자른다(손으로 가르지
 # 않는다 — 같은 개체다). 앞쪽 `None` 은 캡션 글자(이탤릭 밑줄이 상자로 잡힌다)
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 25): [None, None, 1, "2a", "2b", 3, 4, 5, "6a", "6b", "7a", "7b", "8a", "8b",
   "9a", "9b", "10a", "10b", 11, "12a", "12b", 13, "14a", "14b", 19, 16, 18, 15, 17, 20],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 26): ["1a", "1b", 2, 6, 7, 8, 5, "3a", "3b", 4, "17a", "17b", 10, 13, 14, 15, 9,
   12, 16, 11],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 27): [*[None] * 10, 1, 2, 3, 4, 7, 8, 9, 6, 10, 5, 13, 17, 19, 11, 12, 14, 18,
   16, 20, 15],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 28): [*[None] * 7, 1, 2, 3, 4, 5, 6, 7, 10, 11, 14, 9, 8, 12, 13, 15, 17, 16, 18,
   22, 23, 21, 24, 27, 19, 20, 25, 26, 28],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 29): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 18, 19, 20, 21, 22, 15,
   17, 13, 14, 23, 24, 16],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 30): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 18, 11, 12, 17, 15, 16, 13, 14, 22, 21,
   20, 19],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 31): [1, 2, 4, 5, 6, 7, 8, 3, 9, 11, 10, 12, 13, 14],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 32): [1, "2a", "2b", 5, 6, 3, 4, 7, 8],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 33): [None, None, None, 1, 2, 3, 4],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 34): ["1a", "1b", 4, "2a", "2b", 3],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 35): [1, 3, "5a", 2, 4, "5b", 7, 9, 6, 8],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 36): [1, 2, 3, "4a", "4b", 5, 6, 7, 10, 8, 9],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 37): [1, 2, "3a", "3c", "4a", "4b"],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 38): [2, 3, 1, 4, 5, 7, 6, 8, 10, "11a", "11b", 9],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 39): [None, 1, 2, 3, 5, 4, 6, 7],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 40): [None, "1a", "1b", 4, 5, 3, 2, 6, 7, 8, 9, 10, 11, 12, 13, 14],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 41): [1, 3, 4, 2, 11, 5, 6, 7, 8, 9, 10, 13, "14a", "14b", 15, 12, 16, 17, 20, 21,
   18, 19, 22],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 42): ["1a", "1b", "3a", 4, "3b", 2, "3c", 5, 6, 7, 8, 9],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 43): [None, "1a", 2, 3, "1b", 6, 4, 5, 8, 7],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 44): [None, None, None, 1, 3, 2, 6, 4, 5, 7, 8],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 45): [None, 1, 2, 3, 5, 4, 9, 6, 7, 8],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 46): [None, 1, 3, 2, 4, 5, 6, 7, 8],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 47): [1, "2a", "2b", 3, "4a", "4b", 7, 5, 6],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 48): [None, None, "1a", "1b", "2a", "2b", 3, 4, 5, 9, 6, 8, 7],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 49): [None, None, None, 10, 4, 5, 6, 7, 8, 9, 1, 3, 2, 12, 13, 11, 14, 15, 16, 17],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 50): [None, None, 1, 2, 3, 5, 4, "6a", "6b", 8, 7, 9, None, None],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 51): ["2a", "2b", 1, None, 3, 4, 5, 6, 8, 7, 10, 11, 9, 12],
 # 8·27·28 은 바탕이 연한 회색 타일이라 자동 상자가 안쪽 조각만 잡았다(19·33·35)
 # — 걷고 MANUAL_BOXES 로 쓴다
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 52): [*[None] * 6, 12, 13, "1a", "1b", 2, 5, 6, 7, 10, 9, 3, 4, None, 11, 21, 22,
   14, 16, 17, 19, 23, 26, 15, 24, 20, 18, None, 25, None],
 # 1·2 는 바탕 타일 안의 밝은 자리가 덩어리를 갈라 자동 상자가 어긋났다(3 이
 # 1 의 바깥으로 · 2·4·5 가 2 의 조각) — MANUAL_BOXES
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 53): ["3a", None, None, None, None, 5, 4, "3b", 7, 8, 6, 12, 9, 10, 11],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 54): [None, 1, "2a", "2b", None, 3, 4, None, None, 5, 6, 7, 9, "10a", "10b", 8, 11, 12],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 55): [None, None, 4, "1a", "2a", "1b", None, None, "2b", 3, 5, None, 6],
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 56): [3, 1, 2, 6, 4, 5, 7],
 # 4 와 5 는 다른 개체인데 타일이 붙어 한 상자가 됐다(8) — MANUAL_BOXES 로 가른다
 ("2002_iwai_winter_odp178_peninsula_taxonomy", 57): [None, None, None, None, 2, 3, 1, None, 6, 7, 8, None, 9, None, None],
 # 1992 Harwood & Maruyama (P38) — 150 dpi 스캔. 바탕이 회색이고 밝은 개체(원반·
 # Denticulopsis 의 밝은 쪽)가 조각조각 잡혀 손 상자가 많다. **한 개체의 겉·속
 # 두 장이 나란히 붙은 짝**(번호는 하나)은 둘로 잡히면 꼬리 a·b, 아니면 한 장으로
 ("1992_harwood_maruyama_odp120_kerguelen", 33): [1, 3, 2, 6, 5, None, 8, 7, None, None],
 ("1992_harwood_maruyama_odp120_kerguelen", 34): [3, 1, None, None, 4, 5, 6, 12, 11, 10, 8, 9, None, None, 13, 17, 14, 15, 16],
 ("1992_harwood_maruyama_odp120_kerguelen", 35): [1, 3, 5, 2, 4, 7, 8, None, 9, 10, 11, 12, 17, 16, 14, 15, 13],
 # 4·5·12 는 밝은 원반이라 상자가 조각조각 났다 — MANUAL_BOXES
 ("1992_harwood_maruyama_odp120_kerguelen", 36): [3, None, None, 1, None, None, None, 6, 7, None, 2, 9, 10, 11,
   *[None] * 6, 8, *[None] * 4, 13, 14, 15, 19, 16, 18, 17],
 ("1992_harwood_maruyama_odp120_kerguelen", 37): [1, 2, 3, 4, 7, 5, 6, None, 9, 8, 11, 12, 14, 16, 15, 13],
 # 1·13·21·22 는 밝아서 조각이 났고, 12 는 위아래 두 장(같은 그림 번호)이다
 ("1992_harwood_maruyama_odp120_kerguelen", 38): [None, 2, 5, 6, None, None, 3, 7, 4, None, None, 8, 9, 10, 11, None, None,
   None, 14, 18, 15, 19, 20, None, None, 16, 17, None, None, None],
 # 그림 대부분이 한 개체의 두 장(겉·속)이 나란히 붙은 짝이고, 밝은 것은 조각이
 # 났다 — 상자 39개를 다 버리고 17개 전부 MANUAL_BOXES
 ("1992_harwood_maruyama_odp120_kerguelen", 39): [None] * 39,
 # 11·15 는 두 장 짝(번호는 왼쪽 장 아래에만), 나머지 여럿은 밝아서 조각이 났다
 ("1992_harwood_maruyama_odp120_kerguelen", 40): [1, 2, *[None] * 11, 9, 10, None, 12, None, None, 17, *[None] * 14],
 ("1992_harwood_maruyama_odp120_kerguelen", 41): [1, 2, 3, 5, 6, 7, 9, 4, 8, 11, 16, 10, 12, 13, 14, 15, 17, 18,
   25, 24, 27, 21, 22, 26, 20, 23, 19],
 # 3·8·9·17 은 한 개체의 두 장이 붙은 짝 — 둘로 잡힌 것은 꼬리 a·b 로 자른다
 ("1992_harwood_maruyama_odp120_kerguelen", 42): [1, 2, "3a", "3b", 4, 5, 6, 7, "8a", "8b", 13, 10, 12, "9a", "9b", 11, 14, 16, 15,
   "17a", "17b"],
 # 10 은 두 장 짝. 13 은 비스듬한 긴 가시라 상자가 11 과 겹친다 — 그대로 둔다
 ("1992_harwood_maruyama_odp120_kerguelen", 43): [1, 8, 2, 3, 9, 7, 6, 5, 4, 12, 11, 10, 13],
 ("1992_harwood_maruyama_odp120_kerguelen", 44): [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 10, 11, None, 15, None, None, 14, 16, None, None],
 ("1992_harwood_maruyama_odp120_kerguelen", 45): [1, 2, None, 4, None, 5, None, None, 7, 8, 9, 6, 10, 11, 12, 13, 14, 15],
 # 16 은 여러 개체가 든 사진 한 장이다(캡션이 그것 하나를 그림으로 셌다)
 ("1992_harwood_maruyama_odp120_kerguelen", 46): [1, 3, 4, 5, 2, 6, 9, 10, 8, 7, 13, None, 16, 11, 12, 15, 17, 18, None, None, 19, 20, 21],
 ("1992_harwood_maruyama_odp120_kerguelen", 47): [2, 3, 1, 4, 5, 6, 7, 8, 9],
 # 13 은 밝아서 아예 안 잡혔다 — MANUAL_BOXES
 ("1992_harwood_maruyama_odp120_kerguelen", 48): [1, 2, 4, 6, 3, 7, 5, 8, 9, 10, 11, None, 12, 14],
 ("1992_harwood_maruyama_odp120_kerguelen", 49): [11, 1, 2, 3, 4, 5, 7, 8, None, 10, 6, 12, 13, 14, 15, None, 16, 17, 18, 19,
   28, 20, 23, 24, None, 27, 29, 22, 26, 21, None],
 ("1992_harwood_maruyama_odp120_kerguelen", 50): [1, 2, 3, 4, 5, 6, 7, 11, 8, 9, 10, 12, 17, 20, 18, 16, 13, 14, 15, 19],
 ("1992_harwood_maruyama_odp120_kerguelen", 51): [1, 2, 3, 4, 6, None, 7, 8, None, 9, 12, 15, 10, 13, 11, 14],
 # 1991 Baldauf & Barron (P38) — 1992 와 같은 스캔 권. Plate 3·4 는 SEM 이라 바탕이
 # 검어 상자가 사진 틀째로 잡힌다(그대로 쓴다)
 # Plate 1 의 1·2 는 초점을 달리한 두 장이 겹친 한 그림, Plate 2 의 5 도 그렇다
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 46): [1, 2, 4, 3, 7, 5, 6],
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 47): [1, 2, 3, 5, 4],
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 48): [1, 2, 3, 4, 6, 5],
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 49): [1, 2, 3, 4, 5, 6],
 # 7 은 밝아서 가운데 홈 둘만 잡혔고, 9 는 위아래로 갈렸다 — MANUAL_BOXES
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 50): [1, 2, 3, 4, 6, None, 8, None, 10, 5, None, None],
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 51): [1, 3, 2, 5, 6, 4, 8, 9, 7],
 # 2 와 14 는 밝은 띠에서 상자가 위아래로 갈렸다 — MANUAL_BOXES
 ("1991_baldauf_barron_odp119_kerguelen_prydz", 52): [1, None, 3, 4, 5, 6, 7, None, None, 8, 9, 11, 10, 13, None, 12, None, 15, None, None],
 # 1990 Gersonde (P38) — 같은 스캔 권. 두 초점 면을 나란히 붙인 그림(Plate 1 의 6,
 # Plate 2 의 1~5, Plate 6 의 3)은 한 상자로 잡혀 그대로 쓴다
 # 113 ch.25·26 — 스캔 권. 바탕이 회색인 광학 사진판은 상자가 도판째로 잡히거나(ch.25 Plate 2)
 # 닿은 그림이 하나로 잡혀 손 상자로 그렸다(`MANUAL_BOXES`). 축척 막대 상자는 `None`
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 20): [1, 2, 3, None, 4, 6, 5, None, 7, 8, 9, None, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 21): [None, None, None, None, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 22): [1, 2, 3, None, 4, 5, 6, None, 7, 8, None, None, None, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 23): [1, 2, 3, 4, 7, 8, 5, 6, 9, 10, 11, 12, 13, 15, 14, 16, 19, 20, 22, None, 17, 18, 21],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 24): [1, 2, None, 3, 4, 5, None, 6, 7, 8],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 25): [1, 2, 3, 4, 5, 6, 7, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 26): [6, 7, 1, 2, 3, 4, 5, 8, 11, 10, 9, 14, 13, 15, 12],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 27): [1, 2, 3, 4, 7, 5, None, 6],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 28): [3, 1, 2, 5, 4, 7, 6],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 29): [None, 4, None, 16, 14, 15, 10, 11, 12, 13],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 30): [None, None, 1, 2, None, 6, 4, 5, None, None, None, 8, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 31): [3, 1, 2, 4, 5, 6, 8, 9, 7],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 32): [1, 2, 3, 4, 5, 6, 7, 8, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 33): [None, None, 3, 1, None, 5, 6, 4, None, None, 9, 7, None, None, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 34): [1, 2, 3, None, 6, 7, 8, 9, 10, 11, 12, 13],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 35): [1, 3, 2, 4, 5, 11, 10, 7, None, 8, 6, 9],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 36): [1, 2, 3, 4, 10, 12, 5, 9, 7, 11, 6, 8],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 37): [1, 2, 5, 6, 3, 4, 7, 8, None, None, 9, None, None],
 ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 38): [None, 1, 2, 3, 4, None, None, 7, 9, 10, 8, None, None, None, 13, None, None],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 13): [1, 2, 3, 4, None, 5, 6, 7, 12, 13, 14, 8, 9, 11, 10, 15],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 14): [1, 2, None, None, None, None, None, 8, 4, 5, 6, 7, 11, 12, 9, 10, 16, 15, 13, 14],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 15): [1, 2, 3, 4, 5, 7, 8, 6, 9],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 16): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 11, 12],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 17): [1, 3, 4, 5, 6, 2, 7, 8, 10, 11, 9],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 18): [3, 1, 2, 6, 7, 4, 5, 12, 8, 9, 10, 11],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 19): [1, 2, 3, 4, 6, 5, 8, 7],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 20): [1, 2, 3, 4, 5, 8, 6, 7],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 21): [1, 2, 3, 4, None, 6, None, None, None, None, None, None, None, None, None, None, None],
 ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 23): [None, 3, 6, 5, 4, None],
 ("1990_gersonde_odp113_taxonomy", 7): [1, 2, 4, 5, 3, 6, 7],
 ("1990_gersonde_odp113_taxonomy", 8): [1, 2, 3, 4, 5],
 ("1990_gersonde_odp113_taxonomy", 9): [1, 2, 3, 4, 5, 6, 7, 8, 9],
 # 6 은 오른쪽 밝은 테두리에서 상자가 끊겼다 — MANUAL_BOXES. 7~10 은 그 조각·축척 막대
 ("1990_gersonde_odp113_taxonomy", 10): [1, 2, 3, 4, 5, None, None, None, None, None],
 ("1990_gersonde_odp113_taxonomy", 11): [1, 2, 3, None, 6, 4, 5, 8, 9, 7, None],
 ("1990_gersonde_odp113_taxonomy", 12): [2, 1, 3, 4, 5],
 # 1991 Fenner (P38) — 바탕이 검은 사진판이라 도판 전체가 상자 하나로 잡힌다.
 # 그 상자를 버리고 그림마다 손으로 그렸다(MANUAL_BOXES)
 ("1991_fenner_odp114_pliocene_quaternary", 23): [None],
 ("1991_fenner_odp114_pliocene_quaternary", 24): [None],
 ("1991_fenner_odp114_pliocene_quaternary", 25): [None],
 # 2003 Bohaty (P38) — 디지털 권이라 상자가 그대로 맞았다. 앞의 상자 둘(셋)은 캡션 글자.
 # 짝(초점 둘)은 한 상자로, 원문이 `1a`·`1b`·`11a`·`11b` 로 가른 것은 그대로 단다
 ("2003_bohaty_odp183_kerguelen_neogene", 50): [None, None, None, 1, 2, 3, 4, 5, 7, 8, 6, 9, 12, 10, 11],
 ("2003_bohaty_odp183_kerguelen_neogene", 51): [None, None, '1a', '1b', 2, 3, 4, 5, 6, 10, 8, 9, 7, '11a', '11b', 12, 18, 19, 13, 17, 14, 16, 15],
 ("2003_bohaty_odp183_kerguelen_neogene", 52): [1, 2, 3, 4, 9, 5, 8, 7, 10, 6, 11, 12, 13],
 # 1991 Fenner 팔레오세 (P38 · 114 ch.6) — 긴 Hemiaulus·Rhizosolenia 가 엇갈리고 U 자 안에
 # 작은 개체가 들어앉아 상자가 서로를 감싼다. 감싸인 개체는 손 상자(아래 `MANUAL_BOXES`).
 # Plate 1(p22)은 13 상자를 다 버리고 14 를 손으로 그렸다. Plate 11(p32)의 23 번째 상자는
 # 분립(그림 27)이라 버린다
 ('1991_fenner_odp114_paleocene', 22): [None, None, None, None, None, None, None, None, None, None, None, None, None],
 ('1991_fenner_odp114_paleocene', 23): [1, 2, 3, 4, 5, 6, 7, 8, None, 13, 11, 14, None, 12],
 ('1991_fenner_odp114_paleocene', 24): [1, 2, 3, 4, 5, 6, 7],
 ('1991_fenner_odp114_paleocene', 25): [None, 2, 3, 4, 5, 10, 9],
 ('1991_fenner_odp114_paleocene', 26): [1, 5, 3, 4, 2, 6, 8, 7],
 ('1991_fenner_odp114_paleocene', 27): [1, None, 2, 7, 8, 9, 10, 5, 6, 3, 13, None, 12],
 ('1991_fenner_odp114_paleocene', 28): [10, 5, 6, 11, 12],
 ('1991_fenner_odp114_paleocene', 29): [3, 6, 1, 2, 4, 5, 8, 11, 9, 12, 13, 7, 14, 10],
 ('1991_fenner_odp114_paleocene', 30): [6, 1, 3, 4, 5, 2, 7, 8, 9, 12, 13, 14, 10, 15, 16, 11, 18, 19, 17, 20, 21],
 ('1991_fenner_odp114_paleocene', 31): [1, 2, 3, 4, 9, 6, 8, 11, 10],
 ('1991_fenner_odp114_paleocene', 32): [1, 3, 7, 8, 10, 11, 12, 13, 14, 4, 5, 15, 2, 9, 16, 6, 17, 18, 23, 21, 19, 20, None, 24, 26, 25],
 # 2003 Arney 외 (P38 · 183 ch.6) — 디지털 권. 쪽마다 앞의 상자 몇은 캡션 글자다
 ('2003_arney_odp183_kerguelen_oligocene_miocene', 18): [None, None, None, None, 1, 2, 3, 7, 4, 5, 6, 8, 12, 9, 10, 11, 15, 14, 13],
 ('2003_arney_odp183_kerguelen_oligocene_miocene', 19): [None, None, None, 1, 2, 3, None, 8, 10, 9, 12, 11],
 ('2003_arney_odp183_kerguelen_oligocene_miocene', 20): [None, 1, 2, 4, 3, 5],
 ('2003_arney_odp183_kerguelen_oligocene_miocene', 21): [1, None, None, 3, None, 6, 5, 4, 8, 7],
 # 1983 Ciesielski (P38) — 상자 검출이 거의 그대로 맞았다. 번호는 그림 왼쪽 아래에 있다.
 # Plate 3 의 4·5 는 SEM 두 장이 겹쳐 붙은 것이라 4 만 손으로 넓혔다
 ("1983_ciesielski_dsdp71_subantarctic", 25): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 17, 18, 16, 11, 13, 14, 15, 12],
 ("1983_ciesielski_dsdp71_subantarctic", 26): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 21, 22, 14, 15, 16, 17, 18, 19, 20],
 ("1983_ciesielski_dsdp71_subantarctic", 27): [1, 2, 3, None, 5, None, 6],
 ("1983_ciesielski_dsdp71_subantarctic", 28): [1, 3, 2, 4, 5, 6, 7, 8],
 ("1983_ciesielski_dsdp71_subantarctic", 29): [6, 1, 5, 3, 7, 2, 4, 9, 8, 10],
 ("1983_ciesielski_dsdp71_subantarctic", 30): [1, 2, 3, 4, 5, 6, 9, 8, 7],
 ("1983_ciesielski_dsdp71_subantarctic", 31): [1, 2, 3, 4, 5, 6],
    # 1983 Gombos 두 편 — 행·열 순서로 매긴 것을 대조 시트로 확인했다. 손으로 짚은 쪽은
    # 사진 타일이 맞붙어 상자가 조각난 자리(23 p13 의 1~4, 24 p46 전부)와 상자가 그림을
    # 덜 잡은 자리다
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 27): [2, 1, 3, 6, 4, 5, None, 7, 9, 8],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 28): [3, 1, 2, 4, 5, 6, 8, 7],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 29): [2, 1, 3, 4],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 30): [1, 3, 2, 4, 6, 7, 8, 5, 10, 9, 11],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 31): [1, 2, 3, 4, 5, 6, 7, 10, 8, 9, 11],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 32): [1, 2, 3, 4, 6, 5, 10, 7, 9, 8],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 33): [1, 2, 3, 5, 6, 4, 7, 8, 9],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 34): [1, 4, 2, 5, 6, 3],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 35): [1, 2, 3, 5, 4, 7, 6, 8, None],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 36): [1, 2, 3, None, None, 4, 5, 7, 6, None, 8, 11, 9, 10],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 37): [1, 2, 3, 4, 7, 6, 5],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 38): [1, 2, 4, 3, 5, 7, 6],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 39): [1, 2, 4, 5, 3, 9, 6, 7, 8],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 40): [2, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 41): [3, 1, 2, 4, 5, 6],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 42): [1, 2, 4, 3],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 43): [1, 2, 3, 5, 4, 6, 8, 7],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 44): [2, 1, 3, 4],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 45): [1, 3, 2, 4, 5, 6, 7, 8],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 46): [None, None, None, None, None, None, None, None, None, None, None, None, None, None],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 47): [2, 1, 4, 13, 3, 5, 7, 8, 11, 6, 9, 10, 12],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 48): [1, 2, 3, 4, 5, 6, 7, 8, 9],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 49): [1, None, 3, 4, None, 5, 6],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 50): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 51): [None, 2, None, 4, None, 5, None, None, 9, 8],
    ("1983_gombos_dsdp71_middle_eocene", 10): [1, 2, 4, 3, 5, 6, 7, 8, 11, 9, 10, 12],
    ("1983_gombos_dsdp71_middle_eocene", 11): [1, 3, 2, 4, 6, 8, 5, 7, 9, 10, 11, 12],
    ("1983_gombos_dsdp71_middle_eocene", 12): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    ("1983_gombos_dsdp71_middle_eocene", 13): [None, None, None, None, None, None, 5, 6, 7, 8, 9, 10, 11, 12, 14, 13],
    ("1983_gombos_dsdp71_middle_eocene", 14): [2, 1, 4, 3, 5, 6],
    ("1983_gombos_dsdp71_middle_eocene", 15): [1, 2],
    ("1983_gombos_dsdp71_middle_eocene", 16): [1, 2, 3, None, None, 5, 6],
    ("1983_gombos_dsdp71_middle_eocene", 17): [1, 2, 3, 5, 4],
 # 1977 Gombos (P38 · DSDP 36 ch.11) — 쪽마다 첫 상자는 머리말 글자라 버린다
    ("1977_gombos_dsdp36_falkland", 31): [None, 1, 2, 4, 5, 3, 7, 6, 8],
    ("1977_gombos_dsdp36_falkland", 33): [None, 1, 2, 3, 4, 5, 6, 7],
    ("1977_gombos_dsdp36_falkland", 35): [None, 2, 3, 1, 4, 5, 6],
    ("1977_gombos_dsdp36_falkland", 37): [None, 1, 2, 3, 4, 5, 6, 7, 8],
    ("1977_gombos_dsdp36_falkland", 39): [None, 1, 2, 3, 4, 5, 6, 7, 8],
    ("1977_gombos_dsdp36_falkland", 41): [None, 1, 2, 3, 4],
    ("1977_gombos_dsdp36_falkland", 43): [None, 1, 2, 3, 4, 5, 6, 15, 9, 14, 7, 8, 13, 12, 10, 11],
    ("1977_gombos_dsdp36_falkland", 45): [None, 5, 1, 3, 4, 6, 7, 2, 8, 9, 10, 11, 12, 13, 14, 19, 18, 15, 16, 20, 21, 17],
    ("1977_gombos_dsdp36_falkland", 47): [None, 1, 2, 3],
    ("1977_gombos_dsdp36_falkland", 49): [None, 1, None, None, 3],
    ("1977_gombos_dsdp36_falkland", 51): [None, 1],
    ("1977_gombos_dsdp36_falkland", 53): [None, 7, 1, 2, 3, 6, 5, 8, 4, 9, 10],
    ("1977_gombos_dsdp36_falkland", 55): [None, 1, 2, 3, 6, 4, 5, 11, 7, 9, 10, 8],
    ("1977_gombos_dsdp36_falkland", 57): [None, 1, 5, 2, 3, 4, 8, 6, 7, 9],
    ("1977_gombos_dsdp36_falkland", 59): [None, 1, 3, 2, 4, 7, 6, 5],
    ("1977_gombos_dsdp36_falkland", 61): [None, 1, 3, 2, 4, 5, 6, 7],
    ("1977_gombos_dsdp36_falkland", 63): [None, 1, 2, 3, 4, 8, 7, 5, 6],
    ("1977_gombos_dsdp36_falkland", 65): [None, 1, 2, 4, 3, 5],
    ("1977_gombos_dsdp36_falkland", 67): [None, 3, 1, 2, 4, 5, 6, 7],
    ("1977_gombos_dsdp36_falkland", 69): [None, 3, 1, 4, 2, 7, 6, 5],
    ("1977_gombos_dsdp36_falkland", 71): [None, 2, 7, 1, 3, 4, 5, 6, 11, 9, 10, 8],
    ("1977_gombos_dsdp36_falkland", 73): [None, 1, 2, 4, 5, 3, 6, 8, 7, 11, 9, 10],
    ("1977_gombos_dsdp36_falkland", 75): [None, 1, 4, 2, 3, 7, 6, 5],
    ("1977_gombos_dsdp36_falkland", 77): [None, 1, None, None, None, 4, 3, 5, 6],
    ("1977_gombos_dsdp36_falkland", 79): [None, 1, 2, 3, 4, 5, 7, 6],
    ("1977_gombos_dsdp36_falkland", 81): [None, 1, 2, 3, 4, 5, 6, 7],
    ("1977_gombos_dsdp36_falkland", 83): [None, 1, 2, 3, 4, 6, 5],
    ("1977_gombos_dsdp36_falkland", 85): [None, 1, 2, 3, 4, 5, 6],
    ("1977_gombos_dsdp36_falkland", 87): [None, None, None, None, 2, None, 3, 4, 5],
    ("1977_gombos_dsdp36_falkland", 89): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, None],
    ("1977_gombos_dsdp36_falkland", 91): [None, None, None, 3, None, None, None, 5, 4, 7, 6],
    ("1977_gombos_dsdp36_falkland", 93): [None, 1, 2, 3],
    ("1977_gombos_dsdp36_falkland", 95): [None, 2, 1, 3],
    ("1977_gombos_dsdp36_falkland", 97): [None, 1, 2, 4, 3, 5, 6],
    ("1977_gombos_dsdp36_falkland", 99): [None, 1, 2, 4, 3],
    ("1977_gombos_dsdp36_falkland", 101): [None, 1, None, 3, None, None, None, None],
    ("1977_gombos_dsdp36_falkland", 103): [None, 1, 2, 3, 4, 5, 6],
    ("1977_gombos_dsdp36_falkland", 105): [None, 1, 2, 3, 5, 4, 6],
    ("1977_gombos_dsdp36_falkland", 107): [None, None, None, None, None, None, None, None, None, None, None, None],
    ("1977_gombos_dsdp36_falkland", 109): [None, 4, 1, 2, 3, 5, 6, 7, 9, 8, 10],
    ("1977_gombos_dsdp36_falkland", 113): [None, 1, 2],
 # 1976 Schrader (P38) — DSDP 스캔. 쪽마다 앞의 상자 둘(셋)은 머리말 글자라 버린다.
 # **한 번호가 두 장(초점·면을 달리한 짝)을 가리키는 자리가 많다** — 번호가 두 장
 # 사이에 찍혀 있다. 따로 잡히면 `a`·`b` 를 단다(Plate 13 의 `4a`·`4b` 는 원문 표기)
 ("1976_schrader_dsdp35_southern_pacific", 39): [None, None, 1, None, 2, 3, None, 5, 6, None, 9, 10, None, '1b', 11, 16, 15, 13],
 ("1976_schrader_dsdp35_southern_pacific", 41): [None, None, '1a', '1b', '2a', 4, '2b', 3, 5, 6, 7, 19, 17, 18, 14, 15, 16, 9, 10, '11a', '11b', 12, 13, '8a', '8b', 20, 21, 22, 23, 24, '30a', '30b', '31a', '31b', None, '26a', '26b', 27, 28, None, '25a', '25b', 32, 33, 34, 35, '36a', '36b'],
 ("1976_schrader_dsdp35_southern_pacific", 43): [None, None, 1, 2, 3, 4, 5, 6, 17, 13, 14, 15, 16, None, 11, 12, None, 8, 7, '18a', 20, 21, 22, None, 23, 24],
 ("1976_schrader_dsdp35_southern_pacific", 45): [None, None, None, '2a', '2b', '3a', '3b', 4, 5, 6, 7, 15, 14, 16, 13, 9, 10, 11, 12, None, 20, 19, 21, 22, 32, '25a', 17, 18, 30, 31, None, 29, 23, '24b', 28, '25b', 26, 27],
 ("1976_schrader_dsdp35_southern_pacific", 47): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 12, 13, 11, 22, 21, 23, 20, 18, None, 17, '16a', '16b', 19],
 ("1976_schrader_dsdp35_southern_pacific", 49): [None, None, 1, 2, '5a', 3, '4a', '4b', '5b', 6, None, '8a', '9a', '7a', '7b', '8b', '9b'],
 ("1976_schrader_dsdp35_southern_pacific", 51): [None, None, 1, 2, '3a', None, '3b'],
 ("1976_schrader_dsdp35_southern_pacific", 53): [None, None, 1, 2, 4, 3, None, 6, 5, 7],
 ("1976_schrader_dsdp35_southern_pacific", 55): [None, None, None, 1, 3, 4, 5, 6, 13, 12, 14, 11, 7, 8, None],
 ("1976_schrader_dsdp35_southern_pacific", 57): [None, None, 1, None, 4, None, 5],
 ("1976_schrader_dsdp35_southern_pacific", 59): [None, None, None, 10, 9, 8, None, 12, 11],
 ("1976_schrader_dsdp35_southern_pacific", 61): [None, None, 1, 2, 4, 3, None, 6, 7, 5, '12a', '12b', 13, 8, None],
 ("1976_schrader_dsdp35_southern_pacific", 63): [None, None, 1, 2, 3, '4a', '4b', 5, 8, 7, 6, None],
 ("1976_schrader_dsdp35_southern_pacific", 65): [None, None, 1, 2, 3, None, None, 5, '7a', '7b', '8b', 9, 13, None, 12, 14, 11],
 ("1976_schrader_dsdp35_southern_pacific", 67): [None, 1, 2, 3, 6, 7, 8, 11, 9, 10, 13, None, 12, None, None, 14, 15, 19, 20, None, 24, 22, 23, '21a', '21b', 16, 17, 18],
 # 1975 McCollum (P38) — DSDP 스캔. 쪽마다 첫 상자는 머리말 `STRATIGRAPHY` 글자라 버린다
 # (`PLATE N` 은 안 잡힌다). 번호는 그림 오른쪽 아래·옆에 있다
 ("1975_mccollum_dsdp28_southern_ocean", 27): [None, 2, 1, 3, 4, 5, 6],
 ("1975_mccollum_dsdp28_southern_ocean", 29): [None, 1, 2, 4, 3, 5, 6],
 ("1975_mccollum_dsdp28_southern_ocean", 31): [None, 3, 1, 4, 2, 5],
 ("1975_mccollum_dsdp28_southern_ocean", 33): [None, 1, 2, 7, 3, 4, 8, 5, 6, 9],
 ("1975_mccollum_dsdp28_southern_ocean", 35): [None, 1, 2, 3, 4, 7, 5, 8, 6],
 ("1975_mccollum_dsdp28_southern_ocean", 37): [None, 1, 2, 5, 3, 6, 4, 7],
 ("1975_mccollum_dsdp28_southern_ocean", 39): [None, 1, 2, 3, 4],
 ("1975_mccollum_dsdp28_southern_ocean", 41): [None, 2, 3, 1, 5, 4, 6, None, 8, None, 9, 10],
 ("1975_mccollum_dsdp28_southern_ocean", 43): [None, 1, 2, 9, 3, 4, 8, 6, 5, 7],
 ("1975_mccollum_dsdp28_southern_ocean", 45): [None, 1, 3, None, 4, 5, 9, 10, 8, 6, 11, 7],
 ("1975_mccollum_dsdp28_southern_ocean", 47): [None, 1, 2, 4, 5, 6, 3, 8, 7, 9, 13, 10, 11, 12, 14, 15],
 ("1975_mccollum_dsdp28_southern_ocean", 49): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, None, None, None, None, None, None],
 ("1975_mccollum_dsdp28_southern_ocean", 51): [None, 1, 3, 4, 2, 5, 6],
 ("1975_mccollum_dsdp28_southern_ocean", 53): [None, 1, 2, 3, 4, 6, 8, 7, 9, 10, 5],
 ("1975_mccollum_dsdp28_southern_ocean", 55): [None, 1, 2, 3, 4, 6, 7, 9, 5, 8],
 ("1975_mccollum_dsdp28_southern_ocean", 57): [None, 1, 2, 3, 5, 4, 6, 7, 10, 8, 9],
    # 1976 Fenner·Schrader·Wienigk (DSDP 35 부록 III) — 스캔 낱장, 그림이 붙은 자리가 많다
    ("1976_fenner_dsdp35_plankton_southpacific", 31): [None, 1, 2, 3, 4, 5, 6, 7, 8, 16, 13, 14, 15, 9, 10, 11, 12, None, 18, 19, 20, 21, 22, 23, 24, 30, 27, 28, 29, 25, 26, 32, 33, 34, 35, 36, 37, 38, 39],
    ("1976_fenner_dsdp35_plankton_southpacific", 33): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, None, '11b', 17, 14, 12, 13, 15, 16, 19, 20, 21, 22, 23, 24, 26, 27, 28, 25, 29, 30],
    ("1976_fenner_dsdp35_plankton_southpacific", 35): [None, 1, 2, 3, None, None, 6, 7, 8, 9, 10, None, None, 23, None, None, None, None, 14, 24, None, None, 13, None, None, None, None, 27, 28, 29],
    ("1976_fenner_dsdp35_plankton_southpacific", 37): [None, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, None, None, 17, 18, 19, None, 20, 21, 22, 23, 24],
    ("1976_fenner_dsdp35_plankton_southpacific", 39): [None, None, None, None, 7, 10, 8, 9],
    ("1976_fenner_dsdp35_plankton_southpacific", 41): [None, None, 5, 6, 3, None, 7, 8, 9, 11, 12, None],
    ("1976_fenner_dsdp35_plankton_southpacific", 43): [None, 1, None, None, 7, 8, 9, 10, 14],
    ("1976_fenner_dsdp35_plankton_southpacific", 45): [None, 1, 2, 3, 4, None, 5, 8, 9, None, None, None, 14],
    ("1976_fenner_dsdp35_plankton_southpacific", 47): [None, 1, 2, 3, 4, 5, 10, 11, 7, 8, 9, 6, 12, 13, 14, 15, None, None, None, 21, None, None, 26, None, 28, None],
    ("1976_fenner_dsdp35_plankton_southpacific", 49): [None, 1, 2, 3, 4, None, None, None],
    ("1976_fenner_dsdp35_plankton_southpacific", 51): [None, 1, 2, 3, 4, 5, 6, 7, 8, 10, None, None, 11, 12, 13, 14, None, None, 17, 18, None],
    ("1976_fenner_dsdp35_plankton_southpacific", 53): [None, None, None, 4, 7, 8, 9, 10, 13, 14, 12, 11],
    ("1976_fenner_dsdp35_plankton_southpacific", 55): [None, 1, 2, 3, None, None, None, 4, 5, 10, 9, 11, 12, 13],
    ("1976_fenner_dsdp35_plankton_southpacific", 57): [None, 1, 2, 4, 5, 3, 13, 7, 11, None, 8, 9, 12, 10, None],
    # P38 · DSDP 35 부록 IV (Hajós 1976). Plate 25 의 15~19 는 규조가 아니라 버린다
    ("1976_hajos_dsdp35_tasman_eocene", 19): [None, None, 1, 3, 5, 6, 4, 7, 2, 8, 12, 11, 13, 9, 10],
    ("1976_hajos_dsdp35_tasman_eocene", 21): [None, 1, 2, 3, 5, 6, 4, 7, 8],
    ("1976_hajos_dsdp35_tasman_eocene", 23): [None, None, 1, 3, 5, 4, 2, 6, 7, 8, None, None],
    ("1976_hajos_dsdp35_tasman_eocene", 25): [None, 1, 2, 3, 4, 5, 6, 7, None, 8, 9, 12, 13, 14],
    ("1976_hajos_dsdp35_tasman_eocene", 27): [None, 1, 2, 3, 4, 5, 6, 7, 8],
    ("1976_hajos_dsdp35_tasman_eocene", 29): [None, None, 1, 2, 3, 4, 5, 6],
    ("1976_hajos_dsdp35_tasman_eocene", 31): [None, 1, 2, 3, 4, 5],
    ("1976_hajos_dsdp35_tasman_eocene", 33): [None, 1, 3, 4, 5, 6, 2, 7],
    ("1976_hajos_dsdp35_tasman_eocene", 35): [None, None, None, 1, 3, 4, 2, 6, None, None],
    ("1976_hajos_dsdp35_tasman_eocene", 37): [None, None, 1, 2, 3, 4, 5, 7, 6],
    ("1976_hajos_dsdp35_tasman_eocene", 39): [None, None, 1, 2, 3, 4, 5, 6],
    ("1976_hajos_dsdp35_tasman_eocene", 41): [None, 1, 3, 2, 4, 6, 8, 5, 7, 9],
    ("1976_hajos_dsdp35_tasman_eocene", 43): [None, None, 1, 2, 3, 5, 4, 7, 6, 8],
    ("1976_hajos_dsdp35_tasman_eocene", 45): [None, 1, 2, 3, 5, 4, 6, 9, 7, 13, 12, 10, 11, 8],
    ("1976_hajos_dsdp35_tasman_eocene", 47): [None, 1, 3, 6, 5, 7, 4, 2, 8, 11, 12, 9, 10],
    ("1976_hajos_dsdp35_tasman_eocene", 49): [None, None, 1, 2, 3, 4, 5, None, 8, 9, 10, 11, 12, 16, 13, 14, 15],
    ("1976_hajos_dsdp35_tasman_eocene", 51): [None, None, None, 2, 5, 4, 6, 7, 9, 10, 13, 8, 12, 11],
    ("1976_hajos_dsdp35_tasman_eocene", 55): [None, 1, 3, 4, 5, 6, 2, 7, 9, 8, 10, 11, 12],
    ("1976_hajos_dsdp35_tasman_eocene", 57): [None, None, 1, 2, 3, 4, 6, 7, 8, 9, 10, 5, 13, 15, 11, 12, 14],
    ("1976_hajos_dsdp35_tasman_eocene", 59): [None, None, None, 1, 2, 3, 4, 6, 7, 5, 11, 9, 8, 12, 10],
    ("1976_hajos_dsdp35_tasman_eocene", 61): [None, None, 1, 2, 3, 4, 5, 6, 7, 8],
    ("1976_hajos_dsdp35_tasman_eocene", 63): [None, 1, 2, 3, 6, 7, 4, 5, 9, 8],
    ("1976_hajos_dsdp35_tasman_eocene", 65): [None, None, 3, 4, 5, 1, 2, 6, 7, 8, 9, 12, 10, 11],
    ("1976_hajos_dsdp35_tasman_eocene", 67): [None, None, 1, 2, 3, 7, 8, 5, 6, None, 11, 4, 9, 13, 14, None, None, None, None, None],
    # 1991 Fryxell (P38 · 119 ch.36) — SEM 사진을 빈틈없이 붙인 판이라 쪽 전체가
    # 상자 하나로 잡힌다. 버리고 그림은 MANUAL_BOXES 로 잰다(273 Fenner 와 같다)
    ("1991_fryxell_odp119_eucampia", 8): [None],
    ("1991_fryxell_odp119_eucampia", 9): [None],
    ("1991_fryxell_odp119_eucampia", 10): [None],
    ("1991_fryxell_odp119_eucampia", 11): [None],
 # 1977 Fenner (P38 C) — thr 200 · grow 3 · 감싸인 상자 안 걷음(PARAMS). 쪽 번호는 pdf
 ("1977_fenner_dsdp39_atlantic", 61): [1, 5, 4, 6, 2, 3, 15, 7, 9, 8, 10, 11, 12, 13, 14],
 ("1977_fenner_dsdp39_atlantic", 63): [1, 4, 2, 3, 5],
 ("1977_fenner_dsdp39_atlantic", 65): [1, 2, 3, 4, 8, 9, 5, 10, 7, 6],
 ("1977_fenner_dsdp39_atlantic", 67): [1, 2, 3, 4, 12, 5, 6, 8, 9, 7, 10, 11],
 ("1977_fenner_dsdp39_atlantic", 69): [1, 2, '3a', '3b', 6, '4a', '5a', '5b', '4b', 7],
 ("1977_fenner_dsdp39_atlantic", 71): [1, 11, 2, 7, 8, 3, 10, 6, 4, 5, 9],
 ("1977_fenner_dsdp39_atlantic", 73): [1, 9, 8, 3, 4, 5, 2, 6, 7],
 ("1977_fenner_dsdp39_atlantic", 75): [1, 2, 3, None, None, 6, 7],
 ("1977_fenner_dsdp39_atlantic", 77): [1, 2, 3, 6, 4, 5, 7, 9, 8],
 ("1977_fenner_dsdp39_atlantic", 79): [1, None, None, 10, 3, 6, 9, None, None, 4, 13, 11, 5, 14, 7, 12, 8],
 ("1977_fenner_dsdp39_atlantic", 81): [1, 4, 2, 3, 5, 7, 6],
 ("1977_fenner_dsdp39_atlantic", 83): [1, 2, None, 9, 8, 3, 10, 11, 6, 4, 7, 12, 13, 5],
 ("1977_fenner_dsdp39_atlantic", 85): [1, 6, 2, 7, 3, 4, 9, 8, 5],
 ("1977_fenner_dsdp39_atlantic", 87): [1, 7, 2, 3, 8, 4, 6, None],
 ("1977_fenner_dsdp39_atlantic", 89): [1, 2, 4, 10, 7, 11, None, 9, None, 5, 6],
 ("1977_fenner_dsdp39_atlantic", 91): [7, 1, 2, 8, 9, None, 13, 14, 15, 12, None, 10, 17, None, 3, 4],
 ("1977_fenner_dsdp39_atlantic", 93): [1, 8, 9, 10, 11, 12, 13, 15, 16, 14, 20, 21, 17, None, None, 22, 3, 23, 24, None, 5, 6],
 ("1977_fenner_dsdp39_atlantic", 95): [1, 2, 3, 5, 4, 6, 7, 8, 9, None, 13, 10],
 ("1977_fenner_dsdp39_atlantic", 97): [1, 2, 3, 5, 7, 8, 4, 6, 9, 10, 12, 13, 18, 11, None, 17, 14],
 ("1977_fenner_dsdp39_atlantic", 99): [None, 4, 10, 6, 5, 9, 8, 1, 11, 7, 12, 18, 13, 19, 17, 15, 16, 14],
 ("1977_fenner_dsdp39_atlantic", 101): ['2a', '2b', 1, 5, 3, 4, 6, 16, 9, 17, 7, 11, 8, 15, '10a', 12, '10b', 13, 14],
 ("1977_fenner_dsdp39_atlantic", 103): [4, 1, 5, 2, 6, None, 7, 10, 9, 11, '14a', '14b', 15, None, None, None, 8, 13, None, 12, None, None],
 ("1977_fenner_dsdp39_atlantic", 105): [5, 1, 12, 13, 9, 6, 14, 2, 8, 7, 3, 15, 11, 16, 10, 4, None],
 ("1977_fenner_dsdp39_atlantic", 107): [7, 8, 11, 10, 1, 6, 2, 9, 3, 4, 14, 18, 15, 12, 13, 5, 16, 17],
 ("1977_fenner_dsdp39_atlantic", 109): [3, 2, None, 4, 6, 1, 12, 8, 9, 7, None, 10, None, '11b', '11a', 14, 13, None],
 ("1977_fenner_dsdp39_atlantic", 111): [1, 3, 4, 5, 8, 7, None, 9, 2, 6, 10, 18, 12, 11, 15, 14, 13, 16, 17],
 ("1977_fenner_dsdp39_atlantic", 113): [1, 2, 3, 4, 6, 7, 5, 8, 9, 10, 11, 16, '13a', 14, 12, '13b', 15],
 ("1977_fenner_dsdp39_atlantic", 115): [1, 2, None, 3, 5, 6, 11, 8, 9, 10],
 ("1977_fenner_dsdp39_atlantic", 117): [1, 2, 3, 4, 5, 6, 7, 9, 8],
 ("1977_fenner_dsdp39_atlantic", 119): [1, 5, 6, 7, 9, 8, 2, 3, 4, 11, 10, 17, 13, 12, 18, 14, 15, 23, 16, 22, 19, 20, 24, 31, 25, 21, 27, 28, None, 29],
 ("1977_fenner_dsdp39_atlantic", 121): [1, 2, 3, None, 4, 5, 10, 7, 6, 11, None, None, 9, None, None, 12, None, 13, 14, 15, 16],
 ("1977_fenner_dsdp39_atlantic", 123): [1, None, 3, 4, 6, 7, 8, 5, 15, 9, 10, 11, 14, 17, 31, 12, 30, None, 16, 18, 21, 22, 19, 25, None, 23, 24, 26],
 ("1977_fenner_dsdp39_atlantic", 125): [1, 4, 2, 3, 5, 6, 18, 7, 19, 20, 8, 17, None, 22, 23, 16, None, 15, 21, None, None, 13, 14],
 ("1977_fenner_dsdp39_atlantic", 127): [1, 3, 4, 5, 11, 6, 13, 7, 2, 8, 9, 12, 15, 14, 16, 10, 24, 17, 23, 25, 20, 22, 18, 21, 19, 27, 26, 28, 30, 34, 29, 32, 31, 33],
 ("1977_fenner_dsdp39_atlantic", 129): [1, None, 3, 4, 5, None, None, 10, 9, 11, 13, 18, 17, None, 14, 15, 16, 23, 24, 26, 22, 25, 20, 21],
 ("1977_fenner_dsdp39_atlantic", 131): [1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, 13, 12, 14, 15, 16],
 ("1977_fenner_dsdp39_atlantic", 133): [1, 2, 3, 4, 5, None, 7, 6, 11, None, 8, 13, 15, 9, 19, 20, 18],
}

# 1990 Gersonde & Burckle — 닿아 있는 원반 쌍은 자동 상자 하나를 둘로 가른다
# (겹치는 폭은 pad 로 이웃이 조금 들어오는 정도 · 207 과 같은 방침). 좌표는
# 200dpi · margin 0.03,0.05,0.03,0.235 로 트림한 이미지 위다
MANUAL_BOXES.update({
    ("1990_gersonde_burckle_odp113_weddell", 26): {
        11: (507, 1247, 594, 1510),     # 자동 상자 24+25
    },
    ("1990_gersonde_burckle_odp113_weddell", 27): {
        2: (743, 174, 955, 445), 3: (925, 174, 1184, 445),
        4: (764, 464, 960, 694), 5: (945, 464, 1136, 694),
        16: (824, 1371, 988, 1546), 17: (968, 1371, 1143, 1546),
    },
    ("1990_gersonde_burckle_odp113_weddell", 28): {
        1: (117, 153, 505, 619), 2: (430, 153, 892, 619),
        3: (928, 151, 1210, 478), 4: (1180, 151, 1474, 478),
    },
})

# 2002 Iwai & Winter — 바탕이 연한 타일이라 자동 상자가 조각만 잡았거나, 다른
# 개체 둘이 붙어 한 상자가 된 자리. 좌표는 200dpi · margin 0 렌더 위다
MANUAL_BOXES.update({
    ("2002_iwai_winter_odp178_peninsula_taxonomy", 52): {
        8: (770, 767, 869, 1040),
        27: (1257, 1487, 1366, 1612),
        28: (1188, 1634, 1414, 1821),
    },
    ("2002_iwai_winter_odp178_peninsula_taxonomy", 53): {
        1: (237, 481, 514, 767),
        2: (619, 480, 868, 728),
    },
    ("2002_iwai_winter_odp178_peninsula_taxonomy", 57): {
        4: (254, 898, 598, 1267),
        5: (598, 898, 956, 1267),
    },
})

# 1992 Harwood & Maruyama — 밝아서 조각이 났거나, 두 장 짝이 둘로 갈리지 않고
# 이웃까지 묶였거나, 아예 안 잡힌 그림. 좌표는 200dpi 렌더에서 `margin` 을 걷은 뒤다
MANUAL_BOXES.update({
    ("1992_harwood_maruyama_odp120_kerguelen", 33): {4: (60, 448, 656, 856), 9: (1232, 762, 1418, 938)},
    ("1992_harwood_maruyama_odp120_kerguelen", 34): {2: (340, 34, 426, 670), 7: (116, 756, 422, 1042)},
    ("1992_harwood_maruyama_odp120_kerguelen", 35): {6: (98, 412, 350, 662)},
    ("1992_harwood_maruyama_odp120_kerguelen", 36): {4: (590, 26, 774, 217), 5: (818, 33, 1072, 282), 12: (1206, 322, 1514, 630)},
    ("1992_harwood_maruyama_odp120_kerguelen", 37): {10: (1346, 360, 1454, 930)},
    ("1992_harwood_maruyama_odp120_kerguelen", 38): {1: (90, 16, 294, 614), 12: (680, 648, 1058, 880), 13: (1076, 633, 1510, 824),
              21: (1111, 946, 1194, 1390), 22: (1236, 870, 1499, 1416)},
    ("1992_harwood_maruyama_odp120_kerguelen", 39): {1: (70, 26, 302, 382), 2: (400, 16, 620, 350), 3: (720, 34, 948, 360),
              4: (1040, 34, 1292, 342), 5: (1353, 23, 1477, 337), 6: (70, 524, 288, 806),
              7: (374, 541, 604, 806), 8: (712, 503, 936, 832), 9: (1016, 506, 1242, 774),
              10: (1346, 474, 1430, 784), 11: (66, 922, 324, 1376), 12: (394, 926, 514, 1354),
              13: (586, 955, 692, 1352), 14: (748, 960, 960, 1354), 15: (1022, 838, 1204, 1384),
              16: (1276, 803, 1354, 1390), 17: (1403, 870, 1477, 1390)},
    ("1992_harwood_maruyama_odp120_kerguelen", 40): {3: (486, 36, 642, 657), 4: (670, 48, 850, 526), 5: (866, 43, 987, 714),
              6: (1050, 34, 1194, 604), 7: (1246, 40, 1357, 518), 8: (1378, 53, 1504, 460),
              11: (1222, 572, 1507, 864), 13: (394, 793, 634, 1412), 14: (672, 988, 844, 1376),
              15: (896, 1046, 1194, 1426), 16: (1236, 938, 1337, 1422)},
    ("1992_harwood_maruyama_odp120_kerguelen", 44): {13: (80, 1072, 410, 1394)},
    ("1992_harwood_maruyama_odp120_kerguelen", 45): {3: (800, 40, 1042, 280)},
    ("1992_harwood_maruyama_odp120_kerguelen", 46): {14: (926, 652, 1066, 792)},
    ("1992_harwood_maruyama_odp120_kerguelen", 48): {13: (658, 952, 1088, 1374)},
    ("1992_harwood_maruyama_odp120_kerguelen", 49): {9: (1210, 44, 1306, 660), 25: (664, 1188, 722, 1402)},
    ("1992_harwood_maruyama_odp120_kerguelen", 51): {5: (76, 372, 312, 632)},
})

# 113 ch.25·26 — 도판째로 잡혔거나 닿아 하나가 된 그림. 여백 걷은 쪽(200 dpi)에 100px 격자를 얹어 읽었다
MANUAL_BOXES.update({
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 21): {1: (30, 170, 762, 986), 2: (624, 170, 1434, 986), 3: (37, 938, 171, 1594), 4: (181, 927, 336, 1594), 5: (357, 1077, 522, 1594), 6: (528, 1055, 693, 1594), 7: (709, 1007, 1013, 1365), 8: (975, 1007, 1327, 1370), 9: (704, 1375, 842, 1588), 10: (837, 1380, 1007, 1588), 11: (1029, 1380, 1199, 1583), 12: (1215, 1380, 1386, 1588)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 22): {9: (957, 1125, 1530, 1489)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 23): {23: (1057, 1020, 1218, 1484), 24: (1208, 1020, 1390, 1484)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 29): {1: (204, 117, 393, 570), 2: (400, 120, 516, 430), 3: (526, 117, 640, 445), 7: (47, 117, 692, 807), 8: (723, 267, 1226, 760), 9: (896, 105, 1415, 671), 5: (1074, 110, 1158, 393), 6: (1161, 117, 1253, 393)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 30): {3: (1058, 147, 1510, 497), 7: (108, 1091, 547, 1508)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 33): {2: (522, 139, 946, 554), 8: (528, 1100, 1122, 1493)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 34): {4: (1160, 150, 1470, 405), 5: (1160, 358, 1465, 600)},
    ("1990_gersonde_harwood_odp113_cretaceous_vegetative", 38): {5: (1019, 146, 1367, 469), 6: (1151, 302, 1500, 656), 11: (519, 568, 1156, 995), 12: (516, 1005, 1011, 1511)},
    ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 14): {3: (1058, 117, 1510, 574)},
    ("1990_harwood_gersonde_odp113_cretaceous_resting_spores", 23): {1: (47, 214, 565, 769), 2: (486, 214, 947, 774), 7: (748, 1161, 1104, 1559), 8: (1098, 1159, 1442, 1564)},
})

# 1991 Baldauf & Barron — 밝은 띠에서 위아래로 갈렸거나 가운데 홈만 잡힌 그림
MANUAL_BOXES.update({
    ("1991_baldauf_barron_odp119_kerguelen_prydz", 50): {7: (780, 656, 936, 1316), 9: (1190, 798, 1266, 1330)},
    ("1991_baldauf_barron_odp119_kerguelen_prydz", 52): {2: (350, 56, 528, 586), 14: (1038, 854, 1224, 1432)},
})

# 1990 Gersonde — SEM 부분 확대의 오른쪽 밝은 테두리에서 상자가 끊겼다
MANUAL_BOXES.update({
    ("1990_gersonde_odp113_taxonomy", 10): {6: (798, 1080, 1482, 1498)},
})

# 1991 Fenner — 검은 바탕 사진판. 번호·축척 막대가 들도록 아래를 넉넉히 잡았다
MANUAL_BOXES.update({
    ("1991_fenner_odp114_pliocene_quaternary", 23): {1: (40, 160, 845, 960), 2: (900, 195, 1400, 510),
                3: (40, 960, 705, 1610), 4: (730, 660, 1455, 1610)},
    ("1991_fenner_odp114_pliocene_quaternary", 24): {1: (130, 160, 760, 830), 2: (830, 180, 1465, 850),
                3: (130, 830, 650, 1590), 4: (830, 915, 1465, 1590)},
    ("1991_fenner_odp114_pliocene_quaternary", 25): {1: (70, 20, 715, 560), 2: (775, 20, 1430, 570),
                3: (70, 600, 525, 1410), 4: (630, 565, 820, 1410),
                5: (830, 680, 1430, 1350)},
})

# 1983 Ciesielski — Plate 3 의 4 는 5 와 겹쳐 붙은 SEM 이라 상자가 왼쪽을 잘랐다
MANUAL_BOXES.update({
    ("1983_ciesielski_dsdp71_subantarctic", 27): {4: (95, 765, 795, 1345)},
    ("1983_gombos_dsdp71_middle_eocene", 13): {1: (75, 185, 405, 540), 2: (425, 185, 752, 540), 3: (770, 185, 1100, 540), 4: (1122, 185, 1452, 540)},
    ("1983_gombos_dsdp71_middle_eocene", 16): {4: (836, 690, 1425, 1085)},
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 46): {1: (145, 210, 535, 800), 2: (620, 215, 1003, 595), 3: (1085, 220, 1468, 598),
        4: (615, 665, 997, 1045), 5: (1083, 668, 1462, 1050), 6: (608, 1110, 992, 1492),
        7: (1077, 1113, 1457, 1492), 8: (172, 875, 510, 1195), 9: (205, 1250, 460, 1520)},
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 49): {2: (140, 445, 442, 945)},
    ("1983_gombos_ciesielski_dsdp71_eocene_miocene", 51): {1: (200, 250, 475, 745), 3: (795, 250, 1130, 700), 6: (590, 840, 915, 1165), 7: (1050, 845, 1372, 1145)},
})

# 1976 Schrader — 이웃 그림끼리 붙어 한 상자가 된 자리와, 끝이 옅어 상자가
# 잘린 자리. 프로브(축소해 보인 것)를 읽어 원래 좌표로 옮겼다
MANUAL_BOXES.update({
    ("1976_schrader_dsdp35_southern_pacific", 39): {'1a': (238, 147, 334, 636), 4: (584, 155, 702, 1078), 17: (706, 160, 807, 1311), 12: (796, 1045, 885, 1919), 7: (1006, 160, 1115, 1371), 8: (1106, 160, 1230, 1073), 14: (1023, 1311, 1134, 1919)},
    ("1976_schrader_dsdp35_southern_pacific", 41): {29: (1344, 1316, 1415, 1558), 37: (1316, 1580, 1415, 1964)},
    ("1976_schrader_dsdp35_southern_pacific", 43): {9: (408, 688, 507, 1085), '18b': (317, 1079, 487, 1930), 10: (529, 644, 674, 1063), 19: (509, 1074, 661, 1919)},
    ("1976_schrader_dsdp35_southern_pacific", 45): {1: (155, 180, 271, 1012), '8a': (155, 1023, 271, 1543), '8b': (280, 1026, 393, 1537), '24a': (280, 1537, 376, 1924)},
    ("1976_schrader_dsdp35_southern_pacific", 55): {2: (456, 187, 687, 1049), 9: (467, 1060, 577, 1912), 10: (569, 1162, 643, 1615)},
    ("1976_schrader_dsdp35_southern_pacific", 57): {2: (156, 900, 897, 1442), 3: (902, 986, 1448, 1415)},
    ("1976_schrader_dsdp35_southern_pacific", 59): {1: (152, 182, 629, 674), 2: (627, 188, 1043, 607), 3: (1038, 182, 1435, 607), 4: (152, 679, 569, 1104), 5: (569, 618, 966, 1021), 6: (999, 618, 1182, 817), 7: (1215, 624, 1380, 801)},
    ("1976_schrader_dsdp35_southern_pacific", 61): {9: (574, 1368, 684, 1484), 10: (706, 1368, 819, 1484), 11: (841, 1368, 954, 1484), 14: (466, 1506, 899, 1942), 15: (899, 1418, 1423, 1942)},
    ("1976_schrader_dsdp35_southern_pacific", 65): {4: (153, 640, 410, 1212), '8a': (153, 1195, 304, 1710), 6: (761, 684, 1046, 1262), 10: (811, 1286, 1168, 1514), 15: (813, 1289, 1428, 1970)},
    ("1976_schrader_dsdp35_southern_pacific", 67): {4: (154, 599, 220, 1572), 5: (234, 594, 343, 1574)},
})

# 1975 McCollum — Plate 8 의 7 은 몸통과 오른쪽 띠가 둘로 잡혀 합쳤다. Plate 10 의 2 는
# 위 끝이 옅어 잘렸다. Plate 12 의 11~14 는 옅은 껍데기(띠 둘레)까지가 한 개체라
# 진한 몸통만 잡힌 상자를 버리고 다시 그렸다
MANUAL_BOXES.update({
    ("1975_mccollum_dsdp28_southern_ocean", 41): {7: (454, 1179, 590, 1875)},
    ("1975_mccollum_dsdp28_southern_ocean", 45): {2: (580, 215, 738, 903)},
    ("1975_mccollum_dsdp28_southern_ocean", 49): {11: (165, 1222, 385, 1872), 12: (468, 1222, 694, 1883), 13: (816, 1340, 1055, 1876), 14: (1144, 1358, 1390, 1872)},
})

# 1975 Hajós (DSDP 29 ch.26) — 스캔 권. TEM 조각 사진은 밝은 바탕에서 조각나
# 손 상자로 잰다. Plate 22 의 인쇄 번호는 1·2·3·4·6·7(5 없음)이라 캡션 5·6 을
# 인쇄 6·7 자리에 둔다(기재문으로 맞췄다). Plate 37 의 5·6(Acanthosphaeridium)은 뺐다
ASSIGN.update({
    ("1975_hajos_dsdp29_cretaceous", 31): [None, 1, 3, 7, 4, 8, 2, 5, 6, 13, 14, 9, 12, 10, 15, 17, 16, 11, 18],
    ("1975_hajos_dsdp29_cretaceous", 33): [None, None, 3, 1, 2, 5, 6, 4, 11, 7, 8, 12, 10, 9],
    ("1975_hajos_dsdp29_cretaceous", 34): [1, 2, None, None, None, 4, 5, None, None, None, None, None, None, None, None, 6, 7],
    ("1975_hajos_dsdp29_cretaceous", 36): [1, 2, 3, 5, 4, 6, 7, 8, 11, 12, 13, 14, 9, 17, 10, 15, 16],
    ("1975_hajos_dsdp29_cretaceous", 38): [3, 4, 1, 2, 5, 6, 7, 11, 13, 10, 8, 9, 14, None, 17, 18, 20, 15, 21, 23, 22, 19, 24],
    ("1975_hajos_dsdp29_cretaceous", 40): [1, 4, 7, 2, 5, 6, 3, 8, 9, 12, 10, 11, 13, 14],
    ("1975_hajos_dsdp29_cretaceous", 42): [1, 2, 5, 3, 4, 6, 8, 7, 9, 10, 11, 12, 13, 14, 15],
    ("1975_hajos_dsdp29_cretaceous", 44): [1, 2, 3, 4, 7, 8, 5, 6, 9, 11, 15, 10, 12, 16, 13, 14],
    ("1975_hajos_dsdp29_cretaceous", 45): [None, None, 1, 2, 3, 4, 5, 6, 7, 9, 11, 8, 10],
    ("1975_hajos_dsdp29_cretaceous", 47): [None, None, 1, 2, 3, 5, 6, 4, 7, 8, 11, 12, 9, 10],
    ("1975_hajos_dsdp29_cretaceous", 49): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 13, 9, 10, 11, 12, 14, 16, 15],
    ("1975_hajos_dsdp29_cretaceous", 51): [None, 3, 7, 1, 4, 5, 6, 2, 8, 9, 11, 13, 14, 10, 12, 15, 17, 18, 19, 20, 16, 21, 22],
    ("1975_hajos_dsdp29_cretaceous", 53): [None, None, None, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14, 8, 9, 10, 11, 15, 16, 17, 18, 19, 22, 20, 21, 23, 24, 25, 26],
    ("1975_hajos_dsdp29_cretaceous", 61): [None, None, None, 2, 1, 3, 4, 5, None, None, None],
    ("1975_hajos_dsdp29_cretaceous", 63): [None, None, None, 2, 1, 3, 4, None, 5, None, 6, None],
    ("1975_hajos_dsdp29_cretaceous", 64): [1, 2, 3, 4, 5, None, 6],
    ("1975_hajos_dsdp29_cretaceous", 66): [1, 2, 3, 4, None, None, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 68): [1, 2, None, 4, None, None, None, None, None, None, None, None, None, None, None, None, None, None, None, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 70): [1, 2, None, None, 4, None, None, None, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 71): [None, None, None, 3, 4, 5, 6, None],
    ("1975_hajos_dsdp29_cretaceous", 73): [None, None, 1, None, 3, 6, 5],
    ("1975_hajos_dsdp29_cretaceous", 75): [None, 1, 2, None, 4],
    ("1975_hajos_dsdp29_cretaceous", 77): [None, None, None, 3, None, 4, 5, 6, 8, 7, None, 9],
    ("1975_hajos_dsdp29_cretaceous", 79): [None, None, 1, 2, None, None, None, None, 4, None, 5, None, 6],
    ("1975_hajos_dsdp29_cretaceous", 80): [None, 2, 1, 3, 4, 6, 5],
    ("1975_hajos_dsdp29_cretaceous", 82): [1, 2, 4, 3, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 83): [None, None, 1, 2, 3, None, None, None, 4, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 85): [None, 1, None, None, 2, 3, 4, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 86): [None, 2, 1, 3, 4, 5, 6, None],
    ("1975_hajos_dsdp29_cretaceous", 88): [1, 2, 3, None, 4, 5, 6, 7],
    ("1975_hajos_dsdp29_cretaceous", 89): [None, None, None, 1, 2, 3, 4, 5, 6, None, 7, None, None],
    ("1975_hajos_dsdp29_cretaceous", 91): [None, None, 1, 2, 3, 4, 5, 6],
    ("1975_hajos_dsdp29_cretaceous", 92): [1, None, 3, None, None],
    ("1975_hajos_dsdp29_cretaceous", 94): [2, 1, 3, 4, 5, 6],
})

MANUAL_BOXES.update({
    ("1975_hajos_dsdp29_cretaceous", 34): {3: (177, 947, 530, 1303)},
    ("1975_hajos_dsdp29_cretaceous", 38): {12: (385, 790, 506, 914), 16: (462, 914, 553, 1178)},
    ("1975_hajos_dsdp29_cretaceous", 61): {6: (779, 1382, 1431, 2005)},
    ("1975_hajos_dsdp29_cretaceous", 68): {3: (203, 806, 853, 1407)},
    ("1975_hajos_dsdp29_cretaceous", 70): {3: (189, 804, 831, 1396)},
    ("1975_hajos_dsdp29_cretaceous", 71): {1: (132, 160, 784, 771), 2: (804, 160, 1443, 771)},
    ("1975_hajos_dsdp29_cretaceous", 73): {2: (795, 163, 1445, 776), 4: (795, 780, 1445, 1396)},
    ("1975_hajos_dsdp29_cretaceous", 75): {3: (798, 806, 1430, 1414), 5: (798, 1421, 1430, 2013)},
    ("1975_hajos_dsdp29_cretaceous", 79): {3: (119, 804, 767, 1405)},
    ("1975_hajos_dsdp29_cretaceous", 92): {2: (879, 188, 1512, 802), 4: (879, 807, 1512, 1421)},
})
# 1977 Gombos — 큰 원반·삼각 개체가 밝은 띠에서 조각나(Plate 29·31·36·39),
# SEM 한 장이 겹친 상자 셋으로(Plate 24 의 2), 가장자리 띠가 따로(Plate 10 의 2)
# 잡혔다. 조각을 버리고 그림 하나를 감싸게 다시 그렸다
MANUAL_BOXES.update({
    ("1977_gombos_dsdp36_falkland", 49): {2: (517, 855, 1112, 1255)},
    ("1977_gombos_dsdp36_falkland", 77): {2: (742, 291, 1390, 815)},
    ("1977_gombos_dsdp36_falkland", 87): {1: (234, 300, 662, 726)},
    ("1977_gombos_dsdp36_falkland", 91): {1: (232, 296, 579, 973), 2: (636, 282, 982, 973)},
    ("1977_gombos_dsdp36_falkland", 101): {2: (754, 512, 1403, 1089), 4: (757, 1183, 1397, 1760)},
    ("1977_gombos_dsdp36_falkland", 107): {1: (852, 258, 1464, 789), 2: (258, 560, 888, 1083), 3: (758, 1093, 1489, 1654), 4: (440, 1121, 624, 1868)},
})

# 1986 Akiba (DSDP 87 ch.6 · P38 B) — 같은 개체의 두 면(LM 초점 둘)이 나란히
# 붙은 그림이 많다. 자동이 둘로 가른 자리는 `Na`·`Nb`(왼쪽부터)로 따로 둔다(1985 와
# 같은 방식). Plate 29 의 3 은 인쇄돼 있는데 캡션에 없어 버린다(`None`)
ASSIGN.update({
    ("1986_akiba_dsdp87_north_pacific", 60): [1, 2, 3, 5, 4, 6],
    ("1986_akiba_dsdp87_north_pacific", 61): [1, 2, 3, 4, 5, 8, 6, 7],
    ("1986_akiba_dsdp87_north_pacific", 62): [3, 1, 2, 4, 5, 6],
    ("1986_akiba_dsdp87_north_pacific", 63): [1, None, None, None, 3, 5, 6, 4, 7, 9, 11, 13, 8, 10, 12],
    ("1986_akiba_dsdp87_north_pacific", 64): [1, 3, 2, 4, 6, None, None, 8, 9],
    ("1986_akiba_dsdp87_north_pacific", 65): [1, 2, 3, 4, 9, 8, 6, None, 10, None, 7],
    ("1986_akiba_dsdp87_north_pacific", 66): ['1a', '1b', '2a', '2b', '3a', '3b', 4, '5a', '5b', '6a', '6b'],
    ("1986_akiba_dsdp87_north_pacific", 67): [1, 3, 2, 6, 4, 5, 7, 8, 10, 9, 11, 12, 13],
    ("1986_akiba_dsdp87_north_pacific", 68): [1, 2, '4a', '4b', 3, 5, 6],
    ("1986_akiba_dsdp87_north_pacific", 69): [1, 2, 3, 4, 7, '5a', '5b', 6],
    ("1986_akiba_dsdp87_north_pacific", 70): [1, 2, 6, '3a', '3b', 5, 7, 4, None, '9a', '9b', None],
    ("1986_akiba_dsdp87_north_pacific", 71): [2, 1, 4, 3, 5, 8, 6, 7],
    ("1986_akiba_dsdp87_north_pacific", 72): [1, 2, 5, '4a', '4b', 3, '6a', '6b', 8, '7a', '7b', 11, 9, 10],
    ("1986_akiba_dsdp87_north_pacific", 73): [1, 3, 5, 6, '2a', '2b', 4, 7, 8, '10b', '10a', 9, '11a', '11b', 13, '12b', '12a'],
    ("1986_akiba_dsdp87_north_pacific", 74): [1, 2, 3, '4a', '4b', '5a', '5b', 6, 8, '7a', '7b'],
    ("1986_akiba_dsdp87_north_pacific", 75): [1, 2, 3, 6, 4, 5, 11, 10, 7, 8, 9],
    ("1986_akiba_dsdp87_north_pacific", 76): [1, 2, 3, 7, 8, 4, 5, None, 6, 9, 16, 10, 14, 15, 11, 12, 13],
    ("1986_akiba_dsdp87_north_pacific", 77): [1, 3, 10, 2, 4, 9, 11, 5, 7, 6, 8],
    ("1986_akiba_dsdp87_north_pacific", 78): ['2a', '2b', 4, 5, 6, 1, None, '8b', 10, '7a', '7b', '8a', 9, 11, '12a', '12b', 13, 14, 17, '16a', '16b', 19, 20, 18, '15a', '15b'],
    ("1986_akiba_dsdp87_north_pacific", 79): [1, 2, 7, 3, '4a', '4b', '5a', '5b', '6a', '6b', '10a', '10b', '11c', '11a', '11b', '8a', '8b', 9, '18a', '18b', '12a', '12b', 15, 16, '13a', '13b', 14, '17a', '17b', 19],
    ("1986_akiba_dsdp87_north_pacific", 80): ['1a', '1b', 2, 6, 9, 3, 4, 5, 8, 7, 10, 11, 13, 12, 14, 18, 15, 16, 17, '19a', '19b'],
    ("1986_akiba_dsdp87_north_pacific", 81): [1, '3a', '3b', '4a', '4b', 5, '2a', '2b', '2c', 8, 12, '7a', '7b', '9a', '9b', 6, '10a', '10b', '11a', '11b'],
    ("1986_akiba_dsdp87_north_pacific", 82): ['1a', '1b', '2a', '2b', 3, 4, '5a', '5b', '9a', '9b', '6a', '6b', 7, 8, '14a', '14b', '11a', '11b', 12, 13, '10a', '10b'],
    ("1986_akiba_dsdp87_north_pacific", 83): [2, 3, 5, 7, 8, 9, 6, 1, 10, 4, 13, 11, '12a', '12b', '17a', '17b', 18, 19, 15, '20a', '20b', 21, 14, 16],
    ("1986_akiba_dsdp87_north_pacific", 84): [2, '3a', '3b', 4, 5, 6, '7a', '7b', 8, 9, 10, 1, 14, '15a', '15b', '16a', '16b', 17, 11, 12, 13, 23, 24, 26, 27, 19, 20, 21, 22, 25, 18, 31, '28a', '28b', 32, '30a', '30b', '29a', '29b'],
    ("1986_akiba_dsdp87_north_pacific", 85): [1, 2, 4, 5, 6, '7a', '7b', 8, 9, 3, '16a', '16b', 17, '14a', '14b', '15a', '15b', '10a', '10b', '12a', '12b', '13a', '13b', 24, 18, 19, '11a', '11b', 23, '27a', '27b', 22, '26a', '26b', 20, 21, 25],
    ("1986_akiba_dsdp87_north_pacific", 86): [1, '2a', '2b', 3, '5a', '5b', '6a', '6b', 4, '9a', '9b', 10, '11a', '11b', 7, 8, '12a', '12b', '13a', '13b', '14a', '14b', 17, None, '15a', '15b', 16, None, 21, 19, 20, 24, '23a', '23b', '25a', '25b', '26a', '26b', 22],
    ("1986_akiba_dsdp87_north_pacific", 87): ['1a', '1b', '2a', '2b', 3, 4, '5a', '5b', '5c', 6, '7a', '7b', 8, '9a', '9b', 11, '12a', '12b', '13a', '13b', 10, '18a', '18b', '16a', '16b', '17a', '17b', 15, 14],
    ("1986_akiba_dsdp87_north_pacific", 88): [1, '11a', '11b', 2, 10, 6, 4, None, 8, 7, 12, 5, 9, 13, 15, '16a', '16b', 17, 14],
    ("1986_akiba_dsdp87_north_pacific", 89): [1, 2, 4, 5, 7, 3, 6, 11, 10, 13, 8, 9, 12],
})

# 1986 Akiba — 옅은 원반이 안 잡히거나(Plate 5 의 5) 조각으로 갈린 자리, 끼워 넣은 확대
# (Plate 11 의 8)는 그림 하나를 감싸게 손으로 잰다
MANUAL_BOXES.update({
    ("1986_akiba_dsdp87_north_pacific", 63): {2: (701, 255, 1375, 642)},
    ("1986_akiba_dsdp87_north_pacific", 64): {5: (1270, 655, 1440, 850), 7: (815, 929, 1248, 1127)},
    ("1986_akiba_dsdp87_north_pacific", 65): {5: (141, 1162, 488, 1507)},
    ("1986_akiba_dsdp87_north_pacific", 70): {8: (952, 992, 1438, 1527)},
    ("1986_akiba_dsdp87_north_pacific", 78): {3: (675, 200, 745, 537)},
    ("1986_akiba_dsdp87_north_pacific", 86): {18: (1282, 936, 1371, 1172)},
})


# 1973 Koizumi (DSDP 19 ch.30) — 스캔 권. 쪽마다 첫 상자는 머리글이라 버린다.
# p39 의 2~5, p41 의 5·6 은 맞닿아 한 상자로 잡혀 손으로 쟀다. p45 의 40·41 은
# 29 의 상자 안에 들어앉아 따로 잰다(29 크롭에는 둘이 비친다 — 사각형으로 못 가른다)
ASSIGN.update({
    ("1973_koizumi_dsdp19_north_pacific", 37): [None, 3, 4, 1, 2, 5, 7, 8, 6, 9, 10, 13, 11, 12, 14],
    ("1973_koizumi_dsdp19_north_pacific", 39): [None, 1, None, 6, 7, 9, 8, 11, 12, 13, 10, 15, 16, 14],
    ("1973_koizumi_dsdp19_north_pacific", 41): [None, 2, 3, 4, 1, 8, 7, None, 9, 10, 11, 14, 12, 13],
    ("1973_koizumi_dsdp19_north_pacific", 43): [None, 1, 2, 5, 6, 3, 4, 7, 12, 10, 9, 8, 13, 11, 14, 15, 16, 17, 18],
    ("1973_koizumi_dsdp19_north_pacific", 45): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16, 17, 10, 11, 19, 20, 21, 24, 25, 18, 22, 23, 26, 12, 13, 27, 28, 32, 29, 30, 31, 34, 35, 39, 36, 33, 37, 38],
    ("1973_koizumi_dsdp19_north_pacific", 47): [None, 1, 2, 3, 4, 5, 6, 7, 8, 13, 9, 11, 12, 10, 15, 16, 14, 17],
    ("1973_koizumi_dsdp19_north_pacific", 49): [None, 1, 2, 4, 5, 6, 7, 11, 10, 8, 3, 9, 14, 15, 12, 13, 20, 19, 18, 16, 17, 22, 21, 23, 24, 26, 27, 29, 25, 28],
    ("1973_koizumi_dsdp19_north_pacific", 51): [None, None, 1, 3, 5, 6, 2, 4, 13, 7, 10, 16, 14, 11, 8, 15, 12, 9],
})
MANUAL_BOXES.update({
    ("1973_koizumi_dsdp19_north_pacific", 39): {2: (518, 238, 890, 615), 3: (888, 235, 1152, 525), 4: (1150, 235, 1500, 612), 5: (910, 505, 1292, 858)},
    ("1973_koizumi_dsdp19_north_pacific", 41): {5: (828, 648, 1156, 992), 6: (1154, 648, 1482, 992)},
    ("1973_koizumi_dsdp19_north_pacific", 45): {40: (152, 1200, 246, 1692), 41: (244, 1200, 332, 1692)},
})

# Schrader 1973 (DSDP 18) — 도판이 빽빽해 상자가 자주 붙는다. 붙은 상자는 None 으로
# 버리고 그 안의 그림을 손 상자로 쟀다. Plate 18 은 일곱 상자가 전부 여럿을 물어 18개를
# 다 손으로 쟀다. Plate 2 의 28 은 위아래 두 쪽(초점을 달리한 두 장)을 한 상자로 묶었다
ASSIGN.update({
    ("1973_schrader_dsdp18_northeast_pacific", 75): [None, 8, 9, 10, 11, 1, 2, 3, 4, 5, 6, 7, 21, 22, 20, 18, 19, 16, 17, 15, 14, 12, 13, 23, 24, 31, 32, 33, 25, 26, 27, 28, 29, 30, 36, 34, 35, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47],
    ("1973_schrader_dsdp18_northeast_pacific", 77): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 25, 22, 23, 24, 20, 21, 18, 19, 16, 17, 14, 15, 26, 27, None, 29, 30, 31, 32, 33, 34, None, 35, 37, 47, 36, 38, 39, 40, 41, 42, 43, 44, 45, 46],
    ("1973_schrader_dsdp18_northeast_pacific", 79): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 27, 28, 29, 24, 25, 26, 32, 30, 31],
    ("1973_schrader_dsdp18_northeast_pacific", 81): [None, 1, 2, 4, 7, 8, 9, 10, 11, 3, 5, 6, 18, 19, 17, 24, 25, 22, 23, 20, 21, 14, 15, 16, 13, 12],
    ("1973_schrader_dsdp18_northeast_pacific", 83): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 22, 21, 20, 19, 10, 16, 17, 11, 12, 15, 18, 13, 14, 23, 34, 24, 25, 27, 28, 29, 30, 31, 32, 33, 26, 35, 39, 40, 41, None, 37, 38, 42, 36],
    ("1973_schrader_dsdp18_northeast_pacific", 85): [None, None, 20, 21, 17, 4, 22, 18, 5, 6, 23, 19, 7, 8, 9, 24, 10, 11, 12, 13, 14, 15, 16],
    ("1973_schrader_dsdp18_northeast_pacific", 87): [None, 1, 2, 3, 4, 5, 8, 9, 6, 7, 10, 11, 12, 13, 14, 15, 16, 22, 23, 17, 18, 19, 20, 21],
    ("1973_schrader_dsdp18_northeast_pacific", 89): [None, 1, 2, 3, 4, 7, 8, 9, 5, 6, None, 10, 14, 13, 12, 11],
    ("1973_schrader_dsdp18_northeast_pacific", 91): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 18, 25, None, 20, 22, 21, 9, 10, 19, 16, 15, 17, 13, 11, 12, 14],
    ("1973_schrader_dsdp18_northeast_pacific", 93): [None, None, 2, 3, None, 6, 7, None, None, 11, 12, 23, 22, 25, 21, 20, 26, 27, None, 24, 13, 14, 15, None, 18, 19],
    ("1973_schrader_dsdp18_northeast_pacific", 95): [1, 2, 3, None, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, None, 23, 24, 25, 26, 27, 32, 33, 31, 30, 37, 38, 35, 36, 34, 39, 40, 41, 42, None],
    ("1973_schrader_dsdp18_northeast_pacific", 97): [None, 1, 2, 3, 4, 5, 6, 7, 9, 10, 8, 11, 12, 13, 14, 15, 18, 19, 16, 17, 23, 20, None, 24],
    ("1973_schrader_dsdp18_northeast_pacific", 99): [None, 1, 2, 3, 4, 5, 6, None, 12, None, 11, 8, 14, 21, 15, 16, 17, 19, None],
    ("1973_schrader_dsdp18_northeast_pacific", 101): [None, 1, 2, 3, 4, 5, 7, 8, 6, 11, 9, 10, 12, None, 18, None, 19, 17],
    ("1973_schrader_dsdp18_northeast_pacific", 103): [None, 1, 2, 3, None, 5, 7, 8, 9, 10, 11, None, 13, 14, 15, 17, None, 18],
    ("1973_schrader_dsdp18_northeast_pacific", 105): [None, None, 1, 2, 3, None, 7, None, 12, 13, 9, 11, 14],
    ("1973_schrader_dsdp18_northeast_pacific", 107): [None, 1, 2, None, 4, 8, 6, 5, 9, 10, 11, None, None, None, 24, None, 21, 25],
    ("1973_schrader_dsdp18_northeast_pacific", 109): [None] * 7,
    ("1973_schrader_dsdp18_northeast_pacific", 111): [None, 1, 2, 3, 4, None, 5, 8, 7],
    ("1973_schrader_dsdp18_northeast_pacific", 113): [None, 1, 2, None, 5, 6, 7, None, 10, 11, None],
    ("1973_schrader_dsdp18_northeast_pacific", 115): [None, 1, 2, 3, 5, 4, 7, 8, 6],
    ("1973_schrader_dsdp18_northeast_pacific", 117): [None, None, 3, None, 7, 10, 11, 12, 13, None, 16, 17],
    ("1973_schrader_dsdp18_northeast_pacific", 119): [None, None, 2, 3, 4, 5, None, 8, 9, 10, 11, 12, 13, 14, None, 15, 17, 18, None, 19, 22, 24, 36, 35, 32, 33, 34, 29, 30, 31, 27, 28],
    ("1973_schrader_dsdp18_northeast_pacific", 121): [None, 1, 2, None, None, 12],
    ("1973_schrader_dsdp18_northeast_pacific", 123): [None, 1, 2, 3, 4, 5, None, 8, 10, 23, 9, 11, 12, 15, 13, 22, 14, 16, 17, 18, 19, 20, 21],
    ("1973_schrader_dsdp18_northeast_pacific", 125): [None, 4, 5, 6, 7, 1, 2, 3, 8, 12, 9, 10, 11],
})
MANUAL_BOXES.update({
    ("1973_schrader_dsdp18_northeast_pacific", 77): {28: (520, 870, 680, 1380)},
    ("1973_schrader_dsdp18_northeast_pacific", 83): {43: (1280, 1623, 1376, 1908), 44: (1374, 1623, 1473, 1908)},
    ("1973_schrader_dsdp18_northeast_pacific", 85): {1: (158, 255, 592, 688), 2: (596, 256, 1052, 702), 3: (158, 684, 562, 1062)},
    ("1973_schrader_dsdp18_northeast_pacific", 89): {15: (544, 1270, 812, 1622), 16: (796, 1060, 1110, 1500), 17: (1104, 975, 1459, 1475)},
    ("1973_schrader_dsdp18_northeast_pacific", 91): {23: (946, 925, 1066, 1437), 24: (1062, 925, 1161, 1437)},
    ("1973_schrader_dsdp18_northeast_pacific", 93): {1: (164, 227, 296, 1194), 4: (520, 232, 675, 813), 5: (641, 227, 807, 785), 8: (916, 232, 1029, 581), 9: (1017, 227, 1100, 603), 10: (1034, 227, 1244, 763), 16: (610, 1288, 708, 1958), 17: (708, 1275, 874, 1958), 28: (1283, 1031, 1458, 1316), 29: (1382, 1288, 1458, 1653)},
    ("1973_schrader_dsdp18_northeast_pacific", 95): {4: (1094, 204, 1318, 425), 5: (1318, 204, 1456, 425), 22: (1313, 866, 1462, 1020), 28: (1171, 1037, 1318, 1197), 29: (1324, 1037, 1465, 1197), 43: (1031, 1770, 1191, 1936), 44: (1193, 1770, 1362, 1936), 45: (1362, 1770, 1465, 1936)},
    ("1973_schrader_dsdp18_northeast_pacific", 97): {21: (617, 1666, 925, 1962), 22: (924, 1666, 1232, 1962)},
    ("1973_schrader_dsdp18_northeast_pacific", 99): {7: (1098, 541, 1461, 778), 9: (430, 740, 640, 1491), 10: (594, 624, 800, 1424), 13: (938, 640, 1330, 1154), 18: (1080, 1568, 1363, 1954), 20: (1336, 1755, 1477, 1954)},
    ("1973_schrader_dsdp18_northeast_pacific", 101): {13: (177, 1224, 587, 1623), 14: (596, 1241, 951, 1618), 15: (955, 1363, 1208, 1618), 16: (1213, 1363, 1474, 1623), 20: (1084, 1684, 1346, 1961), 21: (1316, 1626, 1474, 1817)},
    ("1973_schrader_dsdp18_northeast_pacific", 103): {4: (840, 227, 1063, 541), 6: (867, 541, 1044, 751), 12: (1008, 1133, 1210, 1359), 16: (1173, 934, 1442, 1199), 19: (519, 1536, 934, 1956), 20: (937, 1536, 1354, 1956)},
    ("1973_schrader_dsdp18_northeast_pacific", 105): {4: (133, 680, 348, 901), 5: (356, 647, 664, 946), 6: (669, 641, 984, 951), 8: (135, 951, 619, 1443), 10: (625, 968, 1106, 1443)},
    ("1973_schrader_dsdp18_northeast_pacific", 107): {3: (799, 209, 1108, 568), 7: (854, 545, 1091, 882), 12: (868, 882, 1278, 1146), 13: (134, 1052, 446, 1344), 14: (134, 1339, 452, 1636), 15: (452, 1322, 799, 1570), 16: (802, 1366, 983, 1559), 17: (990, 1366, 1177, 1559), 18: (446, 1102, 617, 1300), 19: (623, 1102, 799, 1300), 20: (1085, 1096, 1433, 1444), 22: (402, 1570, 782, 1950), 23: (785, 1570, 1168, 1950)},
    ("1973_schrader_dsdp18_northeast_pacific", 109): {1: (138, 185, 692, 827), 2: (694, 185, 1188, 689), 3: (1256, 187, 1433, 369), 4: (1212, 375, 1438, 601), 5: (141, 832, 479, 1166), 6: (485, 771, 733, 1113), 7: (766, 705, 1063, 959), 8: (1074, 595, 1438, 957), 9: (782, 968, 1052, 1225), 10: (143, 1192, 567, 1609), 11: (573, 1196, 981, 1592), 12: (1063, 968, 1441, 1366), 13: (1052, 1366, 1441, 1736), 14: (143, 1664, 402, 1917), 15: (408, 1647, 678, 1917), 16: (681, 1592, 1012, 1917), 17: (1012, 1725, 1196, 1917), 18: (1201, 1741, 1377, 1917)},
    ("1973_schrader_dsdp18_northeast_pacific", 111): {6: (968, 988, 1443, 1427), 9: (964, 1432, 1443, 1956)},
    ("1973_schrader_dsdp18_northeast_pacific", 113): {3: (731, 227, 1036, 543), 4: (1042, 227, 1374, 560), 8: (676, 1352, 825, 1507), 9: (842, 1313, 1125, 1590), 12: (567, 1535, 992, 1956), 13: (994, 1634, 1316, 1959)},
    ("1973_schrader_dsdp18_northeast_pacific", 117): {1: (147, 215, 789, 861), 2: (793, 215, 1231, 662), 4: (149, 892, 442, 1195), 5: (450, 839, 883, 1281), 6: (811, 662, 1104, 971), 8: (1115, 618, 1446, 949), 9: (1110, 955, 1446, 1292), 14: (497, 1650, 795, 1949), 15: (795, 1650, 1021, 1949)},
    ("1973_schrader_dsdp18_northeast_pacific", 119): {1: (155, 226, 240, 935), 6: (645, 229, 702, 930), 7: (706, 229, 806, 1392), 16: (395, 645, 451, 918), 20: (1231, 662, 1324, 1168), 21: (155, 939, 254, 1763), 23: (389, 939, 495, 1680), 25: (609, 945, 703, 1400), 26: (153, 1762, 217, 1953), 37: (1231, 1195, 1335, 1962), 38: (1340, 762, 1447, 1962)},
    ("1973_schrader_dsdp18_northeast_pacific", 121): {3: (418, 227, 528, 1298), 4: (547, 232, 680, 672), 5: (698, 232, 840, 610), 6: (851, 232, 1000, 602), 7: (1017, 245, 1448, 398), 8: (995, 418, 1431, 912), 9: (1066, 492, 1459, 1000), 10: (519, 774, 1014, 1271), 11: (1144, 751, 1456, 1105), 13: (519, 1467, 796, 1954), 14: (793, 1260, 1171, 1954), 15: (1177, 1160, 1448, 1954)},
    ("1973_schrader_dsdp18_northeast_pacific", 123): {6: (1120, 233, 1233, 528), 7: (1233, 233, 1328, 856)},
})

# Schrader & Fenner 1976 (DSDP 38 ch.30) — 초점을 달리한 두 장을 번호 하나로 붙인 그림이
# 많다(번호가 두 장 사이). 그런 짝은 두 상자를 합쳐 손 상자로 쟀다. 두 그림을 함께 문
# 상자는 가장 흰 줄로 갈랐고, 그래도 안 되는 것은 눈으로 쟀다. Plate 25 의 36~41
# (Archaeomonadaceae)은 규조가 아니라 None 이다
ASSIGN.update({
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 91): [None, None, 3, 4, 5, 6, 7, 8, 9, None, 20, 1, 2, 18, 15, 16, 17, 11, 12, 13, '14a', '14b', 21, 22, None, None, 24, None, None, 26, None, None, None, None, 29, 33, 30, 31, 34, 32, 35, None, None, 41, 44, 40, 42, 43, 39, 36, 37],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 93): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 13, 17, 12, 16, 9, 10, 11, 14, 15],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 95): [None, None, 1, 2, 3, None, None, None, None, None, 10, 11, None, None, 7, None, None, None, None, 22, None, 20, 14, None, None, None, None, None, None, '17a', '17b', None, None, 18],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 97): [None, None, 1, 2, 4, 5, 6, 7, 8, 3, 15, 16, 14, 10, 12, 13, 11, 9],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 99): [None, None, None, None, 2, 3, 4, 5, 6, 7, 25, None, 9, 8, None, None, None, None, 12, None, None, 15, 21, 22, 18, 13, 16, 23, 24],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 101): [None, None, 1, 2, 3, None, 4, None, 7, 10, None, 8, None, None, 15, 13, 14, 12, 16],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 103): [None, None, None, 8, 9, 1, 2, 3, 4, 10, None, None, None, '14a', '14b', None, 13, 12, 11, None, 18, 19, None, None, 21],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 105): [None, None, 1, 2, 3, 4, 5, None, None, 8, 6, 9, 10, 16, 17, 11, 12, 15, 13, 14, 18, 19, 20, 21, 22, 23, 24, 25],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 107): [None, None, None, None, None, None, 2, 3, 7, 4, 6, 5, 12, 16, 17, 13, 14, 11, 10, 15, 9],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 109): [None, None, None, 4, 5, 6, 7, 3, 8, None, None, 9, 13, 11, 12, 14, None, 17, 15, None, None, 18, 16],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 111): [None, None, 1, 2, 5, 3, 4, 6, 7, 8, 9],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 113): [None, None, 1, 2, None, None, None, 4, 8, 6, 7, None, None, None, 10, 11, None, None, 14, 13, 20, 21, 17, 18, 19, None, None, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 115): [None, None, None, None, 6, None, None, 8, 9, 10, 11, 12],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 117): [None, None, 1, 2, 5, None, 7, 8, 6, 9, 10, 11, 12, 13, 14, 17, 15, 16],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 119): [None, None, None, None, None, None, 5, None, None, None, None, 8, 9, 7, None, None, None, None, None, None, None, None, None, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 121): [None, None, 1, None, None, 4, None, None, 8, 7, 5, 6, None, None, 10, None, 12, 13, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 123): [None, None, 1, 2, None, None, '4a', '4b', None, None, None, None, None, None, None, None, None, None, None, None, None, None, 11, 12, 13],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 125): [None, None, 1, None, 3, None, 7, 5, None, 9, 8],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 127): [None, None, 1, 2, 3, 4, 5, 6, None, None, None, 10],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 129): [None, None, 1, 2, 3, 5, 4, 6, 7, 8, 9, 13, 10, 11, 12],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 131): [None, None, None, 2, 3, 4, 5, 7, 8, 9, None, 10, 11, 14, 13],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 133): [None, None, 1, 2, 3, 5, 6, None, None, 8, 9, 10, 11, None, 13, 4, 17, 18, 14, None, 19, 15, 21, 29, None, None, None, 43, 42, 22, 23, 24, 26, 27, 28, 25, 41, 34, 33, 35, 36, None, None, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 135): [None, None, 5, 6, 7, 9, None, 14, 1, 2, 3, 4, 8, 10, 11, None, 15, 17, 19, 21, 18, 20, None, 38, None, 25, 26, 23, 27, None, None, 28, 29, 30, 32, 33, 35, 34],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 137): [None, None, None, 4, None, None, 7, None, None, 1, None, 5, 8, 10, 11, 12, 13, 14, 16, 15, None, None, None, 22, 23, 24, None, None, None, 17, None, 25, 27, 28, 20, None, None, None, 26, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 139): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, None, None, 12, None, None, 14, 15, 17, 18, 19, 20, 21, 23, 25, 26, None, 27, 30, 31, 29, 44, None, None, 35, None, None, 42, 43, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 141): [None, None, 5, 2, 3, 4, 7, 1, 6, None, 8, None, 12, None, 11, 10],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 143): [None, None, 3, 1, 2, 4, 7, 5, 6, 13, 10, 11, 12, 8, 9, 14, 15],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 145): [None, None, 1, 2, 5, 3, 4, 6, 7, 8, 12, 9, 10, 11],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 147): [None, None, 1, None, 2, None, 4, None, 10, 11, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 149): [None, None, 1, 2, 3, None, 7, 8, 9, 11, 13, 14],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 151): [None, None, 1, 2, 4, 3, 5, 6],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 153): [None, None, 1, 3, 2, 4, 5, 6],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 155): [None, None, 1, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 157): [None, None, None, 1],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 159): [None, None, 1, 2, 3, None, 5, None, None, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 24, None, None, 22, None, 27, 28],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 161): [None, None, None, None, 4, 2, '6a', None, 3, None, None, 8, 9, None, '6b', None, None, 12, 10, 13],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 163): [None, None, 1, 2, 3, 4, 5, None, None, None, 13, 10, 7, 8, 9, 6, 15, 16, None, 18, None, None, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 165): [None, None, 3, 1, 2, 5, 6, 4, 7, 8, 9, 12, 10, 11, 22, 15, 16, 14, 13, 17, 20, 21, 19, None, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 167): [None, None, 1, 2, '3a', '3b', 4, 5, 8, 6, None, None, None, 11],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 169): [None, None, '2b', None, 3, 4, None, 6, None, None, 7, 8, 9, None, 11, 13, None, None, None, 17, None, None, 18, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 171): [None, None, 1, 2, 3, 5, None, 9, None, None, 4, 19, 20, 17, 18, 14, None, 12, 13, 15, 16, None],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 173): [None, None, 1, 3, 4, None, None, 2, None, 7, 6, None, 12, 13, 14],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 175): [None, None, 3, 1, 2, 5, 7, 14, 6, 4, 8, 11, 12, 10, None, 22, 9, 23, 21, 20, 19, 18, None, None, 17, 16],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 177): [None, None, 1, 4, 5, 2, 3, 7, 6, 12, 8, 9, 10, 14, 13, 11],
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 179): [None, None, 1, 2, 3, 4, 6, 7, 8, 5, 9, 10, 21, 11, 19, 12, 13, 20, 18, 15, 14, 16, 17, None],
})
MANUAL_BOXES.update({
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 91): {10: (1262, 190, 1361, 569), 19: (1286, 573, 1346, 963), 23: (443, 972, 592, 1156), 25: (928, 984, 1072, 1145), 27: (1301, 1000, 1439, 1134), 28: (190, 1187, 337, 1656), 38: (477, 1514, 724, 1993)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 95): {4: (445, 195, 580, 712), 5: (606, 196, 782, 539), 9: (929, 197, 1207, 1008), 6: (811, 204, 912, 538), 8: (695, 543, 894, 973), 12: (420, 928, 635, 1408), 13: (685, 998, 890, 1413), 19: (1021, 1107, 1126, 2049), 15: (205, 1169, 396, 2024), 21: (1283, 1172, 1365, 2050), 16: (417, 1465, 630, 2026)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 99): {1: (122, 200, 307, 1306), 10: (823, 938, 863, 1323), 19: (825, 1325, 904, 2037), 11: (696, 1106, 774, 1339), 17: (698, 1345, 776, 1553), 20: (940, 1154, 1171, 2023), 14: (265, 1401, 525, 1982)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 101): {5: (1221, 365, 1422, 1100), 11: (1094, 1102, 1422, 1658), 6: (146, 1048, 306, 1525), 9: (625, 1052, 718, 1339)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 103): {5: (787, 203, 911, 621), 7: (801, 621, 919, 891), 6: (583, 590, 752, 955), 17: (1075, 1085, 1439, 2019), 15: (861, 1386, 1103, 1776), 16: (865, 1776, 1103, 2050), 20: (528, 1813, 665, 2021)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 105): {7: (849, 242, 1036, 634)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 107): {8: (1062, 194, 1435, 1276), 1: (121, 210, 503, 644)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 109): {1: (144, 199, 375, 1181), 2: (263, 204, 331, 845), 10: (761, 886, 1224, 1113), 20: (1158, 1491, 1445, 1673), 21: (1154, 1674, 1434, 2002), 19: (904, 1724, 1172, 1992)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 113): {3: (533, 197, 954, 500), 5: (1168, 191, 1427, 695), 9: (995, 691, 1396, 952), 12: (543, 893, 971, 1172), 15: (931, 940, 1204, 1438), 22: (935, 1445, 1218, 1733), 16: (1243, 973, 1370, 1430), 23: (1221, 1457, 1397, 1710), 25: (840, 1721, 1435, 2018), 24: (318, 1768, 818, 1994)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 115): {1: (145, 206, 524, 657), 2: (532, 212, 919, 646), 3: (919, 212, 1462, 507), 5: (890, 526, 1179, 851), 7: (890, 851, 1161, 1108), 4: (140, 697, 899, 1107)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 117): {3: (140, 760, 620, 1152), 4: (628, 760, 1004, 1155)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 119): {1: (138, 217, 731, 510), 2: (820, 205, 1410, 493), 3: (201, 645, 571, 824), 4: (632, 601, 1088, 843), 6: (126, 955, 487, 1136), 10: (134, 1234, 753, 1552), 11: (813, 1240, 1440, 1546), 12: (140, 1610, 878, 1993), 13: (900, 1670, 1447, 1942)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 121): {2: (830, 189, 1444, 643), 3: (132, 758, 927, 1170), 9: (877, 1421, 1443, 1697), 11: (371, 1582, 595, 2024)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 123): {3: (134, 865, 894, 1241), 5: (137, 1275, 553, 1476), 6: (588, 1270, 1010, 1478), 7: (1055, 1274, 1443, 1460), 8: (140, 1498, 561, 1702), 9: (608, 1496, 1001, 1686), 10: (1067, 1492, 1427, 1660), 14: (1083, 1674, 1215, 1809), 16: (1052, 1814, 1248, 2060), 15: (1266, 1663, 1434, 1839), 17: (1260, 1839, 1443, 2052)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 125): {2: (934, 210, 1447, 729), 4: (959, 734, 1431, 1229), 6: (750, 1246, 1098, 1586)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 127): {7: (941, 1453, 1458, 1708), 8: (138, 1649, 894, 2031), 9: (894, 1738, 1193, 2031)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 131): {1: (165, 186, 338, 555), 6: (132, 563, 374, 972), 12: (1015, 1093, 1446, 1523), 15: (987, 1523, 1451, 2010)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 133): {7: (776, 188, 911, 546), 12: (1275, 189, 1364, 556), 20: (1271, 562, 1361, 849), 16: (903, 561, 983, 837), 30: (886, 857, 956, 1453), 31: (983, 857, 1040, 1217), 40: (956, 1239, 1073, 2009), 32: (1067, 866, 1225, 1093), 38: (826, 1437, 927, 1647), 39: (843, 1652, 924, 2004), 37: (628, 1538, 812, 2012)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 135): {12: (1262, 202, 1333, 532), 13: (1276, 533, 1341, 805), 16: (363, 551, 501, 1283), 36: (277, 1085, 385, 1536), 37: (468, 1051, 589, 1464), 22: (422, 1431, 542, 1621), 24: (736, 1301, 858, 1696), 31: (732, 1702, 861, 2021), 39: (866, 1577, 1067, 1748)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 137): {2: (288, 203, 427, 923), 18: (284, 929, 553, 2043), 3: (411, 199, 615, 911), 6: (869, 192, 1126, 530), 9: (1333, 180, 1452, 634), 29: (1285, 938, 1466, 2036), 19: (556, 1031, 666, 2034), 21: (698, 1145, 820, 1503)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 139): {11: (1074, 208, 1239, 704), 13: (1360, 211, 1454, 955), 24: (1401, 977, 1452, 1343), 16: (660, 642, 741, 1160), 28: (555, 1055, 733, 1471), 22: (1293, 1071, 1327, 1210), 32: (1197, 1177, 1343, 1410), 33: (150, 1443, 275, 1732), 34: (294, 1482, 383, 1693)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 141): {9: (755, 915, 1446, 1514)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 147): {3: (1018, 196, 1442, 651), 6: (1014, 652, 1444, 1075), 5: (617, 633, 1015, 1034), 9: (636, 1045, 940, 1279), 7: (144, 1172, 299, 1333), 8: (465, 1128, 603, 1267), 12: (133, 1283, 924, 2046), 13: (774, 1228, 1460, 2040)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 149): {4: (927, 211, 1243, 910), 5: (1299, 300, 1415, 500), 6: (1232, 411, 1471, 955), 10: (1149, 955, 1449, 1388), 12: (1077, 1382, 1471, 1776), 15: (838, 1682, 1199, 2037), 16: (1227, 1826, 1432, 1970)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 155): {2: (773, 197, 1447, 862), 3: (158, 619, 738, 1209), 4: (701, 889, 1449, 1646), 5: (141, 1226, 926, 2027), 6: (1138, 1778, 1359, 1916)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 157): {2: (723, 193, 1452, 873), '3a': (392, 762, 933, 1486), '3b': (933, 850, 1469, 1530), '3c': (1011, 1557, 1480, 2027), 4: (152, 1458, 939, 2027)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 159): {4: (974, 534, 1128, 624), 11: (978, 626, 1128, 789), 6: (1195, 500, 1446, 628), 23: (606, 1103, 1099, 1372), 25: (518, 1384, 918, 1600), 26: (918, 1417, 1454, 1688)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 161): {1: (130, 194, 715, 489), 5: (397, 518, 678, 810), 7: (516, 827, 803, 1097), 11: (444, 1099, 958, 1606)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 163): {14: (1117, 882, 1429, 1484), 11: (560, 944, 744, 1418), 12: (744, 948, 918, 1464), 17: (477, 1499, 863, 1895), 19: (1069, 1474, 1457, 2034)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 165): {18: (166, 1909, 675, 1987)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 167): {9: (763, 1339, 1429, 1749), 10: (763, 1749, 1395, 2015), 7: (206, 1584, 668, 2025)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 169): {1: (137, 280, 630, 643), '2a': (635, 211, 1021, 668), 5: (710, 746, 1019, 866), 10: (956, 906, 1358, 1038), 15: (914, 1041, 1449, 2014), 14: (616, 1208, 912, 1376), 12: (239, 1227, 372, 1304), 16: (170, 1390, 662, 1621), 19: (537, 1662, 834, 1970)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 171): {6: (754, 193, 946, 1232), 7: (864, 297, 1018, 1166), 8: (940, 522, 1018, 1155), 10: (1147, 188, 1439, 879), 11: (137, 1383, 316, 2014)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 173): {5: (1118, 197, 1459, 648), 8: (1065, 598, 1251, 1201), 9: (1273, 321, 1404, 1190), 15: (1115, 1212, 1454, 2043), 10: (131, 982, 594, 2037), 11: (205, 1240, 504, 1860)},
    ("1976_schrader_fenner_dsdp38_norwegian_sea", 175): {13: (1154, 627, 1208, 968), 15: (156, 1299, 582, 1695)},
})

# 크롭 이름의 논문 표시를 기본값(해 + 첫 저자 세 글자)에서 바꾸는 것.
# **같은 해 같은 첫 저자의 논문이 둘일 때만** 적는다 — 기본값이 겹치면
# `crop_prefix` 로 크롭을 찾는 쪽이 두 논문의 것을 함께 집는다
CROP_TAG = {
    # 1991 Fenner 가 같은 권에 둘(273 ch.5 가 `1991fen`) — 팔레오세 ch.6 을 비킨다
    "1991_fenner_odp114_paleocene": "1991fpc",
    # 1990 Gersonde & Burckle(209 · `1990ger`)와 같은 권의 Gersonde 단독 분류편
    "1990_gersonde_odp113_taxonomy": "1990gtx",
    # Gombos 1983 이 같은 권에 둘(ch.23 단독 · ch.24 Ciesielski 와) — 둘 다 `1983gom`
    "1983_gombos_ciesielski_dsdp71_eocene_miocene": "1983gci",
    # 같은 권 ch.25 의 Gersonde & Harwood — 역시 `1990ger` 와 겹친다
    "1990_gersonde_harwood_odp113_cretaceous_vegetative": "1990gcr",
    # 1976 Schrader(274 · `1976sch`)와 같은 해·같은 첫 저자 — 노르웨이해 편을 비킨다
    "1976_schrader_fenner_dsdp38_norwegian_sea": "1976snw",
}

# **검출 설정이 쪽마다 다르다.** 도판마다 그림이 붙은 정도가 달라서 한 값으로
# 안 된다 — PLATE IV 는 `grow=9` 로 여섯이 한 덩어리가 됐고, PLATE I 은
# `min_area` 를 안 낮추면 작은 그림 둘(6·28)을 놓친다.
# **`--probe` 로 상자 수를 캡션의 그림 수와 맞춰 놓고 짚는다.**
PARAMS = {
    # 1977 Fenner(P38 C) — 그림이 빽빽해 기본값(grow 9)이면 한 덩어리로 붙는다. 작은
    # 그림이 큰 그림의 상자 안에 들어앉은 자리가 많아 감싸인 상자도 걷지 않는다
    **{("1977_fenner_dsdp39_atlantic", p): dict(thr=200, grow=3, drop_nested=False)
       for p in range(61, 134, 2)},
    # **감싸인 상자를 걷으면 Fig 13 이 사라진다** — Fig 7(큰 원반)의 상자가
    # 12·13 을 통째로 감싼다. 여기서는 걷지 않는다
    ("1936_skvortzov_ampen_neogene", 41):
        dict(grow=3, min_area=1200, min_side=30, drop_nested=False),
    ("1936_skvortzov_ampen_neogene", 44): dict(grow=5, min_area=1200, min_side=30),
    ("1936_skvortzov_ampen_neogene", 47): dict(grow=9, min_area=4000, min_side=60),
    ("1936_skvortzov_ampen_neogene", 50): dict(grow=5, min_area=4000, min_side=60),
    ("1993_lee_chaetoceros_yeonil", 12): dict(grow=3, min_area=2500, min_side=40),
    ("1993_lee_chaetoceros_yeonil", 16): dict(grow=3, min_area=2500, min_side=40),
    ("1993_lee_chaetoceros_yeonil", 24): dict(grow=3, min_area=2500, min_side=40),
    ("1992_lee_galmal_quaternary_flora", 9): dict(grow=7, min_area=2500, min_side=40),
    # min_area/min_side 를 낮추면 title 상자가 안 잡히고(1번부터 시작),
    # fig15·20 이 자동으로 갈린다 — 9쪽과 달리 여기는 손대지 않아도 됐다
    ("1992_lee_galmal_quaternary_flora", 13): dict(grow=3, min_area=1200, min_side=30),
    ("1992_lee_galmal_quaternary_flora", 17): dict(grow=3, min_area=1200, min_side=30),
    ("1992_lee_galmal_quaternary_flora", 19): dict(grow=5, min_area=2500, min_side=40),
    # 1985 는 밸브 윤곽선이 아니라 **검은 바탕 SEM 사진 패널**이다 —
    # 흰 화소가 아니라 짙은 화소 덩어리가 곧 상자다. 대비가 뚜렷해 팽창이
    # 거의 필요 없다(`grow=3`). 쪽마다 여백 비율이 조금씩 달라 `margin` 은
    # 도판마다 잰다(아래 MARGIN)
    "__ak85_default__": dict(thr=200, grow=3, min_area=3000, min_side=50),
    # 사진 격자라 대비가 뚜렷하고(`grow=3`), 위아래 여백에 머리말·캡션 문장이
    # 있어 `margin` 으로 걷는다(위 11.1% · 아래 35.4% — 재서 넣었다)
    ("2017_yun_ulleung_basin", 13):
        dict(grow=3, min_area=3000, margin="0,0.111,0,0.354"),
    # 값 자체는 안 쓴다(전부 `MANUAL_BOXES`) — `--probe` 가 상자 6개로
    # 멈추게만 맞췄다(`ASSIGN` 길이와 맞아야 `--cut` 이 안 죽는다)
    ("1994_lee_namyangman_tidal_flat", 12):
        dict(grow=3, min_area=50000, min_side=30),
    # 값 자체는 안 쓴다(전부 `MANUAL_BOXES`) — 그림 20개인데 26개로 쪼개져
    # (번호 활자·스캔 잡티가 상자로 잡혔다) 손으로 재는 쪽이 더 빨랐다
    ("1993_bae_lee_south_sea_surface", 13):
        dict(grow=3, min_area=2000, min_side=30),
    # PLATE 2 는 더 심하다 — 그림 20개가 37개로 쪼개졌다
    ("1993_bae_lee_south_sea_surface", 15):
        dict(grow=3, min_area=2000, min_side=30),
    # 값 자체는 안 쓴다(전부 `MANUAL_BOXES`) — 그림 12개가 13개로 쪼개졌다
    ("1975_lee_pohang_gampo_neogene", 13):
        dict(grow=3, min_area=2000, min_side=30),
    # 그림 17개가 22개로 쪼개졌다
    ("1975_lee_pohang_gampo_neogene", 14):
        dict(grow=3, min_area=2000, min_side=30),
    # 값 자체는 안 쓴다(전부 `MANUAL_BOXES`) — 그림 27·22·18개가
    # 44·65·39개로 쪼개졌다(세 판 다 대비가 낮은 선그림이 많다)
    ("1986_lee_se_korea_neogene", 10):
        dict(grow=3, min_area=1500, min_side=25),
    ("1986_lee_se_korea_neogene", 14):
        dict(grow=3, min_area=1500, min_side=25),
    ("1986_lee_se_korea_neogene", 18):
        dict(grow=3, min_area=1500, min_side=25),
    # 1996 브랜스필드 — 사진 격자라 Plate 1 은 자동 검출이 그대로 맞았다
    ("1996_lee_bransfield_cores", 11):
        dict(grow=3, min_area=3000, min_side=40),
    # Plate 2·3 은 상자가 하나씩 더 잡혀 25·15개 — 그래도 자동을 쓴다
    ("1996_lee_bransfield_cores", 13):
        dict(grow=3, min_area=3500, min_side=55),
    ("1996_lee_bransfield_cores", 15):
        dict(grow=3, min_area=3500, min_side=55),
    # Plate 4·5 는 값을 안 쓴다(전부 `MANUAL_BOXES`) — 상자 수만 맞춘다
    ("1996_lee_bransfield_cores", 17):
        dict(grow=3, min_area=3500, min_side=55),
    ("1996_lee_bransfield_cores", 19):
        dict(grow=3, min_area=3500, min_side=55),
    # 1990 Gersonde & Burckle — 사진 격자(Zielinski 와 같은 모양). 캡션이 같은
    # 쪽 아래에 있어 `margin` 으로 걷는다(아래 비율은 220dpi 렌더에서 쟀다).
    # 그림 번호 활자는 `min_area` 가 거른다
    **{("1990_gersonde_burckle_odp113_weddell", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.05,0.03,{b}")
       for pg, b in ((25, 0.235), (26, 0.235), (27, 0.235), (28, 0.235), (29, 0.235))},
    # 2002 Iwai & Winter — 디지털 원본 사진 격자(1990 과 같은 값). 캡션이 도판
    # **위**에 있어 그 글자가 상자 한두 개로 잡히는데 `margin` 대신 `ASSIGN`
    # 에서 `None` 으로 걷는다(쪽마다 캡션 길이가 달라 여백을 재는 것보다 싸다)
    **{("2002_iwai_winter_odp178_peninsula_taxonomy", pg):
       dict(grow=3, min_area=3000, min_side=40) for pg in range(25, 58)},
    # 1992 Harwood & Maruyama — 150 dpi 스캔(쪽 전체가 그림 한 장). 캡션이 도판
    # **아래** 같은 쪽에 있어 `margin` 으로 걷는다. 아래 비율은 텍스트 레이어의
    # 첫 `Plate` 낱말 위치(pt)로 쪽마다 쟀다 — 쪽마다 0.24~0.29 로 다르다
    **{("1992_harwood_maruyama_odp120_kerguelen", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((33, 0.290), (34, 0.282), (35, 0.285), (36, 0.255), (37, 0.286), (38, 0.280), (39, 0.290), (40, 0.285), (41, 0.247), (42, 0.294), (43, 0.266), (44, 0.293), (45, 0.277), (46, 0.290), (47, 0.286), (48, 0.288), (49, 0.270), (50, 0.269), (51, 0.292))},
    # 1991 Baldauf & Barron — 1992 와 같은 스캔 권, 같은 방식(아래 여백을 쪽마다)
    **{("1991_baldauf_barron_odp119_kerguelen_prydz", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((46, 0.324), (47, 0.296), (48, 0.272), (49, 0.280), (50, 0.304), (51, 0.289), (52, 0.276))},
    # 1990 Gersonde — 같은 스캔 권(ABBYY), 같은 방식
    **{("1990_gersonde_odp113_taxonomy", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((7, 0.220), (8, 0.222), (9, 0.228), (10, 0.236), (11, 0.240), (12, 0.210))},
    # 1990 Gersonde & Harwood · Harwood & Gersonde(113 ch.25·26) — 같은 권, 같은 방식
    **{("1990_gersonde_harwood_odp113_cretaceous_vegetative", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((20, 0.213), (21, 0.213), (22, 0.243), (23, 0.250), (24, 0.218), (25, 0.220), (26, 0.216), (27, 0.219), (28, 0.228), (29, 0.226), (30, 0.230), (31, 0.205), (32, 0.220), (33, 0.213), (34, 0.228), (35, 0.199), (36, 0.239), (37, 0.221), (38, 0.239))},
    **{("1990_harwood_gersonde_odp113_cretaceous_resting_spores", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((13, 0.229), (14, 0.226), (15, 0.209), (16, 0.252), (17, 0.224), (18, 0.224), (19, 0.212), (20, 0.244), (21, 0.224), (22, 0.243), (23, 0.227))},
    # 1991 Fenner — 같은 방식
    **{("1991_fenner_odp114_pliocene_quaternary", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((23, 0.202), (24, 0.211), (25, 0.285))},
    # 2003 Bohaty — 디지털 권(269 와 같다). 위의 캡션 글자 상자는 `ASSIGN` 에서 걷는다
    **{("2003_bohaty_odp183_kerguelen_neogene", pg): dict(grow=3, min_area=3000, min_side=40) for pg in range(50, 53)},
    # 1991 Fenner 팔레오세 — 273 과 같은 방식. 캡션 첫 `Plate` 높이로 쪽마다 아래 여백
    **{("1991_fenner_odp114_paleocene", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((22, 0.228), (23, 0.224), (24, 0.216), (25, 0.208), (26, 0.208), (27, 0.241),
                     (28, 0.225), (29, 0.211), (30, 0.252), (31, 0.231), (32, 0.275))},
    # 2003 Arney — 디지털 권(276 과 같다). 위의 캡션 글자 상자는 `ASSIGN` 에서 걷는다
    **{("2003_arney_odp183_kerguelen_oligocene_miocene", pg): dict(grow=3, min_area=3000, min_side=40) for pg in range(18, 22)},
    # 1983 Ciesielski — 캡션 첫 줄(`Plate N.`)의 높이로 쪽마다 아래 여백을 쟀다
    **{("1983_ciesielski_dsdp71_subantarctic", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((25, 0.244), (26, 0.227), (27, 0.213), (28, 0.211), (29, 0.206),
                     (30, 0.211), (31, 0.214))},
    # 1983 Gombos 두 편 — 같은 방식(p27·p51 은 텍스트 레이어가 없어 렌더에서 잰 값)
    **{("1983_gombos_dsdp71_middle_eocene", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((10, 0.243), (11, 0.236), (12, 0.238), (13, 0.237), (14, 0.197), (15, 0.22), (16, 0.199), (17, 0.227))},
    **{("1983_gombos_ciesielski_dsdp71_eocene_miocene", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((27, 0.272), (28, 0.238), (29, 0.214), (30, 0.241), (31, 0.239), (32, 0.229), (33, 0.24), (34, 0.222), (35, 0.228), (36, 0.23), (37, 0.231), (38, 0.213), (39, 0.247), (40, 0.238), (41, 0.252), (42, 0.267), (43, 0.261), (44, 0.274), (45, 0.239), (46, 0.229), (47, 0.247), (48, 0.259), (49, 0.236), (50, 0.227), (51, 0.252))},
    # 1991 Fryxell (119 ch.36) — 캡션이 도판 아래. 아래 여백은 쪽마다 텍스트 레이어의
    # 첫 `Plate` 높이, 위는 머리말 줄을 걷는다
    **{("1991_fryxell_odp119_eucampia", pg): dict(margin=f"0,0.07,0,{b}")
       for pg, b in ((8, 0.227), (9, 0.244), (10, 0.235), (11, 0.228))},
    # 1986 Akiba (DSDP 87 ch.6) — 275 와 같은 방식. 아래 여백은 쪽마다 텍스트 레이어의
    # 첫 `Plate` 높이, 위는 머리말 줄(`F. AKIBA`·`DIATOM BIOSTRATIGRAPHY`)을 걷는다
    **{("1986_akiba_dsdp87_north_pacific", pg):
       dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
       for pg, b in ((60, 0.227), (61, 0.236), (62, 0.21), (63, 0.237), (64, 0.246), (65, 0.239), (66, 0.253), (67, 0.242), (68, 0.228), (69, 0.219), (70, 0.234), (71, 0.244), (72, 0.224), (73, 0.244), (74, 0.238), (75, 0.237), (76, 0.236), (77, 0.248), (78, 0.261), (79, 0.253), (80, 0.263), (81, 0.246), (82, 0.242), (83, 0.276), (84, 0.257), (85, 0.268), (86, 0.251), (87, 0.243), (88, 0.247), (89, 0.245))},
}

# 1985 는 쪽마다 머리말·쪽번호 폭이 달라 한 여백 값으로 안 된다. 없으면
# 기본값(0.05,0.06,0.05,0.12)을 쓴다
AK85_MARGIN = {}

# **자동으로는 못 갈린 그림.** 이웃과 붙어 한 상자가 됐다 — 손으로 잘라야 한다.
# **적어 두지 않으면 조용히 빠진다.**
UNCROPPED = {
    ("1936_skvortzov_ampen_neogene", 41, 12):
        "Fig 7(큰 원반)과 한 덩어리가 됐다 — 둘이 닿아 있다",
    ("1993_lee_chaetoceros_yeonil", 16, 6):
        "검출이 못 잡았다 — 타일이 흐려 문턱을 넘지 못했다",
    ("1992_lee_galmal_quaternary_flora", 9, "box17"):
        "fig 16 과 17 사이의 가느다란 조각 — 원문에 번호가 없다. "
        "fig 16 의 둘째 그림(옆면)일 수 있으나 확정 못 해 건너뛴다",
}


# ─────────────────────────────────────────────────────────────────────────────
# P38 B 묶음(북태평양·동해) 작은 편들 — 편마다 한 덩어리로 끝에 붙인다.
# 앞의 큰 표들 가운데에 끼우면 다른 하위 작업과 같은 자리에서 부딪힌다.
# ─────────────────────────────────────────────────────────────────────────────

# 1981 Barron (DSDP 63 ch.13) — 텍스트 레이어가 있는 스캔. 캡션이 도판 아래에
# 같이 있다(pdf p.26~32). 저자명은 빼고 옮겼다. 꼴 표시("flat form"·"(spore)")는
# 이름에 안 넣는다. Plate 5 의 9·10(Mesocena — 규질편모조류)은 뺐다. OCR 오식
# `challenged`→`challengeri`, `Bogoroviapaleacea`, `californkus` 를 바로잡았다
_B81 = "1981_barron_dsdp63_eastern_north_pacific"
SOURCE[_B81] = {n: (n + 25, n + 25) for n in range(1, 8)}
CAPTIONS[_B81] = {
    1: {1: "Actinocyclus ingens", 2: "Actinocyclus ingens",
        3: "Actinocyclus ingens var. nodus",
        4: "Actinocyclus ellipticus var. 1",
        5: "Actinocyclus ellipticus var. javanicus",
        6: "Actinocyclus ellipticus cf. var. javanicus",
        7: "Actinocyclus ellipticus f. lanceolatus",
        8: "Actinocyclus ellipticus var. elongatus",
        9: "Actinocyclus ellipticus s. ampl.",
        10: "Actinocyclus ellipticus var. moronensis"},
    2: {1: "Coscinodiscus nodulifer var. 1",
        2: "Coscinodiscus nodulifer", 3: "Coscinodiscus nodulifer",
        4: "Coscinodiscus sp. 1",
        5: "Coscinodiscus salisburyanus"},
    3: {**{k: "Coscinodiscus temperei var. delicata n. var." for k in range(1, 6)},
        6: "Coscinodiscus plicatus s. ampl.",
        7: "Coscinodiscus temperei var. temperei", 8: "Coscinodiscus temperei var. temperei",
        9: "Coscinodiscus yabei"},
    4: {1: "Denticulopsis punctata var. hustedtii",
        2: "Denticulopsis sp.",
        3: "Denticulopsis hyalina", 4: "Denticulopsis hyalina",
        5: "Denticulopsis lauta",
        6: "Denticulopsis nicobarica",
        7: "Denticulopsis dimorpha",
        **{k: "Denticulopsis praedimorpha n. comb." for k in (8, 9, 10)},
        11: "Bogorovia paleacea var. elongata n. var.",
        12: "Bogorovia paleacea var. elongata n. var.",
        13: "Bogorovia paleacea var. paleacea",
        14: "Bogorovia praepaleacea",
        15: "Nitzschia reinholdii",
        16: "Nitzschia praereinholdii",
        17: "Bogorovia tatsunokuchiensis",
        18: "Nitzschia rolandii",
        19: "Nitzschia challengeri",
        20: "Nitzschia porteri sensu Burckle",
        21: "Denticulopsis hustedtii"},
    5: {1: "Thalassiosira sp. 2",
        2: "Thalassiosira burckliana",
        3: "Thalassiosira miocenica",
        4: "Thalassionema hirosakiensis",
        5: "Thalassiosira sp. 1",
        6: "Thalassiosira oestrupii",
        7: "Lithodesmium reynoldsii",
        8: "Hemidiscus ovalis",
        11: "Rouxia fusiformis",
        12: "Thalassiothrix sp. 1"},
    6: {**{k: "Annellus californicus var. californicus" for k in (1, 2, 5, 7, 8)},
        **{k: "Annellus californicus var. hannai n. var." for k in (3, 4, 6, 9, 10, 11, 12)}},
    7: {**{k: "Annellus californicus var. hannai n. var." for k in (1, 2, 3)},
        4: "Annellus californicus var. californicus", 5: "Annellus californicus var. californicus"},
}
PARAMS.update({(_B81, pg): dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
               for pg, b in ((26, 0.25), (27, 0.219), (28, 0.227), (29, 0.263), (30, 0.244),
                             (31, 0.251), (32, 0.277))})
ASSIGN.update({
    (_B81, 26): [1, 2, 3, 4, 5, 6, 8, 7, 9, 10],
    (_B81, 27): [1, 2, 3, 4, 5],
    (_B81, 28): [4, None, None, 3, 1, 5, 6, 7, 8, 9],
    (_B81, 29): [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15, 16, 12, 10, 21, 17, 18, 20],
    (_B81, 30): [1, None, 2, 3, 4, 5, 6, 7, None, 8, None, 12, 11, None, None],
    (_B81, 31): [3, 1, 2, 4, 5, 6, 7, 8, 9, 11, 10, 12],
    (_B81, 32): [1, 2, 3, 4, 5],
})
# Plate 3 의 2 는 위쪽이 옅어 상자가 아래 2/3 만 잡고 조각 하나를 따로 냈다.
# Plate 4 의 19 는 옅어 상자가 안 잡혔다
MANUAL_BOXES.update({
    (_B81, 28): {2: (470, 290, 697, 568)},
    (_B81, 29): {19: (1060, 1085, 1165, 1475)},
})

# 1985 Koizumi & Tanimura (DSDP 86 ch.9) — 텍스트 레이어가 있는 스캔. 캡션이 도판 아래에
# 같이 있다(pdf p.27~32). 저자명은 빼고 옮겼다. `forma` 는 `f.` 로 줄였고, OCR 이 붙여 쓴
# `Rouxiayabei`·`Asteromphaluspetterssonii` 를 갈랐다. Plate 4 의 `Thalassiosira sp. 1
# Barron` 은 271 처럼 `sensu Barron` 으로 적었다
_K85 = "1985_koizumi_tanimura_dsdp86_western_north_pacific"
SOURCE[_K85] = {n: (n + 26, n + 26) for n in range(1, 7)}
CAPTIONS[_K85] = {
    1: {1: "Denticulopsis dimorpha",
        2: "Denticulopsis praedimorpha",
        3: "Denticulopsis hyalina",
        4: "Denticulopsis lauta",
        5: "Denticulopsis katayamae", 6: "Denticulopsis katayamae",
        7: "Denticulopsis hustedtii", 8: "Denticulopsis hustedtii",
        9: "Denticulopsis punctata f. hustedtii", 10: "Denticulopsis punctata f. hustedtii",
        11: "Nitzschia porteri sensu Burckle",
        12: "Nitzschia jouseae",
        13: "Nitzschia miocenica",
        14: "Thalassionema schraderi",
        15: "Nitzschia praefossilis",
        16: "Nitzschia praereinholdii",
        17: "Pseudoeunotia doliolus",
        18: "Nitzschia fossilis",
        19: "Bogorovia tatsunokuchiensis",
        20: "Rouxia yabei",
        21: "Rouxia californica"},
    2: {1: "Asteromphalus heptactis",
        2: "Asteromphalus darwinii",
        3: "Asteromphalus petterssonii",
        4: "Rhizosolenia bergonii",
        5: "Asterolampra acutiloba",
        6: "Thalassiosira nidulus",
        7: "Asteromphalus brookei"},
    3: {1: "Thalassiosira miocenica", 2: "Thalassiosira miocenica",
        3: "Coscinodiscus plicatus", 4: "Coscinodiscus plicatus",
        5: "Nitzschia grunowii", 6: "Nitzschia grunowii",
        7: "Thalassiosira trifulta",
        8: "Coscinodiscus nodulifer",
        9: "Actinocyclus curvatulus",
        10: "Coscinodiscus yabei", 11: "Coscinodiscus yabei",
        12: "Actinocyclus oculatus",
        13: "Thalassiosira plicata"},
    4: {**{k: "Thalassiosira sp. 1 sensu Barron" for k in (1, 2, 3)},
        **{k: "Thalassiosira oestrupii" for k in (4, 5, 6)},
        7: "Thalassiosira jacksonii",
        8: "Thalassiosira borealis",
        9: "Thalassiosira decipiens",
        10: "Pseudopodosira elegans",
        11: "Coscinodiscus vetustissimus",
        12: "Coscinodiscus endoi",
        13: "Thalassiosira pacifica",
        14: "Thalassiosira antiqua",
        15: "Rhizosolenia curvirostris",
        16: "Actinocyclus elongatus"},
    5: {**{k: "Thalassiosira oestrupii" for k in (1, 2, 3, 4, 11)},
        5: "Roperia tesselata", 6: "Roperia tesselata",
        7: "Thalassiosira plicata", 8: "Thalassiosira plicata",
        9: "Thalassiosira symbolophora", 10: "Thalassiosira symbolophora",
        12: "Hemidiscus cuneiformis",
        13: "Coscinodiscus tabularis var. egregius", 14: "Coscinodiscus tabularis var. egregius"},
    6: {1: "Nitzschia marina", 2: "Nitzschia marina",
        3: "Nitzschia reinholdii", 4: "Nitzschia reinholdii",
        5: "Pseudoeunotia doliolus",
        6: "Nitzschia fossilis",
        7: "Denticulopsis kamtschatica",
        8: "Nitzschia interruptestriata",
        9: "Nitzschia miocenica",
        10: "Thalassionema nitzschioides",
        11: "Thalassionema nitzschioides var. parva",
        12: "Nitzschia jouseae",
        13: "Rhizosolenia praebergonii",
        14: "Rhizosolenia bergonii",
        15: "Rhizosolenia curvirostris",
        16: "Rhizosolenia barboi"},
}
PARAMS.update({(_K85, pg): dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
               for pg, b in ((27, 0.27), (28, 0.231), (29, 0.246), (30, 0.249), (31, 0.226),
                             (32, 0.259))})
ASSIGN.update({
    (_K85, 27): [3, 4, 5, 6, 7, 8, 1, 2, 9, 10, 11, 12, 13, 14, 21, 16, 17, 18, 15, 19, 20],
    (_K85, 28): [1, 2, 4, 3, 7, 5, 6],
    (_K85, 29): [1, 2, 3, 4, 6, 5, 7, 8, 9, 10, 12, 13, 11],
    (_K85, 30): [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 10, 16, 15, 12, 14, 13],
    (_K85, 31): [1, 2, 3, 4, 5, 7, 6, 8, 12, 9, 10, 11, 14, 13],
    # Plate 6 의 15·16 은 휜 Rhizosolenia 둘이 엇갈려 놓여 상자가 서로 겹친다 — 그대로 둔다
    (_K85, 32): [1, 2, 3, 4, 5, 6, 7, 8, 16, 15, 12, 13, 14, 9, 10, 11],
})

# 1980 Barron (DSDP 57 ch.17) — 캡션이 짝수 쪽(p.34~44), 도판이 홀수 쪽(p.35~45). 저자명은
# 빼고 옮겼고 원문 철자(`Dephineis`·`Kieselviella`·`Rhizosolenia miocenia`)는 그대로 둔다.
# 규질편모조류(Plate 4 의 7 Distephanus · Plate 5 의 15·16 Mesocena)는 뺐다. 이명 괄호
# (`Nitzschia rolandii of Harper` · `T. praeconvexa of Schrader`)와 꼴 표시(`flat form`)는
# 이름에 안 넣었다. `Mukhina?` 의 `?` 는 저자에 붙은 것이라 저자와 함께 빠진다
_B80 = "1980_barron_dsdp57_off_northeast_japan"
SOURCE[_B80] = {n: (32 + 2 * n, 33 + 2 * n) for n in range(1, 7)}
CAPTIONS[_B80] = {
    1: {1: "Denticula seminae",
        **{k: "Denticula seminae var. fossilis" for k in (2, 3, 4)},
        **{k: "Denticula kamtschatica" for k in (5, 6, 7, 8)},
        **{k: "Denticula hustedtii" for k in (9, 10, 11)},
        12: "Denticula hyalina",
        13: "Denticula sp. cf. D. lauta", 14: "Denticula sp. cf. D. lauta",
        **{k: "Denticula sp. cf. D. kamtschatica" for k in (15, 16, 17)},
        **{k: "Denticula praedimorpha" for k in (18, 19, 20)},
        21: "Denticula dimorpha",
        22: "Denticula nicobarica", 23: "Denticula nicobarica",
        24: "Denticula lauta",
        25: "Dephineis penelliptica",
        **{k: "Denticula kanayae" for k in (26, 27, 28)},
        29: "Denticula punctata var. hustedtii",
        30: "Denticula ikebei",
        31: "Cussia tatsunokuchiensis",
        32: "Kieselviella carina",
        33: "Synedra jouseana var. 1"},
    2: {1: "Nitzschia pliocena", 2: "Nitzschia pliocena",
        3: "Nitzschia fossilis", 4: "Nitzschia fossilis",
        5: "Pseudoeunotia doliolus",
        6: "Thalassionema hirosakiensis",
        7: "Nitzschia heteropolica",
        8: "Nitzschia miocenica",
        9: "Nitzschia porteri sensu Burckle",
        10: "Nitzschia challengeri",
        11: "Nitzschia reinholdii",
        12: "Rhizosolenia curvirostris",
        13: "Synedra jouseana", 14: "Synedra jouseana",
        15: "Rhizosolenia hebetata f. hiemalis",
        16: "Rhizosolenia praebergonii",
        17: "Rhizosolenia barboi",
        18: "Rhizosolenia praebarboi"},
    3: {1: "Nitzschia reinholdii",
        2: "Nitzschia jouseae",
        3: "Nitzschia miocenica",
        4: "Nitzschia sp. aff. N. miocenica",
        5: "Nitzschia porteri sensu Burckle",
        6: "Thalassiosira miocenica",
        7: "Thalassiosira burckliana",
        8: "Thalassiosira convexa var. aspinosa",
        9: "Asterolampra acutiloba",
        10: "Coscinodiscus lewisianus",
        11: "Coscinodiscus yabei",
        12: "Coscinodiscus plicatus s. ampl.",
        13: "Hemidiscus cuneiformis"},
    4: {1: "Cosmiodiscus insignis",
        2: "Goniothecium tenue",
        3: "Cussia tatsunokuchiensis",
        4: "Rouxia californica s. ampl.",
        5: "Coscinodiscus temperei",
        6: "Coscinodiscus endoi",
        8: "Rhizosolenia miocenia",
        9: "Nitzschia heteropolica",
        10: "Lithodesmium reynoldsii"},
    5: {1: "Actinocyclus oculatus", 3: "Actinocyclus oculatus",
        2: "Actinocyclus ingens",
        4: "Thalassiosira oestrupii",
        5: "Thalassiosira antiqua",
        6: "Thalassiosira sp. 1", 7: "Thalassiosira sp. 1",
        8: "Actinocyclus ingens var. 1", 12: "Actinocyclus ingens var. 1",
        9: "Thalassiosira sp. 2",
        10: "Coscinodiscus pustulatus",
        11: "Thalassiosira gravida",
        13: "Stephanopyxis horridus",
        14: "Thalassiosira convexa var. 1"},
    6: {1: "Thalassiosira nidulus var. delicata n. var.", 4: "Thalassiosira nidulus var. delicata n. var.",
        2: "Thalassiosira jacksonii", 6: "Thalassiosira jacksonii",
        3: "Thalassiosira punctata",
        5: "Thalassiosira nidulus var. nidulus",
        7: "Thalassiosira zabelinae",
        **{k: "Thalassiosira nativa" for k in (8, 9, 12)},
        10: "Thalassiosira sp. aff. T. jacksonii",
        11: "Thalassiosira gravida", 14: "Thalassiosira gravida",
        13: "Porosira glacialis",
        15: "Thalassiosira gravida",
        16: "Thalassiosira convexa var. 1"},
}
PARAMS.update({(_B80, pg): dict(grow=15, min_area=3000, min_side=40, margin="0.03,0.06,0.03,0.05")
               for pg in (35, 37, 39, 41, 43, 45)})
# 맨 위 상자는 `PLATE n` 머리글, 가로 막대는 축척 막대다. Plate 4 의 7 · Plate 5 의 15·16 은
# 규질편모조류라 None
ASSIGN.update({
    (_B80, 35): [None, 1, 2, 3, 6, 8, 5, 7, 4, None, 9, 10, 12, 11, 13, 14, 15, 16, None,
                 23, 24, 21, 22, 18, 19, 20, 30, 26, 27, 28, 29, 31, 32],
    (_B80, 37): [None, 1, 2, 3, 4, 5, 6, None, 9, 7, 8, 11, 12, 10, 16, 13, 18, 14, 17, 15],
    (_B80, 39): [None, 1, 2, 3, 4, 5, 7, 6, None, 8, 9, 10, 11, 12, 13],
    (_B80, 41): [1, None, 2, 3, 4, None, 5, 6, None, 8, 9, 10],
    (_B80, 43): [None, 1, 2, 3, 4, 5, 6, 8, 7, None, 9, 10, 11, 12, 13, 14, None, None],
    (_B80, 45): [None, 1, 3, 2, 4, 5, 6, 7, 8, 9, 10, None, 13, 11, 12, 14, 15, 16],
})
# Plate 1 오른쪽 세로줄(17·25·33)은 팽창이 한 덩이로 붙였다
MANUAL_BOXES.update({
    (_B80, 35): {17: (1370, 558, 1434, 790), 25: (1320, 805, 1475, 1328),
                 33: (1316, 1350, 1452, 1778)},
})

# 1975 Koizumi (DSDP 31 ch.39) — 캡션은 도판 앞쪽(p.30~31 · 33 · 35 · 37~38 · 40), 도판은
# p.32 · 34 · 36 · 39 · 41. 저자명은 빼고 옮겼고 `forma` 는 `f.` 로 줄였다. OCR 의 `wax.`·
# `war.` 는 `var.`, `jasciculata` 는 `fasciculata`, `manifesto` 는 `manifesta`, `nordenskiòldi`
# 는 렌더한 쪽대로 원문 `nordenskiöldi` 로 둔다
_K75 = "1975_koizumi_dsdp31_western_pacific_margin"
SOURCE[_K75] = {1: (30, 32), 2: (33, 34), 3: (35, 36), 4: (37, 39), 5: (40, 41)}
CAPTIONS[_K75] = {
    1: {1: "Denticula seminae", 2: "Denticula seminae", 3: "Denticula seminae",
        **{k: "Denticula seminae var. fossilis" for k in range(4, 13)},
        **{k: "Denticula kamtschatica" for k in range(13, 21)},
        **{k: "Denticula hyalina" for k in range(21, 27)},
        27: "Denticula dimorpha", 28: "Denticula dimorpha",
        29: "Rhizosolenia praebergonii", 30: "Rhizosolenia praebergonii",
        31: "Rhizosolenia hebetata", 32: "Rhizosolenia hebetata",
        33: "Rhizosolenia styliformis",
        34: "Rhizosolenia hebetata",
        35: "Rhizosolenia curvirostris", 36: "Rhizosolenia curvirostris",
        37: "Rhizosolenia curvirostris",
        38: "Rhizosolenia alata",
        39: "Rhizosolenia sp. a",
        40: "Rhizosolenia sp. e",
        **{k: "Pseudoeunotia doliolus" for k in range(41, 46)},
        46: "Nitzschia fossilis",
        47: "Nitzschia reinholdii", 48: "Nitzschia reinholdii",
        49: "Nitzschia cyclidrius",
        50: "Thalassionema nitzschioides", 51: "Thalassionema nitzschioides",
        52: "Rouxia californica"},
    2: {**{k: "Actinocyclus divisus" for k in (1, 2, 3, 4)},
        5: "Bacterosira fragilis", 6: "Bacterosira fragilis",
        **{k: "Actinocyclus curvatulus" for k in (7, 8, 9, 10)},
        **{k: "Actinocyclus ochotensis" for k in (11, 12, 13)},
        **{k: "Actinocyclus oculatus" for k in (14, 15, 16, 17)},
        18: "Coscinodiscus excentricus", 19: "Coscinodiscus excentricus",
        20: "Coscinodiscus excentricus var. fasciculata"},
    3: {**{k: "Coscinodiscus excentricus var. jousei" for k in (1, 2, 3, 4)},
        5: "Coscinodiscus excentricus var. leasareolatus",
        6: "Coscinodiscus marginatus",
        7: "Coscinodiscus marginatus f. fossilis",
        **{k: "Coscinodiscus pustulatus" for k in (8, 9, 10)},
        11: "Coscinodiscus nodulifer", 12: "Coscinodiscus nodulifer",
        13: "Coscinodiscus radiatus var. 1", 14: "Coscinodiscus radiatus var. 1",
        15: "Roperia tesselata", 16: "Roperia tesselata",
        17: "Pseudopodosira elegans"},
    4: {1: "Hemidiscus simplicissimus",
        2: "Hemidiscus cuneiformis",
        **{k: "Stephanopyxis dimorpha" for k in (3, 4, 5, 6)},
        7: "Stephanopyxis horridus", 8: "Stephanopyxis horridus",
        9: "Thalassiosira antiqua",
        **{k: "Thalassiosira decipiens" for k in range(10, 15)},
        **{k: "Thalassiosira convexa" for k in range(15, 21)},
        21: "Thalassiosira nativa", 22: "Thalassiosira nativa",
        23: "Thalassiosira hyalina",
        24: "Thalassiosira nordenskiöldi",
        25: "Thalassiosira kryophila", 26: "Thalassiosira kryophila",
        27: "Thalassiosira nidulus", 28: "Thalassiosira nidulus",
        29: "Porosira glacialis"},
    5: {1: "Porosira glacialis", 2: "Porosira glacialis",
        3: "Thalassiosira oestrupi", 4: "Thalassiosira oestrupi",
        5: "Thalassiosira undulosa",
        6: "Thalassiosira manifesta",
        **{k: "Thalassiosira gravida f. fossilis" for k in range(7, 13)},
        **{k: "Thalassiosira zabelinae" for k in range(13, 18)},
        **{k: "Thalassiosira usatschevii" for k in range(18, 22)},
        22: "Thalassiosira lineata",
        23: "Thalassiosira sp. 1", 24: "Thalassiosira sp. 1"},
}
PARAMS.update({(_K75, pg): dict(grow=9, min_area=3000, min_side=40, margin="0.03,0.06,0.03,0.05")
               for pg in (32, 34, 36, 39, 41)})
ASSIGN.update({
    (_K75, 32): [*range(1, 30), 32, 35, 31, 34, 37, 40, 30, 36, 33, 52, 41, None, 51, 44, 45,
                 46, 48, 49, 42, 47, 50, 43],
    (_K75, 34): [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 10, 13, 14, 15, 16, 20, 18, 19, 17],
    (_K75, 36): [1, 3, 4, 17, 2, 8, 5, 7, 9, 6, 11, 13, 10, 12, 15, 16, 14],
    (_K75, 39): [1, 2, 3, 4, 10, 8, 5, 6, 7, 11, 9, 15, 16, 17, 18, 13, 14, 19, 20, 12, 22,
                 23, 27, 21, 24, 29, 25, 26, 28],
    (_K75, 41): [1, 2, 3, 5, 6, 4, 9, 10, 7, 8, 12, 14, 15, 11, 13, 18, 16, 17, 23, 19, 24,
                 20, 21, 22],
})
# Plate 1 의 38·39 는 37(휜 Rhizosolenia)의 상자 안에 들어 있어 따로 안 잡혔다
MANUAL_BOXES.update({
    (_K75, 32): {38: (1168, 948, 1242, 1308), 39: (1258, 1032, 1337, 1332)},
})

# 1975 Koizumi (DSDP 32 ch.36) — 캡션은 홀수 쪽(p.17·19·21·23), 도판은 그 다음 짝수 쪽.
# 저자명은 빼고 옮겼다. 원문 철자 `Coscinodiscus temperi`·`Thalassiosira oestrupi`·
# Plate 4 의 30 `Nitzschia pliocene`(28·29·31·32 는 `pliocena`)는 그대로 둔다.
# Leg 31 편과 같은 해·같은 첫 저자라 크롭 표시를 `1975kon` 으로 갈랐다
_K32 = "1975_koizumi_dsdp32_northwestern_pacific"
SOURCE[_K32] = {n: (15 + 2 * n, 16 + 2 * n) for n in range(1, 5)}
CROP_TAG[_K32] = "1975kon"
CAPTIONS[_K32] = {
    1: {1: "Actinocyclus curvatulus", 2: "Actinocyclus curvatulus",
        **{k: "Coscinodiscus nodulifer" for k in range(3, 11)},
        11: "Coscinodiscus nodulifer var. cyclopus", 12: "Coscinodiscus nodulifer var. cyclopus",
        13: "Coscinodiscus vetustissimus", 14: "Coscinodiscus vetustissimus"},
    2: {1: "Coscinodiscus africanus", 2: "Coscinodiscus africanus",
        3: "Roperia tesselata", 4: "Roperia tesselata",
        5: "Coscinodiscus lineatus", 6: "Coscinodiscus lineatus",
        7: "Coscinodiscus anguste-lineatus", 8: "Coscinodiscus anguste-lineatus",
        **{k: "Thalassiosira lineata" for k in (9, 10, 11, 12)},
        13: "Thalassiosira oestrupi",
        14: "Coscinodiscus tabularis", 15: "Coscinodiscus tabularis",
        16: "Coscinodiscus endoi",
        17: "Macrora stella",
        18: "Coscinodiscus marginatus",
        **{k: "Coscinodiscus plicatus" for k in (19, 20, 21, 22)}},
    3: {1: "Actinocyclus ellipticus", 2: "Actinocyclus ellipticus", 3: "Actinocyclus ellipticus",
        4: "Asteromphalus robustus",
        5: "Asterolampra marylandica",
        6: "Coscinodiscus temperi", 7: "Coscinodiscus temperi",
        8: "Hemidiscus simplicissimus", 9: "Hemidiscus simplicissimus",
        10: "Hemidiscus cuneiformis", 11: "Hemidiscus cuneiformis",
        12: "Actinocyclus ochotensis", 13: "Actinocyclus ochotensis",
        14: "Stephanopyxis horridus", 15: "Stephanopyxis horridus",
        16: "Thalassiosira antiqua",
        **{k: "Thalassiosira convexa" for k in (17, 18, 19, 20)},
        **{k: "Thalassiosira praeconvexa" for k in range(21, 29)}},
    4: {**{k: "Pseudoeunotia doliolus" for k in (1, 2, 3, 4)},
        **{k: "Nitzschia fossilis" for k in range(5, 13)},
        **{k: "Nitzschia reinholdii" for k in range(13, 18)},
        **{k: "Nitzschia jouseae" for k in range(18, 28)},
        28: "Nitzschia pliocena", 29: "Nitzschia pliocena",
        30: "Nitzschia pliocene",
        31: "Nitzschia pliocena", 32: "Nitzschia pliocena",
        **{k: "Cussia tatsunokuchiensis" for k in (33, 34, 35)},
        36: "Cussia praepaleacea", 37: "Cussia praepaleacea",
        **{k: "Nitzschia porteri" for k in range(38, 44)},
        **{k: "Denticula seminae var. fossilis" for k in (44, 45, 46)},
        47: "Denticula kamtschatica",
        48: "Denticula hustedtii", 49: "Denticula hustedtii",
        50: "Rhizosolenia bergonii", 51: "Rhizosolenia bergonii",
        52: "Rhizosolenia barboi", 53: "Rhizosolenia barboi"},
}
PARAMS.update({(_K32, pg): dict(grow=9, min_area=3000, min_side=40, margin="0.03,0.06,0.03,0.05")
               for pg in (18, 20, 22, 24)})
ASSIGN.update({
    (_K32, 18): [3, 4, 1, 2, 7, 5, 6, 8, 9, 11, 12, 10, 13, 14],
    (_K32, 20): [1, 2, 3, 4, 5, 7, 6, 9, 8, 10, 13, 14, 15, 11, 12, 18, 16, 17, 21, 22, 19, 20],
    (_K32, 22): [1, 3, 4, 5, 2, 8, 9, 10, 11, 6, 7, 12, 13, 14, 15, 16, 19, 20, 17, 18, 27, 28,
                 21, 22, 23, 24, 25, 26],
    (_K32, 24): [*range(1, 12), None, 18, 19, None, 14, 15, 16, 17, 20, 21, 22, 26, 27, 37, 36,
                 24, 25, 53, 52, 34, 35, 28, 29, 33, 30, 31, 32, 50, 44, 45, 48, 49, 51, None,
                 40, 41, 39, 46, 47, 42, 43],
})
# Plate 4 — 12·23 이 세로로 붙어 한 상자가 됐고, 13·38 은 옅은 끝이 잘렸다
MANUAL_BOXES.update({
    (_K32, 24): {12: (1333, 88, 1422, 652), 23: (1338, 678, 1422, 928),
                 13: (56, 436, 166, 938), 38: (30, 1466, 100, 1842)},
})

# 1980 Koizumi (DSDP 55 ch.13) — 캡션 짝수 쪽(p.16·18·20), 도판 홀수 쪽(p.17·19·21).
# 저자명·`(emend.) Koizumi` 는 빼고 옮겼다. `n. sp.` 는 원문대로 둔다(파서가 꼬리를
# 분류용으로만 뗀다). 변종·품종 표기 `v.`·`f.` 도 원문대로. OCR 이 띄운 `bo realis`
# 를 붙였다
_K80 = "1980_koizumi_dsdp55_emperor_seamounts"
SOURCE[_K80] = {n: (14 + 2 * n, 15 + 2 * n) for n in range(1, 4)}
CAPTIONS[_K80] = {
    1: {**{k: "Nitzschia suikoensis n. sp." for k in range(1, 7)},
        **{k: "Thalassiosira borealis n. sp." for k in range(7, 11)},
        **{k: "Thalassiosira jacksonii n. sp." for k in range(11, 15)},
        **{k: "Thalassiosira opposita n. sp." for k in range(15, 18)},
        18: "Asterolampra acutiloba",
        19: "Actinocyclus ellipticus",
        20: "Actinocyclus ellipticus f. lanceolata",
        21: "Actinocyclus ellipticus v. elongatus"},
    2: {**{k: "Denticula kamtschatica" for k in range(1, 11)},
        11: "Denticula lauta", 12: "Denticula lauta",
        13: "Denticula punctata", 14: "Denticula punctata",
        **{k: "Nitzschia rolandii" for k in range(15, 21)},
        21: "Coscinodiscus curvatulus", 22: "Coscinodiscus curvatulus",
        23: "Asteromphalus hookeri",
        24: "Asterolampra marylandica",
        25: "Asteromphalus hungaricus",
        26: "Asteromphalus darwinii"},
    3: {**{k: "Nitzschia miocenica" for k in range(1, 9)},
        9: "Nitzschia jouseae", 10: "Nitzschia jouseae",
        **{k: "Nitzschia cf. oceanica" for k in range(11, 15)},
        **{k: "Thalassiosira miocenica" for k in range(15, 19)},
        **{k: "Thalassiosira praeconvexa" for k in range(19, 22)},
        **{k: "Thalassiosira plicata" for k in range(22, 26)},
        **{k: "Thalassiosira aff. borealis" for k in range(26, 30)}},
}
PARAMS.update({(_K80, pg): dict(grow=9, min_area=3000, min_side=40, margin="0.03,0.06,0.03,0.05")
               for pg in (17, 19, 21)})
ASSIGN.update({
    (_K80, 17): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, None, 10, 13, 12, 16, 17, 14, None, None,
                 20, 18, 19, None, None],
    (_K80, 19): [1, 2, 10, 13, 14, 3, 4, 5, 6, 9, 11, 12, 15, 16, 17, 18, 19, 20, 24, 7, 8, 21,
                 23, 22, 26, 25],
    (_K80, 21): [*range(1, 15), 24, 22, 17, 15, 18, 23, 16, 25, 19, 20, 21, 28, 29, 26, 27],
})
# Plate 1 — 11·15 는 옅은 가장자리가 조각으로 갈렸고, 21 은 긴 껍질의 아래 끝이 떨어졌다
MANUAL_BOXES.update({
    (_K80, 17): {11: (80, 546, 258, 724), 15: (338, 1013, 584, 1257), 21: (1234, 588, 1450, 1808)},
})

# 1995 Fenner (ODP 144 SR ch.3) — 디지털 낱장, 캡션이 도판 아래에 있다(p.22~25). 규조만 넣는다:
# Plate 1 전부(해양 부유성), Plate 2 의 19~25(담수 규조 — 1~18 은 해면 침골·와편모조류·
# 식물규소체), Plate 4 의 1~8(9~12 는 해면 침골). **Plate 3 은 규조가 없어 통째로 뺐다**
# (Archaeomonadacea·해면 침골). Plate 4 의 7 `Diatom resting spore` 은 속명이 없어 뺐다.
# `Hemidiscus? sp.`·`Hemidiscus cuneiformis var.`·`Thalassiosira jouseae (T. nidulus)` 의
# 괄호는 — 앞의 둘은 원문대로, 셋째는 이명 괄호라 이름에 안 넣었다
_F95 = "1995_fenner_odp144_western_pacific_guyots"
SOURCE[_F95] = {1: (22, 22), 2: (23, 23), 4: (25, 25)}
CAPTIONS[_F95] = {
    1: {1: "Chaetoceros messanensis",
        2: "Cyclotella litoralis", 3: "Cyclotella litoralis",
        4: "Pseudotriceratium cinnamomeum",
        5: "Hemidiscus sp. 1",
        6: "Actinocyclus sp. 1",
        7: "Actinocyclus curvatulus",
        8: "Coscinodiscus radiatus",
        9: "Thalassiosira sp.",
        10: "Hemidiscus? sp.",
        11: "Nitzschia interruptestriata",
        12: "Denticulopsis lauta",
        13: "Neodenticula seminae", 14: "Neodenticula seminae", 15: "Neodenticula seminae",
        16: "Thalassiosira sp. 1",
        17: "Hemidiscus cuneiformis var.",
        18: "Thalassiosira aff. decipiens",
        19: "Neodenticula kamtschatica", 20: "Neodenticula kamtschatica",
        21: "Neodenticula kamtschatica"},
    2: {19: "Cocconeis placentula",
        20: "Aulacoseira sp.",
        21: "Fragilaria sp.",
        22: "Cyclotella radiosa",
        23: "Fragilaria sp.", 24: "Fragilaria sp.",
        25: "Diploneis sp."},
    4: {1: "Coscinodiscus pacificus",
        2: "Rhaphoneis surirelloides",
        3: "Planktoniella sol",
        4: "Diploneis bombus",
        5: "Thalassiosira jouseae",
        6: "Asteromphalus ornithopus",
        8: "Xanthiopyxis sp."},
}
PARAMS.update({(_F95, pg): dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
               for pg, b in ((22, 0.255), (23, 0.283), (25, 0.237))})
ASSIGN.update({
    (_F95, 22): [1, 2, 3, 4, 6, 7, 8, 5, 12, 11, 9, 10, 13, 14, 15, 16, 17, 18, 19, 21, 20],
    # Plate 2 는 담수 규조 19~25 만 — 나머지는 해면 침골·와편모조류·식물규소체
    (_F95, 23): [None] * 15 + [22, None, 25, 21, None, 19, 20, 23, None],
    # Plate 4 는 그림이 맞닿아 상자가 덩이로 붙었다 — 규조 일곱은 손 상자로
    (_F95, 25): [None, None, None, None],
})
MANUAL_BOXES.update({
    (_F95, 23): {24: (1148, 1332, 1188, 1402)},
    (_F95, 25): {1: (55, 30, 855, 850), 2: (795, 32, 872, 158), 3: (850, 28, 1452, 628),
                 4: (748, 718, 892, 1008), 5: (1108, 668, 1402, 962), 6: (172, 868, 718, 1424),
                 8: (1262, 1078, 1398, 1308)},
})
# ─── 2005 Winter, Arney & Wise (P38 · ODP 191 ch.2 · 북서태평양 Site 1179) ───
# 디지털 권. 캡션은 도판 위에 같이 있고, Plate P5·P6·P9 는 캡션 쪽 다음 쪽에 도판이
# 있다. Plate P11 은 규질편모조(Distephanus·Dictyocha)라 뺐다. 사진이 회색 판이고
# 바탕이 흰 종이라 문턱을 240 으로 올려 판째로 상자를 잡는다(캡션 글자는
# `min_area` 로 걸러진다). 캡션은 텍스트 레이어를 저자명 빼고 옮겼다
SOURCE["2005_winter_odp191_northwest_pacific"] = {
    1: (21, 21), 2: (22, 22), 3: (23, 23), 4: (24, 24), 5: (25, 26),
    6: (27, 28), 7: (29, 29), 8: (30, 30), 9: (31, 32), 10: (33, 33),
}
CAPTIONS["2005_winter_odp191_northwest_pacific"] = {
    1: {1: "Actinocyclus oculatus", 2: "Actinocyclus oculatus",
        3: "Actinocyclus ehrenbergii",
        4: "Actinocyclus ellipticus", 5: "Actinocyclus ellipticus",
        6: "Actinocyclus ellipticus var. elongatus",
        7: "Actinocyclus tenellus", 8: "Actinoptychus spp."},
    2: {1: "Asteromphalus arachne", 2: "Asterolampra acutiloba",
        3: "Asteromphalus oligocenicus", 4: "Asterolampra grevillei",
        5: "Asteromphalus heptactis"},
    3: {1: "Asteromphalus symmetricus", 2: "Asteromphalus symmetricus",
        3: "Asteromphalus hookeri",
        4: "Asteromphalus parvulus", 5: "Asteromphalus parvulus"},
    4: {1: "Azpeitia nodulifer", 2: "Azpeitia nodulifer", 3: "Azpeitia tabularis",
        4: "Azpeitia neocrenulata", 5: "Azpeitia neocrenulata"},
    5: {1: "Coscinodiscus marginatus", 2: "Coscinodiscus marginatus",
        3: "Coscinodiscus radiatus", 4: "Coscinodiscus radiatus",
        5: "Paralia sulcata",
        6: "Hemidiscus cuneiformis", 7: "Hemidiscus cuneiformis",
        8: "Roperia tesselata", 9: "Diploneis cf. bombus"},
    # 18 은 원문이 "Nitzschia sicula var. (Castracane) Hustedt" — 변종 이름이 없다.
    # 271 의 `Rouxia peragalli variety` 처럼 적는다
    6: {1: "Denticulopsis lauta", 2: "Denticulopsis lauta",
        3: "Nitzschia rolandii", 4: "Nitzschia rolandii",
        5: "Neodenticula kamtschatica", 6: "Neodenticula kamtschatica",
        **{k: "Neodenticula koizumii" for k in range(7, 11)},
        **{k: "Neodenticula seminae" for k in range(11, 14)},
        14: "Nitzschia cf. extincta", 15: "Nitzschia cf. extincta",
        16: "Nitzschia cf. interruptestriata", 17: "Nitzschia cf. interruptestriata",
        18: "Nitzschia sicula variety",
        **{k: "Nitzschia reinholdii" for k in range(19, 22)},
        22: "Nitzschia marina", 23: "Nitzschia miocenica",
        24: "Nitzschia jouseae", 25: "Nitzschia jouseae",
        **{k: "Fragilariopsis doliolus" for k in range(26, 29)},
        29: "Nitzschia fossilis", 30: "Nitzschia fossilis",
        31: "Rouxia spp.", 32: "Rouxia californica",
        33: "Bogorovia lancettula", 34: "Koizumia tatsunokuchiensis",
        35: "Rossiella elongata"},
    7: {1: "Hemiaulus sp. 1", 2: "Hemiaulus sp. 1", 3: "Hemiaulus sp. 2",
        4: "Dactyliosolen spp.",
        5: "Proboscia curvirostris", 6: "Proboscia curvirostris",
        7: "Odontella aurita", 8: "Lithodesmium reynoldsii",
        9: "Lithodesmium reynoldsii?"},
    8: {1: "Thalassiosira sp. D sensu Akiba 1985", 2: "Thalassiosira sp. D sensu Akiba 1985",
        3: "Thalassiosira sp. C sensu Akiba 1985", 4: "Thalassiosira sp. C sensu Akiba 1985",
        5: "Thalassiosira sp. 10", 6: "Thalassiosira sp. 10",
        7: "Triceratium sp. 1", 8: "Bacteriastrum hyalinum"},
    9: {1: "Thalassiosira antiqua", 2: "Thalassiosira antiqua",
        **{k: "Thalassiosira cf. inura" for k in range(3, 6)},
        6: "Thalassiosira cf. complicata",
        7: "Thalassiosira eccentrica", 8: "Thalassiosira eccentrica",
        9: "Thalassiosira nordenskioeldii",
        10: "Thalassiosira lineata", 11: "Thalassiosira lineata",
        **{k: "Thalassiosira oestrupii" for k in range(12, 15)},
        **{k: "Thalassiosira miocenica" for k in range(15, 18)},
        18: "Trachyneis aspera"},
    # 4 는 원문이 "aberrant specimen" 을 덧붙였다 — 꼴 표시라 이름에 안 넣었다
    10: {**{k: "Thalassiosira cf. kolbei" for k in range(1, 4)},
         4: "Thalassiosira leptopus", 5: "Thalassiosira leptopus",
         6: "Thalassiosira leptopus"},
}
PARAMS.update({("2005_winter_odp191_northwest_pacific", pg):
               dict(thr=240, grow=3, min_area=20000, min_side=80)
               for pg in (21, 22, 23, 24, 26, 28, 29, 30, 32, 33)})
ASSIGN.update({
    ("2005_winter_odp191_northwest_pacific", 21): [1, 3, 6, 2, 7, 4, 5, 8],
    ("2005_winter_odp191_northwest_pacific", 22): [1, 2, 3, 5, 4],
    ("2005_winter_odp191_northwest_pacific", 23): [1, 2, 3, 4, 5],
    ("2005_winter_odp191_northwest_pacific", 24): [1, 2, 3, 4, 5],
    ("2005_winter_odp191_northwest_pacific", 26): [1, 2, 3, 4, 5, 7, 6, 8, 9],
    ("2005_winter_odp191_northwest_pacific", 28): [7, 8, 9, 10, 20, 19, 14, 16, 15, 17, 18, 11, 12, 13,
                                                   22, 25, 24, 23, 31, 32, 21, 26, 33, 35, 29, 27, 28, 30],
    ("2005_winter_odp191_northwest_pacific", 29): [1, 3, 5, 2, 6, 4, 9, 8, 7],
    ("2005_winter_odp191_northwest_pacific", 30): [1, 2, 3, 4, 7, 8, 5, 6],
    ("2005_winter_odp191_northwest_pacific", 32): [1, 2, 3, 4, 5, 8, 6, 7, 9, 10, 11, 12, 13, 14, 16, 15, 17, 18],
    ("2005_winter_odp191_northwest_pacific", 33): [1, 4, 2, 3, 6, 5],
})
# Plate P6 의 1~6 은 작고 옅은 판이라 문턱 240 에 안 잡히고, 34 도 놓쳤다
MANUAL_BOXES.update({
    ("2005_winter_odp191_northwest_pacific", 28): {
        1: (234, 257, 354, 364), 2: (234, 449, 358, 556), 3: (384, 257, 449, 424),
        4: (383, 475, 440, 597), 5: (477, 257, 564, 382), 6: (470, 442, 574, 563),
        34: (436, 1708, 497, 1987)},
})


# ─── 2002 Olschesky & Laws (P38 · ODP 185 ch.7 · 북서태평양 Site 1149) ───
# 디지털 권 data report. 캡션이 도판 위에 같이 있다(Plate P1~P9 = p.23~31). 2005 Winter
# 와 같은 회색 판이라 같은 문턱으로 판째 잡는다. 철자는 인쇄대로 뒀다(`Thalssiosira`
# · `Roperioa tesselate` · `Rosiella` · `Nitschia cf. sisula` · `hepatis`) — 약자만
# 폈다(P1 의 6 `T.` · P4 의 7 `A.`)
SOURCE["2002_olschesky_laws_odp185_nwpacific"] = {n: (22 + n, 22 + n) for n in range(1, 10)}
CAPTIONS["2002_olschesky_laws_odp185_nwpacific"] = {
    1: {1: "Thalassiosira antiqua", 2: "Thalassiosira antiqua",
        3: "Thalassiosira convexa", 4: "Thalassiosira convexa",
        5: "Thalassiosira decipiens", 6: "Thalassiosira eccentrica",
        7: "Thalassiosira gravida", 8: "Thalassiosira jouseae",
        9: "Thalssiosira leptopus"},
    2: {1: "Thalassiosira lineata", 2: "Thalassiosira oestrupii",
        3: "Thalassiosira plicata", 4: "Thalassiosira symbolophora",
        5: "Thalassiosira symmetrica", 6: "Thalassiosira trifulta",
        7: "Thalassiosira sp. A"},
    3: {1: "Coscinodiscus asteromphalus", 2: "Coscinodiscus curvatulus",
        3: "Coscinodiscus endoi",
        4: "Coscinodiscus marginatus", 5: "Coscinodiscus marginatus",
        6: "Azpeitia nodulifera var. cyclopus", 7: "Azpeitia nodulifera",
        8: "Coscinodiscus radiatus", 9: "Coscinodiscus tabularis"},
    4: {1: "Actinocyclus cubitus", 2: "Actinocyclus curvatulus",
        3: "Actinocyclus ellipticus", 4: "Actinocyclus ellipticus var. elongatus",
        5: "Actinocyclus ingens", 6: "Actinocyclus octonarius",
        7: "Actinocyclus oculatus"},
    # 3 은 원문 "Arachnoidiscus schmidtii n. sp. Hajos" — 이 논문이 세운 이름이 아니라
    # `n. sp.` 를 뺐다(붙이면 도감이 이 논문의 신종으로 읽는다)
    5: {1: "Actinoptychus senarius", 2: "Actinoptychus splendens",
        3: "Arachnoidiscus schmidtii", 4: "Asteromphalus arachne",
        5: "Asteromphalus hepatis", 6: "Azpeitia neocrenulata"},
    # P7 의 9 는 원문 "Unknown species A" — `Unknown` 이 속으로 읽히지 않게 270 의
    # `Gen. et sp. indet.` 꼴로 적었다
    6: {1: "Rhizosolenia praebergonii", 2: "Roperioa tesselate",
        3: "Rosiella tatsunokuchiensis", 4: "Rosiella cf. tatsunokuchiensis",
        5: "Rouxia californica", 6: "Gomphonema cf. affine",
        7: "Simonseniella barboi", 8: "Simonseniella curvirostris"},
    7: {1: "Bacteriosira bathyomphala", 2: "Bacteriosira bathyomphala",
        3: "Cocconeis cf. pseudomarginata", 4: "Surirella cf. ovada",
        5: "Delphineis simonsenii", 6: "Delphineis surirella",
        7: "Navicula cf. flanatica", 8: "Epithemia sp. A",
        9: "Gen. et sp. indet. A", 10: "Diploneis smithii", 11: "Navicula lyrella"},
    8: {1: "Nitzschia fossilis", 2: "Nitzschia interruptestriata",
        3: "Nitzschia interruptestriata", 4: "Nitzschia jouseae",
        5: "Nitzschia kolackzeckii", 6: "Nitzschia marina",
        7: "Nitzschia pliocena", 8: "Nitzschia reinholdii",
        9: "Nitzschia rolandii", 10: "Nitzschia cf. sicula",
        11: "Nitschia cf. sisula", 12: "Pseudoeunotia doliolus"},
    9: {**{k: "Denticulopsis simonsenii" for k in (1, 2, 3, 6, 7)},
        4: "Denticulopsis hyalina", 5: "Denticulopsis hyalina",
        8: "Neodenticula koizumii", 9: "Neodenticula koizumii",
        10: "Neodenticula seminae"},
}
PARAMS.update({("2002_olschesky_laws_odp185_nwpacific", pg):
               dict(thr=240, grow=3, min_area=20000, min_side=80)
               for pg in range(23, 32)})
ASSIGN.update({
    ("2002_olschesky_laws_odp185_nwpacific", 23): [1, 2, 3, 4, 5, 6, 7, 9, 8],
    ("2002_olschesky_laws_odp185_nwpacific", 24): [2, 3, 1, 4, 5, 6, 7],
    ("2002_olschesky_laws_odp185_nwpacific", 25): [1, 3, 2, 5, 4, 6, 7, 8, 9],
    ("2002_olschesky_laws_odp185_nwpacific", 26): [2, 3, 1, 4, 5, 7, 6],
    ("2002_olschesky_laws_odp185_nwpacific", 27): [1, 2, 3, 4, 6, 5],
    ("2002_olschesky_laws_odp185_nwpacific", 28): [1, 2, 3, 4, 5, 6, 7, 8],
    ("2002_olschesky_laws_odp185_nwpacific", 29): [1, 2, 3, 4, 5, 7, 6, 8, 10, 11, 9],
    ("2002_olschesky_laws_odp185_nwpacific", 30): [1, 2, 3, 4, 5, 6, 9, 8, 7, 10, 12, 11],
    ("2002_olschesky_laws_odp185_nwpacific", 31): [4, 5, 1, 2, 3, 6, 7, 8, 9, 10],
})


# ─── 2003 Maruyama & Shiono (P38 · ODP 186 ch.2 · 산리쿠 앞바다 Site 1150·1151) ───
# 디지털 권. 플라이오세 *Thalassiosira trifulta* 무리를 LM·SEM 으로 보인 도판 넷
# (P1~P3 은 캡션이 도판 위, P4 는 캡션 p.37 · 도판 p.38). 판끼리 1~2 px 골로만 붙어
# 있어 p.34~36 은 상자가 합쳐진다 — 그 쪽들은 흰 골의 밝기 단면으로 잰 손 상자로
# 자른다. 캡션의 화살표 약자(R·CF·OC·MF·OP·T)는 이름이 아니라 뺐다
SOURCE["2003_maruyama_shiono_odp186_sanriku"] = {1: (34, 34), 2: (35, 35), 3: (36, 36), 4: (37, 38)}
CAPTIONS["2003_maruyama_shiono_odp186_sanriku"] = {
    1: {k: "Thalassiosira bipora" for k in range(1, 8)},
    2: {k: "Thalassiosira bipora f. prima" for k in range(1, 8)},
    3: {k: "Thalassiosira praeoestrupii" for k in range(1, 8)},
    4: {**{k: "Thalassiosira cf. praeoestrupii" for k in (1, 2, 3)},
        **{k: "Thalassiosira frenguelliopsis" for k in (4, 5, 6, 7, 10, 11)},
        8: "Thalassiosira tetraoestrupii", 9: "Thalassiosira exceptiuncula",
        12: "Thalassiosira tetraoestrupii"},
}
PARAMS.update({("2003_maruyama_shiono_odp186_sanriku", pg):
               dict(thr=250, grow=0, min_area=20000, min_side=80, pad=2) for pg in (34, 35, 36)})
PARAMS[("2003_maruyama_shiono_odp186_sanriku", 38)] = dict(thr=245, grow=1, min_area=20000, min_side=80, pad=2)
ASSIGN.update({
    ("2003_maruyama_shiono_odp186_sanriku", 34): [None, None],
    ("2003_maruyama_shiono_odp186_sanriku", 35): [1, 2, 3, 4, None, 7],
    ("2003_maruyama_shiono_odp186_sanriku", 36): [1, 2, None],
    ("2003_maruyama_shiono_odp186_sanriku", 38): list(range(1, 13)),
})
MANUAL_BOXES.update({
    ("2003_maruyama_shiono_odp186_sanriku", 34): {
        1: (236, 453, 902, 956), 2: (904, 453, 1571, 956),
        3: (236, 960, 903, 1511), 4: (904, 960, 1572, 1511),
        5: (235, 1513, 678, 1878), 6: (680, 1513, 1124, 1878), 7: (1128, 1513, 1571, 1878)},
    ("2003_maruyama_shiono_odp186_sanriku", 35): {
        5: (233, 1508, 673, 1872), 6: (674, 1508, 1119, 1872)},
    ("2003_maruyama_shiono_odp186_sanriku", 36): {
        3: (238, 991, 900, 1542), 4: (903, 991, 1569, 1542),
        5: (238, 1544, 681, 1911), 6: (683, 1544, 1126, 1911), 7: (1128, 1544, 1570, 1911)},
})


# ─── 1995 Gladenkov & Barron (P38 · ODP 145 ch.2 · 디트로이트 해산 Hole 884B) ───
# 스캔 권(150 dpi JPEG). 오려 붙인 그림 아래에 캡션이 있다(Plate 1~9 = p.13~21). 텍스트
# 레이어 OCR 이 깨져(`‰c<?‰ vigilans`) 캡션은 전부 200 dpi 로 렌더해 읽었다. 위 머리말과
# 아래 캡션은 `margin` 으로 걷는다(아래 비율은 캡션 첫 줄의 y 를 텍스트 레이어에서 재서
# 넣었다). 같은 표본의 초점 다른 사진은 `14a`·`14b` 꼬리로 따로 자른다.
# 원문 "Chaetoceros spore" 는 `Chaetoceros spp. (spore)` 로 적었다 — 그대로 두면
# `spore` 가 종소명으로 읽힌다
SOURCE["1995_gladenkov_barron_odp145_detroit"] = {n: (12 + n, 12 + n) for n in range(1, 10)}
CAPTIONS["1995_gladenkov_barron_odp145_detroit"] = {
    1: {1: "Rocella vigilans", 2: "Rocella vigilans",
        3: "Rocella gelida", 7: "Rocella gelida",
        4: "Rocella gelida var. schraderi", 8: "Rocella gelida var. schraderi",
        **{k: "Rocella semigelida" for k in (5, 6, 9, 10, 12)},
        11: "Raphidodiscus marylandicus",
        13: "Kozloviella minor", 20: "Kozloviella minor",
        14: "Coscinodiscus lewisianus var. levis",
        **{k: "Lisitzinia ornata" for k in (15, 16, 17, 18)},
        19: "Lisitzinia ornata f. pentagona"},
    # 3~6·9 는 이 논문이 세운 종이다(9 가 완모식)
    2: {1: "Paralia sulcata", 2: "Melosira architecturalis",
        **{k: "Thalassiosira praefraga sp. nov." for k in (3, 4, 5, 6, 9)},
        7: "Thalassiosira dubiosa", 8: "Thalassiosira mediaconvexa",
        10: "Thalassiosira lusca", 11: "Thalassiosira lusca",
        12: "Thalassiosira irregulata", 13: "Thalassiosira irregulata",
        **{k: "Thalassiosira fraga" for k in (14, 15, 18)},
        16: "Thalassiosira aff. mediaconvexa", 17: "Chaetoceros spp. (spore)",
        19: "Goniothecium odontella", 20: "Azpeitia salisburyana",
        21: "Azpeitia praenodulifera"},
    3: {1: "Azpeitia sp. aff. Azpeitia praenodulifera",
        **{k: "Cestodiscus kugleri" for k in range(2, 7)},
        7: "Cestodiscus kugleri?",
        8: "Cestodiscus trochus", 10: "Cestodiscus trochus",
        9: "Azpeitia tabularis", 11: "Azpeitia tabularis",
        12: "Coscinodiscus rhombicus", 13: "Coscinodiscus lewisianus"},
    4: {1: "Simonseniella praebarboi", 2: "Simonseniella praebarboi",
        3: "Rhizosolenia norwegica", 4: "Rhizosolenia norwegica",
        5: "Rhizosolenia hotaense", 16: "Rhizosolenia hotaense",
        **{k: "Pyxilla spp." for k in (6, 15, 17)},
        **{k: "Hemiaulus sp. (pyxiloides)" for k in (7, 13, 14)},
        8: "Sceptroneis tenue-pesplanus group", 9: "Sceptroneis tenue-pesplanus group",
        10: "Goniothecium odontella",
        11: "Pseudotriceratium radiosoreticulatum", 12: "Pseudotriceratium radiosoreticulatum"},
    5: {**{k: "Cavitatus miocenicus" for k in (1, 2, 27)},
        **{k: "Cavitatus jouseanus" for k in (3, 15, 18, 19, 22, 23)},
        4: "Cavitatus exiguus", 5: "Cavitatus lanceolatus", 6: "Cavitatus lanceolatus",
        **{k: "Cavitatus rectus" for k in range(7, 11)},
        11: "Thalassionema nitzschioides", 12: "Thalassionema nitzschioides",
        13: "Thalassionema nitzschioides var. parva",
        **{k: "Cymatosira sp. aff. Cymatosira lorenziana" for k in (14, 20, 21)},
        **{k: "Cavitatus linearis" for k in (16, 17, 25)},
        24: "Azpeitia oligocenica", 26: "Azpeitia oligocenica",
        28: "Thalassiothrix longissima"},
    6: {1: "Rouxia isopolica", 2: "Rouxia isopolica",
        3: "Rouxia sp. cf. Rouxia granda", 4: "Rouxia sp. cf. Rouxia granda",
        5: "Rouxia naviculoides", 6: "Rouxia obesa", 7: "Rouxia obesa",
        8: "Pseudodimerogramma elegans",
        **{k: "Ikebea tenuis" for k in (9, 19, 20)},
        **{k: "Kisseleviella ezoensis" for k in (10, 11, 12)},
        13: "Mediaria splendida", 14: "Mediaria splendida",
        15: "Actinocyclus octonarius",
        16: "Kisseleviella carina", 17: "Kisseleviella carina",
        18: "Kisseleviella magnaareolata", 21: "Kisseleviella magnaareolata",
        22: "Goniothecium decoratum", 23: "Azpeitia biradiata"},
    7: {1: "Actinocyclus ingens", 2: "Actinocyclus ingens",
        3: "Actinocyclus tsugaruensis", 6: "Actinocyclus tsugaruensis",
        4: "Actinocyclus sp. (ohotensis-ingens form)", 5: "Actinocyclus sp. (ohotensis-ingens form)",
        7: "Actinocyclus ingens var. nodus"},
    8: {1: "Nitzschia challengeri", 2: "Nitzschia challengeri",
        **{k: "Nitzschia sp. aff. Nitzschia challengeri" for k in range(3, 9)},
        **{k: "Denticulopsis praelauta" for k in range(9, 20)},
        **{k: "Denticulopsis lauta" for k in range(20, 27)},
        27: "Yoshidaia divergens",
        **{k: "Nitzschia maleinterpretaria" for k in (28, 29, 30)},
        **{k: "Crucidenticula sawamurae" for k in (31, 32, 33, 36, 41, 42)},
        34: "Crucidenticula ikebei", 35: "Crucidenticula ikebei",
        **{k: "Crucidenticula kanayae" for k in (37, 38, 39, 40, 44, 45, 46, 47)},
        43: "Denticulopsis hyalina"},
    9: {1: "Asteromphalus sp. aff. Asteromphalus oligocenicus",
        6: "Asteromphalus sp. aff. Asteromphalus oligocenicus",
        2: "Asteromphalus sp. cf. Asteromphalus darwinii",
        3: "Asteromphalus sp. aff. Asteromphalus robustus-symmetricus",
        7: "Asteromphalus sp. aff. Asteromphalus robustus-symmetricus",
        4: "Coscinodiscus marginatus", 5: "Coscinodiscus marginatus",
        8: "Chaetoceros spp. (spore)", 9: "Stellarima group", 10: "Stellarima group"},
}
_GLA_BOTTOM = {13: 0.30, 14: 0.32, 15: 0.305, 16: 0.305, 17: 0.285,
               18: 0.315, 19: 0.33, 20: 0.315, 21: 0.305}
PARAMS.update({("1995_gladenkov_barron_odp145_detroit", pg):
               dict(grow=5, min_area=3000, min_side=40, margin=f"0.02,0.04,0.02,{b}")
               for pg, b in _GLA_BOTTOM.items()})
# 머리말(`DIATOM BIOSTRATIGRAPHY`)이 잡히는 쪽은 첫 상자가 `None` 이다
ASSIGN.update({
    ("1995_gladenkov_barron_odp145_detroit", 13):
        [None, 2, 3, 4, 1, 8, 7, 6, 5, 9, 11, 10, 12, "14a", 13, "15a", "15b", 16, "14b",
         20, 17, 18, 19],
    ("1995_gladenkov_barron_odp145_detroit", 14):
        [1, 2, 3, 4, 5, 6, "7a", 8, "7b", "9a", "10a", "9b", "9c", "10b", "11a", "11b",
         14, 12, "13a", "13b", "15a", "15b", 16, 18, 17, 21, 20, 19],
    ("1995_gladenkov_barron_odp145_detroit", 15):
        [None, 1, "3a", "3b", 2, "4a", "4b", 5, 6, 8, 9, 7, 12, 13, 10, 11],
    ("1995_gladenkov_barron_odp145_detroit", 16):
        [1, 2, 8, 9, 3, 4, 5, 6, 7, 17, 16, 15, 10, 13, 14, 11, 12],
    ("1995_gladenkov_barron_odp145_detroit", 17):
        [*range(1, 16), 20, 27, 16, 17, 18, 19, 28, 22, 23, 21, 25, 24, 26],
    ("1995_gladenkov_barron_odp145_detroit", 18):
        [*range(1, 15), 19, 20, 15, 18, 16, 17, 21, "23a", "23b", 22],
    ("1995_gladenkov_barron_odp145_detroit", 19): [2, 1, 3, 4, 5, "7a", 6, "7b"],
    ("1995_gladenkov_barron_odp145_detroit", 20):
        [*range(1, 20), 25, 26, 20, 21, 22, 23, 24, 27, 28, 29, None,
         31, 32, 33, 34, 35, 38, 39, 40, 36, 37, 47, 46, 41, 42, 45, 43, 44],
    ("1995_gladenkov_barron_odp145_detroit", 21):
        [None, 1, 3, 2, 4, 5, 7, 8, 6, "9a", "9b", 10],
})
# Plate 8 의 30a·30b 는 붙어 있어 한 상자로 잡혔다 — 둘 사이의 흰 틈에서 가른다
MANUAL_BOXES.update({
    ("1995_gladenkov_barron_odp145_detroit", 20): {
        "30a": (1280, 545, 1402, 760), "30b": (1398, 545, 1509, 760)},
})
# ── 1978 Dzinoridze 외 · 노르웨이 분지 (P38 C · DSDP 38–41 Suppl. ch.19) ──────────
# 캡션 짝수 쪽(Plate 1 이 pdf p.58), 도판은 다음 홀수 쪽. Plate 21~41 은 방산충
# (Kozlova · Petrushevskaya)이라 SOURCE 에 안 넣는다. **Plate 11 도 통째로 뺀다** —
# 1~3 의 `Naviculopsis` 는 규질편모조류 속이고 4~16 은 규질편모조류·에브리디안이다.
# Plate 14 의 11~13(Distephanus·Dictyocha·Mesocena) · Plate 17 의 3~6(Archaeomonas)도
# 캡션에서 뺐다 — 상자는 None 으로 걷는다
SOURCE["1978_dzinoridze_dsdp38_norwegian"] = {
    n: (56 + 2 * n, 57 + 2 * n) for n in range(1, 21) if n != 11
}

# 학명만 적는다(저자 뺌). 약자(`C.`·`S.`·`T.`)는 바로 위의 온전한 속으로 폈다.
# 원문의 `sp. n.` 은 파서가 읽는 `n. sp.` 로 옮긴다. 오식으로 보이는 것
# (`enlensteinii`·`thuomey`·`manifica`·`Sceletonema`)은 원문대로 둔다.
# Plate 15 fig.18 `Spora` 와 Plate 17 fig.15 `Genus indet. (resting spore)` 는
# 속을 모르는 휴면포자라 `Genus indet.` 으로 둔다
CAPTIONS["1978_dzinoridze_dsdp38_norwegian"] = {
  1: {**{k: "Stephanopyxis turris var. arctica" for k in (1, 2, 3, 4)},
      **{k: "Stephanopyxis turris var. intermedia" for k in (5, 6, 7)},
      8: "Stephanopyxis turris var. cylindrus",
      9: "Stephanopyxis grunowii var.",
      10: "Melosira architecturalis", 11: "Melosira architecturalis",
      12: "Sceletonema utriculosum", 13: "Sceletonema utriculosum"},
  2: {**{k: "Coscinodiscus argus" for k in (1, 2, 3, 4)},
      **{k: "Coscinodiscus monicae" for k in (5, 6, 7)},
      8: "Coscinodiscus asteromphalus var. hybrida",
      9: "Coscinodiscus asteromphalus var. hybrida"},
  3: {1: "Coscinodiscus debilis", 2: "Coscinodiscus debilis",
      3: "Coscinodiscus decrescens",
      4: "Coscinodiscus aff. tenerrimus",
      5: "Coscinodiscus obscurus var. minor",
      6: "Coscinodiscus decrescenoides", 7: "Coscinodiscus decrescenoides",
      8: "Coscinodiscus symbolophorus",
      9: "Coscinodiscus bulliens",
      10: "Coscinodiscus aff. africanus"},
  4: {**{k: "Coscinodiscus senarius" for k in (1, 2, 3, 4, 5)},
      6: "Podosira aff. maxima", 7: "Podosira aff. maxima",
      8: "Coscinodiscus simbirskianus", 9: "Coscinodiscus simbirskianus",
      10: "Stictodiscus kittonianus",
      11: "Pseudostictodiscus ovetschkinii",
      12: "Trochosira trochlea", 13: "Trochosira trochlea",
      14: "Trochosira mirabilis",
      15: "Trochosira spinosa"},
  5: {1: "Craspedodiscus coscinodiscus",
      2: "Pyxilla oligocaenica var. tenuis", 3: "Pyxilla oligocaenica var. tenuis",
      4: "Rhizosolenia sp. 1", 6: "Rhizosolenia sp. 1",
      5: "Craspedodiscus oblongus"},
  6: {**{k: "Actinoptychus undulatus" for k in (1, 2, 3, 4, 5)},
      6: "Brightwellia imperfecta", 7: "Brightwellia imperfecta",
      8: "Asterolampra vulgaris", 9: "Asterolampra vulgaris",
      10: "Asterolampra marylandica",
      11: "Rylandsia biradiata",
      12: "Asterolampra insignis"},
  7: {**{k: "Hemiaulus polymorphus" for k in range(1, 10)},
      **{k: "Hemiaulus sp. 1" for k in (10, 11, 12, 13)},
      **{k: "Hemiaulus danicus" for k in (14, 15, 16, 17)}},
  8: {1: "Hemiaulus polycystinorum var. polycystinorum",
      2: "Hemiaulus polycystinorum var. mesolepta",
      3: "Biddulphia ruthenica",
      4: "Hemiaulus sp. 3",
      5: "Hemiaulus sp. 4",
      6: "Hemiaulus longicornis", 7: "Hemiaulus longicornis",
      8: "Hemiaulus klushnikovii", 9: "Hemiaulus klushnikovii"},
  9: {**{k: "Hemiaulus sp. 5" for k in (1, 2, 3)},
      4: "Hemiaulus unicornutus",
      5: "Pterotheca clavata",
      6: "Pterotheca aculeifera",
      7: "Pterotheca spada",
      8: "Pseudopyxilla sp. 3", 9: "Pseudopyxilla sp. 3",
      10: "Pseudopyxilla sp. 2",
      11: "Dicladia sp. sensu Kanaya, 1957", 12: "Dicladia sp. sensu Kanaya, 1957",
      **{k: "Chaetoceros sp." for k in (13, 14, 15)},
      16: "Dicladia sp. sensu Kanaya, 1957",
      17: "Hercotheca? sp. sensu Kanaya, 1957", 18: "Hercotheca? sp. sensu Kanaya, 1957",
      **{k: "Pterotheca costata" for k in (19, 20, 21, 22, 23)}},
  10: {1: "Triceratium barbadense",
       2: "Pseudotriceratium chenevieri",
       3: "Trinacria excavata", 4: "Trinacria excavata",
       5: "Trinacria excavata f. tetragona",
       6: "Trinacria ventricosa",
       7: "Trinacria subcoronata",
       8: "Xanthiopyxis oblonga", 9: "Xanthiopyxis oblonga",
       **{k: "Xanthiopyxis umbonata" for k in (10, 11, 12, 13)},
       **{k: "Cymatosira sp. B" for k in (14, 15, 16, 17)},
       18: "Sceptroneis grunowii",
       19: "Grunowiella sp.",
       20: "Navicula directa"},
  12: {1: "Actinoptychus thumii", 2: "Actinoptychus thumii", 3: "Actinoptychus thumii",
       4: "Actinoptychus undulatus",
       5: "Stephanopyxis turris var.",
       6: "Rhizosolenia sp. 2",
       7: "Stictodiscus enlensteinii",
       8: "Biddulphia deodora",
       9: "Actinocyclus ingens",
       10: "Genus indet.",
       11: "Actinocyclus sp.",
       12: "Stictodiscus kittonianus",
       13: "Raphidodiscus marylandicus",
       14: "Hyalodiscus oculatus n. sp.", 15: "Hyalodiscus oculatus n. sp."},
  13: {1: "Coscinodiscus aff. asteromphalus",
       2: "Coscinodiscus kurzii", 3: "Coscinodiscus kurzii",
       4: "Coscinodiscus decrescenoides",
       5: "Coscinodiscus stellaris", 6: "Coscinodiscus stellaris",
       7: "Raphoneis sp.", 9: "Raphoneis sp.",
       8: "Raphoneis gemmifera",
       10: "Raphoneis amphiceros var. angularis",
       11: "Chaetoceros pliocenum", 12: "Chaetoceros pliocenum",
       13: "Synedra jouseana f. linearis"},
  14: {1: "Stephanopyxis corona", 2: "Stephanopyxis corona",
       **{k: "Stephanopyxis marginata" for k in (3, 4, 5, 6)},
       7: "Stephanopyxis spinossima",
       8: "Pseudotriceratium notabile",
       9: "Biddulphia thuomey",
       10: "Cocconeis vitrea"},
  15: {**{k: "Goniothecium decoratum" for k in (1, 2, 3, 4, 5)},
       6: "Goniothecium odontella var. danica",
       7: "Muelleriopsis limbata",
       8: "Stephanogonia polyacantha", 9: "Stephanogonia polyacantha",
       10: "Cladogramma ellipticum",
       11: "Cladogramma dubium",
       12: "Stephanogonia hanzawae",
       13: "Actinocyclus cholnokyi", 14: "Actinocyclus cholnokyi",
       15: "Paralia sulcata",
       16: "Pseudopodosira wittii", 17: "Pseudopodosira wittii",
       18: "Genus indet.",
       19: "Triceratium sp.",
       20: "Biddulphia thuomey"},
  16: {1: "Melosira sulcata", 2: "Melosira sulcata", 3: "Melosira sulcata",
       4: "Stephanopyxis turris var. cylindrus", 5: "Stephanopyxis turris var. cylindrus",
       **{k: "Stephanopyxis turris var. intermedia" for k in (6, 7, 8, 12)},
       9: "Hemiaulus kittonii",
       10: "Hemiaulus aff. subacatus",
       11: "Coscinodiscus sp."},
  17: {1: "Xanthiopyxis ovalis?",
       2: "Xanthiopyxis globosa",
       7: "Periptera sp.",
       8: "Periptera tetracladia",
       9: "Xanthiopyxis biscoctiformis",
       10: "Stephanogonia hanzawae",
       11: "Periptera sp. 2",
       12: "Xanthiopyxis sp.",
       13: "Xanthiopyxis acrolopha",
       14: "Stephanogonia poligona",
       15: "Genus indet."},
  18: {1: "Raphoneis lancettula", 3: "Raphoneis lancettula", 4: "Raphoneis lancettula",
       2: "Raphoneis sp. 1",
       5: "Gyrodiscus vortex",
       6: "Stephanopyxis marginata",
       7: "Stephanopyxis sp.",
       8: "Pseudotriceratium radiosoreticulatum",
       9: "Triceratium sp.",
       10: "Muelleriopsis limbata",
       **{k: "Pyxilla caputavis" for k in (11, 12, 13, 14)},
       15: "Rhizosolenia manifica n. sp.",
       16: "Pseudopyxilla directa"},
  19: {1: "Actinocyclus oculatus",
       2: "Coscinodiscus endoi",
       3: "Thalassiosira zabelinae", 4: "Thalassiosira zabelinae",
       5: "Thalassiosira sp.", 6: "Thalassiosira sp.",
       **{k: "Thalassiosira aff. manifesta" for k in (7, 8, 9, 10)},
       11: "Rhizosolenia miocenica"},
  20: {**{k: "Denticula hustedtii" for k in (1, 2, 11)},
       3: "Denticula punctata", 4: "Denticula punctata",
       **{k: "Denticula seminae" for k in (5, 6, 12, 13, 14)},
       7: "Denticula kamtschatica",
       **{k: "Denticula lauta" for k in (8, 9, 10)},
       15: "Pterotheca reticulata",
       16: "Thalassiosira nidulus",
       17: "Raphoneis sp. 1",
       18: "Raphoneis sp. 2",
       19: "Nitzschia sp. 1",
       20: "Nitzschia sp. 2",
       21: "Nitzschia aff. extincta",
       22: "Thalassiosira oestrupii", 23: "Thalassiosira oestrupii",
       24: "Thalassiosira decipiens",
       25: "Thalassiosira nativa",
       26: "Rhizosolenia barboi",
       27: "Thalassiosira gravida f. fossilis", 28: "Thalassiosira gravida f. fossilis",
       29: "Thalassiosira hyalina", 30: "Thalassiosira hyalina"},
}

# 상자 짚기 — 1·2(쪽 머리글)는 늘 None. 여럿을 문 상자는 None 으로 걷고 손 상자로 잰다
_D78 = "1978_dzinoridze_dsdp38_norwegian"
ASSIGN.update({
    (_D78, 59): [None, None, 2, "1b", "1a", "3a", "3b", 4, 6, "8a", 5, 7, "8b", 9, 10, 11, None, 12, None],
    (_D78, 61): [None, 1, 2, "5a", 4, 3, "5b", "6b", "6a", "8a", "8b", 7, 9],
    (_D78, 63): [None, None, 1, 2, 3, "4a", "4b", 6, 7, 5, 8, 9, 10],
    (_D78, 65): [None, 1, "2a", "2b", 3, None, 4, 6, 5, 9, 8, 7, 12, 14, 10, "11a", None, "11b", 13, 15],
    (_D78, 67): [None, None, "1a", "1b", "1c", "2b", "2a", "4b", 5, "4a", 3, "2c", "4c", 6],
    (_D78, 69): [None, None, "1a", "2a", 3, 4, 5, 6, "1b", "2b", 7, 10, 8, 12, 9, 11],
    (_D78, 71): [None, None, 1, 2, 3, 4, 6, 5, None, None, 9, 7, 8, 11, "13a", 10, "13b", 12, 14, 15, 16, 17],
    (_D78, 73): [None, "1a", "1b", 3, "4a", "4b", "2a", "2b", "5a", "9a", "9b", 7, 8, 6, "5b", None],
    (_D78, 75): [None, 1, 2, 3, 4, 6, 7, 8, None, 5, 9, 13, None, 15, 14, 16, 10, 17, 18, 19, 21, 20, 22, 23],
    (_D78, 77): [None, 1, 2, 3, "4a", 5, 7, "4b", 6, "9a", 10, 11, "8a", 12, "9b", "8b", 13, 16, 14, 18, 19, 15, 20, 17],
    (_D78, 81): [None, None, None, None, 3, 4, 5, None, 7, 8, 9, 10, 12, None, 14, 11, 13, 15],
    (_D78, 83): [None, None, 1, None, 2, None, None, 3, 4, 5, 8, 9, 10, 6, 7, None, 13, None, None, None, 11, 12],
    (_D78, 85): [None, None, None, 3, 4, None, None, None, None, None],
    (_D78, 87): [None, None, 1, 4, 6, 2, None, None, 3, None, 10, 13, 11, None, 12, 16, 14, 19, 18, 20, 17],
    (_D78, 89): [None, None, 1, 2, 3, 7, 4, 6, 5, 8, 9, 10, 11, 12],
    (_D78, 91): [None, None, 1, 2, 7, 8, None, None, 9, 10, None, None, 11, 12, 14, 13, 15],
    (_D78, 93): [None, None, 1, 2, 3, 4, 6, 5, 7, 10, 15, 8, 14, 16, 13, 11, 12, 9],
    (_D78, 95): [None, None, 2, 1, 3, None, None, 4, 5, 6, 8, 9, 7, 10, 11],
    (_D78, 97): [None, None, 1, 2, 3, None, 5, 6, 7, 8, 9, 10, 26, 11, 16, 13, 14, 15, 17, 22, 24, 18, 19, 20, 21, 25, 23, 27, 28, 30, 29],
})
MANUAL_BOXES.update({
    # Plate 1 의 13a·13b 는 한 상자로 붙었다
    (_D78, 59): {"13a": (1302, 1554, 1431, 1677), "13b": (1302, 1704, 1431, 1830)},
    # Plate 9 의 11 · 12a · 12b 는 한 테두리 안에 있다
    (_D78, 75): {11: (126, 924, 439, 1163), "12a": (132, 1180, 417, 1361), "12b": (132, 1385, 395, 1545)},
    # Plate 12 — 1 은 상자가 아래를 잘랐고, 2 와 6 이 한 상자로 붙었다
    (_D78, 81): {1: (170, 187, 678, 709), 2: (687, 174, 1242, 714), 6: (1245, 253, 1446, 687)},
    # Plate 14 — 그림들이 맞닿아 큰 상자 둘이 1~10 을 다 물었다. 규조 열 개를 다 쟀다
    (_D78, 85): {1: (168, 172, 747, 736), 2: (747, 199, 1096, 554), 5: (640, 681, 1101, 1140),
                 6: (177, 747, 640, 1212), 7: (504, 1146, 961, 1605), 8: (177, 1229, 500, 1566),
                 9: (194, 1622, 753, 1871), 10: (755, 1603, 1068, 1976)},
    # Plate 15 — 5·7 이 한 상자, 8·9·15 가 한 상자
    (_D78, 87): {5: (577, 478, 1042, 692), 7: (577, 698, 1042, 989), 8: (1044, 495, 1478, 885),
                 9: (1050, 890, 1440, 1220), 15: (1088, 1247, 1385, 1544)},
    # Plate 20 — 4 와 12 가 위아래로 붙었다
    (_D78, 97): {4: (528, 276, 618, 684), 12: (541, 690, 613, 933)},
})

# 1978 Schrader (DSDP 42 part 2 ch.41 · 흑해) — 캡션 짝수 쪽·도판 다음 홀수 쪽이
# Plate 12 까지 가고, 그 뒤는 쪽이 어긋난다(p.104 에 13·14 캡션, p.109 에 16·17 캡션).
# 흑해라 담수·기수 규조가 섞인다 — 그것도 규조라 넣는다. Plate 18 의 19~22·25~28
# (황금색조류 포낭)·29(규질편모조)·30~33(Hermesinum, ebridian)은 뺐다. 저자명·배율은
# 빼고 옮겼다. 형태 메모(triangulate·asymmetrical·girdle view·aberrant individual 등)는
# 이름에서 걷었다. 포자는 `<속> sp. (spore)` 로 적었다(`Stephanodiscus spores`·
# `Chaetoceros spores — different species`). `aff. Cocconeis disculoides` 는 파서가 속을
# 못 읽어 `Cocconeis aff. disculoides` 로 옮겼다. Plate 2 의 `oestruppi` 는 Plate 8 의
# 표기 `oestrupii` 로 맞췄다
_S78 = "1978_schrader_dsdp42_black_sea"
SOURCE[_S78] = {**{n: (78 + 2 * n, 79 + 2 * n) for n in range(1, 13)},
                13: (104, 105), 14: (104, 106), 15: (107, 108), 16: (109, 110),
                17: (109, 111), 18: (112, 113)}
_SC = "Stephanodiscus-Cyclotella sp. indet."
_Sin = "Stephanodiscus sp. indet."
_Tin = "Thalassiosira sp. indet."
_SAm = "Stephanodiscus astraea var. minutula"
_Scar = "Stephanodiscus carconensis"
_Mis = "Melosira islandica"
_Sbin = "Stephanodiscus binderianus"
_Ast = "Actinocyclus sp. (aff. Coscinodiscus stokesianus f. minor)"
CAPTIONS[_S78] = {
    1: {1: _SC, 2: "Stephanodiscus sp. (spore)", 3: "Stephanodiscus sp. (spore)",
        4: "Stephanodiscus sp. (spore)", 5: "Thalassiosira subsalina",
        6: "Stephanodiscus sp. (spore)", 7: "Stephanodiscus transylvanicus",
        8: "Stephanodiscus dubius", 9: "Stephanodiscus dubius"},
    2: {1: _SAm, 2: _SAm, 3: _SAm, 4: "Stephanodiscus transylvanicus", 5: _SAm,
        6: "Stephanodiscus hantzschii", 7: "Stephanodiscus astraea", 8: "Melosira granulata",
        9: "Actinocyclus ehrenbergii", 10: "Thalassiosira antiqua var. septata",
        11: "Stephanodiscus astraea", 12: _Sin, 13: "Thalassiosira oestrupii",
        14: "Actinocyclus ehrenbergii", 15: "Stephanodiscus aff. robustus",
        16: _Tin, 17: _Tin, 18: "Stephanodiscus dubius"},
    3: {1: "Stephanodiscus robustus", 2: "Stephanodiscus dubius",
        3: "Stephanodiscus omarensis", 4: "Stephanodiscus aff. dubius", 5: _Sin,
        6: _SAm, 7: _SAm, 8: "Melosira granulata var. angustissima f. curvata",
        9: "Melosira granulata var. angustissima f. curvata", 10: "Melosira aff. ambigua",
        11: "Stephanodiscus astraea", 12: "Stephanodiscus astraea"},
    4: {**{k: "Actinocyclus ehrenbergii" for k in range(1, 6)},
        6: "Melosira distans", 7: "Stephanodiscus omarensis", 8: "Melosira distans",
        9: "Stephanodiscus hantzschii", 10: "Cyclotella aff. comta",
        11: "Stephanodiscus dubius", 12: "Stephanodiscus pantocsekii", 13: _Sin, 14: _Tin,
        15: "Stephanodiscus astraea", 16: _Sbin, 17: _Mis, 18: _Mis, 19: _Sbin,
        20: "Cyclotella caspia", 21: "Cyclotella caspia", 22: "Stephanodiscus astraea",
        23: "Stephanodiscus astraea", 24: "Stephanodiscus aff. carconensis var. pusilla"},
    5: {1: "Stephanodiscus niagarae", 2: "Stephanodiscus transylvanicus",
        3: "Cyclotella operculata", 4: "Cyclotella operculata", 5: _Ast,
        6: "Actinocyclus ehrenbergii", 7: "Stephanodiscus transylvanicus",
        8: "Cyclotella caspia", 9: "Cyclotella caspia", 10: "Cyclotella operculata",
        11: _Ast, 12: _Sbin, 13: _Sbin},
    6: {1: "Coscinodiscus divisus", 2: "Coscinodiscus obscurus", 3: "Cyclotella pygmaea",
        4: "Stephanodiscus aff. carconensis", 5: "Stephanodiscus niagarae",
        6: "Stephanodiscus transylvanicus", 7: "Cyclotella pygmaea",
        8: _Scar, 9: _Scar, 10: _Scar, 11: _Sin},
    7: {1: "Melosira arenaria", 2: "Thalassiosira aff. lineata", 3: _SAm,
        4: "Stephanodiscus robustus", 5: "Actinocyclus ehrenbergii", 6: _Scar,
        7: "Stephanodiscus sp. indet. C", 8: "Stephanodiscus transylvanicus",
        9: "Stephanodiscus aff. carconensis", 10: "Stephanodiscus niagarae"},
    8: {1: "Stephanodiscus niagarae", 2: "Stephanodiscus transylvanicus",
        3: "Thalassiosira oestrupii", 4: _Sin,
        **{k: "Stephanodiscus transylvanicus" for k in range(5, 8)},
        8: _Tin, 9: "Thalassiosira subsalina", 10: "Thalassiosira subsalina", 11: _Sin,
        12: "Stephanodiscus astraea var. intermedia", 13: "Stephanodiscus astraea"},
    9: {1: _SC, 2: _SC, 3: "Melosira distans", 4: "Melosira distans", 5: _Scar,
        6: "Stephanodiscus dubius", 7: _Sin, 8: _Scar, 9: "Melosira ambigua",
        10: "Melosira ambigua", **{k: _Scar for k in range(11, 16)}, 16: _SAm, 17: _Mis,
        **{k: _Scar for k in range(18, 24)}, 24: _Mis, 25: _Sbin, 26: _Sbin, 27: _Scar,
        28: _Sin, **{k: "Melosira ambigua" for k in range(29, 33)}, 33: _SC},
    10: {1: "Actinocyclus sp. (Coscinodiscus stokesianus)", 2: _Mis, 3: _Mis,
         4: "Melosira distans", **{k: _Scar for k in range(5, 9)}, 9: _Mis, 10: _Scar,
         **{k: _Mis for k in range(11, 19)}},
    11: {**{k: _Sbin for k in range(1, 8)},
         8: "Cyclotella meneghiniana var. pluripunctata", 9: _Scar, 10: _Sbin, 11: _Sbin,
         12: "Thalassiosira sp. indet. b", 13: "Stephanodiscus aff. binderianus",
         14: _Scar, 15: _Scar, **{k: "Thalassiosira sp. indet. b" for k in range(16, 20)},
         20: _Scar, 21: "Melosira distans", 22: "Melosira distans", 23: _Mis, 24: _Mis,
         25: _Mis, 26: "Melosira distans", 27: _Mis, 28: "Melosira distans",
         29: "Melosira distans", 30: "Diatoma elongatum"},
    12: {1: "Cyclotella kützingiana", 2: "Cyclotella caspia", 3: "Cyclotella caspia",
         4: "Cyclotella kützingiana", 5: "Cyclotella kützingiana", 6: "Cyclotella caspia",
         **{k: "Cyclotella kützingiana" for k in range(7, 12)},
         12: "Stephanodiscus omarensis", 13: "Melosira roeseana", 14: _Scar,
         15: "Stephanodiscus astraea", 16: "Stephanodiscus dubius", 17: _Sin, 18: _Tin,
         **{k: _Sbin for k in range(19, 23)}, 23: "Stephanodiscus dubius"},
    13: {1: "Stephanodiscus robustus", 2: "Stephanodiscus astraea",
         3: "Actinocyclus normannii", 4: "Stephanodiscus robustus", 5: _Tin,
         6: "Surirella turgida", 7: "Navicula sp. indet.", 8: "Stephanodiscus astraea",
         9: "Navicula scutelloides", 10: "Cocconeis aff. disculoides", 11: _Tin,
         12: "Diploneis subovalis", 13: "Gyrosigma kützingii", 14: "Cymatopleura solea"},
    14: {1: "Gyrosigma sp. indet. (1)", 2: "Cymatopleura solea", 3: "Cymatopleura solea",
         4: "Stephanodiscus dubius", 5: "Cyclotella comta", 6: "Cyclotella pygmaea",
         7: "Cyclotella ocellata", 8: "Diploneis subovalis", 9: "Grammatophora oceanica",
         10: "Opephora martyi", 11: "Opephora martyi", 12: "?Achnanthes sp. indet.",
         13: "Epithemia zebra", 14: "Epithemia zebra", 15: "Diploneis budayana"},
    15: {1: "Rhabdonema adriaticum", 2: "Diploneis smithii", 3: "Cocconeis placentula",
         4: "Navicula palpebralis", 5: "Caloneis bacillum", 6: "Gyrosigma kützingii",
         7: "Synedra indica", 8: "Synedra indica", 9: "Achnanthes brevipes",
         10: "Grammatophora oceanica var. macilenta", 11: "Rhopalodia gibberula",
         12: "Rhoicosphenia curvata", 13: "Rhoicosphenia curvata",
         14: "Mastogloia elliptica", 15: "Diploneis ovalis var. oblongella",
         16: "Synedra undulata", 17: "Navicula hasta", 18: "Epithemia turgida"},
    16: {1: "Stephanodiscus niagarae", 2: _SC, 3: _SC, 4: _Scar,
         5: "Stephanodiscus astraea", 6: "Stephanodiscus astraea",
         7: "Stephanodiscus transylvanicus", 8: "Gyrosigma kützingii",
         9: "Gyrosigma kützingii"},
    17: {1: "Stephanodiscus niagarae", 2: "Stephanodiscus niagarae",
         3: "Stephanodiscus transylvanicus", 4: "Stephanodiscus transylvanicus"},
    18: {**{k: "Chaetoceros sp. (spore)" for k in range(1, 16)},
         16: "Rhizosolenia calcaravis", 17: "Skeletonema costatum",
         18: "Chaetoceros sp. (spore)", 23: _Mis, 24: _Mis},
}
PARAMS.update({(_S78, pg): dict(grow=9, min_area=3000, min_side=40, margin="0.03,0.06,0.03,0.05")
               for pg in (*range(81, 104, 2), 105, 106, 108, 110, 111, 113)})
ASSIGN.update({
    (_S78, 81): [1, 2, 3, 4, 5, 6, 7, 8, 9],
    (_S78, 83): [1, None, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 12, None],
    (_S78, 85): [1, 2, 3, 5, 4, 7, 6, 11, 12, 8, 9, 10],
    (_S78, 87): [3, 1, None, 4, 5, 8, 11, 10, 12, 9, 17, 13, 15, 14, 16, 18, 22, 23, 20, 19,
                 24, 21],
    (_S78, 89): [None, 1, 5, 8, 9, 10, 11, 13, 12],
    (_S78, 91): [1, 2, 3, 5, 4, 6, 7, 11, None, 10],
    (_S78, 93): [2, 1, 5, 3, 4, 8, 7, 6, 10, 9],
    (_S78, 95): [2, 3, 1, 6, 4, 5, 7, 9, 10, 8, 11, 13, 12],
    (_S78, 97): [3, None, 1, 2, 5, 6, 7, 8, 10, 15, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23,
                 20, 24, 25, 26, 27, 33, 29, 28, 30, 31, 32],
    (_S78, 99): [1, 2, 3, 4, 8, 5, 6, 7, 9, 10, 11, 14, 18, None, 15, 16, 17],
    (_S78, 101): [5, 6, 7, 1, 2, 3, 4, 8, 13, 30, 11, 10, 12, 9, 14, 15, 16, 17, 18, 19, 20, 22,
                  21, 23, 24, 25, 27, 26, 28, 29],
    (_S78, 103): [1, 2, 3, 4, 7, 8, 9, 6, 5, 10, 12, 13, 11, 18, 14, 15, 16, 17, 21, 23, 20, 22,
                  19],
    (_S78, 105): [1, 2, 14, 3, 4, 13, 6, 7, 5, 8, 9, 10, 12, 11],
    # Plate 14 의 1 은 인쇄 번호가 1·1a·1b·1c 넷이다. 5 는 같은 개체를 두 초점으로
    # 실어 번호가 하나다
    (_S78, 106): [1, None, 2, 3, 4, '5a', '5b', 6, '1b', 8, 15, 7, 9, 10, 12, 13, 14, 11],
    # Plate 15 의 14 도 두 초점이 번호 하나를 나눠 쓴다
    (_S78, 108): [1, 2, 4, None, 3, 16, 11, 9, 10, 8, 7, 17, 12, 13, '14a', '14b', 15],
    # Plate 16 의 9 번 상자는 번호가 없는 원반이라 뺐다(4 의 이웃)
    (_S78, 110): [8, None, 9, 5, 3, 6, 7, 4, None],
    (_S78, 111): [2, None, 3, 4],
    # Plate 18 — 규조는 1~18·23·24 뿐이다(나머지는 포낭·규질편모조·ebridian)
    (_S78, 113): [5, 1, 2, 3, 4, 6, 7, 9, 12, 14, 15, 8, 10, 11, 13, 17, 16, 18, None, None,
                  23, None, None, 24, *[None] * 9],
})
# 맞닿은 개체 — 둘 셋이 한 상자로 묶였다. 사각형이라 이웃이 조금 들어온다
MANUAL_BOXES.update({
    (_S78, 83): {2: (392, 40, 820, 330), 3: (825, 35, 1390, 420),
                 16: (88, 1195, 495, 1880), 17: (490, 1185, 975, 1885),
                 18: (980, 1185, 1410, 1885)},
    (_S78, 87): {2: (598, 55, 1130, 610), 6: (600, 595, 855, 840), 7: (905, 650, 1040, 785)},
    (_S78, 89): {2: (815, 40, 1395, 640), 3: (660, 515, 860, 725), 4: (690, 745, 835, 870),
                 6: (660, 885, 840, 1145), 7: (850, 655, 1425, 1525)},
    (_S78, 91): {8: (105, 1600, 385, 1880), 9: (390, 1625, 640, 1885)},
    (_S78, 97): {4: (1218, 45, 1355, 395), 9: (1240, 395, 1355, 630)},
    (_S78, 99): {12: (370, 1440, 580, 1870), 13: (590, 1490, 712, 1870)},
    (_S78, 106): {'1a': (245, 70, 510, 1055), '1c': (470, 68, 672, 820)},
    (_S78, 108): {5: (1188, 65, 1345, 740), 6: (1345, 60, 1460, 1325),
                  18: (1195, 1045, 1415, 1905)},
    (_S78, 110): {1: (118, 58, 1100, 690), 2: (118, 690, 960, 1180)},
    (_S78, 111): {'1a': (75, 55, 850, 715), '1b': (78, 575, 850, 1360),
                  '1c': (78, 1240, 850, 1915)},
})

# 1978 Jousé & Mukhina (DSDP 42 part 2 ch.42 · 흑해) — 한 쪽에 캡션 둘(PLATE 2·3,
# 4·5 …)이 오고 도판이 그 뒤 두 쪽에 온다. Plate 1 만 캡션 하나다. 대부분 SEM.
# 뺀 것: Plate 1 의 9(Archaeomonas)·14(Hermesinum, ebridian), Plate 19 의 10·11 과
# Plate 21 의 4·5(Archaeomonas), Plate 23 의 8~10(Distephanus, 규질편모조).
# 인쇄 오식 셋을 같은 논문의 다른 표기로 맞췄다 — `ehrengergii`(Plate 3) →
# `ehrenbergii`, `dubious`(Plate 8) → `dubius`, `stockesiansus`(Plate 4) →
# `stokesianus`. `servant-vildary`·`pontica`·`kutzingiana` 는 원문대로 둔다.
# Plate 12 의 `Thalassiosiral sp.` 는 렌더하면 `Thalassiosira? sp.` 이고, Plate 22 의
# `2Rhizosolenia sp.` 는 `?Rhizosolenia sp.` 로 읽었다. Plate 21 의 6 은 원문
# `Melosira moniliformis v. hispida Hust.?` — 저자를 걷고 `?` 를 붙여 둔다
_J78 = "1978_jouse_mukhina_dsdp42_black_sea"
SOURCE[_J78] = {1: (14, 15), **{n: (16 + 3 * ((n - 2) // 2), 17 + 3 * ((n - 2) // 2) + (n % 2))
                                for n in range(2, 24)}}
_Csv = "Cyclotella servant-vildary"
_Cse = "Cyclotella servant-vildary var. elegans"
_Csr = "Cyclotella servant-vildary f. robusta"
_Jcar = "Stephanodiscus carconensis"
_Jpon = "Stephanodiscus pontica"
_Jdub = "Stephanodiscus dubius"
_Jpg = "Melosira praegranulata"
_Jast = "Stephanodiscus astraea"
_Jnor = "Coscinodiscus normannii"
CAPTIONS[_J78] = {
    1: {1: "Actinoptychus undulatus", 2: "Actinoptychus undulatus",
        3: "Actinoptychus undulatus", 4: "Actinocyclus ehrenbergii", 5: "Paralia sulcata",
        6: "Diploneis elliptica", 7: "Cocconeis scutellum", 8: "Cocconeis placentula",
        10: "Amphora sp.", 11: "Chaetoceros danicus", 12: "Rhizosolenia bezrukovii",
        13: "Rhizosolenia bezrukovii"},
    2: {**{k: _Jcar for k in range(1, 5)}, 5: "Thalassiosira aff. subsalina",
        6: "Thalassiosira aff. subsalina", 7: "Actinocyclus ehrenbergii",
        **{k: "Rhaphoneis maeotica" for k in range(8, 15)}, 15: "Stephanodiscus sp."},
    3: {**{k: "Actinocyclus ehrenbergii" for k in range(1, 5)},
        **{k: "Cyclotella praekutzingiana" for k in range(5, 12)}, 12: _Jcar, 13: _Jcar},
    4: {**{k: _Jcar for k in range(1, 5)}, 5: "Stephanodiscus niagarae",
        6: "Actinocyclus ehrenbergii",
        **{k: "Coscinodiscus stokesianus" for k in range(7, 10)},
        10: "Stephanodiscus prohantzschii", 11: "Stephanodiscus prohantzschii",
        12: "Cyclotella proshkinae"},
    5: {**{k: "Melosira papilio" for k in (1, 2, 11, 12, 13, 14)},
        **{k: _Jpg for k in range(3, 10)}, 10: "Melosira praeislandica",
        15: "Stephanodiscus speciosus", 16: "Stephanodiscus speciosus"},
    6: {**{k: "Stephanodiscus kanitzii" for k in range(1, 6)},
        **{k: "Stephanodiscus matrensis" for k in range(6, 9)},
        9: "Stephanodiscus marginatus", 10: "Coscinodiscus aff. gorbunovii",
        **{k: _Jpon for k in range(11, 14)}, 14: "Thalassiosira makarovae",
        15: "Melosira bellicosa", 16: "Melosira hibschii"},
    7: {k: _Jpon for k in range(1, 13)},
    8: {1: _Csv, 2: _Cse, 3: _Jdub, **{k: _Jpon for k in range(4, 13)}},
    9: {1: _Jdub, 2: _Jdub, 3: "Stephanodiscus marginatus", 4: "Thalassiosira sp.",
        **{k: "Melosira elegans" for k in range(5, 8)}, 8: _Jpg, 9: _Jpg,
        **{k: "Melosira praegranulata f. curvata" for k in range(10, 17)}},
    10: {**{k: _Cse for k in range(1, 5)}, **{k: _Csv for k in range(5, 16)}},
    11: {**{k: _Csv for k in (1, 2, *range(4, 12))}, 3: _Csr, 12: _Cse},
    12: {1: "Stephanodiscus speciosus", 2: "Melosira hibschii", 3: "Melosira hibschii",
         4: "Stephanodiscus matrensis", 5: "Thalassiosira? sp.",
         6: "Melosira hibschii (spore)", 7: "Melosira hibschii (spore)",
         8: _Jpg, 9: _Jpg, 11: _Jpg,
         **{k: "Melosira bellicosa" for k in (10, 12, 13, 14, 15)}},
    13: {**{k: _Jdub for k in range(1, 10)}, **{k: _Jcar for k in range(10, 13)}},
    14: {1: _Cse, 2: _Cse, **{k: _Csv for k in (3, 4, 7, 8)},
         5: "Cyclotella comta var. radiosa", 6: "Cyclotella comta var. radiosa",
         9: _Csr, 10: _Csr, 11: "Stephanodiscus niagarae",
         12: "Coscinodiscus aff. variabilis", 13: "Coscinodiscus aff. variabilis"},
    15: {1: _Jast, **{k: "Cyclotella corona" for k in range(2, 11)},
         11: "Stephanodiscus hantzschii",
         **{k: "Rhaphoneis linearis" for k in range(12, 15)}},
    16: {**{k: _Jnor for k in range(1, 11)}, 11: "Coscinodiscus sp.",
         12: "Coscinodiscus sp."},
    17: {**{k: "Stephanodiscus astraea var. intermedia" for k in range(1, 4)},
         **{k: _Jast for k in range(4, 11)}, 11: "Stephanodiscus gravitoides",
         12: "Stephanodiscus gravitoides"},
    18: {**{k: _Jnor for k in (1, 2, 3, 4, 5, 6, 10, 11, 12)}, 7: "Coscinodiscus sp.",
         8: "Coscinodiscus sp.", 9: "Thalassiosira subsalina"},
    19: {**{k: "Thalassiosira aff. oestrupii" for k in range(1, 6)},
         **{k: "Cyclotella caspia" for k in range(6, 10)}, 12: "Cyclotella kutzingiana",
         13: "Achnanthes lanceolata", 14: "Rhaphoneis sp.", 15: "Rhaphoneis sp."},
    20: {**{k: "Cyclotella kutzingiana" for k in range(1, 9)}, 9: "Cyclotella caspia",
         10: "Cyclotella caspia", 11: "Diploneis elliptica", 12: _Jast, 13: _Jast},
    21: {1: _Jast, 2: _Jast, 3: _Jast, 6: "Melosira moniliformis v. hispida?",
         7: "Stephanodiscus hantzschii", 8: "Stephanodiscus hantzschii",
         **{k: "Thalassiosira subsalina" for k in range(9, 13)}},
    22: {1: _Jast, 2: "Stephanodiscus astraea var. intermedia",
         **{k: "Thalassiosira aff. oestrupii" for k in range(3, 7)},
         7: "Asteromphalus robustus", 8: "Cyclotella caspia", 9: "Hyalodiscus scoticus",
         10: "Bacteriastrum hyalinum", 11: "Thalassionema nitzschioides",
         12: "Rhizosolenia calcar-avis", 13: "Rhizosolenia alata",
         14: "?Rhizosolenia sp.", 15: "Rhizosolenia setigera"},
    23: {1: "Chaetoceros peruvianus", 2: "Chaetoceros peruvianus",
         3: "Chaetoceros sp. (spore)", 4: "Cocconeis scutellum",
         5: "Rhopalodia gibberula", 6: "Paralia sulcata", 7: "Nitzschia sp."},
}
PARAMS.update({(_J78, pg): dict(grow=9, min_area=3000, min_side=40, margin="0.03,0.06,0.03,0.05")
               for pg in {v[1] for v in SOURCE[_J78].values()}})
ASSIGN.update({
    # Plate 1 — 9(Archaeomonas)·14(Hermesinum)은 뺐다. 4 는 상자가 둘로 갈렸다(손 상자)
    (_J78, 15): [1, 2, 3, 6, None, 5, None, 10, 7, None, None, 8, 11, 12, 13],
    (_J78, 17): [1, 2, 3, 5, 4, 6, 10, 11, 7, 8, 9, None, 12, 14, 15, 13],
    (_J78, 18): [1, 2, 3, 4, 6, None, 5, 9, 8, 7, 11, 10, 12, 13],
    (_J78, 20): [1, None, 3, None, 4, 6, 5, 10, 7, 11, 9, 8, 12],
    (_J78, 21): [1, 2, 3, 4, 5, 7, 8, 6, 10, 11, 12, 13, 9, 14, 15, 16],
    (_J78, 23): [1, 2, None, 4, 7, None, 9, 10, 11, 12, 14, 15, 16, 13],
    (_J78, 24): [1, 2, 3, 6, 4, 5, None, 7, 8, 9, 11, 12, 10],
    (_J78, 26): [1, 3, 2, 5, 4, 6, 7, 8, 9, 11, 10, 12],
    (_J78, 27): [1, 2, 3, 4, 8, 5, 6, 11, 12, 7, 10, 9, 14, 15, 16, 13],
    (_J78, 29): [1, 2, 3, None, 5, 6, 8, None, 10, 11, None, 13, 14, 15],
    (_J78, 30): [1, 2, 3, 4, 5, 6, 8, 7, 9, 10, 11, 12],
    (_J78, 32): [1, 2, 3, 5, 6, 4, 7, 8, 9, 10, 11, 14, 13, 15, 12],
    (_J78, 33): list(range(1, 13)),
    (_J78, 35): [1, 2, 3, 4, 6, 5, 7, 13, 8, 12, None, 9, 10, 11],
    (_J78, 36): [1, 2, 3, 4, 5, 6, 9, 7, 8, 10, 11, 12, 13, 14],
    (_J78, 38): [1, None, None, 3, None, None, None, None, None, 8, 9, 10, 11,
                 None, None, None, None, None],
    (_J78, 39): [1, 2, 3, 6, 4, 5, 7, 8, 9, 10, 11, 12],
    (_J78, 41): [1, 2, 3, 4, 5, 6, 8, 9, 7, 10, 11, 12],
    # Plate 19 — 10·11 은 Archaeomonas 라 뺐다
    (_J78, 42): [None, None, 3, 6, 8, None, None, None, None, None, 12, 14, 13, 15],
    (_J78, 44): [1, 2, 3, 4, 6, 5, None, 7, None, None, None, None, 10, None, 11, None, 12, 13],
    # Plate 21 — 4·5 는 Archaeomonas 라 뺐다
    (_J78, 45): [1, 3, 2, None, None, 6, 7, 8, 9, 11, 12, 10, None],
    (_J78, 47): [1, 2, 3, 6, 5, 4, 7, 9, 8, 11, 14, 15, 12, 13, 10],
    # Plate 23 — 8~10 은 규질편모조(Distephanus)라 뺐다
    (_J78, 48): [4, 1, 2, 5, 3, 7, 6, None, None, None],
})
# 한 상자에 둘 셋이 묶였거나 상자가 조각난 자리
MANUAL_BOXES.update({
    (_J78, 15): {4: (60, 495, 470, 888)},
    (_J78, 20): {2: (592, 123, 993, 532)},
    (_J78, 23): {3: (990, 115, 1392, 490), 8: (990, 490, 1392, 900),
                 5: (65, 872, 300, 1145), 6: (295, 872, 565, 1145)},
    (_J78, 29): {4: (118, 405, 484, 778), 7: (118, 778, 484, 1140),
                 9: (925, 776, 1308, 1135), 12: (925, 1135, 1308, 1532)},
    (_J78, 38): {2: (582, 75, 988, 500), 4: (110, 515, 536, 940), 7: (110, 940, 536, 1305),
                 5: (582, 515, 988, 942), 6: (1020, 518, 1445, 940),
                 12: (1068, 1408, 1455, 1825)},
    (_J78, 42): {1: (130, 60, 530, 445), 4: (130, 450, 530, 785), 7: (130, 785, 530, 1168),
                 2: (590, 65, 975, 405), 5: (590, 405, 975, 772),
                 9: (1058, 800, 1408, 1190)},
    (_J78, 44): {9: (1100, 725, 1420, 1042), 8: (608, 955, 997, 1322)},
})


# ─── 1973 Bukry & Foster (P38 · DSDP 16 ch.29 · 동태평양 파나마 분지) ───
# 스캔 권. 캡션은 짝수 쪽, 도판은 다음 홀수 쪽이다(Plate n = p.22+2n · p.23+2n).
# Plate 1~7 은 규질편모조라 뺐다 — 규조는 Plate 8~17 이다. 맨 위 두 상자는 쪽 머리말
# (`SILICOFLAGELLATE AND DIATOM STRATIGRAPHY`)이라 `None`. 철자는 인쇄대로 뒀다
# (`gigas diorma` · `vetutissimus`). 저자명과 개념 표시(`s. s.`·`s. l.`)는 뗐고,
# 꺾쇠의 꼴 설명(`[8-section]`)은 같은 속의 다른 꼴을 가르므로 괄호로 남겼다
_BF73 = "1973_bukry_foster_dsdp16_panama_basin"
SOURCE[_BF73] = {n: (22 + 2 * n, 23 + 2 * n) for n in range(8, 18)}
CAPTIONS[_BF73] = {
    8: {1: "Actinocyclus ehrenbergii", 2: "Actinocyclus ehrenbergii",
        3: "Actinocyclus ellipticus", 4: "Actinocyclus ingens", 5: "Actinocyclus sp.",
        6: "Arachnoidiscus ornatus",
        **{k: "Actinoptychus senarius" for k in (7, 8, 9)},
        10: "Actinoptychus sp. cf. A. vulgaris monicae",
        11: "Actinoptychus sp. (8-section)"},
    9: {1: "Actinoptychus sp.", 2: "Actinoptychus sp.",
        3: "Asterolampra marylandica", 4: "Asterolampra marylandica",
        5: "Asterolampra sp. (6-section)", 6: "Asterolampra sp. (7-section)"},
    10: {1: "Asterolampra sp. (8-section)",
         2: "Asteromphalus arachne", 3: "Asteromphalus arachne",
         4: "Asteromphalus brookei", 5: "Asteromphalus brookei",
         **{k: "Asteromphalus decorus" for k in (6, 7, 8, 9)}},
    11: {1: "Asteromphalus heptactis", 2: "Asteromphalus heptactis",
         3: "Asteromphalus imbricatus", 4: "Asteromphalus imbricatus",
         5: "Asteromphalus moronensis", 6: "Asteromphalus moronensis",
         7: "Asteromphalus sp. (?transitional to Asterolampra)"},
    12: {1: "Asteromphalus wyvillii", 2: "Coscinodiscus africanus",
         3: "Coscinodiscus asteromphalus",
         4: "Coscinodiscus curvatulus", 5: "Coscinodiscus curvatulus",
         **{k: "Coscinodiscus elongatus" for k in (6, 7, 8)}},
    # 5 는 한 사진에 두 종이다 — 원문이 "[at left]"·"[at right]" 로 갈라 적어 둘로 잘랐다
    13: {1: "Coscinodiscus gigas diorma",
         **{k: "Coscinodiscus lineatus" for k in (2, 3, 4)},
         "5a": "Coscinodiscus lineatus", "5b": "Coscinodiscus excentricus",
         6: "Coscinodiscus lewisianus", 7: "Coscinodiscus lewisianus",
         8: "Coscinodiscus marginatus", 9: "Coscinodiscus nodulifer",
         10: "Coscinodiscus paleaceus", 11: "Coscinodiscus plicatus"},
    14: {1: "Coscinodiscus vetutissimus", 2: "Coscinodiscus sp. (irregular margin)",
         3: "Craspedodiscus coscinodiscus",
         4: "Denticula hustedtii", 5: "Denticula hustedtii", 6: "Denticula lauta",
         7: "Ethmodiscus rex",
         **{k: "Fragilariopsis pliocena" for k in (8, 9, 10)},
         11: "Hemidiscus cuneiformis", 12: "Hemidiscus cuneiformis"},
    15: {1: "Liostephania sp.", 2: "Nitzschia marina", 3: "Pleurosigma sp.",
         4: "Pseudoeunotia doliolus", 5: "Rhizosolenia bergonii",
         **{k: "Chaetoceros sp." for k in (6, 7, 8)},
         **{k: "Roperia tesselata" for k in (9, 10, 11)}},
    16: {1: "Stictodiscus sp. cf. S. californicus", 2: "Stictodiscus sp. cf. S. californicus",
         **{k: "Stictodiscus trigonus" for k in (3, 4, 5, 6)},
         7: "Thalassionema nitzschioides", 8: "Thalassionema nitzschioides",
         9: "Thalassiothrix sp.",
         10: "Triceratium cinnamomeum", 11: "Triceratium cinnamomeum",
         12: "?Triceratium thumii"},
    17: {1: "Auliscus sp.", 2: "Bacteriastrum sp.", 3: "Biddulphia sp.",
         4: "Diploneis sp.", 5: "Grammatophora sp.", 6: "Navicula sp.",
         7: "Surirella sp.", 8: "Thalassiosira decipiens", 9: "Triceratium sp."},
}
ASSIGN.update({
    (_BF73, 39): [None, None, 1, 2, 3, 5, 4, 6, 8, 7, 9, 11, 10],
    (_BF73, 41): [None, None, 1, 2, 3, 4, 5, 6],
    (_BF73, 43): [None, None, 1, 2, 3, 5, 6, 4, 7, 8, 9],
    (_BF73, 45): [None, None, 1, 2, 3, 4, 5, 7, 6],
    (_BF73, 47): [None, None, 1, 2, 4, 3, 5, 6, 7, 8],
    (_BF73, 49): [None, None, 1, 2, 3, 4, None, 11, 6, 7, 8, 9, 10],
    (_BF73, 51): [None, None, 1, 2, 3, 4, 5, 6, 7, 11, 12, 8, 9, 10],
    (_BF73, 53): [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    (_BF73, 55): [None, None, 1, 2, 3, 5, 6, 4, 11, 10, 7, 8, 12, 9],
    (_BF73, 57): [None, None, 1, 2, 3, 6, 4, 9, 7, 5, 8],
})
# Plate 13 의 5 는 한 사진의 두 개체(왼쪽 C. lineatus · 오른쪽 C. excentricus)라 가운데서 가른다
MANUAL_BOXES.update({
    (_BF73, 49): {"5a": (809, 760, 1120, 1055), "5b": (1110, 760, 1448, 1055)},
})



# ─── 2001 Winter (P38 · ODP 172 ch.8 · 북대서양 버뮤다 라이즈 Hole 1063D) ───
# 디지털 권 data report. 캡션이 도판 위에 같이 있다(Plate P1~P14 = p.36~49).
# 2005 Winter 와 같은 회색 판이라 같은 문턱으로 판째 잡는다. 한 그림에 사진이 여럿
# 나란히 있는 것이 많아 꼬리(`a`·`b`)로 가른다 — 한 상자에 같이 잡힌 것은 그대로 뒀다.
# 철자는 인쇄대로 뒀다(`lasinosus` · `Delphinius suriella` · `Surriella` · `nitzschiodes`
# · `dolious` · `marinia` · `aguste-lineata` · `nitidis` · `cuniformis`). 약자만 폈다
# (P1 의 4 `A.` · P6 의 2·3 `B.` · P9 의 5 `R.`). `calcar avis` 는 붙임표를 넣었다 —
# 띄어 두면 종소명이 `calcar` 로 읽힌다
_W01 = "2001_winter_odp172_bermuda_rise"
SOURCE[_W01] = {n: (35 + n, 35 + n) for n in range(1, 15)}
CAPTIONS[_W01] = {
    1: {1: "Actinocyclus curvatulus",
        2: "Actinocyclus octonarius", 3: "Actinocyclus octonarius",
        4: "Actinocyclus octonarius var. tenella",
        5: "Actinoptychus splendens", 6: "Actinoptychus senarius"},
    2: {1: "Asteromphalus sp. A?",
        2: "Asterolampra grevillei", 3: "Asterolampra grevillei"},
    3: {1: "Asteromphalus sp. A", 2: "Asteromphalus sp. A",
        3: "Asteromphalus arachne",
        4: "Asteromphalus elegans", 5: "Asteromphalus elegans"},
    4: {1: "Asterolampra marylandica", 2: "Asterolampra marylandica",
        3: "Asteromphalus elegans", 4: "Asteromphalus heptactis",
        5: "Azpeitia africana", 6: "Azpeitia neocrenulata"},
    5: {1: "Azpeitia neocrenulata", 2: "Azpeitia nodulifer",
        3: "Coscinodiscus nitidis", 4: "Coscinodiscus radiatus",
        5: "Podosira stelliger", 6: "Podosira stelliger",
        7: "Hemidiscus cuniformis"},
    # 1 은 두 종이 한 사진에 있다(B. hyalinum and C. lasinosus) — 앞의 이름으로 둔다
    6: {1: "Bacteriastrum hyalinum",
        2: "Bacteriastrum hyalinum", 3: "Bacteriastrum hyalinum",
        4: "Chaetoceros diadema",
        5: "Chaetoceros lasinosus", 6: "Chaetoceros lasinosus",
        7: "Chaetoceros mitra"},
    7: {1: "Odontella aurita",
        **{k: "Ditylum brightwellii" for k in (2, 3, 4, 5)},
        6: "Ditylum sp.?",
        **{k: "Hemiaulus hauckii" for k in (7, 8, 9)},
        10: "Pseudosolenia calcar-avis", 11: "Pseudosolenia calcar-avis",
        12: "Rhizosolenia sp.", 13: "Rhizosolenia curvirostris"},
    8: {1: "Delphinius suriella", 2: "Rhaphoneis amphiceros",
        3: "Cocconeis disculoides", 4: "Cymatosira lorenziana",
        5: "Diploneis sp.", 6: "Surriella sp.",
        7: "Nitzschia panduriformis", 8: "Navicula lyroides",
        9: "Thalassionema nitzschiodes", 10: "Nitzschia sicula var.",
        11: "Fragilariopsis dolious", 12: "Nitzschia reinholdii",
        13: "Nitzschia marinia", 14: "Gen. sp. indet."},
    9: {1: "Odontella sp.", 2: "Paralia sulcata", 3: "Porosira denticulata",
        4: "Roperia tesselata (var 1)", 5: "Roperia tesselata (var 2)",
        6: "Actinocyclus ellipticus var. elongatus",
        7: "Actinocyclus ellipticus var. elongatus"},
    10: {**{k: "Thalassiosira aguste-lineata" for k in (1, 2, 3)},
         4: "Thalassiosira convexa", 5: "Thalassiosira convexa"},
    11: {**{k: "Thalassiosira eccentrica" for k in (1, 2, 3)},
         4: "Thalassiosira lineata", 5: "Thalassiosira lineata"},
    12: {1: "Thalassiosira leptopus", 2: "Thalassiosira leptopus",
         **{k: "Thalassiosira nordenskioeldii" for k in (3, 4, 5)},
         6: "Thalassiosira oestrupii"},
    13: {1: "Thalassiosira plicata", 2: "Thalassiosira plicata",
         3: "Thalassiosira pacifica", 4: "Thalassiosira sp."},
    14: {1: "Gen. sp. indet.", 2: "Gen. sp. indet.", 3: "Auliscus sculptus",
         4: "Gen. sp. indet.", 5: "Coscinodiscus reniformis", 6: "Triceratium sp."},
}
PARAMS.update({(_W01, pg): dict(thr=240, grow=3, min_area=20000, min_side=80)
               for pg in range(36, 50)})
ASSIGN.update({
    (_W01, 36): ["1a", "1b", 2, 4, 3, 6, 5],
    (_W01, 37): [1, 2, 3],
    (_W01, 38): [1, 5, 4, 2, 3],
    (_W01, 39): [1, 3, 2, "4a", "5a", "5b", "4b", 6],
    (_W01, 40): [1, "2a", "2b", 3, 4, 6, "7a", "7b", 5],
    (_W01, 41): [1, 3, 2, 5, "4a", "4b", 6, 7],
    # 3 은 가시 하나에 옆의 작은 띠면 셋까지가 한 그림이라 사람이 잰 상자로 바꿨다.
    # 11 의 상자에는 10 의 윗부분이 같이 들어온다 — 비스듬히 오린 사진이 겹쳐 못 피한다
    (_W01, 42): ["1a", "2a", None, 5, "1b", "2b", 4, 6, 9, "7a", "7b", 8,
                 "13a", 11, "13b", 10, "12a", "12b"],
    # 14 는 번호가 하나인데 사진이 둘이다 — 왼쪽 긴 것(14a)과 그 옆의 물결 꼴(14b)
    (_W01, 43): [1, 2, 4, "3a", "5a", 7, "14b", "5b", "6a", "14a", 13, 12, "6b", 11, 8, 10, 9],
    (_W01, 44): ["2a", "2b", "4a", "4b", "5a", "5b", 3, 6, 7, "1a", "1b"],
    (_W01, 45): ["1a", "1b", "3a", "2a", "2b", "3b", "4a", "4b", "5a", "5b", "5c"],
    (_W01, 46): [1, "2a", "2b", 3, "5a", "5b", 4],
    (_W01, 47): [1, 2, 3, "5a", "4a", 6, "4b", "5b"],
    (_W01, 48): [2, 1, "3a", "3b", "4a", "4b"],
    (_W01, 49): ["1a", "1b", "3a", 2, "4a", "3b", "4b", 6, 5],
})
# Plate P8 의 3 아래 판은 위 판과 붙어 따로 안 잡혔다
MANUAL_BOXES.update({
    (_W01, 42): {3: (747, 461, 1052, 758)},
    (_W01, 43): {"3b": (888, 712, 1077, 815)},
})

# P38 C 묶음. DSDP 24 ch.22 (Schrader 1974 · 열대 인도양 Site 238) — 274 처럼 캡션은
# 짝수 쪽(Plate 1 이 pdf p.38), 도판은 다음 홀수 쪽이다. Plate 13 은 처트 조각
# 단면(퇴적물 시야)이라 뺐다 — 낱개 그림이 아니다
_S74 = "1974_schrader_dsdp24_tropical_indian"
SOURCE[_S74] = {n: (36 + 2 * n, 37 + 2 * n) for n in range(1, 23) if n != 13}
CAPTIONS[_S74] = {
    1: {**{k: "Thalassiosira nativa sensu Burckle" for k in (1, 2, 12, 17, 18)},
        **{k: "Thalassiosira oestrupii" for k in (*range(3, 12), 13, 14, 15, 16, 19, 20)},
        **{k: "Thalassiosira burckliana n. sp." for k in range(21, 27)}},
    2: {**{k: "Thalassiosira convexa" for k in (1, 2, 3, 4, 5, 10, 11, 12, 13)},
        6: "Thalassiosira praeconvexa", 7: "Thalassiosira praeconvexa",
        **{k: "Thalassiosira convexa var. aspinosa n. var." for k in (8, 9, "13a", *range(14, 22))}},
    3: {**{k: "Thalassiosira plicata n. sp." for k in (1, 2, 4, 5, 6, 7, 8, 9)},
        3: "Actinocyclus cf. curvatulus",
        **{k: "Thalassiosira antarctica" for k in (10, 11, 12, 13)}},
    4: {**{k: "Thalassiosira symbolophora n. sp." for k in range(1, 9)},
        9: "Thalassiosira sp. I", 10: "Thalassiosira sp. I",
        **{k: "Coscinodiscus cf. lineatus" for k in (11, 12, 13)},
        **{k: "Thalassiosira sp. II" for k in (14, 15, 16)},
        **{k: "Thalassiosira sp. III" for k in (17, 18, 19)}},
    5: {**{k: "Nitzschia marina" for k in (1, 2, 5)},
        **{k: "Nitzschia reinholdii" for k in (3, 4, 6, 7, 8, 9, 12, 13, 18, 19)},
        10: "Nitzschia miocenica", 11: "Nitzschia miocenica",
        14: "Nitzschia cf. marina", 15: "Nitzschia cf. marina",
        16: "Nitzschia indica n. sp.", 17: "Nitzschia indica n. sp."},
    6: {**{k: "Pseudoeunotia doliolus" for k in range(1, 8)},
        **{k: "Nitzschia fossilis" for k in (*range(8, 19), 21, 22)},
        19: "Nitzschia cf. fossilis", 20: "Nitzschia cf. fossilis",
        23: "Nitzschia sp. 1", 24: "Nitzschia sp. 1",
        25: "Nitzschia cylindrica-fossilis (?) transitional form",
        35: "Nitzschia cylindrica-fossilis (?) transitional form",
        **{k: "Nitzschia cylindrica" for k in (*range(26, 35), 36, 37, 38)}},
    7: {**{k: "Nitzschia marina-miocenica group (transitional forms)" for k in range(1, 8)},
        8: "Nitzschia cf. marina", 9: "Nitzschia cf. marina",
        10: "Nitzschia reinholdii", 11: "Nitzschia reinholdii",
        12: "Nitzschia sp. 2", 13: "Nitzschia sp. 2",
        **{k: "Nitzschia jouseae" for k in range(14, 24)},
        **{k: "Nitzschia praereinholdii" for k in (24, 25, 26)},
        27: "Nitzschia praereinholdii-fossilis group", 28: "Nitzschia praereinholdii-fossilis group",
        29: "Nitzschia praereinholdii-jouseae group", 30: "Nitzschia praereinholdii-jouseae group"},
    8: {1: "Asteromphalus heptactis", 2: "Asterolampra marylandica",
        3: "Asteromphalus flabellatus", 4: "Asteromphalus elegans",
        5: "Asterolampra grevillei", 6: "Asteromphalus robustus",
        7: "Asteromphalus hookerii (?)"},
    9: {1: "Rhizosolenia praebergonii", 2: "Rhizosolenia praebergonii",
        3: "Rhizosolenia praebergonii", 4: "Rhizosolenia bergonii",
        5: "Rhizosolenia hebetata f. hiemalis", 6: "Rhizosolenia firma",
        7: "Asterolampra acutiloba", 8: "Asterolampra acutiloba",
        9: "Asteromphalus heptactis", 10: "Asterolampra affinis",
        11: "Asteromphalus arachne",
        12: "Asteromphalus sp. 1", 13: "Asteromphalus sp. 1"},
    10: {**{k: "Thalassiosira sp. 7 (Thalassiosira lineata)" for k in (1, 2, 3, 4)},
         **{k: "Coscinodiscus lineatus var. ellipticus" for k in (5, 6, 7, 8)},
         9: "Thalassiosira sp.",
         10: "Thalassiosira sp. 6", 11: "Thalassiosira sp. 6"},
    11: {1: "Actinocyclus curvatulus", 2: "Actinocyclus curvatulus",
         3: "Coscinodiscus cf. lineatus", 4: "Coscinodiscus cf. lineatus",
         **{k: "Coscinodiscus excentricus" for k in (5, 9, 10, 11)},
         6: "Coscinodiscus lineatus",
         7: "Thalassiosira excentrica", 8: "Thalassiosira excentrica"},
    12: {**{k: "Coscinodiscus tabularis var. egregius" for k in range(1, 10)},
         **{k: "Asteromphalus peterssonii n. comb." for k in (10, 11, 12, 13)},
         14: "Asteromphalus sp. 1", 15: "Asteromphalus sp. 1",
         **{k: "Asteromphalus spp. (various species)" for k in (16, 17, 18, 19)},
         20: "Thalassionema nitzschioides", 21: "Thalassionema nitzschioides",
         22: "Asterolampra sp.", 23: "Asterolampra sp.",
         24: "Asteromphalus sp."},
    14: {**{k: "Coscinodiscus excentricus" for k in (1, 2, 8)},
         3: "Roperia praetesselata n. sp.", 4: "Roperia praetesselata n. sp.",
         5: "Thalassiosira oestrupii",
         6: "Thalassiosira cf. excentrica", 7: "Thalassiosira cf. excentrica",
         9: "Thalassiosira excentrica", 10: "Thalassiosira excentrica"},
    15: {**{k: "Nitzschia interrupta" for k in (*range(1, 8), 10, 11)},
         8: "Nitzschia cf. interrupta", 9: "Nitzschia cf. interrupta",
         12: "Nitzschia sp. 4", 13: "Nitzschia sp. 4",
         14: "Nitzschia porteri", 15: "Nitzschia sp. 13",
         **{k: "Nitzschia sp. 8" for k in range(16, 21)},
         **{k: "Coscinodiscus plicatus" for k in (21, 22, 25, 26)},
         23: "Coscinodiscus plicatus group 1", 24: "Coscinodiscus plicatus group 1",
         27: "Coscinodiscus plicatus group 2", 28: "Coscinodiscus plicatus group 2",
         **{k: "Coscinodiscus plicatus group 3" for k in (29, 30, 31, 32)}},
    16: {**{k: "Coscinodiscus plicatus group 4" for k in (1, 2, 3, 4)},
         5: "Coscinodiscus plicatus group 5", 6: "Coscinodiscus plicatus group 5",
         7: "Coscinodiscus plicatus group 6", 8: "Coscinodiscus plicatus group 6",
         **{k: "Coscinodiscus plicatus" for k in range(9, 16)}},
    17: {1: "Actinocyclus ellipticus var. elongatus",
         2: "Actinocyclus ellipticus f. lanceolata",
         3: "Actinocyclus ellipticus var. elongatus",
         **{k: "Actinocyclus ellipticus" for k in (4, 5, 16)},
         **{k: "Actinocyclus ellipticus forma" for k in (6, 7, 8)},
         **{k: "Actinocyclus moronensis" for k in (9, 10, 11, 12)},
         13: "Actinocyclus ellipticus var. javanicus",
         14: "Actinocyclus ellipticus spec. 1", 15: "Actinocyclus ellipticus spec. 1"},
    18: {1: "Coscinodiscus africanus", 2: "Coscinodiscus africanus",
         **{k: "Coscinodiscus tabularis var. egregius" for k in (3, 4, 9)},
         **{k: "Coscinodiscus endoi" for k in (5, 6, 7)},
         8: "Coscinodiscus cf. gigas var. diorama",
         10: "Denticula hustedtii", 11: "Denticula hustedtii",
         12: "Cussia sp. 1"},
    19: {1: "Anaulus sp. 1",
         2: "Biddulphia moholensis", 3: "Biddulphia moholensis",
         4: "Thalassionema lineata", 5: "Thalassionema lineata",
         6: "Thalassionema nitzschioides",
         "6a": "Thalassiothrix longissima", 7: "Thalassiothrix longissima",
         **{k: "Thalassiothrix monospina n. sp." for k in (8, 9, 10)},
         "10a": "Coscinodiscus tabularis var. egregius",
         **{k: "Triceratium cinnamomeum var. minor" for k in (11, 12, 13)},
         **{k: "Cussia lancettula" for k in (14, 15, 16)},
         17: "Gen. et sp. indet.",
         18: "Actinocyclus ehrenbergii", 19: "Actinocyclus ehrenbergii",
         **{k: "Hemidiscus cuneiformis" for k in range(20, 26)}},
    20: {1: "Actinocyclus ehrenbergii var. tenella", 2: "Actinocyclus ehrenbergii",
         3: "Actinocyclus ehrenbergii var. tenella", 4: "Actinocyclus sp. 1",
         **{k: "Triceratium cinnamomeum var. minor" for k in (5, 6, 7)},
         8: "Triceratium cinnamomeum", 11: "Triceratium cinnamomeum",
         9: "Triceratium cinnamomeum f. quadrangulata",
         10: "Triceratium cinnamomeum forma",
         **{k: "Rouxia moholensis" for k in (12, 13, 14, 15)},
         16: "Rouxia californica"},
    21: {**{k: "Coscinodiscus plicatus" for k in (1, 2, 5, 6, 7)},
         3: "Coscinodiscus plicatus group 4", 4: "Coscinodiscus plicatus group 4",
         8: "Coscinodiscus yabei",
         **{k: "Roperia tesselata" for k in (9, 10, 11, 12, 15)},
         13: "Roperia praetesselata n. sp.", 14: "Roperia praetesselata n. sp.",
         16: "Actinocyclus ehrenbergii", 17: "Actinocyclus ehrenbergii",
         18: "Actinocyclus sp. 1"},
    22: {**{k: "Thalassiosira miocenica n. sp." for k in (1, 2, 3, 4, 5, 11, 12, 13)},
         6: "Nitzschia miocenica", 7: "Nitzschia miocenica",
         **{k: "Nitzschia porteri" for k in (8, 9, 10)},
         14: "Pleurosigma sp.",
         15: "Coscinodiscus nodulifer", 16: "Coscinodiscus nodulifer",
         17: "Asteromphalus arachne", 18: "Trinacria regina",
         19: "Trinacria excavata", 20: "Stephanopyxis turris"},
}
ASSIGN.update({(_S74, 37 + 2 * pl): a for pl, a in {
    1: [None, None, 1, 2, 3, 4, 8, 6, 7, 5, 9, 10, 11, 12, 13, 14, 17, 18, 15, 16,
        None, 19, 20, 21, 22, 23, 24, 25, 26],
    # 14 와 17 이 한 상자로 잡혔다(아래 손 상자). 도판에 11 번 표시가 없다
    2: [None, None, 1, 2, 3, 8, 4, 5, 6, 7, 9, 10, 12, 13, 19, "13a", None, 15, 20,
        None, 18, 16, 21],
    3: [None, 1, 2, 3, None, 5, 4, 6, 7, 8, 9, 10, 11, 12, 13],
    4: [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 17, 11, 12, 13, 18, 14, 15, 16, 19],
    5: [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 18, 19, 16, 17, None, 12, 13, 10, 11],
    # 10·11, 12·26, 14·15, 16~18, 29·30 이 붙어 잡혔다 — 손 상자
    6: [None, None, 1, 2, 3, 4, 5, 6, 7, 8, 9, None, 19, None, None, 13, None, None,
        21, 22, 20, 23, 24, 25, 31, 32, 33, 28, None, 27, 34, 35, 36, 37, 38],
    7: [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 19, 20, 21, 14, 15, 16, 17, 18, 12, 13,
        29, 30, 27, 28, 25, 26, 24, 22, 23],
    8: [None, None, None, 1, 2, 3, 4, 6, 5, 7],
    9: [None, None, 1, 2, 3, 4, 5, 6, 9, 7, 8, None, 10, 11, 12, 13],
    10: [None, 1, 2, 3, 4, 5, 6, 9, 10, None, 7, 8, 11],
    11: [None, None, 1, 2, 3, 5, 4, 6, 7, 8, 9, 10, 11],
    12: [None, None, 1, 2, 3, 4, 5, 7, 8, 9, 6, 10, 16, 11, 12, 13, 14, 15, 20, 21, 19,
         18, 17, 24, 22, 23, None],
    14: [None, 1, 2, 3, 4, 7, 5, 6, None, 8, 9, 10],
    15: [None, *range(1, 16), 16, 17, 18, 19, 20, 23, 21, 22, None, 26, 25, 24,
         27, 28, 29, 30, 31, 32],
    16: [None, None, 1, 2, 5, 6, None, 3, 4, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    17: [None, None, None, 1, 2, 3, 4, 5, 6, 7, 11, 12, None, 10, 8, 9, 14, 15, 16, 13],
    18: [None, None, 1, 2, 3, 4, 5, 6, 7, 12, 9, 8, 10, 11],
    # 2·3·10a 가 한 상자로 잡혔다 — 손 상자
    19: [None, 1, None, 4, 5, 6, "6a", 7, 9, 10, 8, 16, 14, 15, 17, 12, 13, 11, 18, 19,
         20, 21, 22, 23, 24, 25],
    20: [None, 1, 2, 3, 4, 5, 6, 7, 10, 8, 9, 11, None, 12, 13, 15, 16, 14],
    21: [None, 1, 2, 3, 4, 9, 5, 6, 7, 8, 13, 12, 10, 11, 14, 15, None, 18, 16, 17],
    22: [None, 1, 2, 3, 4, 5, 6, 7, 11, 12, 8, 9, 13, 10, 14, 15, 17, 16, 18, 19,
         None, 20],
}.items()})
MANUAL_BOXES.update({
    (_S74, 41): {14: (432, 1390, 705, 1662), 17: (485, 1662, 797, 2025)},
    (_S74, 49): {10: (1187, 189, 1295, 1168), 11: (1295, 189, 1418, 1168),
                 12: (125, 889, 217, 1608), 26: (125, 1610, 239, 1949),
                 14: (301, 888, 398, 1516), 15: (398, 888, 497, 1516),
                 16: (499, 893, 592, 1496), 17: (592, 893, 687, 1496),
                 18: (687, 893, 784, 1496),
                 29: (442, 1590, 530, 1937), 30: (530, 1590, 619, 1937)},
    (_S74, 75): {2: (289, 222, 390, 720), 3: (385, 222, 522, 680),
                 "10a": (289, 740, 520, 1002)},
})
UNCROPPED[(_S74, 41, 11)] = "도판에 11 번 표시가 없다 — 캡션은 10-13 을 묶어 적었지만 그림은 10·12·13 셋이다"

# P38 C 묶음. DSDP 44 ch.37 (Bukry 1978 · 북대서양 블레이크 노즈 Site 389~391) — 코콜리스·
# 규질편모조·해면 골편이 중심인 장이고 규조 그림은 Plate 9·15~19 에만 있다. 캡션은
# 짝수 쪽, 도판은 다음 홀수 쪽. 규질편모조(9 의 1·2, 17 의 11·12, 19 의 16)·
# 코콜리스(9 의 10~12)·해면 골편(17 의 8)·여러 개체를 한꺼번에 담은 시야(16 의 11)는
# 캡션에서 뺐다
_B78 = "1978_bukry_dsdp44_blake_nose"
SOURCE[_B78] = {9: (36, 37), 15: (48, 49), 16: (50, 51), 17: (52, 53),
                18: (54, 55), 19: (56, 57)}
CAPTIONS[_B78] = {
    9: {3: "Rocella gelida", 4: "Coscinodiscus sp.", 5: "Coscinodiscus sp.",
        6: "Actinocyclus sp. aff. A. lanceolatus", 7: "Euodia semicircularis",
        8: "Triceratium? sp.", 9: "Triceratium? sp."},
    15: {1: "Actinoptychus sp.", 2: "Arachnoidiscus sp.", 3: "Aulacodiscus sp.",
         4: "Brightwellia sp.",
         **{k: "Coscinodiscus oblongus" for k in (5, 6, 7)},
         8: "Coscinodiscus sp.", 9: "Hemiaulus spp.", 10: "Hemiaulus spp.",
         **{k: "Melosira spp." for k in (11, 12, 13)},
         14: "Pyxilla sp.", 15: "Rhaphoneis sp."},
    16: {1: "Rhaphoneis sp.", 2: "Rhaphoneis sp.",
         3: "Stephanopyxis sp.", 4: "Stephanopyxis sp.",
         5: "Stictodiscus? sp.",
         **{k: "Triceratium spp." for k in (6, 7, 8, 9)},
         10: "Trinacria sp.", 12: "Gen. et sp. indet. A"},
    17: {1: "Gen. et sp. indet. A", 2: "Gen. et sp. indet. A",
         3: "Gen. et sp. indet. B",
         4: "Gen. et sp. indet. C", 5: "Gen. et sp. indet. C",
         6: "Gen. et sp. indet. D",
         7: "Gen. et sp. indet. E", 9: "Gen. et sp. indet. E",
         10: "Gen. et sp. indet. F"},
    18: {1: "Actinocyclus ingens", "2a": "Actinocyclus ingens",
         "2b": "Actinoptychus senarius",
         3: "Annellus californicus", 4: "Coscinodiscus lewisianus",
         5: "Coscinodiscus asteromphalus",
         **{k: "Craspedodiscus coscinodiscus" for k in (6, 7, 8)},
         9: "Dimerogramma fossile", 10: "Entogonia jeremiana"},
    19: {1: "Entogonia jeremiana",
         **{k: "Rhaphoneis sp. A" for k in (2, 3, 4, 5, 6)},
         7: "Rhaphoneis gemmifera", 8: "Sceptroneis sp.",
         9: "Stephanogonia sp.", 10: "Stephanopyxis sp.",
         11: "Thalassionema sp.", 12: "Triceratium cinnamomeum",
         13: "Gen. et sp. indet. G", 14: "Gen. et sp. indet. G",
         15: "Macrora stella"},
}
# 사진 타일이 가는 흰 줄을 사이에 두고 맞붙어 있다 — 기본값(grow 9)은 쪽 전체를 한
# 상자로 잡는다. 팽창을 끄고 문턱을 올리면 타일마다 떨어진다
PARAMS.update({(_B78, pg): dict(grow=1, thr=235, min_area=20000)
               for pg in (37, 49, 51, 53, 55, 57)})
ASSIGN.update({
    (_B78, 37): [5, None, None, 3, 4, 6, 7, 8, 9, None, None, None],
    (_B78, 49): list(range(1, 16)),
    (_B78, 51): [1, 2, 3, 4, 5, 6, 7, 9, 8, 10, None, 12],
    (_B78, 53): [1, 2, 3, 4, None, 5, 6, 7, 9, 10, None, None],
    # 2 는 한 타일에 두 개체 — 위가 A. ingens, 아래가 Actinoptychus senarius(손 상자)
    (_B78, 55): [None, 3, 4, 1, 7, 5, 6, 8, 10, 9],
    (_B78, 57): [1, 2, 3, 4, 5, 6, 11, 7, 9, 10, 12, 8, 13, 14, 15, None],
})
MANUAL_BOXES.update({
    (_B78, 55): {"2a": (440, 248, 792, 500), "2b": (440, 480, 792, 799)},
})

# 1984 Baldauf (DSDP 81 ch.7, Rockall) — 텍스트 레이어가 있는 스캔. 캡션이 도판 아래에
# 같이 있다(pdf p.28~40). 저자명은 빼고 옮겼다. `forma` 는 `f.` 로 줄였다.
# 원문 오식은 찍힌 그대로 두되, **같은 논문이 다른 자리에서 바로 쓴 속명**은 맞췄다(283 선례) —
# `Rhixosolenia`→`Rhizosolenia`(Plate 2) · `Coscinidiscus yabei`→`Coscinodiscus yabei`(Plate 2 ·
# Plate 8 과 한 항목) · `Tricetatium`→`Triceratium`(Plate 11 · 렌더에서 r 이 뭉개졌다).
# `hebatata`·`odontells`·`tatragona`·`renticulata`·`nitzschoides`·`tesselata` 는 인쇄 그대로다.
# OCR 깨짐은 렌더해 읽었다 — `Actinóptychus`→`Actinoptychus` · `grunowü`→`grunowii` ·
# 붙여 쓴 `Rhizosoleniapraebarboi`·`Denticulopsispunctata`·`Coscinodiscuspraenitidus` 를 갈랐다
# Plate 4 의 1~4 `Nitzschia marina-Nitzschia reinholdii`(이행형)는 종 하나로 읽히지 않게 속 수준으로 적었다
_B84 = "1984_baldauf_dsdp81_rockall"
SOURCE[_B84] = {n: (n + 27, n + 27) for n in range(1, 14)}
CAPTIONS[_B84] = {
    1: {1: "Asteromphalus hookeri", 2: "Asterolampra marylandica", 3: "Asteromphalus elegans",
        4: "Asteromphalus hookeri", 5: "Bacteriastrum hyalinum",
        6: "Hemidiscus cuneiformis", 7: "Hemidiscus cuneiformis",
        8: "Thalassiosira leptopus", 9: "Actinocyclus curvatulus",
        10: "Rhizosolenia curvirostris", 11: "Rhizosolenia praebarboi", 12: "Rhizosolenia barboi"},
    2: {**{k: "Rhizosolenia hebatata f. hiemalis" for k in (1, 2, 4)},
        3: "Rhizosolenia praebergonii", 5: "Rhizosolenia bergonii", 6: "Rhizosolenia curvirostris",
        7: "Actinocyclus divisus", 8: "Actinocyclus curvatulus", 9: "Coscinodiscus yabei",
        10: "Thalassiosira sp. 1", 11: "Thalassiosira oestrupii", 12: "Thalassiosira oestrupii",
        13: "Thalassiosira sp. 2"},
    3: {**{k: "Denticulopsis punctata var. hustedtii" for k in (1, 15)},
        **{k: "Denticulopsis hyalina" for k in (2, 6, 7, 8)},
        **{k: "Denticulopsis hustedtii" for k in (3, 4, 5)},
        9: "Denticulopsis nicobarica", 10: "Actinoptychus undulatus", 11: "Coscinodiscus tabularis",
        **{k: "Denticulopsis seminae" for k in (12, 13, 14)},
        16: "Coscinodiscus nodulifer",
        17: "Coscinodiscus nodulifer var. cyclopus", 18: "Coscinodiscus nodulifer var. cyclopus"},
    4: {**{k: "Nitzschia sp. (marina-reinholdii)" for k in (1, 2, 3, 4)},
        **{k: "Nitzschia reinholdii" for k in (5, 6, 7)},
        **{k: "Nitzschia fossilis" for k in (8, 10, 11, 14, 15)},
        16: "Nitzschia cf. fossilis", 17: "Nitzschia cf. fossilis",
        9: "Opephora sp. 1", 12: "Nitzschia sp. 1",
        13: "Nitzschia cf. cylindrica", 18: "Nitzschia cf. cylindrica"},
    5: {1: "Nitzschia marina", 2: "Nitzschia marina", 3: "Nitzschia cf. marina",
        4: "Nitzschia reinholdi",
        **{k: "Pseudoeunotia doliolus" for k in (5, 6, 7)},
        8: "Nitzschia panduriformis", 9: "Macrora stella", 10: "Thalassiosira convexa",
        11: "Thalassiosira cf. jacksonii", 12: "Triceratium cinnamomeum"},
    6: {1: "Synedra jouseana", 2: "Thalassionema nitzschoides", 3: "Thalassionema nitzschoides",
        4: "Actinocyclus ellipticus", 7: "Actinocyclus ellipticus",
        5: "Roperia tesselata", 8: "Roperia tesselata", 6: "Melosira sulcata",
        9: "Navicula sp. 1", 10: "Stephanopyxis turris", 11: "Thalassionema sp. 1",
        12: "Nitzschia sp. 2", 13: "Nitzschia jouseae", 14: "Nitzschia jouseae",
        15: "Nitzschia miocenica", 16: "Nitzschia aff. miocenica"},
    7: {**{k: "Actinocyclus ingens" for k in (1, 2, 5, 7)},
        3: "Actinocyclus ehrenbergii",
        4: "Thalassiosira convexa", 8: "Thalassiosira convexa",
        6: "Thalassiosira convexa var. aspinosa", 9: "Thalassiosira convexa var. aspinosa"},
    8: {**{k: "Coscinodiscus marginatus" for k in (1, 2, 3)},
        4: "Coscinodiscus sp. 1", 5: "Coscinodiscus yabei", 6: "Coscinodiscus nodulifer",
        7: "Coscinodiscus lewisianus", 8: "Coscinodiscus cf. lewisianus?"},
    9: {1: "Thalassiosira eccentrica", 4: "Thalassiosira eccentrica", 2: "Thalassiosira sp. 3",
        3: "Actinocyclus divisus", 5: "Thalassiosira leptopus",
        6: "Craspedodiscus coscinodiscus", 7: "Rocella gelida", 8: "Rocella gelida"},
    10: {1: "Stephanopyxis sp. 1", 2: "Stephanopyxis grunowii",
         3: "Stephanopyxis turris var. cylindrus", 13: "Stephanopyxis turris var. cylindrus",
         4: "Coscinodiscus praenitidus", 5: "Melosira cf. architecturalis", 6: "Podosira bella",
         7: "Trinacria sp. 1", 8: "Stictodiscus angulatus", 9: "Pyxilla renticulata",
         10: "Sceptroneis gemmata", 11: "Pterotheca aculeifera", 12: "Pterotheca aculeifera"},
    11: {1: "Genus and sp. indet.", 2: "Triceratium sp. 1", 3: "Goniothecium odontells",
         4: "Trinacria excavata var. tatragona", 5: "Stephanopyxis sp. 2",
         6: "Genus and species indet.", 7: "Triceratium sp. 2",
         8: "Genus and species indet.", 9: "Genus and species indet.",
         10: "Trinacria simulacrum"},
    12: {1: "Genus and species indet.", 2: "Stephanopyxis cf. raeana", 3: "Stephanopyxis sp. 3",
         4: "Genus and species indet.", 5: "Hemiaulus polycystinorum", 11: "Hemiaulus polycystinorum",
         6: "Genus and species indet.", 7: "Trinacria sp. 1",
         8: "Pterotheca danica", 9: "Pterotheca danica", 10: "Hemiaulus sp. 2"},
    13: {1: "Triceratium cf. imperator", 2: "Triceratium sp. 3", 3: "Triceratium cf. pulchrum",
         4: "Hemiaulus sp. 1", 5: "Genus and species indet.", 6: "Brightwellia cf. coronata",
         7: "Genus and species indet.", 8: "Genus and species indet.",
         9: "Triceratium polycystinorum", 10: "Triceratium sp. 3", 11: "Trinacria simulacrum"},
}
PARAMS.update({(_B84, pg): dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
               for pg, b in ((28, 0.225), (29, 0.237), (30, 0.24), (31, 0.23), (32, 0.238),
                             (33, 0.238), (34, 0.226), (35, 0.221), (36, 0.149), (37, 0.233),
                             (38, 0.204), (39, 0.226), (40, 0.207))})
ASSIGN.update({
    (_B84, 28): [1, 2, 3, 4, 6, 7, 10, 12, 5, 11, 8, 9],
    (_B84, 29): [1, 2, 3, 4, None, None, None, None, 7, 8, None, 9, 10, 11, 12, 13],
    (_B84, 30): [1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 12, 13, 11, 10, 17, 16, 18],
    (_B84, 31): [1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 17, 15, 18, 14, 10, 11, 12, 13],
    (_B84, 32): [1, 5, 2, 3, 4, None, 8, None, None, None, None, None, None, 12, None, 11,
                 None, None, None, None, None],
    (_B84, 33): [1, 4, 5, 2, 3, 7, 8, 6, 11, 12, 16, 13, 14, 15, 10, 9],
    (_B84, 34): [1, 2, 3, 5, 4, None, 7, None, 8, 9],
    (_B84, 35): [1, 2, 3, 4, 5, 6, 8, 7],
    (_B84, 36): [1, 2, 3, 5, None, 6, 8, 7],
    (_B84, 37): [1, 2, 4, 3, 5, 6, 9, None, 8, 10, None, None, None, 11, 12, 13],
    (_B84, 38): [1, None, None, 6, 4, 5, 3, 10, 7, 8, None, 9],
    (_B84, 39): [1, 2, None, None, 5, 3, 8, 9, 6, 7, 10, 11],
    (_B84, 40): [1, 2, 3, None, 6, 4, 8, 5, 7, 11, 9, 10],
})
# 상자가 그림을 자르거나 쪼갠 자리 — 잰 사각형으로 덧붙인다.
# Plate 11 의 2 와 Plate 12 의 4 는 **번호 하나 아래 사진 둘**(초점을 달리한 두 장)이라 한 상자로 묶었다
MANUAL_BOXES.update({
    # Plate 2 — 5 는 아래가 옅어 잘렸고, 6(휜 가시)은 상자 둘로 갈렸다
    (_B84, 29): {5: (935, 170, 1170, 885), 6: (1205, 175, 1435, 945)},
    # Plate 5 — 6·7 은 옅어 조각 상자가 났고, 9 는 셋으로, 10 은 겹친 두 장이 일곱으로 갈렸다
    (_B84, 32): {6: (995, 320, 1090, 900), 7: (1140, 350, 1270, 870), 9: (1270, 930, 1420, 1060),
                 10: (145, 1215, 550, 1490)},
    # Plate 7 — 6 은 위쪽이 옅어 반만 잡혔다
    (_B84, 34): {6: (1155, 705, 1425, 1140)},
    # Plate 9 — 4 는 옅은 테두리가 안 잡혀 가운데만 잡혔다
    (_B84, 36): {4: (170, 560, 595, 985)},
    # Plate 10 — 7(삼각형)이 귀퉁이 넷으로 갈렸다
    (_B84, 37): {7: (535, 790, 855, 1065)},
    # Plate 11 — 2 는 두 장(상자 2·3)
    (_B84, 38): {2: (845, 185, 1460, 592)},
    # Plate 12 — 4 는 두 장(상자 3·4)
    (_B84, 39): {4: (695, 550, 962, 873)},
})

# 1985 Barron (DSDP 85 ch.8, 적도 태평양) — 텍스트 레이어가 있는 스캔. 캡션이 도판 아래에
# 같이 있다(pdf p.36~44). 저자명과 꼴 표시("low and high focus"·"plicate form"·"Miocene form"·
# "elongated form")는 이름에 안 넣는다(281). `sensu Jousé (1977)` 은 `sensu Jousé` 로 줄였고,
# `Aulacodiscus sp. (figured by Jousé [1977] as Actinodiscus barbadensis)` 는 `Aulacodiscus sp.` 만 둔다.
# OCR 깨짐은 렌더해 읽었다 — `van`→`var.` · `s. stn`→`s. str.` · `schradeh`→`schraderi` ·
# `Rossiβlla`→`Rossiella` · `Barren`→`Barron` · 붙여 쓴 `Cestodiscuspeplum`·`Rossiellapaleacea`·
# `Nitzschiapraereinholdii`·`Denticulopsispraedimorpha` 를 갈랐다. `cyclindrica`·`temperi` 는 인쇄 그대로다.
# Plate 9 의 1 은 원문이 `n. sp.` 로 적었는데 같은 분류군을 Plate 4 의 9 가 `n. var.` 로 적었다 —
# 같은 논문의 표기로 맞춰 한 항목이 되게 했다
_B85 = "1985_barron_dsdp85_equatorial_pacific"
SOURCE[_B85] = {n: (n + 35, n + 35) for n in range(1, 10)}
CAPTIONS[_B85] = {
    1: {1: "Cestodiscus robustus", 2: "Actinocyclus radionovae", 3: "Cestodiscus mukhinae",
        4: "Cestodiscus pulchellus var. maculatus", 5: "Cestodiscus pulchellus sensu Jousé",
        6: "Aulacodiscus sp.", 7: "Cestodiscus pulchellus", 8: "Coscinodiscus excavatus"},
    2: {1: "Coscinodiscus blysmos", 2: "Craspedodiscus elegans",
        3: "Craspedodiscus coscinodiscus s. ampl.", 4: "Craspedodiscus rydei",
        5: "Annellus californicus", 6: "Rocella vigilans",
        7: "Craspedodiscus coscinodiscus s. str.", 8: "Rocella gelida", 9: "Rocella gelida",
        10: "Rocella gelida var. schraderi"},
    3: {1: "Coscinodiscus nodulifer", 2: "Coscinodiscus nodulifer var. cyclopus",
        3: "Coscinodiscus nodulifer var. cyclopus s. str.", 4: "Coscinodiscus tabularis",
        5: "Coscinodiscus oligocenicus", 6: "Coscinodiscus vetustissimus var. javanica",
        7: "Coscinodiscus radiatus", 8: "Coscinodiscus tuberculatus",
        9: "Coscinodiscus salisburyanus"},
    4: {**{k: "Coscinodiscus loeblichii n. sp." for k in (1, 2, 3)},
        4: "Thalassiosira bukryi", 5: "Thalassiosira oestrupii", 6: "Thalassiosira burckliana",
        7: "Coscinodiscus yabei", 8: "Coscinodiscus temperi var. delicata",
        9: "Coscinodiscus yabei var. ellipticus n. var.", 10: "Coscinodiscus plicatus"},
    5: {1: "Thalassiosira eccentrica", 2: "Thalassiosira fraga", 3: "Thalassiosira praeconvexa",
        4: "Thalassiosira spumellaroides", 5: "Thalassiosira leptopus",
        6: "Thalassiosira miocenica", 7: "Raphidodiscus marylandicus",
        8: "Thalassiosira convexa var. aspinosa", 9: "Thalassiosira convexa var. convexa"},
    6: {**{k: "Thalassiosira tappanae n. sp." for k in (1, 2, 3, 4, 5, 7)},
        6: "Asterolampra acutiloba", 8: "Lisitzinia ornata", 9: "Actinocyclus ingens",
        10: "Triceratium pileus", 11: "Melosira architecturalis"},
    7: {1: "Coscinodiscus rhombicus",
        2: "Coscinodiscus lewisianus var. rhomboides n. var.",
        3: "Coscinodiscus lewisianus var. rhomboides n. var.",
        4: "Actinocyclus ellipticus f. lanceolata", 5: "Actinocyclus moronensis",
        6: "Coscinodiscus lewisianus var. similis",
        7: "Cestodiscus peplum", 8: "Cestodiscus peplum",
        9: "Coscinodiscus lewisianus var. spiralis n. var.",
        10: "Coscinodiscus lewisianus var. spiralis n. var.",
        11: "Coscinodiscus lewisianus var. robustus",
        12: "Actinocyclus ellipticus var. javanica",
        13: "Actinocyclus sp. cf. A. ellipticus"},
    8: {1: "Rossiella praepaleacea", 2: "Rossiella paleacea",
        3: "Rossiella paleacea var. elongata n. comb.", 4: "Nitzschia porteri sensu Burckle",
        5: "Nitzschia cyclindrica s. ampl.", 6: "Nitzschia cyclindrica s. ampl.",
        7: "Nitzschia cyclindrica s. str.", 8: "Nitzschia fossilis", 9: "Nitzschia fossilis",
        10: "Thalassionema nitzschioides var. parva",
        11: "Nitzschia jouseae", 18: "Nitzschia jouseae", 12: "Bogorovia veniamini",
        13: "Thalassionema nitzschioides", 15: "Thalassionema nitzschioides",
        14: "Thalassionema robusta", 16: "Thalassiothrix longissima", 17: "Synedra jouseana",
        19: "Nitzschia miocenica", 20: "Nitzschia praereinholdii",
        21: "Nitzschia miocenica var. elongata", 22: "Nitzschia reinholdii"},
    9: {1: "Coscinodiscus yabei var. ellipticus n. var.",
        2: "Denticulopsis hustedtii", 3: "Denticulopsis hustedtii",
        4: "Denticulopsis sp. cf. D. kanayae",
        5: "Coscinodiscus lewisianus var. spiralis n. var.",
        6: "Coscinodiscus gigas var. diorama", 7: "Denticulopsis nicobarica",
        8: "Nitzschia maleinterpretaria",
        9: "Denticulopsis praedimorpha", 10: "Denticulopsis praedimorpha",
        11: "Denticulopsis punctata f. hustedtii", 12: "Hemidiscus cuneiformis"},
}
PARAMS.update({(_B85, pg): dict(grow=3, min_area=3000, min_side=40, margin=f"0.03,0.06,0.03,{b}")
               for pg, b in ((36, 0.23), (37, 0.24), (38, 0.243), (39, 0.247), (40, 0.236),
                             (41, 0.241), (42, 0.256), (43, 0.276), (44, 0.247))})
ASSIGN.update({
    (_B85, 36): [1, 2, None, 4, 3, 5, 6, 7, None, None],
    (_B85, 37): [1, 2, 3, 4, 7, 5, None, None, None, None, None, 8, 9, None, None],
    (_B85, 38): [1, 2, 3, None, 4, 5, None, None, None, 9, 7, None, None, None, None],
    (_B85, 39): [1, 2, 3, 6, 4, 5, 9, None, None, None, None, None, None, None, None, None, None],
    (_B85, 40): [1, 2, 4, 3, 5, 6, 9, 7, None, None, None, None, None, None, None],
    (_B85, 41): [1, 2, 3, 4, None, 6, 7, 8, 10, 11, 9],
    (_B85, 42): [1, 2, 3, 4, 5, 7, 8, 9, 6, 10, 12, 13, 11],
    (_B85, 43): [1, 2, 5, 6, 7, 8, 9, None, None, 18, None, None, None, 10, None, None, None,
                 20, 22, 14, 17, 12, 13, 19, None, None, None],
    (_B85, 44): [5, 1, 2, 3, 4, 9, 10, 11, 6, None, 8, 12],
})
# 옅은 그림은 상자가 안쪽 무늬만 잡아 조각났다(원반의 가운데만 짙다) — 잰 사각형으로 덧붙인다
MANUAL_BOXES.update({
    (_B85, 36): {8: (1045, 1180, 1425, 1545)},
    (_B85, 37): {6: (770, 860, 1045, 1130), 10: (985, 1135, 1395, 1530)},
    (_B85, 38): {6: (1075, 612, 1470, 1010), 8: (585, 1185, 905, 1515)},
    (_B85, 39): {7: (70, 1120, 425, 1500), 8: (495, 1130, 750, 1520), 10: (1160, 1240, 1410, 1500)},
    (_B85, 40): {8: (470, 1205, 1030, 1540)},
    (_B85, 41): {5: (600, 605, 870, 890)},
    # Plate 8 — 옅은 3·4·11·15·16·21 이 상자 여럿으로 갈리거나 반만 잡혔다
    (_B85, 43): {3: (400, 90, 485, 665), 4: (540, 95, 620, 370), 11: (810, 525, 915, 770),
                 15: (550, 515, 630, 1435), 16: (680, 660, 765, 1450), 21: (1222, 1040, 1302, 1450)},
    (_B85, 44): {7: (670, 695, 750, 1210)},
})

# 1980 Barron (DSDP 54 ch.17, 열대 동태평양) — 텍스트 레이어가 있는 스캔. 캡션은 짝수 쪽,
# 도판은 다음 홀수 쪽이다(pdf p.10~31 · 274 와 같은 꼴). 저자명과 꼴·찍은 방식 표시
# ("coarse form"·"fine form"·"elongate"·"heavily silicified form"·"multi-nodule form"·
# "without central nodule"·"focal change"·"reworked specimen"·"Valve center"·"Fragment")는
# 이름에 안 넣는다. 다만 원문이 같은 종을 갈라 놓은 `s. ampl.` 은 둔다.
# `Thalassiosira sp. 6 of Schrader, 1974` 는 `sensu Schrader` 로 · `(group)` 은 `group` 으로 적었다.
# Plate 7 의 14 `Chaetoceros spine`(가시 하나)은 각 껍질이 아니고 종도 없어 뺐다.
# Plate 10 의 6 은 원문이 `Fragment` 라 적은 *Ethmodiscus rex* 조각이라 뺐다(3 의 `Valve center` 는 둔다).
# `syliformis`(*styliformis*)·`oculusiridis`·`excentrica`·`ferelineata` 는 인쇄 그대로다
_B80b = "1980_barron_dsdp54_tropical_eastern_pacific"
CROP_TAG[_B80b] = "1980bep"   # `1980bar` 는 Barron 1980 DSDP 57(같은 해·같은 저자)이 쓴다
SOURCE[_B80b] = {n: (8 + 2 * n, 9 + 2 * n) for n in range(1, 12)}
CAPTIONS[_B80b] = {
    1: {1: "Actinocyclus curvatulus", 2: "Actinocyclus sp. aff. A. neogradensis",
        3: "Actinocyclus ellipticus", 6: "Actinocyclus ellipticus",
        4: "Actinocyclus sp. cf. A. curvatulus", 5: "Actinocyclus ehrenbergii",
        7: "Actinocyclus ellipticus f. lanceolata",
        **{k: "Hemidiscus cuneiformis" for k in (8, 9, 10)}},
    2: {1: "Asterolampra marylandica", 2: "Asteromphalus arachne", 3: "Asteromphalus hookeri",
        4: "Asteromphalus sp. cf. A. flabellatus", 6: "Asteromphalus sp. cf. A. flabellatus",
        **{k: "Asteromphalus imbricatus" for k in (5, 7, 8)},
        9: "Asteromphalus hiltonianus", 10: "Bacteriastrum hyalinum", 11: "Asteromphalus elegans"},
    3: {**{k: "Coscinodiscus tabularis var. egregius" for k in (1, 2, 3)},
        4: "Coscinodiscus crenulatus", 6: "Coscinodiscus crenulatus",
        5: "Coscinodiscus africanus",
        **{k: "Coscinodiscus curvatulus" for k in (7, 11, 12)},
        8: "Roperia tesselata", 10: "Roperia tesselata",
        9: "Coscinodiscus sp. cf. C. perforatus", 13: "Roperia tesselata var. ovata"},
    4: {**{k: "Coscinodiscus nodulifer" for k in (1, 2, 4, 5)},
        3: "Coscinodiscus nodulifer var. cyclopus",
        **{k: "Coscinodiscus nodulifer var. apiculata" for k in (6, 7, 8)}},
    5: {1: "Coscinodiscus sp. cf. C. oculusiridis",
        **{k: "Coscinodiscus radiatus" for k in (2, 5, 7)},
        3: "Thalassiosira pacifica", 4: "Thalassiosira pacifica",
        6: "Thalassiosira sp. 6 sensu Schrader",
        **{k: "Coscinodiscus plicatus group" for k in (8, 9, 10)}},
    6: {**{k: "Pseudoeunotia doliolus" for k in (1, 2, 3, 9)},
        **{k: "Nitzschia fossilis" for k in (4, 5, 6, 7)},
        8: "Nitzschia fossilis s. ampl.",
        10: "Nitzschia reinholdii", 11: "Nitzschia reinholdii",
        12: "Nitzschia sp. cf. N. reinholdii",
        13: "Nitzschia interrupta", 19: "Nitzschia interrupta", 14: "Nitzschia miocenica",
        15: "Thalassionema nitzschioides", 21: "Thalassionema nitzschioides",
        16: "Nitzschia marina", 17: "Thalassiothrix longissima",
        18: "Cussia sp. cf. C. lancettula", 20: "Nitzschia sp."},
    7: {1: "Rhizosolenia bergonii", 2: "Rhizosolenia bergonii",
        3: "Rhizosolenia praebergonii", 4: "Rhizosolenia praebergonii",
        **{k: "Rhizosolenia praebergonii var. robusta" for k in (5, 6, 7, 8)},
        **{k: "Rhizosolenia matuyamai" for k in (9, 10, 11, 12)},
        13: "Rhizosolenia syliformis"},
    8: {1: "Thalassiosira convexa", 2: "Thalassiosira sp. 1",
        3: "Thalassiosira convexa var. aspinosa", 4: "Thalassiosira miocenica",
        5: "Thalassiosira sp. 2",
        **{k: "Thalassiosira plicata" for k in (6, 9, 10)},
        **{k: "Thalassiosira symbolophora" for k in (7, 8, 11)}},
    9: {1: "Thalassiosira excentrica",
        **{k: "Thalassiosira oestrupii" for k in (2, 4, 5, 7)},
        3: "Thalassiosira sp. cf. T. excentrica", 6: "Thalassiosira leptopus",
        8: "Thalassiosira ferelineata", 11: "Thalassiosira ferelineata",
        9: "Thalassiosira sp. aff. T. symbolophora",
        10: "Thalassiosira leptopus var. elliptica n. comb.", 12: "Thalassiosira sp. 3"},
    10: {1: "Actinoptychus bipunctatus", 2: "Actinoptychus bipunctatus",
         3: "Ethmodiscus rex", 4: "Actinoptychus undulatus",
         5: "Triceratium cinnamomeum", 10: "Triceratium cinnamomeum",
         7: "Triceratium cinnamomeum var. minor", 8: "Triceratium cinnamomeum var. minor",
         9: "Navicula hennedyi", 11: "Biddulphia alternans", 12: "Biddulphia alternans"},
    11: {1: "Thalassiosira excentrica",
         **{k: "Coscinodiscus nodulifer" for k in (2, 3, 4)},
         5: "Coscinodiscus nodulifer var. apiculata", 6: "Coscinodiscus nodulifer var. apiculata"},
}
UNCROPPED.update({(_B80b, 23, 14): "Chaetoceros 가시 하나 — 각 껍질이 아니고 종이 없다",
                  (_B80b, 29, 6): "Ethmodiscus rex 의 조각(원문 \"Fragment\") — 조각은 안 넣는다"})
PARAMS.update({(_B80b, pg): dict(grow=9, min_area=3000, min_side=40, margin="0.03,0.05,0.03,0.05")
               for pg in range(11, 32, 2)})
ASSIGN.update({
    (_B80b, 11): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    (_B80b, 13): [1, 2, 3, 5, 4, 6, 7, 9, 8, 10, 11],
    (_B80b, 15): [1, 2, 5, 4, 3, 6, None, 7, 9, 12, 11],
    (_B80b, 17): [1, 2, 3, 5, 4, 6, 8, 7],
    (_B80b, 19): [None, None, None, None, None, 2, None, None, 5, 3, 4, 7, 6, 8, 9, 10],
    (_B80b, 21): [1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 10, 11, 12, 13, 16, 17, 19, 18, 20, 21],
    (_B80b, 23): [1, 3, 4, 6, 2, 5, 7, 8, 9, 11, 10, 12, None, 13],
    (_B80b, 25): [1, 2, 3, 5, 4, 6, 7, 8, None, None, 10, 11],
    (_B80b, 27): [1, 2, 3, 4, 5, 6, 7, 9, 8, 10, 11, None, None],
    (_B80b, 29): [1, 2, 3, None, 5, 4, None, 7, 9, 8, 10, 12, 11],
    (_B80b, 31): [1, 2, 3, 4, 5, 6, None, None, None],
})
# 초점을 바꿔 겹쳐 찍은 두 장(`focal change`)과 한 상자에 든 셋을 잰 사각형으로 자른다
MANUAL_BOXES.update({
    # Plate 3 — 8·10·13 이 세로로 붙어 한 상자가 됐다
    (_B80b, 15): {8: (1060, 758, 1400, 1100), 10: (1070, 1120, 1400, 1445), 13: (1060, 1465, 1435, 1815)},
    # Plate 5 — 1 은 겹친 두 장이 옅어 여덟 조각이 났다
    (_B80b, 19): {1: (115, 140, 870, 665)},
    # Plate 8 — 9 는 겹친 두 장
    (_B80b, 25): {9: (130, 1455, 625, 1770)},
    # Plate 9 — 12 는 겹친 두 장
    (_B80b, 27): {12: (915, 1455, 1435, 1810)},
})
# 1987 Baldauf (DSDP 94 ch.15, 북대서양 중·고위도) — 스캔 낱장, 캡션이 도판 아래 같은 쪽
# (p.29~34 = Plate 1~6). 저자명·시료·크기는 뺐다. 규질편모조 *Mesocena quadrangula*
# (Plate 3 의 1 · Plate 6 의 11)는 뺐다. 그림 번호에 붙은 `?`(Plate 5 의 `10?`·`13?`)는
# 그 개체의 동정이 의심스럽다는 뜻이라 이름 끝에 붙였다 — 파서가 `unreadable` 로 읽는다.
# `Trinacria sp. cf. T. excavata` 는 `Trinacria cf. excavata` 로, `Nitzschia sp. 2 of
# Baldauf (1985a)` 는 `Nitzschia sp. 2` 로 적었다. 철자는 인쇄대로(`Rizosolenia`·`Diogramma`)
_BA87 = "1987_baldauf_dsdp94_north_atlantic"
SOURCE[_BA87] = {n: (28 + n, 28 + n) for n in range(1, 7)}
CAPTIONS[_BA87] = {
    1: {1: "Coscinodiscus marginatus", 2: "Thalassiosira leptopus",
        3: "Coscinodiscus nodulifer", 7: "Coscinodiscus nodulifer",
        4: "Craspedodiscus coscinodiscus", 5: "Coscinodiscus rhombicus",
        6: "Coscinodiscus nodulifer var. cyclopus", 8: "Coscinodiscus cf. marginatus",
        9: "Coscinodiscus lewisianus"},
    2: {1: "Actinocyclus ingens", 2: "Actinocyclus curvatulus", 14: "Actinocyclus curvatulus",
        3: "Thalassiosira cf. oestrupii",
        4: "Thalassiosira oestrupii", 6: "Thalassiosira oestrupii",
        5: "Thalassiosira convexa", 7: "Thalassiosira eccentrica",
        **{k: "Thalassiosira fraga" for k in (8, 12, 13)},
        9: "Roperia tesselata", 10: "Thalassiosira sp. 1", 11: "Thalassiosira sp. 2"},
    3: {2: "Asteromphalus flabellatus", 3: "Asteromphalus sp.",
        4: "Asteromphalus robustus", 5: "Podosira glacialis",
        6: "Trinacria cf. excavata", 7: "Trinacria excavata",
        8: "Diploneis sp.", 9: "Grammatophora sp."},
    4: {1: "Thalassiosira plicata", 2: "Thalassiosira symbolophora",
        3: "Thalassiosira eccentrica", 4: "Macrora stella",
        5: "Actinocyclus sp.", 6: "Actinoptychus undulatus",
        7: "Hemidiscus cuneiformis", 8: "Hemidiscus cuneiformis",
        9: "Actinoptychus bipunctatus", 10: "Cestodiscus pulchellus"},
    5: {1: "Nitzschia marina", 4: "Nitzschia marina",
        **{k: "Nitzschia reinholdii" for k in (2, 3, 6)},
        **{k: "Nitzschia fossilis" for k in (5, 7, 8)}, 10: "Nitzschia fossilis?",
        9: "Pseudoeunotia doliolus",
        **{k: "Denticulopsis seminae group" for k in (11, 12, 14, 15, 16)},
        13: "Denticulopsis seminae group?",
        17: "Nitzschia interrupta", 18: "Nitzschia sp. 1", 19: "Nitzschia sp. 1",
        20: "Nitzschia sp. 2", 21: "Synedra jouseana", 22: "Diogramma sp."},
    6: {**{k: "Rhizosolenia bergonii" for k in (1, 2, 6, 9)},
        3: "Rhizosolenia hebetata", 4: "Rhizosolenia sp. 1", 8: "Rhizosolenia sp. 1",
        5: "Rhizosolenia sp. 2", 7: "Rizosolenia styliformis",
        10: "Bacteriastrum hyalinum", 12: "Denticulopsis hustedtii"},
}
# 캡션이 도판 아래 두 줄 남짓이라 아래 20% 를 걷어도 캡션 첫 줄이 상자로 남는다 — None 으로 둔다
PARAMS.update({(_BA87, pg): dict(margin="0.03,0.06,0.03,0.2") for pg in range(29, 35)})
ASSIGN.update({
    # 3·6 은 맞닿아 한 상자 — 손 상자
    (_BA87, 29): [1, 2, 5, None, 4, 8, 9, 7, None, None],
    # 1·5·8·12 는 세로로 이어져 한 상자 — 손 상자
    (_BA87, 30): [None, 4, 2, 3, 7, 6, 9, 11, 10, 14, 13, None],
    (_BA87, 31): [None, 2, 3, 4, 5, 9, 8, 7, 6, None, None, None, None],
    (_BA87, 32): [1, 2, 3, 5, 4, 6, 7, 8, 9, 10, None, None, None, None],
    # 17(가는 Nitzschia)·19 는 조각으로 갈라졌다 — 손 상자
    (_BA87, 33): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 22, 21, 12, 20, 11, None, None,
                  None, 18, None, 16, 14, 15, None, None],
    # 휜 Rhizosolenia 들이 엇갈려 놓여 사각형에 이웃이 비친다 — 그대로 둔다
    (_BA87, 34): [2, 4, 6, 8, 1, 9, 3, 5, 7, None, 10, None, 12, None],
})
MANUAL_BOXES.update({
    (_BA87, 29): {3: (81, 624, 529, 1095), 6: (81, 1095, 529, 1573)},
    (_BA87, 30): {1: (104, 141, 482, 505), 5: (104, 505, 482, 860),
                  8: (104, 860, 482, 1125), 12: (104, 1125, 482, 1545)},
    (_BA87, 33): {17: (594, 1085, 652, 1533), 19: (839, 1033, 952, 1491)},
})

# 1986 Ciesielski (DSDP 90 ch.15, 채텀 라이즈 Site 594) — 스캔 낱장, 캡션이 도판 아래 같은 쪽
# (p.18~23 = Plate 1~6). 저자명·배율·시료는 뺐다. 꼴 표시 `(flat form)`(Plate 1 의 10)은
# 1980 Barron 처럼 이름에 안 넣었다. OCR 이 깨진 `Acünocyclus`·`van schraderi` 는 렌더해
# 읽은 대로(`Actinocyclus`·`var. schraderi`) 적었다
_CI86 = "1986_ciesielski_dsdp90_chatham_rise"
SOURCE[_CI86] = {n: (17 + n, 17 + n) for n in range(1, 7)}
CAPTIONS[_CI86] = {
    1: {**{k: "Cosmiodiscus insignis" for k in range(1, 6)},
        6: "Coscinodiscus elliptopora", 7: "Stephanopyxis turris",
        8: "Actinocyclus ingens var. nodus", 9: "Actinocyclus ingens var. nodus",
        10: "Actinocyclus ingens"},
    2: {**{k: "Denticulopsis hustedtii" for k in range(1, 5)},
        **{k: "Denticulopsis dimorpha" for k in range(5, 9)},
        **{k: "Denticulopsis hyalina" for k in range(9, 15)},
        **{k: "Denticulopsis punctata f. hustedtii" for k in range(15, 20)},
        **{k: "Denticulopsis nicobarica" for k in range(20, 23)},
        **{k: "Denticulopsis punctata" for k in range(23, 26)},
        26: "Rocella gelida var. schraderi"},
    3: {**{k: "Nitzschia reinholdii" for k in range(1, 5)},
        5: "Nitzschia januaria",
        6: "Nitzschia interfrigidaria", 7: "Nitzschia interfrigidaria",
        **{k: "Nitzschia weaveri" for k in range(8, 13)},
        13: "Nitzschia angulata", 14: "Nitzschia aff. donahuensis",
        15: "Nitzschia praereinholdii", 16: "Nitzschia miocenica",
        17: "Thalassionema nitzschioides", 18: "Nitzschia denticuloides",
        **{k: "Rhaphoneis sp. 1" for k in (19, 20, 21)},
        22: "Rhizosolenia barboi"},
    4: {**{k: "Coscinodiscus kolbei" for k in range(1, 5)},
        5: "Cosmiodiscus insignis f. triangula", 6: "Cosmiodiscus insignis f. triangula",
        **{k: "Coscinodiscus yabei" for k in range(7, 11)}},
    5: {**{k: "Coscinodiscus lewisianus" for k in (1, 2, 3, 4, 11)},
        5: "Coscinodiscus lewisianus var. robustus",
        6: "Actinocyclus ellipticus var. spiralis", 7: "Actinocyclus ellipticus var. spiralis",
        8: "Actinocyclus ellipticus", 9: "Cymatosira sp.",
        10: "Cestodiscus peplum", 12: "Coscinodiscus rhombicus"},
    6: {**{k: "Rhaphoneis amphiceros" for k in (1, 2, 3)},
        4: "Rhaphoneis sp. 2", 5: "Rhaphoneis sp. 2", 6: "Rhaphoneis parilis",
        7: "Cosmiodiscus insignis f. triangula", 8: "Cosmiodiscus insignis f. triangula",
        9: "Lithodesmium reynoldsii", 10: "Lithodesmium reynoldsii",
        11: "Coscinodiscus praenitidus"},
}
PARAMS.update({(_CI86, pg): dict(margin="0.03,0.06,0.03,0.16") for pg in range(18, 24)})
ASSIGN.update({
    # 1·8 은 세로로 맞닿아 한 상자 — 손 상자
    (_CI86, 18): [2, 3, 4, 5, 6, None, 7, 9, 10, None],
    (_CI86, 19): [1, 2, 3, 4, 5, 6, 7, 8, 17, 18, 19, 15, 16, 9, 11, 12, 13, 10, 14,
                  21, 22, 24, 25, 26, 23, 20, None, None, None],
    # 22(휜 Rhizosolenia)의 상자가 21 을 감싼다 — 21 만 손 상자로 따로 뜬다
    (_CI86, 20): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 22, 20,
                  18, 19, None, None, None],
    # 1~4 가 겹쳐 놓여 한 상자 — 손 상자(서로 겹친 원이라 이웃이 비친다)
    (_CI86, 21): [None, 5, 6, 7, 8, 10, 9, None, None, None, None],
    # 1·5 는 세로로 맞닿아 한 상자 — 손 상자
    (_CI86, 22): [None, 2, 3, 4, 7, 6, 8, 10, 12, 11, 9, None, None, None],
    (_CI86, 23): [1, 2, 3, 4, 5, 9, 10, 7, 6, 11, 8, None, None, None],
})
MANUAL_BOXES.update({
    (_CI86, 18): {1: (101, 645, 553, 1105), 8: (101, 1105, 553, 1585)},
    (_CI86, 20): {21: (1210, 1000, 1310, 1495)},
    (_CI86, 21): {1: (81, 186, 650, 755), 2: (500, 200, 870, 740),
                  3: (81, 755, 485, 1255), 4: (410, 755, 870, 1260)},
    (_CI86, 22): {1: (102, 152, 416, 800), 5: (102, 800, 416, 1232)},
})

# 1985 Winsborough & Abbott (DSDP 84 ch.12, 중미 해구) — 스캔 낱장, 캡션이 도판 아래 같은 쪽
# (p.13~18 = Plate 1~6). 저자명·시료·배율은 뺐다. `aff. N. x` 는 `Nitzschia aff. x` 로 폈다.
# 철자는 인쇄대로(`pulcellus`·`fossils`·`Raphoneis`) — OCR 이 깨진 `tβsselata`·`Mβlosira`·
# `AnneUus` 만 렌더해 읽은 대로 고쳤다. Plate 2 의 3 `Thalassiosira or Coscinodiscus sp.` 는
# 두 속 사이에서 못 정한 것이라 `?Thalassiosira sp.` 로 적었다(파서가 `unreadable` 로 읽는다).
# Plate 3 의 4 는 도판에 번호가 찍혀 있는데 캡션에 없다 — 자르지 않았다
_WA85 = "1985_winsborough_abbott_dsdp84_middle_america_trench"
SOURCE[_WA85] = {n: (12 + n, 12 + n) for n in range(1, 7)}
CAPTIONS[_WA85] = {
    1: {1: "Thalassiosira sp.", 2: "Asteromphalus imbricatus", 3: "Asteromphalus imbricatus",
        4: "Cestodiscus pulcellus", 5: "Coscinodiscus nodulifer",
        6: "Asteromphalus arachne", 7: "Actinocyclus octonarius",
        8: "Asteromphalus elegans", 9: "Coscinodiscus tabularis var. egregius"},
    2: {1: "Roperia tesselata", 2: "Coscinodiscus nodulifer", 3: "?Thalassiosira sp.",
        4: "Thalassiosira oestrupii", 5: "Coscinodiscus tabularis var. egregius",
        6: "Coscinodiscus crenulatus", 7: "Coscinodiscus nodulifer",
        8: "Thalassiosira excentrica"},
    3: {1: "Synedra jouseana", 2: "Rhizosolenia bergonii", 11: "Rhizosolenia bergonii",
        3: "Denticulopsis kanayae", 5: "Rossiella tatsunokuchiensis",
        6: "Rossiella praepaleacea", 7: "Nitzschia aff. apiculata", 8: "Caloneis westii",
        9: "Plagiogramma staurophorum", 10: "Grammatophora marina", 12: "Raphoneis sp.",
        13: "Denticulopsis sp.", 14: "Nitzschia miocenica", 15: "Pseudoeunotia doliolus",
        16: "Nitzschia reinholdii", 17: "Nitzschia aff. fossils"},
    4: {1: "Craspedodiscus aff. coscinodiscus", 2: "Melosira sp.",
        3: "Craspedodiscus coscinodiscus", 4: "Annellus californicus",
        5: "Actinoptychus splendens", 9: "Actinoptychus splendens",
        6: "Cyclotella stylorum", 7: "Mastogloia splendida", 8: "Ethmodiscus rex"},
    5: {1: "Thalassiosira leptopus var. elliptica", 2: "Actinocyclus ellipticus var. javanicus",
        3: "Actinocyclus ellipticus", 4: "Actinocyclus ellipticus",
        5: "Coscinodiscus plicatus", 6: "Cestodiscus peplum",
        7: "Coscinodiscus temperei var. delicata", 9: "Coscinodiscus temperei var. delicata",
        8: "Hemidiscus ovalis", 10: "Coscinodiscus lewisianus"},
    6: {1: "Porpeia quadriceps", **{k: "Stictodiscus trigonus" for k in (2, 4, 5)},
        3: "Roperia tesselata", 6: "Triceratium cinnamomeum var. minor",
        7: "Cyclotella sp.", 8: "Triceratium cinnamomeum", 9: "Triceratium cinnamomeum",
        10: "Hemidiscus cuneiformis"},
}
PARAMS.update({(_WA85, pg): dict(margin="0.03,0.06,0.03,0.2") for pg in range(13, 19)})
# 사진이 옅어 한 그림이 조각으로 갈라지거나(Plate 2 의 4·5, Plate 3 의 3, Plate 4 의 7,
# Plate 5 의 3·4) 아예 안 잡힌다(Plate 6 의 7) — 그 자리는 손 상자
ASSIGN.update({
    (_WA85, 13): [3, 1, 2, None, 4, 5, 6, 7, 8, 9, None, None, None],
    (_WA85, 14): [1, 3, 2, None, None, None, None, None, 7, 8, 6,
                  None, None, None, None, None],
    # 상자 5 는 번호가 4 인데 캡션에 4 가 없다 — 자르지 않는다
    (_WA85, 15): [1, 2, None, None, None, 6, 8, 5, 7, None, 12, None, None, 13, 17, 9, 15,
                  11, 16, 10, 14, None, None, None, None, None],
    (_WA85, 16): [3, 1, 2, 5, 6, 4, 9, 8, None, None, None, None,
                  None, None, None, None, None, None, None, None],
    (_WA85, 17): [1, 2, None, None, None, None, 6, 5, 7, 9, 8, 10, None, None, None, None],
    (_WA85, 18): [3, 1, 2, 4, 5, 6, 10, 9, 8, None, None, None],
})
MANUAL_BOXES.update({
    (_WA85, 14): {4: (170, 830, 430, 1085), 5: (1160, 700, 1470, 1015)},
    (_WA85, 15): {3: (378, 150, 548, 845)},
    (_WA85, 16): {7: (110, 1125, 405, 1563)},
    (_WA85, 17): {3: (955, 180, 1195, 775), 4: (1255, 188, 1435, 968)},
    (_WA85, 18): {7: (90, 1015, 260, 1185)},
})

# ─── 2003 Sanfilippo & Fourtanier (P38 · ODP 182 ch.2 · 그레이트 오스트레일리안 바이트 Site 1128) ───
# 디지털 권. 방산충(P1·P2)·규조(P3·P4) 도판 — 규조 둘만 넣는다. 캡션이 도판 위 같은 쪽.
# 사진 타일이 회색 바탕으로 틈 없이 맞붙어 자동 상자가 쪽 전체를 하나로 잡는다 — 타일마다
# 손 상자로 자른다. 원문 `Gen. & sp. indet.` 은 파서가 읽는 `Gen. et sp. indet.` 로 적었다
_SF03 = "2003_sanfilippo_fourtanier_odp182_australian_bight"
SOURCE[_SF03] = {3: (23, 23), 4: (24, 24)}
CAPTIONS[_SF03] = {
    3: {1: "Macrora stella", 2: "Cavitatus jouseanus", 3: "Cavitatus jouseanus",
        4: "Gen. et sp. indet.", 5: "Distephanosira architecturalis", 6: "Pyxilla sp.",
        7: "Pterotheca aculeifera", 8: "Biddulphia sp.", 9: "Rutilaria sp.",
        10: "Xanthiopyxis sp.", 11: "Thalassiothrix sp. ?", 12: "Cavitatus miocenicus",
        13: "Campyloneis totarae", 14: "Cocconeis vitrea", 15: "Cocconeis sp."},
    4: {1: "Cestodiscus sp.", 2: "Cestodiscus sp.", 3: "Azpeitia oligocenica",
        4: "Cestodiscus aff. intersectus", 5: "Azpeitia oligocenica", 6: "Rocella vigilans"},
}
ASSIGN.update({
    (_SF03, 23): [None] * 22,
    (_SF03, 24): [None] * 17,
})
MANUAL_BOXES.update({
    (_SF03, 23): {
        1: (234, 421, 539, 701), 2: (539, 421, 696, 1073), 3: (696, 421, 842, 1205),
        4: (842, 421, 1040, 1001), 5: (842, 1001, 1040, 1205), 6: (1040, 421, 1315, 1205),
        7: (1315, 421, 1590, 1309), 8: (234, 701, 539, 1411), 9: (539, 1073, 696, 1411),
        10: (696, 1205, 1168, 1408), 11: (1168, 1205, 1315, 1309), 12: (1168, 1309, 1590, 1408),
        13: (234, 1408, 735, 1931), 14: (735, 1408, 1124, 1931), 15: (1124, 1408, 1590, 1931)},
    (_SF03, 24): {
        1: (234, 321, 953, 1344), 2: (953, 321, 1587, 816), 3: (953, 816, 1587, 1461),
        4: (234, 1344, 704, 1835), 5: (720, 1344, 1166, 1835), 6: (1166, 1461, 1587, 1835)},
})
# 타일이 맞붙어 기본 여백(40)이면 이웃 타일이 들어온다
PARAMS.update({(_SF03, pg): dict(pad=2) for pg in (23, 24)})


# ─── 1996 Stabell & Koç (P38 · ODP 151 ch.29 · 아이슬란드 고원 Site 907) ───
# 스캔 권. 도판 넷이 전부 *Chaetoceros* 휴면포자를 저자들의 비공식 무리(A1·A2·B~F)로
# 가른 것이다(Plate 1 은 광학 · 2~4 는 SEM). 종을 정하지 않았으니 `Chaetoceros sp.` 에
# 무리를 괄호로 달아 무리마다 항목이 하나씩 생기게 한다. 캡션은 도판 아래 같은 쪽.
# Plate 3 의 "Group A2 or E"·"Group F or E" 는 저자의 망설임이라 그대로 적었다
_SK96 = "1996_stabell_koc_odp151_iceland_plateau"
_RS = "Chaetoceros sp. (resting spore Group {})"
SOURCE[_SK96] = {1: (7, 7), 2: (8, 8), 3: (9, 9), 4: (10, 10)}
CAPTIONS[_SK96] = {
    1: {1: _RS.format("A1"), 2: _RS.format("A2"), 3: _RS.format("A2"), 4: _RS.format("B"),
        5: _RS.format("C · Chaetoceros/Pterotheca type"), 6: _RS.format("D · C. cinctus type"),
        7: _RS.format("E"), 8: _RS.format("E"), 9: _RS.format("F")},
    2: {k: _RS.format("A1") for k in range(1, 6)},
    3: {1: _RS.format("A2"), 2: _RS.format("A2 or E"), 3: _RS.format("A2 or E"),
        4: _RS.format("F or E")},
    4: {1: _RS.format("B"), 2: _RS.format("B"), 3: _RS.format("F"), 4: _RS.format("F")},
}
ASSIGN.update({
    (_SK96, 7): [None, None, 1, None, 7, 8, 2, 3, 6, 5, 4, 9] + [None] * 11,
    (_SK96, 8): [1, 2, 3, 5, 4, None],
    (_SK96, 9): [None, 1, 2, 3, 4, None],
    (_SK96, 10): [1, 2, 3, 4, None, None],
})


# ─── 1991 Fourtanier (P38 · ODP 121 ch.6 · 동인도양 Site 752 팔레오세·에오세) ───
# 스캔 권. 캡션이 도판 아래 같은 쪽(Plate 1~5 = p.13~17). 텍스트 레이어 OCR 이 이름 끝
# `?` 를 `l` 로 읽었다(`Hemiaulusl` · `Thalassiosiral` · `inaequilateralusl`) — 150 dpi 로
# 렌더해 `?` 를 확인하고 원문 자리에 붙였다. 같은 권 ch.7(적도 인도양 Site 758)도 Fourtanier
# 1991 이라 크롭 표시가 `1991fou` 로 겹친다 — 이 장은 `CROP_TAG` 로 `1991fpe`
_F91 = "1991_fourtanier_odp121_eastern_indian"
CROP_TAG[_F91] = "1991fpe"
_SB = "Stictodiscus bipolaris n. sp."
_HL = "Hemiaulus peripterus var. longispinus n. var."
_HP = "Hemiaulus peripterus var. peripterus"
_TGA = "Triceratium gombosii var. A"
_AF = "Anaulus fennerae n. sp."
SOURCE[_F91] = {n: (12 + n, 12 + n) for n in range(1, 6)}
CAPTIONS[_F91] = {
    1: {1: _SB, 2: _SB, 3: _SB, 4: "Pseudopodosira sp. 1", 5: "Stellarima sp. 1",
        6: "Hyalodiscus scoticus", 7: "Hyalodiscus aculeatus", 8: "Pseudopodosira bella",
        9: "Hyalodiscus sp. 1", 10: "Hyalodiscus spp.", 11: "Hyalodiscus spp.",
        12: "Thalassiosira? sp. 1", 13: "Trochosira sp.", 14: "Trochosira radiata",
        15: "Skeletonema sp.", 16: "Trochosira sp.", 17: "Trochosira? sp."},
    2: {1: "Triceratium cheneveri", 2: "Triceratium cf. tesselatum sensu Gombos 1976",
        3: "Triceratium orbiculatum", 4: "Triceratium mirabile", 5: "Triceratium mirabile",
        6: _TGA, 7: _TGA, 8: "Triceratium gombosii", 9: "Trinacria excavata f. tetragona",
        10: "Triceratium sp.", 11: "Triceratium brachiatum", 12: "Trinacria aries",
        13: "Triceratium sp. 1"},
    3: {1: "Hemiaulus inaequilateralus?", 2: "Hemiaulus sp.", 3: "Hemiaulus sp. 2",
        4: "Hemiaulus polycystinorum", 5: _HL, 6: _HP, 7: _HP, 8: _HL, 9: _HL},
    4: {1: "Hemiaulus? sp. 3", 2: "Rhizosolenia sp. aff. R. hebetata",
        3: "Hemiaulus? velatus", 4: "Hemiaulus? conicus", 5: _AF, 6: _AF, 7: _AF,
        8: "Hemiaulus? velatus", 9: "Hemiaulus? ciesielskii", 10: "Pyxilla gracilis",
        11: "Hemiaulus incurvus"},
    5: {1: _AF, 2: _SB, 3: _SB, 4: _SB, 5: _TGA, 6: _TGA, 7: "Triceratium gombosii"},
}
ASSIGN.update({
    (_F91, 13): [None, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 10, 11, 17, 15, 16, 13, 14] + [None] * 6,
    (_F91, 14): [None, 2, 3, 4, 1, 5, 6, 7, 8, 9, 10, 11, 13, 12, None, None],
    # 고리 꼴 *Hemiaulus* 가 서로 끼어 놓여 사각형마다 이웃의 팔이 든다 — 피할 수 없다
    (_F91, 15): [None, 1, 2, 4, 5, 3, 8, 6, 7, 9, None],
    (_F91, 16): [None, 1, 2, 3, 4, 5, 7, 6, 10, 11, 9, 8, None],
    (_F91, 17): [None, 1, 2, 3, 4, 5, 6, 7, None, None, None],
})
# Plate 5 SEM 판은 틈이 좁아 기본 여백(40)이면 이웃 판 가장자리와 캡션 줄이 든다
PARAMS[(_F91, 17)] = dict(pad=6)


# ─── 1983 Gombos (P38 · DSDP 72 ch.36 · 브라질 분지 515B · 리우그란데 융기 516F) ───
# 스캔 권. 캡션이 도판 아래 같은 쪽(Plate 1~5 = p.8~12). 같은 해 Gombos 의 DSDP 71 두 장이
# 이미 `1983gom`·`1983gci` 를 써서 이 장은 `CROP_TAG` 로 `1983grg`. Plate 4 의 5
# (*Asterolampra praemarylandica*)는 엷은 큰 판이라 자동 상자가 조각으로 갈라져 손 상자로 자른다.
# 저자명과 `s.s.`(Plate 3 의 6)는 뗐다 — 305(Bukry 1973)와 같게
_G83 = "1983_gombos_dsdp72_rio_grande"
CROP_TAG[_G83] = "1983grg"
_CLS = "Coscinodiscus lewisianus var. similis"
SOURCE[_G83] = {n: (7 + n, 7 + n) for n in range(1, 6)}
CAPTIONS[_G83] = {
    1: {**{k: "Rocella gelida" for k in range(1, 7)},
        **{k: "Rocella vigilans" for k in range(7, 13)},
        **{k: "Rocella schraderi" for k in range(13, 17)}},
    2: {**{k: "Rocella semigelida n. sp." for k in range(1, 13)},
        **{k: "Rocella princeps" for k in range(13, 17)}},
    3: {1: "Coscinodiscus rhombicus", 2: _CLS, 3: _CLS, 4: _CLS, 5: _CLS, 6: _CLS,
        7: "Coscinodiscus cf. rhombicus", 8: "Coscinodiscus lewisianus f. concavus n.f.",
        9: "Triceratium groningensis"},
    4: {1: "Craspedodiscus coscinodiscus", 2: "Craspedodiscus coscinodiscus",
        3: "Craspedodiscus coscinodiscus", 4: "Asterolampra marylandica",
        5: "Asterolampra praemarylandica", 6: "Actinocyclus ehrenbergii var. tenella"},
    5: {k: "Biddulphia sp." for k in range(1, 8)},
}
ASSIGN.update({
    (_G83, 8): [1, 2, 3, 4, 5, 7, 8, 6, 9, 10, 11, 12, 15, 13, 14, 16, None, None],
    (_G83, 9): [None, 1, 2, 3, 4, 6, 7, 8, 5, 10, 11, 12, 9, 14, 15, 16, 13] + [None] * 5,
    (_G83, 10): [1, 2, 3, 4, 5, 7, 8, 6, 9, None, None],
    (_G83, 11): [None, 1, 2, 3, 4, None, None, None, None, None, None, 6, None, None],
    (_G83, 12): [1, 3, 2, 4, 5, 6, 7, None, None, None],
})
MANUAL_BOXES.update({
    (_G83, 11): {5: (790, 911, 1397, 1485)},
})


# ─── 2004 Barron, Fourtanier & Bohaty (P38 · ODP 199 ch.6 · 적도 태평양 Site 1220) ───
# 디지털 판. 캡션이 도판 위 같은 쪽(Plate P1~P3 = p.23~25). 그림이 틈 없이 맞붙은 몽타주라
# 자동 상자가 도판 전체 하나로 잡힌다 — 그림마다 손 상자로 자른다(이웃 경계에서 3 px 안쪽).
# `sp. cf. K. pacifica` 같은 꼴은 Fourtanier 1991(`sp. aff.`)과 같게 원문대로 둔다
_B04 = "2004_barron_fourtanier_bohaty_odp199_equatorial_pacific"
_CS2 = "Cestodiscus sp. 2 sensu Fenner 1981"
_RV = "Rocella vigilans"
_CT = "Cestodiscus trochus"
SOURCE[_B04] = {1: (23, 23), 2: (24, 24), 3: (25, 25)}
CAPTIONS[_B04] = {
    1: {1: _CS2, 2: _CS2, 3: "Rossiella fennerae", 4: "Cestodiscus convexus",
        5: "Cestodiscus convexus", 6: "Bogorovia veniamini", 7: "Cestodiscus kugleri",
        8: "Cestodiscus kugleri", 9: "Kozloviella sp. cf. K. pacifica"},
    2: {1: "Coscinodiscus excavatus var. semilunaris", 2: _CT, 3: _CS2, 4: _RV,
        5: "Rossiella symmetrica", 6: _RV, 7: "Thalassiothrix sp. cf. T. primitiva",
        8: "Cestodiscus ovalis?", 9: "Thalassiosira? bukryi", 10: _RV},
    3: {1: _CT, 2: _CT, 3: "Cestodiscus robustus", 4: "Cestodiscus robustus",
        5: "Azpeitia oligocenica", 6: "Cestodiscus reticulatus", 7: _CT},
}
ASSIGN.update({
    (_B04, 23): [None] * 24,
    (_B04, 24): [None] * 34,
    (_B04, 25): [None] * 18,
})
MANUAL_BOXES.update({
    (_B04, 23): {1: (236, 427, 725, 974), 2: (731, 427, 1246, 974), 3: (1252, 427, 1447, 890),
                 4: (236, 980, 723, 1471), 5: (729, 980, 1246, 1471), 6: (1252, 896, 1447, 1471),
                 7: (236, 1477, 668, 1989), 8: (674, 1477, 1059, 1989), 9: (1065, 1477, 1447, 1989)},
    (_B04, 24): {1: (237, 529, 817, 1136), 2: (823, 529, 1337, 1070), 3: (237, 1142, 813, 1730),
                 4: (819, 1076, 1213, 1455), 5: (823, 1461, 949, 1730), 6: (955, 1461, 1213, 1730),
                 7: (1219, 1076, 1337, 1730), 8: (237, 1736, 668, 2052), 9: (674, 1736, 960, 2052),
                 10: (966, 1736, 1337, 2052)},
    (_B04, 25): {1: (236, 363, 875, 1304), 2: (881, 363, 1521, 1315), 3: (236, 1310, 591, 1686),
                 5: (597, 1310, 897, 1683), 4: (236, 1692, 580, 2041), 6: (586, 1689, 897, 2041),
                 7: (903, 1321, 1521, 2041)},
})
PARAMS.update({(_B04, pg): dict(pad=0) for pg in (23, 24, 25)})
# P38 C 묶음. ODP 146 (Pt. 2) ch.17 (Hemphill-Haley & Fourtanier 1995 · 산타바버라 분지
# Site 893) — 디지털 권. 캡션이 도판 아래 같은 쪽에 있다(Plate 1~5 = pdf p.13~17).
# 텍스트 레이어의 OCR 오식 둘은 고쳐 적었다: `Cydotella` → *Cyclotella* · `costatiim` →
# *costatum*(글자를 잘못 읽은 것이다).
# Plate 4 의 6·7·9·10·12·15 는 원문이 "robust forms of T. nitzschioides
# ("Thalassionema cf. hirosakiensis")" 라 적었다 — 머리 이름(T. nitzschioides)으로 둔다.
# Plate 5 의 휴면포자는 원문이 종을 적었으므로 그 종 이름에 `(resting spore)` 를 붙였다
_HH95 = "1995_hemphill_haley_fourtanier_odp146_santa_barbara"
SOURCE[_HH95] = {n: (12 + n, 12 + n) for n in range(1, 6)}
CAPTIONS[_HH95] = {
    1: {k: "Thalassiosira simonsenii var. minor n. var." for k in range(1, 7)},
    2: {1: "Actinoptychus senarius", 2: "Actinoptychus vulgaris",
        3: "Azpeitia tabularis", 4: "Cyclotella litoralis",
        5: "Coscinodiscus oculus-iridis",
        **{k: "Coscinodiscus radiatus" for k in (6, 7, 8)},
        9: "Delphineis surirella",
        10: "Delphineis surirella var. australis", 11: "Delphineis surirella var. australis",
        12: "Rhaphoneis margaritalimbata", 13: "Rhaphoneis margaritalimbata",
        14: "Hemidiscus cuneiformis", 15: "Neodenticula seminae",
        16: "Fragilariopsis doliolus"},
    3: {1: "Nitzschia interruptestriata", 2: "Nitzschia interruptestriata",
        3: "Skeletonema costatum",
        **{k: "Stephanopyxis dimorpha" for k in (4, 5, 9, 10)},
        6: "Proboscia alata", 7: "Thalassiosira oestrupii",
        8: "Thalassiosira eccentrica"},
    4: {**{k: "Thalassionema nitzschioides var. parva" for k in (1, 3, 4)},
        **{k: "Thalassionema nitzschioides" for k in (2, *range(5, 19))},
        19: "Thalassiothrix longissima"},
    5: {1: "Chaetoceros radicans (resting spore)",
        2: "Chaetoceros diadema (resting spore)",
        3: "Chaetoceros debilis (resting spore)",
        4: "Chaetoceros vanheurckii (resting spore)",
        5: "Chaetoceros vanheurckii? (resting spore)",
        6: "Chaetoceros vanheurckii (resting spore)",
        7: "Chaetoceros didymus? (resting spore)",
        8: "Chaetoceros cinctus (resting spore)",
        9: "Navicula sp.", 10: "Diploneis sp.",
        **{k: "Cocconeis spp." for k in (11, 12, 13)},
        14: "Rhaphoneis psammicola",
        15: "Rhizosolenia barboi", 16: "Neodenticula koizumii"},
}
PARAMS.update({(_HH95, pg): dict(thr=235, grow=5, min_area=3000, min_side=40,
                                 margin=f"0.03,0.05,0.03,{b}")
               for pg, b in {13: 0.24, 14: 0.24, 15: 0.27, 16: 0.15, 17: 0.16}.items()})
# 캡션 글줄도 상자로 잡힌다 — 그림 뒤에 오는 것을 `None` 으로 걷었다
ASSIGN.update({
    (_HH95, 13): [1, 2, None, 3, 4, 5, None, 6, None, None],
    (_HH95, 14): [1, 2, 3, 4, 7, 6, 5, 8, 16, 14, 15, 9, 10, 11, 12, 13] + [None] * 15,
    (_HH95, 15): [1, 2, 3, 5, 4, 6, 9, 10, 8, 7] + [None] * 15,
    (_HH95, 16): list(range(1, 16)) + [19, 18, 17, 16] + [None] * 17,
    # 15 는 캡션 첫 줄과 한 상자로 붙었다 — 손 상자로 바꿨다
    (_HH95, 17): [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 11, 10, 14, 16, None] + [None] * 17,
})
MANUAL_BOXES.update({
    (_HH95, 17): {15: (67, 1344, 918, 1442)},
})

# P38 C 묶음. ODP 121 ch.7 (Fourtanier 1991 · 적도 인도양 Site 758) — 디지털 권.
# 캡션이 도판 아래 같은 쪽(Plate 1~5 = pdf p.16~20). Plate 1~4 는 올리고세·마이오세,
# Plate 5 는 백악기(캄파니아절 후기)다. "high and low focus" 로 한 번호에 사진이 둘인
# 것은 `a`(왼쪽)·`b`(오른쪽)로 갈랐다. 저자 뒤에 붙은 `?`(`Cleve?` · `Greville?` ·
# `Schrader?`)는 저자를 떼면서 이름 끝으로 붙였다(310 과 같다 — `unreadable` 로 읽힌다).
# `Rossiella aff. R. symmetrica` 는 되풀이한 속 약자를 떼어 `Rossiella aff. symmetrica`
# 로 적었다. `Hemiaulus sp 2` 는 마침표를 넣었다
_F91 = "1991_fourtanier_odp121_equatorial_indian"
SOURCE[_F91] = {n: (15 + n, 15 + n) for n in range(1, 6)}
CAPTIONS[_F91] = {
    1: {1: "Cestodiscus sp. 4", 2: "Cestodiscus sp. 1", 3: "Cestodiscus sp. 3",
        4: "Cestodiscus trochus", 5: "Cestodiscus sp.", 6: "Cestodiscus kugleri",
        7: "Cestodiscus japonicus?"},
    2: {1: "Actinocyclus aff. ellipticus", 2: "Cestodiscus ovalis",
        3: "Cestodiscus sp.", 4: "Cestodiscus stokesianus?",
        5: "Coscinodiscus sawamurae", 6: "Raphidodiscus marylandicus",
        7: "Melosira architecturalis", 8: "Thalassiosira fraga",
        9: "Thalassiosira spinosa", 10: "Thalassiosira spinosa?",
        11: "Thalassiosira mediaconvexa", 12: "Thalassiosira spumellaroides"},
    3: {1: "Baxteriopsis brunii", 2: "Hemiaulus subacutus", 3: "Hemiaulus sp. 1",
        4: "Hemiaulus longicornis", 5: "Lisitzinia ornata",
        6: "Craspedodiscus elegans var. asymmetricus n. var.",
        7: "Craspedodiscus barronii",
        8: "Craspedodiscus elegans var. asymmetricus n. var."},
    4: {1: "Rossiella magna n. comb.", 2: "Rossiella aff. symmetrica",
        3: "Bogorovia veniamini", 4: "Rossiella paleacea",
        5: "Rossiella symmetrica", 6: "Bogorovia sp. 1",
        7: "Azpeitia oligocenica", 8: "Rocella vigilans", 9: "Rocella princeps",
        10: "Rhizosolenia aff. alata", 11: "Nitzschia aff. maleinterpretaria",
        12: "Rouxia quadrangula"},
    5: {1: "Eunotogramma polymorphus", 2: "Eunotogramma polymorphus",
        3: "Eunotogramma sp.",
        4: "Triceratium sp. 1", 5: "Triceratium sp. 1",
        6: "Triceratium schulzii", 7: "Trinacria pileolus",
        8: "Stephanopyxis schulzii",
        9: "Gladius speciosus", 10: "Gladius speciosus",
        11: "Stephanopyxis reticulata", 12: "Rhizosolenia cretacea",
        13: "Coscinodiscus morenoensis",
        14: "Hemiaulus sp. 1", 15: "Hemiaulus sp. 2"},
}
PARAMS.update({(_F91, pg): dict(thr=235, grow=3, min_area=3000, min_side=40,
                                margin="0.03,0.05,0.03,0.30")
               for pg in range(16, 21)})
ASSIGN.update({
    # 1 은 "high and low focus" 두 장이 맞붙어 한 상자다 — 그대로 둔다
    (_F91, 16): [1, 2, 4, 3, 7, 6, 5],
    # 9 · 11 은 두 장이 맞붙어 한 상자, 5 는 떨어져 있어 `a`·`b` 로 갈랐다.
    # 12 의 상자에는 10 이 귀퉁이에 같이 들어온다 — 가시가 10 을 둘러 사각형으로 못 가른다
    (_F91, 17): [1, 2, 3, 4, "5a", "5b", 6, 7, 9, 10, 8, 12, 11],
    # 1(위 넓은 판) · 4(왼쪽 아래 긴 판) · 5(십자)가 한 상자로 붙었다 — 손 상자로 바꿨다
    (_F91, 18): [None, 2, 3, 7, 6, 8],
    (_F91, 19): [1, 2, 3, 7, 5, 4, 6, 11, 10, 9, 8, 12],
    # 12(휜 Rhizosolenia)와 13(큰 조각)은 서로의 상자에 걸친다 — 휜 몸이라 못 피한다
    (_F91, 20): [7, 1, 4, 5, 6, 3, 8, 9, 2, 10, 11, 12, 15, 13, 14],
})
MANUAL_BOXES.update({
    (_F91, 18): {1: (106, 36, 784, 527), 4: (106, 530, 338, 1429),
                 5: (380, 1095, 705, 1400)},
})

# P38 C 묶음. ODP 115 ch.24 (Fenner & Mikkelsen 1990 · 서인도양 에오세·올리고세) —
# 스캔 권. 캡션이 도판 아래 같은 쪽(Plate 1~5 = pdf p.27~31).
# OCR 이 괄호 친 의문부 `(?)` 를 `(1)`·`(>)`·`(l)`·`(p.)`·`tf)`·`l` 로 깼다 — 렌더해 보니
# 모두 `(?)` 다. 원문 자리 그대로 이름에 붙였다(`Coscinodiscus? sp.` · `Synedra clavata?`).
# `Liostephania` 는 휴면 단계 이름이라 309 처럼 적었다 — 종을 적은 것(Pl.2 fig2)은 그 종에,
# 아닌 것은 `Genus and species indet. (Liostephania stage)` 로.
# 뺀 것: Pl.4 fig2·3(식물 규산체 phytolith) · Pl.5 fig6·7(균류 포자로 보는 것) — 규조가 아니다.
# Pl.4 fig4 는 원문이 `Genus et species indet. (Diatom?, Mallomonas scale?)` 라 규조인지
# 스스로 의심한다 — 원문이 규조 도판에 실었으므로 넣었다. 꼴 설명 `lateral view`·
# `Chain of` 는 뗐다
_FM90 = "1990_fenner_mikkelsen_odp115_western_indian"
SOURCE[_FM90] = {n: (26 + n, 26 + n) for n in range(1, 6)}
CAPTIONS[_FM90] = {
    1: {1: "Coscinodiscus? sp.", 2: "Cestodiscus sp.", 3: "Cestodiscus gemmifer",
        4: "Thalassiosira bukryi", 5: "Skeletonema barbadense",
        6: "Thalassiosira sp.", 7: "Thalassiosira? sp.",
        8: "Melosira architecturalis", 9: "Synedra clavata?",
        10: "Paralia sulcata var.", 11: "Porodiscus elegans"},
    2: {1: "Cocconeis sp.",
        2: "Asterolampra vulgaris? (Liostephania stage)",
        3: "Genus and species indet. (Liostephania stage)",
        4: "Genus and species indet. (Liostephania stage)",
        5: "Genus et species indet.", 6: "Dextradonator eximius",
        7: "Genus et species indet.", 8: "Hemiaulus taurus",
        9: "Hemiaulus sp.", 10: "Hemiaulus subacutus var.",
        11: "Hemiaulus robustus", 12: "Dextradonator eximius"},
    3: {1: "Genus et species indet.", 2: "Triceratium aff. americanum",
        3: "Entogonia sp.", 4: "Thalassiosira sp.",
        5: "Triceratium westianum", 6: "Triceratium westianum",
        7: "Triceratium aff. brachiatum", 8: "Craspedodiscus umbonatus",
        9: "Isthmia sp."},
    4: {1: "Macrora stella",
        4: "Genus et species indet. (Diatom?, Mallomonas scale?)",
        5: "Hemiaulus altar", 6: "Hemiaulus claviger",
        7: "Rutilariopsis? sp.", 8: "Hemiaulus altar var.",
        9: "Hemiaulus sp.", 10: "Hemiaulus sp.", 11: "Navicula? sp.",
        12: "Hemiaulus longicornis", 13: "Hemiaulus longicornis"},
    5: {1: "Kozloviella meniscosa sp. nov.", 2: "Kozloviella meniscosa sp. nov.",
        3: "Chaetoceros asymmetricus sp. nov.", 4: "Chaetoceros asymmetricus sp. nov.",
        5: "Chaetoceros sp. 2",
        8: "Hemiaulus gracilis sp. nov.", 9: "Hemiaulus gracilis sp. nov.",
        10: "Dicladiopsis? sp."},
}
PARAMS.update({(_FM90, pg): dict(thr=200, grow=3, min_area=3000, min_side=40,
                                 margin="0.03,0.08,0.03,0.25", drop_nested=False)
               for pg in range(27, 32)})
# 판이 빽빽하게 맞붙어 있다 — 상자끼리 겹치는 자리는 이웃이 같이 들어온다(못 피한다).
# 짚을 때는 번호 라벨 자리로 갈랐다(바닥 줄 번호는 아래 여백에 있다)
ASSIGN.update({
    # 3 · 7 은 두 장(서로 다른 초점)이 맞붙어 한 상자다
    (_FM90, 27): [1, 2, 3, 4, 5, 8, 9, 6, 7, 10, 11],
    # 8 은 9 의 U 자 안에 있다 — 9 의 크롭에 8 이 같이 든다
    (_FM90, 28): [1, 2, 3, 4, 12, 6, 7, 5, 9, 11, 8, 10],
    (_FM90, 29): [1, 2, 3, 9, 4, 5, 7, 8, 6],
    # 2·3 은 식물 규산체라 뺐다. 12 번 상자는 9 의 한쪽 뿔 조각이다
    (_FM90, 30): [1, 5, None, 6, 4, 13, None, 12, 7, 10, 8, None, 9, 11],
    # 6·7 은 균류 포자로 본 것이라 뺐다
    (_FM90, 31): [1, 2, 3, 4, 5, None, None, 9, 8, 10],
})

# P38 C 묶음. DSDP 67 ch.14 (Jousé, Kazarina & Mukhina 1982 · 과테말라 앞바다 중미 해구
# Site 494~499) — 스캔 권. 캡션이 도판 아래 같은 쪽(Plate 1~5 = pdf p.13~17).
# Plate 3 의 15(Mesocena elliptica)·16(Dictyocha fibula)은 규질편모조라 뺐다.
# **Plate 3 의 3 은 캡션에 없다** — 도판에는 번호 3 이 찍힌 원반이 있는데 캡션이
# `2.` 다음에 `4-5.` 로 건너뛴다. 이름을 지어 붙이지 않고 자르지 않았다.
# OCR 이 깬 것: `elliptka` → *elliptica* · `smithu` → *smithii* · `Coscinodiscusperforatus` ·
# `Nitzschiaprolongata` 는 띄었다. 1 의 14·15 는 원문이 `Thalassiosira domifacta
# (Coscinodiscus domifactus Hendey)` — 괄호 속 기재명은 뗐다
_J82 = "1982_jouse_dsdp67_middle_america_trench"
SOURCE[_J82] = {n: (12 + n, 12 + n) for n in range(1, 6)}
CAPTIONS[_J82] = {
    1: {**{k: "Coscinodiscus crenulatus" for k in (1, 2, 3)},
        4: "Coscinodiscus nodulifer", 5: "Coscinodiscus nodulifer",
        6: "Thalassiosira lineata", 7: "Thalassiosira kozlovii",
        8: "Roperia tesselata", 9: "Roperia tesselata",
        **{k: "Thalassiosira oestrupii" for k in (10, 11, 12, 13)},
        14: "Thalassiosira domifacta", 15: "Thalassiosira domifacta"},
    2: {1: "Coscinodiscus africanus", 2: "Asteromphalus imbricatus",
        3: "Rhizosolenia styliformis", 4: "Planktoniella sol",
        5: "Asteromphalus arachne", 6: "Actinocyclus aff. curvatulus",
        7: "Coscinodiscus perforatus", 8: "Nitzschia marina",
        9: "Pseudoeunotia doliolus", 10: "Pseudotriceratium cinnamomeum",
        11: "Thalassiothrix sp."},
    3: {1: "Coscinodiscus pseudoincertus", 2: "Thalassiosira plicata",
        4: "Thalassiosira leptopus var. elliptica",
        5: "Thalassiosira leptopus var. elliptica",
        6: "Nitzschia reinholdii",
        7: "Nitzschia prolongata", 14: "Nitzschia prolongata",
        8: "Nitzschia fossilis", 9: "Nitzschia fossilis",
        10: "Thalassiosira sp. 5", 11: "Rhizosolenia matuyamai",
        12: "Bogorovia mediopunctata", 13: "Nitzschia jouseae",
        17: "Thalassiosira convexa"},
    4: {**{k: "Paralia sulcata" for k in (1, 2, 3)},
        4: "Hyalodiscus scoticus",
        5: "Stephanodiscus sp.", 6: "Stephanodiscus sp.",
        7: "Cyclotella striata", 8: "Cyclotella striata",
        9: "Cocconeis distans", 10: "Diploneis bombus",
        11: "Cyclotella stylorum", 17: "Cyclotella stylorum",
        12: "Surirella fastuosa", 13: "Navicula sp.", 14: "Nitzschia sp.",
        15: "Anorthoneis sp.", 16: "Cymbella ventricosa"},
    5: {1: "Actinoptychus splendens",
        2: "Actinoptychus undulatus", 5: "Actinoptychus undulatus",
        3: "Actinoptychus bipunctatus", 4: "Actinoptychus bipunctatus",
        6: "Diploneis smithii", 7: "Navicula radiosa",
        8: "Rhaphoneis amphiceros", 9: "Pinnularia mesolepta",
        10: "Stauroneis phoenicenteron", 11: "Navicula clavata",
        12: "Diploneis crabro", 13: "Eunotia septentrionalis",
        14: "Diploneis lineata"},
}
PARAMS.update({(_J82, pg): dict(thr=215, grow=3, min_area=3000, min_side=40,
                                margin="0.03,0.08,0.03,0.19")
               for pg in range(13, 18)})
ASSIGN.update({
    (_J82, 13): [1, 2, 3, 6, 8, 4, 7, 9, 5, 10, 14, 11, 15, 13, 12],
    (_J82, 14): [1, 2, 3, 4, 5, 9, 8, 7, 6, 10, 11],
    # 3 은 캡션에 없어 자르지 않았다 · 15·16 은 규질편모조라 뺐다
    (_J82, 15): [1, 2, None, 4, 6, 7, 9, 8, 5, 11, 12, 13, 14, 10, None, None, 17],
    # 4·6 과 9·10·11·15·17 이 맞붙어 각각 한 상자로 잡혔다 — 손 상자로 바꿨다
    (_J82, 16): [1, 3, None, 5, 2, 7, 12, None, 8, 13, 14, 16],
    (_J82, 17): [1, 2, 4, 5, 3, 8, 10, 11, 6, 9, 7, 14, 12, 13],
})
MANUAL_BOXES.update({
    (_J82, 16): {4: (915, 0, 1340, 410), 6: (920, 412, 1245, 722),
                 9: (530, 712, 760, 1068), 11: (765, 712, 1135, 1100),
                 10: (580, 1070, 845, 1215), 15: (575, 1228, 832, 1442),
                 17: (880, 1070, 1366, 1561)},
})

# ─── 1996 Scherer & Koç (P38 · ODP 151 ch.5 · 북부 노르웨이-그린란드해 팔레오진) ───
# 디지털 권. 캡션이 도판 아래에 같이 있다(Plate n = p.17+n). 사진이 촘촘히 붙어 놓여
# 사각형 크롭에 이웃이 비치는 자리가 많다. 쪽 머리말과 캡션은 여백으로 걷는다
_SK96 = "1996_scherer_koc_odp151_norwegian_greenland"
SOURCE[_SK96] = {n: (17 + n, 17 + n) for n in range(1, 9)}
for _p, _cap in {18: 0.744, 19: 0.75, 20: 0.72, 21: 0.772, 22: 0.803, 23: 0.792,
                 24: 0.807, 25: 0.783}.items():
    # 촘촘해 여유를 줄인다 — 이웃이 덜 든다
    PARAMS[(_SK96, _p)] = dict(margin=f"0,0.048,0,{1 - _cap + 0.004:.3f}", pad=15)
# 캡션 OCR 은 `?` 를 `l`·`!`·`T`·`i` 로 깨뜨려 놓았다 — 렌더해 읽어 원문대로 `?` 를 뒀다.
# 원문의 따옴표(`"Detonia?" sp. A` · `"Skeletonema" utriculosa`)는 뗐다 — 속 배정을
# 미심쩍게 본다는 표시인데 파서가 따옴표를 속으로 읽는다. `affn.` 은 `aff.` 로 적었다.
# 꼴·자리 주석(`note twist` · `(apex)` · `(pyritized)` · `transitional form` ·
# `(tetralogical form)`)은 뗐다. `Eurosia`(Plate 6 의 2)는 같은 쪽 1 의 `Eurossia` 로 맞췄다
CAPTIONS[_SK96] = {
    1: {1: "Grunoviella gemmata", 2: "Sceptroneis fennerae?",
        **{k: "Sceptroneis fennerae" for k in (3, 4, 5, 6, 15)},
        **{k: "Sceptroneis humuncia var. rondipoda" for k in (7, 8, 9)},
        **{k: "Sceptroneis praecaducea" for k in (10, 11, 16, 17)},
        12: "Sceptroneis sp.", 13: "Sceptroneis tenue",
        14: "Sceptroneis aff. humuncia var. rondipoda",
        **{k: "Sceptroneis pupa/grunowii" for k in (18, 19, 20, 21)},
        22: "Sceptroneis pupa", 23: "Sceptroneis pupa", 24: "Sceptroneis sp.",
        25: "Sceptroneis grunowii", 26: "Sceptroneis grunowii", 27: "Sceptroneis mayenica"},
    2: {**{k: "Detonia? sp. A" for k in (1, 2, 3, 4, 5)},
        6: "Sceptroneis propinqua", 7: "Rhaphoneis sp. A", 8: "Rhaphoneis sp. A",
        9: "Rhaphoneis angulata", 10: "Detonia? sp. B", 11: "Detonia? sp. B",
        "12a": "Kannoa sp.", "12b": "Kannoa sp.", 13: "Synedra? sp. 1",
        14: "Grammatophora sp.", 15: "Drepanotheca bivittata", 16: "Sceptroneis sp.",
        17: "Neodelphineis pelagica",
        **{k: "Cavitatus jouseanus" for k in (18, 19, 20)},
        21: "Clavicula polymorpha", 22: "Rouxia sp. A",
        23: "Navicula udintsevii", 24: "Navicula udintsevii", 25: "Eunotogramma sp.",
        26: "Fragilaria sp. A", 27: "Fragilaria miocenica"},
    3: {1: "Rutilaria areolata",
        **{k: "Cymatosira praecompacta"
           for k in (2, "3a", "3b", "3c", 4, 5, 6, 9, 10, 11, 12, 13)},
        7: "Cymatosira compacta", 8: "Praecymatosira sp.",
        **{k: "Cymatosira sp. A" for k in (14, 15, 16)},
        17: "Pyxilla oligocaenica", 18: "Pyxilla oligocaenica var. tenuis",
        19: "Rhizosolenia? pokrovskayae", 20: "Rhizosolenia? sp. A",
        21: "Rhizosolenia oligocaenica var. A", 22: "Rhizosolenia oligocaenica var. A",
        23: "Monobrachia? sp.",
        **{k: "Rhizosolenia oligocaenica var. styliforma" for k in (24, 25, 26)},
        27: "Monobrachia unicornuta",
        28: "Rhizosolenia oligocaenica", 29: "Rhizosolenia oligocaenica",
        30: "Rhizosolenia? sp. A", 31: "Riedelia? claviger?"},
    4: {**{k: "Thalassiosira nansenii n. sp." for k in (1, 2, 3, 4, 5)},
        6: "Thalassiosira dubiosa/mediaconvexa", 7: "Thalassiosira dubiosa",
        8: "Thalassiosira mediaconvexa", 9: "Thalassiosira mediaconvexa",
        **{k: "Melosira ignota" for k in (10, 11, 12, 13)},
        **{k: "Distephanosira architecturalis" for k in (14, 15, 16, 17)},
        **{k: "Trochosira spinosa" for k in (18, 19, 20)},
        21: "Licmophora? sp.", 22: "Trochosira coronata",
        23: "Paralia crenulata", 24: "Paralia crenulata", 25: "Trochosira coronata",
        26: "Skeletonema utriculosa"},
    5: {1: "Azpeitia tuberculata var. atlantica",
        **{k: "Cestodiscus sp. A" for k in (2, 8, 13)},
        3: "Cestodiscus pulchellus var. novazealandica",
        4: "Cestodiscus sp. B", 5: "Cestodiscus sp. B", 6: "Azpeitia oligocaenica",
        7: "Cestodiscus sp. C", 11: "Cestodiscus sp. C", 9: "Thalassiosira sp. A",
        10: "Craspedodiscus? sp.", 12: "Cestodiscus sp. A?", 14: "Stictodiscus nitidus",
        15: "Thalassiosira sp. B", 16: "Actinocyclus ehrenbergii group"},
    6: {1: "Eurossia irregularis", 2: "Eurossia irregularis var. incurvatus",
        3: "Pseudotriceratium radiosoreticulatum",
        4: "Asterolampra insignis", 20: "Asterolampra insignis",
        5: "Asterolampra affinis", 6: "Asteromphalus symmetricus?",
        7: "Asteromphalus flabellatus", 8: "Pseudostictodiscus picus",
        **{k: "Macrora barbadensis" for k in (9, 17, 18)},
        **{k: "Actinoptychus irregularis" for k in (10, 11, 12, 13)},
        14: "Asteromphalus oligocenicus", 15: "Asterolampra punctifera",
        16: "Actinoptychus undulatus", 19: "Macrora stella"},
    7: {1: "Coscinodiscus aff. tenerrimus",
        2: "Tubaformis cf. unicornis", 3: "Tubaformis cf. unicornis",
        4: "Hemiaulus horridus group", 5: "Hemiaulus horridus group",
        6: "Hemiaulus elegans", 7: "Hemiaulus incisus", 12: "Hemiaulus incisus",
        8: "Odontotropis carinifera", 14: "Odontotropis carinifera",
        **{k: "Rocella praenitida" for k in (9, 10, 11)},
        13: "Hemiaulus polycistinorum",
        15: "Hemiaulus aff. incisus?", 16: "Hemiaulus aff. incisus?"},
    8: {1: "Actinoptychus sp. A", 2: "Triceratium sp.", 3: "Triceratium sp.",
        4: "Triceratium inconspicuum", 5: "Brightwellia sp.", 6: "Amphitetras sp.",
        7: "Coscinodiscus oligocenicus",
        **{k: "Costopyxis trochlea" for k in (8, 9, 10)},
        11: "Pterotheca aculeifera", 12: "Actinoptychus delicatissimus",
        13: "Asteromphalus? aff. symmetricus?", 14: "Trinacria cornuta",
        "15a": "Cyclotella sp. A", "15b": "Cyclotella sp. A", 16: "Anaulus sp."},
}
ASSIGN.update({
    (_SK96, 18): [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 11, 13, 14, 15, 16, 27, 17, 26,
                  18, 19, 20, 24, 25, 21, 22, 23],
    # 상자가 이웃과 엉겨 쓸 만한 것이 없다 — 전부 손 상자
    (_SK96, 19): [None] * 22,
    (_SK96, 20): [1, None, "3c", 4, 5, 6, 16, 17, 2, 13, 14, 8, 9, 10, 11, 7, 18, 27,
                  12, None, 19, 22, 20, 21, 28, 30, 31, 29],
    (_SK96, 21): [None, 3, 4, 5, 7, 9, 6, 11, 10, 8, 12, 19, 15, 13, 18, 14, 20, 17,
                  21, 22, None, 26, 25],
    (_SK96, 22): [1, 2, 3, 5, 6, 8, 4, 7, None, 12, 9, None, 13, 14],
    (_SK96, 23): [1, 2, 4, 5, 3, 7, 6, 10, 9, 8, 11, 14, 15, 13, None, 12, 19, 20, 18],
    (_SK96, 24): [None, 1, 4, 2, 8, 5, 7, 10, 6, 14, 15, 11, None, 16],
    (_SK96, 25): [1, 5, 2, 4, 3, 11, 10, 6, 7, 9, None, 8, 12, None, 16],
})
# 좌표는 여백을 걷은 뒤의 쪽 기준이다. 휜 Rhizosolenia 들이 서로 걸쳐 놓여
# 사각형이라 이웃이 비치는 자리가 많다(Plate 3 의 19~27)
MANUAL_BOXES.update({
    (_SK96, 19): {1: (140, 60, 355, 330), 2: (355, 60, 545, 305), 3: (555, 45, 745, 275),
                  4: (295, 285, 465, 480), 5: (505, 240, 700, 475),
                  6: (745, 30, 915, 820), 7: (865, 30, 1095, 365), 8: (1055, 80, 1255, 560),
                  9: (1225, 78, 1340, 255), 10: (132, 340, 355, 1080),
                  11: (365, 488, 575, 780), "12a": (945, 415, 1005, 680),
                  "12b": (1020, 415, 1085, 670), 13: (420, 795, 505, 1070),
                  14: (563, 725, 670, 1100), 15: (652, 505, 800, 1400),
                  16: (812, 740, 935, 1205), 17: (950, 705, 1010, 1035),
                  18: (1035, 690, 1107, 1150), 19: (1125, 608, 1222, 1520),
                  20: (1240, 470, 1355, 1530), 21: (1343, 48, 1460, 1230),
                  22: (178, 1095, 287, 1495), 23: (313, 975, 415, 1505),
                  24: (427, 1132, 521, 1495), 25: (550, 1120, 670, 1503),
                  26: (784, 1115, 993, 1495), 27: (990, 1160, 1120, 1520)},
    (_SK96, 20): {"3a": (470, 28, 588, 390), "3b": (585, 32, 700, 392),
                  15: (1135, 378, 1195, 572), 23: (605, 760, 885, 1465),
                  24: (850, 655, 980, 1052), 25: (728, 1058, 892, 1458),
                  26: (886, 668, 1040, 1207)},
    (_SK96, 21): {1: (112, 42, 495, 425), 2: (495, 55, 808, 365),
                  16: (413, 915, 565, 1060), 23: (108, 1297, 358, 1550),
                  24: (365, 1378, 562, 1550)},
    (_SK96, 22): {10: (468, 645, 1022, 1210), 11: (1000, 960, 1258, 1222),
                  15: (905, 1220, 1122, 1442), 16: (1120, 1178, 1575, 1625)},
    (_SK96, 23): {16: (120, 1083, 400, 1360), 17: (140, 1365, 335, 1560)},
    (_SK96, 24): {3: (835, 45, 1510, 575), 9: (1285, 560, 1568, 860),
                  12: (245, 1280, 552, 1395), 13: (120, 1265, 698, 1635)},
    (_SK96, 25): {13: (655, 1110, 1080, 1535), 14: (978, 990, 1295, 1295),
                  "15a": (1222, 780, 1455, 945), "15b": (1218, 915, 1450, 1110)},
})


# ─── 1984 Gombos (P38 · DSDP 73 ch.16 · 남대서양 케이프 분지 Hole 524 후기 팔레오세) ───
# 스캔 권. 캡션이 도판 아래 같은 쪽에 있다(Plate n = 쪽 502+n · pdf p.8+n). Plate 9 는
# 처트·석회암 박편 사진이라 뺐다. 쪽 머리말과 캡션은 여백으로 걷는다
_G84 = "1984_gombos_dsdp73_cape_basin"
SOURCE[_G84] = {n: (502 + n, 8 + n) for n in range(1, 9)}
for _p, _cap in {9: 0.776, 10: 0.773, 11: 0.754, 12: 0.773, 13: 0.773, 14: 0.764,
                 15: 0.768, 16: 0.768}.items():
    PARAMS[(_G84, _p)] = dict(margin=f"0,0.052,0,{1 - _cap + 0.004:.3f}")
# 저자명은 뗐고 개념 표시(`sensu Schmidt` · `sensu Gombos, 1977`)는 남겼다. 꼴 주석
# (`(fragment)` · `(freak)`)은 뗐다. `Aulacodiscus cf. A. hirtus` 는 약자를 걷어
# `Aulacodiscus cf. hirtus` 로 적었다. Plate 8 의 1~4 `Biddulphia? sp.` 는 OCR 이
# `Biddulphial` 로 깨뜨린 것을 렌더해 읽었다
CAPTIONS[_G84] = {
    1: {k: "Triceratium heibergii" for k in range(1, 13)},
    2: {1: "Trinacria excavata", 2: "Trinacria excavata", 3: "Odontotropis sp.",
        **{k: "Trinacria pileolus" for k in (4, 5, 6, 8)},
        7: "Trinacria cf. inelegans", 9: "Coscinodiscus sp. B",
        **{k: "Pseudopyxilla dubia" for k in (10, 11, 12)}},
    3: {1: "Trinacria regina", 2: "Triceratium imperator", 3: "Triceratium imperator",
        4: "Triceratium glandarium", 5: "Triceratium trisulcum sensu Schmidt"},
    4: {**{k: "Triceratium crenulatum" for k in range(1, 8)},
        8: "Trinacria simulacrum"},
    5: {1: "Coscinodiscus sp. A", 2: "Coscinodiscus sp. A", 3: "Coscinodiscus sp. A",
        **{k: "Hyalodiscus sp. A" for k in (4, 5, 6)},
        **{k: "Trinacria excavata f. tetragona" for k in (7, 8, 9)}},
    6: {**{k: "Fenestrella barbadensis" for k in (1, 2, 3, 4)},
        5: "Actinoptychus wittii", 6: "Actinoptychus wittii",
        7: "Auliscus sp. A", 8: "Aulacodiscus cf. hirtus"},
    7: {**{k: "Hemiaulus incurvus" for k in (1, 2, 3, 4, 5)},
        6: "Hemiaulus inaequilaterus", 7: "Hemiaulus inaequilaterus",
        8: "Hemiaulus subacutus sensu Gombos, 1977",
        9: "Hemiaulus subacutus sensu Gombos, 1977"},
    8: {**{k: "Biddulphia? sp." for k in (1, 2, 3, 4)}, 5: "Huttonia virgata",
        **{k: "Trinacria sp. A" for k in (6, 7, 8)},
        **{k: "Trinacria exsculpta" for k in (9, 10, 11)}},
}
ASSIGN.update({
    (_G84, 9): list(range(1, 13)),
    (_G84, 10): [1, 3, 2, 4, 5, 6, 7, 9, 8, 12, 10, 11],
    (_G84, 11): [1, 2, 3, 5, 4],
    (_G84, 12): [1, 2, 3, 4, 5, 8, 6, 7],
    (_G84, 13): [2, 1, 3, 6, 4, 5, 8, 9, 7],
    (_G84, 14): [1, 2, 4, 3, 5, 7, 6, 8],
    (_G84, 15): [1, 2, 3, 5, 4, 7, 6, 8, 9],
    (_G84, 16): [1, 2, 3, 4, 5, 6, 7, 8, 11, 9, 10],
})


# ─── 1974 Jousé & Kazarina (P38 · DSDP 27 ch.42 · 티모르 해구 Site 262 플라이스토세) ───
# 스캔 권. 캡션은 짝수 쪽, 도판은 다음 홀수 쪽이다(Plate n = 쪽 931+2n · pdf p.6+2n).
# Plate 1~3 은 광학, 4~7 은 전자현미경 사진이다. 쪽 머리말(`PLATE n` 까지)과 쪽 번호는
# 여백으로 걷는다
_JK74 = "1974_jouse_kazarina_dsdp27_timor"
SOURCE[_JK74] = {n: (931 + 2 * n, 6 + 2 * n) for n in range(1, 8)}
for _p, _top in {8: 0.076, 10: 0.074, 12: 0.086, 14: 0.107, 16: 0.099, 18: 0.102,
                 20: 0.090}.items():
    PARAMS[(_JK74, _p)] = dict(margin=f"0,{_top + 0.006:.3f},0,0.065")
# 저자명과 배율·시료는 뗐다. 원문의 오식 둘은 고쳐 적었다 — `erenbergii` → `ehrenbergii`,
# `hialinum` → `hyalinum`(1996 Scherer 의 `Eurosia` 와 같은 처리). `(w.s.m.)` 는 뗐다
CAPTIONS[_JK74] = {
    1: {1: "Actinocyclus ellipticus f. lanceolata",
        2: "Actinocyclus ehrenbergii var. tenella", 3: "Actinocyclus ehrenbergii var. tenella",
        4: "Actinoptychus bipunctatus", 5: "Actinoptychus bipunctatus",
        6: "Actinoptychus undulatus", 7: "Asteromphalus arachne", 8: "Asteromphalus sp.",
        9: "Bacteriastrum hyalinum", 10: "Cyclotella striata",
        11: "Cocconeis pseudomarginata", 12: "Cocconeis sp.", 13: "Planktoniella sol"},
    2: {1: "Coscinodiscus africanus", 2: "Coscinodiscus crenulatus",
        3: "Coscinodiscus domifactus", 4: "Coscinodiscus nodulifer",
        5: "Coscinodiscus nodulifer", 6: "Coscinodiscus nitidus",
        **{k: "Coscinodiscus sp. A" for k in (7, 8, 9)},
        10: "Diploneis bombus", 11: "Diploneis suspecta", 12: "Diploneis sp.",
        13: "Glyphodesmis nancoorense",
        14: "Hemidiscus cuneiformis", 15: "Hemidiscus cuneiformis",
        16: "Nitzschia interrupta", 17: "Nitzschia panduriformis", 18: "Nitzschia marina",
        19: "Pseudoeunotia doliolus"},
    3: {1: "Rhizosolenia alata", 2: "Rhizosolenia bergonii", 3: "Rhizosolenia bergonii",
        4: "Rhizosolenia styliformis", 5: "Rhizosolenia styliformis",
        6: "Rhizosolenia sp.", 7: "Rhizosolenia sp.", 8: "Roperia tesselata",
        9: "Thalassionema nitzschioides", 10: "Thalassionema nitzschioides",
        **{k: "Thalassiosira oestrupii" for k in range(11, 16)},
        16: "Thalassiosira sp. A", 17: "Thalassiosira sp. C",
        18: "Thalassiosira sp. B", 19: "Thalassiosira sp. B"},
    4: {1: "Actinocyclus ellipticus f. lanceolata", 2: "Asteromphalus arachne",
        3: "Asteromphalus aff. robustus", 4: "Asterolampra marylandica",
        5: "Bacteriastrum hyalinum", 6: "Coscinodiscus africanus",
        7: "Coscinodiscus crenulatus var. nodulifer",
        8: "Coscinodiscus crenulatus var. nodulifer",
        9: "Coscinodiscus lineatus",
        **{k: "Coscinodiscus nodulifer" for k in (10, 11, 12)}},
    5: {1: "Coscinodiscus aff. nodulifer", 2: "Coscinodiscus aff. nodulifer",
        3: "Coscinodiscus radiatus", 4: "Coscinodiscus sp. A", 5: "Coscinodiscus sp. A",
        **{k: "Hemidiscus cuneiformis" for k in (6, 7, 8)},
        9: "Navicula oblonga", 10: "Nitzschia interrupta", 11: "Nitzschia interrupta",
        12: "Nitzschia marina"},
    6: {1: "Nitzschia marina", **{k: "Planktoniella sol" for k in (2, 3, 4)},
        5: "Rhizosolenia styliformis", 6: "Roperia tesselata", 7: "Roperia tesselata",
        8: "Roperia tesselata var. ovata",
        **{k: "Thalassionema nitzschioides" for k in (9, 10, 11)},
        12: "Thalassiosira oestrupii"},
    7: {**{k: "Thalassiosira oestrupii" for k in (1, 2, 3)},
        4: "Thalassiosira oestrupii aff. var. plana",
        5: "Thalassiosira oestrupii aff. var. plana",
        **{k: "Thalassiosira sp. A" for k in (6, 7, 8, 9)},
        10: "Thalassiosira sp. C", 11: "Thalassiothrix sp.",
        12: "Triceratium cinnamomeum"},
}
ASSIGN.update({
    (_JK74, 8): [1, 2, 3, 4, 6, 7, 5, 8, 9, 10, 11, 12, 13],
    (_JK74, 10): [1, 3, 2, 4, 6, 5, 7, 8, 11, 13, 9, 10, 12, 19, 18, 14, 16, 17, 15],
    (_JK74, 12): [1, 2, 3, 4, 5, 7, 6, 12, 9, 11, 8, 10, 13, 14, 15, 17, 18, 16, 19],
    (_JK74, 14): list(range(1, 13)),
    (_JK74, 16): [1, 2, 3, 4, None, None, 6, 7, 8, 9, None, 10, 12, 11],
    (_JK74, 18): [1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 10, 11],
    (_JK74, 20): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, 12, 11],
})
# Plate 5 의 5 와 Plate 7 의 10 은 가장자리의 밝은 띠가 따로 잡혀 손으로 잡았다
MANUAL_BOXES.update({
    (_JK74, 16): {5: (555, 455, 912, 780)},
    (_JK74, 20): {10: (105, 1315, 483, 1660)},
})


# ─── 1973 Hajós (P38 · DSDP 13 ch.34.5 · 지중해 플라이스토세·플라이오세 규조) ───
# 스캔 권. 캡션은 홀수 쪽, 도판은 다음 짝수 쪽이다(Plate n = 쪽 951+2n · pdf p.8+2n).
# 쪽 머리말(`PLATE n` 까지)과 쪽 번호는 여백으로 걷는다
_H73 = "1973_hajos_dsdp13_mediterranean"
SOURCE[_H73] = {n: (951 + 2 * n, 8 + 2 * n) for n in range(1, 10)}
for _p, _top in {10: 0.070, 12: 0.067, 14: 0.073, 16: 0.067, 18: 0.065, 20: 0.079,
                 22: 0.080, 24: 0.082, 26: 0.065}.items():
    PARAMS[(_H73, _p)] = dict(margin=f"0,{_top + 0.006:.3f},0,0.070")
# 저자명은 뗐다(변종 사이에 끼인 것까지). **규조가 아닌 그림은 안 실었다** — Plate 1 의
# 1~13(Archaeomonas · 규질편모조 Mesocena·Dictyocha · Hermesinum), Plate 9 의 7·8(Porifera)
# · 13(Cymatiosphaera) · 14~17(Phytolitharia). 원문의 오식은 고쳐 적었다 —
# `Rhososolenia` → `Rhizosolenia` · `fragilaria` → `Fragilaria` · `paralellus` →
# `parallelus` · `oestrupi` → `oestrupii`. `brauni` · `gorjanovichi` · `kutzingii` 는
# 그 시대 철자라 그대로 뒀다
CAPTIONS[_H73] = {
    1: {**{k: "Melosira granulata" for k in (14, 15, 17, 18)},
        16: "Melosira granulata var. angustissima", 19: "Melosira westii",
        20: "Paralia sulcata", 21: "Paralia sulcata", 22: "Cyclotella comta",
        23: "Cyclotella sp.", 24: "Cyclotella sp."},
    2: {1: "Paralia sulcata var. biseriata", 2: "Podosira sp.", 3: "Podosira sp.",
        4: "Hyalodiscus scoticus", 5: "Hyalodiscus sp.", 6: "Stephanopyxis turris",
        7: "Thalassiosira oestrupii", 8: "Thalassiosira oestrupii",
        9: "Thalassiosira decipiens", 10: "Thalassiosira decipiens",
        **{k: "Stephanodiscus astrea" for k in (11, 12, 19)},
        13: "Stephanodiscus astrea var. minutula", 14: "Stephanodiscus astrea var. minutula",
        15: "Coscinodiscus excentricus var. micropora",
        16: "Coscinodiscus excentricus var. micropora",
        17: "Coscinodiscus curvatulus var. macropunctata",
        18: "Coscinodiscus curvatulus var. macropunctata"},
    3: {**{k: "Coscinodiscus oculus-iridis" for k in (1, 2, 5)},
        **{k: "Coscinodiscus excentricus" for k in (3, 4, 10)},
        6: "Coscinodiscus nitidus", 7: "Coscinodiscus marginatus",
        8: "Coscinodiscus hustedtii", 9: "Coscinodiscus hustedtii"},
    4: {**{k: "Coscinodiscus excentricus" for k in (1, 2, 4)},
        3: "Coscinodiscus kutzingii", 5: "Coscinodiscus kutzingii",
        6: "Coscinodiscus divisus", 7: "Coscinodiscus divisus",
        8: "Coscinodiscus curvatulus var. arcuata", 9: "Coscinodiscus curvatulus var. arcuata",
        10: "Stictodiscus parallelus var. balearica", 11: "Actinoptychus reinholdii"},
    5: {1: "Asteromphalus robustus", 2: "Actinoptychus senarius", 3: "Actinoptychus senarius",
        **{k: "Actinocyclus octonarius var. crassa" for k in (4, 5, 10)},
        6: "Actinocyclus octonarius var. minuta",
        7: "Actinocyclus octonarius var. tenella", 9: "Actinocyclus octonarius var. tenella",
        8: "Actinocyclus octonarius"},
    6: {1: "Rhizosolenia sp. IV", 2: "Bacteriastrum comosum",
        3: "Chaetoceros sp. VI", 4: "Chaetoceros sp. VI", 5: "Chaetoceros gastridium",
        6: "Triceratium balearicum var. biquadrata",
        7: "Grammatophora undulata", 8: "Grammatophora undulata",
        9: "Grammatophora oceanica var. macilenta", 11: "Grammatophora oceanica var. macilenta",
        10: "Grammatophora angulosa var. islandica", 12: "Grammatophora sp. I",
        13: "Sceptroneis caducea",
        **{k: "Fragilaria inflata var. istvanffyi" for k in (14, 15, 16)},
        17: "Asterionella sp.", 18: "Plagiogramma staurophorum"},
    7: {1: "Dimerogramma marinum", 2: "Thalassionema nitzschioides",
        3: "Fragilaria hirosakiensis", 4: "Campylosira sp.", 5: "Cocconeis scutellum",
        6: "Cocconeis sp. I", 7: "Rhaphoneis surirella", 8: "Cocconeis britannica",
        9: "Cocconeis ornata var. signata", 10: "Cocconeis costata",
        11: "Cocconeis pediculus", 12: "Cocconeis scutellum",
        13: "Achnanthes fimbriata", 14: "Achnanthes brevipes",
        **{k: "Mastogloia sp. II" for k in (15, 16, 17, 18)}},
    8: {**{k: "Mastogloia brauni" for k in (1, 2, 5)},
        3: "Mastogloia sp. II", 4: "Mastogloia sp. II",
        6: "Diploneis gorjanovichi", 7: "Diploneis ovalis", 8: "Diploneis bombus",
        9: "Diploneis notabilis", 10: "Navicula comoides", 11: "Navicula pseudotuscula",
        12: "Navicula impercepta", 13: "Denticula hustedtii", 14: "Denticula hustedtii",
        15: "Amphora minuta var. interrupta", 16: "Pinnularia eburnea",
        17: "Amphora holsatica", 18: "Navicula humerosa"},
    9: {1: "Epithemia zebra var. saxonica", 2: "Amphora sp.",
        3: "Rhopalodia gibba var. ventricosa", 4: "Epithemia sorex",
        5: "Epithemia turgida", 6: "Rhopalodia gibba", 9: "Pseudoeunotia doliolus",
        10: "Fragilariopsis pliocena", 11: "Nitzschia granulata",
        12: "Campylodiscus clypeus var. bicostata"},
}
ASSIGN.update({
    (_H73, 10): [None] * 13 + [14, 15, 16, 17, 19, 18, 20, 21, 23, 24, 22],
    (_H73, 12): [1, 2, 3, 4, 7, 8, 5, 6, 9, 10, 14, 11, 12, 13, 19, 15, 16, 17, 18],
    (_H73, 14): [1, 2, 3, 5, 6, 4, 7, 8, 10, 9],
    (_H73, 16): [1, 2, 4, 3, 5, 6, 8, 7, 9, 10, 11],
    (_H73, 18): [1, 2, 3, 4, 5, 7, 6, 10, 8, 9],
    (_H73, 20): [1, 2, 3, 4, 5, 6, 8, 9, 7, 10, 11, 12, 13, 15, 14, 16, 17, 18],
    (_H73, 22): [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 10, 14, 15, 16, 17, 18, 13],
    (_H73, 24): [1, 2, 3, 4, 5, 8, 9, 6, 7, 11, 12, 18, 10, 17, 15, 16, 13, 14],
    (_H73, 26): [1, 2, 3, 4, 5, 6, None, 9, 10, None, 11, None, None, None, None, 12,
                 None, None],
})
# 1980 Bukry (DSDP 51–53 ch.18, 북서대서양 Hole 417A) — 스캔. 캡션 한 쪽(p.4) · 도판 한 쪽(p.5).
# 도판 하나에 규조(1~10) · 해면 골편(11~17·21) · 기원 모를 미화석(18~20)이 섞여 있다 —
# **규조 1~10 만 자른다.** 저자명·시료는 뺐다. `Liostephania spp.` 는 `sp.` 로(한 그림이 한 개체),
# `Melosira sp. cf. M. sulcata coronata` 는 `Melosira cf. sulcata` 로 — 계급 없는 셋째 이름은
# 파서가 못 읽는다. `Melosira sp. or Pseudopodosira sp.` 는 두 속 사이에서 못 정한 것이라
# `?Melosira sp.` 로 적었다(316 Winsborough 선례)
_BU80 = "1980_bukry_dsdp51_northwest_atlantic"
SOURCE[_BU80] = {1: (4, 5)}
CAPTIONS[_BU80] = {
    1: {1: "Arachnoidiscus sp.", **{k: "Liostephania sp." for k in (2, 3, 4)},
        5: "Melosira cf. sulcata", 6: "Melosira concentrica", 7: "?Melosira sp.",
        8: "Pyrgupyxis sp.", 9: "Trinacria sp.", 10: "Xanthiopyxis oblonga"},
}
PARAMS[(_BU80, 5)] = dict(margin="0.03,0.05,0.03,0.06")
# 상자 1·2 는 그림 1·4. 그림 2(옅은 타일)는 상자가 조각으로 갈려 손 상자로.
# 11~17·21(해면 골편)·18~20(기원 모를 미화석)은 자르지 않는다
ASSIGN[(_BU80, 5)] = [1, 4, None, None, None, None, 3, 5, 8, 9, 10, 6, None, None, None,
                      None, None, 7, None, None, None, None, None, None, None]
MANUAL_BOXES[(_BU80, 5)] = {2: (612, 135, 962, 483)}

# 1984 Fenner (DSDP 75 ch.49, 남대서양·적도 태평양·인도양 에오세 중기~올리고세 부유 규조) —
# 디지털 낱장, 캡션이 도판 아래 같은 쪽(p.26·27 = Plate 1·2). 저자명·시료·표본 번호는 뺐다.
# `Trochosira? sp.` 는 원문 자리 그대로(OCR `Trochosiral` 을 렌더해 읽었다)
_FE84 = "1984_fenner_dsdp75_paleogene_planktonic"
SOURCE[_FE84] = {1: (26, 26), 2: (27, 27)}
CAPTIONS[_FE84] = {
    1: {1: "Cestodiscus pulchellus", 2: "Cestodiscus pulchellus", 3: "Cestodiscus parmula",
        4: "Cestodiscus aff. trochus", 5: "Trochosira? sp.",
        **{k: "Cestodiscus stokesianus" for k in (6, 7, 8)}},
    2: {**{k: "Actinocyclus ehrenbergii var. tenella" for k in (1, 2, 3)},
        4: "Paralia sp.", 5: "Genus et species indet. 2", 6: "Rutilaria sp.",
        7: "Triceratium sp. 1", 8: "Genus et species indet. 1"},
}
# 캡션이 도판 바로 아래에 붙어 있어 아래 여백을 캡션 첫 줄 위에서 끊는다.
# Plate 2 의 5(반달꼴)는 상자 안에 그림 4 가 들어온다 — 사각형으로는 못 가른다
PARAMS.update({(_FE84, pg): dict(margin="0.03,0.06,0.03,0.232") for pg in (26, 27)})
ASSIGN.update({
    (_FE84, 26): [1, 2, 4, 3, 5, 6, 7, 8],
    (_FE84, 27): [1, 2, 5, 4, 6, 3, 8, 7],
})

# 1990 Kaczmarska & Ehrman (ODP 116 ch.20, 벵골 선상지 끝) — 디지털 낱장, 캡션이 도판 아래
# 같은 쪽(p.4·5 = Plate 1·2). 황철석으로 바뀐 규조 각의 SEM·광학 사진. Plate 1 은 넷 다
# *Triceratium favus* 한 종의 세부다. Plate 2 의 1·7(원소 스펙트럼)과 5·6(해면 골편)은 뺐다
_KE90 = "1990_kaczmarska_ehrman_odp116_bengal_fan"
SOURCE[_KE90] = {1: (4, 4), 2: (5, 5)}
CAPTIONS[_KE90] = {
    1: {k: "Triceratium favus" for k in (1, 2, 3, 4)},
    2: {2: "Coscinodiscus radiatus", 3: "Thalassiosira oestrupii var. venrickae",
        4: "Ethmodiscus sp.", 8: "Triceratium favus"},
}
PARAMS.update({(_KE90, pg): dict(margin="0.03,0.06,0.03,0.2") for pg in (4, 5)})
ASSIGN.update({
    (_KE90, 4): [1, 2, 3, 4, None, None, None],
    # 1·7(스펙트럼)과 5·6(해면 골편)은 뺀다
    (_KE90, 5): [None, None, None, 2, 3, 4, None, None, 8, None, None],
})

# 1996 Burckle (ODP 150 ch.2, 뉴저지 대륙 주변부) — 디지털 낱장, 캡션이 도판 아래 같은 쪽
# (p.18·19 = Plate 1·2). 저자명·시료는 뺐다. Plate 1 의 8 은 한 번호에 왼쪽
# (*D. novaecaesaraea*) · 오른쪽(*D. penelliptica*) 두 개체라 8a·8b 로 갈랐다.
# `novaecaesaraea` 는 인쇄가 뭉개진 것을 렌더해 읽었다
_BK96 = "1996_burckle_odp150_new_jersey"
SOURCE[_BK96] = {1: (18, 18), 2: (19, 19)}
CAPTIONS[_BK96] = {
    1: {**{k: "Delphineis novaecaesaraea" for k in (1, 3, 5, 6, "8a")},
        **{k: "Delphineis penelliptica" for k in (2, 4, "8b")},
        7: "Coscinodiscus temperei var. delicata", 9: "Actinocyclus ingens",
        10: "Actinoptychus undulatus", 11: "Actinocyclus tenellus",
        12: "Thalassiosira cf. eccentrica"},
    2: {1: "Coscinodiscus temperei var. delicata",
        2: "Denticulopsis punctata var. hustedtii", 3: "Denticulopsis punctata var. hustedtii",
        4: "Denticulopsis lauta", 5: "Denticulopsis hustedtii",
        6: "Stephanogonia actinoptychus", 7: "Actinocyclus ingens", 8: "Azpeitia endoi",
        9: "Actinocyclus ellipticus", 10: "Rhizosolenia miocenica", 11: "Melosira westii",
        12: "Coscinodiscus lewisianus", 13: "Thalassiosira grunowii",
        14: "Coscinodiscus marginatus"},
}
PARAMS.update({(_BK96, pg): dict(margin="0.03,0.04,0.03,0.15") for pg in (18, 19)})
ASSIGN.update({
    # 상자 9 는 그림 8 의 두 개체(왼쪽 8a · 오른쪽 8b)라 손 상자로 가른다
    (_BK96, 18): [2, 3, 5, 6, 1, 4, 7, 9, None, 10, 12, 11],
    (_BK96, 19): [2, 3, 4, 5, 1, 6, 8, 7, 9, 10, 11, 12, 13, 14],
})
MANUAL_BOXES[(_BK96, 18)] = {"8a": (576, 830, 790, 1085), "8b": (770, 793, 976, 1085)}
# 1996 Koç & Scherer (ODP 151 ch.4, 아이슬란드해 Site 907) — 디지털 낱장, 캡션이 도판 아래
# 같은 쪽(p.12~14 = Plate 1~3). 모두 SEM. 저자명·시료·꼴 설명은 뺐다
_KS96 = "1996_koc_scherer_odp151_iceland_sea"
SOURCE[_KS96] = {n: (11 + n, 11 + n) for n in range(1, 4)}
CAPTIONS[_KS96] = {
    1: {1: "Thalassiothrix miocenica", 2: "Thalassiosira nidulus",
        3: "Nitzschia pseudocylindrica", 4: "Proboscia barboi",
        5: "Stephanogonia hanzawae", 6: "Stephanogonia hanzawae",
        7: "Thalassionema lineatum", 8: "Coscinodiscus norwegicus", 9: "Coscinodiscus norwegicus"},
    2: {1: "Denticulopsis hustedtii", 2: "Denticulopsis hustedtii",
        3: "Denticulopsis praedimorpha", 4: "Cymatosira biharensis",
        5: "Ikebea tenuis", 6: "Ikebea tenuis", 7: "Thalassiosira grunowii",
        8: "Thalassiosira yabei", 9: "Actinocyclus ingens"},
    3: {1: "Proboscia praebarboi", 2: "Proboscia praebarboi", 3: "Rhaphoneis ossiformis",
        4: "Synedra pulchella", 5: "Synedra pulchella", 6: "Nitzschia donahuensis",
        7: "Rhizosolenia norwegica", 8: "Rhizosolenia norwegica", 9: "Rhizosolenia miocenica"},
}
PARAMS.update({
    (_KS96, 12): dict(margin="0.03,0.05,0.03,0.25"),
    (_KS96, 13): dict(margin="0.03,0.05,0.03,0.22"),
    (_KS96, 14): dict(margin="0.03,0.05,0.03,0.22"),
})
ASSIGN.update({
    (_KS96, 12): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, None, None, None, None],
    (_KS96, 13): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, None, None, None, None, None, None, None, None, None, None, None],
    (_KS96, 14): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, None, None, None, None, None, None, None, None, None],
})

# 1993 Lange & Berger (ODP 130 ch.30, 서적도 태평양 온통자바 Hole 806B) — 디지털 낱장,
# 캡션이 도판 아래 같은 쪽(p.13~15 = Plate 1~3). Plate 1·2 는 광학, Plate 3 은 SEM.
# 저자명·시료·꼴 설명은 뺐다. 변종 이름 `var. oestrupii` 는 원문대로 남겼다
_LB93 = "1993_lange_berger_odp130_ontong_java"
SOURCE[_LB93] = {n: (12 + n, 12 + n) for n in range(1, 4)}
CAPTIONS[_LB93] = {
    1: {**{k: "Azpeitia nodulifera" for k in (1, 2, 3)},
        **{k: "Roperia tesselata" for k in (4, 5, 6)},
        7: "Hemidiscus cuneiformis", 8: "Hemidiscus cuneiformis"},
    2: {1: "Thalassiosira leptopus", 2: "Azpeitia africana",
        3: "Thalassiosira oestrupii var. oestrupii", 4: "Rhizosolenia bergonii",
        5: "Thalassiosira oestrupii var. venrickae", 6: "Azpeitia neocrenulata",
        7: "Azpeitia sp.", 8: "Nitzschia marina", 9: "Ethmodiscus gazellae"},
    3: {1: "Azpeitia nodulifera", 2: "Azpeitia neocrenulata",
        3: "Thalassionema nitzschioides var. parva", 4: "Thalassiothrix sp.",
        5: "Azpeitia africana", 6: "Azpeitia sp."},
}
PARAMS.update({
    (_LB93, 13): dict(margin="0.03,0.05,0.03,0.2"),
    (_LB93, 14): dict(margin="0.03,0.05,0.03,0.2"),
    (_LB93, 15): dict(margin="0.03,0.05,0.03,0.2"),
})
ASSIGN.update({
    (_LB93, 13): [1, 2, 3, 4, 5, 6, 7, 8, None, None, None, None],
    (_LB93, 14): [1, 2, 3, 4, 5, 7, 8, 9, 6, None, None, None, None, None, None, None, None, None, None],
    (_LB93, 15): [1, 2, 3, 4, 5, 6, None, None, None, None, None, None, None, None],
})

# 1989 Baldauf & Monjanel (ODP 105 ch.20, 래브라도해 올리고세 DSDP 112·ODP 647A) — 디지털
# 낱장, 검은 바탕 사진에 캡션이 도판 아래 같은 쪽(p.22~25 = Plate 1~4). 저자명·시료·크기는 뺐다.
# **속명 오식은 같은 논문이 다른 자리에서 바로 쓴 철자로 맞췄다**(283 선례) —
# `Trincarica`·`Trinacraia`→`Trinacria`(본문 12번) · `Screptroneis`→`Sceptroneis`(Plate 3 의 8) ·
# 종소명 `polycystinorium`→`polycystinorum`(본문 3번) · `unguiulatum`→`unguiculatum`(본문).
# OCR 이 깬 `Triceratium cf. concfeco/ww` 는 본문의 `Triceratium cf. condecorum` 이다
_BM89 = "1989_baldauf_monjanel_odp105_labrador_oligocene"
SOURCE[_BM89] = {n: (21 + n, 21 + n) for n in range(1, 5)}
CAPTIONS[_BM89] = {
    1: {1: "Cestodiscus robustus", 2: "Cestodiscus sp. 9", 5: "Cestodiscus sp. 9",
        3: "Triceratium groningensis", 4: "Cestodiscus sp. 3", 6: "Craspedodiscus sp. 1",
        7: "Actinoptychus senarius", 8: "Triceratium sp. 2", 9: "Triceratium cf. megapora",
        10: "Trinacria sp. 1", 11: "Coscinodiscus lewisianus", 12: "Triceratium sp. 1",
        13: "Stephanogonia sp. 2", 14: "Trinacria excavata"},
    2: {1: "Stephanogonia sp. 1", 2: "Azpeitia oligocenica", 13: "Azpeitia oligocenica",
        3: "Coscinodiscus marginatus", 4: "Stephanopyxis cf. superba",
        5: "Coscinodiscus argus", 6: "Cestodiscus pulchellus", 7: "Cestodiscus sp. 8",
        8: "Coscinodiscus sp. 3", 9: "Cestodiscus sp. 9", 10: "Pseudorocella barbadensis",
        11: "Stephanopyxis turris group", 19: "Stephanopyxis turris group",
        12: "Azpeitia voluta", **{k: "Hemiaulus polycystinorum" for k in (14, 15, 16, 17)},
        18: "Azpeitia tuberculata var. atlantica"},
    3: {1: "Triceratium unguiculatum", 2: "Coscinodiscus obscurus",
        3: "Asterolampra schmidtii", 4: "Sceptroneis grunowii",
        5: "Stephanopyxis marginata", 6: "Triceratium cf. condecorum",
        7: "Stephanogonia sp. 2", 8: "Sceptroneis humunica", 9: "Stephanopyxis grunowii",
        10: "Stephanopyxis sp. 3", 11: "Hemiaulus sp. 3", 12: "Hemiaulus sp. 1",
        13: "Hemiaulus taurus", 14: "Thalassiosira leptopus"},
    4: {1: "Cestodiscus sp. 10", 2: "Thalassiosira aff. irregulata", 3: "Hemiaulus sp. 4",
        4: "Hemiaulus crenulatus", 5: "Genus and species indet. 10",
        6: "Pseudotriceratium chenevieri", 7: "Hemiaulus porteus", 8: "Sceptroneis tenue",
        9: "Pyxilla gracilis", 10: "Pyxilla gracilis", 11: "Rhizosolenia oligocaenica",
        12: "Hemiaulus kittonii", 13: "Hemiaulus sp. 2", 14: "Hemiaulus sp. 1"},
}
# 검은 바탕 한 판이라 상자가 판 전체로 잡힌다 — 273 처럼 그림마다 손 상자다(ASSIGN 은
# 전부 None). 초점·겹침으로 두 장인데 번호가 하나인 자리(Plate 1 의 6·9·12·13 · Plate 2 의 6 ·
# Plate 3 의 5)는 한 상자로 묶었다
PARAMS.update({
    (_BM89, 22): dict(margin="0.03,0.05,0.03,0.2"),
    (_BM89, 23): dict(margin="0.03,0.05,0.03,0.2"),
    (_BM89, 24): dict(margin="0.03,0.05,0.03,0.2"),
    (_BM89, 25): dict(margin="0.03,0.05,0.03,0.2"),
})
ASSIGN.update({
    (_BM89, 22): [None, None, None, None, None, None],
    (_BM89, 23): [None, None, None, None, None, None],
    (_BM89, 24): [None, None, None],
    (_BM89, 25): [None, None, None, None],
})
MANUAL_BOXES.update({
    (_BM89, 22): {1: (115, 181, 451, 481), 2: (467, 181, 791, 481), 3: (801, 181, 1151, 481), 4: (1167, 167, 1467, 507), 5: (111, 511, 451, 851), 6: (481, 511, 1201, 831), 7: (1211, 535, 1467, 851), 8: (107, 875, 481, 1191), 9: (487, 881, 951, 1121), 10: (931, 871, 1251, 1191), 11: (1271, 867, 1491, 1221), 12: (111, 1235, 561, 1561), 13: (545, 1141, 1111, 1571), 14: (1131, 1201, 1461, 1571)},
    (_BM89, 23): {1: (56, 181, 342, 391), 2: (342, 141, 722, 461), 3: (742, 141, 1062, 451), 4: (1082, 141, 1448, 471), 5: (56, 471, 412, 761), 6: (412, 521, 712, 971), 7: (722, 471, 1102, 811), 8: (1102, 481, 1448, 801), 9: (56, 781, 412, 1121), 10: (402, 1001, 542, 1141), 11: (588, 1031, 772, 1231), 12: (742, 831, 1112, 1151), 13: (1102, 831, 1448, 1191), 14: (62, 1135, 272, 1511), 15: (272, 1171, 502, 1511), 16: (502, 1211, 622, 1511), 17: (642, 1271, 842, 1511), 18: (862, 1141, 1242, 1511), 19: (1242, 1181, 1442, 1511)},
    (_BM89, 24): {1: (136, 181, 442, 491), 2: (462, 151, 862, 501), 3: (892, 151, 1322, 501), 4: (1332, 201, 1442, 651), 5: (122, 501, 452, 1061), 6: (522, 581, 912, 791), 7: (1022, 541, 1332, 821), 8: (1352, 691, 1452, 971), 9: (542, 851, 1052, 1131), 10: (1088, 891, 1332, 1101), 11: (142, 1131, 342, 1511), 12: (402, 1147, 612, 1511), 13: (682, 1191, 1112, 1511), 14: (1142, 1181, 1442, 1511)},
    (_BM89, 25): {1: (62, 171, 382, 491), 2: (412, 171, 682, 601), 3: (812, 171, 1062, 551), 4: (1108, 181, 1428, 521), 5: (82, 541, 342, 781), 6: (512, 471, 942, 841), 7: (1112, 571, 1402, 971), 8: (72, 847, 172, 1481), 9: (188, 851, 376, 1481), 10: (402, 831, 552, 1481), 11: (562, 851, 742, 1481), 12: (802, 851, 952, 1481), 13: (972, 951, 1262, 1481), 14: (1262, 1051, 1432, 1481)},
})

# 1989 Monjanel & Baldauf (ODP 105 ch.19, 배핀만·래브라도해 Site 645·646) — 디지털 낱장,
# 검은 바탕 사진에 캡션이 도판 아래 같은 쪽(p.15~18 = Plate 1~4). 저자명·시료·크기는 뺐다
_MB89 = "1989_monjanel_baldauf_odp105_baffin_labrador"
SOURCE[_MB89] = {n: (14 + n, 14 + n) for n in range(1, 5)}
CAPTIONS[_MB89] = {
    1: {1: "Thalassiosira grunowii", 2: "Thalassiosira trifulta", 5: "Thalassiosira trifulta",
        3: "Thalassiosira yabei", 4: "Thalassiosira oestrupii", 8: "Thalassiosira oestrupii",
        6: "Thalassiosira nordenskioeldii", 7: "Thalassiosira sp."},
    2: {1: "Actinocyclus oculatus", 2: "Actinocyclus oculatus", 3: "Actinocyclus ellipticus",
        4: "Cosmiodiscus insignis", 8: "Cosmiodiscus insignis", 5: "Coscinodiscus marginatus",
        6: "Actinocyclus tenellus", 7: "Actinoptychus senarius",
        9: "Chaetoceros diadema", 10: "Chaetoceros diadema"},
    3: {1: "Rhizosolenia curvirostris", 2: "Rhizosolenia barboi", 3: "Nitzschia grunowii",
        4: "Nitzschia reinholdii", 5: "Pseudoeunotia doliolus", 6: "Nitzschia marina",
        7: "Rhizosolenia hebetata", 8: "Rhizosolenia hebetata", 9: "Asteromphalus robustus",
        10: "Denticulopsis hustedtii", 11: "Denticulopsis hustedtii",
        12: "Denticulopsis seminae", 13: "Stephanopyxis horridus"},
    4: {1: "Stellarima microtrias", 2: "Thalassiosira usatchevii",
        3: "Thalassiosira zabelinae", 4: "Stephanogonia sp. 1"},
}
# 검은 바탕 한 판이라 그림마다 손 상자다(ASSIGN 은 전부 None). 두 장인데 번호가 하나인
# 자리(Plate 1 의 2·3·7 · Plate 3 의 13 · Plate 4 의 1~4)는 한 상자로 묶었다
PARAMS.update({
    (_MB89, 15): dict(margin="0.03,0.05,0.03,0.2"),
    (_MB89, 16): dict(margin="0.03,0.05,0.03,0.2"),
    (_MB89, 17): dict(margin="0.03,0.05,0.03,0.2"),
    (_MB89, 18): dict(margin="0.03,0.05,0.03,0.2"),
})
ASSIGN.update({
    (_MB89, 15): [None, None, None, None, None, None],
    (_MB89, 16): [None, None, None, None],
    (_MB89, 17): [None, None],
    (_MB89, 18): [None, None, None, None, None, None],
})
MANUAL_BOXES.update({
    (_MB89, 15): {1: (101, 160, 481, 540), 2: (541, 160, 1391, 620), 3: (91, 610, 711, 1000), 4: (411, 1080, 591, 1250), 5: (791, 640, 1401, 1230), 6: (91, 1210, 421, 1530), 7: (611, 1230, 1041, 1530), 8: (1171, 1300, 1391, 1500)},
    (_MB89, 16): {1: (161, 91, 421, 321), 2: (611, 111, 801, 291), 3: (871, 91, 1081, 631), 4: (1131, 111, 1451, 391), 5: (241, 291, 761, 811), 6: (1161, 481, 1451, 791), 7: (151, 811, 551, 1191), 8: (751, 681, 1211, 1141), 9: (521, 1101, 901, 1451), 10: (1151, 1021, 1441, 1451)},
    (_MB89, 17): {1: (81, 130, 521, 790), 2: (271, 290, 431, 900), 3: (511, 330, 587, 790), 4: (651, 100, 761, 770), 5: (791, 110, 881, 820), 6: (941, 100, 1011, 1070), 7: (1051, 250, 1151, 1110), 8: (1181, 120, 1391, 1090), 9: (481, 810, 831, 1170), 10: (91, 930, 191, 1500), 11: (241, 1090, 341, 1490), 12: (411, 1120, 501, 1490), 13: (741, 1120, 1391, 1500)},
    (_MB89, 18): {1: (161, 160, 821, 990), 2: (851, 160, 1455, 1070), 3: (131, 1050, 841, 1570), 4: (911, 1200, 1455, 1570)},
})

# 1984 Sancetta (DSDP 75 ch.15, 벵겔라 해류 Site 532) — 스캔 낱장, 캡션이 도판 아래 같은 쪽
# (p.6~8 = Plate 1~3). 모두 SEM. Plate 2·3 은 *Stephanopyxis apiculata*·*Actinoptychus
# senarius* 의 부분 확대 — 종을 원문이 적었으므로 그 종 이름으로 넣는다. 배율은 뺐다
_SA84 = "1984_sancetta_dsdp75_benguela"
SOURCE[_SA84] = {n: (5 + n, 5 + n) for n in range(1, 4)}
CAPTIONS[_SA84] = {
    1: {1: "Thalassiosira eccentrica", 2: "Rhizosolenia barboi",
        **{k: "Stephanopyxis apiculata" for k in range(3, 8)}},
    2: {k: "Stephanopyxis apiculata" for k in range(1, 5)},
    3: {k: "Actinoptychus senarius" for k in range(1, 5)},
}
PARAMS.update({
    (_SA84, 6): dict(margin="0.03,0.05,0.03,0.1"),
    (_SA84, 7): dict(margin="0.03,0.05,0.03,0.2"),
    (_SA84, 8): dict(margin="0.03,0.05,0.03,0.2"),
})
ASSIGN.update({
    (_SA84, 6): [1, 2, None, 3, 4, 5, None, None, None, 6, 7, None, None, None, None, None, None, None, None, None],
    (_SA84, 7): [1, 2, None, None, 3, 4, None, None, None, None],
    (_SA84, 8): [1, 2, None, None, 3, 4, None, None, None, None],
})

# 1984 Gombos (DSDP 73 ch.15, 남대서양 중앙 Hole 520) — 스캔 낱장, 캡션이 도판 아래 같은 쪽.
# **Plate 1(p.6) 만 넣었다** — Plate 2·3 은 *Ethmodiscus rex* 조각이 쌓인 연니의 시야
# (퇴적물 사진)라 개체가 아니다. 크롭 표시 `1984gom` 은 같은 권 ch.16(1984 Gombos 케이프 분지)이
# 쓴다 — `1984gsa` 로 비켰다
_GO84a = "1984_gombos_dsdp73_south_atlantic"
CROP_TAG[_GO84a] = "1984gsa"
SOURCE[_GO84a] = {1: (6, 6)}
CAPTIONS[_GO84a] = {
    1: {**{k: "Coscinodiscus vetustissimus var. javanica" for k in (1, 2, 3, 4, 8)},
        5: "Hemidiscus cuneiformis", 6: "Asteromphalus arachne",
        7: "Triceratium cinnamomeum", 9: "Actinocyclus ellipticus",
        10: "Neobrunia mirabilis"},
}
# Plate 1 의 10(*Neobrunia mirabilis* 껍질 조각들의 시야)은 조각이라 안 잘랐다(313 Barron 1980 선례)
UNCROPPED[(_GO84a, 6, 10)] = "Neobrunia mirabilis 껍질 조각이 흩어진 시야(원문 \"fragments of valves\") — 조각은 안 넣는다"
PARAMS.update({
    (_GO84a, 6): dict(margin="0.03,0.05,0.03,0.2"),
})
ASSIGN.update({
    (_GO84a, 6): [1, 2, 3, 4, 7, 8, 5, 6, 9, None, None, None],
})

# 1982 Martini (DSDP 60 ch.29, 필리핀해 Leg 59·60) — 스캔 낱장, 캡션이 도판 아래 같은 쪽.
# **규조는 Plate 1·2(p.7·8) 뿐이다** — Plate 3 은 규질편모조·내골격 와편모조·방산충,
# Plate 4 는 해면 골편이라 뺐다. 배율·시료는 뺐다. `Wallichi` 는 종소명이라 소문자로
_MA82 = "1982_martini_dsdp60_philippine_sea"
SOURCE[_MA82] = {1: (7, 7), 2: (8, 8)}
CAPTIONS[_MA82] = {
    1: {1: "Ethmodiscus rex", 2: "Ethmodiscus rex", 3: "Ethmodiscus rex",
        4: "Nitzschia cf. bicapitata", 5: "Nitzschia sp.", 6: "Nitzschia bicapitata",
        7: "Asterolampra marylandica"},
    2: {1: "Hemidiscus cuneiformis", 2: "Thalassiosira leptopus", 3: "Asteromphalus hookeri",
        4: "Coscinodiscus africanus", 5: "Thalassionema sp.", 6: "Asteromphalus cf. brookei",
        7: "Thalassiosira sp.", 8: "Pseudotriceratium wallichi"},
}
# Plate 2 의 3·4·6·8 은 옅은 회색 바탕이라 조각으로 갈려 손 상자다
PARAMS.update({
    (_MA82, 7): dict(margin="0.03,0.05,0.03,0.18"),
    (_MA82, 8): dict(margin="0.03,0.05,0.03,0.18"),
})
ASSIGN.update({
    (_MA82, 7): [1, 2, 4, 3, 5, 6, 7, None, None, None, None, None, None, None, None, None, None],
    (_MA82, 8): [1, 2, 5, None, None, None, None, None, 7, None, None, None, None, None, None, None, None, None, None, None, None],
})
MANUAL_BOXES.update({
    (_MA82, 8): {3: (107, 713, 580, 1149), 4: (618, 713, 1089, 1147), 6: (111, 1158, 547, 1509), 8: (1058, 1153, 1484, 1509)},
})

# 1978 Schrader & Gersonde (DSDP 42A ch.34, 메시니안 말 지중해 기수·담수 환경) — 스캔,
# 캡션이 짝수 쪽 · 도판이 홀수 쪽(p.10/11 · 12/13 · 14/15 = Plate 1~3). 저자명·시료·배율은 뺐다.
# `Cycylotella` 는 같은 쪽의 `Cyclotella` 로 맞췄다(283 선례). `Mastogloia (?) sp.` 는 `?` 를
# 원문 자리(속 뒤)에 붙여 `Mastogloia? sp.` 로 적었다. Plate 2 의 24 는 *Asterionella japonica*
# 로 꽉 찬 배설 알갱이(fecal pellet) — 개체가 아니라 안 잘랐다. 크롭 표시 `1978sch` 는
# 1978 Schrader 흑해가 쓴다 — `1978sge` 로 비켰다
_SG78 = "1978_schrader_gersonde_dsdp42a_messinian"
CROP_TAG[_SG78] = "1978sge"
SOURCE[_SG78] = {1: (10, 11), 2: (12, 13), 3: (14, 15)}
CAPTIONS[_SG78] = {
    1: {**{k: "Cyclotella striata" for k in (1, 2, 3)},
        4: "Cyclotella comensis", 5: "Cyclotella comensis",
        **{k: "Cyclotella aff. meneghiniana" for k in (6, 7, 8, 33)},
        **{k: "Cyclotella aff. kuetzingiana" for k in range(9, 17)},
        17: "Melosira cf. dickei", 18: "Melosira cf. dickei",
        **{k: "Melosira dubia" for k in range(19, 23)},
        23: "Melosira granulata",
        **{k: "Thalassiosira sp. a" for k in range(24, 29)},
        **{k: "Stephanodiscus astraea" for k in range(29, 33)}},
    2: {1: "Mastogloia? sp.", 2: "Mastogloia? sp.",
        **{k: "Asterionella japonica" for k in range(3, 8)},
        **{k: "Stephanodiscus astraea" for k in range(8, 13)},
        **{k: "Thalassiosira sp. d" for k in range(13, 19)},
        **{k: "Synedra indica" for k in range(19, 24)},
        24: "Asterionella japonica"},
    3: {**{k: "Thalassiosira visurgis" for k in range(1, 5)},
        **{k: "Mastogloia brauni" for k in (5, 6, 7, 8, 9, 10, 11, 17, 18)},
        **{k: "Mastogloia sp. a" for k in range(12, 17)},
        19: "Mastogloia aff. brauni", 20: "Mastogloia aff. brauni",
        21: "Mastogloia elliptica", 22: "Mastogloia elliptica",
        23: "Mastogloia smithi", 24: "Mastogloia smithi",
        25: "Mastogloia sp. b", 26: "Synedra indica", 27: "Opephora martyi"},
}
UNCROPPED[(_SG78, 13, 24)] = "Asterionella japonica 로 꽉 찬 배설 알갱이 — 개체가 아니다"
# Plate 2 의 4 는 옅은 회색 바탕이라 조각으로 갈려 손 상자다
PARAMS.update({
    (_SG78, 11): dict(margin="0.03,0.05,0.03,0.05"),
    (_SG78, 13): dict(margin="0.03,0.05,0.03,0.05"),
    (_SG78, 15): dict(margin="0.03,0.05,0.03,0.05"),
})
ASSIGN.update({
    (_SG78, 11): [1, 2, 3, 4, 5, 9, 10, 6, 7, 8, 11, 12, 15, 16, 17, 18, 13, 14, 19, 20, 21, 22, 23, 27, 28, 26, 24, 25, 31, 32, 33, 29, 30],
    (_SG78, 13): [1, 2, 3, None, 5, 6, 7, None, 12, 10, 11, 9, 8, 13, 14, 15, 16, 17, 18, None, 19, 20, 21, 22, 23],
    (_SG78, 15): [1, 2, 3, 4, 11, 9, 5, 6, 7, 8, 10, 12, 16, 13, 15, 14, 17, 18, 23, 24, 25, 26, 19, 20, 21, 22, 27],
})
MANUAL_BOXES.update({
    (_SG78, 13): {4: (698, 128, 791, 640)},
})

# 1999 Koç 외 (ODP 162 ch.4, 북대서양 가더 드리프트 Site 983) — 디지털 낱장, 캡션이 도판 아래
# 같은 쪽(p.11·12 = Plate 1·2). 모두 SEM. 한 사진에 두 종이 있는 Plate 1 의 7
# (*N. reinholdii* 왼쪽 아래 · *N. fossilis* 오른쪽 위)·Plate 2 의 4(*Proboscia curvirostris*
# 와 *N. fossilis*)는 가를 틈이 없어 앞의 이름으로 뒀다(306 선례)
_KH99 = "1999_koc_hodell_odp162_gardar_drift"
SOURCE[_KH99] = {1: (11, 11), 2: (12, 12)}
CAPTIONS[_KH99] = {
    1: {1: "Thalassiosira oestrupii", 2: "Thalassiosira oestrupii", 3: "Thalassiosira oestrupii",
        4: "Proboscia curvirostris", 5: "Neodenticula seminae", 6: "Neodenticula seminae",
        7: "Nitzschia reinholdii", 8: "Nitzschia fossilis", 9: "Nitzschia fossilis"},
    2: {1: "Thalassiosira jouseae", 2: "Thalassiosira jouseae", 3: "Thalassiosira gravida",
        4: "Proboscia curvirostris", 5: "Nitzschia fossilis", 6: "Proboscia alata",
        7: "Actinocyclus oculatus", 8: "Actinocyclus oculatus", 9: "Stephanopyxis turris"},
}
PARAMS.update({
    (_KH99, 11): dict(margin="0.03,0.05,0.03,0.25"),
    (_KH99, 12): dict(margin="0.03,0.05,0.03,0.25"),
})
ASSIGN.update({
    (_KH99, 11): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None],
    (_KH99, 12): [1, 2, 3, 4, 5, 6, 7, 8, 9, None, None, None, None, None, None, None, None, None, None, None, None, None],
})

# ── PaperMeister 에만 있는 문헌 넷 (365 · P40) ───────────────────────────
#
# **PDF 가 우리에게 없다.** 도판 이미지·그림 상자·캡션 글자를 PM 에서 받았다.
# 이름은 PM 의 캡션을 그대로 믿지 않고 도판 사진과 같은 논문의 본문에 맞춰 봤다:
#
# - 1988 Kim & Park — 캡션의 `Coconeis`·`Navicula gevillei`·`Thalassiosira
#   freguellioopsis`·`Odonetella` 는 본문 종 목록이 `Cocconeis`·`N. grevillei`·
#   `T. frenguelliopsis`·`Odontella` 로 적는다 — 목록 쪽을 쓴다. Plate IV 는 캡션이
#   12 를 두 번 적었고(뒤엣것이 `T. gracilis var. expecta`) 도판에는 13 이 있다 —
#   뒤엣것을 13 으로 읽었다
# - 1988 Koizumi — Plate 2 의 11 은 PM 이 `Actinocyclus senarius` 로 읽었는데 사진이
#   여섯 구역으로 갈린 *Actinoptychus* 이고 같은 논문의 표가 `Actinoptychus` 로
#   적는다. 7 의 `var. litrata` 는 `var. lirata` 로 읽었다
# - 2013 塩見 외 — PM 에서 두 도판의 캡션이 서로 바뀌어 있다(중심규조 사진에
#   *Nitzschia* 캡션). 사진을 보고 이름을 맞췄다. `Amphora venticosa` 는
#   `ventricosa` 로 읽었다
# - 2014 嶋田 외 — 속까지만 적은 논문이라 `sp.` 를 붙였다. 11(소속 미상 무종구 규조)은 뺐다
#
# 齋藤·林 2009(PM 9016)는 도판에 학명이 안 적혀 있어 안 넣었다.
SOURCE["1988_kim_park_marian_cove"] = {1: (9, 8), 2: (11, 10), 3: (13, 12), 4: (15, 14), 5: (17, 16)}
CAPTIONS["1988_kim_park_marian_cove"] = {
    1: {1: "Nitzschia curta", 2: "Nitzschia curta", 3: "Nitzschia curta", 4: "Nitzschia curta",
        5: "Nitzschia kerguelensis", 6: "Nitzschia kerguelensis", 7: "Nitzschia kerguelensis",
        8: "Nitzschia kerguelensis", 9: "Nitzschia kerguelensis", 10: "Nitzschia kerguelensis",
        11: "Nitzschia kerguelensis", 12: "Nitzschia cylindra", 13: "Nitzschia sublinearis",
        14: "Nitzschia separanda", 15: "Nitzschia vitrea", 16: "Nitzschia sp. A",
        17: "Trachyneis aspera", 18: "Nitzschia obliquecostata",
        19: "Nitzschia obliquecostata", 20: "Nitzschia sublinearis", 21: "Nitzschia separanda",
        22: "Nitzschia angulata", 23: "Nitzschia angulata", 24: "Nitzschia sp. A"},
    2: {1: "Amphora sp. A", 2: "Amphora sp. B", 3: "Amphora sp. B",
        4: "Achnanthes groenlandica", 5: "Achnanthes groenlandica",
        6: "Achnanthes groenlandica", 7: "Achnanthes spp.", 8: "Achnanthes spp.",
        9: "Rhizosolenia hebetata f. hiemalis", 10: "Licmophora juergensii",
        11: "Licmophora aff. juergensii", 12: "Licmophora aff. juergensii",
        13: "Licmophora aff. juergensii", 14: "Pseudogomphonema groenlandicum",
        15: "Pseudogomphonema groenlandicum", 16: "Pseudogomphonema groenlandicum",
        17: "Pseudogomphonema groenlandicum", 18: "Pinnularia quadratarea"},
    3: {1: "Navicula directa", 2: "Navicula radiosa", 3: "Navicula grevillei",
        4: "Navicula grevillei", 5: "Navicula grimmei var. rostellata",
        6: "Navicula grimmei var. rostellata", 7: "Cocconeis costata", 8: "Cocconeis costata",
        9: "Cocconeis cf. antiqua", 10: "Cocconeis californica", 11: "Cocconeis disculoides",
        12: "Cocconeis spp.", 13: "Cocconeis costata", 14: "Cocconeis costata",
        15: "Cocconeis schuetii"},
    4: {1: "Odontella weissflogii", 2: "Odontella weissflogii", 3: "Odontella weissflogii",
        4: "Actinocyclus actinochilus", 5: "Asteromphalus parvulus",
        6: "Thalassiosira lentiginosa", 7: "Thalassiosira lentiginosa",
        8: "Thalassiosira gracilis", 9: "Coscinodiscus marginatus",
        10: "Coscinodiscus marginatus", 11: "Thalassiosira gracilis",
        12: "Thalassiosira gracilis", 13: "Thalassiosira gracilis var. expecta"},
    5: {1: "Coscinodiscus stellaris", 2: "Coscinodiscus stellaris",
        3: "Thalassiosira frenguelliopsis", 4: "Thalassiosira frenguelliopsis",
        5: "Thalassiosira frenguelliopsis", 6: "Thalassiosira frenguelliopsis",
        7: "Thalassiosira scotia", 8: "Thalassiosira scotia", 9: "Thalassiosira scotia",
        10: "Thalassiosira aff. scotia", 11: "Thalassiosira sp. A", 12: "Thalassiosira sp. A",
        13: "Thalassiosira sp. A", 14: "Thalassiosira sp. B"},
}
SOURCE["1988_koizumi_proto_japan_sea"] = {1: (4, 3), 2: (6, 5)}
CAPTIONS["1988_koizumi_proto_japan_sea"] = {
    1: {1: "Achnanthes lanceolata", 2: "Plagiogramma staurophorum", 3: "Paralia sulcata",
        4: "Rhopalodia gibberula", 5: "Rhizosolenia miocenica",
        6: "Thalassionema nitzschioides", 7: "Asterionella formosa",
        8: "Melosira distans var. alpigena", 9: "Melosira distans var. alpigena",
        10: "Melosira granulata", 11: "Melosira distans", 12: "Melosira distans var. alpigena",
        13: "Melosira distans", 14: "Melosira islandica",
        15: "Melosira granulata var. curvata", 16: "Melosira islandica f. curvata",
        17: "Melosira granulata"},
    2: {1: "Thalassionema nitzschioides", 2: "Asterionella formosa",
        3: "Actinocyclus tenellus", 4: "Melosira islandica",
        5: "Melosira islandica f. curvata", 6: "Melosira distans",
        7: "Melosira distans var. lirata", 8: "Melosira distans var. alpigena",
        9: "Melosira granulata", 10: "Melosira distans", 11: "Actinoptychus senarius",
        12: "Actinocyclus octonarius", 13: "Actinocyclus tenellus",
        14: "Actinocyclus octonarius"},
}
SOURCE["2013_shiomi_kesennuma_bay"] = {19: (14, 14), 20: (15, 15)}
CAPTIONS["2013_shiomi_kesennuma_bay"] = {
    19: {'a': "Thalassiosira sp. 1", 'b': "Thalassiosira sp. 2",
        'c': "Thalassionema nitzschioides", 'd': "Amphora ventricosa",
        'e': "Cocconeis scutellum", 'f': "Cocconeis pseudomarginata",
        'g': "Cocconeis pellucida"},
    20: {'a': "Nitzschia littoralis", 'b': "Nitzschia panduriformis",
        'c': "Achnanthes brevipes", 'd': "Achnanthes hauckiana", 'e': "Bacillaria paradoxa",
        'f': "Cocconeis placentula", 'g': "Gomphonema parvulum", 'h': "Navicula radiosa",
        'i': "Synedra ulna"},
}
SOURCE["2014_shimada_mesozoic_diatoms"] = {4: (6, 6)}
CAPTIONS["2014_shimada_mesozoic_diatoms"] = {
    4: {'1a': "Praethalassiosiropsis sp.", '1b': "Praethalassiosiropsis sp.", 2: "Amblypyrgus sp.",
        3: "Kreagra sp.", 4: "Basilicostephanus sp.", 5: "Anuloplicata sp.", 6: "Triceratium sp.",
        7: "Triceratium sp.", 8: "Paralia sp.", 9: "Cortinocornus sp.", 10: "Hemiaulus? sp."},
}
