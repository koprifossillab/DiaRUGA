#!/usr/bin/env python3
"""PaperMeister 가 나눈 그림 상자로 논문 도판의 크롭을 다시 자른다 — P40 (365).

    python tools/pm_figures.py --fetch            # 상자를 받아 tools/data/pm_figures/ 에
    python tools/pm_figures.py --cut              # /data3/DiaRUGA/atlas/<도감>/pm/ 에 자른다
    python tools/pm_figures.py --cut --only 1976-schrader-southpacific

## PM 에서 받는 것은 상자뿐이다

70편을 자리마다 비교했다(365). **상자는 PM 이 낫다** — 우리 크롭은 넉넉히 잘려
옆 그림·캡션 글자가 들어와 있다. **학명은 우리 것이 낫다** — PM 의 캡션은 언어
모델이 옮긴 것이라 낱말이 통째로 바뀐 자리가 있다(`Asterolampra` →
`Asteromixis`, `Actinoptychus` → `Actinocyclus`). 그래서 이름·번호는
`plate_figs.CAPTIONS` 를 그대로 쓰고, **PM 의 번호는 상자를 짚는 열쇠로만** 쓴다.

## 옛 크롭은 안 덮는다

새 크롭은 `crops/` 옆의 `pm/` 에 놓는다. `parse_paper_atlas.build()` 가 상자가
있는 자리만 `pm/` 을 가리키고 나머지는 `crops/` 에 남는다 — 되돌릴 때는 색인을
다시 반입하면 된다.

## 함정

- **API 의 `page` 는 0부터 센다.** 화면과 MCP 는 1부터다. 그대로 쓰면 캡션
  쪽이 잘리는데 예외는 안 난다
- **ODP 온라인판은 본문 여백에 도판의 축소 그림이 있다**(376). PM 은 그것도
  `Plate P1` 로 읽어 상자를 낸다 — 앞쪽에 있어서 그냥 두면 거기서 잘린다.
  `drop_thumbs` 가 버린다. 2002 Iwai 의 33장이 그렇게 배포됐었다
- 상자는 두 겹이다 — 그림은 쪽의 천분율, 패널은 **그 그림의** 천분율
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "pm_figures"
OUT = Path(os.environ.get("DIARUGA_ATLAS_ROOT", "/data3/DiaRUGA/atlas"))
API = "http://172.16.116.98/PaperMeister/api/v1"
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}

# 눈으로 보고 뺀 자리 — PM 상자가 다른 그림을 잡았거나 그림이 잘린다.
# `(도감, 도판, 그림)`. 그 자리는 옛 크롭을 그대로 쓴다
SKIP: set[tuple[str, int, str]] = {
    ("1976-schrader-norwegiansea", 26, "7"),    # 옆 삼각형 셋까지 한 상자다
}


def plate_no(name: str | None) -> int | None:
    """`PLATE 6` · `Plate P2` · `PLATE III` → 도판 번호."""
    m = re.search(r"(?:plate|pl\.?)\s*P?(\d+|[IVXL]+)\b", name or "", re.I)
    if not m:
        return None
    t = m[1].upper()
    if t.isdigit():
        return int(t)
    v = 0
    for a, b in zip(t, t[1:] + " "):
        v += -ROMAN[a] if ROMAN.get(b, 0) > ROMAN[a] else ROMAN[a]
    return v


def norm(label) -> str:
    """그림 번호 하나. 앞의 0 을 떼고 소문자로 (`06` → `6`, `4A` → `4a`)."""
    return re.sub(r"^0+(?=\d)", "", str(label or "").strip().lower())


def load(key: str) -> dict | None:
    f = DATA / f"{key}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def _area(b):
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def boxes(key: str) -> dict[tuple[int, str], tuple[int, list[float]]]:
    """`(도판, 그림) → (PDF 쪽, 쪽의 천분율 상자)`. 짚을 수 있는 이름을 다 낸다.

    한 번호에 사진이 여럿이면(초점을 달리한 둘) 붙어 있을 때만 함께 묶고,
    사이에 다른 그림이 끼면 첫 사진만 쓴다 — 옛 크롭도 첫 장을 썼다.
    범위 하나로 묶인 상자(`1-3`)는 어느 그림인지 말하지 않아 안 쓴다.
    """
    doc = load(key)
    if not doc:
        return {}
    exact: dict = {}
    for f in doc["figures"]:
        x0, y0, x1, y1 = f["bbox"]
        for label, b in f["panels"]:
            t = norm(label)
            if not re.fullmatch(r"\d+[a-z]?|[a-z]", t):
                continue
            w, h = (x1 - x0) / 1000, (y1 - y0) / 1000
            exact.setdefault((f["plate"], t), []).append(
                (f["page"], [x0 + b[0] * w, y0 + b[1] * h, x0 + b[2] * w, y0 + b[3] * h]))

    # 번호만 적힌 그림(`4`)이 PM 에서는 `4a`·`4b` 로 갈려 있을 수 있다
    groups = {k: list(v) for k, v in exact.items()}
    for (pl, t), v in exact.items():
        m = re.fullmatch(r"(\d+)[a-z]", t)
        if m and (pl, m[1]) not in exact:
            groups.setdefault((pl, m[1]), []).extend(v)

    out = {}
    for (pl, t), v in groups.items():
        page, first = v[0]
        same = [b for p, b in v if p == page]
        u = [min(b[0] for b in same), min(b[1] for b in same),
             max(b[2] for b in same), max(b[3] for b in same)]
        own = {id(b) for b in same}
        inside = any(u[0] < (b[0] + b[2]) / 2 < u[2] and u[1] < (b[1] + b[3]) / 2 < u[3]
                     for (q, _), w in exact.items() if q == pl
                     for p, b in w if p == page and id(b) not in own)
        ok = _area(u) <= 1.35 * sum(map(_area, same)) and not inside
        out[pl, t] = (page, u if ok else first)
    for (k, pl, t) in SKIP:
        if k == key:
            out.pop((pl, t), None)
    return out


def rel(key: str, plate: int, fig) -> str:
    """`crop_image` 에 적는 `DATA_ROOT` 기준 경로."""
    return f"atlas/{key}/pm/pl{plate}_fig{norm(fig)}.png"


# ── 받기 ───────────────────────────────────────────────────────────────

def drop_thumbs(figs: list[dict], loose: dict[int, list[dict]]) -> list[dict]:
    """본문 여백의 축소 그림을 버린다 (376).

    같은 도판이 다른 쪽에 네 배 넘게 크게 있으면 작은 쪽이 축소 그림이다. 큰
    도판이 번호 없는 그림 여럿(`loose`)으로 갈려 있으면 버리기 전에 **축소
    그림에서의 자리로 번호를 옮긴다** — 수가 같고 하나씩 짝이 맞을 때만이다.
    """
    def center(b, u):
        return ((b[0] + b[2]) / 2 - u[0]) / (u[2] - u[0]), ((b[1] + b[3]) / 2 - u[1]) / (u[3] - u[1])

    out = []
    for f in figs:
        if any(g["plate"] == f["plate"] and g["page"] != f["page"]
               and _area(g["bbox"]) > 4 * _area(f["bbox"]) for g in figs):
            continue
        parts = [g for g in loose.get(f["plate"], []) if g["page"] != f["page"]]
        if parts and len({g["page"] for g in parts}) == 1:
            bs = [g["bbox"] for g in parts]
            u = [min(b[0] for b in bs), min(b[1] for b in bs),
                 max(b[2] for b in bs), max(b[3] for b in bs)]
            if _area(u) > 4 * _area(f["bbox"]):
                pb = [b for _, b in f["panels"]]
                v = [min(b[0] for b in pb), min(b[1] for b in pb),
                     max(b[2] for b in pb), max(b[3] for b in pb)]
                hit = []
                for _, b in f["panels"]:
                    x, y = center(b, v)
                    hit.append(min(range(len(bs)), key=lambda i: (center(bs[i], u)[0] - x) ** 2
                                   + (center(bs[i], u)[1] - y) ** 2))
                if sorted(hit) != list(range(len(bs))):
                    raise SystemExit(f"도판 {f['plate']}: 축소 그림과 큰 도판의 짝이 안 맞는다")
                w, h = u[2] - u[0], u[3] - u[1]
                f = {"id": parts[0]["id"], "page": parts[0]["page"], "plate": f["plate"], "bbox": u,
                     "panels": [[lab, [round((bs[i][0] - u[0]) * 1000 / w, 1), round((bs[i][1] - u[1]) * 1000 / h, 1),
                                       round((bs[i][2] - u[0]) * 1000 / w, 1), round((bs[i][3] - u[1]) * 1000 / h, 1)]]
                                for (lab, _), i in zip(f["panels"], hit)]}
        out.append(f)
    return out


def fetch(key: str, sha256: str, by_id: dict[int, int] | None = None) -> int:
    """상자를 받아 적는다. `by_id`(그림 번호 → 도판)가 있으면 그 그림만 —
    PDF 가 없는 문헌은 도판 이름이 `図19` 처럼 제각각이라 번호로 짚는다."""
    def plates(f):
        return by_id.get(f["id"]) if by_id else plate_no(f["name"])

    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(f"{API}/documents/{sha256}/figures",
                                 headers={"X-PM-User": getpass.getuser(),
                                          "Accept": "application/json"})
    doc = json.load(op.open(req, timeout=60))
    figs = [{"id": f["id"], "page": f["page"] + 1, "plate": plates(f),
             "bbox": f["bbox_page_1000"],
             "panels": [[p["label"], p["bbox_figure_1000"]] for p in f["panels"]
                        if not p["annotation"]]}
            for f in doc["figures"] if plates(f) is not None and f["panels"]]
    loose: dict[int, list[dict]] = {}
    for f in doc["figures"]:
        if plates(f) is not None and not f["panels"]:
            loose.setdefault(plates(f), []).append(
                {"id": f["id"], "page": f["page"] + 1, "bbox": f["bbox_page_1000"]})
    figs = drop_thumbs(figs, loose)
    if doc["state"] != "done" or not figs:
        return 0
    DATA.mkdir(parents=True, exist_ok=True)
    rows = ",\n".join("  " + json.dumps(f, ensure_ascii=False) for f in figs)
    (DATA / f"{key}.json").write_text(
        f'{{"key": "{key}", "sha256": "{sha256}", "figures": [\n{rows}\n]}}\n',
        encoding="utf-8")
    return len(figs)


def pm_image(meta: dict, plate: int) -> Path:
    """PDF 가 없는 문헌의 도판 이미지 자리 (NAS · P40 4절)."""
    from harvest_worms import DIADICTION
    return DIADICTION / "pm" / meta["pm_sha256"][:12] / f"fig{meta['pm_figures'][plate]}.jpg"


def fetch_images(meta: dict) -> int:
    """도판 이미지를 MCP 로 받아 NAS 에 둔다. 있는 것은 안 받는다."""
    import base64
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    head = {"Content-Type": "application/json", "X-PM-User": getpass.getuser(),
            "Accept": "application/json, text/event-stream"}

    def rpc(method, params):
        r = op.open(urllib.request.Request(
            API.replace("/api/v1", "/mcp"),
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                        "params": params}).encode(), head), timeout=60)
        if r.headers.get("Mcp-Session-Id"):
            head["Mcp-Session-Id"] = r.headers["Mcp-Session-Id"]
        t = r.read().decode()
        if "event-stream" in (r.headers.get("Content-Type") or ""):
            t = [x[5:] for x in t.splitlines() if x.startswith("data:")][-1]
        return json.loads(t)["result"]

    rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "pm_figures", "version": "1"}})
    n = 0
    for plate, fid in meta["pm_figures"].items():
        out = pm_image(meta, plate)
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        for c in rpc("tools/call", {"name": "get_figure",
                                    "arguments": {"figure_id": fid}})["content"]:
            if c["type"] == "image":
                out.write_bytes(base64.b64decode(c["data"]))
                n += 1
    return n


def page_plan() -> list[tuple]:
    """`render_atlas_pages` 의 목록(`atlases.json`)에 얹을 줄. PDF 가 없어 도판
    쪽만 있다 — 그쪽이 목록을 새로 써도 이 넷의 이름이 안 사라지게 한다."""
    from parse_paper_atlas import PAPER_META
    return [(m["atlas_key"], m["short"], "main", "도판", f"PaperMeister {m['pm_sha256'][:12]}",
             len(m["pm_figures"])) for m in PAPER_META.values() if m.get("pm_sha256")]


def cut_images(stem: str, meta: dict, figs: dict, source: dict) -> int:
    """도판 이미지에서 자른다. 쪽 이미지도 함께 놓는다 — 도판이 곧 쪽이다."""
    from PIL import Image
    key, n = meta["atlas_key"], 0
    doc = {f["plate"]: f["bbox"] for f in load(key)["figures"]}
    for (pl, t), (_page, b) in boxes(key).items():
        if t not in {norm(f) for f in figs[pl]}:
            continue
        x0, y0, x1, y1 = doc[pl]
        im = Image.open(pm_image(meta, pl)).convert("L")
        sx, sy = im.width / (x1 - x0), im.height / (y1 - y0)
        out = OUT.parent / rel(key, pl, t)
        out.parent.mkdir(parents=True, exist_ok=True)
        im.crop((max(0, round((b[0] - x0) * sx)), max(0, round((b[1] - y0) * sy)),
                 min(im.width, round((b[2] - x0) * sx)),
                 min(im.height, round((b[3] - y0) * sy)))).save(out)
        n += 1
    for pl, (_c, page) in source.items():
        out = OUT / key / "main" / f"p{page:04d}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        Image.open(pm_image(meta, pl)).convert("L").save(out)
    return n


# ── 자르기 ─────────────────────────────────────────────────────────────

def native_dpi(pdf: Path, page: int) -> int:
    """그 쪽에 실린 가장 큰 그림의 해상도. 200~400 으로 묶는다 — 옛 크롭이
    200 이라 그보다 낮추지 않고, 원본에 없는 화소를 늘리지도 않는다."""
    r = subprocess.run(["pdfimages", "-list", "-f", str(page), "-l", str(page), str(pdf)],
                       capture_output=True, text=True).stdout.splitlines()[2:]
    best = max(((int(c[3]) * int(c[4]), int(c[12])) for c in map(str.split, r)
                if len(c) > 13 and c[3].isdigit() and c[12].isdigit()), default=(0, 200))
    return max(200, min(400, best[1]))


def cut_page(job) -> int:
    from PIL import Image
    pdf, page, todo = job
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-r",
                        str(native_dpi(pdf, page)), "-png", "-gray", "-singlefile",
                        str(pdf), f"{td}/p"], check=True, capture_output=True)
        im = Image.open(f"{td}/p.png").convert("L")
        W, H = im.size
        for b, out in todo:
            out.parent.mkdir(parents=True, exist_ok=True)
            c = im.crop((max(0, round(b[0] * W / 1000)), max(0, round(b[1] * H / 1000)),
                         min(W, round(b[2] * W / 1000)), min(H, round(b[3] * H / 1000))))
            tmp = out.with_suffix(".part")
            c.save(tmp, format="PNG")
            tmp.replace(out)
    return len(todo)


def main() -> int:
    from parse_paper_atlas import PAPER_META
    from plate_figs import CAPTIONS, SOURCE
    import hashlib
    from harvest_worms import DIADICTION

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--cut", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args()
    stems = {m["atlas_key"]: s for s, m in PAPER_META.items()}
    keys = [args.only] if args.only else sorted(stems)

    def pdf_of(key: str) -> Path | None:
        hit = sorted((DIADICTION / "papers").glob(f"{stems[key]}.pdf")) or \
            sorted((DIADICTION / "papers" / "odp-dsdp").rglob(f"{stems[key]}.pdf"))
        return hit[0] if hit else None

    if args.fetch:
        def one(k):
            meta = PAPER_META[stems[k]]
            if meta.get("pm_sha256"):
                got = fetch_images(meta)
                return k, f"{fetch(k, meta['pm_sha256'], {v: p for p, v in meta['pm_figures'].items()})} · 이미지 {got}"
            pdf = pdf_of(k)
            if pdf is None:
                return k, "PDF 없음"
            try:
                return k, fetch(k, hashlib.sha256(pdf.read_bytes()).hexdigest())
            except OSError as e:
                return k, str(e)
        with ThreadPoolExecutor(3) as ex:
            for k, n in ex.map(one, keys):
                print(f"{k}: {n}")
    if args.cut:
        jobs = []
        for k in keys:
            doc = load(k)
            if not doc:
                continue
            meta = PAPER_META[stems[k]]
            if meta.get("pm_sha256"):
                print(f"{k}: 도판 이미지에서 {cut_images(stems[k], meta, CAPTIONS[stems[k]], SOURCE[stems[k]])} 장")
                continue
            pdf = pdf_of(k)
            if hashlib.sha256(pdf.read_bytes()).hexdigest() != doc["sha256"]:
                raise SystemExit(f"{k}: PDF 가 상자를 받을 때와 다르다")
            by, bx = {}, boxes(k)
            for pl, figs in CAPTIONS[stems[k]].items():
                for fig in figs:
                    hit = bx.get((pl, norm(fig)))
                    if hit:
                        by.setdefault(hit[0], []).append(
                            (hit[1], OUT.parent / rel(k, pl, fig)))
            jobs += [(pdf, pg, t) for pg, t in by.items()]
        with ProcessPoolExecutor(args.jobs) as ex:
            print("잘랐다:", sum(ex.map(cut_page, jobs, chunksize=4)), "장 ·", len(jobs), "쪽")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
