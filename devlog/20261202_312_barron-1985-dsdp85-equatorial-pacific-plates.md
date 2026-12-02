# 312 Barron 1985 적도 태평양 후기 에오세~홀로세 규조 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-dsdp81-85-54` 에서 옮겼다)

P38 C 묶음(그 밖의 바다)의 **DSDP 85 ch.8**(Barron 1985, 중앙 적도 태평양 Site 572~575 ·
후기 에오세~홀로세 규조 생층서). 적도 태평양 저위도 규조대의 기준 단면이다. 새 종 둘
(*Coscinodiscus loeblichii* · *Thalassiosira tappanae*)과 새 변종 셋(*C. yabei* var.
*ellipticus* · *C. lewisianus* var. *rhomboides* · var. *spiralis*)의 원기재 도판이 들어 있다.

| | 수 |
|---|---|
| 도판 | Plate 1~9 (pdf p.36~44) 전부 규조 |
| 캡션의 그림 · 크롭 | 104 · 104 · 이름 없는 크롭 0 |
| 도감 항목 | **85** · 자리 104 (`atlas/1985-barron-equatorial.json`) |
| 손 상자 | 17 (8쪽) |
| AlgaeBase 판정 없음 | 18종 → `Diadiction/names/algaebase/barron1985_todo_20261202.md` |

## 설정

281(Barron 1981)과 같은 꼴의 스캔 — 텍스트 레이어가 있고 캡션이 도판 아래에 있다. 쪽마다
캡션 첫 줄 높이로 아래 여백을 줬다. 크롭 표시는 기본 `1985bar` — 겹치는 것이 없다
(281 이 `1981bar`, 271 Akiba & Yanagisawa 가 `1985aki`).

**손 상자가 많은 것은 사진이 옅어서다.** 위상차가 아닌 명시야 사진이 많아 원반의 가장자리가
바탕과 거의 같은 밝기이고, 상자가 가운데 짙은 무늬만 조각조각 잡았다(Plate 2 의 6·10 ·
Plate 3 의 6·8 · Plate 4 의 7·8·10 · Plate 5 의 8 · Plate 8 의 3·4·11·15·16·21 등).
조각 상자는 `None` 으로 버리고 잰 사각형을 덧붙였다. 대조 시트에서 17개 다 그림 전체가
들어온 것을 봤다.

## 캡션

저자명과 꼴 표시(`low and high focus`·`plicate form`·`Miocene form`·`elongated form`·
`coarse indented form of the late Oligocene`)는 이름에 안 넣었다(281). OCR 깨짐은 렌더해
읽었다 — `van`→`var.` · `s. stn`→`s. str.` · `schradeh`→`schraderi` · `Rossiβlla`→`Rossiella` ·
붙여 쓴 `Cestodiscuspeplum`·`Rossiellapaleacea`·`Nitzschiapraereinholdii`·
`Denticulopsispraedimorpha`. `cyclindrica`·`temperi` 는 렌더해 봐도 인쇄가 그렇다 — 그대로 뒀다.

- **`sensu`** — `Cestodiscus pulchellus Greville sensu Jousé (1977)` 은 `sensu Jousé`,
  `Nitzschia porteri Frenguelli sensu Burckle (1972)` 는 `sensu Burckle` 로 줄였다(271 의
  `sensu Barron` 과 같은 꼴). 파서는 꼬리를 떼고 이항명을 잡는다
- **`Aulacodiscus sp. (figured by Jousé [1977] as Actinodiscus barbadensis Greville)`** 는
  `Aulacodiscus sp.` 만 둔다. 괄호 안은 남의 감정이라 이름이 아니다
- **`s. ampl.`·`s. str.`** 은 원문이 같은 종을 둘로 가른 것이라 그대로 둔다
  (`Craspedodiscus coscinodiscus` · `Nitzschia cyclindrica` — 각각 두 항목).
  `Coscinodiscus nodulifer var. cyclopus s. str.` 은 종하 칸에 `s. str.` 까지 들어간다.
  Plate 3 의 2(꼬리 없음 · "Miocene form")와 두 항목이 되는 것이 원문 뜻과 맞다

## Plate 9 의 1 — `n. sp.` 를 `n. var.` 로

원문은 Plate 9 의 1 을 `Coscinodiscus yabei var. ellipticus Barron, n. sp., Isotype` 으로
적었다. 같은 분류군의 Holotype 인 Plate 4 의 9 는 `n. var.` 이고, 변종에 `n. sp.` 는 맞지
않는다. **같은 논문의 표기로 맞춰 한 항목이 되게 했다**(283 의 속명 맞추기와 같은 판단).

- **버린 것:** 인쇄 그대로 두기. 그러면 `var. ellipticus n. sp.` 와 `var. ellipticus n. var.`
  가 두 항목으로 갈려 한 변종의 Holotype 과 Isotype 이 도감에서 따로 뜬다

## 정한 것

- `n. sp.`(Plate 9 의 1)는 같은 변종의 `n. var.` 로 맞춘다
- `sensu …(해)` 는 해를 뗀다 · 남의 감정 괄호는 뺀다
- 꼴 표시는 이름에 안 넣는다
- 권역은 `global`(적도 태평양 — C 묶음)

## 남은 것

- `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages` (모을 때)
- AlgaeBase 18종
