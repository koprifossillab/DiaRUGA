# 270 Harwood & Maruyama 1992 케르겔렌 도판 — P38 3단계 둘째 편

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` · **판은 아직 안 냈다**

P38 우선순위 2번 **120 ch.38**(Harwood & Maruyama 1992, 케르겔렌 고원 ODP Leg 120
중기 에오세~플라이스토세 규조 생층서)을 도감에 넣었다. 남극해 규조대의 기준 문헌이다.

| | 수 |
|---|---|
| 도판 | Plate 1~19 (pdf p.33~51, 쪽마다 캡션이 도판 **아래**에 같이 있다) |
| 캡션의 그림 | 330 (Plate 1 의 10·11 은 퇴적물 사진이라 뺐다) |
| 크롭 | **334** · 이름 없는 크롭 0 |
| 도감 항목 | **132** · 자리 330 (`atlas/1992-harwood-kerguelen.json`) |
| 손 상자 | 49 (14쪽 — 그중 p39 가 17, p40 이 11) |
| AlgaeBase 판정 없음 | 29종 → `Diadiction/names/algaebase/harwood1992_todo_20261202.md` |

`test_atlas` 의 수 20 · 2,927 → **21 · 3,059**. 브라우저 밖 시험 1,323 통과.

**계획서의 "도판 20" 은 틀렸다 — 19장이다**(텍스트 레이어의 `Plate N.` 을 쪽마다 셌다).

## 스캔 권은 손 상자가 많다

269(디지털 권)는 손 상자가 7개였는데 이 편은 49개다. 150 dpi 스캔이라 바탕이 회색
잡음이고, 두 가지가 겹쳤다.

- **밝은 개체가 조각난다.** 원반(Plate 3·4·5 의 *Rocella*·*Asteromphalus*)과
  *Denticulopsis* 의 속 보기(밝은 구멍이 줄지어 있다)는 문턱 170 을 못 넘는
  자리가 많아 상자 하나가 테두리 조각 서너 개로 갈렸다
- **한 개체의 겉·속 두 장이 나란히 붙어 번호 하나를 받는다**(Plate 7·9·10 의
  *Denticulopsis*). 둘로 잡히면 꼬리 `a`·`b`, 하나로 잡히면 그대로 둔 것은 269 와
  같다. 그런데 조각까지 섞이면 짝을 맞출 수가 없어 **p39(Plate 7)는 상자 39개를
  다 버리고 17개를 손으로 그렸다**

캡션을 걷는 것은 269 와 달리 `margin` 으로 했다 — 캡션이 아래에 한 덩어리로 있어
쪽마다 텍스트 레이어의 첫 `Plate` 낱말 높이로 아래 여백(0.24~0.29)을 쟀다.

대조 시트에서 하나가 걸렸다 — Pl.7 fig.8 손 상자가 짝의 오른쪽 장을 빠뜨렸다.
넓혀 다시 잘랐다. 그 밖에는 크롭 안의 번호와 파일 번호가 어긋난 것 0.

## 캡션은 렌더해 읽었다

텍스트 레이어가 OCR 이라 `?` 가 `l`·`'}` 로, 학명 끝 `?` 가 `l` 로 깨져 있었다
(`pulchellusl` · `semigelidai` · `dimorphusl` · `complicatal` · `insignalinura` ·
`dementia`). 의심 쪽 일곱을 170 dpi 로 렌더해 원문을 읽었다 — 전부 `?` 와 `/`,
`clementia` 였다. 209 의 `dementia` 와 같은 오독이다.

원문이 한 캡션 안에서 따로 짚은 것은 그림마다 따로 적었다 — Plate 4 의
"1-5. *Rocella praenitida*; … (4) *Rocella praenitida?*", Plate 12 의
"13-15. *Actinocyclus* sp. C; … (15) *A. actinochilus?*", Plate 14 의
"(17) *Thalassiosira oliverana* (?)".

**Plate 14 의 16 은 원문이 두 번 적었다** — "8-10, 16. *T. insigna/inura*
transitional forms?" 와 "12-14, 16. *T. inura*". 시료 목록은 앞쪽에만 `(10, 16)`
으로 16 을 둔다 — 그쪽을 따랐다(`plate_figs.py` 주석).

## 파서 둘

- **`A. actinochilus?` 를 편다.** 약자 표(211)에 이 논문 줄을 더했다
  (`"A.": "Actinocyclus"`) — 바로 앞 그림이 *Actinocyclus* sp. C 다. 원문 표기는
  `extra.original_note` 에 남는다
- **`INDET` 를 넓혔다.** 이 논문은 `Genus et species indet. #2` 로 풀어 쓴다.
  그것을 `name_fields` 가 **종 `Genus et`** 로 읽었다 — 속 칸만 비우는 269 의
  처리로는 모자라 학명 칸도 비우고 `genus_only` 로 둔다. 269 의 JSON 은 이 고침
  뒤에 다시 뽑아도 한 글자도 안 바뀐다

`?`·`cf.`·`aff.` 가 든 이름(11)은 `unreadable` 로 읽힌다 — 기존 규칙이고 269 도
같다(15). *Chaetoceros* (*Dicladia*) *lorenzianus* 도 아속 괄호 때문에 `unreadable`
이다. 둘 다 이번에 안 건드렸다.

## 남은 것

- 판을 내고 `import_atlas.py` (269 와 묶는다 — P38 5절 "두세 편을 묶어")
- AlgaeBase 29종 답이 오면 `parse_taxon_names.py` 의 소스로(269 의 16종과 같이)
- 다음은 우선순위 3번 **119 ch.29**(Baldauf & Barron 1991 · 도판 7)
