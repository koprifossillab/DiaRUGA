"""직접 입력 화면 (378) — 줄을 더해 적은 종이 저장되고, 지우기가 먼저 묻는다."""
from django.urls import reverse

from .base import BrowserTestCase
from .. import factories as fx
from ...models import ManualCount


class ManualCountsPageTest(BrowserTestCase):

    def make_data(self):
        fx.make_classes()
        self.w = fx.make_world(slug="a")

    def test_줄을_더해_적고_지운다(self):
        page = self.open(reverse("manual_counts", args=["RS23", "GC03"]))
        n0 = page.locator(".sprow").count()
        page.click("#addrow")
        self.assertEqual(page.locator(".sprow").count(), n0 + 1)
        page.select_option("select[name=target]", "slide:a")
        page.locator("input[name=sp]").first.fill("Fragilariopsis curta")
        page.locator("input[name=n]").first.fill("8")
        page.locator("input[name=sp]").last.fill("Fragilariopsis separanda")
        page.locator("input[name=n]").last.fill("3")
        page.check("input[name=complete][value='1']")
        page.check("input[name=in_goal][value='0']")
        page.click("#mcform button[type=submit]")
        page.wait_for_selector(".okbar")
        e = ManualCount.objects.get()
        self.assertEqual([r.n for r in e.rows.all()], [8, 3])
        page.once("dialog", lambda d: d.dismiss())
        page.click(".delform button")
        self.assertEqual(ManualCount.objects.count(), 1, "취소했는데 지웠다")
        page.once("dialog", lambda d: d.accept())
        page.click(".delform button")
        page.wait_for_selector("text=지웠습니다")
        self.assertEqual(ManualCount.objects.count(), 0)
