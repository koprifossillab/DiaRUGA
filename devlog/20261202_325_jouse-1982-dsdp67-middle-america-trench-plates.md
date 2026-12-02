# 325 Jousé 외 1982 중미 해구 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small3` 에서 옮겼다)

P38 C 묶음의 **DSDP 67 ch.14**(Jousé, Kazarina & Mukhina 1982, 과테말라 앞바다 중미 해구
DSDP Site 494~499 의 플라이오세·플라이스토세 규조 분포 · doi:10.2973/dsdp.proc.67.114.1982).
권역은 `global`. 이미 있는 도감과 겹치는 장이 아니다.

| | 수 |
|---|---|
| 도판 | Plate 1~5 (pdf p.13~17 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 71 (규질편모조 2 를 뺀 수) · **71** · 이름 없는 크롭 0 |
| 도감 항목 | **53** · 자리 71 (`atlas/1982-jouse-guatemala.json`) |
| 손 상자 | **7** (Plate 4 의 4·6·9·10·11·15·17) |
| 크롭 표시 | `1982jou` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 7종 → `Diadiction/names/algaebase/jouse1982_todo_20261202.md` |

## 짜임

스캔 권이라 캡션은 렌더해 눈으로 대조했다. 문턱 `thr` 215 · `grow` 3, 아래 여백 0.19 로
캡션을 걷었다. Plate 4 는 판이 맞붙어 4·6 이 한 상자, 9·10·11·15·17 이 한 상자로 잡혀
손 상자 일곱으로 갈랐다. 연락 시트 5장을 전부 봤고 번호가 다 맞다. 판 사이가 좁아 이웃의
가장자리가 크롭 귀퉁이에 드는 것은 그대로 뒀다.

## 정한 것

- **Plate 3 의 15(*Mesocena elliptica*)·16(*Dictyocha fibula*)은 규질편모조라 뺐다**
- **Plate 3 의 3 은 자르지 않았다** — 도판에는 번호 3 이 찍힌 원반이 있는데 캡션이 `2.` 다음
  `4-5.` 로 건너뛴다. 이름을 지어 붙이지 않았다
- **Plate 1 의 14·15** 는 원문이 `Thalassiosira domifacta (Coscinodiscus domifactus Hendey)` —
  괄호 속 기재명은 뗐다
- OCR 이 깬 것을 고쳐 적었다 — `elliptka` → *elliptica* · `smithu` → *smithii* ·
  붙어 버린 `Coscinodiscusperforatus` · `Nitzschiaprolongata` 는 띄었다
- `Actinocyclus aff. curvatulus` 는 원문대로(`unreadable`)

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1982_jouse_dsdp67_middle_america_trench` ·
  `render_atlas_pages.py --only 1982-jouse-guatemala` 는 모을 때 돌린다
- Plate 3 의 3 — 원문 본문(산출표)에서 이름을 찾을 수 있으면 더한다
- AlgaeBase 7종
