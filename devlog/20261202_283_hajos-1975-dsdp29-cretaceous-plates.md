# 283 Hajós 1975 남태평양 DSDP 29 후기 백악기 도판 — P38 3단계 아홉째 편

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/dsdp29` 에서 옮겼다)

P38 A 묶음 **DSDP 29 ch.26** — Hajós, M. (with Stradner, H.) 1975, "Late Cretaceous
Archaeomonadaceae, Diatomaceae, and Silicoflagellatae from the South Pacific Ocean,
Deep Sea Drilling Project, Leg 29, Site 275". 캠벨 고원 남동쪽 Site 275 의 캄파니아절~
마스트리흐트절 규조다. **새 종이 마흔 남짓** 나오는 원기재 도판이고(*Gladius*·
*Acanthodiscus*·*Incisoria*·*Pterotheca* 등), Plate 18 부터는 TEM·SEM 미세구조 도판이다.

| | 수 |
|---|---|
| 도판 | 40 중 **규조 34** (Plate 1~13 · 18~38). 캡션은 따로 한 쪽, 도판은 다음 쪽(들) |
| 캡션의 그림 · 크롭 | **336 · 336** · 이름 없는 크롭 0 |
| 도감 항목 | **123** · 자리 336 (`atlas/1975-hajos-cretaceous.json`) |
| 손 상자 | 15 (열 쪽) |
| AlgaeBase 판정 없음 | 96종 → `Diadiction/names/algaebase/hajos1975_todo_20261202.md` |

`test_atlas` 의 수는 고치지 않았다 — 묶을 때 고친다(이 편만으로 도감 +1 · 항목 +123).

## 쪽 짜임

스캔 권(DSDP Init. Rep. 29, 97쪽). **캡션이 한 쪽에 따로 있고 도판이 그 다음 쪽에
온다.** 274(Schrader)처럼 짝수·홀수로 갈리지 않는다 — 캡션 한 쪽이 도판 둘을
설명하는 자리(p.32 → 33·34, p.43 → 44·45 …)가 열둘이라 짝수·홀수가 섞인다.
`SOURCE` 를 식으로 못 쓰고 표로 적었다. 도판 쪽은 글자가 머리말 한 줄뿐이라
`PARAMS` 없이 기본 검출로 잡고 머리말 상자를 `None` 으로 버렸다.

## 정한 것

- **규조가 아닌 도판은 뺐다** — Plate 14(Archaeomonadaceae·*Epithelion*·
  *Acanthosphaeridium*) · 15~17(규질편모조류 · 해면 골편) · 39·40
  (Archaeomonadaceae · 규질편모조류). 같은 이유로 **규조 도판 안의 그림 넷**도 뺐다 —
  Plate 27 의 1·2(*Epithelion russicum*) · Plate 37 의 5·6(*Acanthosphaeridium*).
  제목이 셋을 나란히 적은 논문이라 도감은 규조만 받는다
- **Plate 22 의 인쇄 번호는 1·2·3·4·6·7 이다**(5 가 없다). 캡션은 1~6 이다.
  캡션의 기재(5 = 격벽이 비치는 *S.* cf. *weyprechtii* 투과상, 6 = 고리 사이 삼각
  틈이 보이는 *S. megapora* 외면)를 사진과 맞춰 **인쇄 6 → 캡션 5, 인쇄 7 → 캡션 6**
  으로 놓았다
- **의문부 `?` 는 원문대로 이름 앞에 둔다** (모을 때 고쳤다). 하위 작업은 `?` 를
  이름 뒤로 옮겼었다(`Chasea bicornis ?`) — 그때의 파서는 앞의 `?` 를 속 이름에 붙였기
  때문이다. 그런데 **떨어진 뒤의 `?` 는 의심 표시로 안 읽혀** *Chasea bicornis* 와
  *Coscinodiscus lineatus* f. *fossilis* 가 확정 종·품종으로 들어갔다. 280 이 앞의 `?` 를
  `unreadable` 로 읽고 속 칸에서 `?` 를 떼게 고쳤으므로 원문 꼴로 되돌렸다 — 여덟
  자리(Plate 24·25·27·34×3·38×2). 두 자리가 `unreadable`, 나머지는 `sp.` 라 `genus_only`
- **도판 머리 학명 하나가 그림 전부에 걸리는 도판** — Plate 21(*Stephanopyxis* sp.) ·
  23(*S. turris*) · 32(*Triceratium kennetti*). 그림마다 같은 이름을 적었다
- **Plate 19 의 5** "Unidentified lid of a permanent diatom-spore" 는
  `Genus et species indet.` 로 적었다(INDET 로 속 칸이 빈다)
- **원문 오식 하나를 맞췄다** — Plate 7 의 `Rhisosolenia cretacea` 를 Plate 31 의
  `Rhizosolenia cretacea` 로. 둘이 한 항목이 된다. 반대로 Plate 4 의
  `Cladogramma jordanii` 와 Plate 20 의 `jordani` 는 **원문 그대로 두 항목**이다
  (어느 쪽이 맞는지 이 논문 안에서 못 가른다 — AlgaeBase 목록에 적었다)
- **OCR 깨짐은 렌더해 읽었다** — `anissimowü`→`anissimowii` · `grand`→`granti` ·
  `womardti`→`wornardti` · `Sceptroneispraecaducean. sp.`→`Sceptroneis praecaducea n. sp.` ·
  `ICoscinodiscus`·`IHemiaulus`·Plate 25 의 6 `1 Coscinodiscus`→`?`
- **변종·품종은 캡션에서 폈다** — `var. intermedia`·`f. fossilis`(원문 `forma fossilis`)·
  `var. brevicornis`. Plate 11 의 3·4 "Gladius pacificus n. sp. f. minor n. f." 는
  `Gladius pacificus f. minor n. f.` 로 적었다(`n. f.` 는 `ACT_TAIL` 이 안 뗀다 — 이름에 남는다)
- **아속 `(Micrampulla)` 는 원문대로 둔다** — `Pterotheca (Micrampulla) parvula` 는
  `unreadable` 로 읽힌다. `Chaetoceros (Dicladia) lorenzianus` 와 같은 처지다
- **도감 권역은 `antarctic`** — Site 275 는 남위 50° 캠벨 고원이라 남극해 쪽이다.
  P38 의 다른 남극해 편과 같이 둔다
- **doi 는 DSDP 규칙으로 짐작했다**(10.2973/dsdp.proc.29.126.1975) — 목록 TSV 의 doi 칸이
  비어 있었다

## 손 상자 15

TEM 도판(Plate 18·22·23·24·25 …)은 밝은 바탕에 옅은 조각이라 자동 상자가 그림
하나를 여럿으로 쪼개거나 놓친다. 그 자리를 그렸다 — Plate 3 의 3, 5 의 12·16,
18 의 6, 22 의 3, 23 의 3, 24 의 1·2, 25 의 2·4, 26 의 3·5, 28 의 3, 37 의 2·4.

## 대조 시트

34장을 다 보았다. 하나가 걸렸다 — Plate 29 의 1 이 왼쪽 위 귀퉁이 조각이었다. 프로브의
상자 번호 `1` 이 작은 귀퉁이 상자의 번호 `3` 에 가려 큰 상자를 1 로 잘못 읽었다.
둘을 바꿔 다시 잘랐다. 그 밖에 크롭 안의 인쇄 번호와 파일 번호가 어긋난 것 0.
`test_atlas` 는 도감 수 하나(28 != 27)로만 실패한다.

## 남은 것

- 판·반입은 사용자 복귀(12-08) 뒤 다른 편과 묶는다. `test_atlas` 수도 그때
- AlgaeBase 96종 — 백악기 화석속이라 성길 것이다
