# 280 Gersonde & Harwood 1990 웨델해 백악기 규조 영양세포 도판 — P38 3단계

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp113` 에서 옮겼다)

P38 A 묶음의 **113 ch.25**(Gersonde & Harwood 1990, 웨델해 ODP Leg 113 Site 693
백악기 전기 — 앱트절 후기~알브절 전기 — 규조 1부: 영양세포). **새 속 12 · 새 종 22
· 새 변종 4 · 새 품종 1 의 원기재 도판**이고, 알려진 가장 오래된 보존 좋은 규조 군집이다.

| | 수 |
|---|---|
| 도판 | Plate 1~19 (pdf p.20~38, 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 206 · 206 · 이름 없는 크롭 0 |
| 도감 항목 | **30** · 자리 206 (`atlas/1990-gersonde-cretaceous.json`) |
| 손 상자 | 33 (8쪽 — Plate 2 는 12 전부, Plate 10 은 8) |
| AlgaeBase 판정 없음 | 26종 → `Diadiction/names/algaebase/gersonde1990cret_todo_20261202.md` |

`test_atlas` 의 수는 하위 작업에서 안 고쳤다(모을 때 짝 편 281 과 함께 +2 · +52).
브라우저 밖 시험 1,325 중 그 수 하나만 실패한다.

## 같은 권 셋 중 하나만 이미 있었다

P38 목록의 113 장 셋(ch.25·26·43) 가운데 **ch.43 은 209(Gersonde & Burckle 1990 웨델해
생층서, 761–789쪽)와 같은 장**이라 건너뛰었다. ch.44(272)와 이 편까지 Gersonde 1990 이
셋이 되어 크롭 표시가 또 `1990ger` 로 겹친다 — `CROP_TAG` 에 `1990gcr` 로 적었다(272 와
같은 처리).

## 설정은 272 그대로, 손 상자는 바탕에 따라

같은 스캔 권(ABBYY)이라 272 의 `PARAMS`(grow 3 · 쪽마다 아래 여백)를 그대로 썼다.
여백은 쪽마다 텍스트 레이어의 첫 `Plate` 높이로 쟀다(0.20~0.25). **프로브 전에 넣었다** —
뒤에 더하면 상자 수가 어긋난다(274).

SEM 판(검은 바탕 사각 틀)은 상자가 틀째로 깨끗이 잡혔다. 손 상자가 나온 것은 셋이다.

- **회색 바탕 광학판** — Plate 2 는 상자 하나가 도판 거의 전체를 잡았다. 다 버리고
  12개를 손으로 그렸다
- **닿은 그림** — Plate 10(1·2·3·7 과 5·6·8·9 가 두 덩어리) · Plate 19(원반 5·6 이
  겹치고 SEM 11·12 가 조각남) · Plate 4(23·24 가 나란히) · Plate 15(4·5 가 위아래로 붙음)
- **SEM 틀이 밝은 띠에서 갈린 것** — Plate 3 fig.9 · Plate 11 fig.3·7 · Plate 14 fig.2·8

손 좌표는 여백 걷은 쪽(200 dpi)에 100px 격자를 얹어 읽었다. 닿은 그림은 크롭에 이웃이
조금 들어온다 — 번호 라벨이 잘리지 않게 넓게 잡은 쪽을 골랐다.

## 캡션

텍스트 레이어가 깨끗했다. 붙어 버린 낱말(`Gladiusperfectus` · `Rhynchopyxissiphonoides`
· `Basdicostephanus`)과 Plate 18 의 `IMicroorbis` 는 렌더해 `Gladius perfectus` ·
`?Microorbis` 로 읽었다.

- *Gladius antiquus* Forti & Schulz 는 이 논문이 신기준표본을 지정한 옛 종이다 — 저자명은
  앞선 편들처럼 뺐다
- Plate 10 fig.1 은 원문이 "Kerkis pseudoseptal plate" — 종을 안 적어 `Kerkis sp.` 로 뒀다
  (fig.8·9 의 `Kerkis sp.` 와 한 항목이 된다)
- Plate 16 의 `Kreagra forfex f. serrata n. f.` 는 꼬리 그대로 — `infra` 가 `f. serrata n. f.`
  로 읽힌다(학명은 *K. forfex*)

## `?Microorbis` — 속명 앞의 물음표

`parse_atlas.name_fields` 가 `?Microorbis convexus` 를 **속 `?Microorbis` · 이명법
`?microorbis convexus`** 로 읽었다 — 없는 속과 없는 종이 하나씩 생긴다. 이름 끝의 `?`
(270)처럼 `unreadable` 로 두고 속 칸은 `?` 를 뗀 `Microorbis` 로 둔다. 표제어는 안 고친다.

- 도감 27권의 표제어 중 글자가 아닌 것으로 시작하는 이름은 이것 하나뿐이었다
- 논문 도감 전체를 다시 뽑아 **다른 JSON 이 한 글자도 안 바뀐 것**을 확인했다
- 시험 `test_atlas_name_fields` 둘 — 고침을 빼면 실패하는 것을 보았다

## 정한 것

- ch.43 은 209 와 같아 건너뛴다
- `?Microorbis convexus` 는 `unreadable` (위)
- 표제어 `Kerkis sp.` (위)

## 남은 것

- `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages` (모을 때)
- AlgaeBase 26종
