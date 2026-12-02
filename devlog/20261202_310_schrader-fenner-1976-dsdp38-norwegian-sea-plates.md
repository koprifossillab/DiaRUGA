# 310 Schrader & Fenner 1976 노르웨이해 DSDP 38 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp38-30` 에서 옮겼다)

P38 C 묶음(그 밖의 바다)의 **DSDP 38 ch.30**(Schrader & Fenner 1976, *Norwegian Sea
Cenozoic diatom biostratigraphy and taxonomy*). Site 336~348 의 신생대 규조이고 이 묶음에서
가장 큰 편이다 — 45판. 새 종이 쉰 넘게 있다(*Rhizosolenia bulbosa*·*Sceptroneis mayenica*·
*Cymatosira coronata*·*Thalassiosira lusca* …). 같은 장이 이미 도감에 있는지 먼저 보았고,
없었다(같은 해 Schrader 첫 저자 편은 274 의 DSDP 35 남태평양이다).

| | 수 |
|---|---|
| 도판 | Plate 1~45 (캡션 짝수 쪽 p.90~178 · 도판 홀수 쪽 p.91~179) |
| 캡션의 그림 · 크롭 | 821 · 830 (a·b·c 부분 라벨로 나눈 그림 여덟이 17장) · 이름 없는 크롭 0 |
| 도감 항목 | **303** · 자리 821 (`atlas/1976-schrader-norwegiansea.json`) |
| 손 상자 | 201 (서른다섯 쪽) |
| AlgaeBase 판정 없음 | 118종 → `Diadiction/names/algaebase/schraderfenner1976_todo_20261202.md` |
| 크롭 표시 | `1976snw` — 274 의 `1976sch` 와 겹쳐 `CROP_TAG` 로 비켰다 |
| 권역 | `global` |

원본은 NAS `papers/odp-dsdp/dsdp/dsdp38_30.pdf` 를 `papers/1976_schrader_fenner_dsdp38_norwegian_sea.pdf`
로 옮겨 두었다(179쪽).

## 캡션

텍스트 레이어(`pdftotext -layout`)에서 머리줄(`Figures 1-4  Sceptroneis vermiformis n. sp.`)만
옮겼다 — 시료 번호·저자·배율은 옮기지 않는다. 두 단으로 짠 쪽(Plate 23 등)은 줄 가운데서
시작하는 `Figure` 를 갈라 읽었다 — 처음엔 오른쪽 단을 통째로 놓쳤다. 그림 번호가 1 부터
끝까지 이어지는지 도판마다 세어 빠진 것(P9 의 13·14 `Figure;5` · P35 의 23 `Figure23` ·
P30 의 `16(?)`)을 찾아 넣었다.

- `forma` → `f.`, `Genus and species indet. (5)` → `Genus and species indet.`(괄호 번호는 뗐다)
- `(type)`·`(headpole)`·`(footpole)`·`(700X)` 같은 덧말은 뺐다
- **`(?)` 는 원문 자리대로 붙였다** — 저자 뒤에 있던 것은 이름 끝으로(`Nitzschia kanayensis
  Schrader (?)` → `Nitzschia kanayensis?`), 종소명과 `n. sp.` 사이의 것은 그 자리에
  (`Sceptroneis tenue? n. sp.`), 속명 뒤의 것도 그대로(`Cymatosira ? sp.`)
- `Figures 15, 16(?)`(P30) 은 15 를 그냥, 16 을 `Stephanopyxis barbadensis?` 로
- `Xanthiopyxis sp. A Wornardt`(P40 fig2) 는 `sp. A` 를 살렸다

OCR 이 깬 것은 쪽을 렌더해 읽었다: `ported`→*porteri* · `tenuicomis`→*tenuicornis* ·
`unicomitus`→*unicornitus* · `tetradadia`→*tetracladia* · `decoratüm`→*decoratum*.
**인쇄 철자는 그대로** — `nicobaria`(P1) · `occulus-iridis`(P33·34) · `kützingii`(P14) ·
`Periptera`(P6) 와 `Pteriptera`(P39) 가 한 논문 안에서 갈린다. `szurdokpuespo<ckiensis`(P40)
는 인쇄본에 `<` 가 찍혀 있어 그 한 글자만 뗐다.

## 상자

이 논문의 도판에는 **초점을 달리한 두 장을 번호 하나로 붙인 그림**이 많다 — 번호가 두 장
사이 아래에 있다(P3·P9·P15 는 거의 전부). 자동 상자는 두 장을 따로 잡으므로, 같은 그림에
짚은 상자가 둘 이상이면 하나로 합쳐 손 상자로 썼다. 긴 개체가 두세 조각으로 잡힌 것
(P3 의 19·21, P24 의 21)도 같은 길로 합쳤다.

두 그림을 함께 문 상자는 둘로 나눴다 — 위아래로 늘어선 것은 가장 흰 줄을 찾아 가르고,
그래도 안 되는 것(서로 걸친 것 · 상자 하나가 대여섯을 문 것)은 격자 위에서 눈으로 쟀다.
P30(일곱) · P33(다섯) · P34(다섯) · P29(넷) · P42(넷) 이 그런 쪽이다. 짚기를 표로 두고
(`spec_s76n.py` → `ASSIGN`·`MANUAL_BOXES` 를 찍는 스크립트) 쪽마다 상자 수가 표와 맞는지
단언하게 했다.

- **P24 의 18** — 라벨 18 이 아래 개체와 가운데 기둥 사이에 있어 둘을 함께 18 로 묶었다
- **P40 의 15** — 원반과 가시 둥근 것 사이에 번호가 있어 둘을 함께 묶었다
- **P26 의 10 번 상자 · P36 의 조각 둘 · P38·P45 의 쪽 번호**는 버렸다

**대조 시트 45장을 전부 눈으로 넘겨 보았다.** 이름 ↔ 그림이 어긋난 것은 없었다. 시트를
보다가 캡션 둘을 더 고쳤다 — P37 fig6 은 원문이 `Goniothecium tenue Brun var. structuralis`
(저자가 변종 앞에 있어 초안이 변종을 떨궜다), P40 fig2 는 위의 `sp. A`.
겹친 사각형이라 이웃 그림이 비치는 크롭이 있다(P12·P22·P25 의 가는 개체들) — 휜 개체는
사각형으로 가를 수 없다.

## 정한 것

- **Plate 25 의 36~41(Archaeomonadaceae)은 뺐다** — 규조가 아니다(규질 시스트). 상자는
  `None`. 나머지 44 도판은 전부 규조다
- **휴면포자** — `Chaetoceros spore`·`Chaetoceros sp. (spore)`·`Chaetoceros species
  bristle` 은 `Chaetoceros sp.` 로, 속을 정하지 못한 `Resting spore` 와 `Chaetoceros (?)-Hemiaulus
  (?) resting spore`(P38·P40·P45) 는 `Genus and species indet.` 로 두었다 — 원문이 두 속 사이에서
  정하지 않았다
- `Coscinodiscus symbolophorus group`(P20 fig1) 은 `group` 을 뗐다
- `Central part of a Coscinodiscus sp.`(P32 fig6) 은 `Coscinodiscus sp.`
- `Monobrachia n. gen. simplex n. sp.`(P41) 은 `Monobrachia simplex n. sp.`
- `Sceptroneis humuncia n. sp. var. tridens n. var.`(P24 fig26) 는 가운데 `n. sp.` 를 떼어
  `Sceptroneis humuncia var. tridens n. var.` 로 — 그대로 두면 파서가 `genus_only` 로 떨군다.
  파서는 고치지 않았다
- **권역은 `global`** (C 묶음의 약속)
- `aff.`·`cf.` 이름은 파서가 `unreadable` 로 둔다 — 다른 도감과 같은 동작이라 손대지 않았다

## 남은 것

- 모을 때: devlog 번호 · `test_atlas` 수(도감 +1 · 항목 +303) · `sync_paper_plate_images`·
  `render_atlas_pages`
- AlgaeBase 118종 — 이 논문의 새 종이 쉰 남짓이라 "AlgaeBase 에 없음" 이 많을 것이다
- `Periptera`(P6) ↔ `Pteriptera`(P39) — 같은 종을 두 철자로 적었다. 어느 쪽이 맞는지는
  AlgaeBase 답을 보고 정한다
- 스크래치 `p38/s76n/`(캡션 초안·짚기 표·시트)은 통합 뒤 지워도 된다
