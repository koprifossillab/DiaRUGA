# 320 Gombos 1983 리우그란데 융기 도판 — P38 DSDP 72 ch.36

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small4` 에서 옮겼다)

P38 C 묶음의 **DSDP 72 ch.36**(Gombos 1983, 남대서양 브라질 분지 Hole 515B · 리우그란데 융기
Hole 516F 의 상부 올리고세~하부 마이오세 규조 개관). *Rocella* 다섯 종(새 종 *R. semigelida*
포함)과 *Coscinodiscus lewisianus* 무리가 중심이다. 남위 30° 쯤이라 권역 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1~5 (p.8~12 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 54 · 54 · 이름 없는 크롭 0 |
| 도감 항목 | **15** · 자리 54 (`atlas/1983-gombos-riogrande.json`) |
| 손 상자 | **1** (Plate 4 의 5) |
| 크롭 표시 | **`1983grg`** (`CROP_TAG`) — 같은 해 Gombos 의 DSDP 71 두 장이 `1983gom`·`1983gci` |
| AlgaeBase 판정 없음 | 2종 → `Diadiction/names/algaebase/gombos1983rg_todo_20261202.md` |

## 짜임

스캔 권이지만 그림 사이에 흰 틈이 있어 기본값으로 그림마다 상자가 잡혔다. 다만 **Plate 4 의
5(*Asterolampra praemarylandica*)는 엷은 큰 판**이라 자동 상자가 가시·가장자리 조각 넷으로
갈라졌다 — 판 전체를 손 상자 하나로 잘랐다(옆의 *Rocella* 조각이 왼쪽 아래에 든다). 연락
시트 다섯을 다 봤고 크롭 안의 번호가 파일 번호와 모두 맞는다.

## 정한 것

- 캡션의 속 약자(`R.` · `C.` · `A.`)는 폈다
- **`C. lewisianus` var. *similis* Rattray s.s.**(Plate 3 의 6)는 저자명과 `s.s.` 를 뗐다 —
  305(Bukry 1973)와 같게. 그래서 2~5 와 한 항목(var. *similis*)으로 묶인다
- `C. cf. C. rhombicus` 는 `Coscinodiscus cf. rhombicus` 로 — `cf.` 라 `unreadable`
- `C. lewisianus f. concavus n.f.` 는 그대로 적었다 — 파서가 `n.f.` 꼬리를 뗀다
- *Triceratium groningensis* 는 인쇄 철자 그대로(종소명 어미가 속과 안 맞아 보이지만
  원문대로)

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1983_gombos_dsdp72_rio_grande` ·
  `render_atlas_pages.py --only 1983-gombos-riogrande` 는 모을 때 돌린다
