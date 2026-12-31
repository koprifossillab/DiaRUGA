# 379 12-30 학명 목록의 1차 답 — 289 이름을 더하고 7 이름을 다시 정한다

2026-12-31 · sclee · 앞의 일 [367](20261228_367_algaebase-p38-883.md)

## 무엇이 왔나

`N:\GSM\temp\algaebase_todo_20261230_ANSWERED.md`. 함께 온 zip 에는 같은 파일 하나만 들어 있다(바이트까지 같다).
12-30 에 낸 739행 가운데 체크한 것이 489행이다. `names/algaebase/todo1230_answered_20261231.md` 로 옮겼다.
목록의 이름과 순서는 낸 것과 한 줄도 안 어긋난다.

| 갈래 | 답 | 실었나 |
|---|---|---|
| 1. 종 | 246 | 246 |
| 2. 철자 | 40 + 체크 푼 3 | 43 |
| 3·4. 변종·품종 | 95 + 101 | **안 실었다** |
| 5. 「확인 필요」 다시 보기 | 7 / 254 | 7 |

변종·품종을 뺀 까닭은 367 과 같다 — `taxon_names` 의 열쇠가 종 단위라 변종의 답이 종의 답을 덮는다.
지난번 159행과 합쳐 355행이 기다린다.

## 철자 갈래는 표가 다르다

여섯 칸이고 판정 칸이 **바른 이름의 판정**이다. 지난 파서로 읽으면 칸이 밀린다. `from_todo1230()` 을 따로 두고
판정은 지금 판정표에서 찾는다 — 바른 이름이 유효면 그 이름으로, 이명이면 그 현재 학명으로 잇는다.

**손으로 정한 것 여섯**(`TODO1230_BY_NOTE`).

- 우리 목록이 거꾸로 물은 셋 — *Cyclotella stylorum*(유효) · *Triceratium condecorum*(→ *Sheshukovia condecora*) ·
  *T. polycystinorum*(없음). 적힌 쪽이 바른 철자라 답한 사람이 체크를 풀고 비고에 답을 적었다
- 바른 이름에 판정이 없던 둘 — *Fragilaria vaucheriae* · *Frickea lewisiana*. 비고에 유효로 확인돼 있다
- *Cyclotella kutzingiana* — 원문이 하나뿐이고 저자가 Thwaites 라 *Pantocsekiella kuetzingiana* 로 잇는다

**철자만 적고 판정을 안 낸 넷** — *Acanthes brevipes* · *Rhizosolenia oligocenica* · *Stephanodiscus astrea* ·
*S. astreae*. 바른 이름이 아직 「확인 필요」 다. *Stephanodiscus* 둘은 비고가 "(Kützing) Grunow 는 유효" 라고 하지만
바른 이름 *S. astraea* 의 답이 5번에 비어 있어, 그 답이 오면 함께 정한다.

## 결과

`taxon_names.json` 2,849 → **3,138** (새 289 · 빠짐 0). accepted 1,505 · synonym 1,199 · unassessed 271 · absent 163.
도감 항목 458개에 판정이 새로 붙는다.

「확인 필요」 를 다시 본 일곱은 원문 저자로 동명을 가른 것이다. 여섯이 정해졌고 *Xanthiopyxis hirsuta* 는
비고만 바뀌었다.

| 이름 | 후 |
|---|---|
| *Denticula antarctica* | *Denticulopsis maccollumii* |
| *Nitzschia atlantica* | *Fragilariopsis atlantica* |
| *Thalassiosira delicatula* | *Shionodiscus gracilis* var. *expectus* |
| *Triceratium acutangulum* | *Trinacria acutangula* |
| *Triceratium nobile* | 유효 |
| *Triceratium orbiculatum* | *Sheshukovia orbiculata* |

## 반입

13:45 운영에 넣었다. 사본 `manual/DiaRUGA_20261231_134444_before-379.db` · 자기 검산 통과 · `check_db` 는 반입 전과
같다. 이번에 답이 든 296 이름의 종 쪽을 전부 열어 200 이다. 시험 1,497개 통과(브라우저 시험은 화면을 안 고쳐 안 돌렸다).
테스트 인스턴스에는 안 넣었다.

```bash
deploy/host/dbrun.sh import_taxon_names.py --src /data3/DiaRUGA/tmp/taxon_names_20261231.json
```

**이미지(`v0.52.0`)에는 2,849 짜리가 실려 있다.** 이것을 실은 판이 나가기 전에 기본 `--src` 로 돌리면 되돌아간다.

## 남은 것

- 5번의 247행 — 답이 오면 같은 파일의 다음 판으로 갈아 끼운다(누적이면 `TODO1230_ANSWERED` 만 바꾼다)
- 변종·품종 355행 — 판정표가 변종까지 짚게 고친 뒤

## 뒤에 고친 것 — *Triceratium polyeystinorum*

Schmidt 색인의 오식인데 「유효」 로 들어 있었다. 08월 조회의 비고를 보면 종 항목 없이 변종만 있는데 "유효로 간주" 한
값이다. 바른 철자를 「없음」 으로 넣어 둘이 어긋났고, 사용자가 오식이 맞다고 해서 「없음」 으로 바꿨다(`FIX`).
accepted 1,504 · absent 164. 같은 날 다시 반입했다 — `--src /data3/DiaRUGA/tmp/taxon_names_20261231b.json` ·
사본 `manual/` 의 `before-379b`.

같은 갈래의 오식 둘도 바른 철자로 이었다(사용자 결정). 둘 다 「없음」 이었다 — *Cyclotella stilorum* →
*C. stylorum*(유효) · *Triceratium condercorum* → *Sheshukovia condecora*. synonym 1,201 · absent 162.
세 번째 반입은 `--src /data3/DiaRUGA/tmp/taxon_names_20261231c.json` · 사본 `before-379c`.
