# 275 Ciesielski 1983 아남극 DSDP 71 도판 — P38 3단계 일곱째 편

2026-12-02 · sclee · 브랜치 `work/20261202-sclee`

P38 우선순위 6번의 둘째 **DSDP 71 ch.25**(Ciesielski 1983, 아남극 포클랜드 고원
DSDP Leg 71 신제3기·제4기 규조 생층서). *Nitzschia weaveri* 의 원기재 도판이고,
*N. interfrigidaria*·*N. praeinterfrigidaria* 계열을 한 판씩 나란히 싣는다.

| | 수 |
|---|---|
| 도판 | Plate 1~7 (pdf p.25~31, 캡션이 도판 아래) |
| 캡션의 그림 · 크롭 | 79 · 79 · 이름 없는 크롭 0 |
| 도감 항목 | **16** · 자리 79 (`atlas/1983-ciesielski-subantarctic.json`) |
| 손 상자 | 1 (Plate 3 fig.4) |
| AlgaeBase 판정 없음 | 4종 → `Diadiction/names/algaebase/ciesielski1983_todo_20261202.md` |

`test_atlas` 의 수 25 · 3,226 → **26 · 3,242**.

## 상자가 거의 그대로 맞았다

스캔 권이지만 바탕이 희고 그림 사이가 넓어, 270 의 방식(쪽마다 `Plate N.` 첫 줄
높이로 아래 여백을 잰다)으로 79 중 78 이 상자 그대로 잘렸다. 손 상자 하나는
Plate 3 의 SEM 둘(4·5)이 비스듬히 겹쳐 붙은 자리 — 4 의 상자가 왼쪽을 잘라 넓혔다.
두 크롭에 서로의 일부가 들어가는 것은 원판이 그렇게 붙어 있어서다.

## 캡션

텍스트 레이어(ABBYY)의 깨짐 셋은 캡션을 렌더해 읽었다 — `trianguia`(*triangula*) ·
`/m>mscM/wm`(*minusculum*) · Plate 4 의 줄 순서(`6-8. Coscinodiscus` 가 줄 끝으로
밀려 있었다). Plate 2 의 13~16 은 원문이 "(transitional to *N. interfrigidaria*)" 를
덧붙였다 — 약자가 든 괄호라 이름에는 안 넣고 `plate_figs.py` 주석에 남겼다.

## `n. subsp.` 도 꼬리로 읽는다

*Coscinodiscus lentiginosus* f. *obovatus* n. subsp. 의 `n. subsp.` 가 종 아래 이름
칸(`infra`)에 그대로 붙어 `f. obovatus n. subsp.` 가 됐다. 272 의 `sp. nov.` 와 같은
고장이라 `ACT_TAIL` 에 `subsp` 를 더했다. 전체를 다시 뽑아 이 편 말고는 한 글자도
안 바뀐 것을 확인했다.

## 남은 것

- 판(v0.44.2)과 반입은 269~274 와 묶는다
- 다음 후보는 `scratchpad/p38/prep2` 에 미리 뽑아 두었다 — 183 ch.9(Bohaty 외 2003 ·
  도판 쪽 4) · DSDP 28 ch.12(McCollum 1975 · 도판 쪽 32). 188 ch.6 은 `Plate` 낱말로
  도판 쪽이 안 잡혔다(그림 이름이 다를 것이다)
