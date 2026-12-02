# 314 Baldauf 1987 북대서양 도판 — P38 DSDP 94 ch.15

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small2` 에서 옮겼다)

P38 C 묶음의 **DSDP 94 ch.15**(Baldauf 1987, 북대서양 중·고위도 DSDP Leg 94 하부 마이오세~
제4기 규조 생층서). 온대 북대서양 원양 규조 — *Coscinodiscus*·*Thalassiosira*·*Nitzschia*·
*Rhizosolenia* 가 많다. 권역은 `global` 이다(그 밖의 바다).

| | 수 |
|---|---|
| 도판 | Plate 1~6 (p.29~34 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 76 · **74** (규질편모조 둘을 뺐다) · 이름 없는 크롭 0 |
| 도감 항목 | **53** · 자리 74 (`atlas/1987-baldauf-northatlantic.json`) |
| 손 상자 | **8** (Plate 1 의 3·6 · Plate 2 의 1·5·8·12 · Plate 5 의 17·19) |
| 크롭 표시 | `1987bal` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 5종 → `Diadiction/names/algaebase/baldauf1987_todo_20261202.md` |

## 짜임

270 과 같은 꼴이다 — 스캔 낱장, 캡션이 도판 아래 같은 쪽에 두 줄 남짓 붙는다. 아래 20% 를
걷어도(`margin` 0.03,0.06,0.03,0.2) 캡션 첫 줄이 상자로 남아 쪽마다 끝 상자는 `None` 이다.
텍스트 레이어가 대체로 읽혀 캡션은 그것으로 옮겼다.

맞닿은 그림이 한 상자로 잡힌 자리(Plate 1 의 3·6, Plate 2 의 왼쪽 세로 줄 넷)와 가는
*Nitzschia* 가 조각으로 갈라진 자리(Plate 5 의 17·19)는 손 상자다. Plate 6 은 휜
*Rhizosolenia* 들이 엇갈려 놓여 사각형에 이웃이 비친다 — 피할 수 없어 그대로 뒀다. 연락
시트 6장을 전부 봤다 — 크롭마다 인쇄된 번호가 파일 번호와 맞는다.

## 정한 것

- **규질편모조 *Mesocena quadrangula*(Plate 3 의 1 · Plate 6 의 11)는 뺐다**
- **그림 번호에 붙은 `?`**(Plate 5 의 `10?` *N. fossilis* · `13?` *D. seminae* group)는 그
  개체의 동정이 의심스럽다는 뜻이라 이름 끝에 붙였다. `Nitzschia fossilis?` 는 `unreadable`
  로 읽히는데, **`Denticulopsis seminae group?` 은 학명 *D. seminae* 의 `species` 로 읽힌다**
  — `group?` 뒤의 `?` 를 파서가 의문으로 안 본다. 운영에 있는 2002 Iwai 의 `Thalassiosira
  oliverana group?` 도 같다. 파서를 고치면 Iwai JSON 이 바뀌어 안 건드렸다
- `Trinacria sp. cf. T. excavata` → `Trinacria cf. excavata`
- `Nitzschia sp. 2 of Baldauf (1985a)` → `Nitzschia sp. 2` (이 논문 안의 번호와 같다)
- `Macrorastella` 는 OCR 이 붙인 것이라 `Macrora stella` 로 뗐다
- 저자명·시료·크기는 뗐다. 철자는 인쇄대로다(`Rizosolenia styliformis` · `Diogramma`)

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1987_baldauf_dsdp94_north_atlantic` ·
  `render_atlas_pages.py --only 1987-baldauf-northatlantic` 는 모을 때 돌린다
- AlgaeBase 5종
