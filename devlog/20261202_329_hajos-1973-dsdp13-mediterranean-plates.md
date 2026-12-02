# 329 Hajós 1973 지중해 도판 — P38 DSDP 13 ch.34.5

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small1` 에서 옮겼다)

P38 C 묶음의 **DSDP 13 pt.2 ch.34.5**(Hajós 1973, 지중해 DSDP Leg 13 의 제4기·플라이오세
규조). 같은 장의 도감은 없었다. 권역은 `global` 이다.

| | 수 |
|---|---|
| 도판 | Plate 1~9 (쪽 953~969 홀수 · pdf p.10~26 짝수 · 캡션은 앞 쪽) |
| 캡션의 그림 · 실은 크롭 | 145 · **125** (규조가 아닌 20 은 뺐다) · 이름 없는 크롭 0 |
| 도감 항목 | **83** · 자리 125 (`atlas/1973-hajos-mediterranean.json`) |
| 손 상자 | **0** |
| 크롭 표시 | `1973haj` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 25종 → `Diadiction/names/algaebase/hajos1973_todo_20261202.md` |

## 짜임

스캔 권이다. 캡션이 앞 쪽(홀수)에 따로 있고 도판 쪽에는 머리말과 `PLATE n` 만 있어,
그 높이를 텍스트 레이어에서 읽어 위 여백으로 걷었다. 자동 상자가 그림마다 잡혀 손 상자가
없다 — 남는 상자(가장자리 조각 하나와 규조가 아닌 그림)는 `None` 으로 버렸다. 연락 시트
9장을 전부 봤다.

## 정한 것

- **규조가 아닌 그림 20 을 뺐다** — Plate 1 의 1~13(Archaeomonas · 규질편모조 Mesocena·
  Dictyocha · 에브리디아 Hermesinum), Plate 9 의 7·8(Porifera 해면 골편) · 13
  (Cymatiosphaera, 아크리타크) · 14~17(Phytolitharia 식물규소체). 도판 자체는 둘 다
  규조가 섞여 있어 실었다
- **원문의 오식을 고쳐 적었다** — `Rhososolenia` → `Rhizosolenia` · `fragilaria` →
  `Fragilaria` · `paralellus` → `parallelus` · `oestrupi` → `oestrupii`(1996 Scherer 의
  `Eurosia` 와 같은 처리). `brauni` · `gorjanovichi` · `kutzingii` 는 그 시대 철자라
  그대로 뒀다
- **저자명은 변종 사이에 끼인 것까지 뗐다** — `Stephanodiscus astrea (Ehrenberg) Grunow var.
  minutula (Kutzing) Grunow` → `Stephanodiscus astrea var. minutula`
- **로마 숫자 종 번호는 남겼다** — `Rhizosolenia sp. IV` · `Chaetoceros sp. VI` ·
  `Grammatophora sp. I` · `Cocconeis sp. I` · `Mastogloia sp. II`(뒤의 마침표는 뗐다).
  파서가 `sp.` 를 보고 속 수준으로 둔다
- OCR 이 깨뜨린 것(`Mastogloiasp.il.` · `intemipta` · `flmbriata`)은 렌더해 읽었다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1973_hajos_dsdp13_mediterranean` ·
  `render_atlas_pages.py --only 1973-hajos-mediterranean` 는 모을 때 돌린다
- AlgaeBase 25종
- Plate 2 의 19 · Plate 6 의 5 · Plate 6 의 16·17 은 그림이 겹쳐 놓여 이웃의 일부가 크롭에 든다
