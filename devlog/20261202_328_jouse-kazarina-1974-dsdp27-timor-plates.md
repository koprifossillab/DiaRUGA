# 328 Jousé & Kazarina 1974 티모르 해구 도판 — P38 DSDP 27 ch.42

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small1` 에서 옮겼다)

P38 C 묶음의 **DSDP 27 ch.42**(Jousé & Kazarina 1974, 동인도양 티모르 해구 DSDP Site 262 의
플라이스토세 규조). 같은 장의 도감은 없었다. 권역은 `global` 이다.

| | 수 |
|---|---|
| 도판 | Plate 1~7 (쪽 933~945 홀수 · pdf p.8~20 짝수 · 캡션은 앞 쪽) |
| 캡션의 그림 · 크롭 | 99 · **99** · 이름 없는 크롭 0 |
| 도감 항목 | **47** · 자리 99 (`atlas/1974-jouse-timor.json`) |
| 손 상자 | **2** (Plate 5 의 5 · Plate 7 의 10) |
| 크롭 표시 | `1974jou` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 4종 → `Diadiction/names/algaebase/jousekazarina1974_todo_20261202.md` |

## 짜임

스캔 권이다. 캡션이 앞 쪽(짝수)에 따로 있고 도판 쪽에는 머리말과 `PLATE n` 만 있어,
그 높이를 텍스트 레이어에서 읽어 위 여백으로 걷었다. Plate 1~3 은 광학, 4~7 은 전자현미경
사진이다. Plate 5 의 5 와 Plate 7 의 10 은 사진 가장자리의 밝은 띠가 상자 하나로 따로
잡혀 손으로 잡았다. 연락 시트 7장을 전부 봤다.

## 정한 것

- **원문의 오식 둘을 고쳐 적었다** — `Actinocyclus erenbergii` → `ehrenbergii`,
  `Bacteriastrum hialinum` → `hyalinum`(1996 Scherer 의 `Eurosia` → `Eurossia` 와 같은 처리).
  `Roperia tesselata` · `Glyphodesmis nancoorense` 는 원문대로 뒀다
- **`Thalassiosira oestrupii aff. var. plana`** 는 찍힌 대로 뒀다. 파서가 `aff.` 를 못 봐
  변종으로 읽는다 — 1981 Barron 의 `Actinocyclus ellipticus cf. var. javanicus` 와 같은
  처지라 그 선례를 따랐고, AlgaeBase 목록에는 안 넣었다
- **저자명·배율·시료와 `(w.s.m.)` 는 뗐다**
- OCR 이 깨뜨린 것(`lanceoiata` · `Planktonieüa` · 그리스 α · `cuneiformisWaU`)은 렌더해 읽었다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1974_jouse_kazarina_dsdp27_timor` ·
  `render_atlas_pages.py --only 1974-jouse-timor` 는 모을 때 돌린다
- AlgaeBase 4종
- `aff. var.` 를 파서가 확정 변종으로 읽는 것(Barron 1981 과 함께) — 파서를 고칠지는 통합 때
