# 371 — 새로 들어온 문헌 일곱의 기준면을 반입한다 (2026-12-29)

12-28 에 도감 문헌이 98편으로 늘었는데 기준면(P28) 출처는 20편 그대로였다.
사용자가 "새로 들어온 문헌들에 근거해서 기준면 데이터도 갱신해야 되지 않아?" 라고
물어, ODP·DSDP 논문 142편에서 **그 논문이 스스로 연령을 매긴 것**을 골랐다.

| 출처키 | 논문 | 옮긴 자리 | 행 | 대 |
|---|---|---|---|---|
| `whitehead_bohaty2003` | Whitehead & Bohaty 2003 · Leg 188 프리즈만 | Table T5 | 6 | — |
| `thierstein1991` | Thierstein et al. 1991 · Leg 119 Site 744 | Table 4 | 5 | — |
| `ciesielski1983` | Ciesielski 1983 · DSDP Leg 71 아남극 | 대 정의 본문 | 13 | 15 |
| `koizumi1992` | Koizumi 1992 · Leg 127 동해 | Table 6 | 109 | — |
| `koizumi_tanimura1985` | Koizumi & Tanimura 1985 · DSDP Leg 86 | Table 6 | 53 | — |
| `barron_gladenkov1995` | Barron & Gladenkov 1995 · Leg 145 북태평양 | Table 6·7 | 112 | — |
| `winter2005` | Winter et al. 2005 · Leg 191 | Table T3·T4 | 16 | — |

기준면 1,103 → **1,417** · 출처 20 → **27** · 대 100 → **115**. 북태평양 쪽은
104행이던 것이 394행이 됐다 — 동해 자료가 처음으로 시추공별로 들어왔다.

## 정한 것

- **남이 매긴 연령은 뺐다.** Whitehead 의 T1, Koizumi & Tanimura 의 Table 8,
  Barron & Gladenkov 의 "발표된 연령" 열과 Table 1–5 의 인용값, Winter 의
  Leg 86 열이 그렇다. 넣으면 같은 값이 새 근거처럼 두 번 찍힌다
- **시추공마다 행을 따로 둔다**(`CODE_VARIANT`) — Koizumi 넷, K&T 셋, B&G 다섯.
  평균을 내지 않는다
- **연대표는 환산하지 않는다**(348 과 같다). Berggren 1985·1995 와 Cande & Kent
  1992 가 섞여 있고 `timescale` 에 적혀 있다
- **Barron & Gladenkov 의 Site 887 두 값은 뺐다** — *A. ingens* var. *nodus* FO
  (Table 1 은 15–16.7, Table 6 은 15.1)와 *D. lauta* FO. 표 사이에 어긋나는데 PM
  에는 쪽 이미지가 없어 원문을 볼 수 없었다
- **Ciesielski 의 4행은 원문도 잠정이라 적은 값**이라 비고에 "잠정값" 이 붙는다
- Site 887 은 알래스카만(북동태평양)인데 `북서태평양·일본` 권역에 함께 넣었다.
  시추지 하나 때문에 권역을 새로 만들지 않았다

판단은 `sources.<키>.memo` 와 행의 `note` 에 있고 화면에 그대로 뜬다.

## 확인

- **논문은 PaperMeister 본문으로 읽었다**(사용자 12-29). 옮긴 뒤 쪽 본문을 새로
  받아 행마다 종소명과 연령이 같은 줄에 있는지 기계로 대조하고(`verify_pm.py`),
  못 맞춘 54행 — 표 칸이 줄마다 갈렸거나 PM 이 철자를 다르게 읽은 것 — 은 본문을
  눈으로 봤다. **연령이 틀린 행은 없었다**
- PM 이 다르게 읽은 이름은 바로 적었다: `plicosa` → *N. pliocena*,
  `gravis` → *R. gravida*, `fragra` → *T. fraga*, `maruyamica` → *T. marujamica*
- 기존 값의 범위를 1 Ma 넘게 벗어나는 새 값이 15건 있다. 가장 큰 것은
  *D. hustedtii* FO 14.1·14.6(기존 11.25)인데 원문이 비슷한 종을 묶은 넓은 뜻이다
- 백업 사본에 두 번 반입해 멱등을 보고, 기준면 화면을 권역별로 눌러 봤다
- 시험 1,459 + 브라우저 344. 브라우저 1건이 `ERR_NETWORK_CHANGED` 로 졌다가
  그 클래스만 세 번 다시 돌려 통과했다 — 도는 중에 호스트 네트워크가 바뀐 것이다

시험은 나눠 돌렸다 — 시험 DB 이름에 pid 가 들어가 **프로세스를 여럿 띄워도 안
부딪힌다.** 기본 시험 다섯 묶음 18초(한 줄로 45초), 브라우저 여섯 묶음 2분 14초
(한 줄로 약 11분)다. `--parallel` 이 3.14 에서 깨지는 것과는 별개다.

## 남은 것

- AlgaeBase 판정이 없는 이름이 새로 열하나쯤 있다(`parse_biodatums.py --recheck`)
- 적도·북대서양·인도양 논문(Leg 85·121·138·151·162·199)은 권역이 없어 미뤘다
- 옮긴 기록과 스크립트는 `~sclee/notes/DiaRUGA/biodatum_371/`
