# 300 Maruyama & Shiono 2003 산리쿠 앞바다 도판 — P38 ODP 186 ch.2

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/odp-b` 에서 옮겼다)

P38 B 묶음의 **ODP 186 ch.2**(Maruyama & Shiono 2003, 일본 해구 육지 쪽 산리쿠 앞바다
ODP Site 1150·1151 중기 마이오세~플라이스토세 규조 생층서). 도판은 넷뿐인데 전부
플라이오세 *Thalassiosira trifulta* 무리(*T. bipora* · *T. praeoestrupii* ·
*T. frenguelliopsis* · *T. tetraoestrupii* · *T. exceptiuncula*)의 LM·SEM 이다.
동해가 아니라 태평양 쪽이라 권역은 `global` 이다.

| | 수 |
|---|---|
| 도판 | Plate P1~P4 (p.34·35·36 · P4 는 캡션 p.37 · 도판 p.38) |
| 캡션의 그림 · 크롭 | 33 · 33 · 이름 없는 크롭 0 |
| 도감 항목 | **7** · 자리 33 (`atlas/2003-maruyama-sanriku.json`) |
| 손 상자 | **14** (3쪽 · p.34 의 7 · p.35 의 2 · p.36 의 5) |
| 크롭 표시 | `2003mar` (겹치는 논문 없음) |
| AlgaeBase 판정 없음 | 1종 → `Diadiction/names/algaebase/maruyama2003_todo_20261202.md` |

자동 세기가 도판 쪽을 약 5로 잡았던 편이다. 실제로도 도판 쪽은 넷(p.34·35·36·38)이고,
p.21(위치도)·p.22(규조대 대비표)는 지도·표라 도판이 아니다.

## 짜임

판이 1~2 px 흰 골로만 붙은 바둑판이라 상자 검출이 줄째로 판을 합쳤다(p.34 는 2개,
p.36 은 3개). 그래서 **합쳐진 상자를 버리고(`ASSIGN` 의 `None`), 흰 골을 밝기 단면
(5 백분위 > 225)으로 찾아 잰 좌표를 손 상자로 줬다.** 쪽마다 따로 쟀다. p.36 의
아래 줄은 골이 끝내 안 잡혀 p.34 의 세 칸 경계를 썼다(폭이 같다). p.38 은 골이 넓어 문턱 245 ·
`grow` 1 로 12 판이 바로 잡혔다.

판이 붙어 있어 기본 `pad`(40 px)로는 이웃 판의 띠가 크롭 가장자리에 들어왔다. 그림
번호가 판 안에 인쇄돼 있어 잘릴 것이 없으므로 **`pad` 를 2 로 줄였다**(`PARAMS`).
크롭은 연락 시트로 전부 봤다.

## 정한 것

- **세부 확대(중심 fultoportula · 돌기 하나)도 그림마다 크롭했다** — 캡션이 번호를 따로
  준 그림이고 각각 이름이 붙는다. 같은 표본의 확대라는 것은 캡션 원문이 말한다
- **캡션의 화살표 약자(R·CF·OC·MF·OP·T)는 이름이 아니라 뺐다**
- **P4 의 1~3 `Thalassiosira cf. praeoestrupii`** 는 원문대로 `cf.` 다(`unreadable`)
- *T. bipora f. prima* 는 품종(forma)이라 파서가 `infraspecies` 로 읽는다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매겼다(298~301 · 도감 53 · 항목 4,950)
- `sync_paper_plate_images.py --only 2003_maruyama_shiono_odp186_sanriku` ·
  `render_atlas_pages.py --only 2003-maruyama-sanriku` 는 모을 때 돌린다
- AlgaeBase 1종
