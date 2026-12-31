#!/usr/bin/env python3
"""학명 유효성 판정을 `taxon_names.json` 으로 뽑는다 — P24.

원본은 NAS 두 벌이다. **여기서는 이름을 새로 조회하지 않는다** — 사람이
브라우저로 AlgaeBase 를 이미 열어 확인한 것을 그러모을 뿐이다.

- `Diadiction/names/worms/worms_master_20260814.tsv` — 도감 1,845종의
  마스터 표(08-14~08-26, 37일치 배치). `AlgaeBase` 칼럼이 채워진 행만
  쓴다. 그 칼럼 값이 상태 문구 여섯 개(`그대로 유효`·`AlgaeBase 에
  없다`·`확인 필요`·`아직 안 찾았다`·`안 적혀 있다`·`미확인`) 중
  하나가 아니면, **그 값 자체가 새 학명이다**(이명 → 갈아탄다)
- `Diadiction/names/algaebase/paper_plates_filled_20260831.json` — 논문
  도판(P22·P23) 캡션 학명 156종을 **사람이 철자를 먼저 교정하고**
  AlgaeBase 상세 페이지의 `Status of Name` 을 읽어 채운 표(2026-08-31,
  `paper_plates_answered_20260831.md` 와 같은 자료 · `paper_plates_notes_
  20260831.md` 가 읽는 법과 결과를 정리해 뒀다). **09-18 까지 `temp/filled.json`
  이었다** — `temp/` 는 README 가 "언제든 비워도 됨" 이라 못 박은 자리라
  옮겼다(이름은 ASCII · 내용은 md5 같음). 열쇠는 **교정 전** 표기(`row[0]`) 그대로 쓴다 —
  `AtlasEntry.binomial` 도 캡션 원문을 그대로 정규화한 것이라 맞아야
  한다. `row[2]` 가 굵게 적힌 새 이름이면(철자 교정만이든 진짜 이명이든)
  `synonym` 으로 통일한다 — 검색 기능이 보기엔 "조회한 표기로는 안
  걸리고 이 이름으로 걸린다" 는 같은 동작이라 둘을 가를 필요가 없다.
  **1991 연일층군 논문에 규조가 아닌 것(규질편모조류·에브리아류) 14~20건이
  섞여 있다** — `공부노트` 가 찾아 둔 것이라 `비고` 에 그대로 남아 화면에
  보인다("규조 아님" 문구), 걸러내지는 않는다(캡션에 있는 이름이라
  `AtlasEntry` 에도 이미 들어가 있다 — TaxonName 이 그것까지 가릴 자리는
  아니다)

- `Diadiction/names/algaebase/antarctic2002_filled_20260918.json` — 남극
  논문 둘(207 · Censarek 2002 · Zielinski 2002)의 캡션 학명 중 판정이
  없던 32종을 같은 방법으로 채운 표(2026-09-18, `antarctic2002_answered_
  20260918.md`·`_notes_`·`_raw*_` 가 같은 자료). 모양이 `filled.json` 과
  같아 같은 파서로 읽는다. **둘을 손으로 잡아 둔 자리가 있다**
  (`HOLD`·`EXTRA`, 아래 주석) — 조회한 사람이 정리 노트에서 "이 판정은
  반영하지 말라" 고 한 것과, 조회 중에 함께 확인된 다른 조합이다

- `Diadiction/names/algaebase/biodatum_answered_20260918.md` — 생층서
  기준면 표(P28·208)의 이름 가운데 도감 판정이 없던 85 이름을 같은
  방법으로 채운 표(2026-09-18, `biodatum_todo_`·`biodatum_notes_` 가 같은
  자료). 이번엔 JSON 이 없고 **마크다운 표 그대로**라 `from_answered_md()`
  가 읽는다 — 칸의 뜻은 `filled.json` 과 같다(이름 · 판정 · 비고).
  비공식 이름 셋(`Actinocyclus F …`·`Nitzschia 17 …`)은 열쇠가 없어
  건너뛴다 — `parse_biodatums.split_name()` 이 `binomial` 을 비우는 것과
  같은 규칙이다(종소명이 두 글자 이하). 정리 노트가 짚은 것 하나를
  `HOLD` 에 더했다(*Actinocyclus maccollumii* — 중심규조를 깃돌말
  *Diploneis* 로 넘긴 오연결)

- `Diadiction/names/algaebase/weddell1990_answered_20260920.md` — 웨델해
  1990 논문(209)의 도판 이름 가운데 판정이 없던 18종(그중 9종은 기준면
  표에도 든다)을 같은 방법으로 채운 표(2026-09-20 · `temp/algaebase_todo_
  20260920_ANSWERED.md` 를 옮긴 것). 표가 다섯 칸이다 — `| [x] | 이름 |
  자리 | 판정 | 비고 |` — 앞의 체크와 자리 칸은 안 읽는다. *Nitzschia*
  화석종 열 가운데 아홉이 *Fragilariopsis* 로 재조합돼 있고, 넷(*lacrima*·
  *praecurta*·*cylindrica*·*pusilla*)은 *Fragilariopsis* 조합이 AlgaeBase 에
  없어 *Nitzschia* 쪽이 유효다. 2절의 원문 확인 셋은 그대로 남아 있다

- `Diadiction/names/algaebase/p38_filled_20261211.json` — P38 ODP·DSDP
  논문 도판(277~342)의 판정 없는 883종 가운데 **먼저 조회한 300종**
  (2026-12-11 · batch01~06 · 350). `paper_plates_filled` 와 같은 네 칸
  JSON 이라 `from_paper_plates()` 로 읽는다. 같은 답의 표
  (`p38_answered_20261211.md`, 체크한 300행)와 묶음 여섯(`p38_batches_
  20261211/`)이 옆에 있다. 나머지 583종은 아직 조회 전이다. 300 열쇠 모두
  도감 항목의 `binomial` 에 있고 기존 판정과 겹치는 것이 없다. 속이 바뀌는
  이명 87건 가운데 중심규조 ↔ 깃돌말 같은 오연결은 보이지 않아 `HOLD` 에
  더한 것이 없다

- `Diadiction/names/algaebase/p38_filled_20261214.json` — 위 300종을 **포함한
  누적 450종**(2026-12-14 · batch01~09 · 352). 같은 꼴이라 위 파일을 **이것으로
  갈아 끼운다**(덧붙이면 겹치는 300 열쇠가 `merge()` 에서 엇갈린다). 앞 300 가운데
  26건은 판정이 바뀌었다 — 철자 교정한 이름을 「그대로 유효」 로 적었던 것을
  굵은 교정명으로 고쳤다(*Monobranchia* → *Monobrachia*, *Pseudoeunotia
  doliolus* → *Fragilariopsis doliolus* 등). 표는 `p38_answered_20261214.md`,
  묶음 아홉은 `p38_batches_20261214/`. 12-11 파일은 기록으로 그대로 둔다

- `Diadiction/names/algaebase/p38_filled_20261228.json` — **883종 전부**의 누적본
  (2026-12-28 · batch01~18 · 367). 위 450종 파일을 이것으로 갈아 끼운다. 여기서
  처음으로 `var.`·`f.` 행이 159개 왔는데 **종 행만 읽는다**(`is_infra()`) — 열쇠가
  종 단위라 변종의 답이 종의 답을 덮는다(*Rocella gelida* 는 유효인데 var.
  *schraderi* 의 「없음」 이 앉는다). 변종까지 짚는 열쇠가 생기면 그때 싣는다

- `Diadiction/names/algaebase/todo1230_answered_20261231b.md` — 12-30 에 한 파일로
  모아 낸 739행의 **완성본**(2026-12-31 · 체크 736행 · 381). 1차 답 489행
  (`todo1230_answered_20261231.md` · 379)이 그대로 들어 있다. 갈래마다 표의 칸이 달라
  `from_todo1230()` 이 1번(종 246)·2번(철자 40)·5번(「확인 필요」 다시 본 것 254)을
  읽는다

**변종·품종은 `variants()` 가 따로 싣는다** (380) — 위 두 파일의 159 + 196행. 행에
`infra`(`var. ovata`)가 있으면 변종의 판정이고 없으면 종의 판정이다. 열쇠가
`(binomial, infra)` 라 변종의 답이 종의 답을 안 덮는다

열쇠는 `tools/harvest_worms.binomial()` 로 정규화한다 — `var.`·`sp.`
꼬리는 종 단위로 뭉뚱그려진다(예: `Actinocyclus ehrenbergii var.
tenella` → `Actinocyclus ehrenbergii`). **두 소스가 같은 binomial 을
내면**(실측 2건뿐이다, 08-31) 실제 판정이 있는 쪽(accepted/synonym)을
실패한 쪽(absent/unassessed)보다 우선하고, 둘 다 판정이 있는데 갈리면
`worms_master`(더 크고 오래 검토된 자료)를 쓰되 **엇갈렸다는 사실은
`note` 에 남긴다**(지우지 않는다 — `name_validity_log.md` 의 규칙).

사용:

    python tools/parse_taxon_names.py                 # taxon_names.json 으로 뽑는다
    python tools/parse_taxon_names.py --dry-run       # 안 쓰고 요약만 본다
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
# 변종 표기를 읽는 규칙은 뷰어와 하나다 — Django 를 안 부르는 모듈이다 (380)
sys.path.append(str(Path(__file__).resolve().parent.parent / "web"))
from harvest_worms import DIADICTION, binomial  # noqa: E402
from viewer import infra  # noqa: E402

WORMS_MASTER = DIADICTION / "names/worms/worms_master_20260814.tsv"
PAPER_FILLED = DIADICTION / "names/algaebase/paper_plates_filled_20260831.json"
PAPER_FILLED_2002 = DIADICTION / "names/algaebase/antarctic2002_filled_20260918.json"
BIODATUM_ANSWERED = DIADICTION / "names/algaebase/biodatum_answered_20260918.md"
WEDDELL_ANSWERED = DIADICTION / "names/algaebase/weddell1990_answered_20260920.md"
P38_FILLED = DIADICTION / "names/algaebase/p38_filled_20261228.json"
TODO1230_ANSWERED = DIADICTION / "names/algaebase/todo1230_answered_20261231b.md"

# **판정을 그대로 반영하지 않는 이름** — 조회한 사람이 정리 노트에서 짚었다.
# `Nitzschia denticuloides`: AlgaeBase 가 `N. amphibia f. frauenfeldii`(담수종의
# 품종)로 넘기는데, 남극 중기 마이오세 층서 지표종이 담수종 품종일 리 없다 —
# 동명이의를 잘못 이은 것으로 보인다(worms_master 도 같은 이유로 `확인 필요`
# 를 뒀다: Hustedt 판 vs Schrader 판). 원기재 확인 전까지 `unassessed` 로 둔다
# `Actinocyclus maccollumii`(기준면 표 · Cody 2008): AlgaeBase 가 `Diploneis
# mollenhaueri`(깃돌말)로 넘기는데 *Actinocyclus* 는 중심규조라 이명이 될 수
# 없다 — 같은 종류의 오연결(기준면 정리 노트 1절). 같은 종소명의 `Denticulopsis
# maccollumii` 가 2002 건에서 "확인 필요" 였고 그쪽과 같은 종일 가능성이 크다
HOLD = {
    "Nitzschia denticuloides":
        "⚠ 09-18 남극 논문 조회는 N. amphibia f. frauenfeldii 이명으로 냈으나 "
        "동명이의 오연결로 보여 반영하지 않았다(정리 노트 5절)",
    "Actinocyclus maccollumii":
        "⚠ 09-18 기준면 조회는 Diploneis mollenhaueri 이명으로 냈으나 중심규조 → "
        "깃돌말이라 오연결로 보여 반영하지 않았다(기준면 정리 노트 1절 · "
        "Denticulopsis maccollumii 와 같은 종일 가능성)",
}

# **판정은 그대로 두되 덧붙일 말** — 정리 노트가 "다음에 확인할 것" 으로 짚은 자리
REMARK = {
    "Rouxia antarctica":
        "⚠ AlgaeBase 는 종이 아니라 R. peragalloi 의 변종으로만 잡는다 — 계급은 "
        "원기재로 확인할 것(기준면 정리 노트 4절 · 남극 2002 의 R. peragalloi 와 이어진다)",
    "Shionodiscus tetraoestruppii":
        "tetraoestrupii(p 하나)의 오식 · var. 뒤가 비어 있어 reimeri 인지 원문 확인 "
        "전까지 합치지 않는다(기준면 정리 노트 2절)",
}

# **조회하다 함께 확인된 다른 조합** — 답변 표엔 없지만 `raw2.tsv` 에 판정이
# 있고 도감 항목(`AtlasEntry.binomial`)에 그 표기가 있는 것만 싣는다.
# `Nitzschia reinholdii`(1985 Plate) 는 `Fragilariopsis reinholdii` 와 같이
# `F. kanayae` 로 간다 — 종소명이 통째로 바뀌어 기계적으로는 못 잇는 자리
EXTRA = {
    "Nitzschia reinholdii": {
        "binomial": "Nitzschia reinholdii",
        "status": "synonym",
        "valid_name": "Fragilariopsis kanayae D.M.Williams & Kociolek",
        "source": "antarctic2002-raw2-20260918",
        "note": "갱신 2018 · Fragilariopsis reinholdii 와 함께 F. kanayae 로 "
                "(정리 노트 4절 · raw2.tsv)",
        "checked": "2018",
    },
}

# **앞선 자료의 판정을 사람이 바로잡은 것** — (판정, 현재 학명, 덧붙일 말)
# `Triceratium polyeystinorum`: Schmidt 색인의 오식이고 08월 조회가 종 항목이 없는데
# "유효로 간주" 했다. 바른 철자 *polycystinorum* 도 「없음」 이다 (사용자 2026-12-31 · 379)
FIX = {
    "Triceratium polyeystinorum":
        ("absent", "", "12-31 정정: 유효 → 없음 — Triceratium polycystinorum 의 오식이고 "
                   "그 철자로도 AlgaeBase 에 종 항목이 없다"),
    # 색인의 오식 둘 — 바른 철자의 판정이 12-31 에 나왔다
    "Cyclotella stilorum":
        ("synonym", "Cyclotella stylorum Brightwell",
         "12-31 정정: 없음 → 철자 교정 Cyclotella stilorum → Cyclotella stylorum"),
    "Triceratium condercorum":
        ("synonym", "Sheshukovia condecora (Ehrenberg) Glezer",
         "12-31 정정: 없음 → 철자 교정 Triceratium condercorum → "
         "Triceratium condecorum, 그 뒤 이명"),
}
OUT = Path(__file__).resolve().parent.parent / "taxon_names.json"

# worms_master 의 `AlgaeBase` 칼럼이 이 문구 중 하나면 그게 상태다.
# 그 여섯이 아니면 값 자체가 새 학명(synonym) 이다.
STATUS_WORDS = {
    "그대로 유효": "accepted",
    "AlgaeBase 에 없다": "absent",
    "확인 필요": "unassessed",
    "아직 안 찾았다": "unassessed",
    "안 적혀 있다": "unassessed",
    "미확인": "unassessed",
}

RESOLVED = {"accepted", "synonym"}


def from_worms_master() -> dict[str, dict]:
    """도감 1,845종 마스터 표를 읽는다."""
    out: dict[str, dict] = {}
    with WORMS_MASTER.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            ab = (row.get("AlgaeBase") or "").strip()
            if not ab:
                continue
            b = binomial(row["이름"]) or row["이름"].strip()
            if ab in STATUS_WORDS:
                status, valid_name = STATUS_WORDS[ab], ""
            else:
                status, valid_name = "synonym", ab
            out[b] = {
                "binomial": b,
                "status": status,
                "valid_name": valid_name,
                "source": "worms-master-20260814",
                "note": (row.get("AlgaeBase비고") or "").strip(),
                "checked": (row.get("갱신") or "").strip(),
            }
    return out


CHECKED_RE = re.compile(r"갱신\s*(\d{4})")


def _verdict(orig: str, verdict: str, note: str, source: str) -> tuple[str, dict] | None:
    """한 행(원문 표기 · 판정 · 비고) → (열쇠, 행). 열쇠를 못 뽑으면 `None`.

    **판정 문구를 읽는 규칙은 여기 하나뿐이다** — JSON(`filled.json`)도
    마크다운 표(`biodatum_answered`)도 같은 칸을 같은 뜻으로 쓴다.
    """
    b = binomial(orig)
    if b is None:
        return None
    # 비공식 이름(`Actinocyclus F …`) — 종소명이 두 글자 이하면 형태 기호다
    # (`parse_biodatums.split_name()` 과 같은 규칙). 열쇠가 될 수 없다
    if len(b.split()[1]) < 3:
        return None
    v = verdict.strip()
    if v.startswith("**") and v.endswith("**"):
        # 굵은 이름 — 철자 교정만이든 진짜 이명이든 "이 표기로는 안
        # 걸리고 이 이름으로 걸린다" 는 검색 쪽에선 같은 동작이라
        # 가르지 않는다(머리말 참고)
        status, valid_name = "synonym", v.strip("*")
        # 굵은 이름이 열쇠와 같은 종이면(`Crucidenticula kanayae var.
        # kanayae` → `C. kanayae`) 이명이 아니라 종 단위로는 유효다 —
        # 자기 자신을 가리키는 synonym 을 내면 안 된다
        if binomial(valid_name) == b:
            status, valid_name = "accepted", ""
    elif "그대로 유효" in v:
        status, valid_name = "accepted", ""
    elif "없음" in v:  # `AlgaeBase에 없음`
        status, valid_name = "absent", ""
    else:  # `확인 필요`
        status, valid_name = "unassessed", ""
    m = CHECKED_RE.search(note)
    return b, {
        "binomial": b,
        "status": status,
        "valid_name": valid_name,
        "source": source,
        "note": note.strip(),
        "checked": m.group(1) if m else "",
    }


def is_infra(orig: str) -> bool:
    return infra.read(orig)[0]


# 목록을 낼 때 이름이 잘린 것 — 도감 색인의 종소명에 키릴 글자가 섞여 있어
# (`var. euglyрћа`) 그 앞까지만 물었다. 열쇠는 색인에 적힌 대로여야 붙는다
INFRA_AS = {"Cocconeis placentula var. eugly": "var. euglyрћа"}


def variants() -> tuple[dict[tuple, dict], list[str]]:
    """변종·품종의 답 — 12-28 의 159행과 12-30 목록의 3·4번 196행 (380).

    → ({(이명법, 표기): 행}, 열쇠가 없어 못 실은 이름). `var.?` 처럼 이름이 안
    정해진 것은 짚을 수 없다. 표기만 다른 같은 이름(`v.`·`var.`)은 답이 같으면
    하나로 하고, 다르면 멈춘다."""
    rows = [(r[0], r[2], r[3], "p38-filled-20261228")
            for r in json.loads(P38_FILLED.read_text(encoding="utf-8")) if is_infra(r[0])]
    sec = ""
    for line in TODO1230_ANSWERED.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            sec = line[3:4]
        elif sec in ("3", "4") and line.startswith("| [x]"):
            _, name, _where, verdict, note = [
                c.strip() for c in line.strip().strip("|").split("|")]
            rows.append((name.strip("*"), verdict, note, "todo1230-answered-20261231"))
    out: dict[tuple, dict] = {}
    left = []
    for orig, verdict, note, source in rows:
        key = INFRA_AS.get(orig) or infra.key(orig)
        got = _verdict(orig, verdict, note, source)
        if not key or not got:
            left.append(orig)
            continue
        b, row = got
        # `_verdict` 는 종만 견준다 — 굵은 이름이 같은 종의 **다른 변종**이면
        # (`var. arcuata` → `var. arcuatus`) 유효가 아니라 고쳐 적은 이름이다
        v = verdict.strip().strip("*")
        if verdict.strip().startswith("**") and (binomial(v), infra.key(v)) != (b, key):
            row["status"], row["valid_name"] = "synonym", v
        row = {"binomial": b, "infra": key, **{k: x for k, x in row.items() if k != "binomial"}}
        prev = out.setdefault((b, key), row)
        if (prev["status"], prev["valid_name"]) != (row["status"], row["valid_name"]):
            raise SystemExit(f"같은 변종에 다른 판정: {b} {key}")
    return out, left


def from_paper_plates(path: Path = PAPER_FILLED,
                      source: str = "paper-plates-filled-20260831",
                      species_only: bool = False) -> dict[str, dict]:
    """논문 도판 캡션 학명을 사람이 철자 교정 뒤 AlgaeBase 로 채운 표를 읽는다.

    `filled.json` 은 `[캡션 원문 표기, 논문(들), 판정, 비고]` 네 칸짜리
    행이다(156종 · 남극 2002 는 32종). **열쇠는 캡션 원문 표기**(교정 전) —
    `AtlasEntry.binomial` 이 그 표기를 정규화한 것과 같아야 찾아진다.
    """
    rows = json.loads(path.read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    for orig, _papers, verdict, note in rows:
        if species_only and is_infra(orig):
            continue
        r = _verdict(orig, verdict, note, source)
        if r:
            out[r[0]] = r[1]
    return out


# `| # | 이름 | 판정 | 비고 |`(09-18 기준면) 과 `| [x] | 이름 | 자리 | 판정 |
# 비고 |`(09-20 웨델해) — 앞 칸은 번호든 체크든 안 읽고(체크 안 된 `[ ]` 행은 답이 아니라 건너뛴다), 자리 칸은 건너뛴다
MD_ROW_RE = re.compile(r"^\|\s*(?:\d+|\[x\])\s*\|(.*?)\|(.*?)\|(.*?)\|\s*$")
MD_ROW5_RE = re.compile(r"^\|\s*(?:\d+|\[x\])\s*\|(.*?)\|(?:.*?)\|(.*?)\|(.*?)\|\s*$")


def from_answered_md(path: Path = BIODATUM_ANSWERED,
                     source: str = "biodatum-answered-20260918") -> dict[str, dict]:
    """마크다운 표(`| # | *이름* | 판정 | 비고 |`)로 온 답을 읽는다 —
    `filled.json` 이 없는 판(기준면 85 이름)이다. 같은 이명법 열쇠가 여러
    행이면(변종·`s.l.`·`(plicate)` 가 종으로 뭉뚱그려진다) **판정이 있는
    행을 우선**하고, 둘 다 있으면 앞 행을 둔다(실측: 갈리는 쌍은 없다 —
    `main()` 이 세어 멈춘다)."""
    out: dict[str, dict] = {}
    clash: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = MD_ROW5_RE.match(line) or MD_ROW_RE.match(line)
        if not m:
            continue
        name, verdict, note = m.groups()
        r = _verdict(name.strip().strip("*"), verdict, note, source)
        if not r:
            continue
        b, row = r
        prev = out.get(b)
        if prev is None or (prev["status"] not in RESOLVED and row["status"] in RESOLVED):
            out[b] = row
        elif prev["status"] in RESOLVED and row["status"] in RESOLVED and (
                prev["status"], prev["valid_name"]) != (row["status"], row["valid_name"]):
            clash.append(f"{b}: {prev['status']} {prev['valid_name']} / "
                         f"{row['status']} {row['valid_name']}")
    if clash:
        raise SystemExit("같은 열쇠에 다른 판정: " + "; ".join(clash))
    return out


# **갈래 2(철자)에서 비고를 읽고 손으로 정한 것** — (판정, 현재 학명). 앞의 셋은
# 우리 목록이 거꾸로 물은 것이다: 적힌 이름이 바른 철자이고 「이것으로 보인다」 쪽이
# 도감 색인의 오식이라, 답한 사람이 체크를 풀고 비고에 답을 적었다
TODO1230_BY_NOTE = {
    "Cyclotella stylorum": ("accepted", ""),
    "Triceratium condecorum": ("synonym", "Sheshukovia condecora (Ehrenberg) Glezer"),
    "Triceratium polycystinorum": ("absent", ""),
    # 바른 철자 쪽에 판정이 없어 이번에 함께 확인했다
    "Fragilaria vaucheria": ("synonym", "Fragilaria vaucheriae (Kützing) J.B.Petersen"),
    "Fricker lewisiana": ("synonym", "Frickea lewisiana (Greville) Heiden"),
    # 동명이 있어 `C. kützingiana` 는 「확인 필요」 지만 이 철자가 나오는 원문은
    # 하나뿐이고 저자가 Thwaites 다
    "Cyclotella kutzingiana":
        ("synonym", "Pantocsekiella kuetzingiana (Thwaites) K.T.Kiss & E.Ács"),
}


def from_todo1230(known: dict[str, dict], path: Path = TODO1230_ANSWERED,
                  source: str = "todo1230-answered-20261231") -> tuple[dict, dict]:
    """12-30 목록의 답을 읽는다 → (새 이름, 「확인 필요」 를 다시 본 것).

    1·5번은 `| [x] | 이름 | 자리 | 판정 | 비고 |` 다. **2번은 `| [x] | 적힌 이름 |
    바른 이름 | 바른 이름의 판정 | 자리 | 비고 |` 라 판정을 `known` 에서 찾는다** —
    바른 이름이 유효면 그 이름으로, 이명이면 그 현재 학명으로 잇는다. 바른 이름이
    「확인 필요」 면 철자만 적고 판정은 안 낸다. 3·4번은 변종이라 안 읽는다.
    """
    new: dict[str, dict] = {}
    again: dict[str, dict] = {}
    sec = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            sec = line[3:4]
            continue
        if not re.match(r"^\|\s*\[[x ]\]\s*\|", line):
            continue
        mark, *cells = [c.strip() for c in line.strip().strip("|").split("|")]
        orig = cells[0].strip("*")
        if sec in ("1", "5") and mark == "[x]":
            name, _where, verdict, note = cells
            r = _verdict(orig, verdict, note, source)
        elif sec == "2" and (mark == "[x]" or orig in TODO1230_BY_NOTE):
            name, right, _now, _where, note = cells
            right = right.strip("*")
            if orig in TODO1230_BY_NOTE:
                status, valid_name = TODO1230_BY_NOTE[orig]
            else:
                k = known.get(binomial(right))
                if k is None or k["status"] == "absent":
                    raise SystemExit(f"바른 이름에 판정이 없다: {orig} → {right}")
                status, valid_name = {
                    "accepted": ("synonym", right),
                    "synonym": ("synonym", k["valid_name"]),
                    "unassessed": ("unassessed", ""),
                }[k["status"]]
            if mark == "[x]":
                note = f"철자 교정 {orig} → {right}" + (f" · {note}" if note else "")
            m = CHECKED_RE.search(note)
            b = binomial(orig)
            r = b, {"binomial": b, "status": status, "valid_name": valid_name,
                    "source": source, "note": note, "checked": m.group(1) if m else ""}
        else:
            continue
        if r is None or r[0] in new or r[0] in again:
            raise SystemExit(f"열쇠가 없거나 겹친다: {orig}")
        (again if sec == "5" else new)[r[0]] = r[1]
    return new, again


def merge(worms: dict[str, dict], paper: dict[str, dict]) -> dict[str, dict]:
    """겹치는 이름은 판정이 있는 쪽을 우선하고, 갈리면 worms_master 를 쓰되
    엇갈렸다는 사실을 note 에 남긴다."""
    out = dict(worms)
    for b, p in paper.items():
        w = out.get(b)
        if w is None:
            out[b] = p
            continue
        if w["status"] in RESOLVED and p["status"] in RESOLVED:
            if w["status"] == p["status"] and w["valid_name"] == p["valid_name"]:
                w["note"] = (w["note"] + " · 논문 도판 조회도 같은 판정"
                             if w["note"] else "논문 도판 조회도 같은 판정")
            else:
                w["note"] = (
                    f"{w['note']} · ⚠ 논문 도판 조회는 다른 판정"
                    f"({p['status']}"
                    f"{' → ' + p['valid_name'] if p['valid_name'] else ''})"
                ).strip(" ·")
        elif w["status"] not in RESOLVED and p["status"] in RESOLVED:
            out[b] = p  # worms_master 쪽이 못 찾았는데 논문 조회가 판정을 냈다
        # 그 반대(w 가 판정 있고 p 가 실패)는 w 를 그대로 둔다 — 위 사례
        # (var. 형태를 종 단위로 뭉뚱그려 조회가 실패한 경우)가 이 자리다
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    worms = from_worms_master()
    paper = from_paper_plates()
    merged = merge(worms, paper)
    # 남극 2002(32종) — 같은 규칙으로 얹는다. 잡아 둔 것(HOLD)은 판정 대신
    # 그 사실을 note 에 남기고, 덤으로 확인된 조합(EXTRA)은 없을 때만 더한다
    paper2 = from_paper_plates(PAPER_FILLED_2002, "antarctic2002-filled-20260918")
    for b, why in HOLD.items():
        if b in paper2:
            paper2[b]["status"], paper2[b]["valid_name"] = "unassessed", ""
            paper2[b]["note"] = (paper2[b]["note"] + " · " + why).strip(" ·")
    merged = merge(merged, paper2)
    for b, why in HOLD.items():
        # 양쪽 다 판정이 없으면 merge 가 note 를 안 건드린다 — 잡아 둔 사실은 남긴다
        if b in merged and why not in merged[b]["note"]:
            merged[b]["note"] = (merged[b]["note"] + " · " + why).strip(" ·")
    # 기준면 85 이름(09-18 저녁) — 같은 규칙. HOLD·REMARK 는 위와 같은 자리
    paper3 = from_answered_md()
    for b, why in HOLD.items():
        if b in paper3:
            paper3[b]["status"], paper3[b]["valid_name"] = "unassessed", ""
            paper3[b]["note"] = (paper3[b]["note"] + " · " + why).strip(" ·")
    for b, why in REMARK.items():
        if b in paper3 and why not in paper3[b]["note"]:
            paper3[b]["note"] = (paper3[b]["note"] + " · " + why).strip(" ·")
    merged = merge(merged, paper3)
    # 웨델해 1990 의 18종(09-20) — 같은 규칙
    paper4 = from_answered_md(WEDDELL_ANSWERED, "weddell1990-answered-20260920")
    merged = merge(merged, paper4)
    # P38 ODP·DSDP 논문 도판 883종 가운데 종 행 724(12-28 · 367 — 450 을 갈아 끼운다)
    paper5 = from_paper_plates(P38_FILLED, "p38-filled-20261228", species_only=True)
    merged = merge(merged, paper5)
    for b, row in EXTRA.items():
        merged.setdefault(b, dict(row))
    # 12-30 목록의 답(12-31 · 379·381). 앞에서 물은 적이 없는 이름만 들었으므로
    # 이미 있으면 멈춘다. 「확인 필요」 를 다시 본 것은 앞 답을 갈아 끼운다
    new6, again6 = from_todo1230(merged)
    if dup := sorted(set(new6) & set(merged)):
        raise SystemExit("이미 판정이 있는 이름: " + ", ".join(dup))
    if odd := sorted(b for b in again6 if merged.get(b, {}).get("status") != "unassessed"):
        raise SystemExit("「확인 필요」 가 아니던 이름: " + ", ".join(odd))
    merged.update(new6)
    merged.update(again6)
    for b, why in {**HOLD, **REMARK}.items():
        if b in merged and why not in merged[b]["note"]:
            merged[b]["note"] = (merged[b]["note"] + " · " + why).strip(" ·")

    for b, (status, valid_name, why) in FIX.items():
        merged[b].update(status=status, valid_name=valid_name,
                         note=(why + " · " + merged[b]["note"]).strip(" ·"))

    below, left = variants()

    from collections import Counter
    c = Counter(v["status"] for v in merged.values())
    overlap = set(worms) & set(paper)
    print(f"worms_master {len(worms)} · paper_plates {len(paper)} "
          f"· 겹침 {len(overlap)} · 남극2002 {len(paper2)} · 기준면 {len(paper3)} "
          f"· 웨델해 {len(paper4)} · P38 {len(paper5)} "
          f"· 12-30 목록 {len(new6)}+{len(again6)} "
          f"· 덤 {len(EXTRA)} · 합계 {len(merged)}")
    print("  " + " · ".join(f"{k} {v}" for k, v in c.most_common()))

    cv = Counter(v["status"] for v in below.values())
    print(f"변종·품종 {len(below)} · " + " · ".join(f"{k} {v}" for k, v in cv.most_common())
          + f" · 열쇠가 없어 뺀 것 {len(left)}: {', '.join(left)}")

    if args.dry_run:
        return 0

    OUT.write_text(json.dumps(sorted(
        [*merged.values(), *below.values()], key=lambda r: (r["binomial"], r.get("infra", ""))),
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"→ {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
