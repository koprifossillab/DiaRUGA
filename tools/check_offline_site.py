#!/usr/bin/env python3
"""오프라인 꾸러미를 검사한다 (374) — 링크가 다 있는가 · 브라우저 쪽 검색이 뷰어의
답과 같은가(`dx.js` 는 `data.py`·`taxa.py` 규칙의 두 벌이다).

    python tools/check_offline_site.py --db <굽는 데 쓴 사본> --out <꾸러미 폴더>
"""
import argparse
import html
import json
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path
from urllib.parse import unquote

import bake_offline_site as bake

LINK = re.compile(r'\s(?:href|src|action|data-compare)="([^"]*)"')
FULL = re.compile(r'\sdata-full="([^"]*)"')


def scan(p: str):
    """파일 하나의 끊긴 링크."""
    f, bad = Path(p), []
    t = f.read_text(encoding="utf-8")
    base = f.parent
    if f.suffix == ".js":                                 # 항목 조각 — 뿌리에 놓인다
        t, base = t.replace('\\"', '"'), f.parents[2]
    for u in LINK.findall(t) + FULL.findall(t):
        u = html.unescape(u)
        if re.match(r"(https?:|data:|#|\?|$)", u) or u.startswith("DXDROP"):
            continue
        if not (base / unquote(u.split("?")[0].split("#")[0])).is_file():
            bad.append(f"{f.name}: {u}")
    return bad, len(t), "/DXSITE" in t or "/DiaRUGA/" in t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--data-root", default="/data3/DiaRUGA")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    files = [str(p) for p in out.rglob("*.html")] + [str(p) for k in "ec" for p in (out / "data" / k).glob("*.js")]
    with Pool(8) as pool:
        got = pool.map(scan, files, chunksize=50)
    bad = [b for g in got for b in g[0]]
    stray = sum(g[2] for g in got)
    print(f"파일 {len(files)} · 끊긴 링크 {len(bad)} · 뷰어 주소가 남은 파일 {stray}")
    for b in bad[:20]:
        print("  ✗", b)

    bake.setup(a)
    from viewer import data, taxa
    cases = [dict(q=q, genus=g, atlas_key=k, area=ar, era=er) for q, g, k, ar, er in [
        ("Rouxia", "", [], [], []), ("curta", "", [], ["antarctic"], []), ("", "Navicula", [], [], []),
        ("Actinocyclus octonarius", "", [], [], []), ("", "", ["korean"], [], []),
        ("an", "Thalassiosira", [], ["antarctic", "natlantic"], ["Q", "N"]), ("kützing", "", [], [], []),
        ("", "Coscinodiscus", ["schmidt", "korean"], ["antarctic"], []), ("nordenski", "", [], [], []),
        ("(GRUN.)", "", [], ["korea"], ["R"]), ("zzzz", "", [], [], []), ("var. ", "", [], [], ["K"])]]
    js = """const fs=require('fs'),vm=require('vm');global.window=global;global.document={addEventListener(){}};
      global.history={replaceState(){}};global.location={search:''};
      const O=process.argv[1];for(const f of ['assets/dx.js','data/index.js','data/taxa.js'])vm.runInThisContext(fs.readFileSync(O+'/'+f,'utf8'));
      const I=DX.data.index,T=DX.data.taxa;
      console.log(JSON.stringify(JSON.parse(process.argv[2]).map(c=>{const s={q:c.q,genus:c.genus,keys:c.atlas_key,areas:c.area,eras:c.era};
        const ok=DX._scope(s.keys,s.areas,s.eras);
        return {hit:DX._find(I,s).map(i=>I.w[I.e[i][3]][0]+':'+I.e[i][0]),match:DX._match(T,s),tree:DX._tree(T,ok),sug:DX._suggest(I,c.q,ok)}})))"""
    got = json.loads(subprocess.run(["node", "-e", js, str(out), json.dumps(cases)],
                                    capture_output=True, text=True, check=True).stdout)
    wrong = 0
    for c, g in zip(cases, got):
        scope = {k: c[k] for k in ("atlas_key", "area", "era")}
        hit, off = [], 0
        while off is not None:
            r = data.atlas_search(c["q"], c["atlas_key"], c["genus"], off, area=c["area"], era=c["era"])
            hit += [x["key"] for x in r["rows"]]
            off = r["next_offset"]
        want = {
            # 이름까지 같은 줄의 앞뒤는 서버도 안 정했다 — 무엇이 걸렸는가를 본다
            "hit": sorted(hit),
            "match": [[t["name"], t["n"], t["via"]] for t in taxa.match(c["q"], c["genus"], limit=9999, **scope)["rows"]],
            "tree": [[t["genus"], [[s["epithet"], s["n"], s["old"]] for s in t["species"]]] for t in taxa.tree(**scope)],
            "sug": [[s["value"], s["atlases"], s["genus_guess"]] for s in data.atlas_suggest(c["q"], **scope)]}
        have = {**g, "hit": sorted(g["hit"]), "sug": [[s["value"], s["atlases"], s["genus_guess"]] for s in g["sug"]]}
        diff = [k for k in want if json.loads(json.dumps(want[k])) != have[k]]
        if not c["q"].isascii():
            # SQLite 는 `Ü` 의 대소문자를 못 맞춘다 — 브라우저가 더 찾는 것은 틀린 것이 아니다
            diff = [k for k in diff if k not in ("hit", "sug") or not set(map(str, want[k])) <= set(map(str, have[k]))
                    and k == "hit"]
        wrong += bool(diff)
        print(("  ✗ " if diff else "  ✓ ") + f"{c['q'] or '-'} / {c['genus'] or '-'} / {c['atlas_key'] + c['area'] + c['era']}"
              f" — 항목 {len(hit)} · 종 {len(want['match'])}{' · 다르다: ' + ','.join(diff) if diff else ''}")
    return 1 if bad or wrong or stray else 0


if __name__ == "__main__":
    sys.exit(main())
