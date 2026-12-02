# 336 Baldauf & Monjanel 1989 래브라도해 올리고세 도판 — P38 ODP 105 ch.20

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small5` 에서 옮겼다)

P38 C 묶음의 **ODP 105 ch.20**(Baldauf & Monjanel 1989, 래브라도해 DSDP Site 112·ODP Hole 647A
올리고세 규조 생층서). 저위도·남쪽 고위도·노르웨이-그린란드해 요소가 섞인 고(古) 규조 —
*Cestodiscus*·*Hemiaulus*·*Triceratium*·*Stephanopyxis*. 권역은 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1~4 (p.22~25 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 61 · **61** · 이름 없는 크롭 0 |
| 도감 항목 | **51** · 자리 61 (`atlas/1989-baldauf-labrador.json`) |
| 손 상자 | **61** (전부) |
| 크롭 표시 | `1989bal` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 5종 → `Diadiction/names/algaebase/baldaufmonjanel1989_todo_20261202.md` |

## 짜임

**검은 바탕 한 판**이라 탐지가 판 전체를 상자 하나로 잡는다 — 273 처럼 그림마다 손 상자를
떴다(100 dpi 눈금 렌더에서 재서 200 dpi 로 바꿨다 · ASSIGN 은 전부 None). 연락 시트 4장을
전부 봤고 크롭마다 찍힌 번호가 이름과 맞는다.

## 정한 것

- **초점·겹침으로 두 장인데 번호가 하나인 자리는 한 상자로 묶었다** — Plate 1 의 6·9·12·13 ·
  Plate 2 의 6 · Plate 3 의 5. 가르면 번호 없는 조각이 생긴다
- **속명·종소명 오식은 같은 논문이 다른 자리에서 쓴 철자로 맞췄다**(283 선례) —
  `Trincarica`·`Trinacraia`→`Trinacria` · `Screptroneis`→`Sceptroneis` · `polycystinorium`→
  `polycystinorum` · `unguiulatum`→`unguiculatum`. OCR 이 깬 `cf. concfeco/ww` 는 본문의
  `Triceratium cf. condecorum`
- 인쇄 철자는 그대로다 — `Sceptroneis humunica`(본문 분류 목록도 같다) · `Sceptroneis tenue` ·
  `Hemiaulus porteus`
- `Genus and species indet. 10`(원문 `idet`)은 파서가 읽는 꼴로 적었다
- 저자명·시료·크기는 뗐다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1989_baldauf_monjanel_odp105_labrador_oligocene` ·
  `render_atlas_pages.py --only 1989-baldauf-labrador` 는 모을 때 돌린다
