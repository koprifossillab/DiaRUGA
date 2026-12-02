# 321 Barron · Fourtanier · Bohaty 2004 적도 태평양 도판 — P38 ODP 199 ch.6

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small4` 에서 옮겼다)

P38 C 묶음의 **ODP 199 ch.6**(Barron, Fourtanier & Bohaty 2004, 적도 태평양 Site 1220 의 올리고세
규조 생층서). *Cestodiscus* 무리가 중심이다. 적도라 권역 `global`.

| | 수 |
|---|---|
| 도판 | Plate P1~P3 (p.23~25 · 캡션이 도판 위 같은 쪽) |
| 캡션의 그림 · 크롭 | 26 · 26 · 이름 없는 크롭 0 |
| 도감 항목 | **16** · 자리 26 (`atlas/2004-barron-eqpacific.json`) |
| 손 상자 | **26** (전부) |
| 크롭 표시 | `2004bar` (기본) |
| AlgaeBase 판정 없음 | 4종 → `Diadiction/names/algaebase/barron2004eqp_todo_20261202.md` |

## 짜임

디지털 판인데 **그림이 틈 없이 맞붙은 몽타주**라 자동 상자가 도판 전체 하나로 잡혔다. 그림
경계를 200 dpi 좌표로 재서 **그림마다 손 상자**로 잘랐고(이웃 경계에서 3 px 안쪽, `pad=0`),
연락 시트 셋을 다 봤다 — 크롭 안의 번호가 파일 번호와 모두 맞고 이웃 그림이 안 들어온다.

## 정한 것

- `Kozloviella sp. cf. K. pacifica` · `Thalassiothrix sp. cf. T. primitiva` 는 원문대로 —
  Fourtanier 1991(`sp. aff.`)과 같게 `genus_only` 로 읽힌다
- `Cestodiscus sp. 2 sensu Fenner 1981` 은 `sensu` 를 남겼다
- `Cestodiscus ovalis Greville?` · `Thalassiosira? bukryi` 는 저자명만 떼고 `?` 를 인쇄 자리에
  두었다 — 둘 다 `unreadable`
- *Rocella vigilans* 의 크기 꼴 셋(larger-sized · intermediate · small-sized, P2 의 4·6·10)은
  한 항목으로 묶었다 — 꼴 이름이 학명이 아니다
- 저자 셋이라 짧은 이름은 `Barron 외`

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 2004_barron_fourtanier_bohaty_odp199_equatorial_pacific` ·
  `render_atlas_pages.py --only 2004-barron-eqpacific` 는 모을 때 돌린다
