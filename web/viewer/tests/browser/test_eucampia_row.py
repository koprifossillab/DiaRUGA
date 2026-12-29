"""Eucampia 의 판 위치·변종 줄 — 실제로 눌러 본다 (353).

- **줄이 정말 감춰지고 뜨는가** — `[hidden]` 이 `.row { display: flex }` 에 진
  적이 여러 번이다
- 변종을 고르면 **종명으로** 저장되는가
- 검토 화면에서 유형을 Eucampia 로 바꾸고 **곧바로** 위치를 매겨도 들어가는가 —
  유형은 다른 문(`/review`)으로 늦게 나가서, 순서가 뒤집히면 서버가 거절한다
"""
from django.urls import reverse

from .base import BrowserTestCase
from .. import factories as fx
from ...models import ObjectReview, RunBatch


class EucampiaRowTest(BrowserTestCase):

    def make_data(self):
        fx.make_classes()
        self.w = fx.make_world(slug=f"rs23-{self.uniq}",
                               site_code=f"RS{self.uniq}", n_candidates=3)
        RunBatch.objects.filter(for_review=True).update(code="S1")
        self.key = self.w.keys()[0]
        fx.add_review(self.w.vp, self.key, label="rod")
        fx.review_done(self.w.vp)

    def obj(self):
        return ObjectReview.objects.get(mask_key=self.key).diatom_object

    def test_카드에서_줄이_뜨고_변종은_종명에_적힌다(self):
        page = self.open(reverse("catalog", args=[self.w.slug]))
        card = page.locator(f'.catcard[data-key="{self.key}"]')
        self.assertFalse(card.locator(".euc").is_visible(), "봉상인데 줄이 떠 있다")
        card.locator(".cls").select_option("eucampia")
        self.assertTrue(card.locator(".euc").is_visible())
        card.locator(".valve_pos").select_option("intercalary")
        card.locator(".variety").select_option("recta")
        self.assertEqual(card.locator(".species").input_value(),
                         "Eucampia antarctica var. recta")
        page.wait_for_timeout(1500)
        o = self.obj()
        self.assertEqual((o.label, o.valve_pos, o.species),
                         ("eucampia", "intercalary", "Eucampia antarctica var. recta"))
        # 유형을 바꾸면 줄은 감춰지고 값은 남는다
        card.locator(".cls").select_option("rod")
        self.assertFalse(card.locator(".euc").is_visible())
        page.wait_for_timeout(1200)
        self.assertEqual((self.obj().label, self.obj().valve_pos),
                         ("rod", "intercalary"))

    def test_다른_종이_적혀_있으면_묻고_그만두면_안_바꾼다(self):
        o = self.obj()
        o.label, o.species = "eucampia", "Eucampia zodiacus"
        o.save()
        page = self.open(reverse("catalog", args=[self.w.slug]))
        page.once("dialog", lambda d: d.dismiss())
        card = page.locator(f'.catcard[data-key="{self.key}"]')
        card.locator(".variety").select_option("recta")
        page.wait_for_timeout(1200)
        self.assertEqual(self.obj().species, "Eucampia zodiacus")
        self.assertEqual(card.locator(".variety").input_value(), "")

    def test_검토_화면에서_유형을_바꾸고_곧바로_매긴다(self):
        page = self.open(reverse("group", args=[self.w.slug, self.w.vp.idx]))
        page.wait_for_selector(".detview .box")
        self.click_image(40 + 30, 50 + 20)
        page.wait_for_timeout(200)
        row = page.locator("#cateuc-stack")
        self.assertFalse(row.is_visible(), "봉상인데 줄이 떠 있다")
        page.locator("#catcls-stack").select_option("eucampia")
        self.assertTrue(row.is_visible())
        page.locator("#catvpos-stack").select_option("terminal")
        page.locator("#catvar-stack").select_option("antarctica")
        page.wait_for_timeout(2500)
        o = self.obj()
        self.assertEqual((o.label, o.valve_pos, o.species),
                         ("eucampia", "terminal",
                          "Eucampia antarctica var. antarctica"),
                         page.inner_text("#catstate-stack"))

    def _slow_review(self, page, ms):
        """유형 저장(`/review`)만 늦춘다 — 전송 중인 틈을 매번 만든다 (370)."""
        page.evaluate("""ms => { const f = window.fetch;
          window.fetch = (u, o) => /\\/review$/.test(String(u))
            ? new Promise(r => setTimeout(r, ms)).then(() => f(u, o)) : f(u, o); }""", ms)

    def _pick_eucampia(self, page):
        page.wait_for_selector(".detview .box")
        self.click_image(40 + 30, 50 + 20)
        page.wait_for_timeout(200)
        page.locator("#catcls-stack").select_option("eucampia")

    def test_유형이_전송_중일_때_매긴_위치가_기다렸다_나간다(self):
        page = self.open(reverse("group", args=[self.w.slug, self.w.vp.idx]))
        self._slow_review(page, 1500)
        self._pick_eucampia(page)
        page.wait_for_timeout(600)          # 지연 저장(400ms)이 나가 전송 중이다
        page.locator("#catvpos-stack").select_option("terminal")
        page.wait_for_timeout(2500)
        o = self.obj()
        self.assertEqual((o.label, o.valve_pos), ("eucampia", "terminal"),
                         page.inner_text("#catstate-stack"))

    def test_유형과_위치를_매기고_곧바로_떠나도_둘_다_남는다(self):
        page = self.open(reverse("group", args=[self.w.slug, self.w.vp.idx]))
        self._slow_review(page, 800)
        self._pick_eucampia(page)
        page.locator("#catvpos-stack").select_option("terminal")
        here = page.url
        page.locator("a.tocard").first.click()
        page.wait_for_url(lambda u: u != here, timeout=8000)
        page.wait_for_timeout(300)
        o = self.obj()
        self.assertEqual((o.label, o.valve_pos), ("eucampia", "terminal"))
