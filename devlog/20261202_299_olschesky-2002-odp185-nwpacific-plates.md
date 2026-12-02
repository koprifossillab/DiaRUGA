# 299 Olschesky & Laws 2002 북서태평양 도판 — P38 ODP 185 ch.2

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp-b` 에서 옮겼다)

P38 B 묶음의 **ODP 185 ch.2**(Olschesky & Laws 2002, 북서태평양 ODP Hole 1149A
플라이오세~후기 플라이스토세 규조 data report). 북태평양 *Neodenticula* 대와 적도
태평양 *Nitzschia jouseae*~*Pseudoeunotia doliolus* 대가 겹치는 자리라 두 규조대의
표준 종이 한 권에 있고, 옮겨 온 연안·저서 종(*Epithemia*·*Navicula*·*Diploneis*)도
도판에 들어 있다. 앞 편(2005 Winter)과 같은 북서태평양이라 권역은 `global` 이다.

| | 수 |
|---|---|
| 도판 | Plate P1~P9 (p.23~31 · 캡션이 도판 위에 같이 있다) |
| 캡션의 그림 · 크롭 | 79 · 79 · 이름 없는 크롭 0 |
| 도감 항목 | **68** · 자리 79 (`atlas/2002-olschesky-nwpacific.json`) |
| 손 상자 | **0** |
| 크롭 표시 | `2002ols` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 12종 → `Diadiction/names/algaebase/olschesky2002_todo_20261202.md` |

## 짜임

디지털 권이고 판 짜임이 2005 Winter 와 같다(흰 종이 위 회색 판). 같은 문턱(240 ·
`min_area` 20000 · `min_side` 80)으로 9쪽 모두 상자 수가 캡션의 그림 수와 맞았다.
번호 순서만 쪽마다 짚었다(`ASSIGN`). 크롭은 연락 시트로 전부 봤다.

## 정한 것

- **철자는 인쇄대로 뒀다** — `Thalssiosira leptopus` · `Roperioa tesselate` ·
  `Rosiella tatsunokuchiensis`(·`cf.`) · `Asteromphalus hepatis` ·
  `Nitzschia kolackzeckii` · `Nitschia cf. sisula`. 앞선 편들의 규칙이다. 짐작한 바른
  철자는 AlgaeBase 목록 비고에 적었다. 속 이름이 틀린 넷(`Thalssiosira`·`Roperioa`·
  `Rosiella`·`Nitschia`)은 도감에서 따로 떨어진 속으로 보인다 — 판정이 오면 고친다
- **약자는 폈다** — P1 의 6 `T. eccentrica` → *Thalassiosira*, P4 의 7 `A. oculatus` →
  *Actinocyclus*. 같은 도판 안의 앞 이름이 근거다
- **P5 의 3 `Arachnoidiscus schmidtii n. sp. Hajos`** 에서 `n. sp.` 를 뺐다 — 이 논문이
  세운 이름이 아니다(저자를 Hajós 로 단다). 붙여 두면 도감이 이 논문의 신종으로 읽는다
- **P7 의 9 "Unknown species A"** 는 `Gen. et sp. indet. A` 로 적었다 — 그대로 두면
  `Unknown` 이 속으로 읽힌다. 270 의 표기다(속 칸이 빈다)
- **`species A`** 는 `sp. A` 로 줄였다(`Thalassiosira sp. A` · `Epithemia sp. A`)
- P8 의 2·3 은 같은 *Nitzschia interruptestriata* 를 두 시료에서 보인 것이다 —
  원문대로 두 자리다
- P8 의 9 캡션은 원문이 "(Sample 185-1149A-" 를 빠뜨렸다 — 시료는 안 옮기니 그대로다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매겼다(298~301 · 도감 53 · 항목 4,950)
- `sync_paper_plate_images.py --only 2002_olschesky_laws_odp185_nwpacific` ·
  `render_atlas_pages.py --only 2002-olschesky-nwpacific` 는 모을 때 돌린다
- AlgaeBase 12종
