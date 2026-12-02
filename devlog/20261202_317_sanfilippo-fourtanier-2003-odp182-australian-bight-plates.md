# 317 Sanfilippo & Fourtanier 2003 그레이트 오스트레일리안 바이트 도판 — P38 ODP 182 ch.2

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small4` 에서 옮겼다)

P38 C 묶음의 **ODP 182 ch.2**(Sanfilippo & Fourtanier 2003, 남오스트레일리아 앞바다
ODP Site 1128 의 올리고세 방산충·규조·에브리디안). 도판 넷 중 **P1·P2 는 방산충이라 뺐고
규조 P3·P4 만** 넣는다. Site 1128 은 남위 34° 쯤이라 남극해가 아니다 — 권역 `global`.

| | 수 |
|---|---|
| 도판 | Plate P3·P4 (p.23·24 · 캡션이 도판 위에 같이 있다) |
| 캡션의 그림 · 크롭 | 21 · 21 · 이름 없는 크롭 0 |
| 도감 항목 | **18** · 자리 21 (`atlas/2003-sanfilippo-australianbight.json`) |
| 손 상자 | **21** (전부) |
| 크롭 표시 | `2003san` (겹치는 것 없음) |
| AlgaeBase 판정 없음 | 1종 → `Diadiction/names/algaebase/sanfilippo2003_todo_20261202.md` |

## 짜임

디지털 권이라 캡션은 텍스트 레이어로 읽었다. **사진 타일이 회색 바탕째 틈 없이 맞붙어**
자동 검출이 도판 전체를 상자 하나로 잡는다. 타일 경계를 재서 21개를 전부 손 상자로 잘랐고,
기본 여백(`pad` 40)이면 이웃 타일이 들어와 `pad` 를 2 로 줄였다. 연락 시트 둘을 다 봤다.

## 정한 것

- **방산충 도판 P1·P2 는 뺐다** — 규조가 아니다. 에브리디안은 도판에 없다
- **`Gen. & sp. indet.`** 은 `&` 를 파서가 안 읽어 속 칸에 `Gen.` 이 남는다 — `Gen. et sp.
  indet.` 로 적었다(P3 fig4)
- **`Thalassiothrix sp. ?`** 는 원문대로 뗀 `?` 를 남겼다. `sp.` 라 등급은 어차피 `genus_only` 다
- *Macrora stella* · *Pterotheca aculeifera* 는 1978 Bukry(308) 처럼 규조로 넣었다
- *Cestodiscus* aff. *intersectus* 는 파서가 `unreadable` 로 읽는다(`aff.` · 원래 규칙)

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 2003_sanfilippo_fourtanier_odp182_australian_bight` ·
  `render_atlas_pages.py --only 2003-sanfilippo-australianbight` 는 모을 때 돌린다
- doi 를 못 찾았다(장 첫 쪽에도 `chapters.tsv` 에도 없다) — 제목에서 뺐다
