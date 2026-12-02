# 287 Arney 외 2003 케르겔렌 고원 Site 1140 도판 — P38 ODP 183 ch.6

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp-small-a` 에서 옮겼다)

P38 A 묶음의 **ODP 183 ch.6**(Arney, McGonigal, Ladner & Wise 2003, 케르겔렌 고원 ODP
Site 1140 하부 올리고세~중기 마이오세 규조 생층서). 276(Bohaty 외 2003 · 같은 권 ch.9)의
이웃 장이다. 새 이름은 없고 층서 표지종 도판이다.

| | 수 |
|---|---|
| 도판 | Plate P1~P4 (pdf p.18~21, 캡션이 도판 위 같은 쪽) |
| 캡션의 그림 · 크롭 | 40 · 40 · 이름 없는 크롭 0 |
| 도감 항목 · 자리 | **32** · 40 (`atlas/2003-arney-kerguelen.json`) |
| 손 상자 | 5 (2쪽) |
| 크롭 표시 | `2003arn` (겹침 없음) |
| AlgaeBase 판정 없음 | 3종 → `Diadiction/names/algaebase/arney2003_todo_20261202.md` |

doi 는 P38 목록에 비어 있었다 — 같은 권의 276 이 파일 `SR_016` ↔ doi `.016` 이라
`10.2973/odp.proc.sr.183.009.2003` 으로 짚고 doi.org 에서 `183_SR/009` 로 풀리는 것을
확인했다.

## 276 과 같은 방식

디지털 권이라 설정 한 벌(`grow=3 · min_area=3000 · min_side=40`)로 거의 끝났다. 쪽마다
앞의 상자 몇은 캡션 글자다 — `ASSIGN` 에서 `None` 으로 걷는다.

- **Plate P2 의 4~7 은 테두리 안에 모은 판**(배율이 다른 20 µm 막대 묶음)이라 상자 하나로
  잡혔다 — 손 상자 넷으로 갈랐다
- **Plate P4 의 2 는 가시가 옅어 조각 셋**으로 잡혔다 — 손 상자 하나로 이었다

대조 시트 4장을 다 봤다 — 번호·이름이 어긋난 것 0.

## 정한 것

- **철자는 인쇄 그대로.** `Dactyliozolen antarcticus` 는 렌더해 보니 원문이 그렇다
  (*Dactyliosolen* 의 오식으로 보인다 — AlgaeBase 목록 비고에 적었다)
- **`Stephanopyxis turris group`(P2 의 2·3)의 `group` 은 이름에 안 넣었다.** `group` 은
  종소명 꼴이라 이명법으로 세우면 없는 이름이 생긴다(`name_fields` 머리말의 경고)
- **`Hemiaulus sp. aff. H. giganteus`(P2 의 12)는 `Hemiaulus aff. giganteus` 로 줄였다**
  — 276 의 `Thalassiosira sp. cf. T. eccentrica` 와 같은 처리

## 남은 것

- 하루치 브랜치로 옮길 때: devlog 번호 · `test_atlas` 수(이 편 +1 도감 · +32 항목) ·
  `sync_paper_plate_images` · `render_atlas_pages`
