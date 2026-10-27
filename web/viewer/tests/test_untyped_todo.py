"""유형 미지정 모아 보기 (242) — 카탈로그 칩의 수를 관찰 전체로 모은다.

**수가 칩과 같아야 한다.** 따로 세면 이 화면과 카탈로그가 다른 수를 내고,
칸을 눌러 간 카탈로그에서 다른 수의 카드를 본다. 남은 것이 없는 관찰은 빠진다.
"""
from django.urls import reverse

from . import factories as fx
from .base import DiaRUGATestCase
from .. import data, views
from ..models import Candidate, RunBatch


class UntypedTodoTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        cls.w = fx.make_world(slug="rs23", n_candidates=5)
        fx.make_world(slug="clear", n_candidates=2)
        RunBatch.objects.filter(for_review=True).update(code="S1")
        cls.k = cls.w.keys()
        Candidate.objects.filter(mask_key=cls.k[4]).update(cls="")
        for vp in cls.w.viewpoints:
            fx.review_done(vp)
        data.invalidate_classes()

    def setUp(self):
        views._UNTYPED_SEEN.clear()

    def cells(self):
        ctx = self.client.get(reverse("untyped_todo")).context
        return {c["key"]: c["n"] for s in ctx["slides"] if s["slug"] == "rs23"
                for c in s["cells"]}

    def test_고치면_다시_센다(self):
        """지난 수를 들고 있다가 **고친 뒤에도 옛 수를 내면** 사람이 고친 것이
        안 줄어드는 화면을 본다."""
        self.assertEqual(self.cells()["untyped_round"], 1)
        fx.add_review(self.w.vp, self.k[0], label="round")
        self.assertEqual(self.cells()["untyped_round"], 0)

    def test_칩과_같은_수를_낸다(self):
        ctx = self.client.get(reverse("untyped_todo")).context
        rows = {s["slug"]: s for s in ctx["slides"]}
        self.assertIn("rs23", rows)
        chips = {f["key"]: f["n"] for f in self.client.get(
            reverse("catalog", args=["rs23"])).context["filters"]
            if f["n"] is not None}
        got = {c["key"]: c["n"] for c in rows["rs23"]["cells"]}
        self.assertEqual(got, chips)
        self.assertEqual(got["untyped_round"], 1)
        self.assertEqual(got["untyped_none"], 1)

    def test_남은_것이_없는_관찰은_빠진다(self):
        ctx = self.client.get(reverse("untyped_todo")).context
        self.assertNotIn("clear", {s["slug"] for s in ctx["slides"]})
        self.assertEqual(ctx["n_clear"], 1)

    def test_칸이_거르개를_건_카탈로그로_간다(self):
        html = self.client.get(reverse("untyped_todo")).content.decode()
        self.assertIn(reverse("catalog", args=["rs23"]) + "?cls=untyped_none",
                      html)
