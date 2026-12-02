# 308 Bukry 1978 블레이크 노즈 DSDP 44 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp24-44` 에서 옮겼다)

P38 C 묶음(그 밖의 바다) **DSDP 44 ch.37**(Bukry 1978, 북대서양 서쪽 블레이크 노즈·
블레이크-바하마 분지 Site 389~391 의 신생대 코콜리스·규질편모조·규조 층서). 장의
중심은 규질편모조(Plate 1~8)와 해면 골편(Plate 10~14)이고 **규조 그림은 Plate 9·15~19
에만 있다** — 에오세(Site 390A)와 마이오세(Site 391A) 규조. 이 장이 들어 있는 도감은
아직 없었다(PAPER_META 대조).

| | 수 |
|---|---|
| 도판 | Plate 9·15·16·17·18·19 — **6장** (캡션 짝수 쪽 pdf p.36~56, 도판 홀수 쪽 p.37~57) |
| 캡션의 그림(규조만) · 크롭 | 67 · **68** (Plate 18 의 2 를 둘로 갈랐다) · 이름 없는 크롭 0 |
| 도감 항목 | **40** · 자리 68 (`atlas/1978-bukry-blakenose.json`) |
| 손 상자 | 2 (Plate 18 의 2a·2b) |
| AlgaeBase 판정 없음 | 2종 → `Diadiction/names/algaebase/bukry1978_todo_20261202.md` |
| 권역 | `global` (C 묶음 — 북대서양, 북위 30°) |

크롭 표시 `1978buk` 는 PAPER_META·`CROP_TAG`·`Diadiction/plate/` 어디에도 없었다
(같은 해의 `1978sch`·`1978jou`·`1978dzi` 와 겹치지 않는다).

## 생김새

캡션 짝수 쪽 · 도판 홀수 쪽은 274 와 같지만, 도판이 **회색 사진 타일을 가는 흰 줄
사이에 맞붙인** 꼴이다. 기본 검출(`grow` 9)은 쪽 전체를 상자 셋으로 잡았다. `PARAMS`
로 `grow=1, thr=235, min_area=20000` 을 주니 타일마다 하나씩 떨어졌다(여섯 쪽 다
타일 수 = 상자 수). 타일 안의 동그라미 번호를 대조 시트 6장에서 다 확인했다 —
어긋난 것 0.

## 정한 것

- **규조가 아닌 그림은 캡션에서 뺐다** — 규질편모조(Plate 9 의 1·2, 17 의 11·12,
  19 의 16), 코콜리스(9 의 10~12), 해면 골편(17 의 8). Plate 1~8·10~14 는 통째로 규조
  밖이라 `SOURCE` 에 없다
- **Plate 16 의 11 은 뺐다** — `Diatom group showing diverse outlines`, 여러 개체를
  한 시야에 담은 것이라 낱개 그림이 아니다(퇴적물 시야와 같은 갈래)
- **Plate 19 의 15 는 넣었다** — 캡션이 `Incertae sedis. Macrora stella (Azpeitia)` 로
  적었지만 *Macrora* 는 규조 속으로 다뤄진다. 이름은 `Macrora stella`
- **Plate 18 의 2 는 둘로 갈랐다** — 캡션이 `Figures 1, 2 Actinocyclus ingens` 와
  `Figure 2 Actinoptychus senarius. Lower specimen.` 을 따로 적었다. 한 타일 위가
  *A. ingens*, 아래가 *Actinoptychus senarius* 라 `2a`·`2b` 손 상자
- **`Diatom sp. A`~`G` 는 `Gen. et sp. indet. A`~`G`** — 그대로면 속 칸에 `Diatom`
  이라는 속이 생긴다(*Diatoma* 와도 헷갈린다). 파서가 아는 꼴(2002 Olschesky 의
  `Gen. et sp. indet. A` 선례)로 적어 속 칸이 빈다. 원문 표기는 이 devlog 에만 남는다
- **꼬리 설명은 뗐다** — `Aulacodiscus sp., fragment` · `Brightwellia sp., fragment` ·
  `Sceptroneis sp., fragment` · `Hemiaulus spp., asymmetric` 은 쉼표 꼬리가 붙으면
  `unreadable` 로 떨어진다. 속 수준(`genus_only`)으로 둔다
- **OCR 깨짐** — `TriceratiurrP. sp.`(렌더해 보니 `Triceratium? sp.`),
  `Stictodiscusl sp.`(렌더해 보니 `Stictodiscus? sp.`), `Actinocyclus ing ens`,
  `Corbisemdl`(규질편모조라 안 쓴다)
- **`?` 는 원문 자리대로** — 속 뒤의 `?`(`Triceratium? sp.`) 는 파서가 속 칸에서 뗀다

## 의심 남은 것

- 학명이 붙은 것은 14종뿐이고 나머지는 `sp.`·`indet.` 이라 도감 쓰임은 작다

## 남은 것

- 판·반입은 모으는 쪽이 묶는다
- AlgaeBase 2종
