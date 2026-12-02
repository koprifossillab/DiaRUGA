# 290 Schrader 1973 북동태평양 DSDP 18 도판 — P38 B 묶음 둘째 편

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp18-19` 에서 옮겼다)

P38 B 묶음(북태평양·동해)의 **DSDP 18 ch.17**(Schrader 1973, *Cenozoic Diatoms from the
Northeast Pacific, Leg 18*). Site 173·178·181·182 의 신생대 규조이고, 새 종이 많다 —
*Denticula hyalina*·*D. dimorpha*·*Nitzschia praereinholdii*·*Thalassiothrix miocenica*·
*Stephanopyxis dimorpha* 등 스물여섯.

| | 수 |
|---|---|
| 도판 | Plate 1~26 (캡션 짝수 쪽 p.74~124 · 도판 홀수 쪽 p.75~125) |
| 캡션의 그림 · 크롭 | 636 · 636 · 이름 없는 크롭 0 |
| 도감 항목 | **180** · 자리 636 (`atlas/1973-schrader-northeastpacific.json`) |
| 손 상자 | 127 (스물세 쪽) |
| AlgaeBase 판정 없음 | 21종 → `Diadiction/names/algaebase/schrader1973_todo_20261202.md` |
| 크롭 표시 | `1973sch` (겹치는 논문 없음) |

## 캡션

머리줄(`Figures 1-11 Denticula seminae (Sem.) SIM. and KAN.`)만 옮겼다 — 시료 번호·저자는
옮기지 않는다. 표기는 이렇게 맞췄다:

- `nov. spec.` → `n. sp.`, `nov. forma` → `n. f.`, `nov. comb.` → `n. comb.`(파서가 떼는 꼴)
- `forma` → `f.`, `spec. N`·`species N` → `sp. N`, `Gen. et spec. indet.` → `Gen. et sp. indet.`
- `(type)`·`(lower valve)`·`(spore)`·`(bristle)`·`(aberrant)`·`(a typical specimen)` 은 뺐다
- **`(?)` 는 원문 자리대로 이름 뒤에 붙였다**(`Nitzschia jouseae?`). 이름 앞에 붙은 것은
  앞에 — `Thalassiosira (?) cf. oestrupii` → `?Thalassiosira cf. oestrupii`,
  `Hemiaulus (?) spec. 4` → `?Hemiaulus sp. 4`
- `Nitzschia challengeri nov. spec.(?)`(Pl.5 fig13) 은 `Nitzschia challengeri?` 로 적었다 —
  `n. sp.?` 로 두면 파서의 꼬리 떼기가 `?` 에 막혀 이름에 꼬리가 남는다

OCR 이 깬 것은 렌더해 읽었다: `turns`→*turris* · `califomica`→*californica* · `ported`→
*porteri* · `Macrora Stella`→*stella* · `iaponicum`→*japonicum* · `Mehsira`→*Melosira* ·
`sped.`(Pl.10 fig25)→`sp. 2`. **인쇄 철자는 그대로** — `praealate`(Pl.10 fig13) ·
`Actiniptychus`(Pl.22 fig11) · `suneiformis`(Pl.24 fig14) · `tesselata` 는 원문이 그렇다.

## 상자

이 논문의 도판은 빽빽하다 — 그림끼리 닿거나 겹쳐 자동 상자가 여럿을 한꺼번에 무는 일이
많았다. 붙은 상자는 `None` 으로 버리고 안의 그림을 격자 위에서 손으로 쟀다(127개).

- **Plate 18** — 일곱 상자가 전부 둘 이상을 물어 열여덟을 다 손으로 쟀다
- **Plate 17·22·24·23** — 원반·가시가 엇갈려 절반쯤 손 상자다. 23 의 1·21·26, 25·7,
  16·23 은 세로로 긴 상자 하나에 들어 있던 것을 갈랐다
- **Plate 2 의 28** — 위아래 두 장(초점을 달리한 같은 개체)을 한 상자로 묶었다
- 겹친 사각형이라 이웃 그림이 비치는 크롭이 있다(Pl.13 의 9·10, Pl.24 의 8·9 등) —
  휜 개체는 사각형으로 가를 수 없다

대조 시트는 Plate 1·5·10·11·17·18·23·24 를 눈으로 보았고 번호·이름이 다 맞았다.
나머지 열여덟 장은 상자 번호 ↔ 캡션 그림 수 대조(빠짐·남음·겹침 0)만 했다.

## 정한 것

- **권역은 `global`** — Koizumi 1973(같은 B 묶음)과 같다
- **비규조 그림은 없다** — *Chaetoceros* 의 털(`bristle`, Pl.10 fig28)도 규조라 넣었다
- `Actinocyclus ellipticus var. moronensis (?)` 는 파서가 `var. moronensis?` 를 종하 이름으로
  둔다(`unreadable` 이 아니다). 1936 Skvortzov 의 `var. koreana var. nov.?` 와 같은 동작이라
  파서를 안 고쳤다 — 고치면 다른 도감 JSON 이 바뀐다

## 남은 것

- 모을 때: devlog 번호 · `test_atlas` 수(도감 +1 · 항목 +180) · `sync_paper_plate_images`·
  `render_atlas_pages`
- AlgaeBase 21종 (`Coscinodiscus marginatus f. fossilis`·`Rhizosolenia hebetata f. hiemalis`
  는 Koizumi 1973 목록과 겹친다)
- 열여덟 장의 대조 시트를 사람이 한 번 넘겨 볼 것 — 스크래치 `p38/s73/sheets/`
