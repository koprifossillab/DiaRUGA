# 342 Koç 외 1999 가더 드리프트 도판 — P38 ODP 162 ch.4

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small5` 에서 옮겼다)

P38 C 묶음의 **ODP 162 ch.4**(Koç, Hodell, Kleiven & Labeyrie 1999, 북대서양 가더 드리프트
ODP Site 983 고해상 플라이스토세 규조 생층서). 권역은 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1·2 (p.11·12 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 18 · **18** · 이름 없는 크롭 0 |
| 도감 항목 | **10** · 자리 18 (`atlas/1999-koc-gardar.json`) |
| 손 상자 | 0 |
| 크롭 표시 | `1999koc` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 0종 |

## 짜임

디지털 낱장 SEM. 상자가 그림과 하나씩 맞는다(`margin` 아래 25%). 연락 시트 2장을 전부 봤다.

## 정한 것

- **한 사진에 두 종이 있는 자리는 앞의 이름으로 뒀다**(306 선례) — Plate 1 의 7(*Nitzschia
  reinholdii* · *N. fossilis*) · Plate 2 의 4(*Proboscia curvirostris* · *N. fossilis*). 가를 틈이 없다
- DOI 는 적지 않았다 — 장 목록(`chapters.tsv`)에 이 권이 없다
- 저자명·시료·배율은 뗐다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1999_koc_hodell_odp162_gardar_drift` ·
  `render_atlas_pages.py --only 1999-koc-gardar` 는 모을 때 돌린다
