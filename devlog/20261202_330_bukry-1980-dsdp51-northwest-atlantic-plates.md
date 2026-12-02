# 330 Bukry 1980 북서대서양 도판 — P38 DSDP 51–53 ch.18

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small6` 에서 옮겼다)

P38 C 묶음의 **DSDP 51–53 ch.18**(Bukry 1980, 북서대서양 버뮤다 남쪽 Nares 심해평원 DSDP
Site 417·418 에오세 규조와 규질 해면 골편). 도판이 하나뿐이고 그 안에 규조(1~10)·해면
골편(11~17·21)·기원 모를 미화석(18~20)이 섞여 있다. 권역은 `global` 이다(그 밖의 바다).

| | 수 |
|---|---|
| 도판 | Plate 1 (캡션 p.4 · 도판 p.5) |
| 캡션의 규조 그림 · 크롭 | 10 · **10** · 이름 없는 크롭 0 |
| 도감 항목 | **8** · 자리 10 (`atlas/1980-bukry-northwestatlantic.json`) |
| 손 상자 | **1** (그림 2 — 옅은 타일이 조각 상자로 갈렸다) |
| 크롭 표시 | `1980buk` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 0종 (*Melosira concentrica*·*Xanthiopyxis oblonga* 는 다른 목록에 이미 있다) |

## 짜임

스캔. 캡션이 앞 쪽(짝수)에, 도판이 뒷 쪽(홀수)에 있다. 그림 21개 가운데 규조 1~10 만
잘랐다. 연락 시트 1장을 봤다 — 크롭 안의 번호와 파일 번호가 다 맞는다.

## 정한 것

- **해면 골편(11~17·21)과 기원 모를 미화석 A·B(18~20)는 뺐다** — 규조가 아니다
- `Liostephania spp.`(그림 2~4)는 `Liostephania sp.` 로 — 한 그림이 한 개체다.
  309 Fenner 1977 은 `Liostephania stage of …` 꼴이라 따로 다뤘고, 여기는 속 이름만 있다
- `Melosira sp. cf. M. sulcata coronata` 는 `Melosira cf. sulcata` 로 — 계급 없는 셋째
  이름 `coronata` 는 파서가 못 읽는다(`var.` 를 원문에 없이 넣지 않았다)
- `Melosira sp. or Pseudopodosira sp.` 는 두 속 사이에서 못 정한 것이라 `?Melosira sp.` 로
  (316 Winsborough 선례 · 원문에 없는 `?` 를 넣은 자리)
- `Pyrgupyxis` 는 렌더해 인쇄 그대로임을 확인했다
- 저자명·시료·배율은 뗐다

파서는 안 고쳤다.

## 같은 하위 작업에서 뺀 편 다섯

`p38/c-small6` 이 맡은 작은 편 아홉 가운데 도감을 안 만든 것 — 모두 규조 사진 도판이 없다.

| 장 | 왜 |
|---|---|
| ODP 160 ch.10 (Spezzaferri & Spiegler 1998, 동지중해) | *Bachmayerella*·Incertae sedis forma A — 석회질 문제 미화석 SEM |
| ODP 152 ch.14 (Spezzaferri & Spiegler 1998, 남동 그린란드) | *Bolboforma* — 석회질 문제 미화석 SEM |
| ODP 138 ch.32 (King 외 1995, 동적도 태평양) | 저서 유공충 장. 그림은 *Thalassiothrix* 규조 매트 표면 SEM 한 장과 코어 사진 — 종 도판이 아니다 |
| ODP 164 ch.23 (Kraemer 외 2000, 블레이크 리지) | 퇴적물 박편 SEM(규조가 든 시야) — 종 도판이 아니다 |
| ODP 170 ch.2 (White, 코스타리카 주변부) | 규조 생층서 장이지만 도판이 없다 — `도판쪽` 으로 잡힌 쪽은 탄성파 단면이다 |

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1980_bukry_dsdp51_northwest_atlantic` ·
  `render_atlas_pages.py --only 1980-bukry-northwestatlantic` 는 모을 때 돌린다
