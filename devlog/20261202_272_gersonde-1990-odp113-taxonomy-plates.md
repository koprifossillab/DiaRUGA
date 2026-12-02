# 272 Gersonde 1990 ODP 113 분류편 도판 — P38 3단계 넷째 편

2026-12-02 · sclee · 브랜치 `work/20261202-sclee`

P38 우선순위 4번 **113 ch.44**(Gersonde 1990, 남극해 ODP Leg 113 신제3기 규조의
분류와 형태 구조). 209(Gersonde & Burckle 1990 · 같은 권의 생층서편)의 분류 짝이다.
새 종 둘(*Asteromphalus kennettii* · *A. inaequabilis*)과 *Actinocyclus ingens*
var. *ovalis* 의 원기재 도판이다.

| | 수 |
|---|---|
| 도판 | Plate 1~6 (pdf p.7~12, 캡션이 도판 아래) |
| 캡션의 그림 · 크롭 | 41 · 41 · 이름 없는 크롭 0 |
| 도감 항목 | **10** · 자리 41 (`atlas/1990-gersonde-taxonomy.json`) |
| 손 상자 | 1 (Plate 4 fig.6 — SEM 오른쪽 밝은 테두리에서 상자가 끊겼다) |
| AlgaeBase 판정 없음 | 새로 물을 것 0 — *A. inaequabilis* 는 270 목록에 이미 있다 |

`test_atlas` 의 수 22 · 3,094 → **23 · 3,104**. 브라우저 밖 시험 1,323 통과.

## 크롭 이름이 209 와 겹쳤다

크롭 파일 이름의 논문 표시는 해 + 첫 저자 세 글자다(`crop_plates.py`). 이 편도
209 도 `1990ger` 가 된다. 파일 이름에 학명이 들어 있어 덮어쓴 것은 없었지만
(209 의 99장은 그대로다), `crop_prefix` 로 크롭을 찾는 `parse_paper_atlas` 와
`sync_paper_plate_images` 가 **두 논문의 크롭을 함께 집는다** — Plate 1 fig.1 이면
209 의 *Nitzschia interfrigidaria* 와 이 편의 *Actinocyclus ingens* 가 한 자리에
걸린다. 대조 시트를 붙이다가 140장이 나와 알았다.

- **고른 것:** `plate_figs.CROP_TAG` 에 이 편만 `1990gtx` 로 적고, `crop_plates.crop_tag()`
  가 그것을 먼저 본다. 잘못 붙은 41장(12-02 에 생긴 것)은 지우고 다시 잘랐다
- **버린 것:** 209 를 다른 표시로 옮기기. 운영에 이미 반입된 크롭 경로가 바뀐다
- 다음에 같은 해·같은 첫 저자의 논문을 넣을 때도 이 자리에 적는다

## `sp. nov.` 도 `n. sp.` 처럼 읽는다

이 논문은 새 이름을 라틴어 순서로 적는다(`sp. nov.`·`var. nov.`·`stat. nov.`·
`comb. nov.`). 그중 `sp. nov.` 의 `sp.` 가 `GENUS_ONLY`(미확정 표시)에 걸려
*Asteromphalus* 두 새 종이 학명 없이 `genus_only` 로 떨어졌다 — 271 이전에
`n. sp.` 로 한 번 고친 것(`ACT_TAIL`)과 같은 고장이다. `ACT_TAIL` 에 `sp. nov.`
를 더했다. 화면에 보이는 `name` 은 꼬리를 단 원문 그대로다.

**1936 Skvortzov 넷이 함께 바뀌었다** — *Achnanthes koreana* · *Eunotia holoturia*
· *Navicula koreana* · *Pinnularia koreana* 가 `genus_only` 에서 `species` 로,
학명이 채워졌다. 전체를 다시 뽑아 그 넷 말고는 한 글자도 안 바뀐 것을 확인했다.
나머지 꼬리(`var. nov.` 등)는 처음부터 학명이 채워져 있어 건드리지 않았다.

## 캡션

텍스트 레이어(ABBYY OCR)가 이 편은 깨끗했다 — 저자명만 빼고 옮겼다. Plate 1 의
2 는 원문이 꼬리 없이 `Thalassiosira kolbei` 라 적고 Plate 5 에서만 `comb. nov.`
를 단다. 원문대로 두어 항목이 둘이다(271 의 `ovalis` 와 같은 처리).

Plate 1 fig.6 · Plate 2 의 1~5 · Plate 6 의 3 은 한 개체를 초점을 달리해 나란히
붙인 그림이라 한 상자로 잘랐다. Plate 3·4·5 는 SEM 이 섞였다.

## 남은 것

- 판과 반입은 269~271 과 묶는다
- 다음은 우선순위 5번 **114 ch.5**(Fenner 1991 · 도판 3). DSDP 35 ch.36(Schrader
  1976)은 캡션 쪽과 도판 쪽이 갈라져 있다(`PLATE N` 이 두 쪽에 걸친다)
