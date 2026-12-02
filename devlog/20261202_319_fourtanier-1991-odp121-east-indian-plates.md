# 319 Fourtanier 1991 동인도양 도판 — P38 ODP 121 ch.6

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small4` 에서 옮겼다)

P38 C 묶음의 **ODP 121 ch.6**(Fourtanier 1991, 동인도양 브로큰 리지 ODP Site 752 의 팔레오세·
에오세 규조 생층서와 분류). 새 종 둘(*Stictodiscus bipolaris* · *Anaulus fennerae*)과 새 변종
하나(*Hemiaulus peripterus* var. *longispinus*)를 기재한 장이다. 남위 31° 쯤이라 권역 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1~5 (p.13~17 · 캡션이 도판 아래 같은 쪽 · 5 는 SEM) |
| 캡션의 그림 · 크롭 | 57 · 57 · 이름 없는 크롭 0 |
| 도감 항목 | **38** · 자리 57 (`atlas/1991-fourtanier-eastindian.json`) |
| 손 상자 | 0 |
| 크롭 표시 | **`1991fpe`** (`CROP_TAG`) — 같은 권 ch.7(적도 인도양 Site 758)도 Fourtanier 1991 이라 기본 표시 `1991fou` 가 겹친다 |
| AlgaeBase 판정 없음 | 9종 → `Diadiction/names/algaebase/fourtanier1991eio_todo_20261202.md` |

## 짜임

스캔 권이지만 그림 사이에 흰 틈이 있어 기본값으로 그림마다 상자가 잡혔다 — 손 상자는 없다.
Plate 3 의 고리 꼴 *Hemiaulus* 들은 서로 끼어 놓여 사각형마다 이웃의 팔이 든다(5 의 크롭에
1 의 아래와 6 의 위가 같이 들어온다). 사각형으로는 피할 수 없어 그대로 뒀다. Plate 5(SEM)는
판 사이 틈이 좁아 기본 여백(40)이면 이웃 판 가장자리와 캡션 줄이 들어와 `pad` 를 6 으로
줄였다. 연락 시트 다섯을 다 봤다.

## 정한 것

- **OCR 이 이름 끝 `?` 를 `l` 로 읽었다** — `Hemiaulusl` · `Thalassiosiral` · `inaequilateralusl`.
  150 dpi 로 렌더해 모두 `?` 인 것을 보고 원문 자리에 붙였다: `Hemiaulus? velatus` ·
  `Hemiaulus? conicus` · `Hemiaulus? ciesielskii` · `Hemiaulus? sp. 3` · `Thalassiosira? sp. 1` ·
  `Trochosira? sp.` · `Hemiaulus inaequilateralus?`. 속 뒤의 `?` 는 파서가 속 칸에서 떼고(286)
  등급을 `unreadable` 로 둔다
- Plate 1 의 `A.` 는 OCR 이 `4.` 를 깬 것이다(렌더로 확인)
- `Triceratium cf. tesselatum Greville sensu Gombos 1976` 은 저자명만 떼고
  `sensu Gombos 1976` 을 남겼다 — `cf.` 라 `unreadable`
- `Rhizosolenia sp. aff. R. hebetata` 는 원문대로 — `genus_only` 로 읽힌다
- `Triceratium gombosii var. A` 는 꼴 표시라 AlgaeBase 목록에서 뺐다
- Plate 1 의 16(낮은·높은 초점 두 장) · Plate 2 의 12·13(같은 표본의 두 초점)은 한 그림
  번호라 한 크롭으로 뒀다

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1991_fourtanier_odp121_eastern_indian` ·
  `render_atlas_pages.py --only 1991-fourtanier-eastindian` 는 모을 때 돌린다
- 같은 권 ch.7 을 맡은 하위 작업이 기본 표시 `1991fou` 를 쓰면 이 장과 안 겹친다
