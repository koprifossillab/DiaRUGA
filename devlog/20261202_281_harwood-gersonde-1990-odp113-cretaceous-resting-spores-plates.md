# 281 Harwood & Gersonde 1990 웨델해 백악기 규조 휴면포자 도판 — P38 3단계

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp113` 에서 옮겼다)

P38 A 묶음의 **113 ch.26**(Harwood & Gersonde 1990, 웨델해 ODP Leg 113 Site 693 백악기
전기 규조 2부: 휴면포자 · 황금조 낭포 · 내골격 와편모조 · 규조의 기원). 바로 앞 편(ch.25 ·
280)의 짝이다. 휴면포자 형태속(*Calyptosporium* 등)의 원기재 도판이다.

| | 수 |
|---|---|
| 도판 | Plate 1~11 (pdf p.13~23) 중 **규조가 든 10장** — Plate 10 은 뺐다 |
| 캡션의 그림 · 크롭 | 규조 105 · 105 · 이름 없는 크롭 0 |
| 도감 항목 | **22** · 자리 105 (`atlas/1990-harwood-cretaceous.json`) |
| 손 상자 | 5 (2쪽) |
| AlgaeBase 판정 없음 | 19종 → `Diadiction/names/algaebase/harwood1990cret_todo_20261202.md` |

## 규조가 아닌 그림은 자르지 않는다

이 장은 규조만 다루지 않는다. **Plate 9 의 5·7~15 와 Plate 10 의 1~18 은 황금조 낭포
(*Archaeomonas* sp. A~J)**, **Plate 10 의 19·20 은 내골격 와편모조(*Carduifolia toxon*)**
다. 규조 도감이라 `CAPTIONS` 에 안 적고 상자를 `None` 으로 버렸다 — Plate 10 은 쪽 전체가
규조가 아니라 `ASSIGN` 도 없다(`SOURCE` 에는 쪽이 남아 도판 쪽 그림은 렌더된다).

- **버린 것:** 규조 아닌 것도 "논문의 그림" 으로 싣기. 도감 화면은 속으로 규조를 찾는
  자리라 *Archaeomonas* 가 규조 속처럼 뜬다

## 설정

ch.25 와 같은 권 · 같은 방식(`PARAMS` 를 프로브 전에). 크롭 표시는 기본 `1990har` —
겹치는 것이 없다(270 Harwood 는 1992). 손 상자는 닿은 원반 두 쌍(Plate 11 의 1·2 · 7·8)과
SEM 틀이 조각난 것(Plate 2 fig.3) — 5개.

## 캡션

텍스트 레이어가 깨끗했다. `Crossophialuspaterus` 는 본문에서 `Crossophialus paterus` 로
확인했다. 원문이 `n. sp.` 로 적어 꼬리를 그대로 뒀다(`ACT_TAIL` 이 읽는다).
`Pseudopyxilla spp.` · `Calyptosporium spp.`(Plate 9 fig.4 "probably belonging to
*C. carinatum* or *C. pustulatum*") · `Hyalotrochus sp.` 는 속 수준이다.

## 출처 표기

P38 목록(`chapters.tsv`)에 이 장의 doi 가 비어 있다. 같은 권 ch.25 가 `.127` 인데 ch.44
(272)가 `.128` 이라 번호를 짐작할 수 없어 **쪽(113:403–425)으로 적었다.**

## 정한 것

- 규조 아닌 그림(황금조 낭포 · 와편모조)은 뺀다
- doi 대신 쪽

## 남은 것

- `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages` (모을 때)
- AlgaeBase 19종
- doi 를 찾으면 `PAPER_META` 제목에 더한다
