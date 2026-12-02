# 326 Scherer & Koç 1996 노르웨이-그린란드해 도판 — P38 ODP 151 ch.5

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small1` 에서 옮겼다)

P38 C 묶음의 **ODP 151 ch.5**(Scherer & Koç 1996, 북부 노르웨이-그린란드해 후기 팔레오진
규조 생층서와 고환경 · 프램 해협 Hole 908A 와 북동 그린란드 대륙주변부 Hole 913B). 이미 있는
도감 중 같은 장은 없다 — 1976 Schrader & Fenner(DSDP 38) · 1978 Dzinoridze 외(DSDP 38)는
같은 바다의 다른 시추다. 권역은 `global` 이다(그 밖의 바다).

| | 수 |
|---|---|
| 도판 | Plate 1~8 (p.18~25 · 캡션이 도판 아래 같은 쪽에 있다) |
| 캡션의 그림 · 크롭 | 183 · **183** · 이름 없는 크롭 0 |
| 도감 항목 | **103** · 자리 183 (`atlas/1996-scherer-greenland.json`) |
| 손 상자 | **54** (Plate 2 는 28개 전부 · Plate 3 의 7 · 4 의 5 · 5 의 4 · 6 의 2 · 7 의 4 · 8 의 4) |
| 크롭 표시 | `1996sch` (겹치는 논문 없음 — 1996 은 `1996lee` 뿐) |
| AlgaeBase 판정 없음 | 18종 → `Diadiction/names/algaebase/schererkoc1996_todo_20261202.md` |

## 짜임

디지털 권이라 캡션은 텍스트 레이어로 읽었다. 쪽 머리말과 아래 캡션은 쪽마다 `Plate` 낱말의
높이를 텍스트 레이어에서 읽어 여백(`margin`)으로 걷었다. **사진이 촘촘히 맞붙어 놓여**
자동 상자가 이웃과 자주 엉긴다 — 크롭 여유(`pad`)를 15 로 줄였고, 엉긴 상자는 걷고 사람이
잰 상자로 바꿨다. Plate 2(봉 꼴 무리)는 쓸 만한 상자가 하나도 없어 전부 손 상자다.

번호는 대개 그림의 왼쪽 아래에 붙는다(Plate 2 위 줄만 왼쪽 위). 크롭은 연락 시트 8장을
전부 봤고, 번호마다 시트에 보이는 인쇄 번호와 맞췄다.

## 정한 것

- **캡션 OCR 이 `?` 를 `l`·`!`·`T`·`i` 로 깨뜨렸다**(`"Detonial"` · `"RhizosoleniaT` ·
  `Riedelia! clav-igeri` · `Craspedodiscusi` · `symmetricusl`). 렌더해 읽어 원문대로
  `?` 를 그 자리에 뒀다 — `Detonia? sp. A` · `Rhizosolenia? sp. A` · `Riedelia? claviger?` ·
  `Asteromphalus? aff. symmetricus?` 등
- **원문의 따옴표는 뗐다**(`"Detonia?" sp. A` · `"Synedra?" sp. 1` · `"Fragilaria" sp. A` ·
  `"Skeletonema" utriculosa` · `"Rhizosolenia?" pokrovskayae`). 속 배정을 미심쩍게 본다는
  표시인데 파서가 따옴표째 속으로 읽는다. `?` 가 함께 찍힌 것은 `?` 가 그 뜻을 대신한다.
  따옴표만 있는 셋(`Fragilaria` 둘 · `Skeletonema`)은 그 뜻이 이름에서 사라진다
- **`affn.` 은 `aff.` 로** 적었다 — 뜻이 같고 다른 도감이 `aff.` 로 적는다
- **꼴·자리 주석은 뗐다**(`note twist in the valve` · `(apex)` · `(pyritized)` ·
  `(tetralogical form)` · `two levels of focus` · `small, reworked specimen`).
  **`pupa/grunowii transitional form`** 은 `Sceptroneis pupa/grunowii` 로 줄였다 — 파서가
  `unreadable` 로 읽어 종으로 세지 않는다(`Thalassiosira dubiosa/mediaconvexa` 도 같다)
- **`group`** 은 원문대로 남겼다(`Hemiaulus horridus group` · `Actinocyclus ehrenbergii group`)
  — 1976 Schrader 등 앞 도감의 `… group` 과 같다. 파서가 `genus_only` 로 읽는다
- **Plate 6 의 2 `Eurosia`** 는 같은 쪽 1 의 `Eurossia` 로 맞췄다(같은 논문 안의 오식)
- **Plate 4 의 1~5 는 `Thalassiosira nansenii n. sp.`** — 원문이 `n. sp.` 를 적었다. 새
  종·변종인데 캡션에 꼬리가 없는 *Sceptroneis fennerae* · *S. humuncia* var. *rondipoda* ·
  *Rhizosolenia oligocaenica* var. *styliforma* 는 원문대로 꼬리 없이 뒀다
- **Plate 5 의 3 은 두 판이 겹친 한 사진**이라 번호가 하나다 — 한 크롭으로 뒀다
- **Plate 3 의 3a·3b·3c**(세 판을 초점을 옮겨 찍은 것) · **Plate 2 의 12a·12b** ·
  **Plate 8 의 15a·15b** 는 원문의 꼬리대로 갈랐다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1996_scherer_koc_odp151_norwegian_greenland` ·
  `render_atlas_pages.py --only 1996-scherer-greenland` 는 모을 때 돌린다
- **사각형이라 이웃이 드는 크롭** — Plate 3 의 19~27(휜 *Rhizosolenia* 들이 서로 걸쳐
  놓였다. 23·26·27 이 가장 심하다) · Plate 7 의 1(불규칙한 판의 사각형에 4 의 윗부분이
  든다) · Plate 4 의 14(옆의 16 이 든다)
- AlgaeBase 18종(새 종·변종 넷 포함)
