"""산출표 넣을 관찰 고르기 (358) — 폼을 실제로 눌러 본다.

서버 쪽 정규화(`slpick` → `drop`·`add`)는 `test_tally.TallySlidePickTest` 가 잡는다.
여기서는 **화면의 배선** — 펼침판 · 전부 끄기/켜기 단추 · 적용 뒤 주소와 열.
"""
from django.urls import reverse

from .base import BrowserTestCase
from .. import factories as fx


class TallyPickBrowserTest(BrowserTestCase):

    def make_data(self):
        fx.make_classes()
        site = f"RS{self.uniq}"
        self.site = site
        for sc, d in (("71cm", 71.0), ("231cm", 231.0)):
            w = fx.make_world(slug=f"t{self.uniq}-{sc}", site_code=site,
                              sample_code=sc, depth_cm=d, n_candidates=2)
            for vp in w.viewpoints:
                fx.review_done(vp)

    def heads(self):
        return self.page.eval_on_selector_all(
            "table.tly thead th:not(.sp):not(.tot)", "els => els.map(e => e.textContent.trim())")

    def test_하나를_끄고_적용하면_그_열이_빠진다(self):
        page = self.open(reverse("tally", args=[self.site, "GC03"]))
        self.assertEqual(self.heads(), ["71 cm", "231 cm"])
        page.click(".tlyslides summary")
        page.uncheck(f'.tlyslides input[value="t{self.uniq}-231cm"]')
        page.click('.tlyslides button.pri')
        page.wait_for_selector("table.tly")
        self.assertIn(f"drop=t{self.uniq}-231cm", page.url)
        self.assertEqual(self.heads(), ["71 cm"])
        # 그래프로 넘어가도 고르기가 남는다
        page.click('.pagehead a:has-text("그래프")')
        page.wait_for_selector(".tplot svg")
        self.assertIn(f"drop=t{self.uniq}-231cm", page.url)

    def test_전부_끄기_켜기(self):
        page = self.open(reverse("tally", args=[self.site, "GC03"]))
        page.click(".tlyslides summary")
        page.click('.tlyslides button[data-all="0"]')
        self.assertEqual(page.eval_on_selector_all(
            '.tlyslides input[name="sl"]:checked', "els => els.length"), 0)
        page.click('.tlyslides button[data-all="1"]')
        self.assertEqual(page.eval_on_selector_all(
            '.tlyslides input[name="sl"]:checked', "els => els.length"), 2)
