# 278 Gombos 1983 남대서양 중기 에오세 도판 — P38 DSDP 71 ch.23

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp71` 에서 옮겼다)

P38 A 묶음 **DSDP 71 ch.23**(Gombos 1983, 포클랜드 고원 DSDP Site 512 중기 에오세
(루테티아절) 규조). 275(Ciesielski · ch.25)와 같은 권이다. *Hemiaulus vitreus* ·
*Trinacria excavata* f. *inflata* · 새 속 *Tubaformis*(*T. unicornis*)의 원기재 도판이다.

| | 수 |
|---|---|
| 도판 | Plate 1~8 (pdf p.10~17, 캡션이 도판 아래) |
| 캡션의 그림 · 크롭 | 67 · 67 · 이름 없는 크롭 0 |
| 도감 항목 | **24** · 자리 67 (`atlas/1983-gombos-eocene.json`) |
| 손 상자 | 5 (Plate 4 의 1~4 · Plate 7 의 4) |
| AlgaeBase 판정 없음 | 14종 → `Diadiction/names/algaebase/gombos1983_todo_20261202.md` |

`test_atlas` 의 수는 하루치 브랜치로 옮길 때 고친다(이 편과 ch.24 를 합쳐 27 → 29).

## 상자

디지털에 가까운 조판이라 바탕이 희고, 275 의 방식(쪽마다 캡션 첫 `Plate` 높이로 아래
여백)으로 67 중 62 가 상자 그대로 잘렸다. 손 상자 다섯은 회색 사진 타일이 맞붙은 자리다 —
Plate 4 윗줄(*Hemiaulus vitreus* 1~4)은 네 장이 붙어 상자가 조각나 전부 버리고 그렸고,
Plate 7 의 4 는 상자가 타일 왼쪽 띠를 떼어 냈다.

**상자 번호를 행·열 순서로 매겨 놓고 대조 시트로 확인했다**(스크래치패드 `autoassign.py`).
Plate 8 의 4·5 만 어긋났다 — 5 가 4 보다 위에 놓인 판이다. 고쳐 다시 잘랐다.

## 캡션

텍스트 레이어가 깨끗해 저자명만 빼고 옮겼다. `Coscinodiscus oligocenicus` 의 `s.l.` 은
원문대로 이름에 남긴다(학명 칸은 이항명만 — 파서가 그렇게 읽는다).
*Triceratium* cf. *T. russlandicum* 은 `cf.` 라 `unreadable` 로 읽힌다(기존 규칙).

## `Genus and species uncertain` 을 속 모름으로 읽는다

Plate 7·8 의 `Genus and species uncertain #1`·`#2` 는 원문이 incertae sedis 로 둔 규조다.
`INDET` 가 `Gen. et sp. indet.` · `Genus et species indet.` 만 알아서 속 `Genus` 로
읽혔다 — `(?:et|and)` · `(?:indet.|uncertain)` 으로 넓혔다. 속 칸을 비우고 `genus_only` 다.

## `n.f.`·`n.v.` 꼬리를 뗀다

*Trinacria excavata* f. *inflata* **n.f.** 의 꼬리가 종 아래 이름 칸에 `f. inflata n.f.` 로
붙었다 — 275 의 `n. subsp.` 와 같은 고장이다. `ACT_TAIL` 에 `n. v.`·`n. f.` 를 더했다
(ch.24 의 `v. hyalina n.v.` 도 같다). 화면의 `name` 은 원문 그대로다.

전체를 다시 뽑아 **다른 도감 JSON 은 한 글자도 안 바뀐 것을 확인했다**(`git status` 에
새 JSON 둘만 생긴다).

## 정한 것

- 도감 키 `1983-gombos-eocene` · 권역 남극(275 와 같은 포클랜드 고원)
- 크롭 표시는 기본값 `1983gom` 을 쓰고, 같은 해·같은 첫 저자인 ch.24 가 `CROP_TAG` 로 비킨다
- Plate 6 의 SEM 두 장(같은 개체 · 확대)은 둘 다 크롭으로 둔다

## 남은 것

- 하루치 브랜치로 옮길 때 번호 · `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages`
- 판과 반입은 사용자가 정한다(12-08)
