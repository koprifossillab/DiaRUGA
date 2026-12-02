# 315 Ciesielski 1986 채텀 라이즈 도판 — P38 DSDP 90 ch.15

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small2` 에서 옮겼다)

P38 C 묶음의 **DSDP 90 ch.15**(Ciesielski 1986, 남서태평양 채텀 라이즈 DSDP Site 594 중기
마이오세~제4기 규조 생층서). *Denticulopsis*·*Nitzschia*·*Cosmiodiscus*·*Coscinodiscus* 가
많고, 남극해 신제3기 규조대(NSD)로 층서를 세운 편이다.

| | 수 |
|---|---|
| 도판 | Plate 1~6 (p.18~23 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 91 · **91** · 이름 없는 크롭 0 |
| 도감 항목 | **39** · 자리 91 (`atlas/1986-ciesielski-chatham.json`) |
| 손 상자 | **9** (Plate 1 의 1·8 · Plate 3 의 21 · Plate 4 의 1~4 · Plate 5 의 1·5) |
| 크롭 표시 | `1986cie` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 4종 → `Diadiction/names/algaebase/ciesielski1986_todo_20261202.md` |

## 짜임

스캔 낱장, 캡션이 도판 아래 같은 쪽이다(`margin` 아래 16%). 사진이 어두운 바탕이라 기본
문턱으로 그림이 잘 떨어지는데, 세로로 맞닿은 둘(Plate 1 의 1·8, Plate 5 의 1·5)과 서로
겹쳐 놓인 원반 넷(Plate 4 의 1~4)은 한 상자가 되어 손으로 갈랐다 — Plate 4 의 넷은
겹친 원이라 크롭에 이웃이 비친다. Plate 3 의 22(휜 *Rhizosolenia barboi*)는 상자가 21 을
감싸 21 의 크롭이 22 에도 든다. 연락 시트 6장을 전부 봤다.

## 정한 것

- **권역은 `antarctic` 이다** — C 묶음이지만 Site 594 가 남위 45°31′ 이라 지침의 "남위 약
  45° 남쪽" 에 들고, 남극해 규조대(NSD)를 쓰며 군집이 남극·아남극 성격이다. 1976 Hajós
  태즈먼해(남극)와 같이 뒀다. 경계에 있는 자리라 화요일에 물을 것에 올린다
- **꼴 표시 `(flat form)`**(Plate 1 의 10 *Actinocyclus ingens*)는 1980 Barron 처럼 이름에
  안 넣었다
- OCR 이 깨진 `Acünocyclus`·`van schraderi`·`GreviUe` 는 렌더해 읽은 대로
  (`Actinocyclus`·`var. schraderi`) 적었다
- 저자명·배율·시료는 뗐다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1986_ciesielski_dsdp90_chatham_rise` ·
  `render_atlas_pages.py --only 1986-ciesielski-chatham` 는 모을 때 돌린다
- AlgaeBase 4종
