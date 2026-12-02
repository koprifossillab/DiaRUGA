# 318 Stabell & Koç 1996 아이슬란드 고원 도판 — P38 ODP 151 ch.29

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small4` 에서 옮겼다)

P38 C 묶음의 **ODP 151 ch.29**(Stabell & Koç 1996, 아이슬란드 고원 ODP Site 907 의 최근~중기
마이오세 규조 생산성). 도판 넷이 **전부 *Chaetoceros* 휴면포자**를 저자들이 표면 꼴로 가른
비공식 무리(A1·A2·B·C·D·E·F)로 보인 것이다 — Plate 1 은 광학, 2~4 는 SEM. 북대서양이라
권역 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1~4 (p.7~10 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 22 · 22 · 이름 없는 크롭 0 |
| 도감 항목 | **9** · 자리 22 (`atlas/1996-stabell-iceland.json`) |
| 손 상자 | 0 |
| 크롭 표시 | `1996sta` (겹치는 것 없음 — 1996 은 `1996lee`·`1996sch` 뿐) |
| AlgaeBase 판정 없음 | 0종 (학명이 하나도 없다) — 목록 파일을 안 만들었다 |

## 짜임

스캔 권이지만 판 사이에 흰 틈이 있어 기본값으로 판마다 상자가 하나씩 잡힌다. 크롭 번호는
판에 찍힌 번호와 모두 맞는다(연락 시트 넷을 다 봤다). Plate 2 는 판이 번호 순으로 안 놓여
(오른쪽 큰 판이 5) 짚기에서 4·5 를 바꿔 짚었다.

## 정한 것

- **이름은 `Chaetoceros sp. (resting spore Group A1)` 꼴로** 적었다. 저자들이 종을 정하지
  않았으니 학명이 없고, 무리를 괄호로 달면 무리마다 항목이 하나씩 생긴다(1973 Bukry 의
  `(6-section)` 선례). 등급은 전부 `genus_only` 다
- Group C 의 "*Chaetoceros*/*Pterotheca*-type", Group D 의 "*C. cinctus* type" 은 괄호 안에
  함께 남겼다 — `C. cf. cinctus` 로 옮기면 저자가 안 한 동정이 된다
- Plate 3 의 **"Group A2 or E"·"Group F or E"** 는 저자의 망설임 그대로 따로 항목을 뒀다.
  A2·E·F 항목에 섞지 않았다
- Plate 1 의 1 은 휴면포자 여럿이 흩어진 시야 한 장이다 — 그대로 한 크롭

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1996_stabell_koc_odp151_iceland_plateau` ·
  `render_atlas_pages.py --only 1996-stabell-iceland` 는 모을 때 돌린다
