"""PaperMeister 상자로 자르는 크롭 (365 · `tools/pm_figures.py`).

예외 없이 틀린 그림이 붙는 자리만 본다 — 쪽을 하나 밀려 읽는 것, 두 사진을
묶다가 옆 그림을 삼키는 것, 색인이 없는 크롭을 가리키는 것.
"""
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

from django.test import SimpleTestCase

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import pm_figures as pm                                             # noqa: E402


class BoxesTest(SimpleTestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = mock.patch.object(pm, "DATA", Path(d.name))
        p.start()
        self.addCleanup(p.stop)

    def put(self, panels, bbox=(0, 0, 1000, 1000)):
        (pm.DATA / "x.json").write_text(json.dumps({"figures": [
            {"id": 1, "page": 5, "plate": 2, "bbox": list(bbox), "panels": panels}]}))
        return pm.boxes("x")

    def test_패널_상자는_그림_안의_천분율이다(self):
        got = self.put([["3", [0, 0, 500, 1000]]], bbox=(100, 200, 900, 800))
        self.assertEqual(got[2, "3"], (5, [100, 200, 500, 800]))

    def test_나란한_두_사진은_묶고_사이에_다른_그림이_끼면_첫_장만(self):
        two = [["4", [0, 0, 100, 100]], ["4", [100, 0, 200, 100]]]
        self.assertEqual(self.put(two)[2, "4"][1], [0, 0, 200, 100])
        far = [["4", [0, 0, 100, 100]], ["5", [100, 0, 200, 100]], ["4", [200, 0, 300, 100]]]
        self.assertEqual(self.put(far)[2, "4"][1], [0, 0, 100, 100])

    def test_번호만_적은_그림은_a_b_로_갈린_상자를_짚는다(self):
        got = self.put([["4a", [0, 0, 100, 100]], ["4b", [100, 0, 200, 100]]])
        self.assertEqual(got[2, "4"][1], [0, 0, 200, 100])
        self.assertEqual(got[2, "4b"][1], [100, 0, 200, 100])

    def test_범위로_묶인_상자는_안_쓴다(self):
        self.assertEqual(self.put([["1-3", [0, 0, 100, 100]]]), {})

    def test_받은_쪽은_1부터_센_쪽으로_적는다(self):
        """API 는 0부터 센다. 그대로 두면 캡션 쪽이 잘리는데 예외가 안 난다."""
        body = {"state": "done", "figures": [
            {"id": 7, "page": 48, "name": "PLATE 6", "bbox_page_1000": [0, 0, 9, 9],
             "panels": [{"label": "1", "bbox_figure_1000": [0, 0, 9, 9], "annotation": False}]}]}
        opener = mock.Mock()
        opener.open.return_value = io.BytesIO(json.dumps(body).encode())
        with mock.patch.object(pm.urllib.request, "build_opener", return_value=opener):
            self.assertEqual(pm.fetch("x", "ab"), 1)
        fig = json.loads((pm.DATA / "x.json").read_text())["figures"][0]
        self.assertEqual((fig["page"], fig["plate"]), (49, 6))


class IndexTest(SimpleTestCase):
    def test_색인이_pm_크롭을_가리키면_상자가_있다(self):
        """상자 없이 `pm/` 을 가리키면 화면에 빈 그림이 뜬다."""
        n = 0
        for f in sorted((ROOT / "atlas").glob("*.json")):
            doc = json.loads(f.read_text(encoding="utf-8"))
            bx = pm.boxes(f.stem)
            for e in doc.get("entries", []):
                for p in e["placements"]:
                    if "/pm/" in (p.get("crop_image") or ""):
                        n += 1
                        self.assertIn((p["plate"], pm.norm(p["figures"])), bx, f.stem)
                        self.assertEqual(p["crop_image"],
                                         pm.rel(f.stem, p["plate"], p["figures"]))
        self.assertGreater(n, 10000)

    def test_학명에_캡션_번호가_안_붙는다(self):
        """1985 Akiba 가 `… n. comb. 1-2, 5A-B, 8` 을 학명으로 싣고 있었다."""
        doc = json.loads((ROOT / "atlas/1985-akiba-yanagisawa.json").read_text(encoding="utf-8"))
        bad = [e["name"] for e in doc["entries"] if any(c.isdigit() for c in e["name"])]
        self.assertEqual(bad, [])
