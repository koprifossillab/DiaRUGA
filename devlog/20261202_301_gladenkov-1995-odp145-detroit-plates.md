# 301 Gladenkov & Barron 1995 디트로이트 해산 도판 — P38 ODP 145 ch.2

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp-b` 에서 옮겼다)

P38 B 묶음의 **ODP 145 ch.2**(Gladenkov & Barron 1995, 북서태평양 디트로이트 해산 동쪽 사면
ODP Hole 884B 올리고세~전기 중기 마이오세 규조 생층서). 북태평양 올리고세·전기 마이오세
규조대(*Rocella vigilans* → *Crucidenticula kanayae*)를 처음 세운 편이고, 새 종
*Thalassiosira praefraga* 의 원기재 도판(Plate 2 의 9 가 완모식)이 들어 있다. 권역은
`global` 이다.

| | 수 |
|---|---|
| 도판 | Plate 1~9 (p.13~21 · 캡션이 도판 아래에 같이 있다) |
| 캡션의 그림 · 크롭 | 186 · **201** (초점 다른 a·b·c 꼬리 15) · 이름 없는 크롭 0 |
| 도감 항목 | **79** · 자리 186 (`atlas/1995-gladenkov-detroit.json`) |
| 손 상자 | **2** (Plate 8 의 30a·30b) |
| 크롭 표시 | `1995gla` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 14종 → `Diadiction/names/algaebase/gladenkov1995_todo_20261202.md` |

## 짜임

150 dpi JPEG 스캔이고 오려 붙인 그림이 흰 바탕에 놓였다. **텍스트 레이어 OCR 이 학명을
깨뜨려**(`‰c<?‰ vigilans` · `/?oα?//ö semigelida`) 캡션 9 쪽을 전부 200 dpi 로 렌더해
읽었다. 그림 번호도 렌더로 짚었다.

위 머리말과 아래 캡션은 `margin` 으로 걷었다 — 아래 비율은 텍스트 레이어에서 캡션 첫 줄
(`Plate N.`)의 y 를 재고 조금 더 걷었다(쪽마다 0.285~0.33). 그래도 머리말
`DIATOM BIOSTRATIGRAPHY` 가 잡히는 홀수 쪽 셋(p.13·15·21)은 첫 상자를 `None` 으로 버린다.
`grow` 5 · `min_area` 3000 · `min_side` 40 으로 그림 하나가 상자 하나가 됐고, 붙은 한 자리
(Plate 8 의 30a·30b)만 흰 틈에서 손으로 갈랐다.

오려 붙인 그림이 촘촘해 크롭 가장자리에 이웃 그림 귀퉁이와 번호가 드는 자리가 많다.
앞선 스캔 편들과 같은 정도라 그대로 뒀다. 크롭은 연락 시트로 전부 봤다 — 크롭마다
인쇄된 번호가 파일 번호와 맞는다.

## 정한 것

- **초점 다른 사진(a·b·c)은 꼬리를 달아 따로 잘랐다** — 캡션이 "a, b = different
  focuses of the same specimen" 으로 같은 표본이라 밝히고, 도감에서는 같은 그림 번호의
  자리 하나로 묶인다(크롭 201 · 자리 186)
- **`Thalassiosira praefraga sp. nov.`** 는 원문대로 `sp. nov.` 를 붙였다 — 이 논문이 세운
  종이다
- **`A.`·`N.`·`C.`·`R.` 약자는 폈다** — `Azpeitia sp. aff. A. praenodulifera` →
  `Azpeitia sp. aff. Azpeitia praenodulifera` 따위. 270 의 `Fragilariopsis sp. aff.
  Fragilariopsis …` 와 같은 꼴이다(`genus_only`)
- **"Chaetoceros spore" 는 `Chaetoceros spp. (spore)` 로** 적었다 — 그대로 두면 `spore` 가
  종소명으로 읽혀 종 *Chaetoceros spore* 가 생긴다(`genus_only` 가 된다)
- **`Cestodiscus kugleri?`**(Plate 3 의 7)는 원문 `?` 가 이름 끝에 붙어 있어 그대로 뒀다
- `Hemiaulus sp. (pyxiloides)` · `Actinocyclus sp. (ohotensis-ingens form)` ·
  `Sceptroneis tenue-pesplanus group` · `Stellarima group` 은 원문 그대로다(`genus_only`)
- 저자명은 앞선 편들처럼 뺐다. 철자는 인쇄대로다(`magnaareolata` · `hotaense`)

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매겼다(298~301 · 도감 53 · 항목 4,950)
- `sync_paper_plate_images.py --only 1995_gladenkov_barron_odp145_detroit` ·
  `render_atlas_pages.py --only 1995-gladenkov-detroit` 는 모을 때 돌린다
- AlgaeBase 14종
- 같은 꼴의 잘못 읽기가 이미 있다 — `atlas/2001-park-bransfield.json` 의
  `Chaetoceros resting spores` 가 종 *Chaetoceros resting* 으로 들어가 있다(이 편에서는
  안 건드렸다)
