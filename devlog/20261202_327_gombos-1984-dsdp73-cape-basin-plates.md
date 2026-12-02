# 327 Gombos 1984 케이프 분지 도판 — P38 DSDP 73 ch.16

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small1` 에서 옮겼다)

P38 C 묶음의 **DSDP 73 ch.16**(Gombos 1984, 남대서양 케이프 분지 DSDP Hole 524 의 후기
팔레오세 규조 · 석회질 나노화석 NP9 대). 같은 저자의 도감이 둘 있지만(1977 포클랜드 ·
1983 DSDP 71 중기 에오세) 다른 장이다. 권역은 `global` 이다(남위 약 29°, 그 밖의 바다).

| | 수 |
|---|---|
| 도판 | Plate 1~8 (쪽 503~510 · pdf p.9~16 · 캡션이 도판 아래 같은 쪽에 있다) |
| 캡션의 그림 · 크롭 | 74 · **74** · 이름 없는 크롭 0 |
| 도감 항목 | **27** · 자리 74 (`atlas/1984-gombos-cape.json`) |
| 손 상자 | **0** |
| 크롭 표시 | `1984gom` (겹치는 논문 없음 — 같은 저자의 1983 은 `1983gom`·`1983gci`) |
| AlgaeBase 판정 없음 | 5종 → `Diadiction/names/algaebase/gombos1984_todo_20261202.md` |

## 짜임

스캔 권이다. 쪽 머리말과 아래 캡션은 쪽마다 `Plate` 낱말의 높이를 텍스트 레이어에서 읽어
여백으로 걷었다. 그림 사이가 넉넉해 자동 상자가 쪽마다 그림 수와 꼭 맞게 잡혔다 — 손 상자가
없다. 번호는 그림의 오른쪽 아래에 조금 떨어져 붙어 크롭에 번호가 안 드는 것이 많다. 연락
시트 8장을 전부 봤다.

## 정한 것

- **Plate 9 는 뺐다** — 처트·석회암 경계의 박편 사진과 "방산충 유령" 이라 규조 그림이 없다
- **저자명은 뗐고 개념 표시는 남겼다** — `Triceratium trisulcum sensu Schmidt` ·
  `Hemiaulus subacutus sensu Gombos, 1977`. 파서가 둘 다 종으로 읽는다(1978 Dzinoridze 의
  `sensu Kanaya, 1957` 과 같다)
- **꼴 주석은 뗐다** — Plate 2 의 3 `Odontotropis sp. (fragment)` · Plate 7 의 5
  `Hemiaulus incurvus (freak)`. 기형 개체도 그 종의 자리로 둔다
- **`Aulacodiscus cf. A. hirtus`** 는 약자를 걷어 `Aulacodiscus cf. hirtus` 로 적었다
- **Plate 8 의 1~4 `Biddulphia? sp.`** — OCR 이 `Biddulphial` 로 깨뜨린 것을 렌더해 읽었다.
  원문의 "(Not listed in Table 2.)" 는 뗐다
- **Plate 2 의 1~3 번호가 사진 순서와 다르다**(가운데 사진이 3, 오른쪽이 2) — 인쇄 번호를
  따랐다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1984_gombos_dsdp73_cape_basin` ·
  `render_atlas_pages.py --only 1984-gombos-cape` 는 모을 때 돌린다
- AlgaeBase 5종
