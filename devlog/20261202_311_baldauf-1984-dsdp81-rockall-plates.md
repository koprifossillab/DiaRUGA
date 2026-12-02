# 311 Baldauf 1984 북대서양 로콜 고원 신생대 규조 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-dsdp81-85-54` 에서 옮겼다)

P38 C 묶음(그 밖의 바다)의 **DSDP 81 ch.7**(Baldauf 1984, 로콜 고원 Site 552~555 ·
에오세~홀로세 규조 생층서와 고해양). 북대서양 후기 신생대 규조대를 세운 장이라 지표종
도판이 넓다. Plate 10~13 은 Site 553A 의 에오세 규조다.

| | 수 |
|---|---|
| 도판 | Plate 1~13 (pdf p.28~40) 전부 규조 |
| 캡션의 그림 · 크롭 | 159 · 159 · 이름 없는 크롭 0 |
| 도감 항목 | **96** · 자리 159 (`atlas/1984-baldauf-rockall.json`) |
| 손 상자 | 11 (7쪽) |
| AlgaeBase 판정 없음 | 6종 → `Diadiction/names/algaebase/baldauf1984_todo_20261202.md` |

## 설정

텍스트 레이어가 있는 스캔이고 캡션이 도판 아래에 같이 있다 — 281(Barron 1981)과 같은
방식이다. 쪽마다 캡션 첫 줄(`Plate N.`)의 높이를 `pdftotext -bbox` 로 재서 아래 여백으로
줬다(`PARAMS`). 크롭 표시는 기본 `1984bal` — `PAPER_META`·`CROP_TAG`·`plate/` 어디에도
없다.

손 상자 11개는 세 종류다.

- **옅어서 상자가 그림을 잘랐다** — Plate 2 의 5·6 · Plate 5 의 6·7 · Plate 7 의 6 ·
  Plate 9 의 4(옅은 테두리)
- **한 그림이 조각났다** — Plate 5 의 9·10(10 은 겹친 두 장) · Plate 10 의 7(삼각형 귀퉁이)
- **번호 하나 아래 사진이 둘이다** — Plate 11 의 2(삼각형 두 장 · 번호는 오른쪽 아래)와
  Plate 12 의 4(가운데 번호 양옆 두 장). 초점을 달리한 같은 개체로 보고 한 상자로 묶었다

## 캡션

저자명은 뺐고 `forma` 는 `f.` 로 줄였다. OCR 깨짐은 렌더해 읽었다 — `Actinóptychus` ·
`grunowü` · 붙여 쓴 `Rhizosoleniapraebarboi`·`Denticulopsispunctata`·`Coscinodiscuspraenitidus`.

**원문 오식은 인쇄 그대로 두되, 속명은 같은 논문이 바로 쓴 철자로 맞췄다**(283 선례).

- `Rhixosolenia hebatata`(Plate 2) → 속만 `Rhizosolenia`. 종소명 `hebatata` 는 그대로
- `Coscinidiscus yabei`(Plate 2 의 9) → `Coscinodiscus yabei`. Plate 8 의 5 와 한 항목이 된다
- `Tricetatium sp. 1`(Plate 11 의 2) → `Triceratium`. 렌더해 보니 r 자리가 뭉개져 있다

`odontells`·`tatragona`·`renticulata`·`nitzschoides`·`tesselata`·`reinholdi`(Plate 5 의 4 ·
Plate 4 의 `reinholdii` 와 두 항목) 는 인쇄 그대로다 — AlgaeBase 목록 비고에 짐작한 철자를 적었다.

`Coscinodiscus cf. lewisianus?`(Plate 8 의 8)는 `?` 가 이름에 붙은 채라 파서가 `unreadable`
로 읽는다. `Genus and sp. indet.`·`Genus and species indet.` 는 `INDET` 가 속 칸을 비운다.

## `Nitzschia marina-Nitzschia reinholdii`

Plate 4 의 1~4 를 원문은 두 종 사이의 이행형으로 적었다. 그대로 넣으면 파서가 종을
`Nitzschia marina-nitzschia` 로 읽어 없는 종이 하나 생긴다. 301(Gladenkov & Barron 1995)의 `Actinocyclus sp.
(ohotensis-ingens form)` 처럼 **속 수준 `Nitzschia sp. (marina-reinholdii)`** 로 적었다.

- **버린 것:** 앞 종(`N. marina`)이나 뒤 종(`N. reinholdii`)에 붙이기. 원문이 둘 다 아니라고
  적은 개체를 한쪽 종의 그림으로 만든다

## 정한 것

- 속명 오식 셋은 같은 논문의 철자로 맞춘다(종소명은 인쇄 그대로)
- 이행형 `N. marina-N. reinholdii` 는 속 수준으로 적는다
- 번호 하나 아래 두 장은 한 크롭으로 묶는다
- 권역은 `global`(북대서양 — C 묶음)

## 남은 것

- `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages` (모을 때)
- AlgaeBase 6종
- Plate 11 의 2 · Plate 12 의 4 가 정말 한 개체의 두 초점인지는 원문이 말하지 않는다
