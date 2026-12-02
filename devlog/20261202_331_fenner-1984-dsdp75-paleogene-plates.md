# 331 Fenner 1984 고제3기 부유 규조 도판 — P38 DSDP 75 ch.49

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small6` 에서 옮겼다)

P38 C 묶음의 **DSDP 75 ch.49**(Fenner 1984, 남대서양·적도 태평양·인도양 DSDP 시추공의 에오세
중기~올리고세 부유 규조 층서). 도판 둘에 *Cestodiscus* 와 *Actinocyclus ehrenbergii* var.
*tenella* 의 모식 표본(대영박물관 슬라이드)과 DSDP 시료를 나란히 실었다. 권역은 `global`
이다(그 밖의 바다). 이미 있는 Fenner 의 도감 넷(1976 DSDP 35 · 1977 DSDP 39 · 1991 ODP 114 둘 ·
1995 ODP 144)과는 다른 장이다.

| | 수 |
|---|---|
| 도판 | Plate 1~2 (p.26·27 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 16 · **16** · 이름 없는 크롭 0 |
| 도감 항목 | **11** · 자리 16 (`atlas/1984-fenner-paleogene.json`) |
| 손 상자 | **0** |
| 크롭 표시 | `1984fen` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 2종 → `Diadiction/names/algaebase/fenner1984_todo_20261202.md` |

## 짜임

디지털 낱장. 캡션이 도판 바로 아래에 붙어 있어 아래 여백(`margin` 23.2%)을 캡션 첫 줄 위에서
끊었다 — 더 걷으면 아래 줄 그림이 잘리고, 덜 걷으면 캡션 줄이 상자로 잡힌다. 연락 시트 2장을
봤다.

## 정한 것

- `Trochosira? sp.`(Plate 1 의 5)은 원문 자리 그대로 — OCR 은 `Trochosiral` 로 깨져 있어
  렌더해 읽었다. 파서는 속 칸 `Trochosira` · `genus_only` 로 읽는다
- `Genus et species indet. 1`·`2` 는 원문 꼬리표를 남겼다
- 저자명·시료·슬라이드 번호·`paratype` 표시는 뗐다

파서는 안 고쳤다.

## 남은 것

- **Plate 2 의 5(반달꼴 조각) 크롭에 그림 4(*Paralia*)가 들어온다** — 4 가 5 의 상자 안에
  놓여 있어 사각형으로는 못 가른다
- Plate 1 의 2 는 번호 하나 아래 두 각이 겹쳐 있다 — 한 크롭으로 뒀다
- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1984_fenner_dsdp75_paleogene_planktonic` ·
  `render_atlas_pages.py --only 1984-fenner-paleogene` 는 모을 때 돌린다
