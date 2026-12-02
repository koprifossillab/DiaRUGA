# 298 Winter 2005 북서태평양 도판 — P38 ODP 191 ch.2

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp-b` 에서 옮겼다)

P38 B 묶음(북태평양·동해)의 **ODP 191 ch.2**(Winter, Arney & Wise 2005, 북서태평양
일본 동쪽 심해 평원 ODP Site 1179 상부 마이오세~플라이스토세 규조 생층서). 북태평양
규조대(NPD)의 표준 종 — *Neodenticula*·*Actinocyclus oculatus*·*Proboscia curvirostris* —
를 LM 으로 고르게 보여 준다. 1985 Akiba(북서태평양 DSDP 87)의 짝이라 권역은 `global` 이다.

| | 수 |
|---|---|
| 도판 | Plate P1~P11 중 **P1~P10** (p.21~33 · P5·P6·P9 는 캡션 쪽 다음 쪽에 도판) |
| 캡션의 그림 · 크롭 | 108 · 108 · 이름 없는 크롭 0 |
| 도감 항목 | **65** · 자리 108 (`atlas/2005-winter-nwpacific.json`) |
| 손 상자 | **7** (1쪽 · P6 p.28) |
| 크롭 표시 | `2005win` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 7종 → `Diadiction/names/algaebase/winter2005_todo_20261202.md` |

## 짜임

디지털 권이라 캡션은 텍스트 레이어에서 저자명만 빼고 옮겼다. 사진은 흰 종이 위의 옅은
회색 판이다. 앞선 편들의 문턱(밝기 230 안팎)으로는 판 하나가 30~50 조각으로 쪼개져서,
**문턱 240 · `min_area` 20000 · `min_side` 80** 으로 판째 잡았다(`PARAMS`). 그러면
캡션 글자는 면적에서 걸러지고 판 하나가 상자 하나가 된다. 번호 순서만 쪽마다
짚었다(`ASSIGN`).

## 손 상자 일곱

- **Plate P6(p.28)의 1~6** — 왼쪽 위의 작고 옅은 판 여섯이 문턱 240 에 안 잡혔다
- **같은 쪽의 34** — 아래쪽 가는 판 하나를 놓쳤다

크롭은 연락 시트로 전부 봤다. 크롭마다 인쇄된 그림 번호가 파일 번호와 맞는다.

## 정한 것

- **Plate P11 은 뺐다** — *Distephanus*·*Dictyocha* 규질편모조라 규조가 아니다
- **P6 의 18 `Nitzschia sicula var.`** — 원문에 변종 이름이 없다. 271 의
  `Rouxia peragalli variety` 처럼 `Nitzschia sicula variety` 로 적었다(파서가 종
  *N. sicula* 로 읽는다 — 271 과 같다)
- **P7 의 9 `Lithodesmium reynoldsii?`** — 원문 `?` 가 이름 끝에 붙어 있어 그대로
  뒀다(`unreadable`)
- **P8 의 `Thalassiosira sp. D/C Akiba 1985`** 는 `sp. D sensu Akiba 1985` 로 적었다
  (`genus_only`). 원문 "Thalassiosira sp. D of Akiba (1985)" 의 뜻이다
- **P10 의 4** — 원문이 "aberrant specimen" 을 덧붙였다. 꼴 표시라 이름에 안 넣었다
- 철자는 인쇄대로다(`tesselata` · `nordenskioeldii`)

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매겼다(298~301 · 도감 53 · 항목 4,950)
- `sync_paper_plate_images.py --only 2005_winter_odp191_northwest_pacific` ·
  `render_atlas_pages.py --only 2005-winter-nwpacific` 는 모을 때 돌린다
- AlgaeBase 7종
