# 324 Fenner & Mikkelsen 1990 서인도양 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small3` 에서 옮겼다)

P38 C 묶음의 **ODP 115 ch.24**(Fenner & Mikkelsen 1990, 서인도양 마스카렌 고원·차고스 해령의
에오세·올리고세 규조 — 분류·층서·고생태 · doi:10.2973/odp.proc.sr.115.207.1990). 권역은
`global`. 이미 있는 도감과 겹치는 장이 아니다.

| | 수 |
|---|---|
| 도판 | Plate 1~5 (pdf p.27~31 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 51 (규조가 아닌 4 를 뺀 수) · **51** · 이름 없는 크롭 0 |
| 도감 항목 | **39** · 자리 51 (`atlas/1990-fenner-westindian.json`) |
| 손 상자 | 0 |
| 크롭 표시 | `1990fen` (겹치는 논문 없음 — 1990 은 이 편뿐) |
| AlgaeBase 판정 없음 | 7종 → `Diadiction/names/algaebase/fennermikkelsen1990_todo_20261202.md` |

## 짜임

스캔 권이라 캡션은 렌더해 눈으로 대조했다. 문턱 `thr` 200 · `grow` 3, 판이 빽빽하게 맞붙어
**`drop_nested=False`** 로 둬야 안쪽 판이 살아남는다. 연락 시트 5장을 전부 봤고 번호가 다 맞다.

이웃이 드는 크롭(피할 수 없어 그대로 뒀다): Plate 2 의 9 는 U 자 안에 8 이 들어 있다 ·
Plate 3 은 세모꼴 판이 서로 맞물린다 · Plate 4 의 8·10·12·13 은 U 자 판이 겹친다 ·
Plate 5 의 5 에 10 의 한쪽이 든다. Plate 1 의 3·7 은 초점이 다른 두 장이 맞붙어 한 장이다.

## 정한 것

- **OCR 이 괄호 친 의문부 `(?)` 를 `(1)`·`(>)`·`(l)`·`(p.)`·`tf)`·`l` 로 깼다** — 렌더해 보니
  모두 `(?)` 다. 원문 자리 그대로 이름에 붙였다: `Coscinodiscus? sp.` · `Thalassiosira? sp.` ·
  `Synedra clavata?` · `Rutilariopsis? sp.` · `Navicula? sp.` · `Dicladiopsis? sp.`
- **`Liostephania`** 는 휴면 단계 이름이라 309 처럼 적었다 — 종을 적은 것(Plate 2 의 2)은
  `Asterolampra vulgaris? (Liostephania stage)`, 아닌 것은
  `Genus and species indet. (Liostephania stage)`
- **뺀 것** — Plate 4 의 2·3(식물 규산체 phytolith) · Plate 5 의 6·7(균류 포자로 보는 것).
  규조가 아니다
- **Plate 4 의 4 는 넣었다** — 원문이 `Genus et species indet. (Diatom?, Mallomonas scale?)` 로
  규조인지 스스로 의심하지만 규조 도판에 실었다
- 꼴 설명 `lateral view`·`Chain of` 는 뗐다. 이름 없는 `var.`(`Paralia sulcata var.` ·
  `Hemiaulus altar var.` · `Hemiaulus subacutus var.`)는 원문대로 뒀다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1990_fenner_mikkelsen_odp115_western_indian` ·
  `render_atlas_pages.py --only 1990-fenner-westindian` 는 모을 때 돌린다
- 이름 없는 `var.` 셋이 파서에서 어느 계급으로 읽히는지 화면에서 한 번 볼 것
- AlgaeBase 7종(이 논문이 세운 종 셋 포함)
