"""원 그리기 도구 · 그리는 중 D 두 번 = 다각형 ⇄ 원 (360 · 사용자 2026-12-21).

원은 **테두리의 마주 보는 두 점(지름)** 을 누르면 생기고, 결과는 꼭짓점
48개의 다각형으로 저장된다 — 서버는 원을 따로 모른다.

**되살려서 잡히는 것**: 그리는 중 갈래의 `drawSwitch()` 줄을 빼면
`test_그리는_중_D_를_한_번_더_누르면_원이_된다` 가, `circle.ring` 의
`fill: none` 을 빼면 `test_미리보기_원이_사진을_가리지_않는다` 가 무너진다.
"""
import math

from django.urls import reverse

from .base import BrowserTestCase
from .. import factories as fx
from ...models import ObjectReview

# 픽스처 개체(40,50 / 160,130 / 280,210)와 안 겹치는 빈 자리 — 지름 80
A, B = (420, 330), (500, 330)


class DrawCircleTest(BrowserTestCase):

    def make_data(self):
        fx.make_classes()
        self.w = fx.make_world(slug=f"rs23-{self.uniq}",
                               site_code=f"RS{self.uniq}", n_candidates=3)

    def open_review(self):
        return self.open(reverse("group", args=[self.w.slug, self.w.vp.idx]))

    def key(self, k, code):
        # 한글 입력 상태와 같은 모양으로도 듣는지 — 357 과 같은 길
        self.page.evaluate(
            "([k, c]) => document.dispatchEvent(new KeyboardEvent('keydown', "
            "{key: k, code: c, bubbles: true}))", [k, code])
        self.page.wait_for_timeout(120)

    def circle_mode(self):
        page = self.open_review()
        self.key("d", "KeyD")
        self.key("d", "KeyD")
        return page

    def test_그리는_중_D_를_한_번_더_누르면_원이_된다(self):
        page = self.circle_mode()
        lab = page.text_content('#dv-stack button[data-act="draw"] span')
        self.assertEqual(lab.strip(), "원 그리기")
        self.assertIn("원 그리는 중", page.text_content("body"))
        # 한 번 더 — 다각형으로 돌아온다 (한글 자판의 ㅇ 으로)
        self.key("ㅇ", "KeyD")
        self.assertEqual(
            page.text_content('#dv-stack button[data-act="draw"] span').strip(), "그리기")

    def test_테두리_두_점을_누르면_원이_저장된다(self):
        page = self.circle_mode()
        self.click_image(*A)
        page.wait_for_timeout(100)
        self.click_image(*B)
        page.wait_for_timeout(900)

        o = ObjectReview.objects.get(source="manual")
        poly = o.geom["polygon"]
        self.assertEqual(len(poly), 48 * 2)
        xs, ys = poly[0::2], poly[1::2]
        cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        self.assertAlmostEqual(cx, 460, delta=2)
        self.assertAlmostEqual(cy, 330, delta=2)
        for x, y in zip(xs, ys):
            self.assertAlmostEqual(math.hypot(x - 460, y - 330), 40, delta=2)
        # 그리는 중이던 점·미리보기는 치운다
        self.assertEqual(page.query_selector_all("svg.masks g.drawing *"), [])

    def test_미리보기_원이_사진을_가리지_않는다(self):
        """점을 흰 원판으로 그리는 규칙이 미리보기 원까지 채우면 사진이 가려진다."""
        page = self.circle_mode()
        self.click_image(*A)
        box = page.query_selector("#dv-stack svg.masks").bounding_box()
        page.mouse.move(box["x"] + box["width"] * 0.7, box["y"] + box["height"] * 0.6)
        page.wait_for_timeout(150)
        ring = page.query_selector("svg.masks g.drawing circle.ring")
        self.assertIsNotNone(ring, "미리보기 원이 안 그려진다")
        self.assertEqual(ring.evaluate("e => getComputedStyle(e).fill"), "none")

    def test_고른_도구가_다음_그리기에도_남는다(self):
        page = self.circle_mode()
        page.keyboard.press("Escape")
        page.wait_for_timeout(100)
        self.key("d", "KeyD")
        self.assertIn("원 그리는 중", page.text_content("body"))

    def test_같은_자리를_두_번_누르면_원이_아니다(self):
        page = self.circle_mode()
        self.click_image(*A)
        page.wait_for_timeout(100)
        self.click_image(*A)
        page.wait_for_timeout(700)
        self.assertEqual(ObjectReview.objects.filter(source="manual").count(), 0)
