"""카탈로그의 값 고르기 거르개(산출·이름·등급·자세)와 Eucampia 의 판 위치·변종 (353).

여기서 보는 것은 예외 없이 틀리는 자리다 —

- 칩의 수와 놓이는 카드의 수가 같은가, 쪽·검색·다른 칩으로 따라가는가
- 「산출 대상」 이 **산출표가 세는 수와 같은가** (마지막 시야에서 넘친 완형)
- 유형을 바꿔도 판 위치가 남는가, 묶기·풀기·다음 저장에서 안 사라지는가
- 변종을 적어도 산출표의 *E. antarctica* 합계가 안 줄어드는가
"""
import json
from unittest import mock

from django.test import Client
from django.urls import reverse

from .base import DiaRUGATestCase
from . import factories as fx
from ..models import DiatomObject, ObjectReview, RunBatch
from .. import data, tally
from ..views import CATALOG_AXES, name_level


class World(DiaRUGATestCase):
    def setUp(self):
        fx.make_classes()
        self.w = fx.make_world(slug="rs23", n_viewpoints=3, n_candidates=5)
        RunBatch.objects.filter(for_review=True).update(code="S1")
        for vp in self.w.viewpoints:
            fx.review_done(vp)
        self.url = reverse("catalog", args=["rs23"])
        self.euc = [r for r in data.catalog_rows("rs23") if r["cls"] == "eucampia"]
        self.assertGreaterEqual(len(self.euc), 3, "Eucampia 가 모자라 시험이 헛돈다")

    def ctx(self, **q):
        r = Client().get(self.url, q)
        self.assertEqual(r.status_code, 200, r.content[:300])
        return r.context

    def save(self, r, **f):
        return Client().post(
            reverse("save_catalog", args=["rs23"]),
            json.dumps({"gid": r["group_id"], "image": r["image_id"],
                        "key": r["key"], **f}), content_type="application/json")

    def obj(self, r):
        return ObjectReview.objects.get(image_id=r["image_id"],
                                        mask_key=r["key"]).diatom_object


class AxisTest(World):
    def test_칩의_수가_놓이는_카드의_수다(self):
        self.save(self.euc[0], species="Eucampia antarctica var. recta",
                  grade="A", pose="girdle", valve_pos="intercalary")
        self.save(self.euc[1], species="Centrales indet.", valve_pos="terminal")
        seen = 0
        for base in ({}, {"cls": "eucampia"}, {"frag": "1"}):
            for name, a in self.ctx(**base)["f_axes"].items():
                for c in a["chips"]:
                    with self.subTest(base=base, axis=name, chip=c["key"]):
                        got = self.ctx(**base, **{name: c["key"]})
                        self.assertEqual(got["total"], c["n"])
                        seen += bool(c["n"])
        self.assertGreater(seen, 10)
        # 다른 줄을 건 채로도 유형 칩의 수가 맞다
        for base in ({"pose": "none"}, {"cls": "eucampia", "vpos": "terminal"}):
            for c in self.ctx(**base)["f_whole"]:
                with self.subTest(base=base, cls=c["key"]):
                    if not c["on"]:
                        r = Client().get(self.url + c["href"])
                        self.assertEqual(r.context["total"], c["n"])

    def test_줄끼리_함께_걸리고_다른_칩으로_따라간다(self):
        self.save(self.euc[0], grade="A", pose="girdle")
        self.save(self.euc[1], grade="A", pose="valve")
        c = self.ctx(grade="A", pose="girdle")
        self.assertEqual([r["key"] for r in c["rows"]], [self.euc[0]["key"]])
        self.assertTrue(c["f_any"])
        for chip in c["f_status"]:
            self.assertIn("grade=A", chip["href"])
            self.assertIn("pose=girdle", chip["href"])
        self.assertNotIn("grade", c["f_clear"])

    def test_쪽을_넘겨도_따라간다(self):
        with mock.patch("viewer.views.CATALOG_PER_PAGE", 1):
            c = self.ctx(grade="none", scope="in")
        self.assertIn("grade=none", c["next_url"])
        self.assertIn("scope=in", c["next_url"])

    def test_파편은_등급_미정에_안_든다(self):
        c = self.ctx(grade="none", frag="1")
        self.assertTrue(c["rows"])
        self.assertFalse([r for r in c["rows"] if data.is_fragment(r["cls"])])

    def test_모르는_값은_안_건_것이다(self):
        self.assertEqual(self.ctx(grade="Z")["total"], self.ctx()["total"])

    def test_Eucampia_줄은_골랐을_때만_펴고_옮기면_풀린다(self):
        self.assertNotIn("vpos", self.ctx()["f_axes"])
        c = self.ctx(cls="eucampia", vpos="none")
        self.assertIn("var", c["f_axes"])
        other = next(x for x in c["f_whole"] if x["key"] != "eucampia")
        self.assertNotIn("vpos", other["href"])

    def test_이름의_단계(self):
        for name, want in (("", "none"), ("Centrales indet.", "indet"),
                           ("Chaetoceros spp.", "genus"), ("Eucampia", "genus"),
                           ("Stephanopyxis group", "genus"),
                           ("cf. Eucampia antarctica", "open"),
                           ("Eucampia aff. antarctica", "open"),
                           ("Eucampia antarctica var. recta", "species")):
            self.assertEqual(name_level(name), want, name)


class ScopeAxisTest(World):
    def test_산출_대상의_수가_산출표와_같다(self):
        # 시야마다 완형 셋 — 목표 4 면 g1 의 둘째부터 넘치고 g2 는 보충 시야다
        with mock.patch.dict(tally.RESOLUTION_TARGET, {"low": 4}):
            c = self.ctx(frag="1")
            by = {x["key"]: x["n"] for x in c["f_axes"]["scope"]["chips"]}
            col = tally.slide_table(self.w.slide)["col"]
            got = self.ctx(scope="in")
        self.assertEqual(by["in"], col["n_detected"])
        self.assertEqual(got["total"], 4)
        self.assertGreater(by["supp"], 0)
        # 마지막 시야(g1)의 넘친 완형은 보충이다 — 시야로만 가르면 여기서 어긋난다
        self.assertEqual(col["n_supp"], 1)
        self.assertEqual(by["supp"], 5 + 2)

    def test_지운_것을_보는_화면에는_없다(self):
        self.assertNotIn("scope", self.ctx(gone="1")["f_axes"])


class ValvePosTest(World):
    def test_매기고_비우고_모르는_값은_거절(self):
        r = self.euc[0]
        j = self.save(r, valve_pos="terminal").json()
        self.assertEqual(j["valve_pos"], "terminal")
        self.assertEqual(self.save(r, valve_pos="middle").status_code, 409)
        self.assertEqual(self.obj(r).valve_pos, "terminal")
        self.save(r, valve_pos="")
        self.assertFalse(DiatomObject.objects.exclude(valve_pos="").exists())

    def test_완형_Eucampia_에만_매긴다(self):
        r = self.euc[0]
        for cls in ("rod", "eucampia_frag"):
            self.assertEqual(
                self.save(r, cls=cls, valve_pos="terminal").status_code, 409, cls)

    def test_유형을_바꿔도_값은_남고_되돌리면_다시_보인다(self):
        r = self.euc[0]
        self.save(r, valve_pos="terminal")
        self.assertEqual(self.save(r, cls="rod").status_code, 200)
        self.assertEqual(self.obj(r).valve_pos, "terminal")
        self.assertEqual(self.ctx(vpos="terminal")["total"], 0)
        self.save(r, cls="eucampia")
        self.assertEqual(self.ctx(vpos="terminal")["total"], 1)

    def test_검토_화면의_다음_저장이_안_지운다(self):
        r = self.euc[0]
        self.save(r, valve_pos="terminal")
        ObjectReview.objects.filter(image_id=r["image_id"], mask_key=r["key"]
                                    ).update(auto_confirmed=False)
        vp = self.w.viewpoints[r["group_id"]]
        data.save_review(vp, done=None, note=None, removed=[], accepted=[],
                         labels={}, image=r["image_id"])
        self.assertEqual(self.obj(r).valve_pos, "terminal")

    def test_검토_화면이_값과_칸을_받는다(self):
        r = self.euc[0]
        self.save(r, valve_pos="intercalary")
        html = Client().get(reverse("group", args=["rs23", r["group_id"]])
                            ).content.decode()
        self.assertIn('id="catvpos-', html)
        self.assertIn('"valve_pos": "intercalary"', html)

    def test_카드에는_Eucampia_일_때만_줄이_뜬다(self):
        html = Client().get(self.url, {"cls": "eucampia"}).content.decode()
        self.assertIn('<div class="row gp euc">', html)
        self.assertNotIn('<div class="row gp euc" hidden>', html)
        html = Client().get(self.url, {"cls": "rod"}).content.decode()
        self.assertNotIn('<div class="row gp euc">', html)


class VarietyTest(World):
    def test_변종을_읽는다(self):
        for s, want in (("Eucampia antarctica var. recta", "recta"),
                        ("eucampia  antarctica var. Antarctica", "antarctica"),
                        ("Eucampia antarctica", ""), ("Eucampia zodiacus", "")):
            self.assertEqual(data.eucampia_variety(s), want, s)

    def test_산출표는_종으로_더하고_아래에_나눈다(self):
        for r, s in zip(self.euc, ("Eucampia antarctica",
                                   "Eucampia antarctica var. recta",
                                   "Eucampia antarctica var. antarctica")):
            self.save(r, species=s)
        loc = self.w.locality
        t = tally.locality_table(loc.site.code, loc.code)
        row = next(r for r in t["rows"] if r["name"].startswith("Eucampia"))
        self.assertEqual((row["name"], row["total"]), ("Eucampia antarctica", 3))
        self.assertEqual([(v["key"], v["total"]) for v in row["varieties"]],
                         [("antarctica", 1), ("recta", 1), ("", 1)])
        self.assertEqual(sum(1 for r in t["rows"] if "Eucampia" in r["name"]), 1)
        # 그래프의 기본 종도 같은 수를 본다
        self.assertEqual(tally.taxon_values(t["cols"], "Eucampia antarctica"), [100.0])
        # CSV — 종 줄은 하나, 변종은 괄호 줄
        csv = tally.table_csv(t)
        self.assertIn("(Eucampia antarctica var. recta)", csv)
        self.assertEqual(csv.count("\nEucampia"), 1)
        for name, args in (("slide_tally", ["rs23"]),
                           ("tally", [loc.site.code, loc.code])):
            html = Client().get(reverse(name, args=args)).content.decode()
            self.assertIn("변종 미정", html, name)

    def test_변종이_없으면_나눈_줄도_없다(self):
        self.save(self.euc[0], species="Eucampia antarctica")
        st = tally.slide_table(self.w.slide)
        self.assertFalse(st["sp_rows"][0].get("varieties"))
