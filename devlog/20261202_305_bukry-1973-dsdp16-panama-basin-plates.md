# 305 Bukry & Foster 1973 파나마 분지 도판 — P38 DSDP 16 ch.29

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp16-odp172` 에서 옮겼다)

P38 C 묶음의 **DSDP 16 ch.29**(Bukry & Foster 1973, 동태평양 파나마 분지 DSDP Site 157·158
중기 마이오세~상부 플라이스토세 규질편모조·규조 층서). 열대 동태평양 원양 규조 — *Asterolampra*·
*Asteromphalus* 의 여러 꼴, *Coscinodiscus*·*Stictodiscus*·*Triceratium* 이 많다. 권역은
`global` 이다(그 밖의 바다).

| | 수 |
|---|---|
| 도판 | 규조 Plate 8~17 (캡션 p.38~56 짝수 · 도판 p.39~57 홀수). Plate 1~7 은 규질편모조라 뺐다 |
| 캡션의 그림 · 크롭 | 96 · **97** (Plate 13 의 5 를 둘로 갈랐다) · 이름 없는 크롭 0 |
| 도감 항목 | **63** · 자리 97 (`atlas/1973-bukry-panama.json`) |
| 손 상자 | **2** (Plate 13 의 5a·5b) |
| 크롭 표시 | `1973buk` (겹치는 논문 없음 — 1973 은 `1973koi`·`1973sch` 뿐) |
| AlgaeBase 판정 없음 | 2종 → `Diadiction/names/algaebase/bukry1973_todo_20261202.md` |

## 짜임

274(Schrader 1976)와 같은 스캔 권 꼴이다 — 캡션이 짝수 쪽에 따로 있고 도판은 다음 홀수
쪽 한 장에 그림만 있다. 텍스트 레이어 OCR 이 대체로 읽히지만 `Gramma tophora`·`s. /.`·
`3O(CC)` 같은 깨짐이 있어 캡션 쪽 둘(p.48·50)을 렌더해 철자를 대조했다.

기본 문턱(170 · `grow` 9)으로 그림 하나가 상자 하나가 됐다. 도판 쪽마다 맨 위 두 상자는
쪽 머리말(`SILICOFLAGELLATE AND DIATOM STRATIGRAPHY`)이라 `None` 이다. 큰 원반 둘레에
이웃 그림의 귀퉁이가 드는 크롭이 몇 있다(Plate 8 의 5 · Plate 16 의 10~12) — 앞선 스캔
편들과 같은 정도라 그대로 뒀다. 크롭은 연락 시트 10장을 전부 봤다 — 크롭마다 인쇄된
번호가 파일 번호와 맞는다.

## 정한 것

- **규질편모조 도판(Plate 1~7)은 뺐다** — 제목에 들어 있어도 규조가 아니다
- **Plate 13 의 5 는 둘로 갈랐다** — 한 사진에 두 개체가 있고 원문이 "*C. lineatus* [at left]
  · *C. excentricus* [at right]" 로 갈라 적었다. 흰 틈이 없어 가운데 세로선에서 손으로
  갈랐다(5a·5b). 한 그림 번호에 두 이름이 붙는 자리라 꼬리로 둘을 가른다
- **꺾쇠 꼴 설명은 괄호로 남겼다** — `Asterolampra sp. [6-section]` → `Asterolampra sp.
  (6-section)`. 6·7·8 칸 꼴이 서로 다른 것이라 떼면 한 항목으로 합쳐진다(`genus_only`).
  `Asteromphalus sp., ?transitional to Asterolampra` 도 같은 꼴로 `(…)` 에 넣었다
- **`? Triceratium thumii`**(Plate 16 의 12)는 원문이 속명 앞에 `?` 를 달아 `?Triceratium
  thumii` 로 적었다(280 규칙 · `unreadable`)
- **저자명과 개념 표시를 뗐다** — `Coscinodiscus gigas diorma (Schmidt) s. s.` →
  `Coscinodiscus gigas diorma` · `Thalassionema nitzschioides (Grunow) s. l.` →
  `Thalassionema nitzschioides`. 철자는 인쇄대로다(`diorma` · `vetutissimus`)
- `Gramma tophora sp.` 는 OCR 이 가른 것이라 `Grammatophora sp.` 로 붙였다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1973_bukry_foster_dsdp16_panama_basin` ·
  `render_atlas_pages.py --only 1973-bukry-panama` 는 모을 때 돌린다
- AlgaeBase 2종(`Coscinodiscus gigas diorma` · `Stictodiscus trigonus`)
