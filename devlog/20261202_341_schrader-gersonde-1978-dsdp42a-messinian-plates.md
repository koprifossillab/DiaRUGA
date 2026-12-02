# 341 Schrader & Gersonde 1978 메시니안 지중해 도판 — P38 DSDP 42A ch.34

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small5` 에서 옮겼다)

P38 C 묶음의 **DSDP 42A ch.34**(Schrader & Gersonde 1978, 메시니안 말 지중해 기수~담수 환경의
규조 증거 · Site 124·374). *Cyclotella*·*Melosira*·*Mastogloia* 같은 기수·담수 규조. 권역은 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1~3 (캡션 p.10·12·14 · 도판 p.11·13·15) |
| 캡션의 그림 · 크롭 | 84 · **83** · 이름 없는 크롭 0 |
| 도감 항목 | **21** · 자리 84 (`atlas/1978-schrader-messinian.json`) |
| 손 상자 | **1** (Plate 2 의 4) |
| 크롭 표시 | `1978sge` (`CROP_TAG` — `1978sch` 는 1978 Schrader 흑해가 쓴다) |
| AlgaeBase 판정 없음 | 0종 |

## 짜임

스캔, 캡션이 짝수 쪽 · 도판이 홀수 쪽. 광학 사진이 촘촘해 상자 순서가 번호와 많이 달라
쪽마다 짚어 맞췄다. Plate 2 의 4 는 옅은 회색 바탕이라 조각으로 갈려 손 상자다. 연락 시트
3장을 전부 봤다.

## 정한 것

- **Plate 2 의 24 는 안 잘랐다** — *Asterionella japonica* 로 꽉 찬 배설 알갱이(fecal pellet)라 개체가 아니다
- `Cycylotella` 는 같은 쪽의 `Cyclotella` 로 맞췄다(283 선례)
- `Mastogloia (?) sp.` 는 `?` 를 원문 자리(속 뒤)에 붙여 `Mastogloia? sp.` 로 적었다
- 크롭 표시를 `1978sge` 로 비켰다
- 저자명·시료·배율은 뗐다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1978_schrader_gersonde_dsdp42a_messinian` ·
  `render_atlas_pages.py --only 1978-schrader-messinian` 는 모을 때 돌린다
