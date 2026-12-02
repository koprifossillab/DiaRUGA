# 279 Gombos & Ciesielski 1983 남서대서양 에오세~마이오세 도판 — P38 DSDP 71 ch.24

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp71` 에서 옮겼다)

P38 A 묶음 **DSDP 71 ch.24**(Gombos & Ciesielski 1983, 남서대서양 DSDP Hole 511·513A
후기 에오세~전기 마이오세 규조). 같은 권 ch.23(Gombos 단독)의 다음 장이다. 새 종 여덟
(*Asterolampra gradiata* · *A. tela* · *Thalassiosira hydra* · *T. primalabiata* ·
*Rhizosolenia gravida* · *Hemiaulus taurus* 등)의 원기재 도판이다.

| | 수 |
|---|---|
| 도판 | Plate 1~25 (pdf p.27~51, 캡션이 도판 아래) · Plate 26 은 뺐다 |
| 캡션의 그림 · 크롭 | 208 · 208 · 이름 없는 크롭 0 |
| 도감 항목 | **70** · 자리 208 (`atlas/1983-gombos-oligocene.json`) |
| 손 상자 | 14 (Plate 20 아홉 전부 · Plate 23 의 2 · Plate 25 의 1·3·6·7) |
| AlgaeBase 판정 없음 | 41종 → `Diadiction/names/algaebase/gombos_ciesielski1983_todo_20261202.md` |

## 크롭 표시를 비켰다 — `1983gci`

ch.23 과 첫 저자·해가 같아 둘 다 `1983gom` 이 된다. 272(`1990gtx`)와 같은 자리다 —
`CROP_TAG` 에 이 편을 `1983gci` 로 적었다. 단독 저자인 ch.23 이 기본값을 쓴다.

## 상자

ch.23 과 같은 조판·같은 여백 방식. 208 중 194 가 상자 그대로다.

- **Plate 20 은 회색 사진 타일 일곱과 오려 붙인 그림 둘**이라 상자가 타일 안의 조각으로
  흩어졌다(상자 14 · 그림 9). 상자를 다 버리고 아홉을 그렸다
- Plate 23 의 2 는 위아래로 둘로 갈렸고, Plate 25 의 1·3·6·7 은 상자가 그림을 덜 잡았다
  (밝은 테두리 · 길게 뻗은 뿔)
- p27·p51 은 텍스트 레이어가 없어 아래 여백을 렌더에서 잰 값(0.272 · 0.252)으로 넣었다

행·열 순서로 매긴 번호를 대조 시트로 확인해 넷을 고쳤다 — Plate 8(세로로 놓인 판 —
`[1,4,2,5,6,3]`) · Plate 17 의 5·6 · Plate 21 의 3·4 · Plate 24(키 큰 그림 1 이 행 묶기를
흐렸다). 고쳐 다시 잘랐다.

## 캡션

- p27(Plate 1)·p51(Plate 25)은 렌더해 읽었다
- **Plate 14 의 "9-11. *Triceratium unguiculatum*" 은 9~12 다** — 그림이 12까지 있고 시료
  목록도 (12)까지 이어진다. 원문 오식으로 보고 12 를 같은 종에 넣었다
- Plate 13 의 9 "*Pterotheca danica* (elongate variety)" 는 꼴 이름이라 종 이름만 남겼다
  (273 의 *T. kolbei* 꼴과 같은 처리)
- Plate 15 의 4~6 은 원문이 "f. *quadrata* n.f." 만 적었다 — `Triceratium groningensis
  f. quadrata n.f.` 로 풀었다
- Plate 24 의 9 "*Pleurosigma* sp. (fragment)" 의 괄호는 뺐다
- **Plate 26 은 뺐다** — *Rocella gelida*·*R. vigilans* 가 모인 시야(×200) 두 장이라 낱개
  그림이 아니다(270 의 퇴적물 사진과 같은 처리)

## `v.` 를 변종 표시로 읽는다

이 편은 변종을 `var.` 가 아니라 `v.` 로 적는다(*Asterolampra vulgaris* **v.** *hyalina* ·
*Coscinodiscus excavatus* v. *tuberosa* · *C. bulliens* v. 1). `parse_atlas.INFRA` 가 `v.` 를
몰라 학명이 `species` 로 떨어지고 종 아래 이름이 버려졌다. `INFRA` 에 `v\.` 를 더했다 —
**그 전에는 어느 도감 JSON 이름에도 ` v. ` 가 없었다**(한국 도감·Schmidt 포함 grep).
전체를 다시 뽑아 이 편 말고는 안 바뀐 것을 확인했다.

## 정한 것

- 도감 키 `1983-gombos-oligocene` · 권역 남극(포클랜드 고원 · 275 와 같다)
- `Genus and species uncertain #1~#3` 은 ch.23 의 `INDET` 넓힘으로 속 칸이 빈다.
  두 편이 같은 꼬리표(`#1`·`#2`)를 쓰지만 서로 다른 것이다 — 도감이 달라 섞이지 않는다
- AlgaeBase 목록에서 ch.23 목록·다른 P38 목록이 이미 묻는 이름 아홉과 `v. 1` 은 뺐다

## 남은 것

- 하루치 브랜치로 옮길 때 번호 · `test_atlas` 수 · `sync_paper_plate_images` · `render_atlas_pages`
- 판과 반입은 사용자가 정한다(12-08)
