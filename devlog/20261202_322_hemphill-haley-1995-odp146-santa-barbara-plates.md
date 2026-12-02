# 322 Hemphill-Haley & Fourtanier 1995 산타바버라 분지 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small3` 에서 옮겼다)

P38 C 묶음의 **ODP 146 Pt.2 ch.17**(Hemphill-Haley & Fourtanier 1995, 북동태평양 산타바버라
분지 ODP Site 893 의 지난 11만 4천 년 규조 기록 · doi:10.2973/odp.proc.sr.146-2.280.1995).
권역은 `global` 이다(그 밖의 바다). 이미 있는 도감과 겹치는 장이 아니다.

| | 수 |
|---|---|
| 도판 | Plate 1~5 (pdf p.13~17 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 67 · **67** · 이름 없는 크롭 0 |
| 도감 항목 | **35** · 자리 67 (`atlas/1995-hemphill-santabarbara.json`) |
| 손 상자 | **1** (Plate 5 의 15) |
| 크롭 표시 | `1995hem` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 1종 → `Diadiction/names/algaebase/hemphill1995_todo_20261202.md` |

## 짜임

디지털 권이라 캡션은 텍스트 레이어로 읽었다. 문턱 `thr` 235 · `grow` 5 로 판째 잡히는데,
여백을 줘도 **캡션 글줄이 상자로 잡혀** 그림 뒤에 오는 상자를 `None` 으로 걷었다. Plate 5 의
15 는 캡션 첫 줄과 한 상자로 붙어 손 상자로 바꿨다(아래 끝을 캡션 바로 위에서 끊었다).
연락 시트 5장을 전부 봤고 번호가 다 맞다.

## 정한 것

- **텍스트 레이어의 OCR 오식 둘은 고쳐 적었다** — `Cydotella` → *Cyclotella* ·
  `costatiim` → *costatum*
- **Plate 4 의 "robust forms of T. nitzschioides ("Thalassionema cf. hirosakiensis")"** 는
  머리 이름(*Thalassionema nitzschioides*)으로 뒀다 — 따옴표 속 이름은 원문이 이름으로 세운
  것이 아니다
- **Plate 5 의 휴면포자는 원문이 적은 종 이름에 `(resting spore)` 를 붙였다**. 5·7 의 `?` 는
  원문대로 이름 끝에 붙어 있다(`unreadable` 로 읽힌다)
- 1 의 *Thalassiosira simonsenii* var. *minor* 는 이 논문이 세운 변종이라 `n. var.` 를 달고
  적었다(파서가 떼어 읽는다)

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1995_hemphill_haley_fourtanier_odp146_santa_barbara` ·
  `render_atlas_pages.py --only 1995-hemphill-santabarbara` 는 모을 때 돌린다
- AlgaeBase 1종(새 변종)
