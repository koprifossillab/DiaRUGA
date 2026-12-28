#!/usr/bin/env python3
"""도감 PDF 를 쪽마다 PNG 로 떠서 뷰어가 보는 자리에 놓는다 (P15 §6 · 129).

    python tools/render_atlas_pages.py            # 없는 것만 굽는다
    python tools/render_atlas_pages.py --only schmidt --jobs 4
    python tools/render_atlas_pages.py --dry-run

## 왜 미리 뜨나

P14 4.2 는 "쪽 번호만 알려 주고 사람이 PDF 를 연다" 였다. **사용자 방침이
바뀌었다**(2026-08-18) — 화면에서 도판을 넘겨 보고, 색인에서 바로 그 쪽으로
간다. 뷰어가 2.5 GB PDF 를 렌더할 수는 없으므로 **미리 떠 둔다.**

## 왜 호스트에서 도나

**컨테이너는 `/nfs/temp-share` 를 못 본다**(P14 4.4). 원본 PDF 가 거기 있으므로
굽는 일은 호스트 몫이다. 그래서 이 파일은 `tools/` 다 — `/srv` 로 안 간다.
낸 PNG 는 `/data3/DiaRUGA/atlas/` 에 놓는데, **거기는 뷰어가 이미 보는 자리다.**

## 쪽 번호가 열쇠다

색인 셋이 전부 `PDF p.N` 으로 자리를 짚는다(`Tafel 26 (Band1 PDF p.68/69)`).
그래서 파일 이름을 **그 번호 그대로** 둔다 — `p0068.png`. 색인에서 화면으로
가는 길이 계산 없이 서고, **번호를 옮겨 적는 자리가 안 생긴다.**

## 무채색이면 회색조로 줄인다 — 도감마다 다르므로 쪽마다 본다

Schmidt·한국 스캔은 채널차가 **0** 이라 회색조로 바꿔도 잃는 것이 없고 파일이
절반이 된다. **동남극 도판집은 색이 있다**(채널차 76). 도감을 보고 정하면
넷째 도감에서 틀리므로 **쪽마다 재서 정한다.**

## 몇 번 돌려도 같다

이미 있는 쪽은 건너뛴다. 중간에 멈춰도 다시 부르면 이어 간다. 다시 뜨려면
`--force` 이거나 그 쪽 파일을 지운다.

## 도감을 더하려면

`SOURCES` 에 한 줄 더한다. 그것뿐이다 — 목록·쪽 수·표지는 `atlases.json` 으로
**이 스크립트가 만들어 낸다**(사람이 적지 않는다. 적으면 어긋난다).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

# --- 도감 원본 ---------------------------------------------------------------
#
# **`origin/` 것만 쓴다.** 같은 폴더의 `dup/` 는 Schmidt 4권을 합친 중복본이고
# (`Leipzig und Berlin 1874-1959 *.pdf`, 1.2 GB), `div/` 는 한국 도감을 9토막
# 낸 것이다. 둘 다 쪽 번호가 색인과 안 맞으므로 **넣으면 안 된다.**
#
# `volume` 은 PDF 하나다 — 색인이 `Band4 PDF p.174` 처럼 **권마다 따로** 센다.
NAS = Path("/nfs/temp-share/DiaRUGA/Diadiction/origin")

# 논문 도판(161·162·163)은 `papers/` 에 산다 — `origin/` 과 자리가 다르다
# (`Diadiction/papers/README.md`). **파일 이름은 그대로 밑줄을 쓴다** —
# `plate_figs.py`·`parse_paper_atlas.py` 를 잇는 내부 열쇠와 같아야 어느
# 논문인지 한눈에 짚이기 때문이다. `Atlas.key`(URL 코드, 밑줄 금지·32자
# 이하 — 165)와는 다른 것이니 섞으면 안 된다
PAPERS_NAS = Path("/nfs/temp-share/DiaRUGA/Diadiction/papers")

# **펼침에서 어느 쪽이 왼쪽인가** — 도감마다 다르다 (131). 자료로 갈랐다:
#
# | 도감 | 근거 | 왼쪽 |
# |---|---|---|
# | Schmidt | 도판면(p.69)의 Tafel 번호 `26` 이 **우상단** → 홀수가 오른쪽 | 짝수 |
# | 한국 | 색인의 `책 p.172 · PDF p.73` — 책 짝수면(verso)이 PDF 홀수다 | 홀수 |
# | 동남극 | 아래 가운데 `- 73 -` 가 PDF p.2 — 책 홀수면(recto)이 PDF 짝수다 | 홀수 |
#
# **Schmidt 만 반대다.** 해설면(짝수)과 도판면(홀수)이 한 펼침에 놓이는데,
# 그것이 원래 책이 읽히는 모양이다 — 왼쪽에서 읽고 오른쪽을 본다.
#
# 넷째 도감을 더할 때 **이 값을 안 정하면 짝이 한 칸 밀린다.** 눈에 잘 안 띄는
# 고장이라(그림은 나온다) 기본값을 두지 않고 표에 적게 했다.
#
# **논문 넷은 펼침에 진짜 근거가 없다.** 책으로 제본돼 좌우가 짝지어 인쇄된
# 것이 아니라 저널 낱장을 이어 스캔한 것이라 "이 쪽의 짝은 원래 어느 쪽인가"
# 를 잴 도리가 없다 — `spread()` 가 안 죽게 아무 쪽이나 못 박는다(`"odd"`,
# `left_parity()` 의 "모르면 odd로 본다" 는 기본값과 같다). **도판을 읽을
# 때는 격자(`volume()`, 쪽 하나씩)를 쓴다** — 펼침은 장식이지 근거가 아니다.
LEFT_PARITY = {
    "1988-kim-mariancove": "odd",           # 365 · 도판 이미지만 (PM)
    "1988-koizumi-protojapansea": "odd",
    "2013-shiomi-kesennuma": "odd",
    "2014-shimada-mesozoic": "odd",
    "korean": "odd",
    "schmidt": "even",
    "east-antarctic": "odd",
    "1936-skvortzov": "odd",
    "1992-lee-galmal": "odd",
    "1993-lee-chaetoceros": "odd",
    "1985-akiba-yanagisawa": "odd",
    # P22·P23 의 8편도 같은 사정(저널 낱장 스캔, 펼침 근거 없음) — "odd" 그대로
    "2017-yun-ulleung": "odd",
    "1994-lee-namyangman": "odd",
    "1993-bae-southsea": "odd",
    "2001-park-bransfield": "odd",
    "1975-lee-pohang": "odd",
    "1986-lee-sekorea": "odd",
    "1996-lee-bransfield": "odd",
    "1991-lee-yeonil": "odd",
    # 남극 셋(207·209)도 저널 낱장·학위논문 스캔 — "odd" 그대로
    "2002-censarek-miocene": "odd",
    "2002-zielinski-rouxia": "odd",
    "1990-gersonde-weddell": "odd",
    "2002-iwai-peninsula": "odd",           # P38 · 디지털 원본 낱장
    "1992-harwood-kerguelen": "odd",        # P38 · 스캔 낱장
    "1991-baldauf-kerguelen": "odd",        # P38 · 스캔 낱장
    "1990-gersonde-taxonomy": "odd",        # P38 · 스캔 낱장
    "1991-fenner-atlantic": "odd",          # P38 · 스캔 낱장
    "1990-gersonde-cretaceous": "odd",      # P38 · 스캔 낱장
    "1990-harwood-cretaceous": "odd",       # P38 · 스캔 낱장
    "1976-schrader-southpacific": "odd",    # P38 · 스캔 낱장
    "1975-mccollum-southernocean": "odd",   # P38 · 스캔 낱장
    "1983-ciesielski-subantarctic": "odd",  # P38 · 스캔 낱장
    "1983-gombos-eocene": "odd",            # P38 · 스캔 낱장
    "1983-gombos-oligocene": "odd",         # P38 · 스캔 낱장
    "1986-akiba-northpacific": "odd",       # P38 · 디지털 낱장(캡션이 도판 아래 같은 쪽)
    "1977-gombos-falkland": "odd",          # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1973-koizumi-northpacific": "odd",     # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1973-schrader-northeastpacific": "odd",  # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1978-dzinoridze-norwegian": "odd",     # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1977-fenner-atlantic": "odd",          # P38 C · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1976-schrader-norwegiansea": "odd",  # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1984-baldauf-rockall": "odd",          # P38 · 스캔 낱장(캡션이 도판 아래)
    "1985-barron-equatorial": "odd",        # P38 · 스캔 낱장(캡션이 도판 아래)
    "1980-barron-eastpacific-tropical": "odd",  # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "2003-bohaty-kerguelen": "odd",         # P38 · 디지털 낱장
    "1991-fryxell-eucampia": "odd",         # P38 · 스캔 낱장
    "1991-fenner-paleocene": "odd",         # P38 · 스캔 낱장
    "2003-arney-kerguelen": "odd",          # P38 · 디지털 낱장
    "2005-winter-nwpacific": "odd",         # P38 · 디지털 낱장
    "2002-olschesky-nwpacific": "odd",      # P38 · 디지털 낱장
    "2003-maruyama-sanriku": "odd",         # P38 · 디지털 낱장
    "1995-gladenkov-detroit": "odd",        # P38 · 스캔 낱장
    "1973-bukry-panama": "odd",             # P38 · 스캔 낱장
    "2001-winter-bermuda": "odd",           # P38 · 디지털 낱장
    "1996-scherer-greenland": "odd",        # P38 · 디지털 낱장
    "1984-gombos-cape": "odd",              # P38 · 스캔 낱장
    "1974-jouse-timor": "odd",              # P38 · 스캔 낱장
    "1973-hajos-mediterranean": "odd",      # P38 · 스캔 낱장
    "1976-fenner-plankton": "odd",          # P38 · 스캔 낱장
    "1976-hajos-tasman": "odd",             # P38 · 스캔 낱장
    "1975-hajos-cretaceous": "odd",         # P38 · 스캔 낱장
    "1981-barron-eastpacific": "odd",       # P38 · 낱장
    "1985-koizumi-westpacific": "odd",      # P38 · 낱장
    "1980-barron-japantrench": "odd",       # P38 · 낱장
    "1975-koizumi-westmargin": "odd",       # P38 · 낱장
    "1975-koizumi-nwpacific": "odd",        # P38 · 낱장
    "1980-koizumi-emperor": "odd",          # P38 · 낱장
    "1995-fenner-guyots": "odd",            # P38 · 낱장
    "1978-schrader-blacksea": "odd",        # P38 · 낱장
    "1978-jouse-blacksea": "odd",           # P38 · 낱장
    "1974-schrader-indian": "odd",          # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1978-bukry-blakenose": "odd",          # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1987-baldauf-northatlantic": "odd",    # P38 · 스캔 낱장(캡션이 도판 아래)
    "1986-ciesielski-chatham": "odd",       # P38 · 스캔 낱장(캡션이 도판 아래)
    "1985-winsborough-middleamerica": "odd",  # P38 · 스캔 낱장(캡션이 도판 아래)
    "2003-sanfilippo-australianbight": "odd",  # P38 · 디지털 낱장
    "1996-stabell-iceland": "odd",          # P38 · 스캔 낱장
    "1991-fourtanier-eastindian": "odd",    # P38 · 스캔 낱장
    "1983-gombos-riogrande": "odd",         # P38 · 스캔 낱장
    "2004-barron-eqpacific": "odd",         # P38 · 디지털 판
    "1995-hemphill-santabarbara": "odd",  # P38 · 디지털 낱장
    "1991-fourtanier-indian": "odd",  # P38 · 낱장
    "1990-fenner-westindian": "odd",  # P38 · 낱장
    "1982-jouse-guatemala": "odd",  # P38 · 낱장
    "1980-bukry-northwestatlantic": "odd",  # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1984-fenner-paleogene": "odd",         # P38 · 낱장(캡션이 도판 아래)
    "1990-kaczmarska-bengalfan": "odd",     # P38 · 디지털 낱장(캡션이 도판 아래)
    "1996-burckle-newjersey": "odd",        # P38 · 디지털 낱장(캡션이 도판 아래)
    "1996-koc-iceland": "odd",              # P38 · 디지털 낱장(캡션이 도판 아래)
    "1993-lange-ontongjava": "odd",         # P38 · 디지털 낱장(캡션이 도판 아래)
    "1989-baldauf-labrador": "odd",         # P38 · 디지털 낱장(캡션이 도판 아래)
    "1989-monjanel-baffin": "odd",          # P38 · 디지털 낱장(캡션이 도판 아래)
    "1984-sancetta-benguela": "odd",        # P38 · 스캔 낱장(캡션이 도판 아래)
    "1984-gombos-southatlantic": "odd",     # P38 · 스캔 낱장(캡션이 도판 아래)
    "1982-martini-philippine": "odd",       # P38 · 스캔 낱장(캡션이 도판 아래)
    "1978-schrader-messinian": "odd",       # P38 · 스캔 낱장(캡션 짝수 쪽 · 도판 홀수 쪽)
    "1999-koc-gardar": "odd",               # P38 · 디지털 낱장(캡션이 도판 아래)
}

SOURCES = [
    # (도감 코드, 도감 이름, 권 코드, 권 이름, 원본이 있는 뿌리, PDF)
    ("korean", "한국동식물도감 제9권 (담수조류)", "main", "본권",
     NAS, "korean_flora_diatom.pdf"),
    ("schmidt", "A. Schmidt, Atlas der Diatomaceenkunde", "band1", "Band 1",
     NAS, "Band1.pdf"),
    ("schmidt", "A. Schmidt, Atlas der Diatomaceenkunde", "band2", "Band 2",
     NAS, "Band2.pdf"),
    ("schmidt", "A. Schmidt, Atlas der Diatomaceenkunde", "band3", "Band 3",
     NAS, "Band3.pdf"),
    ("schmidt", "A. Schmidt, Atlas der Diatomaceenkunde", "band4", "Band 4",
     NAS, "Band4.pdf"),
    ("east-antarctic", "플라이스토세 중기 이후 동남극 규조 (도판집)", "main", "본권",
     NAS, "pleistocene_east_antarctic_plates.pdf"),
    # 논문 넷 (161·162·163). `atlas` 코드는 `parse_paper_atlas.py` 의
    # `PAPER_META[...]["atlas_key"]` 와 같아야 한다 — DB 의 `Atlas.key` 와
    # 어긋나면 항목은 들어와도 도판 이미지가 안 열린다(165)
    ("1936-skvortzov", "1936 Skvortzov 안변", "main", "본문",
     PAPERS_NAS, "1936_skvortzov_ampen_neogene.pdf"),
    ("1992-lee-galmal", "1992 Lee 갈말", "main", "본문",
     PAPERS_NAS, "1992_lee_galmal_quaternary_flora.pdf"),
    ("1993-lee-chaetoceros", "1993 Lee Chaetoceros", "main", "본문",
     PAPERS_NAS, "1993_lee_chaetoceros_yeonil.pdf"),
    ("1985-akiba-yanagisawa", "1985 Akiba & Yanagisawa", "main", "본문",
     PAPERS_NAS, "1985_akiba_yanagisawa_dsdp87_zonal_markers.pdf"),
    # 논문 여덟 (P22·P23, 169~177 · 178). `atlas` 코드는
    # `parse_paper_atlas.py` 의 `PAPER_META[...]["atlas_key"]` 와 같다 —
    # 크롭 이미지(`AtlasPlacement.crop_image`)는 이미 반입돼 있고, 여기서
    # 뜨는 것은 도판 **쪽 전체**(해설 p.·도판 p. 링크가 여는 자리)다
    ("2017-yun-ulleung", "2017 Yun 울릉분지", "main", "본문",
     PAPERS_NAS, "2017_yun_ulleung_basin.pdf"),
    ("1994-lee-namyangman", "1994 Lee 남양만", "main", "본문",
     PAPERS_NAS, "1994_lee_namyangman_tidal_flat.pdf"),
    ("1993-bae-southsea", "1993 Bae 남해", "main", "본문",
     PAPERS_NAS, "1993_bae_lee_south_sea_surface.pdf"),
    ("2001-park-bransfield", "2001 Park 브랜스필드", "main", "본문",
     PAPERS_NAS, "2001_park_bransfield_paleoenv.pdf"),
    ("1975-lee-pohang", "1975 Lee 포항·감포", "main", "본문",
     PAPERS_NAS, "1975_lee_pohang_gampo_neogene.pdf"),
    ("1986-lee-sekorea", "1986 Lee 남한 신제3기", "main", "본문",
     PAPERS_NAS, "1986_lee_se_korea_neogene.pdf"),
    ("1996-lee-bransfield", "1996 Lee 브랜스필드", "main", "본문",
     PAPERS_NAS, "1996_lee_bransfield_cores.pdf"),
    ("1991-lee-yeonil", "1991 Lee 연일층군", "main", "본문",
     PAPERS_NAS, "1991_lee_yeonil_biostratigraphy.pdf"),
    # 남극 셋(207·209). 크롭만 먼저 반입돼 있었고 쪽 전체는 여기서 뜬다 —
    # 안 뜨면 색인 카드의 「해설 p.N」 이 404 로 가고 도감 목록에도 안 오른다
    # (212). Censarek 는 학위논문 전체(176쪽)다 — 도감이 된 것은 2장뿐이지만
    # 본문이 층서 근거라 다 뜬다
    ("2002-censarek-miocene", "2002 Censarek 남극 마이오세", "main", "본문",
     PAPERS_NAS, "2002_censarek_so_miocene_thesis.pdf"),
    ("2002-zielinski-rouxia", "2002 Zielinski Rouxia", "main", "본문",
     PAPERS_NAS, "2002_zielinski_rouxia_lod.pdf"),
    ("1990-gersonde-weddell", "1990 Gersonde 웨델해", "main", "본문",
     PAPERS_NAS, "1990_gersonde_burckle_odp113_weddell.pdf"),
    ("2002-iwai-peninsula", "2002 Iwai 남극반도", "main", "본문",
     PAPERS_NAS, "2002_iwai_winter_odp178_peninsula_taxonomy.pdf"),
    ("1992-harwood-kerguelen", "1992 Harwood 케르겔렌", "main", "본문",
     PAPERS_NAS, "1992_harwood_maruyama_odp120_kerguelen.pdf"),
    ("1991-baldauf-kerguelen", "1991 Baldauf 케르겔렌", "main", "본문",
     PAPERS_NAS, "1991_baldauf_barron_odp119_kerguelen_prydz.pdf"),
    ("1990-gersonde-taxonomy", "1990 Gersonde 분류", "main", "본문",
     PAPERS_NAS, "1990_gersonde_odp113_taxonomy.pdf"),
    ("1990-gersonde-cretaceous", "1990 Gersonde 백악기", "main", "본문",
     PAPERS_NAS, "1990_gersonde_harwood_odp113_cretaceous_vegetative.pdf"),
    ("1990-harwood-cretaceous", "1990 Harwood 백악기", "main", "본문",
     PAPERS_NAS, "1990_harwood_gersonde_odp113_cretaceous_resting_spores.pdf"),
    ("1991-fenner-atlantic", "1991 Fenner 남대서양", "main", "본문",
     PAPERS_NAS, "1991_fenner_odp114_pliocene_quaternary.pdf"),
    ("1976-schrader-southpacific", "1976 Schrader 남태평양", "main", "본문",
     PAPERS_NAS, "1976_schrader_dsdp35_southern_pacific.pdf"),
    ("1975-mccollum-southernocean", "1975 McCollum 남극해", "main", "본문",
     PAPERS_NAS, "1975_mccollum_dsdp28_southern_ocean.pdf"),
    ("1983-ciesielski-subantarctic", "1983 Ciesielski 아남극", "main", "본문",
     PAPERS_NAS, "1983_ciesielski_dsdp71_subantarctic.pdf"),
    ("1983-gombos-eocene", "1983 Gombos 중기 에오세", "main", "본문",
     PAPERS_NAS, "1983_gombos_dsdp71_middle_eocene.pdf"),
    ("1983-gombos-oligocene", "1983 Gombos 에오세~마이오세", "main", "본문",
     PAPERS_NAS, "1983_gombos_ciesielski_dsdp71_eocene_miocene.pdf"),
    ("1986-akiba-northpacific", "1986 Akiba 북태평양", "main", "본문",
     PAPERS_NAS, "1986_akiba_dsdp87_north_pacific.pdf"),
    ("1977-gombos-falkland", "1977 Gombos 포클랜드 고원", "main", "본문",
     PAPERS_NAS, "1977_gombos_dsdp36_falkland.pdf"),
    ("1973-koizumi-northpacific", "1973 Koizumi 북태평양", "main", "본문",
     PAPERS_NAS, "1973_koizumi_dsdp19_north_pacific.pdf"),
    ("1973-schrader-northeastpacific", "1973 Schrader 북동태평양", "main", "본문",
     PAPERS_NAS, "1973_schrader_dsdp18_northeast_pacific.pdf"),
    ("1978-dzinoridze-norwegian", "1978 Dzinoridze 노르웨이 분지", "main", "본문",
     PAPERS_NAS, "1978_dzinoridze_dsdp38_norwegian.pdf"),
    ("1977-fenner-atlantic", "1977 Fenner 대서양", "main", "본문",
     PAPERS_NAS, "1977_fenner_dsdp39_atlantic.pdf"),
    ("1976-schrader-norwegiansea", "1976 Schrader 노르웨이해", "main", "본문",
     PAPERS_NAS, "1976_schrader_fenner_dsdp38_norwegian_sea.pdf"),
    ("1984-baldauf-rockall", "1984 Baldauf 로콜 고원", "main", "본문",
     PAPERS_NAS, "1984_baldauf_dsdp81_rockall.pdf"),
    ("1985-barron-equatorial", "1985 Barron 적도 태평양", "main", "본문",
     PAPERS_NAS, "1985_barron_dsdp85_equatorial_pacific.pdf"),
    ("1980-barron-eastpacific-tropical", "1980 Barron 열대 동태평양", "main", "본문",
     PAPERS_NAS, "1980_barron_dsdp54_tropical_eastern_pacific.pdf"),
    ("2003-bohaty-kerguelen", "2003 Bohaty 케르겔렌", "main", "본문",
     PAPERS_NAS, "2003_bohaty_odp183_kerguelen_neogene.pdf"),
    ("1991-fryxell-eucampia", "1991 Fryxell Eucampia", "main", "본문",
     PAPERS_NAS, "1991_fryxell_odp119_eucampia.pdf"),
    ("1991-fenner-paleocene", "1991 Fenner 팔레오세", "main", "본문",
     PAPERS_NAS, "1991_fenner_odp114_paleocene.pdf"),
    ("2003-arney-kerguelen", "2003 Arney 케르겔렌", "main", "본문",
     PAPERS_NAS, "2003_arney_odp183_kerguelen_oligocene_miocene.pdf"),
    ("2005-winter-nwpacific", "2005 Winter 북서태평양", "main", "본문",
     PAPERS_NAS, "2005_winter_odp191_northwest_pacific.pdf"),
    ("2002-olschesky-nwpacific", "2002 Olschesky 북서태평양", "main", "본문",
     PAPERS_NAS, "2002_olschesky_laws_odp185_nwpacific.pdf"),
    ("2003-maruyama-sanriku", "2003 Maruyama 산리쿠", "main", "본문",
     PAPERS_NAS, "2003_maruyama_shiono_odp186_sanriku.pdf"),
    ("1995-gladenkov-detroit", "1995 Gladenkov 디트로이트", "main", "본문",
     PAPERS_NAS, "1995_gladenkov_barron_odp145_detroit.pdf"),
    ("1973-bukry-panama", "1973 Bukry 파나마 분지", "main", "본문",
     PAPERS_NAS, "1973_bukry_foster_dsdp16_panama_basin.pdf"),
    ("2001-winter-bermuda", "2001 Winter 버뮤다 라이즈", "main", "본문",
     PAPERS_NAS, "2001_winter_odp172_bermuda_rise.pdf"),
    ("1996-scherer-greenland", "1996 Scherer 그린란드해", "main", "본문",
     PAPERS_NAS, "1996_scherer_koc_odp151_norwegian_greenland.pdf"),
    ("1984-gombos-cape", "1984 Gombos 케이프 분지", "main", "본문",
     PAPERS_NAS, "1984_gombos_dsdp73_cape_basin.pdf"),
    ("1974-jouse-timor", "1974 Jousé 티모르 해구", "main", "본문",
     PAPERS_NAS, "1974_jouse_kazarina_dsdp27_timor.pdf"),
    ("1973-hajos-mediterranean", "1973 Hajós 지중해", "main", "본문",
     PAPERS_NAS, "1973_hajos_dsdp13_mediterranean.pdf"),
    ("1976-fenner-plankton", "1976 Fenner 남태평양 플랑크톤", "main", "본문",
     PAPERS_NAS, "1976_fenner_dsdp35_plankton_southpacific.pdf"),
    ("1976-hajos-tasman", "1976 Hajós 태즈먼", "main", "본문",
     PAPERS_NAS, "1976_hajos_dsdp35_tasman_eocene.pdf"),
    ("1975-hajos-cretaceous", "1975 Hajós 백악기", "main", "본문",
     PAPERS_NAS, "1975_hajos_dsdp29_cretaceous.pdf"),
    ("1981-barron-eastpacific", "1981 Barron 동북태평양", "main", "본문",
     PAPERS_NAS, "1981_barron_dsdp63_eastern_north_pacific.pdf"),
    ("1985-koizumi-westpacific", "1985 Koizumi 북서태평양", "main", "본문",
     PAPERS_NAS, "1985_koizumi_tanimura_dsdp86_western_north_pacific.pdf"),
    ("1980-barron-japantrench", "1980 Barron 일본 동북 앞바다", "main", "본문",
     PAPERS_NAS, "1980_barron_dsdp57_off_northeast_japan.pdf"),
    ("1975-koizumi-westmargin", "1975 Koizumi 서태평양 연변", "main", "본문",
     PAPERS_NAS, "1975_koizumi_dsdp31_western_pacific_margin.pdf"),
    ("1975-koizumi-nwpacific", "1975 Koizumi 북서태평양", "main", "본문",
     PAPERS_NAS, "1975_koizumi_dsdp32_northwestern_pacific.pdf"),
    ("1980-koizumi-emperor", "1980 Koizumi 엠퍼러 해산열", "main", "본문",
     PAPERS_NAS, "1980_koizumi_dsdp55_emperor_seamounts.pdf"),
    ("1995-fenner-guyots", "1995 Fenner 서태평양 기요", "main", "본문",
     PAPERS_NAS, "1995_fenner_odp144_western_pacific_guyots.pdf"),
    ("1978-schrader-blacksea", "1978 Schrader 흑해", "main", "본문",
     PAPERS_NAS, "1978_schrader_dsdp42_black_sea.pdf"),
    ("1978-jouse-blacksea", "1978 Jousé·Mukhina 흑해", "main", "본문",
     PAPERS_NAS, "1978_jouse_mukhina_dsdp42_black_sea.pdf"),
    ("1974-schrader-indian", "1974 Schrader 열대 인도양", "main", "본문",
     PAPERS_NAS, "1974_schrader_dsdp24_tropical_indian.pdf"),
    ("1978-bukry-blakenose", "1978 Bukry 블레이크 노즈", "main", "본문",
     PAPERS_NAS, "1978_bukry_dsdp44_blake_nose.pdf"),
    ("1987-baldauf-northatlantic", "1987 Baldauf 북대서양", "main", "본문",
     PAPERS_NAS, "1987_baldauf_dsdp94_north_atlantic.pdf"),
    ("1986-ciesielski-chatham", "1986 Ciesielski 채텀 라이즈", "main", "본문",
     PAPERS_NAS, "1986_ciesielski_dsdp90_chatham_rise.pdf"),
    ("1985-winsborough-middleamerica", "1985 Winsborough 중미 해구", "main", "본문",
     PAPERS_NAS, "1985_winsborough_abbott_dsdp84_middle_america_trench.pdf"),
    ("2003-sanfilippo-australianbight", "2003 Sanfilippo·Fourtanier 오스트레일리안 바이트", "main", "본문",
     PAPERS_NAS, "2003_sanfilippo_fourtanier_odp182_australian_bight.pdf"),
    ("1996-stabell-iceland", "1996 Stabell·Koç 아이슬란드 고원", "main", "본문",
     PAPERS_NAS, "1996_stabell_koc_odp151_iceland_plateau.pdf"),
    ("1991-fourtanier-eastindian", "1991 Fourtanier 동인도양", "main", "본문",
     PAPERS_NAS, "1991_fourtanier_odp121_eastern_indian.pdf"),
    ("1983-gombos-riogrande", "1983 Gombos 리우그란데 융기", "main", "본문",
     PAPERS_NAS, "1983_gombos_dsdp72_rio_grande.pdf"),
    ("2004-barron-eqpacific", "2004 Barron 외 적도 태평양", "main", "본문",
     PAPERS_NAS, "2004_barron_fourtanier_bohaty_odp199_equatorial_pacific.pdf"),
    ("1995-hemphill-santabarbara", "1995 Hemphill-Haley 산타바버라", "main", "본문",
     PAPERS_NAS, "1995_hemphill_haley_fourtanier_odp146_santa_barbara.pdf"),
    ("1991-fourtanier-indian", "1991 Fourtanier 적도 인도양", "main", "본문",
     PAPERS_NAS, "1991_fourtanier_odp121_equatorial_indian.pdf"),
    ("1990-fenner-westindian", "1990 Fenner·Mikkelsen 서인도양", "main", "본문",
     PAPERS_NAS, "1990_fenner_mikkelsen_odp115_western_indian.pdf"),
    ("1982-jouse-guatemala", "1982 Jousé 외 중미 해구", "main", "본문",
     PAPERS_NAS, "1982_jouse_dsdp67_middle_america_trench.pdf"),
    ("1980-bukry-northwestatlantic", "1980 Bukry 북서대서양", "main", "본문",
     PAPERS_NAS, "1980_bukry_dsdp51_northwest_atlantic.pdf"),
    ("1984-fenner-paleogene", "1984 Fenner 고제3기 부유 규조", "main", "본문",
     PAPERS_NAS, "1984_fenner_dsdp75_paleogene_planktonic.pdf"),
    ("1990-kaczmarska-bengalfan", "1990 Kaczmarska 벵골 선상지", "main", "본문",
     PAPERS_NAS, "1990_kaczmarska_ehrman_odp116_bengal_fan.pdf"),
    ("1996-burckle-newjersey", "1996 Burckle 뉴저지", "main", "본문",
     PAPERS_NAS, "1996_burckle_odp150_new_jersey.pdf"),
    ("1996-koc-iceland", "1996 Koç 아이슬란드해", "main", "본문",
     PAPERS_NAS, "1996_koc_scherer_odp151_iceland_sea.pdf"),
    ("1993-lange-ontongjava", "1993 Lange 온통자바", "main", "본문",
     PAPERS_NAS, "1993_lange_berger_odp130_ontong_java.pdf"),
    ("1989-baldauf-labrador", "1989 Baldauf 래브라도해", "main", "본문",
     PAPERS_NAS, "1989_baldauf_monjanel_odp105_labrador_oligocene.pdf"),
    ("1989-monjanel-baffin", "1989 Monjanel 배핀만", "main", "본문",
     PAPERS_NAS, "1989_monjanel_baldauf_odp105_baffin_labrador.pdf"),
    ("1984-sancetta-benguela", "1984 Sancetta 벵겔라", "main", "본문",
     PAPERS_NAS, "1984_sancetta_dsdp75_benguela.pdf"),
    ("1984-gombos-southatlantic", "1984 Gombos 남대서양", "main", "본문",
     PAPERS_NAS, "1984_gombos_dsdp73_south_atlantic.pdf"),
    ("1982-martini-philippine", "1982 Martini 필리핀해", "main", "본문",
     PAPERS_NAS, "1982_martini_dsdp60_philippine_sea.pdf"),
    ("1978-schrader-messinian", "1978 Schrader 메시니안", "main", "본문",
     PAPERS_NAS, "1978_schrader_gersonde_dsdp42a_messinian.pdf"),
    ("1999-koc-gardar", "1999 Koç 가더 드리프트", "main", "본문",
     PAPERS_NAS, "1999_koc_hodell_odp162_gardar_drift.pdf"),
]

OUT = Path(os.environ.get("DIARUGA_ATLAS_ROOT", "/data3/DiaRUGA/atlas"))
DPI = 300
# 채널차가 이보다 크면 색이 있는 것으로 본다. 스캔 잡음이 1~2 는 나므로 0 으로
# 못 박지 않는다 — 실측은 무채색 0, 색 있는 쪽 76 이라 사이가 넓다.
CHROMA_TOL = 2


def page_count(pdf: Path) -> int:
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split()[1])
    raise RuntimeError(f"쪽 수를 못 읽었다: {pdf}")


def render_one(pdf: str, page: int, dest: str, dpi: int) -> tuple[int, int, bool]:
    """쪽 하나. (쪽번호, 바이트, 회색조로 줄였나)"""
    from PIL import Image, ImageChops

    d = Path(dest)
    tmpdir = tempfile.mkdtemp(prefix="atlaspage-", dir=str(d.parent))
    try:
        stem = Path(tmpdir) / "p"
        subprocess.run(
            ["pdftoppm", "-f", str(page), "-l", str(page), "-r", str(dpi),
             "-png", pdf, str(stem)],
            capture_output=True, check=True)
        made = sorted(Path(tmpdir).glob("p*.png"))
        if not made:
            raise RuntimeError(f"렌더가 아무것도 안 냈다: {pdf} p{page}")
        src = made[0]

        with Image.open(src) as im:
            im.load()
            rgb = im.convert("RGB")
            r, g, b = rgb.split()
            chroma = max(ImageChops.difference(r, g).getextrema()[1],
                         ImageChops.difference(g, b).getextrema()[1])
            gray = chroma <= CHROMA_TOL
            if gray:
                im.convert("L").save(src, "PNG", optimize=True)
        # **다 된 뒤에 제 이름을 준다.** 반쯤 쓴 파일이 `p0068.png` 라는 이름을
        # 달면 다음 실행이 "이미 있다" 며 건너뛴다 (034 의 `.part` 와 같은 줄).
        os.replace(src, d)
        return page, d.stat().st_size, gray
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def write_manifest(plan, dpi: int, only: str) -> Path:
    """도감 목록. **손으로 적지 않는다** — 적으면 쪽 수가 어긋나고 화면이 그것을
    그대로 믿는다. 굽기 전과 뒤에 한 번씩 불러서, 도는 중에도 이름이 뜬다.
    """
    manifest = {"dpi": dpi, "atlases": {}}
    for atlas, atlas_name, vol, vol_name, fname, n in plan:
        at = manifest["atlases"].setdefault(
            atlas, {"code": atlas, "label": atlas_name,
                    "left_parity": LEFT_PARITY.get(atlas, ""),
                    "volumes": []})
        d = OUT / atlas / vol
        have = len(list(d.glob("p*.png"))) if d.exists() else 0
        at["volumes"].append({"code": vol, "label": vol_name, "source": fname,
                              "pages": n, "rendered": have})
    mf = OUT / "atlases.json"
    if only and mf.exists():
        # 한 도감만 돌렸으면 나머지 도감의 기록을 지우지 않는다
        try:
            prev = json.loads(mf.read_text(encoding="utf-8")).get("atlases", {})
        except (OSError, ValueError):
            prev = {}
        prev.update(manifest["atlases"])
        manifest = {"dpi": dpi, "atlases": prev}
    # 반쯤 쓴 목록을 화면이 읽으면 안 된다 — 다 쓰고 제자리로 옮긴다
    tmp = mf.with_suffix(".json.part")
    tmp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    os.replace(tmp, mf)
    return mf


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="도감 코드 하나만")
    ap.add_argument("--dpi", type=int, default=DPI)
    ap.add_argument("--jobs", type=int, default=6,
                    help="동시에 굽는 수. CPU 를 다 쓰지 않는다 — 파이프라인과 뷰어가 같은 장비다")
    ap.add_argument("--force", action="store_true", help="있는 것도 다시 뜬다")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    missing_parity = sorted({a_ for a_, *_ in SOURCES if a_ not in LEFT_PARITY})
    if missing_parity:
        # **조용히 기본값을 쓰지 않는다.** 짝이 한 칸 밀려도 그림은 나오므로
        # 사람이 한참 뒤에 알아챈다 — 지금 멈추는 편이 싸다.
        print(f"!! LEFT_PARITY 에 없는 도감: {', '.join(missing_parity)} — "
              f"펼침의 왼쪽이 어느 쪽인지 정해야 한다", file=sys.stderr)
        return 2

    todo, plan = [], []
    for atlas, atlas_name, vol, vol_name, root, fname in SOURCES:
        if a.only and atlas != a.only:
            continue
        pdf = root / fname
        if not pdf.exists():
            print(f"!! 원본이 없다: {pdf}", file=sys.stderr)
            return 2
        n = page_count(pdf)
        d = OUT / atlas / vol
        if not a.dry_run:
            d.mkdir(parents=True, exist_ok=True)
        miss = [p for p in range(1, n + 1)
                if a.force or not (d / f"p{p:04d}.png").exists()]
        plan.append((atlas, atlas_name, vol, vol_name, fname, n))
        print(f"  {atlas}/{vol:6} {n:4d}쪽  굽을 것 {len(miss):4d}")
        todo += [(str(pdf), p, str(d / f"p{p:04d}.png")) for p in miss]

    # PDF 없이 도판 이미지만 있는 문헌 (365) — 구울 것은 없고 목록에만 얹는다
    from pm_figures import page_plan
    plan += [r for r in page_plan() if not a.only or r[0] == a.only]

    if a.dry_run:
        print(f"\n마른 실행 — 굽을 쪽 {len(todo)}개")
        return 0

    # **굽기 전에 한 번 써 둔다.** 1,336쪽이 15분쯤 걸리는데, 그동안 화면이
    # 목록 파일을 못 찾으면 폴더만 훑어 **도감 이름 대신 코드를 낸다**
    # (`east-antarctic`·`schmidt`). 도는 중에도 사람이 열어 보는 화면이다.
    write_manifest(plan, a.dpi, a.only)

    done = err = grayed = 0
    total_bytes = 0
    if todo:
        with ProcessPoolExecutor(max_workers=a.jobs) as ex:
            futs = {ex.submit(render_one, pdf, p, dest, a.dpi): (pdf, p)
                    for pdf, p, dest in todo}
            for f in as_completed(futs):
                try:
                    _, size, gray = f.result()
                    done += 1
                    total_bytes += size
                    grayed += int(gray)
                except Exception as exc:                      # noqa: BLE001
                    pdf, p = futs[f]
                    print(f"!! {Path(pdf).name} p{p}: {exc}", file=sys.stderr)
                    err += 1
                if done and done % 100 == 0:
                    print(f"  … {done}/{len(todo)}", flush=True)

    write_manifest(plan, a.dpi, a.only)

    mf = write_manifest(plan, a.dpi, a.only)
    print(f"\n구운 쪽 {done}개 (회색조로 줄인 것 {grayed}) · 실패 {err} · "
          f"{total_bytes / 1e9:.2f} GB · 목록 {mf}")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
