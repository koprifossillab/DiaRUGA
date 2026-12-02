# 309 Fenner 1977 적도·남대서양 DSDP 39 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp39-01` 에서 옮겼다)

P38 C 묶음(그 밖의 바다) **DSDP 39 ch.1**(Fenner 1977, 적도·남대서양 신생대 규조
생층서). 맡을 때는 "ch.1 이라 보고서 개관 장일 수 있다" 고 했는데, 개관이 아니라
**도판 37장짜리 규조 생층서 장**이다. 이미 있는 도감(1991 Fenner 남대서양 · ODP 114)
과는 권·장이 다르다.

| | 수 |
|---|---|
| 도판 | Plate 1~37 (캡션은 짝수 쪽 pdf p.60~132, 도판은 홀수 쪽 p.61~133) |
| 캡션의 그림 · 크롭 | 570 · **578** (`a`·`b` 가 따로 잡힌 자리가 꼬리를 단다) |
| 뺀 그림 | Plate 33 의 9~12 (Archaeomonadaceae — 규조가 아니다) |
| 도감 항목 | **260** · 자리 570 (`atlas/1977-fenner-atlantic.json`) |
| 손 상자 | 50 (열일곱 쪽) |
| AlgaeBase 판정 없음 | 47종 → `Diadiction/names/algaebase/fenner1977_todo_20261202.md` |

`test_atlas` 의 수는 고치지 않았다(통합 때 맞춘다). 이 편 하나로 도감 +1 · 항목 +260.

## 권이 하나가 아니다

pdf 정보는 *Initial Reports of the DSDP, Supplement to Volumes 38, 39, 40, and 41*
이다. 그래서 제목을 `Init. Rep. DSDP Suppl. 38–41, ch.1` 로 적었다. doi 는 pdf 안에
없고 확인할 길이 없어 적지 않았다(지침: 확인한 것만).

## 상자가 그림보다 적었다

274 처럼 기본 검출로 프로브를 떴더니 37쪽 중 33쪽에서 상자가 그림보다 적었다
(Plate 10 은 그림 14 에 상자 5). 그림 사이 틈이 좁아 `grow 9` 면 이웃끼리 붙고,
작은 그림이 큰 그림의 상자 안에 들어앉아 **감싸인 상자 걷기**에 지워졌다.
`thr 200 · grow 3 · drop_nested=False` 를 이 논문의 모든 도판 쪽에 `PARAMS` 로
걸고 다시 떴다 — 상자 수가 그림 수와 거의 맞았다. **`PARAMS` 를 프로브 전에
정했다**(274 의 "나중에 더하면 상자 번호가 밀린다" 를 피했다).

그래도 붙는 자리가 남았다. 손 상자 50 은 세 갈래다.

- **겹쳐 찍은 그림** — Plate 16·17·35 처럼 원반이 서로 겹친 자리는 한 상자가
  둘·셋을 담았다. 상자를 버리고 그림마다 그렸다
- **긴 개체가 이웃을 감싼 자리** — Plate 20·25·37 의 긴 *Pyrgupyxis*·*Riedelia*
  가 이웃 그림을 상자 안에 담는다. 직사각형으로 못 가르는 자리는 이웃이 일부
  들어간 채로 둔다
- **번호만 남은 작은 상자** — 그림 번호 글자가 상자로 잡힌 것은 `None`

## 캡션

텍스트 레이어에서 그림 머리(`Figure(s) N …`)를 읽어 저자·연도를 떼고 학명만 남겼다.
렌더해 바로잡은 것:

- **OCR 이 `?` 를 깬 자리** — `gorbunowiP.` · `weissiP.` · `schulziP.` · `elegansl` ·
  `oblongal` · `Thalassiosirai` 는 원문에서 `?` 다. `gorbunowi?` 처럼 이름 끝에 붙여
  두었다(파서가 `unreadable` 로 읽는다)
- `Riedelia danger` → *claviger*(OCR)
- Plate 32 는 두 단이 섞여 21~31 이 텍스트로는 안 읽혔다 — 렌더해 하나씩 적었다
- Plate 30 의 `Figures 1.2-14`(→ 12~14 *Triceratium barbadense*)

인쇄된 그대로 둔 것: `leasareolatus`(Plate 5) · `Riedelia altar`(Plate 25 — 렌더해
보니 인쇄가 `altar` 다) · `Skelettonema` · `Stephanogonia horridus`.

## 정한 것

- **같은 논문 안의 인쇄 오식은 맞췄다** — `Cosinodiscus` → *Coscinodiscus*,
  `ploymorphus` → *polymorphus*, `kittonia` → *kittoniana*. 같은 캡션의 다른 그림이
  맞는 철자로 적혀 있는 자리만이다
- **`Liostephania stage of …`** (휴면 단계 · 속을 아는 것)은 그 속으로 적었다 —
  *Asterolampra* sp. · *Asteromphalus* sp. · *Coscinodiscus tabularis*. 속을 모르는
  것은 `Genus and species indet. (Liostephania stage)`
- **`Resting spore`** 는 `Genus and species indet. (resting spore)`,
  **`Chaetoceros spore (a)`** 는 *Chaetoceros* sp.
- `Genus and species indet. (A)`·`(1)`·`(4)` 처럼 원문 꼬리표는 이름에 남겼다 —
  파서가 indet. 으로 읽고, 같은 꼬리표끼리 한 항목이 된다
- Plate 21 의 둘째 렌즈 모양(번호 없이 12 의 U 안에 있다)은 번호 `10` 이 두 렌즈
  사이에 찍혀 있어 `10b` 로 두었다
- **파서를 하나 고쳤다** — `ACT_TAIL` 이 `n. var.` 를 못 뗐다(`v` 만 보면 `ar.` 이
  남는다). `var` 를 더했다. 전체를 다시 뽑아 다른 도감 JSON 이 하나도 안 바뀐 것을
  확인했다

## 대조 시트

37장 모두 눈으로 봤다. 크롭 안의 번호와 파일 번호가 어긋난 것 0. 이웃 그림이 크롭
가장자리에 함께 들어간 자리는 남아 있다(Plate 17 의 18 에 17 · Plate 20 의 2·3 이
서로 · Plate 37 의 17 에 18 — 긴 개체가 이웃을 감싸 직사각형으로 못 가른다).

## 남은 것

- 판과 반입은 P38 통합 때 묶는다(번호 `NNN` 도 그때)
- AlgaeBase 47종 — 새 종(*Coscinodiscus demergitus* 는 이미 목록에 있다 ·
  *Pterotheca gracillima* · *Riedelia sublevata* · *Xanthiopyxis structuralis*)과 새 변종 넷
- `Thalassiosira eccentrica var. leasareolatus` 는 인쇄 철자 그대로다 — 원기재
  (Kanaya & Koizumi 1966)의 철자를 확인할 것
