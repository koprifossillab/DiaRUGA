"""현미경 계수 (P37) — 사람이 현미경에서 시야 300개를 세어 적는 완형 각 수.

**잡는 것 셋.**
1. "안 셌다"(비어 있음)와 "세었더니 없었다"(0)가 한 값으로 섞이는 것
2. 이 칸을 모르는 저장(옛 화면)이 적은 수를 지우는 것
3. 이 수가 뷰어의 셈(산출표 · 목표 · 산출 대상 시야)을 건드리는 것 —
   **둘은 별개다**(사용자 11-29). 산출표의 기존 숫자는 그대로여야 한다
"""
import math

from django.urls import reverse

from .base import DiaRUGATestCase
from . import factories as fx
from .. import microcount as mc
from .. import tally
from ..models import Slide


class MicrocountFormulaTest(DiaRUGATestCase):

    def test_분취한_시료_무게는_2g_60mL_250uL(self):
        self.assertAlmostEqual(mc.settled_g(), 2 * 0.25 / 60)
        # 1 g · 30 mL 로 처리해도 같은 농도 — 표준 하나로 두는 근거
        self.assertAlmostEqual(mc.settled_g(), 1 * 0.25 / 30)

    def test_시야_면적은_FN_나누기_대물(self):
        d = mc.EYEPIECE_FN_MM / (mc.OBJECTIVE_MAG * mc.OPTOVAR)
        self.assertAlmostEqual(mc.fov_area_mm2(), math.pi * (d / 2) ** 2)

    def test_옵토바는_사진_배율과_같은_메타데이터에서_온다(self):
        """사진 배율 0.112599206 µm/px = 카메라 화소 4.54 ÷ (대물 × 옵토바 × 어댑터 0.63) — XML 의
        Optovar 1.6x (devlog 001 · 015 · 사용자 11-30). 접안 시야도 같은 옵토바로 줄어든다 —
        옵토바를 다른 값으로 바꾸면 사진 배율과 어긋나 여기서 걸린다."""
        self.assertAlmostEqual(4.54 / (mc.OBJECTIVE_MAG * mc.OPTOVAR * 0.63), 0.112599206, places=8)
        self.assertAlmostEqual(mc.fov_area_mm2(), 0.1198, places=4)

    def test_식이_Scherer_꼴이다(self):
        a, c = 120, 300
        want = (a * mc.beaker_area_mm2()) / (c * mc.fov_area_mm2()) / mc.settled_g()
        self.assertAlmostEqual(mc.valves_per_g(a, c), want)

    def test_안_셌으면_None_0개면_0(self):
        self.assertIsNone(mc.valves_per_g(None, 300))
        self.assertEqual(mc.valves_per_g(0, 300), 0)
        self.assertIsNone(mc.rel_err_pct(0))
        self.assertAlmostEqual(mc.rel_err_pct(100), 10.0)

    def test_표기(self):
        self.assertEqual(mc.fmt_vpg(1234567), "1.23×10⁶")
        self.assertEqual(mc.fmt_vpg(0), "0")
        self.assertEqual(mc.fmt_vpg(None), "")


class MicrocountColumnTest(DiaRUGATestCase):

    def test_관찰을_더할_때는_수를_더한_뒤_나눈다(self):
        a = Slide(mc_valves=100, mc_fields=300)
        b = Slide(mc_valves=20, mc_fields=100)
        col = mc.column([a, b])
        self.assertEqual((col["valves"], col["fields"]), (120, 400))
        self.assertAlmostEqual(col["vpg"], mc.valves_per_g(120, 400))
        # 관찰마다의 값을 평균하면 이 값이 안 나온다
        avg = (mc.valves_per_g(100, 300) + mc.valves_per_g(20, 100)) / 2
        self.assertNotAlmostEqual(col["vpg"], avg)

    def test_빈_관찰은_빼고_몇_개_적었는지_남긴다(self):
        col = mc.column([Slide(mc_valves=50, mc_fields=300), Slide(mc_valves=None)])
        self.assertEqual((col["n_entered"], col["n_obs"], col["valves"]), (1, 2, 50))
        empty = mc.column([Slide(mc_valves=None)])
        self.assertEqual(empty["n_entered"], 0)
        self.assertIsNone(empty["vpg"])

    def test_0개를_적은_관찰은_적은_것이다(self):
        col = mc.column([Slide(mc_valves=0, mc_fields=300)])
        self.assertEqual((col["n_entered"], col["valves"], col["vpg"]), (1, 0, 0))


class MicrocountEditTest(DiaRUGATestCase):

    def setUp(self):
        self.w = fx.make_world(slug="rs23", with_files=False)

    def post(self, **data):
        base = {"slide_name": "", "description": "", "obs_label": "",
                "um_per_pixel_override": "", "sample_code": "", "depth_cm": "",
                "sample_note": "", "core_code": "", "locality_kind": "core",
                "core_kind": "", "core_lat": "", "core_lon": "",
                "core_water_depth": "", "core_collected_at": "", "core_note": "",
                "site_code": "", "site_name": "", "site_region": "",
                "site_area": "ant", "site_lat": "", "site_lon": "", "site_note": ""}
        base.update(data)
        return self.client.post(reverse("dataset_edit", args=["rs23"]), base)

    def test_기본값은_시야_300_각_수_비어_있음(self):
        s = Slide.objects.get(slug="rs23")
        self.assertEqual(s.mc_fields, 300)
        self.assertIsNone(s.mc_valves)

    def test_적으면_저장된다(self):
        self.post(mc_fields="300", mc_valves="412", mc_note="11-29 가운데")
        s = Slide.objects.get(slug="rs23")
        self.assertEqual((s.mc_fields, s.mc_valves, s.mc_note), (300, 412, "11-29 가운데"))

    def test_0을_적으면_0이고_비우면_안_셌다로_돌아간다(self):
        self.post(mc_fields="300", mc_valves="0")
        self.assertEqual(Slide.objects.get(slug="rs23").mc_valves, 0)
        self.post(mc_fields="300", mc_valves="")
        self.assertIsNone(Slide.objects.get(slug="rs23").mc_valves)

    def test_칸이_안_오면_적은_수를_그대로_둔다(self):
        """이 칸을 모르는 옛 화면의 저장이 적은 수를 지우면 안 된다."""
        Slide.objects.filter(slug="rs23").update(mc_valves=77, mc_fields=250,
                                                 mc_note="남김")
        self.post()
        s = Slide.objects.get(slug="rs23")
        self.assertEqual((s.mc_valves, s.mc_fields, s.mc_note), (77, 250, "남김"))

    def test_음수는_받지_않는다(self):
        self.post(mc_fields="300", mc_valves="-3")
        self.assertIsNone(Slide.objects.get(slug="rs23").mc_valves)

    def test_화면에_칸과_처리_조건이_보인다(self):
        Slide.objects.filter(slug="rs23").update(mc_valves=150)
        r = self.client.get(reverse("dataset_edit", args=["rs23"]))
        self.assertContains(r, 'name="mc_valves"')
        self.assertContains(r, "현미경 계수")
        self.assertContains(r, "valves/g")
        if mc.BEAKER_DIAMETER_PROVISIONAL:
            self.assertContains(r, "임시값")
        else:
            self.assertNotContains(r, "임시값")


class MicrocountTallyTest(DiaRUGATestCase):
    """산출표 — 현미경 계수는 따로 붙고, 기존 숫자는 하나도 안 바뀐다."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        cls.w = fx.make_world(slug="a", depth_cm=71.0, n_candidates=4)
        k = cls.w.keys()
        fx.add_review(cls.w.vp, k[0], species="Thalassiosira gracilis")
        fx.add_review(cls.w.vp, k[2], species="Fragilariopsis curta")
        for vp in cls.w.viewpoints:
            fx.review_done(vp)

    def _numbers(self, t):
        keep = ("n_identified", "n_counted", "n_frag", "n_detected", "n_scope",
                "n_supp", "per_species")
        return [{k: c.get(k) for k in keep} for c in t["cols"]]

    def test_적어도_뷰어의_셈은_그대로다(self):
        before = tally.locality_table("RS23", "GC03")
        Slide.objects.filter(slug="a").update(mc_valves=999, mc_fields=10)
        after = tally.locality_table("RS23", "GC03")
        self.assertEqual(self._numbers(before), self._numbers(after))
        self.assertFalse(before["mc_any"])
        self.assertTrue(after["mc_any"])
        self.assertEqual(after["cols"][0]["mc"]["valves"], 999)

    def test_안_적었으면_현미경_계수_줄이_없다(self):
        r = self.client.get(reverse("tally", args=["RS23", "GC03"]))
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "1 g 당 각 수")
        csv = self.client.get(reverse("tally", args=["RS23", "GC03"]) + "?format=csv")
        self.assertNotIn("microscope count", csv.content.decode("utf-8-sig"))

    def test_적었으면_화면과_CSV_에_따로_나온다(self):
        Slide.objects.filter(slug="a").update(mc_valves=120, mc_fields=300)
        r = self.client.get(reverse("tally", args=["RS23", "GC03"]))
        self.assertContains(r, "현미경 계수")
        self.assertContains(r, "120/300")
        self.assertContains(r, mc.fmt_vpg(mc.valves_per_g(120, 300)))
        body = self.client.get(reverse("tally", args=["RS23", "GC03"])
                               + "?format=csv").content.decode("utf-8-sig")
        self.assertIn("(mc whole valves - no fragments),120", body)
        self.assertIn("(mc fields),300", body)


class MicrocountPlotTest(DiaRUGATestCase):
    """산출 그래프의 현미경 계수 패널 — 1 g 당 각 수 (P37 · 사용자 11-30 「(a)」)."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        a = fx.make_world(slug="a", depth_cm=71.0, n_candidates=4)
        b = fx.make_world(slug="b", depth_cm=231.0, sample_code="231cm",
                          n_candidates=4)
        for w in (a, b):
            for vp in w.viewpoints:
                fx.review_done(vp)

    def mc_panels(self):
        import re
        import xml.etree.ElementTree as ET
        html = self.client.get(reverse("tally", args=["RS23", "GC03"])
                               + "?view=plot").content.decode()
        m = re.search(r"<svg [^>]*font-family=.*?</svg>", html, re.S)
        self.assertIsNotNone(m)
        root = ET.fromstring(m.group(0))      # 파싱해서 본다 — 문자열이 있다 ≠ 그려진다
        ns = "{http://www.w3.org/2000/svg}"
        return [g for g in root.findall(f"{ns}g") if g.get("data-kind") == "mc"], ns

    def test_안_적었으면_패널이_없다(self):
        ps, _ = self.mc_panels()
        self.assertEqual(ps, [])

    def test_적은_열에만_점이_찍히고_단위가_자릿수를_따른다(self):
        Slide.objects.filter(slug="a").update(mc_valves=120, mc_fields=300)
        ps, ns = self.mc_panels()
        self.assertEqual(len(ps), 1)
        pts = ps[0].findall(f"{ns}circle[@class='mcpt']")
        self.assertEqual(len(pts), 1)                     # 231 cm 는 안 셌다 — 점 없음
        v = mc.valves_per_g(120, 300)
        e = int(math.floor(math.log10(v)))
        texts = "".join(t.text or "" for t in ps[0].findall(f"{ns}text"))
        self.assertIn(f"×10{mc.sup(e)} valves/g", texts)
        tip = pts[0].find(f"{ns}title").text
        self.assertIn(mc.fmt_vpg(v), tip)
        self.assertIn("120 / 시야 300", tip)
        self.assertEqual(len(ps[0].findall(f"{ns}line[@class='err']")), 1)

    def test_0개를_센_열은_점이_찍힌다(self):
        """0 은 "세었더니 없었다" 다 — 안 센 것(None)처럼 빠지면 안 된다."""
        Slide.objects.filter(slug="a").update(mc_valves=0, mc_fields=300)
        Slide.objects.filter(slug="b").update(mc_valves=50, mc_fields=300)
        ps, ns = self.mc_panels()
        self.assertEqual(len(ps[0].findall(f"{ns}circle[@class='mcpt']")), 2)
