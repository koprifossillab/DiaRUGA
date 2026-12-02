# 286 Fenner 1991 팔레오세 도판 — P38 ODP 114 ch.6

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp-small-a` 에서 옮겼다)

P38 A 묶음의 **ODP 114 ch.6**(Fenner 1991, 남대서양 ODP Site 698·700·702 와 DSDP
524·214 의 팔레오세 부유 규조 분류·층서). 273(같은 권 ch.5 · 같은 저자의 플라이오세~제4기
편)의 이웃 장이다. 새 종 열하나·새 변종 하나(*Hemiaulus*? 다섯 · *H. kristoffersenii* ·
*H. nocchiae* · *Triceratium gombosii* · *Coscinodiscus cruxii* · *Grunowiella palaeocaenica*
var. *alternans* 등)의 원기재 도판이다.

| | 수 |
|---|---|
| 도판 | Plate 1~11 (pdf p.22~32, 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 152 · **151** (Plate 11 의 27 은 뺐다) · 이름 없는 크롭 0 |
| 도감 항목 · 자리 | **74** · 151 (`atlas/1991-fenner-paleocene.json`) |
| 손 상자 | **33** (8쪽 — Plate 1 은 14 개 전부, Plate 7 은 7 개) |
| 크롭 표시 | `1991fpc` (`CROP_TAG` — 273 이 `1991fen`) |
| AlgaeBase 판정 없음 | 25종 → `Diadiction/names/algaebase/fenner1991paleo_todo_20261202.md` |

## 상자가 서로를 감싼다

스캔 권(273 과 같은 150 dpi 낱장)인데, 이 편은 *Hemiaulus* 의 긴 뿔과 *Rhizosolenia* 의
긴 몸이 엇갈리고, **큰 U 자 개체 안에 작은 개체를 앉혀 놓은 판**이 많다(Plate 4·5·7·10).
상자 검출은 바깥 개체의 상자 하나로 잡거나, 엇갈린 둘을 한 덩어리로 묶었다.

- **Plate 1(p22)은 13 상자를 다 버리고 14 개를 손으로 그렸다.** 긴 개체 열 개가 서로
  걸쳐 있어 상자 짝을 맞출 수가 없었다
- **감싸인 개체는 손 상자로 따로 잘랐다**(Plate 4 의 1·6·7·8 · Plate 7 의 1~4·7~9 ·
  Plate 10 의 5·7 등). **바깥 개체의 크롭에는 안쪽 개체가 같이 들어 있다** — 사각형이라
  가를 수 없다. 크롭마다 번호 라벨이 보이게 둬서 어느 것이 그 그림인지는 읽힌다
- Plate 2 의 9 와 Plate 6 의 4 는 옅은 몸이 위아래로 갈려 손으로 이었다

대조 시트 11장을 다 봤다 — 크롭 안의 번호와 파일 번호가 어긋난 것 0.

## 캡션

텍스트 레이어(OCR)를 렌더로 대조해 옮겼다. 깨짐은 `Hemiaulusl` → `Hemiaulus?` ·
`inaequüaterus` → `inaequilaterus` · `schulzü` → `schulzii`. 저자 인용(`sensu Gombos
(1976)` · `Fenner (1977)` · `F. Harwood (1988)`)은 뺐다. `fragment`·`girdle view`·
`with resting spore` 같은 꼴 설명도 이름에 넣지 않았다.

## 정한 것

- **`Hemiaulus?` 를 원문대로 둔다.** 저자가 새 종 다섯(*beatus*·*ciesielskii*·*conicus*·
  *oonkii*·*velatus*)을 속을 의심한 채로 세웠다. 이름에 `?` 가 들면 `unreadable`
  로 읽는 기존 규칙(270)을 따른다
- **파서 고침 — 속명 뒤의 `?`.** 280 이 `?Microorbis`(속명 앞의 `?`)를 고쳤는데 뒤에
  붙은 `?` 는 못 봤다. `Hemiaulus?` 가 **속으로** 들어가 없는 속이 생겼다.
  `parse_atlas.name_fields` 가 앞뒤 `?` 를 같이 보게 했다(`strip("?")`).
  시험 `test_atlas_name_fields` 에 둘을 더했고, 고침을 빼면 둘 다 실패하는 것을 봤다
- **다시 뽑으니 다른 JSON 둘이 바뀌었다 — 같은 고장이 고쳐진 것이다.** 269(Iwai 2002)
  10곳 · 282(Hajós 1976) 1곳의 **속 칸만** `Thalassiosira?` → `Thalassiosira` 처럼 바뀌었다.
  계급·학명 칸은 그대로다(전부 `sp.`·`?` 꼴이라 이미 `genus_only`·`unreadable` 이었다).
  269 는 v0.44.2 로 운영에 들어가 있다 — 다음 반입 때 속 칸이 바로잡힌다
- **Plate 11 의 27 을 뺐다.** "Pellet consisting nearly exclusively of valves of
  *Grunowiella palaeocaenica*" — 분립(배설물 덩어리) 사진이라 낱개 그림이 아니다(279 의
  *Rocella* 시야를 뺀 것과 같다). 그 상자 안에 든 그림 22 만 손 상자로 잘랐다
- **Plate 7 의 1·2 는 캡션 짜임이 어긋나 있다** — "1, 2. *Pterotheca* sp., … Fig. 2. 900×.
  Fig. 3. *Hemiaulus inaequilaterus* var., …". 그림 3 의 번호가 `Fig.` 로 들어간 원문
  조판이다 — 1·2 를 *Pterotheca* sp., 3 을 *H. inaequilaterus* var. 로 읽었다

## 남은 것

- 하루치 브랜치로 옮길 때: devlog 번호 · `test_atlas` 수(이 편 +1 도감 · +74 항목) ·
  `sync_paper_plate_images` · `render_atlas_pages`
- AlgaeBase 25종
