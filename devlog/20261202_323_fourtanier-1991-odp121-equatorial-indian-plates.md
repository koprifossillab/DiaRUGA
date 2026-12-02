# 323 Fourtanier 1991 적도 인도양 도판 — P38 C 묶음

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small3` 에서 옮겼다)

P38 C 묶음의 **ODP 121 ch.7**(Fourtanier 1991, 적도 인도양 ODP Site 758 규조 생층서 ·
doi:10.2973/odp.proc.sr.121.137.1991). Plate 1~4 는 올리고세·마이오세, Plate 5 는
백악기(캄파니아절 후기)다. 권역은 `global`. 이미 있는 도감과 겹치는 장이 아니다
(`Diadiction/names/algaebase/fourtanier1991eio_todo_20261202.md` 는 다른 장의 목록이라 그대로 뒀다).

| | 수 |
|---|---|
| 도판 | Plate 1~5 (pdf p.16~20 · 캡션이 도판 아래 같은 쪽) |
| 캡션의 그림 · 크롭 | 54 · **55** (Plate 2 의 5 를 `a`·`b` 로) · 이름 없는 크롭 0 |
| 도감 항목 | **48** · 자리 54 (`atlas/1991-fourtanier-indian.json`) |
| 손 상자 | **3** (Plate 3 의 1·4·5) |
| 크롭 표시 | `1991fou` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 10종 → `Diadiction/names/algaebase/fourtanier1991_todo_20261202.md` |

## 짜임

디지털 권이라 캡션은 텍스트 레이어로 읽었다. 문턱 `thr` 235 · `grow` 3, 아래 여백 0.30 으로
캡션을 걷었다. Plate 3 은 1(위 넓은 판) · 4(왼쪽 아래 긴 판) · 5(십자)가 한 상자로 붙어
손 상자 셋으로 갈랐다. 연락 시트 5장을 전부 봤고 번호가 다 맞다.

이웃이 드는 크롭(피할 수 없어 그대로 뒀다): Plate 2 의 12 에 10 이 귀퉁이로 든다(가시가 10 을
둘러 사각형으로 못 가른다) · Plate 5 의 12(휜 *Rhizosolenia*)와 13 이 서로의 상자에 걸친다 ·
Plate 3 의 4 는 키 큰 판이라 옆 여백이 넓다.

## 정한 것

- **"high and low focus" 로 한 번호에 사진이 둘인 것** — 떨어져 있으면 `a`(왼쪽)·`b`(오른쪽)로
  갈랐고(Plate 2 의 5), 맞붙어 한 상자로 잡힌 것은 한 장으로 뒀다(Plate 1 의 1 · Plate 2 의
  9·11 · Plate 3 의 8)
- **저자 뒤에 붙은 `?`**(`Cleve?` · `Greville?` · `Schrader?`)는 저자를 떼면서 이름 끝으로
  붙였다(310 과 같다) — `Cestodiscus japonicus?` · `Cestodiscus stokesianus?` ·
  `Thalassiosira spinosa?` 가 `unreadable` 로 읽힌다
- `Rossiella aff. R. symmetrica` 는 되풀이한 속 약자를 떼어 `Rossiella aff. symmetrica` 로,
  `Hemiaulus sp 2` 는 마침표를 넣었다
- 이 논문이 세운 것은 꼬리를 달아 적었다 — *Craspedodiscus elegans* var. *asymmetricus*
  `n. var.`(Plate 3 의 6·8) · *Rossiella magna* `n. comb.`

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1991_fourtanier_odp121_equatorial_indian` ·
  `render_atlas_pages.py --only 1991-fourtanier-indian` 는 모을 때 돌린다
- AlgaeBase 10종(새 변종·새 조합 포함)
