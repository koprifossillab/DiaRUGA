# 277 McCollum 1975 남극해 DSDP 28 도판 — P38 3단계 아홉째 편

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/mccollum1975` 에서 옮겼다)

P38 A 묶음의 **DSDP 28 ch.12**(McCollum 1975, 남극해 Leg 28 규조 층서 — 로스해와
오스트레일리아 남쪽 Site 264~269·274). 남극해 신생대 규조 층서의 첫 정리 가운데 하나다.

| | 수 |
|---|---|
| 도판 | Plate 1~16 (캡션 pdf p.26~56 짝수 쪽, 도판 p.27~57 홀수 쪽) |
| 캡션의 그림 · 크롭 | 139 · 139 · 이름 없는 크롭 0 |
| 도감 항목 | **70** · 자리 139 (`atlas/1975-mccollum-southernocean.json`) |
| 손 상자 | 6 (세 쪽) |
| AlgaeBase 판정 없음 | 21종 → `Diadiction/names/algaebase/mccollum1975_todo_20261202.md` |

`test_atlas` 의 수는 통합할 때 고친다(27 → 28).

## 274 와 같은 짜임

캡션이 짝수 쪽, 도판이 다음 홀수 쪽이다(`SOURCE` 가 `24 + 2n`·`25 + 2n`). 스캔이지만
바탕이 깨끗하고 그림 사이가 넓어 상자 검출이 거의 그대로 맞았다 — 쪽마다 첫 상자가
머리말 `STRATIGRAPHY` 글자라 버렸다(`PLATE N` 은 안 잡힌다). `PARAMS` 없이 기본값이다.

손으로 그린 것 여섯:

- **Plate 8 의 7** — *Denticula antarctica* 몸통과 오른쪽 띠가 두 상자로 갈렸다. 합쳤다
- **Plate 10 의 2** — *Pseudopyxilla americana* 위 끝이 옅어 상자가 잘렸다. 위로 넓혔다
- **Plate 12 의 11~14** — *Stephanopyxis barbadiensis* 는 진한 몸통 둘레로 옅은 껍데기
  (띠)가 길게 붙은 개체다. 검출은 진한 몸통과 아래 끝을 따로 잡았다 — 껍데기 전체를
  한 상자로 다시 그렸다

## 캡션

텍스트 레이어가 Plate 11·12·14·15·16 에서 **첫 그림 번호를 놓친다**("Figures 1, 2"
머리가 이름 앞에 안 온다). 의심 쪽 열하나를 렌더해 읽었다. 나머지 OCR 깨짐(`µ`→`/i`,
`angulatd`, `antarctical'`)도 렌더로 바로잡았다.

## 정한 것

- **이름은 인쇄 철자 그대로 둔다** — `Asteromlampra`·`Actinopthycus`·`vetutissimus`·
  `polymorphorus`·`Pyrogodiscus`·`Sticodiscus`·`antarctia`·`inermes` 는 렌더해 보니 원문이
  그렇다. 오식으로 보이지만 고치는 것은 AlgaeBase 답이 온 뒤 `parse_taxon_names` 의
  자리다(논문 학명은 그 시대 이름 · 캡션은 원문대로라는 앞선 편들의 방침). todo 목록
  비고에 짐작한 철자를 적었다
- **변종 약자 `v.` 만 `var.` 로 폈다** — Plate 6 의 *Coscinodiscus stellaris* v.
  *symbolophorus* · Plate 11 의 *Pyxilla johnsoniana* v. *corniculum*. 파서의 `INFRA` 가
  `v.` 를 몰라 그대로 두면 변종 칸이 비고 종으로만 읽힌다. 파서를 넓히는 대신 캡션 둘을
  폈다 — `v.` 는 다른 논문에서 낱말 머리(`v. symbolophorus` 가 아닌 자리)로도 나올 수 있어
  규칙으로 넣기가 조심스럽다
- `?` 가 붙은 셋(*Biddulphia angulata?* · *Thalassiosira antarctica?* · *Triceratium
  inelegans?*)은 원문대로 두어 `unreadable` 로 읽힌다(270 이래 같은 처리)
- Plate 6 의 5~7 · Plate 14 의 2·4 는 확대한 부분 그림이다 — 그 종의 그림이라 크롭으로 남긴다
- 크롭 표시 `1975mcc` 는 겹치는 것이 없다(`plate_1975*` 는 `1975lee` 뿐)

## 남은 것

- 통합: devlog 번호 · `test_atlas` 수(도감 28 · 항목 +70) · `sync_paper_plate_images.py
  --only 1975_mccollum_dsdp28_southern_ocean` · `render_atlas_pages.py --only
  1975-mccollum-southernocean`
- AlgaeBase 21종
