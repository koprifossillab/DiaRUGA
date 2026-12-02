# 340 Martini 1982 필리핀해 도판 — P38 DSDP 60 ch.29

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small5` 에서 옮겼다)

P38 C 묶음의 **DSDP 60 ch.29**(Martini 1982, 필리핀해 DSDP Leg 59·60 플라이오세·제4기 규조·규질편모조·
해면 골편·내골격 와편모조). 권역은 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1·2 (p.7·8 · 캡션이 도판 아래 같은 쪽) — Plate 3·4 는 뺐다 |
| 캡션의 그림 · 크롭 | 15 · **15** · 이름 없는 크롭 0 |
| 도감 항목 | **13** · 자리 15 (`atlas/1982-martini-philippine.json`) |
| 손 상자 | **4** (Plate 2 의 3·4·6·8) |
| 크롭 표시 | `1982mar` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 0종 |

## 짜임

스캔 낱장. Plate 1 은 SEM, Plate 2 는 광학. Plate 2 는 옅은 회색 바탕이라 3·4·6·8 이
조각으로 갈려 손 상자로 떴다(90 dpi 눈금 렌더에서). 연락 시트 2장을 전부 봤다.

## 정한 것

- **규조는 Plate 1·2 뿐이다** — Plate 3 은 규질편모조·내골격 와편모조·방산충, Plate 4 는 해면
  골편이라 뺐다(비규조는 넣지 않는다)
- `Pseudotriceratium Wallichi` 의 종소명을 소문자로 적었다
- 배율·시료는 뗐다
- DOI 는 적지 않았다 — 장 목록(`chapters.tsv`)에서 잘려 있어 짚을 근거가 없다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1982_martini_dsdp60_philippine_sea` ·
  `render_atlas_pages.py --only 1982-martini-philippine` 는 모을 때 돌린다
