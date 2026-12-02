# 282 Fenner 외 1976 · Hajós 1976 — DSDP 35 부록 III·IV 도판 (P38)

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp35-appendix` 에서 옮겼다)

274(Schrader 1976 본문)와 같은 권 *Init. Rep. DSDP* 35 의 부록 둘이다.

- **부록 III** — Fenner, J., Schrader, H.-J. & Wienigk, H. (1976) 남태평양 규조 식물플랑크톤
  — 조성과 남극수렴대의 관계, 고생태적 의미. 표층(현생) 플랑크톤 규조
- **부록 IV** — Hajós, M. (1976) 남서태평양 DSDP Leg 29 상부 에오세~하부 올리고세 규조·
  Archaeomonadaceae·규질편모조류. 태즈먼해·남태즈먼 융기의 고제3기 규조, 새 종(`n. sp.`) 열여섯

두 PDF 를 NAS 에서 `papers/` 로 옮겨 이름을 붙였다 —
`1976_fenner_dsdp35_plankton_southpacific.pdf`(57쪽) ·
`1976_hajos_dsdp35_tasman_eocene.pdf`(67쪽).

| | 부록 III (Fenner) | 부록 IV (Hajós) |
|---|---|---|
| 도감 키 · 크롭 표시 | `1976-fenner-plankton` · `1976fen` | `1976-hajos-tasman` · `1976haj` |
| 도판 | Plate 1~14 (캡션 pdf p.30~56 짝수, 도판 p.31~57 홀수) | Plate 1~17·19~25 (캡션 p.18~66 짝수, 도판 p.19~67 홀수) |
| 그림 · 크롭 | 276 · 276 (`11a`·`11b` 는 원문 표기) | 242 · 242 |
| 도감 항목 · 자리 | **85** · 276 | **86** · 242 |
| 손 상자 | 79 (14쪽 모두) | 10 (7쪽) |
| AlgaeBase 판정 없음 | 37 → `fenner1976_todo_20261202.md` | 49 → `hajos1976_todo_20261202.md` |

`test_atlas` 의 수 27 · 3,259 → **29 · 3,430** (시험 수는 안 고쳤다 — 합칠 때 고친다).

## 정한 것

- **도감을 둘로 했다.** 같은 권이지만 저자·시대·바다가 다르다(현생 표층 플랑크톤 대
  DSDP 29 의 에오세~올리고세). 하나로 묶으면 도감 이름이 둘 중 하나를 틀리게 말한다
- **둘 다 권역 `antarctic`.** Fenner 는 남극수렴대를 가로지르는 남태평양 표층이고,
  Hajós 는 태즈먼해·남태즈먼 융기(남위 40~56°)다 — 274 의 DSDP 35 와 같이 남극 쪽으로 둔다
- **`CROP_TAG` 은 안 줬다.** 저자가 Schrader 가 아니라 `1976fen`·`1976haj` 가 274 의
  `1976sch` 와 안 겹친다
- **규조 아닌 것을 뺐다.** Hajós 의 Plate 18(archaeomonad·규질편모조류·해면 골편뿐)은
  `SOURCE` 에서 뺐고, Plate 25 의 15~19(archaeomonad 둘·규질편모조류 셋)는 캡션에 안 적고
  `ASSIGN` 에서 `None` 으로 버렸다. 276 이 테프라 도판을 뺀 것과 같다
- **꼴 표시는 이름에 안 넣었다**(273 과 같다). Fenner Plate 9 의 *oestrupii* `type 1`·
  `type 2`, *poroseriata* `weakly`·`strongly silicified`, Plate 14 의 `aberrant form`
- **`Amphora 1 (aff. biarcuata …)` 을 `Amphora sp. 1` 로 적었다.** 바로 옆 15 가
  `Amphora sp. 2` 라 짝을 맞췄다
- **`?Hercotheca inermis` 의 `?` 를 뗐다.** 파서가 `?` 까지 속명으로 읽어 `?hercotheca` 라는
  속이 생겼다. 원문의 의심 표시는 `plate_figs.py` 주석에 남겼다
- **`n. sp.`·`n. comb.` 는 이름에 그대로 뒀다** — 274 의 `sp. nov.` 와 같은 처리다
- **DOI 를 제목에 안 넣었다.** 부록 둘은 PDF 에 DOI 가 없고, `chapters.tsv` 의 Hajós 값
  (`10.2973/dsdp.proc.35.29chap1.1976`)은 꼴이 다른 장과 달라 확인 전에는 안 쓴다

## 캡션

캡션 쪽은 텍스트 레이어(배치 보존)를 저자명 빼고 옮겼다. OCR 깨짐은 렌더해 바로잡았다 —
`Thalssiosira` · `var.jousë` · `lla`/`lib`(→ `11a`·`11b`) · `IHercotheca` · `magnißca`.

## 손 상자

- **Fenner** 는 가는 개체(*Nitzschia*·*Rhizosolenia*·*Thalassiothrix* 꼴)가 촘촘히
  나란하거나 끝이 옅어, 상자가 이웃과 붙거나 위아래를 잘랐다. 14쪽 모두에 손 상자가
  있고 Plate 3·8·9 가 가장 많다(14·9·15). 대조 시트에서 둘이 걸렸다 —
  Plate 11 의 9·10 크롭이 같은 그림이었고(상자 번호 둘이 바뀌었다), Plate 9 의 18 상자가
  19 까지 담았다. 고쳐 다시 잘랐다
- **Hajós** 는 원형 중심목이 많아 거의 그대로 맞았다. 손 상자 10 은 두 그림이 한 상자로
  잡힌 자리(Plate 3 의 9 · 4 의 10·11 · 16 의 6·7 · 17 의 1·3 · 25 의 10·12)와 가시가
  상자 밖으로 뻗은 Plate 9 의 5(*Chaetoceros*)다

이웃과 겹쳐 사각형으로 못 가르는 자리는 그대로 뒀다 — Plate 15 의 10(*Hemiaulus*)은 U 자
안에 9 가 들어앉아 있고, Plate 13 의 6 은 7·8 위에 걸쳐 있다.

## 남은 것

- 판·반입은 사람이 정한다(`sync_paper_plate_images`·`render_atlas_pages` 는 안 돌렸다)
- `test_atlas` 의 수(29 · 3,430)는 합칠 때 고친다
- AlgaeBase 86개 — 에오세 이름은 등록부에 성글 것이다(`absent-from-registry` 를 볼 것).
  Hajós 쪽 여덟은 다른 목록(McCollum 1975 등)에 이미 있어 뺐다
