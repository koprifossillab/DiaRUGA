# 313 Barron 1980 열대 동태평양 상부 플라이오세·제4기 규조 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-dsdp81-85-54` 에서 옮겼다)

P38 C 묶음(그 밖의 바다)의 **DSDP 54 ch.17**(Barron 1980, 동태평양 해팽·갈라파고스
Site 419~427 · 상부 플라이오세~제4기 규조 생층서). 저위도 플라이스토세 지표종
(*Pseudoeunotia doliolus* · *Nitzschia reinholdii* · *Rhizosolenia praebergonii* ·
*R. matuyamai*)의 도판이다.

| | 수 |
|---|---|
| 도판 | Plate 1~11 (캡션 pdf p.10~30 짝수 · 도판 p.11~31 홀수) 전부 규조 |
| 캡션의 그림 · 크롭 | 128 중 126 · 이름 없는 크롭 0 (뺀 것 둘은 아래) |
| 도감 항목 | **69** · 자리 126 (`atlas/1980-barron-eastpacific-tropical.json`) |
| 손 상자 | 6 (4쪽) |
| AlgaeBase 판정 없음 | 4종 → `Diadiction/names/algaebase/barron1980ep_todo_20261202.md` |

## 크롭 표시는 `1980bep`

기본 표시 `1980bar` 는 **같은 해 같은 저자의 DSDP 57 편**(`1980_barron_dsdp57_off_northeast_japan`)
이 이미 쓴다. 그대로 두면 두 편의 크롭이 한 이름 아래 섞인다. `CROP_TAG` 로 `1980bep`
(eastern Pacific)를 줬다 — `PAPER_META`·`CROP_TAG`·`plate/` 어디에도 없다. 도감 키도
`1980-barron-eastpacific-tropical` 로 길게 써서 281 의 `1981-barron-eastpacific`(동북태평양
중위도)과 헷갈리지 않게 했다.

## 설정

274(Schrader 1976)와 같은 꼴 — 캡션이 짝수 쪽에 따로 있고 도판이 다음 홀수 쪽을 통째로
쓴다. `SOURCE` 가 `(8+2n, 9+2n)` 이다. 도판 쪽에 캡션이 없어 여백은 모든 쪽에 같은 값을 줬다.

손 상자 6개는 **겹쳐 찍은 사진**이다 — 원문이 `focal change` 로 적은 두 장 겹침(Plate 5 의 1 ·
Plate 8 의 9 · Plate 9 의 12)이 옅어 조각나거나 둘로 갈렸고, Plate 3 의 8·10·13 은 세로로
닿아 한 상자가 됐다.

## 뺀 그림 둘

- **Plate 7 의 14 `Chaetoceros spine`** — 가시 하나다. 각 껍질이 아니고 종도 없다
- **Plate 10 의 6 `Ethmodiscus rex … Fragment`** — 원문이 조각이라 적었다. 같은 종의
  3 (`Valve center`, 껍질 가운데 확대)은 종을 알아볼 수 있는 자리라 뒀다

둘 다 `UNCROPPED` 에 이유를 적었다.

## 캡션

저자명과 꼴·찍은 방식 표시(`coarse form`·`fine form`·`elongate`·`heavily silicified form`·
`multi-nodule form`·`without central nodule`·`focal change`·`reworked specimen`)는 이름에
안 넣었다. 원문이 같은 종을 둘로 가른 `Nitzschia fossilis … s. ampl.`(Plate 6 의 8)은 둔다.
Plate 6 의 9 "*Pseudoeunotia doliolus*. Transitional form from *Nitzschia fossilis*" 는
원문이 *P. doliolus* 로 적었으니 그 종에 붙였다.

- `Thalassiosira sp. 6 of Schrader, 1974` → `Thalassiosira sp. 6 sensu Schrader`(271 꼴)
- `Coscinodiscus plicatus Grunow (group)` → `Coscinodiscus plicatus group`. 파서는 앞선
  `Rhizosolenia alata group` 처럼 속 수준으로 읽는다
- OCR 은 렌더해 확인했다. `syliformis`(*styliformis*)·`oculusiridis`·`excentrica`·
  `ferelineata` 는 인쇄가 그렇다 — 그대로 뒀다

## 정한 것

- 크롭 표시 `1980bep` (`1980bar` 와 겹침)
- `Chaetoceros` 가시와 원문이 `Fragment` 라 적은 조각은 뺀다 · `Valve center` 는 둔다
- `sp. N of Schrader, 1974` 는 `sensu Schrader` · `(group)` 은 `group`
- 권역은 `global`(열대 동태평양 — C 묶음)

## 남은 것

- `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages` (모을 때)
- AlgaeBase 4종
