#!/usr/bin/env python3
"""Diadiction 을 **화면 그대로** 오프라인 꾸러미로 굽는다 (374 · v2).

`build_offline_atlas.py`(v1.x)는 화면을 따로 짰다 — 뷰어가 종 중심으로 바뀌면서
(368·369·372) 다시 짜야 할 것이 전부가 되어, 이번에는 **뷰어가 낸 HTML 을 그대로
담는다.** 서버가 고르고 세던 자리(검색·비교·권역 거르개)만 `offline_assets/dx.js`
가 브라우저에서 대신한다.

- 자료는 **DB 사본**에서 온다(`--db`). 운영 DB 를 가리키면 멈춘다
- 모든 링크를 `url_to_file` 한 곳이 바꾼다. 모르는 주소가 남으면 굽기가 실패한다
- 인라인 `<style>`·`<script>` 는 내용이 같으면 한 파일로 모은다(`assets/<해시>`)
- 기준면 그림은 속 × 권역 × 정렬 × 이름 가르기를 미리 그린다. 축 범위·출처
  거르기·슬라이드의 종은 서버 계산이라 뺐다 — 슬라이드는 우리 자료라 싣지도 않는다

갱신은 가끔만 한다(사용자 2026-12-29). 이미지가 이미 있으면 건너뛴다.

    python tools/bake_offline_site.py --db <사본.db> --out <자리> --version 2.0.0
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import html
import json
import multiprocessing as mp
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlencode, urlsplit

REPO = Path(__file__).resolve().parent.parent
P = "/DXSITE"                     # 찾아 바꿀 표시 — 다른 글자와 안 섞이게
CHUNK = 40                        # 항목 조각 하나에 드는 수

ap = argparse.ArgumentParser(description="Diadiction 을 오프라인 꾸러미로 굽는다")
ap.add_argument("--db", required=True, help="DB 사본 (운영 DB 는 안 된다)")
ap.add_argument("--out", required=True, help="꾸러미 폴더")
ap.add_argument("--version", required=True)
ap.add_argument("--viewer", default="", help="어느 뷰어 판의 화면인가 (예: v0.51.0)")
ap.add_argument("--data-root", default="/data3/DiaRUGA")
ap.add_argument("--jobs", type=int, default=8)
ap.add_argument("--no-images", action="store_true", help="이미지는 이미 구웠다")


def setup(args):
    db = Path(args.db).resolve()
    if str(db).startswith("/srv/"):
        sys.exit("운영 DB 를 가리킨다 — /data3/DiaRUGA/backup/ 의 사본을 복사해 쓴다")
    os.environ.update(DIARUGA_DB=str(db), DIARUGA_DATA_ROOT=args.data_root,
                      DIARUGA_SCRIPT_NAME=P, DIARUGA_DEBUG="0", IMAGE_TAG="",
                      DJANGO_SETTINGS_MODULE="diarugaweb.settings")
    sys.path[:0] = [str(REPO / "web"), str(REPO / "tools"), str(REPO / "pipeline")]
    import django
    django.setup()
    from django.conf import settings
    settings.ALLOWED_HOSTS = ["testserver"]


class Site:
    """굽는 동안 드는 것 — 포크한 일꾼이 물려받는다."""


S = Site()


# ── 주소 → 파일 ──────────────────────────────────────────────────

def fname(name: str) -> str:
    return name.replace(" ", "_")


def ranges(nums):
    out = []
    for n in nums:
        if out and out[-1][1] == n - 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ",".join(f"{a}-{b}" if a != b else str(a) for a, b in out)


def image_file(q) -> str:
    rel = q["p"][0]
    assert rel.startswith("atlas/") and rel.endswith(".png"), rel
    r = rel[6:-4] + ".jpg"
    small = "w" in q and int(q["w"][0]) <= 300 and re.search(r"/p\d+\.jpg$", r)
    return ("thumb/" if small else "img/") + quote(r)


def datum_file(genus, area="", sort="fo", split=False) -> str:
    v = ".".join(x for x in (area, "" if sort == "fo" else sort, "split" if split else "") if x)
    return f"datums/{genus}{'.' + v if v else ''}.html"


def url_to_file(url: str) -> str | None:
    """`/DXSITE/…` → 꾸러미 뿌리에서의 경로. 없는 자리면 `None`(링크를 뗀다)."""
    u = urlsplit(url)
    path, q = u.path[len(P):], parse_qs(u.query)
    tail = ("?" + u.query) if u.query else ""
    if path == "/img":
        return image_file(q)
    if path == "/atlas/":
        return ("search.html" if q.keys() & {"q", "atlas", "genus"} else "index.html") + tail
    if path == "/atlas/works/":
        return "works.html" + tail
    if path == "/atlas/compare/":
        return "compare.html" + tail
    if path == "/atlas/datums/":
        if "from" in q or "to" in q:
            return None                                   # 축 범위 좁히기는 서버가 한다
        if "genus" in q:
            g = q["genus"][0]
            return datum_file(g) if g in S.datum_genera else None
        if "q" in q:
            n = q["q"][0]
            if n not in S.datum_names:
                return None
            return f"datums/q/{quote(fname(n))}.html"
        return "datums/index.html"
    m = re.fullmatch(r"/atlas/taxon/([^/]+)/", path)
    if m:
        name = unquote(m[1]).replace("_", " ")
        if " " not in name:
            return f"taxon/{quote(name)}.html" if name in S.genera else None
        cur = S.resolve(name)
        if cur not in S.species:
            return None
        src = q.get("from", [name if cur != name else ""])[0]
        return f"taxon/{quote(fname(cur))}.html" + (f"?{urlencode({'from': src})}" if src else "")
    m = re.fullmatch(r"/atlas/([\w-]+)/([\w-]+)/", path)
    if m:
        off = int(q.get("offset", ["0"])[0])
        assert m[1] in S.pages and m[2] in S.pages[m[1]], url
        return f"plates/{m[1]}/{m[2]}/index{'-%d' % off if off else ''}.html"
    m = re.fullmatch(r"/atlas/([\w-]+)/([\w-]+)/(\d+)/", path)
    if m:
        if int(m[3]) not in S.pages.get(m[1], {}).get(m[2], ()):
            return None                                   # 안 구운 쪽 — 서버에서는 404 다
        return f"plates/{m[1]}/{m[2]}/{m[3]}{'s' if q.get('spread') == ['1'] else ''}.html"
    raise ValueError(f"모르는 주소: {url}")


# ── HTML 고치기 ──────────────────────────────────────────────────

ATTR = re.compile(r'\s(href|src|action|value|data-full|data-compare)="(' + P + r'[^"]*)"')
JS_SUB = [
    # (뷰어의 글자, 바꿀 글자) — 뷰어가 바뀌어 하나도 안 걸리면 끝의 검사가 잡는다
    (f"'{P}/api/atlas/taxa'", "'api:taxa'"),
    (f"'{P}/api/atlas/classes'", "'api:classes'"),
    (f"'{P}/api/atlas/species'", "'api:species'"),
    (f"'{P}/api/atlas/suggest?q='", "'api:suggest?q='"),
    (f'"{P}/api/atlas/suggest"', "'api:suggest'"),
    (f"'{P}/atlas/taxon/NAME/'", "DX.root + 'taxon/NAME.html'"),
    ("IMG + '?p=' + encodeURIComponent(rel) + '&w=360'", "DX.img(rel, 360)"),
    ("IMG + '?p=' + encodeURIComponent(rel) + '&w=420'", "DX.img(rel, 420)"),
    (f"IMG = '{P}/img', ", ""), (f'var IMG = "{P}/img";', ""),
    (f"'{P}/'.replace(/\\/$/, '')", "''"),
    ("fetch(", "DX.fetch("),
]


def asset(text: str, ext: str) -> str:
    text = text.strip("\n")
    name = hashlib.sha256(text.encode()).hexdigest()[:12] + ext
    p = S.out / "assets" / name
    if not p.exists():
        tmp = p.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(p)
    return name


def links(h: str, up: str) -> str:
    def one(m):
        got = url_to_file(html.unescape(m[2]))
        if got is None:
            S.dropped[m[2].split("?")[0] if "from=" in m[2] else m[2]] += 1
            return ""
        return f' {m[1]}="{html.escape(up + got)}"'
    return ATTR.sub(one, h)


def convert(h: str, up: str, extra: str = "") -> str:
    """뷰어가 낸 한 화면 → 파일 하나."""
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    h = h.replace("원본 PNG", "원본 그림")                # 꾸러미에는 JPEG 로 들어 있다
    h = re.sub(r'<div id="splash".*?</div>', "", h, flags=re.S)
    h, n = re.subn(r'<a class="toviewer".*?</a>',
                   f'<span class="toviewer">오프라인 v{S.version} · {S.date}</span>', h, flags=re.S)
    assert n == 1, "머리줄이 달라졌다"

    def script(m):
        t = m[2]
        if "splash" in t:
            return ""
        local = ""
        g = re.search(r"var GO = (\{.*?\n  \});", t, re.S)
        if g:                                             # 쪽마다 다른 것은 떼어 둔다
            go = {k: (up + url_to_file(v) if v else None) for k, v in
                  re.findall(r'(\w+): (?:"([^"]*)"|null)', g[1])}
            local = f"<script>window.DXGO={json.dumps(go)}</script>"
            t = t.replace(g[0], "var GO = window.DXGO;")
        g = re.search(r"var rows = \[\];", t)
        if g:
            t = t.replace(g[0], "var rows = window.DXROWS || [];")
        t = re.sub(r"var SCOPE = \{.*?\n  \};", "var SCOPE = DX.scope;", t, flags=re.S)
        for a, b in JS_SUB:
            t = t.replace(a, b)
        assert P not in t, "스크립트에 모르는 주소: " + re.search(".{60}" + P + ".{60}", t, re.S)[0]
        return local + f'<script src="{up}assets/{asset(t, ".js")}"></script>'

    h = re.sub(r"<script\b([^>]*)>(.*?)</script>", script, h, flags=re.S)
    h = re.sub(r"<style\b[^>]*>(.*?)</style>",
               lambda m: f'<link rel="stylesheet" href="{up}assets/{asset(m[1], ".css")}">', h, flags=re.S)
    h = links(h, up)
    # 찾는 칸 둘은 늘 검색 화면으로 간다
    h = h.replace(f'action="{up}index.html"', f'action="{up}search.html"')
    head = f'<script>window.DXR="{up}"</script><script src="{up}assets/dx.js"></script>{extra}'
    h, n = re.subn(r"<head>", "<head>" + head, h, count=1)
    assert n == 1
    assert P not in h, "모르는 주소: " + re.search(".{80}" + P + ".{80}", h, re.S)[0]
    return re.sub(r"\n\s*\n+", "\n", h)


def once(h: str, pat: str, new: str) -> str:
    h, n = re.subn(pat, lambda m: new, h, count=1, flags=re.S)
    assert n == 1, f"화면이 달라졌다 — 못 찾았다: {pat}"
    return h


def get(url: str) -> str:
    from django.test import Client
    r = Client().get(url)
    assert r.status_code == 200, f"{r.status_code} {url}"
    return r.content.decode()


def save(rel: str, text: str) -> None:
    p = S.out / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


# ── 화면 ─────────────────────────────────────────────────────────

def bake_plain(url, rel):
    h = get(url)
    up = "../" * rel.count("/")
    m = re.fullmatch(r"plates/([\w-]+)/([\w-]+)/.*", rel)
    if m:                                                 # 쪽 번호로 가는 칸
        at = f' data-dxv="{m[1]}/{m[2]}" data-dxn="{ranges(S.pages[m[1]][m[2]])}"'
        h, n = re.subn(r'<form class="(jump|ajump)"', lambda x: x[0] + at, h)
        assert n >= 1, rel
        h = h.replace('action="."', "")
    save(rel, convert(h, up))


def bake_datum(url, rel, cur):
    h = get(url)
    up = "../" * rel.count("/")
    ctl = """<form class="bdq" id="dxbd">
      <select name="genus" aria-label="속"></select>
      <select name="area" aria-label="권역"><option value="">권역 전부</option>%s</select>
      <select name="sort" aria-label="정렬">%s</select>
      <label title="같은 종을 한 열로 합치지 않고 논문에 적힌 이름마다 열을 둔다"><input type="checkbox" name="split"> 논문 이름대로 가르기</label>
      <input type="text" name="name" list="dxbdn" placeholder="이름으로 찾는다 (예: Thalassiosira kolbei)" aria-label="이름으로 찾는다" autocomplete="off">
      <datalist id="dxbdn"></datalist></form>
      <script>DX.datums(%s)</script>""" % (
        "".join(f'<option value="{k}">{v}</option>' for k, v in S.bd_areas),
        "".join(f'<option value="{k}">{v}</option>' for k, v in S.bd_sorts),
        json.dumps(cur, ensure_ascii=False))
    h = once(h, r'<form class="bdq".*?</form>', "@@CTL@@")
    h = once(h, r'<details class="bdrefs bdgen".*?</details>', "")
    h = once(h, r'<details class="bdrefs">\s*<summary>출처로 거른다.*?</details>', "")
    h = re.sub(r'<details class="bdrefs bdsp".*?</details>', "", h, flags=re.S)
    h = h.replace(" · 왼쪽 기둥의 띠를 누르면 그 범위로 좁힌다", "")
    h = h.replace("속을 고르거나 이름을 넣으면(또는 슬라이드를 고르면)", "속을 고르거나 이름을 넣으면")
    out = convert(h, up, f'<script src="{up}data/datums.js"></script>')
    save(rel, out.replace("@@CTL@@", ctl))


def bake_entries(kind, no):
    """항목 조각 — 검색의 줄·칸, 비교의 칸."""
    from django.template.loader import render_to_string
    from viewer import data
    from viewer.models import AtlasEntry
    ids = S.entry_ids[no * CHUNK:(no + 1) * CHUNK]
    if kind == "e":
        by = {e.id: e for e in data._atlas_entry_qs().filter(id__in=ids)}
        rows = data._atlas_rows([by[i] for i in ids])
        page = render_to_string("viewer/atlas.html", {
            "searched": True, "rows": rows, "total": len(rows), "taxa": None})
        cards = page.split('<div class="agrid">', 1)[1].split('<div class="acard"')[1:]
        cards[-1] = cards[-1].rsplit("</label>", 1)[0] + "</label>\n    </div>"
        assert len(cards) == len(rows)
        out = []
        for r, c in zip(rows, cards):
            a = render_to_string("viewer/_atlasentry.html", {"r": r})
            out.append([squeeze(links(a, "")), squeeze(links('<div class="acard"' + c, ""))])
    else:
        from django.test import Client
        out = []
        names = dict(AtlasEntry.objects.filter(id__in=ids).values_list("id", "name"))
        keys = dict(AtlasEntry.objects.filter(id__in=ids).values_list("id", "atlas__key"))
        for i in ids:
            h = Client().get("/atlas/compare/", {"e": f"{keys[i]}:{names[i]}"}).content.decode()
            t = h.split('<table class="cmp"', 1)[1].split("</table>", 1)[0]
            th = re.search(r'<thead><tr>\s*(<th .*?</th>)\s*</tr></thead>', t, re.S)[1]
            th = th.replace(f'href="{P}/atlas/compare/"', 'href="DXDROP"').replace('href=""', 'href="DXDROP"')
            assert "DXDROP" in th, th
            sec = {}
            for en, ko, td in re.findall(
                    r'<tr class="sec"><th colspan="1" data-en="([^"]*)">([^<]*)</th></tr>\s*'
                    r'<tr><td>(.*?)</td></tr>', t, re.S):
                sec[html.unescape(en)] = squeeze(links(td, ""))
            assert "Figures" in sec and len(sec) == t.count('class="sec"'), names[i]
            out.append({"head": squeeze(links(th, "")), "sec": sec})
    text = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    assert P not in text
    save(f"data/{kind}/{no}.js", f'DX.put("{kind}/{no}",{text});')


def squeeze(h: str) -> str:
    return re.sub(r"\s*\n\s*", " ", re.sub(r"<!--.*?-->", "", h, flags=re.S)).strip()


def bake_search():
    """검색 화면의 뼈대 — 결과 자리만 비운다."""
    h = get("/atlas/?q=Navicula")
    a, b = h.split('<div class="pager">', 1)
    # 첫 pager 부터 미리보기 조각 앞까지를 새로 놓는다
    keep = re.search(r'(<div class="atray".*?</div>)\s*(<div id="aresults".*?</script>)', b, re.S)
    tail = b[b.index('<div class="apreview"'):] if '<div class="apreview"' in b else None
    btns = re.search(r'<span class="aviewbtns">.*?</span>', b, re.S)
    empty = get("/atlas/?q=zzzzqqq")
    none = re.search(r'<p class="warn"><span data-en="No matches\. ">.*?</p>', empty, re.S)[0]
    style = re.search(r"<style>(?:(?!</style>).)*\.apreview.*?</style>\s*(?=<div class=\"apreview\")", b, re.S)
    assert keep and tail and btns
    mid = f"""<div class="pager"><span class="dim" id="dxcount"></span><span class="dxnavs"></span>{btns[0]}</div>
      {keep[1]}
      {keep[2]}
      <div class="alist"></div><div class="agrid"></div></div>
      <div id="dxnone" hidden>{none}</div><div class="pager dxnavs"></div>@@GO@@"""
    a = re.sub(r'<section class="dxhits">.*?</section>', "", a, flags=re.S)
    a = blank(a)
    # 종 목록은 폼 아래·칩 위다
    a = a.replace('<div class="atlaschips">', '<div id="dxhits"></div><div class="atlaschips">', 1)
    a = once(a, r'<a class="chip" href="[^"]*" data-en="Clear">', '<a class="chip" id="dxclear" data-en="Clear">')
    # 폼 뒤의 자동완성 스크립트가 거르개를 읽는다
    h = convert(a + mid + (style[0] if style else "") + tail, "",
                '<script src="data/index.js"></script><script src="data/taxa.js"></script>'
                '<script>DX.scope={atlas:[],area:[],era:[]}</script>')
    save("search.html", h.replace("@@GO@@", "<script>DX.search()</script>"))


def blank(h: str) -> str:
    """폼의 속 목록·숨은 칸과 칩을 비운다 — 브라우저가 채운다."""
    h = once(h, r'(?<=onchange="this.form.submit\(\)">).*?(?=</select>)', "")
    h = h.replace('value="Navicula"', 'value=""')
    return re.sub(r'<div class="atlaschips">.*?</div>', '<div class="atlaschips"></div>', h, flags=re.S)


def bake_works():
    h = blank(get("/atlas/works/"))
    h = convert(h, "", '<script src="data/index.js"></script>'
                       '<script>DX.scope={atlas:[],area:[],era:[]}</script>')
    i = h.rindex("</details>") + len("</details>")
    save("works.html", h[:i] + '<p class="warn" id="dxnowork" hidden>이 권역·시대에 도감이 없습니다.</p>'
                               "<script>DX.works()</script>" + h[i:])


def bake_compare():
    h = get("/atlas/compare/")
    h = once(h, r"</b> · 0종", '</b> · <span id="dxcmpn">0</span>종')
    m = re.search(r'<p class="warn"><span data-en="Nothing to compare.*?</p>', h, re.S)
    h = h.replace(m[0], f'<div id="dxcmpbox">{m[0]}</div>@@GO@@')
    h = convert(h, "", '<script src="data/index.js"></script>')
    save("compare.html", h.replace("@@GO@@", "<script>DX.compare()</script>"))


def bake_home():
    h = get("/atlas/")
    h = once(h, r"</a></span></div>\s*<div class=\"hmq\">",
             f'</a> · 오프라인 v{S.version}{" (뷰어 " + S.viewer + ")" if S.viewer else ""} · {S.date} 자료</span></div>'
             '<div class="hmq">')
    save("index.html", convert(h, ""))


def bake_data():
    from viewer import atlas as am, data, taxa, views
    from viewer.models import AtlasEntry, TaxonName
    put = lambda k, v: save(f"data/{k}.js", f'DX.put("{k}",' + json.dumps(  # noqa: E731
        v, ensure_ascii=False, separators=(",", ":")) + ");")
    put("species", taxa.grid())
    put("classes", taxa.classes())
    books = data.atlas_list()
    works = [[b["key"], am.area_of(b["key"]), am.profile_of(b["key"]).get("period", "")] for b in books]
    by: dict[str, list] = {}
    for i, b in enumerate(books):
        for g in taxa.tree(atlas_key=[b["key"]]):
            for s in g["species"]:
                by.setdefault(f"{g['genus']} {s['epithet']}", []).append([i, s["n"], s["old"]])
    put("taxa", {"w": works, "s": sorted(by.items())})
    at = {b["key"]: i for i, b in enumerate(books)}
    rows = list(AtlasEntry.objects.order_by("binomial", "name", "id").values_list(
        "id", "name", "binomial", "genus", "atlas__key", "genus_guess", "seq"))
    assert [r[0] for r in rows] == S.entry_ids
    syn: dict[str, list] = {}
    for n, v in TaxonName.objects.filter(status="synonym", infra="").values_list("binomial", "valid_name"):
        syn.setdefault((v or "").lower(), []).append(n)
    secs = re.findall(r'<tr class="sec"><th [^>]*data-en="([^"]*)">([^<]*)<',
                      (REPO / "web/viewer/templates/viewer/atlas_compare.html").read_text(encoding="utf-8"))
    assert len(secs) >= 9
    put("index", {
        "per": CHUNK, "page": data.ATLAS_PER_PAGE, "w": works, "sec": secs,
        "b": [{"key": b["key"], "short": b["short"], "title": b["title"], "count": b["count"],
               "area": am.area_of(b["key"]), "book": int(b["key"] in views._BOOK_ATLAS_CODES)} for b in books],
        "p": [[k, a, p] for k, (a, _d, p, _g) in am.PROFILE.items()],
        "areas": am.AREAS, "eras": am.PERIODS, "syn": syn, "nd": data.biodatum_counts_by_genus(),
        "e": [[n, b, g, at[k], int(bool(gg)), s] for _, n, b, g, k, gg, s in rows]})
    put("datums", {"genera": [[g, n, sorted(S.datum_areas[g])] for g, n in S.datum_genera.items()],
                   "names": sorted(S.datum_names)})


README = """Diadiction 오프라인 v{v}  ({date} 자료 · 뷰어 {viewer} 화면)

여는 법
  1. zip 을 통째로 푼다. 압축 안에서 바로 열면 그림이 안 나온다.
  2. index.html 을 크롬이나 엣지로 연다. 서버도 인터넷도 필요 없다.

온라인판과 다른 점
  - 그림은 JPEG 다. 해상도는 그대로다.
  - 기준면 그림에서 속 하나씩 본다. 축 범위 · 출처로 거르기 · 종 숨기기 ·
    슬라이드의 종 · 연령 추정은 없다.
  - 참고문헌의 바깥 링크는 인터넷이 있어야 열린다.

이 날짜 뒤에 고친 자료는 들어 있지 않다.
"""


# ── 굽기 ─────────────────────────────────────────────────────────

def prepare(args):
    import build_offline_atlas as old
    from viewer import biodatum as bd, data, taxa
    from viewer.models import AtlasEntry, Biodatum
    S.out = Path(args.out)
    S.version, S.viewer = args.version, args.viewer
    S.date = datetime.now().strftime("%Y-%m-%d")
    S.dropped = collections.Counter()
    (S.out / "assets").mkdir(parents=True, exist_ok=True)
    S.pages = old.scan_pages(Path(args.data_root) / "atlas")
    syn = taxa._synonyms()
    S.resolve = lambda n: taxa._resolve(n, syn)
    tree = taxa.tree()
    S.genera = {g["genus"] for g in tree}
    S.species = {f"{g['genus']} {s['epithet']}" for g in tree for s in g["species"]}
    names = set(Biodatum.objects.exclude(binomial="").values_list("binomial", flat=True).distinct())
    # 도감에는 없고 기준면에만 있는 종도 쪽이 있다
    S.species |= {c for c in map(S.resolve, names) if c not in S.species and taxa.page(c)}
    S.genera |= {s.split()[0] for s in S.species if taxa.genus_page(s.split()[0])}
    S.datum_names = names | {c for c in map(S.resolve, names)}
    S.datum_genera = {g["genus"]: g["n"] for g in data.biodatum_genera([a for a, _ in bd.AREAS])}
    S.datum_areas = {g: [a for a, _ in bd.AREAS if g in {x["genus"] for x in data.biodatum_genera([a])}]
                     for g in S.datum_genera}
    S.bd_areas, S.bd_sorts = bd.AREAS, data.BIODATUM_SORTS
    S.entry_ids = list(AtlasEntry.objects.order_by("binomial", "name", "id").values_list("id", flat=True))


def jobs():
    from viewer import atlas as am
    for n in S.species | S.genera:
        yield bake_plain, f"/atlas/taxon/{quote(fname(n))}/", f"taxon/{fname(n)}.html"
    for a, vols in S.pages.items():
        for v, nums in vols.items():
            off = 0
            while off is not None:
                yield bake_plain, f"/atlas/{a}/{v}/?offset={off}", f"plates/{a}/{v}/index{'-%d' % off if off else ''}.html"
                off = am.volume(a, v, off)["next_offset"]
            for n in nums:
                yield bake_plain, f"/atlas/{a}/{v}/{n}/", f"plates/{a}/{v}/{n}.html"
                yield bake_plain, f"/atlas/{a}/{v}/{n}/?spread=1", f"plates/{a}/{v}/{n}s.html"
    yield bake_datum, "/atlas/datums/", "datums/index.html", {}
    for g in S.datum_genera:
        for area in ("", *S.datum_areas[g]):
            for sort, _ in S.bd_sorts:
                for split in (False, True):
                    q = [("f", "1"), ("genus", g), ("sort", sort)]
                    q += [("area", a) for a, _ in S.bd_areas if not area or a == area]
                    q += [("split", "1")] if split else []
                    yield (bake_datum, "/atlas/datums/?" + urlencode(q), datum_file(g, area, sort, split),
                           {"genus": g, "area": area, "sort": sort, "split": split})
    for n in S.datum_names:
        yield bake_datum, "/atlas/datums/?" + urlencode({"q": n}), f"datums/q/{fname(n)}.html", {}
    for no in range((len(S.entry_ids) + CHUNK - 1) // CHUNK):
        yield bake_entries, "e", no
        yield bake_entries, "c", no
    for f in (bake_data, bake_search, bake_works, bake_compare, bake_home):
        yield (f,)


def run(job):
    f, *a = job
    S.dropped.clear()
    try:
        f(*a)
        return None, dict(S.dropped)
    except Exception as e:  # noqa: BLE001 — 하나가 죽어도 나머지를 다 보고 말한다
        return f"{f.__name__} {a}: {type(e).__name__}: {e}", {}


def main():
    args = ap.parse_args()
    setup(args)
    prepare(args)
    from django.db import connections
    from django.utils import translation  # noqa: F401 — 포크 전에 읽어 둔다
    (S.out / "assets/dx.js").write_bytes((REPO / "tools/offline_assets/dx.js").read_bytes())
    todo = list(jobs())
    connections.close_all()
    print(f"화면·자료 {len(todo)}개", flush=True)
    t0, bad, dropped = time.time(), [], collections.Counter()
    with mp.get_context("fork").Pool(args.jobs) as pool:
        for n, (e, d) in enumerate(pool.imap_unordered(run, todo, chunksize=8), 1):
            dropped.update(d)
            if e:
                bad.append(e)
            if n % 2000 == 0:
                print(f"  {n} · {time.time() - t0:.0f}초 · 실패 {len(bad)}", flush=True)
    print(f"끝 {time.time() - t0:.0f}초 · 실패 {len(bad)}")
    for e in bad[:12]:
        print("  ✗", e[:400])
    print(f"뗀 링크 {sum(dropped.values())} · {len(dropped)}가지")
    for k, v in dropped.most_common(12):
        print("  ", v, k)
    save("읽어보기.txt", README.format(v=args.version, viewer=args.viewer, date=S.date).replace("\n", "\r\n"))
    git = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                         capture_output=True, text=True).stdout.strip()
    save("MANIFEST.json", json.dumps({
        "package": f"diadiction-offline-v{args.version}", "viewer": args.viewer, "built": S.date,
        "entries": len(S.entry_ids), "species": len(S.species), "genera": len(S.genera),
        "works": len(S.pages), "pages": sum(len(n) for v in S.pages.values() for n in v.values()),
        "db_sha256": hashlib.sha256(Path(args.db).read_bytes()).hexdigest(), "git": git}, ensure_ascii=False, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
