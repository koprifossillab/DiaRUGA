# 348 — ODP 남극 논문 다섯의 기준면을 반입한다 (2026-12-09)

P38 에서 도판을 붙인 ODP·DSDP 남극 논문 가운데 기준면 표가 있는 여섯 편을
옮겨 적었고(tmux 작업 `biodatum-p38`, 옮김 → 원문 대조 두 단계), 그중 다섯을
P28 기준면 층에 더한다. 사용자가 12-09 에 "권장대로" 로 정했고, **정한 것을
화면에서 볼 수 있게 메모로 남기라**고 했다.

| 출처키 | 논문 | 표 | 행 | 대 |
|---|---|---|---|---|
| `harwood_maruyama1992` | Harwood & Maruyama 1992 · Leg 120 케르겔렌 | Table 15·16·17 | 175 | — |
| `baldauf_barron1991` | Baldauf & Barron 1991 · Leg 119 케르겔렌·프리즈만 | Table 2 | 32 | — |
| `fenner1991` | Fenner 1991 · Leg 114 남대서양 | Table 2 (Site 699·701·704) | 45 | — |
| `arney2003` | Arney 외 2003 · Leg 183 Site 1140 | Table T3 (T2·F2 대조) | 21 | 6 |
| `bohaty2003` | Bohaty 외 2003 · Leg 183 Site 1138 | Table T2·T3 | 26 | 23 |

기준면 804 → **1,103** · 출처 15 → 20 · 대 71 → 100. 옮긴 기록(보고서·대조
기록·만든 스크립트·표 그림)은 `~/notes/DiaRUGA/biodatum_p38/` 에 있다 — 저장소에
안 넣는다(원본 JSON 은 NAS `Diadiction/datums/` 다).

## 뺀 것 — Ciesielski 1986

DSDP Leg 90 Site 594 Table 3 (27행)은 **연령 27개 모두에 남의 문헌 번호가
붙어 있다** — 이 논문이 새로 정한 연령이 없다. Arney·Bohaty 도 연령은 남의
것이지만 그 시추공의 대 구분·연령-깊이 모형에 쓴 표라는 점에서 같은 처지다.
그래도 Ciesielski 는 행마다 출처가 박혀 있어 "이 논문 자신의 값만" 규칙에
정면으로 걸리고, 그 값은 원 문헌(Burckle 1978 · Barron in press 등)에서
들여오는 것이 맞다. JSON 은 노트 자리에만 남긴다.

## 판단 — 그리고 화면에 남긴 자리

판단은 두 층에 적었다.

- **출처 하나에 걸리는 판단** → 원본 JSON `sources.<키>.memo`. 파서가 `memo` 로
  옮기고 `import_biodatums.py` 가 `Reference.note` 의 **맨 앞**에 넣는다 —
  기준면 그림 아래 「참고문헌」 줄에 "반입 판단(2026-12-09): …" 으로 뜬다
- **행 하나에 걸리는 판단** → 그 행의 `note`. 그림의 점 말풍선과 표의 「비고」
  칸에 뜬다. 옮긴 이가 "사람 확인" 이라 적어 둔 자리를 전부 "반입 판단(…):
  이대로 넣는다" 꼴로 바꿨다 — 남은 "사람 확인" 0

정한 것:

1. **H&M 은 종합 연령(Age) 칸 하나로 사건당 한 행.** 시추공별 외삽값은 비고에
   있다(나중에 펼 수 있다). 종합 연령이 앞선 연구 값이고 Leg 120 외삽과 0.1 Ma
   넘게 어긋나는 5행은 뺀 채로 둔다. T*·B* 7행은 LCO·FCO
2. **기준면 종류는 옮긴 대로** — Arney *A. ingens* 16.20 은 FCO(표 T3 는 FO 로
   찍혔지만 같은 논문 세 곳이 FCO) · Bohaty *A. ingens* 0.66 은 LO(대 구분 표대로
   · T5 는 LCO) · Fenner *T. kolbei* step 1·2 는 LCO(LAAD)
3. Fenner Site 704 "LAAD *T. vulnifica* step 1 (as LAD)" 는 LO 행을 따로 안 만든다
4. Bohaty *L. ornata* LO 24.3 (이 시추공에서 산출 없음)은 그대로 넣고 비고에 적는다
5. Baldauf & Barron Table 3 은 이번에 안 옮긴다
6. Arney "T. kennettii" 는 찍힌 대로 — 그래서 속 목록에 `T.` 가 한 줄 생긴다
   (기준면 1). 속을 정하면(`Asteromphalus` 일 가능성) JSON 을 고쳐 다시 반입한다

## 여러 문헌을 나란히 보는 자리

사용자가 "*A. ingens* 의 여러 문헌 기록을 나란히 보는 장치가 있나" 를 물었다.
**이미 있다** — 기준면 그림(`/atlas/datums/?q=Actinocyclus ingens`)이 종마다
한 열에 문헌마다 점을 찍고, 아래 표가 `(이름, 기준면, 연령)` 순으로 정렬해
같은 사건의 문헌들이 이어진 줄로 놓인다. 이번 반입으로 *A. ingens*(변종 빼고) LO 가
10 문헌(0.08~0.66 Ma), FO·FCO 가 8 문헌(Warnock 의 FO 3.501 을 빼면
15.2~16.4 Ma)이 된다 — 사본 DB 에 반입해 그 화면으로 셌다. 새 화면은 만들지 않았다.

## 코드

- `tools/parse_biodatums.py` — `SRC_JSONS` 다섯 · `CODE_VARIANT` 에 Fenner 의
  Site 셋(안 넣으면 같은 사건의 세 시추공 값이 variant 없이 겹친다) ·
  `ZONE_CODES` 에 `arney2003`·`bohaty2003` · 출처의 `memo` 를 옮긴다
- `web/viewer/biodatum.py` — `AREA_OF_REF`(없으면 권역 체크박스가 그 점을
  **조용히** 뺀다 — `area_keys` 가 열쇠 집합이다) · `AREA_OF_SCHEME`·`SCHEME_LABEL` ·
  `ATLAS_OF_REF`(참고문헌 줄의 「도판 →」 — P38 도감 다섯)
- `ops/import_biodatums.py` — `REF_KEYS` 다섯 · `memo` 를 note 맨 앞에
- 시험 — 반입 수(20 · 1,103 · 100) · Fenner variant 셋 · 다섯 출처 note 가
  "반입 판단(" 로 시작 · **모든 출처·대 체계에 권역이 있다**. 뒤 둘은
  `AREA_OF_REF` 에서 `fenner1991` 을 지우고, import 의 `memo` 줄을 지워서
  각각 잡히는 것을 봤다

배포 뒤 `dbrun.sh import_biodatums.py`(`/srv` 로 먼저 `dbsync.sh`).
