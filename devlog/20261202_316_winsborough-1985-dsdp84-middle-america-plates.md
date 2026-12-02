# 316 Winsborough & Abbott 1985 중미 해구 도판 — P38 DSDP 84 ch.12

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small2` 에서 옮겼다)

P38 C 묶음의 **DSDP 84 ch.12**(Winsborough & Abbott 1985, 중미 해구·사면 DSDP Leg 84 Site
565~570 에오세~상부 플라이스토세 규조 생층서). 저위도 동태평양 원양 규조와 연안 규조
(*Caloneis*·*Mastogloia*·*Grammatophora*)가 섞인다. 권역은 `global` 이다(그 밖의 바다).

| | 수 |
|---|---|
| 도판 | Plate 1~6 (p.13~18 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 62 · **62** · 이름 없는 크롭 0 |
| 도감 항목 | **50** · 자리 62 (`atlas/1985-winsborough-middleamerica.json`) |
| 손 상자 | **7** (Plate 2 의 4·5 · Plate 3 의 3 · Plate 4 의 7 · Plate 5 의 3·4 · Plate 6 의 7) |
| 크롭 표시 | `1985win` (겹치는 논문 없음 — 1985 는 `1985aki`·`1985koi`) |
| AlgaeBase 판정 없음 | 7종 → `Diadiction/names/algaebase/winsborough1985_todo_20261202.md` |

## 짜임

스캔 낱장, 캡션이 도판 아래 같은 쪽이다(`margin` 아래 20%). 사진이 옅어 한 그림이 여러
조각으로 갈라지거나(Plate 2 의 4·5, Plate 3 의 3, Plate 4 의 7, Plate 5 의 3·4) 아예
안 잡힌다(Plate 6 의 7) — 그 자리는 손 상자로 떴다. 연락 시트 6장을 전부 봤다.

## 정한 것

- **Plate 3 의 4 는 자르지 않았다** — 도판에 번호 4 가 찍힌 그림이 있는데 캡션이 `3.` 에서
  `5.` 로 넘어간다. 이름이 없어 자르면 `__unnamed` 크롭이 된다
- **Plate 2 의 3 `Thalassiosira or Coscinodiscus sp.`** 는 두 속 사이에서 못 정한 것이라
  `?Thalassiosira sp.` 로 적었다. 파서는 속 칸 `Thalassiosira` · `genus_only` 로 읽는다
  (`sp.` 라 학명이 없어 `unreadable` 이 아니다). 원문에 없는 `?` 를 넣은 자리다
- `aff. N. apiculata` 류는 `Nitzschia aff. apiculata` 로 폈다
- OCR 이 깨진 `tβsselata`·`Mβlosira`·`AnneUus` 는 렌더해 읽은 대로 고쳤다. 인쇄 철자는
  그대로다(`Cestodiscus pulcellus` · `Nitzschia aff. N. fossils` · `Raphoneis sp.`)
- 저자명·시료·배율은 뗐다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1985_winsborough_abbott_dsdp84_middle_america_trench` ·
  `render_atlas_pages.py --only 1985-winsborough-middleamerica` 는 모을 때 돌린다
- AlgaeBase 7종
