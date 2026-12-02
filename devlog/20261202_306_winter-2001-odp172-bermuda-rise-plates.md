# 306 Winter 2001 버뮤다 라이즈 도판 — P38 ODP 172 ch.8

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp16-odp172` 에서 옮겼다)

P38 C 묶음의 **ODP 172 ch.8**(Winter 2001, 북대서양 버뮤다 라이즈 ODP Hole 1063D 상부
네 코어의 규조 생층서 자료와 도판 · 종마다 지금의 생태 선호를 짧게 붙였다). 298(Winter 2005
북서태평양)과 같은 저자의 data report 이고 판 꼴도 같다. 권역은 `global` 이다(그 밖의 바다).

| | 수 |
|---|---|
| 도판 | Plate P1~P14 (p.36~49 · 캡션이 도판 위에 같이 있다) |
| 캡션의 그림 · 크롭 | 94 · **128** (한 그림의 사진 여럿을 a·b·c 꼬리로) · 이름 없는 크롭 0 |
| 도감 항목 | **63** · 자리 94 (`atlas/2001-winter-bermuda.json`) |
| 손 상자 | **2** (Plate P7 의 3 · Plate P8 의 3b) |
| 크롭 표시 | `2001win` (겹치는 논문 없음 — 2001 은 `2001par` 뿐) |
| AlgaeBase 판정 없음 | 8종 → `Diadiction/names/algaebase/winter2001_todo_20261202.md` |

## 짜임

디지털 권이라 캡션은 텍스트 레이어로 읽었다. 298 과 같은 문턱(`thr` 240 · `grow` 3 ·
`min_area` 20000 · `min_side` 80)으로 판째 잡힌다. **한 그림 번호에 사진이 둘~셋 나란히
있는 자리가 많아**(초점·표본이 다른 같은 종) 따로 잡힌 판은 꼬리(`1a`·`1b`)로 갈랐고,
한 상자에 같이 잡힌 판은 그대로 한 장으로 뒀다.

Plate P7(*Ditylum*·*Rhizosolenia*)은 비스듬히 오린 사진이 서로 겹쳐 놓여 상자에 이웃이
든다 — 11 의 크롭에 10 의 윗부분이 들어오는 것은 피할 수 없어 그대로 뒀다. 3 은 가시
하나에 옆의 작은 띠면 셋까지가 한 그림이라 사람이 잰 상자로 바꿨고, Plate P8 의 3 아래
판은 위 판과 붙어 따로 안 잡혀 손으로 더했다. 크롭은 연락 시트 14장을 전부 봤다.

## 정한 것

- **번호 없는 사진은 옆 번호에 붙였다** — Plate P8 의 물결 꼴 긴 사진(번호 없음)은 바로
  옆 14 와 같은 꼴이라 `14b` 로, Plate P14 의 가운데 아래 원반(번호 없음)은 바로 위 4 와
  같은 꼴이라 `4b` 로 뒀다
- **`Gen. sp. indet.`** 은 `et` 없이 적혀 `INDET` 에 안 걸렸다 — 속 칸에 `Gen.` 이 남아
  `속이 약자로 남았다` 로 멈춘다. **정규식에서 `et`·`and` 를 있어도 없어도 되게** 넓혔다
  (파서 변경). 전체를 다시 돌려 다른 도감 JSON 은 바뀌지 않은 것을 확인했다. Plate P8 의
  14 · P14 의 1·2·4 네 자리가 원문처럼 한 항목으로 묶인다(서로 다른 개체일 수 있다)
- **`calcar avis` 는 붙임표를 넣어 `Pseudosolenia calcar-avis` 로** 적었다 — 띄어 두면
  종소명이 `calcar` 로 읽혀 없는 종이 생긴다
- **Plate P6 의 1 은 "*B. hyalinum* and *C. lasinosus*"** 로 한 사진에 두 종이다 — 갈라
  자를 틈이 없어 앞의 이름(*Bacteriastrum hyalinum*)으로 뒀다
- 약자만 폈다(P1 의 4 `A.` · P6 의 2·3 `B.` · P9 의 5 `R.`). 철자는 인쇄대로다
  (`lasinosus` · `Delphinius suriella` · `Surriella` · `nitzschiodes` · `dolious` · `marinia` ·
  `aguste-lineata` · `nitidis` · `cuniformis`). `Asteromphalus sp. A?` · `Ditylum sp.?` 의
  `?` 는 붙은 자리 그대로다. `Roperia tesselata (var 1)`·`(var 2)` 는 원문의 꼴 표시라
  괄호째 남겼다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 2001_winter_odp172_bermuda_rise` ·
  `render_atlas_pages.py --only 2001-winter-bermuda` 는 모을 때 돌린다
- doi 를 못 찾았다(장 첫 쪽에도 `chapters.tsv` 에도 없다) — 제목에서 뺐다
- AlgaeBase 8종(대부분 오식으로 보이는 원문 철자)
