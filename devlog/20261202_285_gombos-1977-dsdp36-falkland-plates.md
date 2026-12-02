# 285 Gombos 1977 포클랜드 고원 도판 — P38 DSDP 36 ch.11

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp36` 에서 옮겼다)

P38 A 묶음의 **DSDP 36 ch.11**(Gombos 1977, 포클랜드 고원·말비나스 외분지 DSDP Leg 36
고제3기·신제3기 규조). Site 327(후기 팔레오세)·328(후기 에오세~올리고세)의 규조대를
처음 세운 편이고, 새 이름 다섯(*Coscinodiscus vulnificus* · *Nitzschia clementei* ·
*Hemiaulus inaequilaterus* · *Stephanopyxis superba* var. *bispinosa*·var. *trispinosa*)의
원기재 도판이다. 278·279(같은 저자의 DSDP 71 두 편)의 6년 앞선 짝이다.

| | 수 |
|---|---|
| 도판 | Plate 1~42 중 **41** (캡션 짝수 쪽 p.30~112 · 도판 다음 홀수 쪽) |
| 캡션의 그림 · 크롭 | 285 · 285 · 이름 없는 크롭 0 |
| 도감 항목 | **127** · 자리 285 (`atlas/1977-gombos-falkland.json`) |
| 손 상자 | **11** (6쪽) |
| 크롭 표시 | `1977gom` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 14종 → `Diadiction/names/algaebase/gombos1977_todo_20261202.md` |

## 짜임

274·277 과 같다 — 캡션은 짝수 쪽, 도판은 다음 홀수 쪽(`28 + 2n`, `29 + 2n`).
텍스트 레이어가 깨끗해(스캔이지만 OCR 이 고르다) 캡션은 렌더 없이 옮겼다. 도판 쪽마다
첫 상자는 머리말 `PALEOGENE AND NEOGENE DIATOMS` 라 버린다. 41 쪽 모두 사진 크기가
커서 상자 검출이 대체로 맞았고, 번호 순서만 쪽마다 짚었다(`ASSIGN`).

## 손 상자 열하나

- **Plate 29 의 1 · Plate 31 의 1·2 · Plate 36 의 2·4 · Plate 39 의 1~4** — 원반·삼각
  개체의 밝은 가장자리에서 상자가 조각났다. 조각을 버리고 그림 하나를 감싸게 그렸다.
  Plate 31 의 1·2 는 원래 반쪽 원반 둘이 나란히 붙은 그림이다(번호도 둘)
- **Plate 24 의 2** — SEM 한 장이 겹친 상자 셋으로 잡혔다
- **Plate 10 의 2** — 오른쪽 가장자리 띠가 따로 잡혀 상자가 덜 덮었다

겹친 사진이라 크롭 가장자리에 이웃 그림 귀퉁이가 드는 자리가 있다(Plate 24 의 5 에
3 의 아래, Plate 33·35·36 의 팔 끝). 앞선 편들과 같은 정도라 그대로 뒀다.

## 정한 것

- **Plate 41 은 뺐다** — "Typical fields of view of late Eocene siliceous interval"
  (×300) 두 장이라 낱개 그림이 아니다(279 의 Plate 26 과 같은 처리)
- **Plate 1 의 "Figures 1-6 Eucampia balaustium" 은 1~5 로 읽었다.** 시료 목록이 1~5 이고
  바로 아래 "Figures 6, 7 Bogorovia veniamini" 가 6 을 다시 쓴다 — 원문 오식이다.
  크롭으로도 6 은 *Bogorovia* 꼴이다
- **`(?)` 는 이름 끝 `?` 로** 옮겼다(`Actinocyclus ingens?` · `Denticula hustedtii?`) —
  270 과 같다. `unreadable` 로 읽힌다
- **Plate 15 의 4~6 `Hemiaulus "artifacts"`** 는 원문 그대로다(`unreadable`)
- **변종 `v.`·`n.v.` 꼬리는 원문대로** — 278·279 뒤로 파서가 `v.` 를 변종으로,
  `n.v.` 를 꼬리로 읽는다. `Synedra jouseana v. A` 도 변종 칸에 `v. A` 로 들어간다
  (비공식 이름이라 AlgaeBase 에는 안 묻는다)
- 저자명은 앞선 편들처럼 뺐다. 철자는 인쇄대로다(`elliptopora` — 277 은 `elliptipora`,
  `molleri` — 279 는 `moelleri`, `eocenica` — 279 는 `eocaenica`, `disimilis`,
  `gracillium`). 짐작한 바른 철자는 AlgaeBase 목록 비고에 적었다

파서는 이번에 안 고쳤다.

## 남은 것

- 판과 반입은 묶어서(사용자가 12-08 에 정한다)
- `sync_paper_plate_images.py --only 1977_gombos_dsdp36_falkland` ·
  `render_atlas_pages.py --only 1977-gombos-falkland` 는 모을 때 돌린다
- AlgaeBase 14종
