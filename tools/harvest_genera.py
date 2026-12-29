#!/usr/bin/env python3
"""도감에 나오는 속의 오늘날 목·과를 WoRMS(DiatomBase)에서 받는다 (369).

`web/viewer/assets/classification/worms_genera.json` 을 만든다 — 도감의 분류
목록을 「오늘날 분류」 로 묶을 때 화면이 읽는 것이다(`viewer/classify.py`).
**도감을 새로 반입해 속이 늘면 다시 돌린다.** 안 돌려도 화면은 돌고, 새 속은
"확인하지 않은 속" 에 놓인다.

    DIARUGA_DB=<사본> DIARUGA_DATA_ROOT=/data3/DiaRUGA python tools/harvest_genera.py

- **같은 이름의 다른 생물이 많다** (*Actinocyclus* 는 갯민숭달팽이이기도 하다).
  규조강의 기록만 본다. 규조강에 없고 규질편모조·에브리아 강이면 "규조가 아닌
  것" 으로 적고, 그 밖의 강에만 있으면 없는 것으로 친다
- 기록이 여럿이면 유효한 것, 목이 적힌 것이 먼저다
- **목·과가 빈 것은 빈 대로 적는다.** 화석속 백 남짓이 그렇다 — 채우지 않는다
- 요청은 `curl` 로 한다. 파이썬 3.14 는 사내망 인증서를 엄격 검사로 거절하고,
  검증을 끄는 것은 답이 아니다
"""
import datetime
import json
import os
import subprocess
import sys
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "web/viewer/assets/classification/worms_genera.json"
API = "https://www.marinespecies.org/rest/"
DIATOM = "Bacillariophyceae"
NOT_DIATOM = {"Dictyochophyceae", "Thecofilosea"}


def get(path):
    err = ""
    for _ in range(4):
        r = subprocess.run(["curl", "-sSfg", "-m", "90", API + path],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return json.loads(r.stdout) if r.stdout.strip() else None
        err = r.stderr
        time.sleep(3)
    raise SystemExit(f"WoRMS 가 답하지 않는다: {err}")


def batch(names):
    q = "&".join("scientificnames[]=" + urllib.parse.quote(n) for n in names)
    got = get(f"AphiaRecordsByNames?{q}&like=false&marine_only=false&extant_only=false")
    return dict(zip(names, got or [[]] * len(names)))


def pick(records):
    """그 속의 기록 하나 → `[강, 목, 과]`. 규조 쪽에 없으면 `None`."""
    genera = [r for r in records or [] if r["rank"] == "Genus"]
    mine = [r for r in genera if r["class"] == DIATOM]
    if not mine:
        mine = [r for r in genera if r["class"] in NOT_DIATOM]
    if not mine:
        return None
    r = min(mine, key=lambda r: (r["status"] != "accepted", not r["order"]))
    return r


def subclass(aphia_id):
    node = get(f"AphiaClassificationByAphiaID/{aphia_id}")
    while node:
        if node["rank"] == "Subclass":
            return node["scientificname"]
        node = node["child"]
    return ""


def main():
    sys.path.insert(0, str(ROOT / "web"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "diarugaweb.settings")
    import django
    django.setup()
    from viewer import taxa
    from viewer.models import AtlasEntry
    names = {g["genus"] for g in taxa.tree()}
    names |= {b.split()[0] for b in AtlasEntry.objects.exclude(binomial="")
              .values_list("binomial", flat=True)}
    names = sorted(names)
    parts = [names[i:i + 40] for i in range(0, len(names), 40)]
    with ThreadPoolExecutor(3) as pool:
        got = {}
        for d in pool.map(batch, parts):
            got.update(d)
        picked = {n: pick(got[n]) for n in names}
        orders = {}
        for r in picked.values():
            if r and r["order"] and r["class"] == DIATOM:
                orders.setdefault(r["order"], r["AphiaID"])
        subs = dict(zip(orders, pool.map(subclass, orders.values())))
    out = {
        "source": "WoRMS / DiatomBase (marinespecies.org)",
        "checked": datetime.date.today().isoformat(),
        "orders": dict(sorted(subs.items())),
        # 속 → [강, 목, 과]. WoRMS 의 규조 쪽에 없으면 null
        "genera": {n: r and [r["class"], r["order"] or "", r["family"] or ""]
                   for n, r in picked.items()},
    }
    lines = ",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: "
                       f"{json.dumps(v, ensure_ascii=False)}"
                       for k, v in out["genera"].items())
    head = json.dumps({k: out[k] for k in ("source", "checked", "orders")},
                      ensure_ascii=False, indent=1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(f'{head[:-2]},\n "genera": {{\n{lines}\n }}\n}}\n', encoding="utf-8")
    n = out["genera"].values()
    print(f"{len(names)}속 · 목 있음 {sum(bool(v and v[1]) for v in n)} · "
          f"목 없음 {sum(bool(v and not v[1]) for v in n)} · 없는 속 {sum(v is None for v in n)}")


if __name__ == "__main__":
    main()
