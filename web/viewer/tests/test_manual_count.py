"""사진 없이 적는 계수 (378).

**잡는 것.**
1. 일부 종만 센 수가 비율(%)의 분자·분모에 드는 것
2. 목표에 안 넣는다고 고른 수가 목표를 채우는 것, 넣는다고 고른 수가 안 드는 것
3. 사진 없는 관찰을 더했더니 그 층준의 목표가 두 배가 되는 것
4. 시야당 개체(밀도)·보충 시야·카탈로그가 손으로 적은 수를 따라 움직이는 것
5. 관찰을 합칠 때 계수가 빈 행에 남아 산출표에서 사라지는 것
6. `F. curta` 가 *Fragilariopsis curta* 와 다른 줄로 갈리는 것
"""
import csv
import io

from django.urls import reverse

from .base import DiaRUGATestCase
from . import factories as fx
from .. import data, manualcount, observations, tally
from ..models import ManualCount, Slide

CURTA = "Fragilariopsis curta"
SEP = "Fragilariopsis separanda"


class ManualBase(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        # round · round_frag · rod · rod_frag → 완형 2 · 파편 2
        cls.w = fx.make_world(slug="a", n_candidates=4)
        k = cls.w.keys()
        fx.add_review(cls.w.vp, k[0], species="Thalassiosira gracilis")
        fx.add_review(cls.w.vp, k[2], species=CURTA)
        fx.review_done(cls.w.vp)
        cls.loc = cls.w.locality
        cls.url = reverse("manual_counts", args=[cls.loc.site.code, cls.loc.code])

    def form(self, **kw):
        d = {"target": "slide:a", "sp": [CURTA, SEP], "n": ["8", "3"],
             "complete": "1", "in_goal": "1", "n_views": "12"}
        d.update(kw)
        return {k: v for k, v in d.items() if v is not None}

    def save(self, **kw):
        r = self.client.post(self.url, self.form(**kw))
        self.assertEqual(r.status_code, 302, r.content.decode()[:3000]
                         if r.status_code != 302 else "")
        return ManualCount.objects.order_by("-id").first()

    def table(self, **kw):
        return tally.locality_table(self.loc.site.code, self.loc.code, **kw)

    def cell(self, name, t=None):
        t = t or self.table()
        return next(r for r in t["rows"] if r["name"] == name)["cells"][0]


class ManualTallyTest(ManualBase):

    def test_기존_관찰에_더하면_종_수와_비율에_든다(self):
        self.save()
        t = self.table()
        x = self.cell(CURTA, t)
        self.assertEqual((x["n"], x["photo"], x["man"]), (9, 1, 8))
        # 분모 = 사진 2 + 직접 11
        self.assertEqual(x["pct"], round(100 * 9 / 13, 1))
        self.assertEqual(self.cell(SEP, t)["n"], 3)
        c = t["cols"][0]
        self.assertEqual((c["n_identified"], c["n_counted"]), (13, 13))
        self.assertEqual((c["goal_hit"], c["goal_n"]), (13, 200))

    def test_일부_종만_센_것은_개체_수로만_보인다(self):
        self.save(complete="0")
        t = self.table()
        x = self.cell(CURTA, t)
        self.assertEqual((x["n"], x["part"]), (9, 8))
        self.assertEqual(x["pct"], 50.0, "일부 종만 센 수가 비율에 들었다")
        s = self.cell(SEP, t)
        self.assertEqual((s["n"], s["pct"]), (3, None))
        c = t["cols"][0]
        self.assertEqual((c["n_identified"], c["n_counted"], c["n_partial"]), (2, 2, 11))
        self.assertEqual(tally.taxon_values(t["cols"], CURTA), [50.0])

    def test_두_고르기는_서로_상관없다(self):
        for complete in "10":
            for goal, hit in (("1", 13), ("0", 2)):
                e = self.save(complete=complete, in_goal=goal)
                c = self.table()["cols"][0]
                self.assertEqual(c["goal_hit"], hit, (complete, goal))
                self.assertEqual(c["n_counted"], 13 if complete == "1" else 2)
                manualcount.delete(e)

    def test_목표를_채우면_미달이_풀리고_사진은_안_줄어든다(self):
        self.save(n=["200", "3"])
        c = self.table()["cols"][0]
        self.assertTrue(c["reached"])
        self.assertEqual((c["goal_hit"], c["n_photo"], c["n_scope"]), (205, 2, 1))
        self.assertEqual(tally.supplement_vps(self.w.slide), set())

    def test_새_관찰로_더해도_층준의_목표는_하나다(self):
        e = self.save(target=f"new:{self.w.sample.pk}", n=["150", "48"])
        self.assertEqual((e.slide.image_dir, e.slide.sample), ("", self.w.sample))
        c = self.table()["cols"][0]
        self.assertEqual((c["n_obs"], c["goal_hit"], c["goal_n"]), (2, 200, 200))
        self.assertTrue(c["reached"])
        cols = self.table(split_obs=True)["cols"]
        self.assertEqual([(x["goal_hit"], x["goal_n"]) for x in cols],
                         [(2, 200), (198, 200)])

    def test_남의_목표를_넘친_수로_채우지_않는다(self):
        """관찰 A 에 적은 수가 A 의 목표를 넘어도 B 의 모자란 것을 채우지 않는다."""
        b = fx.make_world(slug="b", n_candidates=4)
        fx.review_done(b.vp)
        self.save(n=["500", "3"])
        c = self.table()["cols"][0]
        self.assertEqual(c["goal_n"], 400)
        self.assertFalse(c["reached"])

    def test_시야당_개체와_파편_비율은_사진만_본다(self):
        before = self.table()["cols"][0]
        self.save()
        t = self.table()
        c = t["cols"][0]
        self.assertEqual((c["n_photo"], c["frag_pct"]),
                         (before["n_counted"], before["frag_pct"]))
        svg = tally.plot(t, [])["svg"]
        self.assertIn("<title>2</title>", svg)
        self.assertIn("직접 입력한 11개 포함", svg)

    def test_E_목표는_Eucampia_만_센다(self):
        self.save(sp=["Eucampia antarctica var. recta", CURTA], n=["7", "50"])
        c = self.table(goal_key="E")["cols"][0]
        self.assertEqual(c["goal_hit"], 7)
        t = self.table()
        self.assertEqual(self.cell("Eucampia antarctica", t)["n"], 7)
        self.assertEqual(t["cols"][0]["per_variety"], {"recta": 7})

    def test_안_적었으면_예전_수_그대로다(self):
        t = self.table()
        self.assertFalse(t["man_any"])
        self.assertNotIn("manual", tally.table_csv(t))
        self.assertEqual(t["cols"][0]["n_counted"], 2)

    def test_CSV_가_직접_입력을_갈라_적는다(self):
        self.save()
        self.save(complete="0", in_goal="0", sp=[CURTA], n=["5"])
        rows = {r[0]: r[1:] for r in csv.reader(io.StringIO(tally.table_csv(self.table())))}
        self.assertEqual(rows[CURTA], ["14", "14"])
        self.assertEqual(rows[f"({CURTA} - manual entry, included above)"], ["13", "13"])
        self.assertEqual(rows["(manual entry: selected taxa only, not in %)"], ["5", "5"])
        self.assertEqual(rows["(manual entry: counted toward goal)"], ["11", "11"])

    def test_슬라이드_산출표가_지점_산출표와_같다(self):
        self.save(n_unnamed="4")
        self.save(complete="0", sp=["Actinocyclus ingens"], n=["2"])
        st = tally.slide_table(self.w.slide)
        self.assertEqual({r["name"]: r["n"] for r in st["sp_rows"]},
                         {r["name"]: r["total"] for r in self.table()["rows"]})
        whole = sum(c["n"] for c in st["cls_rows"] if c["counted"])
        self.assertEqual(whole, st["col"]["n_counted"])

    def test_비교_화면은_목표와_따로_둔_줄에만_싣는다(self):
        self.save()
        ctx = data.compare_slides(["a"])
        c = ctx["cols"][0]
        self.assertEqual((c["n_counted"], c["goal_hit"], c["n_manual"]), (2, 13, 11))
        self.assertEqual([r["name"] for r in ctx["man_rows"]], [CURTA, SEP])
        self.assertContains(self.client.get(reverse("compare") + "?s=a"), "직접 입력 전부")


class ManualFormTest(ManualBase):

    def test_고르지_않으면_저장하지_않고_적은_것을_돌려준다(self):
        for k in ("complete", "in_goal", "target"):
            r = self.client.post(self.url, self.form(**{k: None}))
            self.assertEqual(r.status_code, 400, k)
            self.assertContains(r, SEP, status_code=400)
        self.assertEqual(ManualCount.objects.count(), 0)

    def test_틀린_수는_거절한다(self):
        for kw in ({"n": ["-1", "3"]}, {"n": ["x", "3"]}, {"n": ["", "3"]},
                   {"sp": ["", SEP]}, {"sp": [CURTA, CURTA]}, {"n": ["0", "0"]},
                   {"counted_on": "2026-13-01"}, {"n_views": "1.5"}):
            r = self.client.post(self.url, self.form(**kw))
            self.assertEqual(r.status_code, 400, kw)
        self.assertEqual(ManualCount.objects.count(), 0)

    def test_남의_지점_관찰에는_못_적는다(self):
        o = fx.make_world(slug="other", loc_code="GC09")
        for t in ("slide:other", f"new:{o.sample.pk}", "slide:없음", "new:x"):
            r = self.client.post(self.url, self.form(target=t))
            self.assertEqual(r.status_code, 400, t)
        self.assertEqual(Slide.objects.count(), 2)

    def test_약자는_하나로_정해질_때만_편다(self):
        f = manualcount.resolve_name
        self.assertEqual(f("F. curta", [CURTA], ["Fragilaria curta"]), (CURTA, ""))
        self.assertEqual(f("F.  separanda", [], [SEP]), (SEP, ""))
        self.assertTrue(f("F. curta", [], [CURTA, "Fragilaria curta"])[1])
        self.assertTrue(f("F. serpenda", [CURTA], [SEP])[1])
        self.assertEqual(f("fragilariopsis Curta", [CURTA], []), (CURTA, ""))
        e = self.save(sp=["F. curta"], n=["8"])
        self.assertEqual(e.rows.get().species, CURTA)

    def test_처음_쓰는_종명은_저장하고_알린다(self):
        r = self.client.post(self.url, self.form(sp=["Fragilariopsis serpenda"], n=["3"]),
                             follow=True)
        self.assertContains(r, "처음 쓰는 종명")
        self.assertEqual(ManualCount.objects.count(), 1)

    def test_고치기는_그_한_건만_바꾼다(self):
        a, b = self.save(), self.save(sp=[SEP], n=["1"])
        self.assertContains(self.client.get(f"{self.url}?edit={a.pk}"), CURTA)
        self.save(entry=str(a.pk), target=None, sp=[CURTA], n=["20"], in_goal="0")
        a.refresh_from_db()
        self.assertEqual([(r.species, r.n) for r in a.rows.all()], [(CURTA, 20)])
        self.assertFalse(a.in_goal)
        self.assertEqual(b.rows.get().n, 1)

    def test_지우면_빈_관찰도_걷고_사진_있는_관찰은_남긴다(self):
        e = self.save(target=f"new:{self.w.sample.pk}")
        self.client.post(self.url, {"act": "delete", "entry": e.pk})
        self.assertEqual(list(Slide.objects.values_list("slug", flat=True)), ["a"])
        e = self.save()
        self.client.post(self.url, {"act": "delete", "entry": e.pk})
        self.assertTrue(Slide.objects.filter(slug="a").exists())
        self.assertEqual(ManualCount.objects.count(), 0)

    def test_설명을_적어_둔_관찰은_안_지운다(self):
        e = self.save(target=f"new:{self.w.sample.pk}")
        Slide.objects.filter(pk=e.slide_id).update(description="메모")
        self.assertFalse(manualcount.delete(ManualCount.objects.get(pk=e.pk)))


class ManualSlideTest(ManualBase):

    def test_사진_없는_관찰의_화면이_전부_열린다(self):
        e = self.save(target=f"new:{self.w.sample.pk}")
        s, l = e.slide.slug, [self.loc.site.code, self.loc.code]
        urls = [reverse(n, args=[s]) for n in ("dataset", "dataset_edit", "slide_tally",
                                               "catalog", "crops", "detections", "api_dataset")]
        urls += [reverse("core", args=l), reverse("tally", args=l), self.url,
                 reverse("tally", args=l) + "?view=plot",
                 reverse("tally", args=l) + "?unit=pct&obs=1",
                 reverse("index") + "?area=all", reverse("compare") + f"?s=a&s={s}",
                 reverse("system_settings")]
        for u in urls:
            r = self.client.get(u)
            self.assertEqual(r.status_code, 200, u)
            self.assertNotIn("이미지 디렉토리를 찾을 수 없다: <code class=\"mono\"></code>",
                             r.content.decode(), u)

    def test_합치면_계수가_따라간다(self):
        e = self.save(target=f"new:{self.w.sample.pk}")
        self.w.slide.um_per_pixel_override = 0.1
        self.w.slide.save()
        p = observations.merge_preview(self.w.slide, e.slide.slug)
        self.assertTrue(p["ok"], p)
        self.assertEqual(p["manual_counts"], 1)
        observations.apply_merge(self.w.slide, e.slide.slug)
        self.assertEqual(self.w.slide.manual_counts.count(), 1)
        self.assertEqual(self.cell(CURTA)["n"], 9)

    def test_사진_없는_관찰은_사진을_못_받는다(self):
        e = self.save(target=f"new:{self.w.sample.pk}")
        self.assertFalse(observations.merge_preview(e.slide, "a")["ok"])
