# 288 Akiba 1986 북태평양 도판 — P38 DSDP 87 ch.6

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp87-06` 에서 옮겼다)

P38 B 묶음의 **DSDP 87 ch.6**(Akiba 1986, 난카이 해곡·일본 해구 중기 마이오세~제4기 규조
생층서와 북태평양 중·고위도 규조대 NPD1~12). 새 종 아홉(*Delphineis sheshukovae* ·
*Denticulopsis praelauta* · *Kisseleviella ezoensis* · *Nitzschia umaoiensis* ·
*Thalassiosira jouseae* · *T. praenidulus* · *T. sancettae* · *T. umaoiensis* ·
*T. urahoroensis*)과 새 조합(*Delphineis simonsenii* · *Ikebea tenuis* ·
*Thalassiothrix robusta* 등)의 원기재 도판이다.

**도감에 이미 있는 `1985-akiba-yanagisawa` 와 다른 장이다** — 그쪽은 같은 권의 ch.7
(Akiba & Yanagisawa, 분대 표준종)이다. 도판·캡션이 겹치지 않아 새 도감으로 넣었다.

| | 수 |
|---|---|
| 도판 | Plate 1~30 · **30** (캡션이 도판 아래 같은 쪽 · pdf p.60~89, `n + 59`) |
| 캡션의 그림 · 크롭 | 408 · **507** · 이름 없는 크롭 0 |
| 도감 항목 | **172** · 자리 408 (`atlas/1986-akiba-northpacific.json`) |
| 손 상자 | **7** (6쪽) |
| 크롭 표시 | `1986aki` (`1985aki` 와 안 겹친다) |
| 권역 | `global` (북태평양 — 1985 Akiba & Yanagisawa 와 같다) |
| AlgaeBase 판정 없음 | 13종 → `Diadiction/names/algaebase/akiba1986_todo_20261202.md` |

## 짜임

디지털 낱장이고 캡션이 도판 아래 같은 쪽에 있다. 텍스트 레이어가 있어 캡션은 렌더
없이 옮겼고, 쪽마다 아래 여백은 텍스트 레이어의 첫 `Plate` 높이로 잡았다(275 와 같다).
위 여백 0.06 은 머리말 줄(`F. AKIBA` · `DIATOM BIOSTRATIGRAPHY`)을 걷는다.

**LM 사진이 같은 개체의 두 초점(또는 두 개체)을 나란히 붙인 그림이 대부분이다.**
상자 검출이 그 쌍을 둘로 가른 자리가 많아, 1985 처럼 **`Na`·`Nb`(왼쪽부터, 셋이면
`Nc`)로 따로 잘랐다** — 크롭이 캡션 그림 수(408)보다 99장 많은 까닭이다. 갈리지 않은
쌍은 한 장으로 남는다. 도감 자리는 `caption_lookup` 이 꼬리를 떼고 찾아 그림 하나로 센다.

## 손 상자 일곱

- **Plate 4 의 2** — 원반 쌍이 밝은 가장자리에서 조각 넷으로 갈렸다
- **Plate 5 의 5** — 아주 옅은 원반이라 상자가 안 잡혔다. 70dpi 에서 자리를 찾아
  200dpi 좌표로 옮겼다. **Plate 5 의 7** 도 조각으로 갈려 다시 감쌌다
- **Plate 6 의 5** — 가장자리 조각만 잡혔다
- **Plate 11 의 8** — 큰 확대 사진에 작은 전체 사진이 끼워진 그림이다. 둘이 따로
  잡혀 하나로 감쌌다
- **Plate 19 의 3** — 위쪽 끝이 잘린 채 잡혔다
- **Plate 27 의 18** — 오른쪽 띠가 따로 잡혔다

Rhizosolenia·Thalassiothrix 처럼 길고 휜 그림(Plate 17·18)은 상자가 이웃 그림의 끝을
같이 집는다. 겹쳐 인쇄된 것이라 앞선 편들처럼 그대로 뒀다.

## 정한 것

- **Plate 29 의 3 은 뺐다** — 도판에는 번호 `3` 의 원반이 인쇄돼 있는데 캡션이 `1.`·`2.`
  다음 `4-5.` 로 건너뛴다. 이름을 지어 붙이지 않고 `None` 으로 버렸다
- **의문부 `?` 는 원문대로 둔다** — `Thalassiosira ? sp.`(Plate 15 의 7)
- **`n. sp.`·`n. comb.` 꼬리는 원문대로** 이름에 남겼다(앞선 편들과 같다)
- **철자는 인쇄대로** — `Aulacosira granulata`(지금 통용 철자는 *Aulacoseira*).
  OCR 이 깬 글자(`manifβsta` · `Planktoniβlla` · `βccentrica` · `nordenskioeldn` ·
  `reynoldsü`)와 붙은 낱말만 고쳤다
- 형태 설명(`girdle view` · `colony` 등)과 저자명은 뺐다
- 비규조 그림은 이 편에 없다

## 파서

`parse_paper_atlas.py` 의 출처 표기가 `"akiba" in paper` 로 1985 를 가려 이 편까지
`ak85_captions.json` 에서 왔다고 적을 뻔했다. `paper.startswith("1985_akiba")` 로 좁혔다.
전부 다시 파싱해서 **다른 JSON 은 안 바뀐 것**을 확인했다.

## 남은 것

- 판과 반입은 묶어서(사용자가 12-08 에 정한다) · devlog 번호도 그때 매긴다
- `test_atlas` 의 도감 수(38 ≠ 37)는 통합 때 맞춘다
- `sync_paper_plate_images.py --only 1986_akiba_dsdp87_north_pacific` ·
  `render_atlas_pages.py --only 1986-akiba-northpacific` 는 모을 때 돌린다
- AlgaeBase 13종
