# 307 Schrader 1974 열대 인도양 DSDP 24 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp24-44` 에서 옮겼다)

P38 C 묶음(그 밖의 바다) **DSDP 24 ch.22**(Schrader 1974, 열대 인도양 신생대 부유
규조 층서). 시료는 거의 전부 Site 238(중앙 인도양 해령 동쪽, 남위 11°)이고 Plate 22
일부가 Site 213 이다. *Thalassiosira burckliana* · *T. plicata* · *T. symbolophora* ·
*T. miocenica* · *T. convexa* var. *aspinosa* · *Nitzschia indica* · *Roperia
praetesselata* · *Thalassiothrix monospina* 의 원기재 도판이다. 이 장이 들어 있는
도감은 아직 없었다(PAPER_META 대조).

| | 수 |
|---|---|
| 도판 | Plate 1~22 중 **21장** (캡션 짝수 쪽 pdf p.38~80, 도판 홀수 쪽 p.39~81) |
| 캡션의 그림 · 크롭 | 399 · **398** (Plate 2 의 11 번이 도판에 없다) · 이름 없는 크롭 0 |
| 도감 항목 | **112** · 자리 399 (`atlas/1974-schrader-indian.json`) |
| 손 상자 | 16 (세 쪽) |
| AlgaeBase 판정 없음 | 14종 → `Diadiction/names/algaebase/schrader1974_todo_20261202.md` |
| 권역 | `global` (C 묶음 — 인도양) |

크롭 표시 `1974sch` 는 PAPER_META·`CROP_TAG`·`Diadiction/plate/` 어디에도 없었다.

## 생김새

274(Schrader 1976)와 같은 판형 — 짝수 쪽 캡션, 다음 홀수 쪽 도판, 흰 바탕의 낱개
사진이다. 텍스트 레이어가 깨끗해 `pdftotext -layout` 으로 캡션을 읽었다. 기본
검출로 잡고 머리말·축척 막대 상자를 `None` 으로 버렸다(`PARAMS` 없음).

손 상자 16 은 전부 **이웃이 붙어 한 상자가 된 자리**다.

- Plate 2 — 사각 타일이 맞붙어 14 와 17 이 한 상자
- Plate 6 — 가는 우상 규조가 빽빽해 10·11, 12·26, 14·15, 16~18, 29·30 이 묶였다
- Plate 19 — *Biddulphia moholensis* 둘(2·3)과 그 아래 10a 가 한 상자

좁은 틈에서 가른 것이라 몇 크롭에 이웃 가장자리가 비친다.

대조 시트 21장을 다 봤다. 하나가 걸렸다 — Plate 2 의 15 와 20 이 바뀌어 있었다
(상자 번호를 겹쳐 본 그림의 라벨을 잘못 읽었다). 바꿔 다시 잘랐다. 그 밖에 크롭 안
번호와 파일 번호가 어긋난 것 0.

## 정한 것

- **Plate 13 은 뺐다** — 처트 조각 단면(퇴적물 시야)이라 낱개 그림이 없다
- **Plate 2 의 11 은 자르지 않았다** — 캡션은 `Figures 10-13 … convexa` 로 묶었지만
  도판에는 10·12·13 만 찍혀 있다. `UNCROPPED` 에 적었다. 항목의 자리는 남는다
- **저자명은 뗐다** — 1973 Schrader(B 묶음)와 같다. `sensu Burckle` 은 뜻이 있어 두고
  `emend. Kanaya` 는 뗐다
- **`sp. 1 Schrader` 의 `Schrader` 는 뗐다** — 이 논문 안의 꼬리표라 `Nitzschia sp. 1`
  로 둔다. Plate 10 의 `Thalassiosira sp. 7 Schrader (Thalassiosira lineata Jouse)` 는
  괄호를 살려 `Thalassiosira sp. 7 (Thalassiosira lineata)`
- **`spec.` 은 `sp.` 로 적었다** — `Pleurosigma spec`·`Actinocyclus spec. 1` 이
  `unreadable` 로 떨어진다. 다만 `Actinocyclus ellipticus spec. 1`(종 아래 꼬리표)은
  원문대로 뒀다
- **이름 아닌 묶음 표기를 고쳤다** — `Asteromphalus various species` 는
  `Asteromphalus spp. (various species)`(그대로면 종 *A. various* 가 생긴다),
  Plate 12 의 그냥 `Asterolampra` 는 `Asterolampra sp.`,
  `Nitzschia marina-miocenica Group, transitional forms` 는
  `… group (transitional forms)` — 쉼표 꼴이면 종 *N. marina-miocenica* 가 생기고
  괄호 꼴은 다른 `group` 들처럼 속 수준으로 읽힌다
- **`Gen. indet. species indet.` 는 `Gen. et sp. indet.`** — 파서가 아는 꼴(1973
  Schrader 선례)이라 속 칸이 빈다
- **OCR 깨짐** — `oestrupü`·`reinholdü`·`praebergonü`·`peterssonü` 의 `ü`, `Astinocyclus`,
  `ported`(→ *porteri*), `califomica`, `sç. 2`, `sp. HI`(→ III), `Kanay a`
- **`forma` 만 있고 이름이 없는 것은 원문대로** — `Actinocyclus ellipticus forma` ·
  `Triceratium cinnamomeum forma` 는 종으로 읽힌다(맞출 이름이 없다)

## 의심 남은 것

- **Plate 8 fig 7 `Asteromphalus hookerii Ehr. (?)`** — 원문은 `?` 를 저자 뒤에 떼어
  찍었다. 지침대로 옮기지 않고 `Asteromphalus hookerii (?)` 로 두어 **확정 종으로
  읽힌다**
- **`Nitzschia cylindrica-fossilis (?) transitional form`**(Plate 6 의 25·35)은
  학명 칸이 *N. cylindrica-fossilis* 로 잡힌다 — 두 종 사이 꼴이라는 뜻이라 맞출
  이름이 아니다. AlgaeBase 목록에서 뺐다

## 남은 것

- 판·반입은 모으는 쪽이 묶는다
- AlgaeBase 14종
