#!/usr/bin/env python3
"""논문 도판의 캡션을 도감(Atlas) JSON 으로 뽑는다 — P20 다음 단계.

`tools/plate_figs.py` 의 `SOURCE`·`CAPTIONS` 가 원본이다. 도판을 자르며
(`crop_plates.py`) 사람이 상자마다 짚어 넣은 표(그림 번호 → 학명)가 이미
검산까지 끝나 있다 — 여기서는 **이름을 새로 읽지 않고 그러모을 뿐이다.**

한 종이 도판 여러 장에 걸쳐 나오면(속 재검토 논문에 흔하다, 특히 1985) 한
항목에 자리(placements)를 여럿 담는다 — 한국 도감의 종이 그림을 여럿 갖는
것과 같은 모양이다. **`AtlasEntry` 에 FK 를 매달지 않는다**(P20) — 이 표는
`ops/import_atlas.py` 가 돌 때마다 통째로 갈아치워진다.

`__unnamed` 로 잘린 크롭(이름을 못 짚은 자리)은 담지 않는다 — 그림은 있지만
종을 모르는 것이라 도감 항목이 될 수 없다.

**속명 약자는 편다**(211). 캡션은 같은 속이 이어지면 `Coscinodiscus
asteromphalus; C. centralis` 처럼 둘째부터 약자를 쓰는데, `CAPTIONS` 는 원문
그대로 옮긴 표라 약자가 그대로 있다. 그것을 안 펴면 `genus` 가 `C.` 가 되어
속 필터에 속처럼 뜨고, `binomial` 이 `C. centralis` 라 `TaxonName`·`Occurrence`·
`Biodatum` 을 정확 일치로 짚는 자리에 하나도 안 걸린다 — 14건이 그랬다.
규칙은 논문의 것 그대로다: **약자는 캡션 순서로 바로 앞에 나온, 같은 글자로
시작하는 온전한 속을 받는다.** 그 결과를 `GENUS_ABBREV` 의 사람이 확인한
표와 대조하고 **어긋나거나 표에 없으면 멈춘다** — Schmidt 색인에서 약자를
그 쪽의 다른 속으로 잘못 편 것이 가장 큰 고장이었다(119·160). 원문 표기는
`extra.original_note` 에 남긴다(동남극 도판집이 같은 칸을 쓴다).

이름 검증 규칙(`binomial()`)은 여기서 새로 만들지 않는다 — `tools/parse_atlas.py`
가 이미 갖고 있는 `name_fields`·`entry`·`place` 를 그대로 부른다.

사용:

    python tools/parse_paper_atlas.py                 # atlas/<논문>.json 으로 뽑는다
    python tools/parse_paper_atlas.py --dry-run       # 안 쓰고 요약만 본다
    python tools/parse_paper_atlas.py --only 1936_skvortzov_ampen_neogene
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harvest_worms import DIADICTION  # noqa: E402
from parse_atlas import entry, place  # noqa: E402
from pm_figures import boxes as pm_boxes, norm as pm_norm, rel as pm_rel  # noqa: E402
from plate_figs import CAPTIONS, SOURCE  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "atlas"
# 크롭 PNG 가 놓인 자리 (`crop_plates.py` 의 `PLATE_OUT` 과 같다). NAS 라
# 이 스크립트도 호스트에서 돈다(`parse_atlas.py` 와 같은 사정)
PLATE_DIR = DIADICTION / "plate"

# 도판이 있는 넷 (161·162). 나머지 열한 편은 도판이 없거나(분포표만·초록만)
# 아직 안 땄다 — `Diadiction/papers/README.md` 의 "자료의 모양" 표를 볼 것
#
# **딕셔너리 키(파일 스템)와 `atlas_key` 는 다른 것이다.** 앞엣것은
# `plate_figs.py` 의 `SOURCE`·`CAPTIONS`·`ASSIGN` 을 잇는 내부 열쇠라 밑줄이
# 섞여 있고(크롭 파일 이름과도 물려 있다), **`atlas_key` 는 `Atlas.key` 로
# 나가는 공개 코드다.** `web/viewer/atlas.py` 의 `CODE` 정규식
# (`^[a-z0-9][a-z0-9-]{0,31}$`)이 도판 이미지 경로를 그 값으로 짓기 때문에
# **밑줄도, 32자를 넘는 것도 안 된다** — 이대로 두면 `Atlas` 행은 들어가도
# 도판 이미지는 영영 못 연다(`_ok()` 가 조용히 `None` 을 낸다).
PAPER_META = {
    "1936_skvortzov_ampen_neogene": dict(
        atlas_key="1936-skvortzov",
        title="Skvortzov, B.V. (1936) 함남 안변의 신생대 화석 규조 "
              "(Bull. Geol. Surv. Tyosen 12, Harbin)",
        short="1936 Skvortzov 안변",
        crop_prefix="1936skv",
    ),
    "1992_lee_galmal_quaternary_flora": dict(
        atlas_key="1992-lee-galmal",
        title="Lee, Y.G. (1992) 철원 갈말면 제4기 규조토 "
              "(J. Paleont. Soc. Korea 8(1):1–23)",
        short="1992 Lee 갈말",
        crop_prefix="1992lee",
    ),
    "1993_lee_chaetoceros_yeonil": dict(
        atlas_key="1993-lee-chaetoceros",
        title="Lee, Y.G. (1993) 포항 연일층군 Chaetoceros "
              "(J. Paleont. Soc. Korea 9(1):24–52)",
        short="1993 Lee Chaetoceros",
        crop_prefix="1993lee",
    ),
    "1985_akiba_yanagisawa_dsdp87_zonal_markers": dict(
        atlas_key="1985-akiba-yanagisawa",
        title="Akiba, F. & Yanagisawa, Y. (1985) 북태평양 신생대 분대 표준종 "
              "(DSDP Init. Repts. Leg 87, ch.7)",
        short="1985 Akiba & Yanagisawa",
        crop_prefix="1985aki",
    ),
    # P22(169~177)가 도판을 딴 8편(2026-08-28~31) — 캡션 학명마다 크롭 PNG 가
    # 있다(`Diadiction/plate/plate_<crop_prefix>_pl<N>_fig<NN 또는 글자>_*.png`).
    # `crop_prefix` 가 있는 논문만 `build()` 가 그림 하나당 자리를 하나씩 내고
    # `crop_image` 를 채운다. 위 넷은 P23 때 접두사가 파이썬 키와 어긋나
    # 빠졌다가 239 에서 붙었다 — 접두사는 `crop_plates.py` 가 키에서 지어
    # 낸 것(`1936skv`)을 그대로 적는다
    "2017_yun_ulleung_basin": dict(
        atlas_key="2017-yun-ulleung",
        title="Yun, S.M. 외 (2017) 울릉분지 코어 규조 "
              "(Ocean Sci. J. 52(3):345–357)",
        short="2017 Yun 울릉분지",
        crop_prefix="2017yun",
    ),
    "1994_lee_namyangman_tidal_flat": dict(
        atlas_key="1994-lee-namyangman",
        title="이영길·박용안·최진용 (1994) 남양만 조간대 규조 "
              "(J. Paleont. Soc. Korea 10(1):26–40)",
        short="1994 Lee 남양만",
        crop_prefix="1994lee",
    ),
    "1993_bae_lee_south_sea_surface": dict(
        atlas_key="1993-bae-southsea",
        title="배부영·이영길 (1993) 남해 서부연안 표층 규조 "
              "(J. Paleont. Soc. Korea 9(2):115–130)",
        short="1993 Bae 남해",
        crop_prefix="1993bae",
    ),
    "2001_park_bransfield_paleoenv": dict(
        atlas_key="2001-park-bransfield",
        title="박영숙 외 (2001) 브랜스필드해협 고환경 규조 "
              "(J. Paleont. Soc. Korea 17(2):99–111)",
        short="2001 Park 브랜스필드",
        crop_prefix="2001par",
    ),
    "1975_lee_pohang_gampo_neogene": dict(
        atlas_key="1975-lee-pohang",
        title="이영길 (1975) 포항·감포 신생대 규조 "
              "(J. Geol. Soc. Korea 11(2):99–114)",
        short="1975 Lee 포항·감포",
        crop_prefix="1975lee",
    ),
    "1986_lee_se_korea_neogene": dict(
        atlas_key="1986-lee-sekorea",
        title="이영길 (1986) 한반도 동남부·동해저 신제3기 규조 "
              "(J. Paleont. Soc. Korea 2:83–113)",
        short="1986 Lee 남한 신제3기",
        crop_prefix="1986lee",
    ),
    "1996_lee_bransfield_cores": dict(
        atlas_key="1996-lee-bransfield",
        title="이영길 (1996) 브랜스필드해협 피스톤코어 규조 "
              "(J. Paleont. Soc. Korea 12(1):1–21)",
        short="1996 Lee 브랜스필드",
        crop_prefix="1996lee",
    ),
    "1991_lee_yeonil_biostratigraphy": dict(
        atlas_key="1991-lee-yeonil",
        title="이영길·류환용·고영구 (1991) 포항 연일층군 생층서·고환경 "
              "(한국고생물학회지 7(1):32–62)",
        short="1991 Lee 연일층군",
        crop_prefix="1991lee",
    ),
    # P22 밖 — 남극 마이오세·제4기 층서 종(207, 2026-09-18). `temp/` 에 온
    # 남극 논문 여섯 중 도판이 있는 둘. 자동 검출이 처음으로 거의 그대로
    # 먹혔다(배경이 순백인 1비트 스캔·8비트 사진 격자)
    "2002_censarek_so_miocene_thesis": dict(
        atlas_key="2002-censarek-miocene",
        title="Censarek, B. (2002) 남극해 중·후기 마이오세 규조 층서 "
              "(Ber. Polarforsch. Meeresforsch. 430, ch.2 · ODP 689·690·1088·1092)",
        short="2002 Censarek 남극 마이오세",
        crop_prefix="2002cen",
    ),
    "2002_zielinski_rouxia_lod": dict(
        atlas_key="2002-zielinski-rouxia",
        title="Zielinski, U. 외 (2002) Rouxia leventerae·R. constricta 의 LOD "
              "(Mar. Micropaleontol. 46(1-2):127–137 · ODP Leg 177)",
        short="2002 Zielinski Rouxia",
        crop_prefix="2002zie",
    ),
    # 남극 웨델해 ODP Leg 113 신제3기 규조 층서(209). 대 16 · 기준면 표(Table 1·2)
    # 는 `Biodatum` 쪽으로 따로 간다(`Diadiction/datums/gersonde_burckle1990.json`)
    "1990_gersonde_burckle_odp113_weddell": dict(
        atlas_key="1990-gersonde-weddell",
        title="Gersonde, R. & Burckle, L.H. (1990) 웨델해 ODP Leg 113 신제3기 규조 "
              "생층서 (Proc. ODP Sci. Results 113:761–789)",
        short="1990 Gersonde 웨델해",
        crop_prefix="1990ger",
    ),
    # 남극반도 ODP Leg 178 신제3기 규조 분류 노트(P38 3단계의 첫 편). 같은 권
    # ch.29(Winter & Iwai 2002 · 기준면 · 210)의 짝이다 — 그쪽은 도판이 없고
    # 이쪽은 기준면 표가 없다. ODP 는 출처 표기만 요구한다(P38 2절)
    "2002_iwai_winter_odp178_peninsula_taxonomy": dict(
        atlas_key="2002-iwai-peninsula",
        title="Iwai, M. & Winter, D. (2002) 남극반도 ODP Leg 178 신제3기 규조 분류 노트 "
              "(Proc. ODP Sci. Results 178, ch.35 · doi:10.2973/odp.proc.sr.178.235.2002)",
        short="2002 Iwai 남극반도",
        crop_prefix="2002iwa",
    ),
    # 케르겔렌 고원 ODP Leg 120 중기 에오세~플라이스토세 규조 생층서(P38 둘째 편).
    # 남극해 규조대의 기준 문헌이다. 도판 19장은 광학 사진이다
    "1992_harwood_maruyama_odp120_kerguelen": dict(
        atlas_key="1992-harwood-kerguelen",
        title="Harwood, D.M. & Maruyama, T. (1992) 케르겔렌 고원 ODP Leg 120 중기 에오세~"
              "플라이스토세 규조 생층서 (Proc. ODP Sci. Results 120, ch.38 · "
              "doi:10.2973/odp.proc.sr.120.160.1992)",
        short="1992 Harwood 케르겔렌",
        crop_prefix="1992har",
    ),
    # 케르겔렌 고원·프리즈만 ODP Leg 119 규조 생층서(P38 셋째 편). Barron 의 새 종
    # 셋(*Actinocyclus fryxellae*·*Thalassiosira gersondei*·*T. mahoodii*)의 원기재
    # 도판이다. Plate 3·4 는 SEM
    # 웨델해 ODP Leg 113 의 분류편(P38 넷째 편). 209(Gersonde & Burckle 1990)와
    # 같은 권이고, 새 종 둘(*Asteromphalus kennettii*·*A. inaequabilis*)과
    # *Actinocyclus ingens* var. *ovalis* 의 원기재다. 크롭 표시가 209 와 겹쳐
    # `1990gtx` 로 갈랐다(`plate_figs.CROP_TAG`)
    "1990_gersonde_odp113_taxonomy": dict(
        atlas_key="1990-gersonde-taxonomy",
        title="Gersonde, R. (1990) 남극해 ODP Leg 113 신제3기 규조의 분류와 형태 구조 "
              "(Proc. ODP Sci. Results 113, ch.44 · doi:10.2973/odp.proc.sr.113.128.1990)",
        short="1990 Gersonde 분류",
        crop_prefix="1990gtx",
    ),
    # 웨델해 ODP Leg 113 Site 693 의 백악기 전기(앱트절 후기~알브절 전기) 규조 —
    # 영양세포 편(ch.25). 새 속 12 · 새 종 22 의 원기재 도판이다. 크롭 표시가 209 와
    # 겹쳐 `1990gcr` 로 갈랐다(`plate_figs.CROP_TAG`)
    "1990_gersonde_harwood_odp113_cretaceous_vegetative": dict(
        atlas_key="1990-gersonde-cretaceous",
        title="Gersonde, R. & Harwood, D.M. (1990) 웨델해 ODP Leg 113 Site 693 백악기 전기 규조 "
              "1부: 영양세포 (Proc. ODP Sci. Results 113:365–402 · doi:10.2973/odp.proc.sr.113.127.1990)",
        short="1990 Gersonde 백악기",
        crop_prefix="1990gcr",
    ),
    # 같은 자리의 짝 편(ch.26) — 휴면포자. 황금조 낭포·와편모조 그림은 뺐다
    # (`plate_figs.CAPTIONS` 머리말). 목록에 doi 가 비어 있어 쪽으로 적는다
    "1990_harwood_gersonde_odp113_cretaceous_resting_spores": dict(
        atlas_key="1990-harwood-cretaceous",
        title="Harwood, D.M. & Gersonde, R. (1990) 웨델해 ODP Leg 113 Site 693 백악기 전기 규조 "
              "2부: 휴면포자 (Proc. ODP Sci. Results 113:403–425)",
        short="1990 Harwood 백악기",
        crop_prefix="1990har",
    ),
    # 남극해 대서양 쪽 ODP Leg 114 플라이오세 후기~제4기 규조 정량 층서
    # (P38 다섯째 편). 도판 셋 — 검은 바탕 사진판이라 크롭은 전부 손 상자다
    "1991_fenner_odp114_pliocene_quaternary": dict(
        atlas_key="1991-fenner-atlantic",
        title="Fenner, J.M. (1991) 남극해 대서양 쪽 플라이오세 후기~제4기 규조 정량 층서 "
              "(Proc. ODP Sci. Results 114, ch.5 · doi:10.2973/odp.proc.sr.114.133.1991)",
        short="1991 Fenner 남대서양",
        crop_prefix="1991fen",
    ),
    # 남태평양 DSDP Leg 35 신생대 부유 규조 생층서(P38 여섯째 편). 캡션은 짝수 쪽,
    # 도판은 홀수 쪽이다. 새 종이 많다(`sp. nov.`)
    "1976_schrader_dsdp35_southern_pacific": dict(
        atlas_key="1976-schrader-southpacific",
        title="Schrader, H.-J. (1976) 남태평양 DSDP Leg 35 신생대 부유 규조 생층서 "
              "(Init. Rep. DSDP 35, ch.36 · doi:10.2973/dsdp.proc.35.136.1976)",
        short="1976 Schrader 남태평양",
        crop_prefix="1976sch",
    ),
    # 남극해 DSDP Leg 28 규조 층서(P38 아홉째 편). 274 처럼 캡션은 짝수 쪽, 도판은
    # 홀수 쪽이다. 이름은 원문 철자 그대로(`Asteromlampra` 등 인쇄 오식이 있다)
    "1975_mccollum_dsdp28_southern_ocean": dict(
        atlas_key="1975-mccollum-southernocean",
        title="McCollum, D. W. (1975) 남극해 DSDP Leg 28 규조 층서 "
              "(Init. Rep. DSDP 28, ch.12 · doi:10.2973/dsdp.proc.28.112.1975)",
        short="1975 McCollum 남극해",
        crop_prefix="1975mcc",
    ),
    # 아남극 DSDP Leg 71 신제3기·제4기 규조 생층서(P38 일곱째 편). *Nitzschia weaveri*
    # 의 원기재 도판이다
    "1983_ciesielski_dsdp71_subantarctic": dict(
        atlas_key="1983-ciesielski-subantarctic",
        title="Ciesielski, P.F. (1983) 아남극 DSDP Leg 71 신제3기·제4기 규조 생층서 "
              "(Init. Rep. DSDP 71, ch.25 · doi:10.2973/dsdp.proc.71.125.1983)",
        short="1983 Ciesielski 아남극",
        crop_prefix="1983cie",
    ),
    # 남대서양 포클랜드 고원 DSDP Site 512 중기 에오세 규조(P38). *Hemiaulus vitreus*·
    # *Trinacria excavata* f. *inflata*·*Tubaformis unicornis*(새 속) 의 원기재 도판이다
    "1983_gombos_dsdp71_middle_eocene": dict(
        atlas_key="1983-gombos-eocene",
        title="Gombos, A.M., Jr. (1983) 남대서양 DSDP Leg 71 중기 에오세 규조 "
              "(Init. Rep. DSDP 71, ch.23 · doi:10.2973/dsdp.proc.71.123.1983)",
        short="1983 Gombos 중기 에오세",
        crop_prefix="1983gom",
    ),
    # 포클랜드 고원·말비나스 외분지 DSDP Leg 36 팔레오세~신제3기 규조(P38). 새 이름 다섯
    # (*Coscinodiscus vulnificus*·*Nitzschia clementei*·*Hemiaulus inaequilaterus*·
    # *Stephanopyxis superba* var. *bispinosa*·var. *trispinosa*)의 원기재 도판이다
    # 난카이 해곡·일본 해구 DSDP Leg 87 중기 마이오세~제4기 규조와 북태평양 중·고위도
    # 규조대(NPD1~12)(P38). 같은 권 ch.7 의 Akiba & Yanagisawa(1985)와는 다른 장이다.
    # 새 종 아홉(*Thalassiosira urahoroensis*·*T. jouseae*·*Kisseleviella ezoensis* 등)의
    # 원기재 도판이다
    "1986_akiba_dsdp87_north_pacific": dict(
        atlas_key="1986-akiba-northpacific",
        title="Akiba, F. (1986) 난카이 해곡·일본 해구 중기 마이오세~제4기 규조 생층서와 "
              "북태평양 중·고위도 규조대 "
              "(Init. Rep. DSDP 87, ch.6 · doi:10.2973/dsdp.proc.87.106.1986)",
        short="1986 Akiba 북태평양",
        crop_prefix="1986aki",
    ),
    "1977_gombos_dsdp36_falkland": dict(
        atlas_key="1977-gombos-falkland",
        title="Gombos, A.M., Jr. (1977) 포클랜드 고원·말비나스 외분지 DSDP Leg 36 "
              "고제3기·신제3기 규조 "
              "(Init. Rep. DSDP 36, ch.11 · doi:10.2973/dsdp.proc.36.111.1977)",
        short="1977 Gombos 포클랜드 고원",
        crop_prefix="1977gom",
    ),
    # 북태평양·베링해 DSDP Leg 19 Site 183~193 후기 신생대 규조(P38 B 묶음) —
    # 북태평양 규조대(Denticula seminae · kamtschatica …)의 기준 도판이다
    "1973_koizumi_dsdp19_north_pacific": dict(
        atlas_key="1973-koizumi-northpacific",
        title="Koizumi, I. (1973) 북태평양·베링해 DSDP Leg 19 후기 신생대 규조 "
              "(Init. Rep. DSDP 19, ch.30 · doi:10.2973/dsdp.proc.19.130.1973)",
        short="1973 Koizumi 북태평양",
        crop_prefix="1973koi",
    ),
    # 북동태평양 DSDP Leg 18 Site 173·178·181·182 신생대 규조(P38 B 묶음) — 새 종이
    # 많다(Denticula hyalina · Nitzschia praereinholdii · Thalassiothrix miocenica …)
    "1973_schrader_dsdp18_northeast_pacific": dict(
        atlas_key="1973-schrader-northeastpacific",
        title="Schrader, H.-J. (1973) 북동태평양 DSDP Leg 18 신생대 규조 "
              "(Init. Rep. DSDP 18, ch.17 · doi:10.2973/dsdp.proc.18.117.1973)",
        short="1973 Schrader 북동태평양",
        crop_prefix="1973sch",
    ),
    # 노르웨이·그린란드 해 DSDP Leg 38 신생대 규조(P38 C 묶음) — 팔레오세~플라이스토세
    # 를 한 장에 담았다. Plate 1~20 이 규조(Strelnikova · Jousé · Koroleva-Golikova &
    # Nagaeva · Dzinoridze)이고 21~41 은 방산충이라 안 넣는다. DOI 는 장 목록에 비어 있다
    "1978_dzinoridze_dsdp38_norwegian": dict(
        atlas_key="1978-dzinoridze-norwegian",
        title="Dzinoridze, R.N., Jousé, A.P., Koroleva-Golikova, G.S., Kozlova, G.E., "
              "Nagaeva, G.S., Petrushevskaya, M.G. & Strelnikova, N.I. (1978) "
              "노르웨이 분지 신생대 규조·방산충 층서 "
              "(Init. Rep. DSDP 38–41 Suppl., ch.19)",
        short="1978 Dzinoridze 노르웨이 분지",
        crop_prefix="1978dzi",
    ),
    # 적도·남대서양 DSDP Leg 39 신생대 규조 생층서(P38 C). 274 처럼 캡션은 짝수 쪽,
    # 도판은 홀수 쪽이다. Init. Rep. DSDP 38·39·40·41 보유권(Supplement)의 ch.1 이라
    # 권 번호가 하나가 아니다 — doi 는 확인하지 못해 적지 않았다
    "1977_fenner_dsdp39_atlantic": dict(
        atlas_key="1977-fenner-atlantic",
        title="Fenner, J. (1977) 적도·남대서양 DSDP Leg 39 신생대 규조 생층서 "
              "(Init. Rep. DSDP Suppl. 38–41, ch.1)",
        short="1977 Fenner 대서양",
        crop_prefix="1977fen",
    ),
    # 노르웨이해 DSDP Leg 38 Site 336~348 신생대 규조(P38 C 묶음) — 45판. 새 종이 많다
    # (Rhizosolenia bulbosa · Sceptroneis mayenica · Cymatosira coronata …). 같은 해
    # Schrader 첫 저자 편(274 · `1976sch`)이 있어 크롭 표시는 `1976snw`(`plate_figs.CROP_TAG`)
    "1976_schrader_fenner_dsdp38_norwegian_sea": dict(
        atlas_key="1976-schrader-norwegiansea",
        title="Schrader, H.-J. & Fenner, J. (1976) 노르웨이해 DSDP Leg 38 신생대 규조 "
              "생층서·분류 (Init. Rep. DSDP 38, ch.30 · doi:10.2973/dsdp.proc.38.130.1976)",
        short="1976 Schrader 노르웨이해",
        crop_prefix="1976snw",
    ),
    # 북대서양 로콜 고원 DSDP Leg 81(Site 552~555) 신생대 규조(P38 C 묶음) — 에오세~홀로세.
    # Plate 10~13 은 Site 553A 의 에오세 규조라 이름 없는 `Genus and species indet.` 가 많다
    "1984_baldauf_dsdp81_rockall": dict(
        atlas_key="1984-baldauf-rockall",
        title="Baldauf, J.G. (1984) 북대서양 로콜 고원 DSDP Leg 81 신생대 규조 생층서·고해양 "
              "(Init. Rep. DSDP 81, ch.7 · doi:10.2973/dsdp.proc.81.107.1984)",
        short="1984 Baldauf 로콜 고원",
        crop_prefix="1984bal",
    ),
    # 중앙 적도 태평양 DSDP Leg 85(Site 572~575) 후기 에오세~홀로세 규조(P38 C 묶음).
    # 새 종 둘(*Coscinodiscus loeblichii*·*Thalassiosira tappanae*)과 새 변종 셋의 원기재 도판이다
    "1985_barron_dsdp85_equatorial_pacific": dict(
        atlas_key="1985-barron-equatorial",
        title="Barron, J.A. (1985) 적도 태평양 DSDP Leg 85 후기 에오세~홀로세 규조 생층서 "
              "(Init. Rep. DSDP 85, ch.8 · doi:10.2973/dsdp.proc.85.108.1985)",
        short="1985 Barron 적도 태평양",
        crop_prefix="1985bar",
    ),
    # 열대 동태평양 DSDP Leg 54(Site 419~427 · 동태평양 해팽·갈라파고스) 상부 플라이오세~
    # 제4기 규조(P38 C 묶음). 같은 해 같은 저자의 DSDP 57 편(`1980bar`)과 크롭 표시를 가른다
    "1980_barron_dsdp54_tropical_eastern_pacific": dict(
        atlas_key="1980-barron-eastpacific-tropical",
        title="Barron, J.A. (1980) 열대 동태평양 DSDP Leg 54 상부 플라이오세·제4기 규조 생층서 "
              "(Init. Rep. DSDP 54, ch.17 · doi:10.2973/dsdp.proc.54.117.1980)",
        short="1980 Barron 열대 동태평양",
        crop_prefix="1980bep",
    ),
    # 남서대서양 DSDP Hole 511·513A 후기 에오세~전기 마이오세 규조(P38). 새 종 여덟
    # (*Asterolampra gradiata*·*A. tela*·*Thalassiosira hydra* 등)의 원기재 도판이다.
    # 같은 해 Gombos 첫 저자 편이 둘이라 크롭 표시는 `1983gci`(`plate_figs.CROP_TAG`)
    "1983_gombos_ciesielski_dsdp71_eocene_miocene": dict(
        atlas_key="1983-gombos-oligocene",
        title="Gombos, A.M., Jr. & Ciesielski, P.F. (1983) 남서대서양 DSDP Leg 71 "
              "후기 에오세~전기 마이오세 규조 "
              "(Init. Rep. DSDP 71, ch.24 · doi:10.2973/dsdp.proc.71.124.1983)",
        short="1983 Gombos 에오세~마이오세",
        crop_prefix="1983gci",
    ),
    # 케르겔렌 고원 ODP Hole 1138A 신제3기 규조·테프라 층서(P38 여덟째 편).
    # *Azpeitia harwoodii* · *Fragilariopsis heardensis* 의 원기재 도판이다
    "2003_bohaty_odp183_kerguelen_neogene": dict(
        atlas_key="2003-bohaty-kerguelen",
        title="Bohaty, S.M., Wise, S.W., Duncan, R.A., Moore, C.L. & Wallace, P.J. (2003) "
              "케르겔렌 고원 ODP Hole 1138A 신제3기 규조 생층서·테프라 층서 "
              "(Proc. ODP Sci. Results 183, ch.9 · doi:10.2973/odp.proc.sr.183.016.2003)",
        short="2003 Bohaty 케르겔렌",
        crop_prefix="2003boh",
    ),
    # 케르겔렌 고원·프리즈만·웨델해의 *Eucampia antarctica* 두 변종(var. antarctica ·
    # var. recta)의 겨울·여름 단계 SEM 비교(P38 · 119 ch.36). 도판 넷이 전부 SEM 이다
    "1991_fryxell_odp119_eucampia": dict(
        atlas_key="1991-fryxell-eucampia",
        title="Fryxell, G.A. (1991) 케르겔렌 고원과 남극 수렴대 남쪽의 규조 "
              "Eucampia antarctica 겨울·여름 생장 단계 비교 "
              "(Proc. ODP Sci. Results 119, ch.36 · doi:10.2973/odp.proc.sr.119.139.1991)",
        short="1991 Fryxell Eucampia",
        crop_prefix="1991fry",
    ),
    # 114 ch.6 — 273(ch.5)과 같은 권·같은 저자. 남대서양·인도양 팔레오세 규조의 분류.
    # 새 종 열하나·새 변종 하나(`sp. nov.`·`var. nov.`). 크롭 표시는 `1991fpc`(CROP_TAG)
    "1991_fenner_odp114_paleocene": dict(
        atlas_key="1991-fenner-paleocene",
        title="Fenner, J.M. (1991) 팔레오세 규조의 분류·층서와 고해양학적 의미 "
              "(Proc. ODP Sci. Results 114, ch.6 · doi:10.2973/odp.proc.sr.114.137.1991)",
        short="1991 Fenner 팔레오세",
        crop_prefix="1991fpc",
    ),
    # 183 ch.6 — 276(Bohaty, ch.9)과 같은 권. 케르겔렌 고원 Site 1140 하부 올리고세~
    # 중기 마이오세 규조 생층서. 디지털 권, 캡션이 도판 위
    "2003_arney_odp183_kerguelen_oligocene_miocene": dict(
        atlas_key="2003-arney-kerguelen",
        title="Arney, J.E., McGonigal, K.L., Ladner, B.C. & Wise, S.W. (2003) "
              "케르겔렌 고원 ODP Site 1140 하부 올리고세~중기 마이오세 규조 생층서 "
              "(Proc. ODP Sci. Results 183, ch.6 · doi:10.2973/odp.proc.sr.183.009.2003)",
        short="2003 Arney 케르겔렌",
        crop_prefix="2003arn",
    ),
    # 북서태평양 ODP Site 1179 상부 마이오세~플라이스토세 규조 생층서(P38 · B 묶음).
    # 디지털 권 — 도판 P1~P10(P11 은 규질편모조라 뺐다)
    "2005_winter_odp191_northwest_pacific": dict(
        atlas_key="2005-winter-nwpacific",
        title="Winter, D., Arney, J. & Wise, S.W., Jr. (2005) 북서태평양 ODP Leg 191 "
              "상부 마이오세~플라이스토세 규조 생층서 "
              "(Proc. ODP Sci. Results 191, ch.2 · doi:10.2973/odp.proc.sr.191.009.2005)",
        short="2005 Winter 북서태평양",
        crop_prefix="2005win",
    ),
    # 북서태평양 ODP Hole 1149A 플라이오세~후기 플라이스토세 규조(P38 · B 묶음).
    # data report — 도판 P1~P9
    "2002_olschesky_laws_odp185_nwpacific": dict(
        atlas_key="2002-olschesky-nwpacific",
        title="Olschesky, K.S. & Laws, R.A. (2002) 북서태평양 ODP Leg 185 Hole 1149A "
              "플라이오세~후기 플라이스토세 규조 생층서 자료 "
              "(Proc. ODP Sci. Results 185, ch.2 · doi:10.2973/odp.proc.sr.185.007.2002)",
        short="2002 Olschesky 북서태평양",
        crop_prefix="2002ols",
    ),
    # 산리쿠 앞바다(일본 해구 육지 쪽) ODP Site 1150·1151 — 플라이오세 Thalassiosira
    # trifulta 무리 LM·SEM 도판 넷(P38 · B 묶음)
    "2003_maruyama_shiono_odp186_sanriku": dict(
        atlas_key="2003-maruyama-sanriku",
        title="Maruyama, T. & Shiono, M. (2003) 북서태평양 ODP Site 1150·1151 "
              "중기 마이오세~플라이스토세 규조 생층서 "
              "(Proc. ODP Sci. Results 186, ch.2 · doi:10.2973/odp.proc.sr.186.106.2003)",
        short="2003 Maruyama 산리쿠",
        crop_prefix="2003mar",
    ),
    # 북서태평양 디트로이트 해산 ODP Hole 884B 올리고세~전기 중기 마이오세 규조
    # (P38 · B 묶음). 스캔 권 — 도판 Plate 1~9, 새 종 Thalassiosira praefraga
    "1995_gladenkov_barron_odp145_detroit": dict(
        atlas_key="1995-gladenkov-detroit",
        title="Gladenkov, A.Y. & Barron, J.A. (1995) 북서태평양 디트로이트 해산 ODP Hole 884B "
              "올리고세~전기 중기 마이오세 규조 생층서 "
              "(Proc. ODP Sci. Results 145, ch.2 · doi:10.2973/odp.proc.sr.145.105.1995)",
        short="1995 Gladenkov 디트로이트",
        crop_prefix="1995gla",
    ),
    # 동태평양 파나마 분지 DSDP Site 157·158 중기 마이오세~상부 플라이스토세
    # 규질편모조·규조 층서(P38 · C 묶음). 스캔 권 — 캡션은 짝수 쪽, 도판은 홀수 쪽.
    # Plate 1~7 은 규질편모조라 안 넣었다(규조는 Plate 8~17)
    "1973_bukry_foster_dsdp16_panama_basin": dict(
        atlas_key="1973-bukry-panama",
        title="Bukry, D. & Foster, J.H. (1973) 동태평양 파나마 분지 DSDP Leg 16 "
              "규질편모조·규조 층서 "
              "(Init. Rep. DSDP 16, ch.29 · doi:10.2973/dsdp.proc.16.129.1973)",
        short="1973 Bukry 파나마 분지",
        crop_prefix="1973buk",
    ),
    # 북대서양 버뮤다 라이즈 ODP Hole 1063D 플라이스토세 규조(P38 · C 묶음).
    # data report — 도판 P1~P14, 캡션이 도판 위에 같이 있다
    "2001_winter_odp172_bermuda_rise": dict(
        atlas_key="2001-winter-bermuda",
        title="Winter, D. (2001) 북대서양 버뮤다 라이즈 ODP Leg 172 Hole 1063D "
              "규조 생층서 자료와 도판 "
              "(Proc. ODP Sci. Results 172, ch.8)",
        short="2001 Winter 버뮤다 라이즈",
        crop_prefix="2001win",
    ),
    # 프램 해협 Hole 908A · 북동 그린란드 대륙주변부 Hole 913B 후기 팔레오진 규조
    # (P38 · C 묶음). 디지털 권 — 캡션이 도판 아래 같은 쪽에 있다
    "1996_scherer_koc_odp151_norwegian_greenland": dict(
        atlas_key="1996-scherer-greenland",
        title="Scherer, R.P. & Koç, N. (1996) 북부 노르웨이-그린란드해 ODP Leg 151 "
              "후기 팔레오진 규조 생층서와 고환경 "
              "(Proc. ODP Sci. Results 151, ch.5 · doi:10.2973/odp.proc.sr.151.155.1996)",
        short="1996 Scherer 그린란드해",
        crop_prefix="1996sch",
    ),
    # 남대서양 케이프 분지 DSDP Hole 524 후기 팔레오세(NP9) 규조(P38 · C 묶음).
    # 스캔 권 — 캡션이 도판 아래 같은 쪽에 있다. Plate 9(박편 사진)는 뺐다
    "1984_gombos_dsdp73_cape_basin": dict(
        atlas_key="1984-gombos-cape",
        title="Gombos, A.M., Jr. (1984) 남대서양 케이프 분지 DSDP Leg 73 Hole 524 "
              "후기 팔레오세 규조 "
              "(Init. Rep. DSDP 73, ch.16 · doi:10.2973/dsdp.proc.73.116.1984)",
        short="1984 Gombos 케이프 분지",
        crop_prefix="1984gom",
    ),
    # 동인도양 티모르 해구 DSDP Site 262 플라이스토세 규조(P38 · C 묶음).
    # 스캔 권 — 캡션은 짝수 쪽, 도판은 다음 홀수 쪽. Plate 4~7 은 전자현미경
    "1974_jouse_kazarina_dsdp27_timor": dict(
        atlas_key="1974-jouse-timor",
        title="Jousé, A.P. & Kazarina, G.H. (1974) 티모르 해구 DSDP Leg 27 Site 262 "
              "플라이스토세 규조 "
              "(Init. Rep. DSDP 27, ch.42 · doi:10.2973/dsdp.proc.27.142.1974)",
        short="1974 Jousé 티모르 해구",
        crop_prefix="1974jou",
    ),
    # 지중해 DSDP Leg 13 의 제4기·플라이오세 규조(P38 · C 묶음). 스캔 권 — 캡션은
    # 홀수 쪽, 도판은 다음 짝수 쪽. 규질편모조·에브리디아·해면 골편·식물규소체는 뺐다
    "1973_hajos_dsdp13_mediterranean": dict(
        atlas_key="1973-hajos-mediterranean",
        title="Hajós, M. (1973) 지중해 DSDP Leg 13 규조 "
              "(Init. Rep. DSDP 13 pt.2, ch.34.5 · doi:10.2973/dsdp.proc.13.134-5.1973)",
        short="1973 Hajós 지중해",
        crop_prefix="1973haj",
    ),
    # DSDP Leg 35 보고서의 부록 III — 남태평양 표층 플랑크톤 규조(P38 아홉째 편).
    # 274(Schrader 본문)와 같은 권이지만 저자·주제가 달라 도감을 따로 둔다.
    # 캡션은 짝수 쪽, 도판은 홀수 쪽이다
    "1976_fenner_dsdp35_plankton_southpacific": dict(
        atlas_key="1976-fenner-plankton",
        title="Fenner, J., Schrader, H.-J. & Wienigk, H. (1976) 남태평양 규조 식물플랑크톤 — "
              "조성과 남극수렴대의 관계, 고생태적 의미 "
              "(Init. Rep. DSDP 35, appendix III)",
        short="1976 Fenner 남태평양 플랑크톤",
        crop_prefix="1976fen",
    ),
    # 같은 권의 부록 IV — DSDP Leg 29 태즈먼해·남태즈먼 융기 상부 에오세~하부
    # 올리고세 규조(P38 열째 편). 새 종(`n. sp.`)이 많다. Plate 18 과 Plate 25 의
    # 15~19 는 규조가 아니라(archaeomonad·규질편모조류) 안 넣었다
    "1976_hajos_dsdp35_tasman_eocene": dict(
        atlas_key="1976-hajos-tasman",
        title="Hajós, M. (1976) 남서태평양 DSDP Leg 29 상부 에오세~하부 올리고세 규조·"
              "Archaeomonadaceae·규질편모조류 (Init. Rep. DSDP 35, appendix IV)",
        short="1976 Hajós 태즈먼",
        crop_prefix="1976haj",
    ),
    "1991_baldauf_barron_odp119_kerguelen_prydz": dict(
        atlas_key="1991-baldauf-kerguelen",
        title="Baldauf, J.G. & Barron, J.A. (1991) 케르겔렌 고원·프리즈만 ODP Leg 119 "
              "규조 생층서 (Proc. ODP Sci. Results 119, ch.29 · "
              "doi:10.2973/odp.proc.sr.119.135.1991)",
        short="1991 Baldauf 케르겔렌",
        crop_prefix="1991bal",
    ),
    # 남태평양 DSDP Leg 29 Site 275 후기 백악기 규조(P38 아홉째 편). 새 종이 많고
    # TEM·SEM 도판이 절반이다. 규조 아닌 도판(Archaeomonadaceae·규질편모조류)은 뺐다
    "1975_hajos_dsdp29_cretaceous": dict(
        atlas_key="1975-hajos-cretaceous",
        title="Hajós, M. (1975) 남태평양 DSDP Leg 29 Site 275 후기 백악기 규조 "
              "(Init. Rep. DSDP 29, ch.26 · doi:10.2973/dsdp.proc.29.126.1975)",
        short="1975 Hajós 백악기",
        crop_prefix="1975haj",
    ),
    # 동북태평양 중위도(캘리포니아 앞바다) DSDP Leg 63 마이오세 규조(P38 B 묶음). Annellus californicus var. hannai 등의 원기재 도판이다
    "1981_barron_dsdp63_eastern_north_pacific": dict(
        atlas_key="1981-barron-eastpacific",
        title="Barron, J.A. (1981) 동북태평양 중위도 DSDP Leg 63 후기 신생대 규조 생층서 (Init. Rep. DSDP 63, ch.13 · doi:10.2973/dsdp.proc.63.113.1981)",
        short="1981 Barron 동북태평양",
        crop_prefix="1981bar",
    ),
    # 북서태평양 중위도 DSDP Leg 86(Site 577~581) 신제3기 규조(P38 B 묶음). 새 이름 없이 마이오세~제4기 지표종을 모은 도판이다
    "1985_koizumi_tanimura_dsdp86_western_north_pacific": dict(
        atlas_key="1985-koizumi-westpacific",
        title="Koizumi, I. & Tanimura, Y. (1985) 북서태평양 중위도 DSDP Leg 86 신제3기 규조 생층서 (Init. Rep. DSDP 86, ch.9 · doi:10.2973/dsdp.proc.86.109.1985)",
        short="1985 Koizumi 북서태평양",
        crop_prefix="1985koi",
    ),
    # 일본 해구 서쪽 사면(일본 동북 앞바다) DSDP Leg 57 Site 438·439 의 하부 마이오세~제4기 규조(P38 B 묶음). Thalassiosira nidulus var. delicata 의 원기재 도판이다
    "1980_barron_dsdp57_off_northeast_japan": dict(
        atlas_key="1980-barron-japantrench",
        title="Barron, J.A. (1980) 일본 동북 앞바다 DSDP Leg 57 하부 마이오세~제4기 규조 생층서 (Init. Rep. DSDP 56/57 pt.2, ch.17 · doi:10.2973/dsdp.proc.5657.117.1980)",
        short="1980 Barron 일본 동북 앞바다",
        crop_prefix="1980bar",
    ),
    # 서태평양 연변(일본해·필리핀해) DSDP Leg 31 Site 299·301·302 의 플라이오세~플라이스토세 규조(P38 B 묶음). 도판의 시료는 전부 동해(일본해) 시추공이다
    "1975_koizumi_dsdp31_western_pacific_margin": dict(
        atlas_key="1975-koizumi-westmargin",
        title="Koizumi, I. (1975) 서태평양 연변 DSDP Leg 31 신제3기 규조 (Init. Rep. DSDP 31, ch.39 · doi:10.2973/dsdp.proc.31.139.1975)",
        short="1975 Koizumi 서태평양 연변",
        crop_prefix="1975koi",
    ),
    # 북서태평양 DSDP Leg 32 Site 303·310 의 상부 마이오세~플라이스토세 규조(P38 B 묶음). 크롭 표시는 Leg 31 편과 겹쳐 1975kon
    "1975_koizumi_dsdp32_northwestern_pacific": dict(
        atlas_key="1975-koizumi-nwpacific",
        title="Koizumi, I. (1975) 북서태평양 DSDP Leg 32 신제3기 규조 (Init. Rep. DSDP 32, ch.36 · doi:10.2973/dsdp.proc.32.136.1975)",
        short="1975 Koizumi 북서태평양",
        crop_prefix="1975kon",
    ),
    # 북서태평양 엠퍼러 해산열(Suiko 해산) DSDP Leg 55 Site 433 의 상부 마이오세~플라이오세 규조(P38 B 묶음). Nitzschia suikoensis · Thalassiosira borealis · T. jacksonii · T. opposita 의 원기재 도판이다
    "1980_koizumi_dsdp55_emperor_seamounts": dict(
        atlas_key="1980-koizumi-emperor",
        title="Koizumi, I. (1980) 엠퍼러 해산열 DSDP Leg 55 신제3기 규조 (Init. Rep. DSDP 55, ch.13 · doi:10.2973/dsdp.proc.55.113.1980)",
        short="1980 Koizumi 엠퍼러 해산열",
        crop_prefix="1980koi",
    ),
    # 북서태평양 기요(평정해산) 다섯 ODP Leg 144 의 제4기 규조(P38 B 묶음). 해면 침골·와편모조류·식물규소체 도판은 빼고 규조 그림만 넣었다
    "1995_fenner_odp144_western_pacific_guyots": dict(
        atlas_key="1995-fenner-guyots",
        title="Fenner, J. (1995) 북서태평양 기요 다섯의 상부 신제3기 규질 미화석 — 규조 중심 (Proc. ODP Sci. Results 144, ch.3 · doi:10.2973/odp.proc.sr.144.003.1995)",
        short="1995 Fenner 서태평양 기요",
        crop_prefix="1995fen",
    ),
    # 흑해 DSDP Leg 42B (Site 379·380·381) 의 제4기~신제3기 규조(P38 C 묶음). 담수·기수
    # 규조(Stephanodiscus·Melosira·Cyclotella)가 많다. 황금색조류 포낭·규질편모조·
    # ebridian 그림은 뺐다
    "1978_schrader_dsdp42_black_sea": dict(
        atlas_key="1978-schrader-blacksea",
        title="Schrader, H.-J. (1978) 흑해 제4기~신제3기 — 규조·규질편모조·ebridian·황금색조류 고생태 (Init. Rep. DSDP 42B, ch.41 · doi:10.2973/dsdp.proc.42-2.141.1978)",
        short="1978 Schrader 흑해",
        crop_prefix="1978sch",
    ),
    # 같은 권 다음 장. 흑해 후기 신생대 규조대와 고지리 — 대부분 SEM 사진이고,
    # Stephanodiscus pontica · Cyclotella servant-vildary 같은 흑해 고유 화석종이 많다.
    # Archaeomonas·Hermesinum·Distephanus 그림은 뺐다
    "1978_jouse_mukhina_dsdp42_black_sea": dict(
        atlas_key="1978-jouse-blacksea",
        title="Jousé, A. P. & Mukhina, V. V. (1978) 흑해 후기 신생대 규조대와 고지리 (Init. Rep. DSDP 42B, ch.42 · doi:10.2973/dsdp.proc.42-2.142.1978)",
        short="1978 Jousé·Mukhina 흑해",
        crop_prefix="1978jou",
    ),
    # 열대 인도양 DSDP Leg 24 Site 238(중앙 인도양 해령 동쪽)의 신생대 규조(P38 C 묶음). Thalassiosira burckliana·T. convexa var. aspinosa·T. miocenica·Nitzschia indica·Roperia praetesselata 의 원기재 도판이다. Plate 13(처트 단면)은 뺐다
    "1974_schrader_dsdp24_tropical_indian": dict(
        atlas_key="1974-schrader-indian",
        title="Schrader, H.-J. (1974) 열대 인도양 DSDP Leg 24 신생대 부유 규조 층서 (Init. Rep. DSDP 24, ch.22 · doi:10.2973/dsdp.proc.24.122.1974)",
        short="1974 Schrader 열대 인도양",
        crop_prefix="1974sch",
    ),
    # 북대서양 서쪽 블레이크 노즈·블레이크-바하마 분지 DSDP Leg 44 Site 389~391 의 에오세·마이오세 규조(P38 C 묶음). 장의 중심은 코콜리스·규질편모조·해면 골편이고 규조 그림은 Plate 9·15~19 에만 있다 — 규조가 아닌 그림은 뺐다
    "1978_bukry_dsdp44_blake_nose": dict(
        atlas_key="1978-bukry-blakenose",
        title="Bukry, D. (1978) 북대서양 블레이크 노즈 DSDP Leg 44 신생대 코콜리스·규질편모조·규조 층서 — 규조 도판 (Init. Rep. DSDP 44, ch.37 · doi:10.2973/dsdp.proc.44.137.1978)",
        short="1978 Bukry 블레이크 노즈",
        crop_prefix="1978buk",
    ),
    # 북대서양 중·고위도 DSDP Leg 94 신제3기·제4기 규조 생층서(P38 · C 묶음).
    # 스캔 권 — 캡션이 도판 아래 같은 쪽
    "1987_baldauf_dsdp94_north_atlantic": dict(
        atlas_key="1987-baldauf-northatlantic",
        title="Baldauf, J.G. (1987) 북대서양 중·고위도 DSDP Leg 94 규조 생층서 "
              "(Init. Rep. DSDP 94, ch.15 · doi:10.2973/dsdp.proc.94.115.1987)",
        short="1987 Baldauf 북대서양",
        crop_prefix="1987bal",
    ),
    # 남서태평양 채텀 라이즈 Site 594 중기 마이오세~제4기 규조 생층서(P38 · C 묶음).
    # 스캔 권 — 캡션이 도판 아래 같은 쪽
    "1986_ciesielski_dsdp90_chatham_rise": dict(
        atlas_key="1986-ciesielski-chatham",
        title="Ciesielski, P.F. (1986) 남서태평양 채텀 라이즈 DSDP Site 594 "
              "중기 마이오세~제4기 규조 생층서 "
              "(Init. Rep. DSDP 90, ch.15 · doi:10.2973/dsdp.proc.90.115.1986)",
        short="1986 Ciesielski 채텀 라이즈",
        crop_prefix="1986cie",
    ),
    # 중미 해구·사면 DSDP Leg 84 신생대 규조 생층서(P38 · C 묶음).
    # 스캔 권 — 캡션이 도판 아래 같은 쪽
    "1985_winsborough_abbott_dsdp84_middle_america_trench": dict(
        atlas_key="1985-winsborough-middleamerica",
        title="Winsborough, B. & Abbott, W.H. (1985) 중미 해구·사면 DSDP Leg 84 "
              "신생대 규조 생층서 "
              "(Init. Rep. DSDP 84, ch.12 · doi:10.2973/dsdp.proc.84.112.1985)",
        short="1985 Winsborough 중미 해구",
        crop_prefix="1985win",
    ),
    # 남오스트레일리아 앞바다 ODP Leg 182 Site 1128 의 올리고세 규조(P38 C 묶음). 방산충 도판 P1·P2 는 뺐고 규조 P3·P4 만 넣는다
    "2003_sanfilippo_fourtanier_odp182_australian_bight": dict(
        atlas_key="2003-sanfilippo-australianbight",
        title="Sanfilippo, A. & Fourtanier, E. (2003) 그레이트 오스트레일리안 바이트 ODP Leg 182 Site 1128 올리고세 방산충·규조·에브리디안 — 규조 도판 (Proc. ODP Sci. Results 182, ch.2)",
        short="2003 Sanfilippo·Fourtanier 오스트레일리안 바이트",
        crop_prefix="2003san",
    ),
    # 북대서양 아이슬란드 고원 ODP Site 907 의 Chaetoceros 휴면포자(P38 C 묶음). 도판 넷이 전부 저자들의 비공식 무리(A1·A2·B~F)다
    "1996_stabell_koc_odp151_iceland_plateau": dict(
        atlas_key="1996-stabell-iceland",
        title="Stabell, B. & Koç, N. (1996) 아이슬란드 고원 ODP Site 907 최근~중기 마이오세 규조 생산성 — Chaetoceros 휴면포자 도판 (Proc. ODP Sci. Results 151, ch.29 · doi:10.2973/odp.proc.sr.151.137.1996)",
        short="1996 Stabell·Koç 아이슬란드 고원",
        crop_prefix="1996sta",
    ),
    # 동인도양 브로큰 리지 ODP Site 752 의 팔레오세·에오세 규조(P38 C 묶음). 같은 권 ch.7(적도 인도양)도 Fourtanier 1991 이라 크롭 표시를 1991fpe 로 비켰다
    "1991_fourtanier_odp121_eastern_indian": dict(
        atlas_key="1991-fourtanier-eastindian",
        title="Fourtanier, E. (1991) 동인도양 ODP Site 752 팔레오세·에오세 규조 생층서와 분류 (Proc. ODP Sci. Results 121, ch.6 · doi:10.2973/odp.proc.sr.121.136.1991)",
        short="1991 Fourtanier 동인도양",
        crop_prefix="1991fpe",
    ),
    # 남대서양 브라질 분지·리우그란데 융기 DSDP Leg 72 의 상부 올리고세~하부 마이오세 규조(P38 C 묶음). 같은 해 Gombos 의 DSDP 71 두 장과 크롭 표시가 겹쳐 1983grg 로 비켰다
    "1983_gombos_dsdp72_rio_grande": dict(
        atlas_key="1983-gombos-riogrande",
        title="Gombos, A.M., Jr. (1983) 남대서양 브라질 분지·리우그란데 융기 DSDP Leg 72 Hole 515B·516F 상부 올리고세~하부 마이오세 규조 (Init. Rep. DSDP 72, ch.36 · doi:10.2973/dsdp.proc.72.136.1983)",
        short="1983 Gombos 리우그란데 융기",
        crop_prefix="1983grg",
    ),
    # 적도 태평양 ODP Leg 199 Site 1220 의 올리고세 규조 생층서(P38 C 묶음)
    "2004_barron_fourtanier_bohaty_odp199_equatorial_pacific": dict(
        atlas_key="2004-barron-eqpacific",
        title="Barron, J.A., Fourtanier, E. & Bohaty, S.M. (2004) 적도 태평양 ODP Leg 199 Site 1220 의 올리고세 규조 생층서 (Proc. ODP Sci. Results 199, ch.6)",
        short="2004 Barron 외 적도 태평양",
        crop_prefix="2004bar",
    ),
    # 북동태평양 산타바버라 분지 ODP Site 893 의 지난 11만 4천 년 규조(P38 C 묶음).
    # 디지털 권 — 캡션이 도판 아래 같은 쪽에 있다(Plate 1~5)
    "1995_hemphill_haley_fourtanier_odp146_santa_barbara": dict(
        atlas_key="1995-hemphill-santabarbara",
        title="Hemphill-Haley, E. & Fourtanier, E. (1995) 산타바버라 분지 ODP Site 893 11만 4천 년 규조 기록 (Proc. ODP Sci. Results 146 Pt.2, ch.17 · doi:10.2973/odp.proc.sr.146-2.280.1995)",
        short="1995 Hemphill-Haley 산타바버라",
        crop_prefix="1995hem",
    ),
    # 적도 인도양 ODP Site 758 규조 생층서(P38 C 묶음). 디지털 권 — 캡션이 도판 아래
    "1991_fourtanier_odp121_equatorial_indian": dict(
        atlas_key="1991-fourtanier-indian",
        title="Fourtanier, E. (1991) 적도 인도양 ODP Site 758 규조 생층서 (Proc. ODP Sci. Results 121, ch.7 · doi:10.2973/odp.proc.sr.121.137.1991)",
        short="1991 Fourtanier 적도 인도양",
        crop_prefix="1991fou",
    ),
    # 서인도양 ODP Leg 115 · DSDP Site 219·236 의 에오세·올리고세 규조(P38 C 묶음)
    "1990_fenner_mikkelsen_odp115_western_indian": dict(
        atlas_key="1990-fenner-westindian",
        title="Fenner, J. & Mikkelsen, N. (1990) 서인도양 에오세·올리고세 규조 — 분류·층서·고생태 (Proc. ODP Sci. Results 115, ch.24 · doi:10.2973/odp.proc.sr.115.207.1990)",
        short="1990 Fenner 서인도양",
        crop_prefix="1990fen",
    ),
    # 과테말라 앞바다 중미 해구 DSDP Leg 67 Site 494~499 의 플라이오세·플라이스토세 규조(P38 C 묶음)
    "1982_jouse_dsdp67_middle_america_trench": dict(
        atlas_key="1982-jouse-guatemala",
        title="Jousé, A. P., Kazarina, G. Kh. & Mukhina, V. V. (1982) 과테말라 앞바다 중미 해구 플라이오세·플라이스토세 규조 분포 (Init. Rep. DSDP 67, ch.14 · doi:10.2973/dsdp.proc.67.114.1982)",
        short="1982 Jousé 중미 해구",
        crop_prefix="1982jou",
    ),
    # 북서대서양 DSDP Hole 417A 에오세 규조·해면 골편(P38 C 묶음). 도판 하나에서 규조 1~10 만
    "1980_bukry_dsdp51_northwest_atlantic": dict(
        atlas_key="1980-bukry-northwestatlantic",
        title="Bukry, D. (1980) 북서대서양 DSDP Site 417·418 에오세 규조와 규질 해면 골편 "
              "(Init. Rep. DSDP 51–53, ch.18 · doi:10.2973/dsdp.proc.515253.118.1980)",
        short="1980 Bukry 북서대서양",
        crop_prefix="1980buk",
    ),
    # 남대서양·적도 태평양·인도양 에오세 중기~올리고세 부유 규조(P38 C 묶음)
    "1984_fenner_dsdp75_paleogene_planktonic": dict(
        atlas_key="1984-fenner-paleogene",
        title="Fenner, J. (1984) 남대서양·적도 태평양·인도양 DSDP 시추공의 "
              "에오세 중기~올리고세 부유 규조 층서 "
              "(Init. Rep. DSDP 75, ch.49 · doi:10.2973/dsdp.proc.75.149.1984)",
        short="1984 Fenner 고제3기 부유 규조",
        crop_prefix="1984fen",
    ),
    # 벵골 선상지 끝 ODP Site 717 황철석화 규조(P38 C 묶음)
    "1990_kaczmarska_ehrman_odp116_bengal_fan": dict(
        atlas_key="1990-kaczmarska-bengalfan",
        title="Kaczmarska, I. & Ehrman, J.M. (1990) 벵골 선상지 끝 퇴적물의 황철석화 규조 "
              "(Proc. ODP Sci. Results 116, ch.20 · doi:10.2973/odp.proc.sr.116.129.1990)",
        short="1990 Kaczmarska 벵골 선상지",
        crop_prefix="1990kac",
    ),
    # 뉴저지 대륙 주변부 ODP Leg 150 중신세 규조 생층서(P38 C 묶음)
    "1996_burckle_odp150_new_jersey": dict(
        atlas_key="1996-burckle-newjersey",
        title="Burckle, L.H. (1996) 뉴저지 대륙 주변부 ODP Leg 150 규조 생층서 "
              "(Proc. ODP Sci. Results 150, ch.2 · doi:10.2973/odp.proc.sr.150.005.1996)",
        short="1996 Burckle 뉴저지",
        crop_prefix="1996bur",
    ),
    # 아이슬란드해 ODP Leg 151 Site 907 신제3기 규조 생층서(P38 · C 묶음). 디지털 낱장 SEM
    "1996_koc_scherer_odp151_iceland_sea": dict(
        atlas_key="1996-koc-iceland",
        title="Koç, N. & Scherer, R.P. (1996) 아이슬란드해 ODP Site 907 "
              "신제3기 규조 생층서 "
              "(Proc. ODP Sci. Results 151, ch.4 · doi:10.2973/odp.proc.sr.151.108.1996)",
        short="1996 Koç 아이슬란드해",
        crop_prefix="1996koc",
    ),
    # 서적도 태평양 온통자바 ODP Hole 806B 제4기 규조 생산·보존(P38 · C 묶음). 디지털 낱장
    "1993_lange_berger_odp130_ontong_java": dict(
        atlas_key="1993-lange-ontongjava",
        title="Lange, C.B. & Berger, W.H. (1993) 서적도 태평양 ODP Hole 806B "
              "제4기 규조 생산·보존 "
              "(Proc. ODP Sci. Results 130, ch.30 · doi:10.2973/odp.proc.sr.130.011.1993)",
        short="1993 Lange 온통자바",
        crop_prefix="1993lan",
    ),
    # 래브라도해 DSDP 112·ODP 647A 올리고세 규조 생층서(P38 · C 묶음). 검은 바탕 낱장
    "1989_baldauf_monjanel_odp105_labrador_oligocene": dict(
        atlas_key="1989-baldauf-labrador",
        title="Baldauf, J.G. & Monjanel, A.-L. (1989) 래브라도해 DSDP Site 112·ODP Hole 647A "
              "올리고세 규조 생층서 "
              "(Proc. ODP Sci. Results 105, ch.20 · doi:10.2973/odp.proc.sr.105.129.1989)",
        short="1989 Baldauf 래브라도해",
        crop_prefix="1989bal",
    ),
    # 배핀만·래브라도해 ODP Site 645·646 마이오세~홀로세 규조 생층서(P38 · C 묶음)
    "1989_monjanel_baldauf_odp105_baffin_labrador": dict(
        atlas_key="1989-monjanel-baffin",
        title="Monjanel, A.-L. & Baldauf, J.G. (1989) 배핀만·래브라도해 ODP Site 645·646 "
              "마이오세~홀로세 규조 생층서 "
              "(Proc. ODP Sci. Results 105, ch.19 · doi:10.2973/odp.proc.sr.105.127.1989)",
        short="1989 Monjanel 배핀만",
        crop_prefix="1989mon",
    ),
    # 벵겔라 해류 DSDP Leg 75 규조(P38 · C 묶음). 스캔 낱장 SEM — 부분 확대가 많다
    "1984_sancetta_dsdp75_benguela": dict(
        atlas_key="1984-sancetta-benguela",
        title="Sancetta, C. (1984) 벵겔라 해류 DSDP Leg 75 규조 "
              "(Init. Rep. DSDP 75, ch.15 · doi:10.2973/dsdp.proc.75.115.1984)",
        short="1984 Sancetta 벵겔라",
        crop_prefix="1984san",
    ),
    # 남대서양 중앙 DSDP Hole 520 후기 신제3기 규조·규조 연니(P38 · C 묶음).
    # 같은 권 ch.16(1984 Gombos 케이프 분지)이 `1984gom` 을 써서 CROP_TAG `1984gsa` 다
    "1984_gombos_dsdp73_south_atlantic": dict(
        atlas_key="1984-gombos-southatlantic",
        title="Gombos, A.M. Jr. (1984) 남대서양 중앙 DSDP Hole 520 "
              "후기 신제3기 규조와 규조 연니 "
              "(Init. Rep. DSDP 73, ch.15 · doi:10.2973/dsdp.proc.73.115.1984)",
        short="1984 Gombos 남대서양",
        crop_prefix="1984gsa",
    ),
    # 필리핀해 DSDP Leg 59·60 플라이오세·제4기 규조 등(P38 · C 묶음). 규조 도판만 넣었다
    "1982_martini_dsdp60_philippine_sea": dict(
        atlas_key="1982-martini-philippine",
        title="Martini, E. (1982) 필리핀해 DSDP Leg 59·60 플라이오세·제4기 규조·"
              "규질편모조·해면 골편·내골격 와편모조 "
              "(Init. Rep. DSDP 60, ch.29)",
        short="1982 Martini 필리핀해",
        crop_prefix="1982mar",
    ),
    # 메시니안 말 지중해 기수·담수 환경 규조(P38 · C 묶음). 스캔 — 캡션 짝수 쪽 · 도판 홀수 쪽.
    # `1978sch` 는 1978 Schrader 흑해가 써서 CROP_TAG `1978sge` 다
    "1978_schrader_gersonde_dsdp42a_messinian": dict(
        atlas_key="1978-schrader-messinian",
        title="Schrader, H.-J. & Gersonde, R. (1978) 메시니안 말 지중해 기수~담수 환경의 "
              "규조 증거 "
              "(Init. Rep. DSDP 42A, ch.34 · doi:10.2973/dsdp.proc.42-1.134.1978)",
        short="1978 Schrader 메시니안",
        crop_prefix="1978sge",
    ),
    # 북대서양 가더 드리프트 ODP Site 983 고해상 플라이스토세 규조 생층서(P38 · C 묶음)
    "1999_koc_hodell_odp162_gardar_drift": dict(
        atlas_key="1999-koc-gardar",
        title="Koç, N., Hodell, D.A., Kleiven, H. & Labeyrie, L. (1999) 가더 드리프트 "
              "ODP Site 983 고해상 플라이스토세 규조 생층서 "
              "(Proc. ODP Sci. Results 162, ch.4)",
        short="1999 Koç 가더 드리프트",
        crop_prefix="1999koc",
    ),
    # ── PaperMeister 에만 있는 문헌 (365) — PDF 가 없어 도판 이미지로 자른다.
    # `pm_figures` 는 도판 번호 → PM 의 그림 번호다
    "1988_kim_park_marian_cove": dict(
        atlas_key="1988-kim-mariancove",
        title="Kim, W.H. & Park, B.-K. (1988) 킹조지섬 마리안 소만 후기 제4기 해양 규조 "
              "(J. Paleont. Soc. Korea)",
        short="1988 Kim & Park 마리안 소만", crop_prefix="1988kim",
        pm_sha256="bbced463f78951d213518be08a82dfc9f3b90cebe15424f1608378f83142e5fa",
        pm_figures={1: 75735, 2: 75736, 3: 75737, 4: 75738, 5: 75739},
    ),
    "1988_koizumi_proto_japan_sea": dict(
        atlas_key="1988-koizumi-protojapansea",
        title="Koizumi, I. (1988) 전기 마이오세 원시 동해의 규조 "
              "(J. Paleont. Soc. Korea)",
        short="1988 Koizumi 원시 동해", crop_prefix="1988koi",
        pm_sha256="dddbe2318d197708ae77dd60723b59d328dd3377602e045ad8ae20dfc35c9aa8",
        pm_figures={1: 91388, 2: 91389},
    ),
    "2013_shiomi_kesennuma_bay": dict(
        atlas_key="2013-shiomi-kesennuma",
        title="塩見良三 외 (2013) 게센누마만과 주변 표층 퇴적물의 규조 유해 군집 (化石)",
        short="2013 塩見 게센누마만", crop_prefix="2013shi",
        pm_sha256="4089d2af0db50ac1c7e33552b9a22c79d17863eeb87bf5f907b23429e8e61180",
        pm_figures={19: 26622, 20: 26623},
    ),
    "2014_shimada_mesozoic_diatoms": dict(
        atlas_key="2014-shimada-mesozoic",
        title="嶋田智恵子 외 (2014) 중생대 규조 화석 연구의 여러 모습 (化石)",
        short="2014 嶋田 중생대 규조", crop_prefix="2014shi",
        pm_sha256="a269426d952ac71c72493f3eb9d045e70e4c649a3b569639fbf71cd3ac14bbd4",
        pm_figures={4: 66322},
    ),
}

# 크롭 파일 이름 (`sync_paper_plate_images.NAME_RE` 와 같다)
CROP_NAME = re.compile(r"^plate_(?P<prefix>[a-z0-9]+)_pl(?P<plate>\d+)"
                       r"_fig(?P<fig>[0-9A-Za-z]+)_.*\.png$")
APPROX_NOTE = "그림 보기는 이 도판에 실린 이 종의 사진 중 하나다 — 그림 번호는 안 짚었다"

# 캡션의 속명 약자 → 온전한 속. **사람이 원문으로 확인한 것**이라 `build()` 의
# "바로 앞의 같은 글자 속" 규칙과 대조하는 검산표다(둘 다 맞아야 쓴다).
# 2017 은 devlog 169 가 부록 표(Table 1)로 검산했고, 2001 은 같은 논문의 다른
# 그림이 온전한 이름으로 확인해 준다(pl.1 fig.32 `Cocconeis fasciolata` ·
# pl.2 fig.1·3 `Thalassiosira antarctica`·`eccentrica` · pl.1 fig.25
# `Fragilariopsis ritscheri`). 약자가 있는 논문만 적는다 — 없는 논문에서
# 약자가 나오면 표에 없어 멈춘다
GENUS_ABBREV = {
    "2017_yun_ulleung_basin": {
        "C.": "Coscinodiscus", "A.": "Actinocyclus",
        "T.": "Thalassiosira", "Th.": "Thalassionema",
    },
    "2001_park_bransfield_paleoenv": {
        "C.": "Cocconeis", "T.": "Thalassiosira", "F.": "Fragilariopsis",
    },
    # Pl.12 fig.15 "(15) A. actinochilus?" — 바로 앞 그림이 Actinocyclus sp. C 다
    "1992_harwood_maruyama_odp120_kerguelen": {"A.": "Actinocyclus"},
}

# 속 자리의 약자 — 대문자로 시작해 점으로 끝나는 첫 낱말(`C.`·`Th.`)
ABBREV = re.compile(r"^([A-Z][a-z]?)\.(?=\s)")


# 속·종을 다 모른다는 표기 — 원문에 `Gen. et. sp.` 처럼 점이 하나 더 찍힌 것도 있고,
# 1992 Harwood & Maruyama 는 `Genus et species indet. #2` 처럼 풀어 쓴다
# 1983 Gombos(P38)는 `Genus and species uncertain #1` 로 쓴다
# 1978 Dzinoridze 외(P38)는 종 없이 `Genus indet.` 로만 쓴다
# 2001 Winter(P38)는 `et` 없이 `Gen. sp. indet.` 로 쓴다
INDET = re.compile(r"^Gen(?:\.|us) (?:(?:(?:et\.?|and) )?(?:sp\.|species) )?(?:indet\.|uncertain)")


def expand_abbrev(caps: dict, table: dict) -> dict[tuple[int, object], str]:
    """(도판, 그림) → 원문 표기. **약자였던 자리만** 담고 `caps` 는 안 고친다.

    같은 순서로 훑으며(`build()` 와 같다 — 도판 번호, 그림 번호) 온전한 속을
    기억해 두고, 약자를 만나면 **가장 최근에 나온 같은 글자 속**을 편다.
    `A.` 는 `Actinoptychus` 와 `Actinocyclus` 가 다 앞에 있어도 더 가까운
    쪽이다 — 논문이 그렇게 읽히기를 바라고 쓴 규칙이다.
    """
    printed: dict[tuple[int, object], str] = {}
    seen: list[str] = []          # 나온 순서의 온전한 속 (뒤가 최근)
    for plate in sorted(caps):
        for fig in sorted(caps[plate], key=fig_sort_key):
            name = caps[plate][fig]
            if not name or name == "__unnamed":
                continue
            m = ABBREV.match(name)
            if not m:
                seen.append(name.split()[0])
                continue
            stem = m.group(1)
            near = next((g for g in reversed(seen) if g.startswith(stem)), None)
            want = table.get(m.group(0))
            if want is None or near != want:
                raise SystemExit(
                    f"속명 약자를 못 편다: pl{plate} fig{fig} {name!r} — "
                    f"바로 앞 규칙은 {near!r}, 표는 {want!r}")
            printed[(plate, fig)] = name
            caps[plate][fig] = want + name[m.end():]
    return printed


def _by_plate(keys):
    out: dict[int, list] = {}
    for pl, fig in keys:
        out.setdefault(pl, []).append(fig)
    return {pl: sorted(fs, key=fig_sort_key) for pl, fs in sorted(out.items())}


def fig_sort_key(f):
    if isinstance(f, int):
        return (f, "")
    m = re.match(r"^(\d+)([A-Za-z]*)$", f)
    if m:
        return (int(m.group(1)), m.group(2))
    return (10**9, f)


def format_figs(figs: list) -> str:
    """원문에 인쇄된 대로 촘촘한 정수 이어달림만 범위로 줄인다.

    그림 번호 자체는 인용에 쓰는 값이라 **여기서 새로 매기지 않는다** —
    캡션에 있던 것을 정렬해 보기 좋게 이을 뿐이다.
    """
    figs = sorted(set(figs), key=fig_sort_key)
    if not figs:
        return ""
    runs = [[figs[0]]]
    for f in figs[1:]:
        prev = runs[-1][-1]
        if isinstance(prev, int) and isinstance(f, int) and f == prev + 1:
            runs[-1].append(f)
        else:
            runs.append([f])
    parts = []
    for run in runs:
        if len(run) >= 3 and all(isinstance(x, int) for x in run):
            parts.append(f"{run[0]}-{run[-1]}")
        else:
            parts.append(", ".join(str(x) for x in run))
    return ", ".join(parts)


def build(paper: str) -> dict:
    # **쉼표 유무는 종이 아니다.** "Crucidenticula kanayae … Yanagisawa n. sp"
    # 가 도판 1 의 기재문에서는 쉼표 없이, 도판 1 fig5 캡션 한 곳에서만
    # "…Yanagisawa, n. sp" 로 조판돼 같은 종이 둘로 갈라졌다 — 쉼표만 합친다
    COMMA_BEFORE_ACT = re.compile(
        r",(\s+n\.\s*(?:sp|comb|gen)\.?)\s*$", re.IGNORECASE)

    # **"n. sp." 의 `sp` 가 `GENUS_ONLY`(parse_atlas.py) 의 미확정 표시와
    # 우연히 겹친다.** "새 종" 표시인데 "종까지 못 내려간 것" 으로 떨어져
    # 학명이 있는데도 `rank: genus_only` 가 됐다 — 분류용으로만 꼬리를 뗀다.
    # 화면에 보일 `name` 은 원문 그대로(꼬리 포함) 둔다
    # 라틴어 순서(`sp. nov.`)도 같다 — 1936 Skvortzov 넷과 1990 Gersonde(P38)
    # 의 *Asteromphalus* 둘이 이것 때문에 학명 없이 `genus_only` 로 떨어졌다.
    # `var. nov.`·`stat. nov.`·`comb. nov.` 는 `GENUS_ONLY` 에 안 걸려 그대로 둔다.
    # 1983 Gombos(P38)의 `n.v.`(새 변종)·`n.f.`(새 품종)도 떼어야 종 아래 이름 칸에
    # 꼬리가 안 붙는다 — 275 의 `n. subsp.` 와 같은 고장이다. 1977 Fenner(P38 C)는
    # 같은 꼬리를 `n. var.` 로 풀어 쓴다 — `v` 만 보면 `ar.` 이 남아 못 뗐다
    ACT_TAIL = re.compile(
        r"\s*,?\s*(?:n\.\s*(?:sp|subsp|comb|gen|var|v|f)\.?|sp\.\s*nov\.?)\s*$", re.IGNORECASE)

    def merge_comma(name: str) -> str:
        return COMMA_BEFORE_ACT.sub(r"\1", name).strip()

    # 약자를 편 사본으로 훑는다 — `CAPTIONS` 는 원문 그대로 두어야
    # `source_sha256` 이 옮긴 표 자체를 가리킨다
    caps = {pl: dict(figs) for pl, figs in CAPTIONS[paper].items()}
    printed = expand_abbrev(caps, GENUS_ABBREV.get(paper, {}))
    src = SOURCE[paper]

    occurrences: dict[str, list[tuple[int, object]]] = {}
    order: list[str] = []
    total_figs = 0
    for plate in sorted(caps):
        for fig in sorted(caps[plate], key=fig_sort_key):
            name = caps[plate][fig]
            total_figs += 1
            if not name or name == "__unnamed":
                continue
            name = merge_comma(name)
            occurrences.setdefault(name, []).append((plate, fig))
            if name not in order:
                order.append(name)

    meta = PAPER_META[paper]
    crop_prefix = meta.get("crop_prefix")
    missing_crops: list[str] = []

    def crop_rel(plate: int, tag: str) -> str:
        return f"atlas/{meta['atlas_key']}/crops/pl{plate}_fig{tag}.png"

    def crop_of(plate: int, fig) -> str | None:
        """그림 하나의 크롭 상대경로 (`/img?p=` 가 먹는 `DATA_ROOT` 기준).

        **NAS 원본 파일명은 학명이 붙어 흔들린다** — 학명 슬러그를 다시
        만들지 않고 `pl<N>_fig<...>_` 접두사로 글롭해 하나를 찾는다.
        서빙 경로는 이름을 뗀 고정 모양(`crops/pl<N>_fig<NN>.png`)으로
        둔다 — DB 는 이미 `name` 을 들고 있어 파일명에 또 실을 이유가 없다.

        **같은 그림의 다른 장(`6b`·`10b`)도 그 그림이다** — 1985 는 한 그림을
        여러 상자로 잘라 둘째부터 소문자를 붙였고(`crop_plates.caption_lookup`),
        첫 장이 없는 그림이 있다. 그때는 둘째 장을 쓴다.
        """
        # PaperMeister 가 나눈 상자가 있으면 그쪽 크롭이다 (365) — 옆 그림·캡션이
        # 안 들어온다. 없는 자리(PM 이 도판을 못 짚은 것)는 옛 크롭 그대로다
        if (plate, pm_norm(fig)) in pm_box:
            return pm_rel(meta["atlas_key"], plate, fig)
        fig_s = f"{fig:02d}" if isinstance(fig, int) else str(fig)
        if (plate, fig_s) in crop_tags:
            return crop_rel(plate, fig_s)
        if isinstance(fig, int):
            alt = sorted(t for pl, t in crop_tags if pl == plate
                         and re.fullmatch(rf"0*{fig}[a-z]", t))
            if alt:
                return crop_rel(plate, alt[0])
        missing_crops.append(f"pl{plate} fig{fig_s}")
        return None

    pm_box = pm_boxes(meta["atlas_key"])
    crop_tags: set[tuple[int, str]] = set()
    # `<첫 그림>p<순번>` — 상자가 너무 많아 그림 번호를 안 짚고 "이 종의 사진
    # 중 하나" 로 자른 것(1985 · `crop_plates.caption_lookup`). 첫 그림의
    # 캡션이 그 종이다. **그림 번호로는 못 쓴다** — 정확한 크롭이 하나도
    # 없는 (도판, 종)에만 첫 자리에 하나 붙이고 주석으로 밝힌다
    approx: dict[tuple[int, str], list[str]] = {}
    if crop_prefix:
        for f in PLATE_DIR.glob(f"plate_{crop_prefix}_pl*_fig*_*.png"):
            m = CROP_NAME.match(f.name)
            if not m or m.group("prefix") != crop_prefix:
                continue
            plate, tag = int(m.group("plate")), m.group("fig")
            crop_tags.add((plate, tag))
            pm = re.fullmatch(r"(\d+)p\d+", tag)
            if pm:
                head = merge_comma(caps.get(plate, {}).get(int(pm.group(1))) or "")
                if not head or head == "__unnamed":
                    raise SystemExit(f"근사 크롭의 종을 못 짚는다: {f.name}")
                approx.setdefault((plate, head), []).append(tag)

    entries = []
    n_approx = 0
    for seq, name in enumerate(order, start=1):
        by_plate: dict[int, list] = {}
        for plate, fig in occurrences[name]:
            by_plate.setdefault(plate, []).append(fig)
        if crop_prefix:
            # **그림 하나 = 자리 하나다.** 같은 종이 한 판 안에서 여러 번
            # 나와도(예: 1993 남해 pl2 의 `Nitzschia granulata` fig9·10·14)
            # 범위 문자열로 묶지 않는다 — 묶으면 크롭이 하나만 붙는다
            placements = [
                place(plate=plate, figures=str(fig),
                      book_page=src[plate][0], pdf_page=src[plate][1],
                      crop_image=crop_of(plate, fig))
                for plate in sorted(by_plate)
                for fig in sorted(by_plate[plate], key=fig_sort_key)
            ]
            for plate in sorted(by_plate):
                tags = approx.get((plate, name))
                here = [p for p in placements if p["plate"] == plate]
                if not tags or any(p["crop_image"] for p in here):
                    continue
                here[0]["crop_image"] = crop_rel(plate, sorted(tags)[0])
                here[0]["note"] = APPROX_NOTE
                n_approx += 1
        else:
            placements = [
                place(plate=plate, figures=format_figs(by_plate[plate]),
                      book_page=src[plate][0], pdf_page=src[plate][1])
                for plate in sorted(by_plate)
            ]
        first_plate = min(by_plate)
        e = entry(seq, first_plate, ACT_TAIL.sub("", name).strip(),
                   placements=placements)
        e["name"] = name          # 원문 그대로(n. sp./n. comb. 꼬리 포함) 되살린다
        # **속도 모른다고 적은 이름은 속 칸을 비운다** (P38). `Gen. et sp. indet.`
        # 를 `name_fields` 가 속 `Gen.` 으로 읽는다 — 그대로 두면 속 필터에
        # `Gen.` 이라는 속이 뜬다. 항목은 남긴다: `… B of Harwood et al., 2000`
        # 처럼 다른 논문이 같은 꼬리표로 부르는 것이 있어 찾을 거리가 된다
        # 풀어 쓴 `Genus et species indet.` 는 `name_fields` 가 종 `Genus et` 로까지
        # 읽는다 — 학명 칸도 비우고 속 수준으로 둔다(맞출 이름이 없다)
        if INDET.match(name):
            e.update(genus="", binomial=None, rank="genus_only")
        if e["genus"] and e["genus"].endswith("."):
            raise SystemExit(f"속이 약자로 남았다: {name!r}")
        abbr = [(pl, fig) for pl, fig in occurrences[name] if (pl, fig) in printed]
        if abbr:
            forms = sorted({printed[k] for k in abbr})
            where = " · ".join(
                f"pl.{pl} fig.{'·'.join(str(f) for f in fs)}"
                for pl, fs in _by_plate(abbr).items())
            e["extra"]["original_note"] = (
                " / ".join(f"`{f}`" for f in forms) + f" 로 적혀 있다 ({where})")
        entries.append(e)

    if n_approx:
        print(f"  · 근사 크롭을 붙였다({n_approx}자리 — 그림 번호를 안 짚은 것)",
              file=sys.stderr)
    if missing_crops:
        print(f"  ! 크롭을 못 찾았다({len(missing_crops)}개): "
              f"{', '.join(missing_crops[:10])}"
              + (" …" if len(missing_crops) > 10 else ""), file=sys.stderr)
    source_note = ("tools/data/ak85_captions.json (자동 파싱, "
                    "parse_dsdp87_captions.py)" if paper.startswith("1985_akiba")
                    else "tools/plate_figs.py 의 CAPTIONS (손으로 짚었다)")
    if meta.get("pm_sha256"):
        source_note = "PaperMeister 의 도판 이미지 · tools/plate_figs.py 의 CAPTIONS"
    # `caps` 는 도판마다 정수·글자 딸린 키가 섞여 `sort_keys` 가 못 견딘다 —
    # 키를 문자열로 내려 우리가 직접 정렬한 튜플로 해시한다
    flat = sorted((plate, str(fig), name)
                  for plate, figs in CAPTIONS[paper].items()
                  for fig, name in figs.items())
    digest = hashlib.sha256(
        json.dumps(flat, ensure_ascii=False).encode()
    ).hexdigest()
    named = sum(1 for e in entries)
    unnamed = total_figs - sum(len(v) for v in occurrences.values())
    return {
        "atlas": {
            "key": meta["atlas_key"],
            "title": meta["title"],
            "short": meta["short"],
            "source": source_note,
            "source_sha256": digest,
            "note": f"도판 {len(caps)}장 · 그림 {total_figs}개"
                    + (f" (이름 못 짚은 {unnamed}개는 항목에 안 담았다)"
                       if unnamed else "")
                    + f" · 종 항목 {named}개",
        },
        "entries": entries,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="논문 키 하나만")
    ap.add_argument("--dry-run", action="store_true", help="안 쓰고 요약만 본다")
    args = ap.parse_args()

    papers = [args.only] if args.only else list(PAPER_META)
    for paper in papers:
        if paper not in CAPTIONS or paper not in SOURCE:
            print(f"{paper}: plate_figs.py 에 없다", file=sys.stderr)
            return 2
        doc = build(paper)
        n_e = len(doc["entries"])
        n_p = sum(len(e["placements"]) for e in doc["entries"])
        print(f"{doc['atlas']['short']} — 항목 {n_e} · 자리 {n_p}")
        if not args.dry_run:
            out = OUT / f"{PAPER_META[paper]['atlas_key']}.json"
            out.write_text(
                json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                encoding="utf-8")
            print(f"  → {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
