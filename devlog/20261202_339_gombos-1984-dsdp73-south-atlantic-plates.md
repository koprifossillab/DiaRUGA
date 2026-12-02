# 339 Gombos 1984 남대서양 중앙 도판 — P38 DSDP 73 ch.15

2026-12-02 · sclee · 브랜치 `work/20261202-sclee` (하위 작업 `p38/c-small5` 에서 옮겼다)

P38 C 묶음의 **DSDP 73 ch.15**(Gombos 1984, 남대서양 중앙 DSDP Hole 520 후기 신제3기 규조와
*Ethmodiscus rex* 연니). 권역은 `global`.

| | 수 |
|---|---|
| 도판 | Plate 1 (p.6 · 캡션이 도판 아래 같은 쪽) — Plate 2·3 은 뺐다 |
| 캡션의 그림 · 크롭 | 10 · **9** · 이름 없는 크롭 0 |
| 도감 항목 | **6** · 자리 10 (`atlas/1984-gombos-southatlantic.json`) |
| 손 상자 | 0 |
| 크롭 표시 | `1984gsa` (`CROP_TAG` — `1984gom` 은 같은 권 ch.16 1984 Gombos 케이프 분지가 쓴다) |
| AlgaeBase 판정 없음 | 0종 |

## 짜임

스캔 낱장. 흰 바탕이라 상자가 그림과 맞는다(순서만 짚었다). 연락 시트 1장을 봤다.

## 정한 것

- **Plate 2·3 은 넣지 않았다** — *Ethmodiscus rex* 조각이 쌓인 연니의 시야(퇴적물 사진)라 개체가 아니다
- **Plate 1 의 10(*Neobrunia mirabilis* 껍질 조각들의 시야)은 안 잘랐다** — `UNCROPPED` 에 이유를 적었다
  (313 Barron 1980 선례). 항목에는 자리로 남는다(크롭 없음)
- 크롭 표시를 `1984gsa` 로 비켰다 — 이 권의 다른 Gombos 편과 같은 `1984gom` 을 쓰면 크롭 이름이 섞인다

파서는 이번에 안 고쳤다.

## 남은 것

- devlog 번호·도감 수는 통합 때 매긴다
- `sync_paper_plate_images.py --only 1984_gombos_dsdp73_south_atlantic` ·
  `render_atlas_pages.py --only 1984-gombos-southatlantic` 는 모을 때 돌린다
