# 335 Lange & Berger 1993 온통자바 도판 — P38 ODP 130 ch.30

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small5` 에서 옮겼다)

P38 C 묶음의 **ODP 130 ch.30**(Lange & Berger 1993, 서적도 태평양 온통자바 고원 Hole 806B
제4기 규조 생산·보존). 열대 원양 규조 — *Azpeitia*·*Roperia*·*Hemidiscus*. 권역은 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1~3 (p.13~15 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 23 · **23** · 이름 없는 크롭 0 |
| 도감 항목 | **14** · 자리 23 (`atlas/1993-lange-ontongjava.json`) |
| 손 상자 | 0 |
| 크롭 표시 | `1993lan` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 1종 → `Diadiction/names/algaebase/lange1993_todo_20261202.md` |

## 짜임

디지털 낱장. Plate 1·2 는 광학, Plate 3 은 SEM. 사진 사이 틈이 좁아 상자가 그림과 하나씩
맞지만 크롭 가장자리에 이웃 사진의 흰 테가 조금 든다. Plate 2 는 상자 순서가 번호와 달라
(`6` 이 맨 뒤) 짚어 맞췄다. 연락 시트 3장을 전부 봤다.

## 정한 것

- `Thalassiosira oestrupii var. oestrupii` 는 원문대로 자동명을 남겼다 — 같은 판의
  `var. venrickae` 와 갈라 적은 것이라 지우면 그 구분이 사라진다
- 저자명·시료·꼴 설명은 뗐다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1993_lange_berger_odp130_ontong_java` ·
  `render_atlas_pages.py --only 1993-lange-ontongjava` 는 모을 때 돌린다
