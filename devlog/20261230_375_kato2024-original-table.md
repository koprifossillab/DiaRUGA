# 375 — Kato (2024) 의 재인용 3행을 원문 표로 갈아 끼운다 (2026-12-30)

371·373 이 남긴 일이다. Kato et al. (2024, *J. Micropalaeontol.* 43, 93–119 · ODP
Site 697)은 Warnock et al. (2025) 본문을 거친 3행만 들어와 있었고 서지도 미확정이었다.
12-29 에 PaperMeister 에 올린 원문의 OCR 이 끝나(doc 22596) Table 5 를 옮겼다.

기준면 1,417 − 3 + 16 = **1,430** · 문헌 27 · 대 115(그대로) · 재인용 행 102 → 99.

## 확인한 것 — *T. lentiginosa* 3.47 Ma 는 FO 다

원문은 본문(p.108)·Table 5(p.115)·그림 8 설명에서 모두 FO 라고 적는다. **LO 로 쓴 것은
우리 표가 아니라 Warnock 본문(p.502)이다** — "The LO of Th. lentiginosa is placed at
3.47 Ma by Kato et al. (2024) and at 3.518 Ma here". 그 3.518 도 Warnock 자신의
Table 1 에는 FO 다. 373 이 재인용을 추정에서 뺀 판단이 맞았고, 그 규칙은 그대로 둔다.

## 정한 것

- **Table 5 의 규조 16건만 넣는다.** 방산충 3건은 뺐다
- **± 는 하한·상한으로 넣는다.** 원문의 ± 는 위아래 시료 사이의 간격이고, 원문도
  "3.53–3.42 Ma in this study" 처럼 범위로 읽는다
- **3행만 고치지 않고 `supersedes` 로 대신한다**(210 의 규칙). 앞 표는 안 고친다
- *Denticulopsis delicata* 의 마지막 산출(3.86 Ma)은 원문이 재동된 것으로 보아 뺐다.
  *T. inura* · *T. complicata* FO 처럼 "이보다 오래다" 로만 적은 것도 뺐다
- **대는 안 만든다.** Zielinski & Gersonde (2002) 의 구분을 그대로 썼고, 상한과 하한이
  다 정해진 것은 넷 중 둘뿐이다. 경계가 된 사건은 행의 비고에 적었다
- PM 의 사본은 앞에 표지가 한 장 붙은 ETH 판이다. 링크는 학술지 PDF 로 걸어 쪽이
  하나 적다(PM p.24 = PDF p.23 = 인쇄 115)

## 연령 추정이 달라지는 자리

원문 행이 되면서 추정(373)에도 들어간다. 백업 사본에서 비교하니 24 관찰 중 셋의 오래된
쪽 한계만 옮겼다 — 3.0 → 3.1 Ma 둘, 3.0 → 3.27 Ma 하나. *Actinocyclus actinochilus* 의
FO 가 3.25 ± 0.02 Ma 로 올라간 까닭이다. `rs23` 은 한계는
그대로고 "그 종을 빼면" 값만 3.0 → 3.27 이다.

## 확인

- Table 5 의 16건을 본문의 연령·깊이와 대조했다(PM 이 `praeurta` 로 읽은 것은
  *F. praecurta*)
- 뽑은 JSON 을 앞 판과 비교해 `kato2024` 말고 바뀐 행이 없는 것을 봤다
- 백업 사본에 두 번 반입했다 — `check_db` 는 반입 전과 같다
- 기본 시험 1,470 통과. 브라우저 시험은 안 돌렸다(화면 코드는 안 바꿨다)

원본은 NAS `Diadiction/datums/kato2024.json`, 옮긴 스크립트는
`~sclee/notes/DiaRUGA/biodatum_375/` 다. **배포한 뒤 `import_biodatums.py` 를 돌린다.**
