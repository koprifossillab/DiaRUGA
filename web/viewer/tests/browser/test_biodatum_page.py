"""기준면 그림을 굴려도 종 이름과 연령이 남는다 · 출처 강조 (372).

`position: sticky` 는 **부모 하나만 잘못돼도 예외 없이 안 듣는다** — 굴려 보고
자리를 재야 안다.
"""
from viewer.models import Biodatum, Reference

from .base import BrowserTestCase


class BiodatumPageTest(BrowserTestCase):
    def make_data(self):
        refs = [Reference.objects.create(key=k, authors=a, year=y, title=a)
                for k, a, y in (("cody2008", "Cody", 2008), ("warnock2025", "Warnock", 2025))]
        for i in range(60):
            for j, r in enumerate(refs):
                Biodatum.objects.create(
                    reference=r, seq=i + 1, name=f"Rouxia test{chr(97 + i % 26)}{chr(97 + i // 26)}",
                    name_printed="x", genus="Rouxia", binomial="", datum="LO",
                    age=10 + j, age_min=10 + j, age_max=10 + j, confidence="high")

    def box(self, sel):
        return self.page.eval_on_selector(sel, "e => { const r = e.getBoundingClientRect();"
                                               " return [Math.round(r.left), Math.round(r.top)]; }")

    def test_굴려도_이름과_연령이_남는다(self):
        self.open("/atlas/datums/?area=antarctic&genus=Rouxia&f=1")
        before = [self.box(".bd-head"), self.box(".bd-left"), self.box(".bd-main")]
        self.page.evaluate("document.querySelector('.bdwrap').scrollTo(200, 120)")
        after = [self.box(".bd-head"), self.box(".bd-left"), self.box(".bd-main")]
        self.assertEqual(after[0], [before[0][0] - 200, before[0][1]])
        self.assertEqual(after[1], [before[1][0], before[1][1] - 120])
        self.assertEqual(after[2], [before[2][0] - 200, before[2][1] - 120])

    def test_출처를_고르면_그_점만_진하다(self):
        self.open("/atlas/datums/?area=antarctic&genus=Rouxia&f=1")
        self.page.select_option("#bdhl", "cody2008")
        got = self.page.eval_on_selector_all(
            ".bd-main .bd-ptg", "es => es.map(e => [e.dataset.ref, getComputedStyle(e).opacity])")
        self.assertEqual({tuple(x) for x in got}, {("cody2008", "1"), ("warnock2025", "0.13")})
