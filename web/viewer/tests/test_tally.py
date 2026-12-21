"""산출표의 셈 (P34 2·3단계) — 슬라이드 화면 `분류 | 종` 단추.

**여기서 잡는 것은 세는 규칙이 갈라지는 것이다.** 산출표는 비교 화면(202·204)과
같은 SQL(`per_sp`)과 같은 파편 비율 식(`data.count_column`)을 쓴다 — 두 화면이
같은 슬라이드에 다른 수를 내면 보고서에 어느 쪽을 실을지 묻게 된다.

사용자가 정한 것(11-13): **파편은 세지 않는다**(파편에 붙은 종명도) · 분모는
**종명이 붙은 개체** · 파편은 비율 한 줄로만.
"""
import json
import re

from django.urls import reverse

from .base import DiaRUGATestCase
from . import factories as fx
from .. import data, tally
from ..models import Slide


def _done(w):
    for vp in w.viewpoints:
        fx.review_done(vp)


class TallyColumnTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        # 후보 넷 = round · round_frag · rod · rod_frag (CLASSES 차례)
        cls.w = fx.make_world(slug="a", depth_cm=71.0, n_candidates=4)
        k = cls.w.keys()
        fx.add_review(cls.w.vp, k[0], species="Thalassiosira gracilis")
        fx.add_review(cls.w.vp, k[1], species="Thalassiosira gracilis")   # 파편
        fx.add_review(cls.w.vp, k[2], species="Fragilariopsis curta")
        fx.add_review(cls.w.vp, k[3], species="Fragilariopsis curta")     # 파편
        _done(cls.w)

    def col(self, slug="a"):
        return tally.column(data.dataset_detail(slug))

    def test_파편에_붙은_종명은_안_센다(self):
        c = self.col()
        self.assertEqual(c["per_species"], {"Thalassiosira gracilis": 1,
                                            "Fragilariopsis curta": 1})
        self.assertEqual(c["n_identified"], 2)
        self.assertEqual(c["n_frag"], 2)

    def test_파편_비율이_비교_화면과_같다(self):
        """식을 한 자리에 뒀다(`count_column`). 갈라지면 여기서 잡힌다."""
        c = self.col()
        cmp_col = data.compare_slides(["a"])["cols"][0]
        for k in ("n_counted", "n_frag", "frag_pct", "n_detected"):
            self.assertEqual(c[k], cmp_col[k], k)
        self.assertEqual(c["frag_pct"], 50.0)

    def test_동정률과_종명_없음(self):
        c = self.col()
        self.assertEqual((c["n_counted"], c["n_identified"], c["n_unnamed"]), (2, 2, 0))
        self.assertEqual(c["id_pct"], 100.0)

    def test_검토를_안_마친_시야의_종명은_안_센다(self):
        """산출은 검토를 마친 시야만 센다(P32 ③) — 산출표도 같은 규칙이다."""
        w = fx.make_world(slug="raw", depth_cm=10.0, sample_code="10cm",
                          n_candidates=3)
        fx.add_review(w.vp, w.keys()[2], species="Fragilariopsis curta")
        c = self.col("raw")
        self.assertEqual(c["n_identified"], 0)
        self.assertEqual(c["per_species"], {})

    def test_api_가_여전히_JSON_으로_나간다(self):
        """집계가 `/api/d/<slug>.json` 으로 그대로 나간다 — 튜플 열쇠를 실으면 죽는다."""
        r = self.client.get(reverse("api_dataset", args=["a"]))
        self.assertEqual(r.status_code, 200)
        body = json.loads(r.content)
        self.assertIn({"cls": "rod", "species": "Fragilariopsis curta", "n": 1},
                      body["species_counts"])


class SpeciesBarsTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        # 분류를 한 바퀴 돌고 round 가 한 번 더 → round 둘 · rod 하나 …
        cls.w = fx.make_world(slug="b", depth_cm=50.0,
                              n_candidates=len(fx.CLASSES) + 1)
        keys = cls.w.keys()
        cls_of = {k: fx.CLASSES[i % len(fx.CLASSES)][0] for i, k in enumerate(keys)}
        rounds = [k for k in keys if cls_of[k] == "round"]
        rod = next(k for k in keys if cls_of[k] == "rod")
        # 같은 종명이 분류 둘에 걸친다 — 종 막대는 하나로 더한다
        for k in rounds:
            fx.add_review(cls.w.vp, k, species="Eucampia antarctica")
        fx.add_review(cls.w.vp, rod, species="Eucampia antarctica")
        _done(cls.w)

    def setUp(self):
        self.html = self.client.get(reverse("dataset", args=["b"])).content.decode()
        self.ctx = data.dataset_detail("b")

    def test_분류_둘에_걸친_종명은_막대_하나다(self):
        bars = self.ctx["species_bars"]
        self.assertEqual([(b["label"], b["n"]) for b in bars],
                         [("Eucampia antarctica", 3)])
        # 색은 가장 많이 붙은 분류(round 둘)의 마스크 색
        self.assertEqual(bars[0]["cls"], "round")
        self.assertEqual(bars[0]["color"], "60,220,120")
        self.assertEqual(bars[0]["share"], 100.0)

    def test_화면에_종_막대가_서버에서_그려진다(self):
        self.assertEqual(len(re.findall(r'<div class="cbar spbar"', self.html)),
                         len(self.ctx["species_bars"]))
        self.assertIn("Eucampia antarctica", self.html)

    def test_종_쪽은_처음에_감춰져_있다(self):
        """처음은 `분류`. 종 칸은 `hidden` 으로 내려간다 — CSS 가 그것을 지는지는
        `.axpane[hidden]` 규칙이 막는다(`.cbars` 의 `display: grid` 가 이긴다)."""
        m = re.search(r'<div class="axpane" data-ax="sp"( hidden)?>', self.html)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), " hidden")
        self.assertIn(".dsstats .axpane[hidden] { display: none; }", self.html)

    def test_종명_없음이_적힌다(self):
        tc = self.ctx["tally_col"]
        self.assertEqual(tc["n_unnamed"], tc["n_counted"] - tc["n_identified"])
        self.assertRegex(self.html, r"종명 없음 <b>%d</b>" % tc["n_unnamed"])


class NoSpeciesTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        cls.w = fx.make_world(slug="c", n_candidates=2)
        _done(cls.w)

    def test_종명이_없으면_안내가_뜬다(self):
        html = self.client.get(reverse("dataset", args=["c"])).content.decode()
        self.assertIn("종명이 붙은 개체가 아직 없습니다", html)
        self.assertNotIn('class="cbar spbar"', html)


class LocalityTableTest(DiaRUGATestCase):
    """지점 산출표 (P34 4단계) — 열은 시료, 줄은 종."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        # 71 cm 에 관찰 둘 (같은 시료) — 후보 넷 = round · round_frag · rod · rod_frag
        a1 = fx.make_world(slug="a1", depth_cm=71.0, n_candidates=4)
        k = a1.keys()
        fx.add_review(a1.vp, k[0], species="Thalassiosira gracilis")
        fx.add_review(a1.vp, k[2], species="Fragilariopsis curta")
        fx.add_review(a1.vp, k[3], species="Fragilariopsis curta")       # 파편
        a2 = fx.make_world(slug="a2", depth_cm=71.0, n_candidates=4)
        fx.add_review(a2.vp, a2.keys()[2], species="Fragilariopsis curta")
        b = fx.make_world(slug="b", depth_cm=231.0, sample_code="231cm",
                          n_candidates=4)
        fx.add_review(b.vp, b.keys()[0], species="Actinocyclus actinochilus")
        fx.add_review(b.vp, b.keys()[2], species="Actinocyclus ingens")
        # 집계 제외 관찰 — 산출표에서 빠진다
        x = fx.make_world(slug="x", depth_cm=300.0, sample_code="300cm",
                          n_candidates=4)
        fx.add_review(x.vp, x.keys()[0], species="Eucampia antarctica")
        x.slide.exclude_from_totals = True
        x.slide.save()
        # Smear 관찰 — 집계 제외를 안 켜도 산출표에서 빠진다 (11-30)
        sm = fx.make_world(slug="sm", depth_cm=231.0, sample_code="231cm",
                           n_candidates=4)
        fx.add_review(sm.vp, sm.keys()[0], species="Eucampia antarctica")
        sm.slide.obs_label = " smear "
        sm.slide.save()
        for w in (a1, a2, b, x, sm):
            _done(w)

    def t(self, **kw):
        return tally.locality_table("RS23", "GC03", **kw)

    def test_열은_시료이고_관찰은_더한다(self):
        t = self.t()
        self.assertEqual([c["head"] for c in t["cols"]], ["71 cm", "231 cm"])
        self.assertEqual([c["n_obs"] for c in t["cols"]], [2, 1])
        self.assertEqual(t["n_excluded"], 1)

    def test_Smear_관찰은_빠진다(self):
        t = self.t()
        self.assertEqual(t["n_obs_excluded"], 1)
        self.assertNotIn("sm", [s for c in t["cols"] for s in c["slugs"]])
        self.assertNotIn("Eucampia antarctica", [r["name"] for r in t["rows"]])
        self.assertNotIn("Eucampia antarctica", tally.table_csv(t))

    def test_줄은_속_알파벳순이고_윗줄과_같은_속은_줄인다(self):
        rows = self.t()["rows"]
        self.assertEqual([r["name"] for r in rows],
                         ["Actinocyclus actinochilus", "Actinocyclus ingens",
                          "Fragilariopsis curta", "Thalassiosira gracilis"])
        self.assertEqual([r["short"] for r in rows],
                         ["Actinocyclus actinochilus", "A. ingens",
                          "Fragilariopsis curta", "Thalassiosira gracilis"])

    def test_파편은_안_세고_집계_제외는_빠진다(self):
        t = self.t()
        cur = next(r for r in t["rows"] if r["name"] == "Fragilariopsis curta")
        self.assertEqual([x["n"] for x in cur["cells"]], [2, 0])
        self.assertNotIn("Eucampia antarctica", [r["name"] for r in t["rows"]])

    def test_퍼센트의_분모는_그_열의_종명_붙은_개체다(self):
        t = self.t()
        c71 = t["cols"][0]
        self.assertEqual(c71["n_identified"], 3)
        cur = next(r for r in t["rows"] if r["name"] == "Fragilariopsis curta")
        self.assertEqual(cur["cells"][0]["pct"], 66.7)

    def test_더한_열의_파편_비율은_더한_수에서_다시_낸다(self):
        """비율을 평균하지 않는다 — 관찰 둘의 수를 더해 비교 화면 식으로 낸다."""
        c71 = self.t()["cols"][0]
        a1 = data.compare_slides(["a1"])["cols"][0]
        a2 = data.compare_slides(["a2"])["cols"][0]
        want = round(100.0 * (a1["n_frag"] + a2["n_frag"])
                     / (a1["n_detected"] + a2["n_detected"]), 1)
        self.assertEqual(c71["frag_pct"], want)

    def test_관찰마다_가를_수_있다(self):
        t = self.t(split_obs=True)
        self.assertEqual(len(t["cols"]), 3)
        self.assertEqual([c["slugs"] for c in t["cols"]], [["a1"], ["a2"], ["b"]])

    def test_화면_0은_빈칸이고_관찰_하나인_열만_카탈로그로_간다(self):
        html = self.client.get(reverse("tally", args=["RS23", "GC03"])).content.decode()
        self.assertIn(reverse("catalog", args=["b"]) + "?q=Actinocyclus%20ingens", html)
        # 71 cm 은 관찰 둘을 더한 열 — 어느 관찰로 갈지 고를 근거가 없다
        self.assertNotIn(reverse("catalog", args=["a1"]) + "?q=", html)
        self.assertRegex(html, r'<td class="n"></td>')
        self.assertIn("<i>A. ingens</i>", html)

    def test_CSV_는_줄이지_않고_0도_적는다(self):
        r = self.client.get(reverse("tally", args=["RS23", "GC03"]) + "?format=csv")
        self.assertEqual(r.status_code, 200)
        self.assertIn("attachment", r["Content-Disposition"])
        body = r.content.decode("utf-8")
        self.assertTrue(body.startswith("﻿"))
        lines = body.lstrip("﻿").splitlines()
        self.assertEqual(lines[0], "species,71 cm,231 cm,total")
        self.assertIn("Actinocyclus ingens,0,1,1", lines)
        self.assertIn("Fragilariopsis curta,2,0,2", lines)

    def test_목표_달성률은_완형을_목표로_나눈다(self):
        # 71 cm 는 관찰 둘을 더해 완형 넷, 231 cm 는 둘 (260). **관찰마다 따로
        # 끊으므로 더한 열의 목표도 관찰 수만큼이다** (P36) — 지점 설정 저해상도 200
        t = self.t()
        self.assertEqual([c["goal_n"] for c in t["cols"]], [400, 200])
        self.assertEqual([c["target_pct"] for c in t["cols"]], [1.0, 1.0])
        self.assertEqual([c["reached"] for c in t["cols"]], [False, False])
        url = reverse("tally", args=["RS23", "GC03"])
        html = self.client.get(url + "?target=300").content.decode()
        self.assertIn("4/600", html)
        self.assertIn("미달", html)
        self.assertIn("목표 달성률", html)
        csv_ = self.client.get(url + "?format=csv&target=200").content.decode()
        self.assertIn("(goal attainment %),1.0,1.0,", csv_)
        self.assertIn("(goal reached),no,no,", csv_)

    def test_지점_화면에서_산출표로_간다(self):
        html = self.client.get(reverse("core", args=["RS23", "GC03"])).content.decode()
        self.assertIn(f'href="{reverse("tally", args=["RS23", "GC03"])}"', html)

    def test_없는_지점은_404(self):
        r = self.client.get(reverse("tally", args=["RS23", "NOPE"]))
        self.assertEqual(r.status_code, 404)


class TallyPlotTest(DiaRUGATestCase):
    """산출 그래프 (P34 5단계)."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        # 71 cm: round(T. gracilis) · rod(F. curta) · 파편 둘
        a = fx.make_world(slug="a", depth_cm=71.0, n_candidates=4)
        fx.add_review(a.vp, a.keys()[0], species="Thalassiosira gracilis")
        fx.add_review(a.vp, a.keys()[2], species="Fragilariopsis curta")
        # 231 cm: 종명 없음 — 종 패널에 점이 없어야 한다(0 이 아니다)
        b = fx.make_world(slug="b", depth_cm=231.0, sample_code="231cm",
                          n_candidates=4)
        # 369 cm: F. curta 하나
        c = fx.make_world(slug="c", depth_cm=369.0, sample_code="369cm",
                          n_candidates=4)
        fx.add_review(c.vp, c.keys()[2], species="Fragilariopsis curta")
        for w in (a, b, c):
            _done(w)
        cls.loc = a.locality

    def url(self, qs=""):
        return reverse("tally", args=["RS23", "GC03"]) + "?view=plot" + qs

    def panels(self, html):
        import xml.etree.ElementTree as ET
        m = re.search(r"<svg [^>]*font-family=.*?</svg>", html, re.S)   # 머리줄 아이콘 svg 를 피한다
        self.assertIsNotNone(m)
        root = ET.fromstring(m.group(0))        # **파싱해서 본다** — 문자열이 있다 ≠ 그려진다
        ns = "{http://www.w3.org/2000/svg}"
        return [(g.get("data-kind"), len(g.findall(f"{ns}path[@class='pt']")),
                 "".join(t.text or "" for t in g.findall(f"{ns}text")[:2]))
                for g in root.findall(f"{ns}g")]

    def test_분모가_종은_종명_분류는_세는_개체다(self):
        t = tally.locality_table("RS23", "GC03")
        sp = tally.taxon_values(t["cols"], "Fragilariopsis curta")
        self.assertEqual(sp, [50.0, None, 100.0])          # 231 은 분모 없음
        crs = tally.taxon_values(t["cols"], "cls:rod")
        self.assertEqual(crs, [50.0, 50.0, 50.0])          # 세는 개체 둘 중 rod 하나

    def test_FCC_는_두_종의_합을_종명_붙은_개체로_나눈다(self):
        # 사용자 11-15 — FCC complex = F. curta + F. cylindrus
        t = tally.locality_table("RS23", "GC03")
        self.assertEqual(tally.taxon_values(t["cols"], "grp:fcc"), [50.0, None, 100.0])
        # cylindrus 를 하나 얹으면 분자에 더해진다(분모도 그 개체만큼 는다)
        c = t["cols"][0]
        c["per_species"]["Fragilariopsis cylindrus"] = 2
        c["n_identified"] += 2
        self.assertEqual(tally.taxon_values(t["cols"], "grp:fcc")[0], 75.0)
        self.assertEqual(tally.taxon_values(t["cols"], "grp:없는것"), [None] * 3)
        lab = tally.taxon_label("grp:fcc")
        self.assertEqual((lab["name"], lab["note"]),
                         ("FCC complex", "F. curta + F. cylindrus"))

    def test_FCC_가_기본_그래프에_있다(self):
        self.assertIn("grp:fcc", tally.DEFAULT_TAXA)
        ps = self.panels(self.client.get(self.url()).content.decode())
        fcc = [p for p in ps if p[2].startswith("FCC")]
        self.assertEqual(len(fcc), 1)
        self.assertEqual(fcc[0][1], 2)                     # 71 · 369 — 231 은 분모 없음

    def test_고른_것이_없으면_전역_기본(self):
        ps = self.panels(self.client.get(self.url()).content.decode())
        self.assertEqual(len(ps), len(tally.DEFAULT_TAXA) + 2)
        # 기본 여섯의 끝이 CRS — 이름은 `ClassDef.short` 다(운영은 `CRS`, 시험
        # 자료는 다른 약칭이라 글자를 박지 않고 그 칸에서 읽는다)
        want = tally.taxon_label("cls:chaetoceros")["name"]
        self.assertTrue(ps[-3][2].startswith(want), ps[-3])

    def test_점은_분모가_있는_시료에만(self):
        ps = self.panels(self.client.get(
            self.url("&pick=1&sp=Fragilariopsis+curta")).content.decode())
        self.assertEqual(len(ps), 3)                       # 종 하나 + 동정률 + 시야당
        self.assertEqual(ps[0][1], 2)                      # 71 · 369 — 231 은 없다
        self.assertEqual(ps[1][1], 3)                      # 동정률은 세 시료 다

    def tgt(self, html):
        """동정률 패널의 목표 글자 (260) — 파싱해서 본다."""
        import xml.etree.ElementTree as ET
        m = re.search(r"<svg [^>]*font-family=.*?</svg>", html, re.S)
        ns = "{http://www.w3.org/2000/svg}"
        return [t.text for t in ET.fromstring(m.group(0)).iter(f"{ns}text")
                if t.get("class") == "tgt"]

    def test_동정률_점마다_완형_수와_목표_달성률(self):
        # 시료마다 세는 개체(완형) 둘 — 파편 둘은 안 든다
        # 목표는 지점 설정(저해상도 200)이 기본이고, 못 닿으면 「미달」 (P36)
        got = self.tgt(self.client.get(self.url()).content.decode())
        self.assertEqual(got, ["2/200", "1% 미달"] * 3)

    def test_목표를_고르면_글자와_단추_주소가_따라간다(self):
        html = self.client.get(
            self.url("&pick=1&sp=Fragilariopsis+curta&target=200")).content.decode()
        self.assertEqual(self.tgt(html), ["2/200", "1% 미달"] * 3)
        # 다른 목표 단추가 고른 종을 잃지 않는다
        self.assertRegex(html, r'href="\?[^"]*sp=Fragilariopsis\+curta[^"]*target=300')
        # 직접 입력 폼도 고른 종을 숨은 칸으로 싣는다
        self.assertIn('<input type="hidden" name="sp" value="Fragilariopsis curta">', html)

    def test_못_읽은_목표는_지점_설정으로_세고_말한다(self):
        for raw in ("abc", "0", "-3", str(tally.GOAL_MAX + 1)):
            key, err = tally.parse_goal(raw)
            self.assertEqual(key, "site", raw)
            self.assertTrue(err, raw)
        for raw, want in ((None, "site"), ("", "site"), ("site", "site"), ("all", "all"),
                          ("E", "E"), ("e", "E"), ("1000", "1000"), ("150", "150")):
            self.assertEqual(tally.parse_goal(raw), (want, ""), raw)
        html = self.client.get(self.url("&target=abc")).content.decode()
        self.assertEqual(self.tgt(html)[0], "2/200")
        self.assertIn("읽지 못해 지점 설정으로", html)
        # 직접 적은 1000 은 그대로 받는다 — 단추에 없는 값이라 입력 칸에 남는다
        html = self.client.get(self.url("&target=1000")).content.decode()
        self.assertEqual(self.tgt(html)[0], "2/1000")
        self.assertRegex(html, r'name="target"[^>]*value="1000"')

    def test_촘촘하면_글자를_안_적는다(self):
        # 축이 0~400 cm 인데 두 시료가 1 cm 떨어져 있으면 글자가 겹친다 — 점의
        # title 에만 남는다(축은 자료 범위에 맞춰 펴지므로 셋을 다 몰면 안 된다)
        t = tally.locality_table("RS23", "GC03")
        for c, d in zip(t["cols"], (0.0, 1.0, 400.0)):
            c["depth_cm"] = d
        svg = tally.plot(t, [])["svg"]
        self.assertNotIn('class="tgt"', svg)
        self.assertIn("완형 2/200", svg)

    def test_pick_만_있고_종이_없으면_다_끈_것이다(self):
        ps = self.panels(self.client.get(self.url("&pick=1")).content.decode())
        self.assertEqual(len(ps), 2)

    def test_차례는_주소가_아니라_목록의_차례다(self):
        a = self.client.get(self.url("&pick=1&sp=Thalassiosira+gracilis&sp=Fragilariopsis+curta")).content
        b = self.client.get(self.url("&pick=1&sp=Fragilariopsis+curta&sp=Thalassiosira+gracilis")).content
        self.assertEqual(self.panels(a.decode()), self.panels(b.decode()))

    def test_설정과_지점_목록이_기본을_바꾼다(self):
        from ..models import Setting
        Setting.objects.create(key=tally.SETTING_KEY, value=["Fragilariopsis curta"])
        self.assertEqual(len(self.panels(self.client.get(self.url()).content.decode())), 3)
        self.loc.tally_taxa = ["Thalassiosira gracilis", "cls:rod"]
        self.loc.save()
        self.assertEqual(len(self.panels(self.client.get(self.url()).content.decode())), 4)

    def test_저장은_POST_로만_하고_비우면_전역으로(self):
        save = reverse("tally_taxa_save", args=["RS23", "GC03"])
        self.assertEqual(self.client.get(save).status_code, 405)
        r = self.client.post(save, {"sp": ["Fragilariopsis curta", "cls:rod", "cls:rod"]})
        self.assertEqual(r.status_code, 302)
        self.loc.refresh_from_db()
        self.assertEqual(self.loc.tally_taxa, ["Fragilariopsis curta", "cls:rod"])
        self.client.post(save, {"reset": "1"})
        self.loc.refresh_from_db()
        self.assertEqual(self.loc.tally_taxa, [])

    def test_SVG_내려받기(self):
        r = self.client.get(self.url("&pick=1&sp=Fragilariopsis+curta&format=svg"))
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r["Content-Type"].startswith("image/svg+xml"))
        self.assertIn("attachment", r["Content-Disposition"])
        self.assertTrue(r.content.startswith(b"<svg "))

    def test_코어_자료를_같은_축에_얹는다(self):
        from ..models import CorePoint, CoreSeries
        cs = CoreSeries.objects.create(locality=self.loc, key="opal", label="Opal", unit="%")
        for mm, v in ((0, 10.0), (2000, 20.0), (4000, 15.0)):
            CorePoint.objects.create(series=cs, depth_mm=mm, value=v)
        ps = self.panels(self.client.get(
            self.url("&pick=1&series=opal&series=nope")).content.decode())
        self.assertEqual([k for k, _, _ in ps], ["core", "pct", "pct"])


class TallyOutcropPlotTest(DiaRUGATestCase):
    """노두는 cm 축을 안 그린다 — 시료 차례를 같은 간격으로."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        for no, slug in ((1, "o1"), (2, "o2")):
            w = fx.make_world(slug=slug, kind="outcrop", area="kr", site_code="BP",
                              loc_code="BP09", sample_code=f"090{no}", n_candidates=3)
            fx.add_review(w.vp, w.keys()[2], species="Paralia sulcata")
            _done(w)

    def test_축이_시료_차례다(self):
        html = self.client.get(reverse("tally", args=["BP", "BP09"])
                               + "?view=plot&pick=1&sp=Paralia+sulcata").content.decode()
        self.assertIn("시료 차례", html)
        self.assertNotIn("깊이 (cm)", html)
        self.assertNotIn("코어 자료 (같은 깊이 축)", html)


class SlideTallyTest(DiaRUGATestCase):
    """슬라이드 산출표 화면 (261) — 슬라이드 화면 `종` 쪽과 같은 셈을 펼친 것."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        # 후보 여덟 = round · round_frag · rod · rod_frag · eucampia · chaetoceros ·
        # rhizosolenia · dactyliosolen (CLASSES 차례) — 세는 것 여섯, 파편 둘
        w = fx.make_world(slug="s", depth_cm=71.0, n_candidates=8)
        k = w.keys()
        fx.add_review(w.vp, k[0], species="Thalassiosira gracilis")
        fx.add_review(w.vp, k[4], species="Thalassiosira gracilis")      # 분류 둘에 걸친 종명
        fx.add_review(w.vp, k[2], species="Fragilariopsis curta")
        fx.add_review(w.vp, k[1], species="Thalassiosira gracilis")      # 파편 — 안 센다
        _done(w)

    def get(self, qs=""):
        return self.client.get(reverse("slide_tally", args=["s"]) + qs)

    def rows(self, html, tid):
        m = re.search(rf'<table class="st" id="{tid}">.*?<tbody>(.*?)</tbody>', html, re.S)
        self.assertIsNotNone(m, tid)
        return [re.sub(r"<[^>]+>", "|", tr) for tr in re.findall(r"<tr.*?</tr>", m.group(1), re.S)]

    def test_종_표는_파편을_안_세고_많은_순이다(self):
        html = self.get().content.decode()
        rs = self.rows(html, "sptable")
        self.assertEqual(len(rs), 2)
        self.assertIn("Thalassiosira gracilis", rs[0])
        self.assertRegex(rs[0], r"(?s)\|2\|.*\|66\.7\|.*\|33\.3\|")   # 종명 3 중 2 · 완형 6 중 2
        self.assertIn("Fragilariopsis curta", rs[1])

    def test_속_알파벳순(self):
        rs = self.rows(self.get("?sort=name").content.decode(), "sptable")
        self.assertIn("Fragilariopsis curta", rs[0])

    def test_분류_표는_분류_안의_동정률과_파편을_가른다(self):
        st = tally.slide_table(Slide.objects.get(slug="s"))
        by = {c["key"]: c for c in st["cls_rows"]}
        self.assertEqual((by["round"]["n"], by["round"]["id_pct"]), (1, 100.0))
        self.assertEqual((by["chaetoceros"]["n"], by["chaetoceros"]["id_pct"]), (1, 0.0))
        self.assertFalse(by["round_frag"]["counted"])
        self.assertIsNone(by["round_frag"]["id_pct"])
        # 세는 분류가 먼저, 파편이 뒤
        self.assertEqual([c["counted"] for c in st["cls_rows"]], [True] * 6 + [False] * 2)

    def test_슬라이드_화면_종_쪽과_같은_수다(self):
        st = tally.slide_table(Slide.objects.get(slug="s"))
        box = data.dataset_detail("s")
        box = data._species_box(box)["tally_col"] if "tally_col" not in box else box["tally_col"]
        for k in ("n_counted", "n_identified", "n_unnamed", "id_pct", "n_frag", "frag_pct"):
            self.assertEqual(st["col"][k], box[k], k)

    def test_해상도_목표(self):
        # 기본은 지점 설정(저해상도 200), 못 닿으면 미달 (P36)
        html = self.get().content.decode()
        self.assertRegex(html, r"6<small> / 200 · 3\.0% · 미달")
        html = self.get("?target=400").content.decode()
        self.assertRegex(html, r"6<small> / 400 · 1\.5%")
        csv_ = self.get("?format=csv&target=250").content.decode()
        self.assertIn("(goal attainment %),2.4", csv_)
        self.assertIn("(goal reached),no", csv_)
        self.assertIn("Thalassiosira gracilis,2,66.7,33.3,eucampia:1 round:1", csv_)

    def test_없는_슬라이드는_404(self):
        self.assertEqual(self.client.get(reverse("slide_tally", args=["nope"])).status_code, 404)


class ScopeCutTest(DiaRUGATestCase):
    """산출 대상 시야 (P36) — g0 부터 검토 완료 시야를 따라가 목표에서 끊는다.

    시야 넷 · 후보 다섯(차례대로 원형 · 원형조각 · 봉상 · 봉상조각 · Eucampia — 완형
    셋, 파편 둘). **g2 는 검토를 안 마쳤다.** 후보의 x 는 40·160·280·400·520 이라
    글자로 정렬하면 `280` 이 `40` 앞에 온다 — 자리 순이 수로 정렬되는지 그것으로 본다.
    """

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        cls.w = fx.make_world(slug="s", n_viewpoints=4, n_candidates=5)
        for i, vp in enumerate(cls.w.viewpoints):
            if i != 2:
                fx.review_done(vp)
        # g0 의 원형조각을 Eucampia 파편으로 — E 의 파편 수를 본다
        fx.add_review(cls.w.vp, cls.w.keys()[1], label="eucampia_frag")

    def col(self, key):
        sl = self.w.slide
        return tally.cut_column(data.scope_rows([sl])[sl.id],
                                tally.goal_for(key, sl.locality))

    def test_목표에_닿는_시야까지_마지막_시야는_자리_순으로(self):
        c = self.col("4")
        # g0 완형 셋 + g1 의 첫 완형(원형) 하나. 파편은 g1 것까지 다
        self.assertEqual((c["n_scope"], c["n_supp"], c["supp_vps"]), (2, 1, [3]))
        self.assertTrue(c["reached"])
        self.assertEqual(c["n_counted"], 4)
        self.assertEqual(c["per_cls"].get("round"), 2)      # 글자 순이면 봉상이 둘
        self.assertEqual(c["per_cls"].get("rod"), 1)
        self.assertEqual(c["n_frag"], 4)
        self.assertEqual(c["detected_groups"], 2)

    def test_미검토_시야는_건너뛰고_마치면_경계가_당겨진다(self):
        c = self.col("8")
        self.assertEqual((c["n_scope"], c["supp_vps"], c["n_counted"]), (3, [], 8))
        fx.review_done(self.w.viewpoints[2])
        c = self.col("8")
        self.assertEqual((c["n_scope"], c["supp_vps"], c["n_counted"]), (3, [3], 8))

    def test_못_닿으면_전부_세고_미달(self):
        c = self.col("100")
        self.assertFalse(c["reached"])
        self.assertEqual((c["n_scope"], c["n_supp"], c["n_counted"]), (3, 0, 9))
        self.assertEqual(c["target_pct"], 9.0)

    def test_전체는_목록의_셈과_같다(self):
        sl = self.w.slide
        old = tally.column(data._slide_summary(sl))
        new = self.col("all")
        for k in ("n_detected", "n_counted", "n_frag", "n_identified",
                  "per_species", "per_cls", "detected_groups", "frag_pct"):
            self.assertEqual(new[k], old[k], k)
        self.assertIsNone(new["reached"])

    def test_E_는_Eucampia_완형만_세고_파편은_수만(self):
        from unittest import mock
        with mock.patch.object(tally, "E_TARGET", 2):
            c = self.col("E")
        # g0·g1 에 Eucampia 하나씩 — g1 에서 닿는다. 다른 완형은 그 범위에서 다 센다
        self.assertEqual((c["supp_vps"], c["goal_hit"], c["goal_n"]), ([3], 2, 2))
        self.assertTrue(c["reached"])
        self.assertEqual(c["n_counted"], 6)
        self.assertEqual((c["e_n"], c["e_frag"]), (2, 1))

    def test_지점의_해상도가_기본_목표다(self):
        self.assertEqual(tally.goal_for("site", self.w.locality)["n"], 200)
        self.w.locality.resolution = "high"
        self.w.locality.save()
        self.assertEqual(tally.goal_for("site", self.w.locality)["n"], 400)
        t = tally.locality_table("RS23", "GC03")
        self.assertEqual(t["cols"][0]["goal_n"], 400)
        # 주소의 목표가 지점 설정을 이긴다
        t = tally.locality_table("RS23", "GC03", goal_key="4")
        self.assertEqual(t["cols"][0]["goal_n"], 4)

    def test_슬라이드_산출표_화면에_보충_시야가_적힌다(self):
        r = self.client.get(reverse("slide_tally", args=["s"]) + "?target=4")
        html = r.content.decode()
        self.assertIn("보충 시야: g3", html)
        self.assertRegex(html, r"4<small> / 4 · 100\.0%</small>")
        self.assertIn("보충 1", html)

    def test_보충_시야_표지는_지점_설정으로_끊는다(self):
        self.assertEqual(tally.supplement_vps(self.w.slide), set())   # 200 에 못 닿는다
        with self.settings():
            from unittest import mock
            with mock.patch.dict(tally.RESOLUTION_TARGET, {"low": 4}):
                self.assertEqual(tally.supplement_vps(self.w.slide), {3})


class SupplementMarkTest(DiaRUGATestCase):
    """보충 시야 표지 (P36) — 시야 목록과 검토 화면 바둑판. 지점 설정으로 끊는다."""

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        cls.w = fx.make_world(slug="s", n_viewpoints=3, n_candidates=5)
        for vp in cls.w.viewpoints:
            fx.review_done(vp)

    def test_목록과_바둑판에_보충이_뜬다(self):
        from unittest import mock
        with mock.patch.dict(tally.RESOLUTION_TARGET, {"low": 4}):
            d = data.dataset_detail("s")
            self.assertEqual([g["supp"] for g in d["groups"]], [False, False, True])
            html = self.client.get(reverse("dataset", args=["s"])).content.decode()
            self.assertEqual(html.count('class="badge supp"'), 1)
            html = self.client.get(reverse("group", args=["s", 0])).content.decode()
            self.assertEqual(len(re.findall(r'class="vt[^"]*\bsupp\b', html)), 1)

    def test_목표에_못_닿으면_보충이_없다(self):
        d = data.dataset_detail("s")
        self.assertFalse(any(g["supp"] for g in d["groups"]))


class TallySlidePickTest(DiaRUGATestCase):
    """넣을 관찰 고르기 (358) — 표·그래프·CSV 가 같은 고르기를 쓴다.

    자료는 `LocalityTableTest` 와 같다: 71 cm 관찰 a1·a2 · 231 cm b · 300 cm x(집계
    제외) · 231 cm sm(Smear).
    """

    setUpTestData = LocalityTableTest.setUpTestData

    def url(self, qs=""):
        return reverse("tally", args=["RS23", "GC03"]) + "?" + qs

    def heads(self, t):
        return [(c["head"], c["slugs"]) for c in t["cols"]]

    def test_기본은_규칙대로다(self):
        t = tally.locality_table("RS23", "GC03")
        self.assertEqual({o["slug"]: (o["on"], o["why"]) for o in t["slide_opts"]},
                         {"a1": (True, ""), "a2": (True, ""), "b": (True, ""),
                          "x": (False, "집계 제외"), "sm": (False, "Smear")})
        self.assertEqual((t["drop"], t["add"]), ([], []))

    def test_뺀_관찰은_열에서_빠지고_더한_수도_줄어든다(self):
        t = tally.locality_table("RS23", "GC03", drop=["a2", "b"])
        self.assertEqual(self.heads(t), [("71 cm", ["a1"])])
        self.assertEqual(t["n_dropped"], 2)
        # a2 의 F. curta 하나가 빠진다 — a1 의 것(세는 분류 하나)만 남는다
        row = {r["name"]: r["total"] for r in t["rows"]}
        self.assertEqual(row["Fragilariopsis curta"], 1)
        self.assertNotIn("Actinocyclus ingens", row)

    def test_규칙으로_빠진_관찰도_넣을_수_있다(self):
        t = tally.locality_table("RS23", "GC03", add=["sm", "x"])
        self.assertEqual([c["head"] for c in t["cols"]], ["71 cm", "231 cm", "300 cm"])
        self.assertIn("sm", t["cols"][1]["slugs"])
        self.assertEqual((t["n_added"], t["n_excluded"], t["n_obs_excluded"]), (2, 0, 0))

    def test_모르는_슬러그는_버린다(self):
        t = tally.locality_table("RS23", "GC03", drop=["nope"], add=["a1", "zzz"])
        self.assertEqual((t["drop"], t["add"], t["n_dropped"]), ([], [], 0))

    def test_고르기_폼은_달라진_것만_주소에_남긴다(self):
        r = self.client.get(self.url("view=plot&target=all&slpick=1&sl=a1&sl=b&sl=sm"))
        self.assertEqual(r.status_code, 302)
        from urllib.parse import parse_qs, urlsplit
        q = parse_qs(urlsplit(r["Location"]).query)
        self.assertEqual(q, {"view": ["plot"], "target": ["all"],
                             "drop": ["a2"], "add": ["sm"]})

    def test_다른_단추와_CSV_가_고르기를_잃지_않는다(self):
        html = self.client.get(self.url("drop=a2")).content.decode()
        self.assertIn("고르기로 뺀 관찰 1개", html)
        for frag in ('format=csv', 'view=plot', 'unit=pct', 'obs=1'):
            hrefs = re.findall(r'href="\?([^"]*' + re.escape(frag) + r'[^"]*)"', html)
            self.assertTrue(hrefs, frag)
            self.assertTrue(all("drop=a2" in h for h in hrefs), (frag, hrefs))
        csv = self.client.get(self.url("format=csv&drop=a2&drop=b")).content.decode("utf-8-sig")
        self.assertNotIn("231", csv.splitlines()[0])
        # 그래프 폼 · 목표 단추도 싣는다
        html = self.client.get(self.url("view=plot&drop=b")).content.decode()
        self.assertRegex(html, r'<input type="hidden" name="drop" value="b">')
        self.assertTrue(all("drop=b" in h for h in
                            re.findall(r'href="\?([^"]*target=[^"]*)"', html)))

    def test_종_목록을_저장해도_고르기가_남는다(self):
        save = reverse("tally_taxa_save", args=["RS23", "GC03"])
        r = self.client.post(save, {"sp": ["Fragilariopsis curta"], "back": "drop=a2&add=sm"})
        self.assertIn("drop=a2", r["Location"])
        self.assertIn("add=sm", r["Location"])


class TallyPlotElementTest(DiaRUGATestCase):
    """그래프 기본 요소 넣고 빼기 (358)."""

    setUpTestData = TallyPlotTest.setUpTestData
    url = TallyPlotTest.url
    panels = TallyPlotTest.panels

    def test_기본은_전부다(self):
        html = self.client.get(self.url("&target=200")).content.decode()
        titles = [p[2] for p in self.panels(html)]
        self.assertTrue(any(t.startswith("동정률") for t in titles))
        self.assertTrue(any(t.startswith("시야당") for t in titles))
        self.assertIn("% 의 분모", html.split("<svg ", 2)[-1])
        self.assertIn('class="tgt"', html)

    def test_고른_것만_그린다(self):
        html = self.client.get(self.url("&target=200&pick=1&elpick=1&el=pv")).content.decode()
        titles = [p[2] for p in self.panels(html)]
        self.assertEqual(len(titles), 1)
        self.assertTrue(titles[0].startswith("시야당"))
        svg = re.search(r"<svg [^>]*font-family=.*?</svg>", html, re.S).group(0)
        self.assertNotIn("% 의 분모", svg)
        # 체크 상자도 그대로 따라간다
        self.assertRegex(html, r'name="el" value="pv" checked')
        self.assertNotRegex(html, r'name="el" value="id" checked')

    def test_동정률은_두고_달성_글자만_뺀다(self):
        html = self.client.get(self.url("&target=200&pick=1&elpick=1&el=id&el=note")).content.decode()
        svg = re.search(r"<svg [^>]*font-family=.*?</svg>", html, re.S).group(0)
        self.assertNotIn('class="tgt"', svg)
        self.assertNotIn("완형/목표", svg)
        self.assertIn("% 의 분모", svg)

    def test_다_끄면_종_패널만_남는다(self):
        q = "&pick=1&elpick=1&sp=Fragilariopsis+curta"
        html = self.client.get(self.url(q)).content.decode()
        self.assertEqual([p[0] for p in self.panels(html)], ["pct"])
        svg = self.client.get(self.url(q + "&format=svg")).content.decode()
        self.assertNotIn("% 의 분모", svg)

    def test_358_전의_주소는_요소를_다_그린다(self):
        # `pick=1&sp=` 만 있는 옛 주소 — 요소 고르기 표시가 없으니 기본(전부)이다
        html = self.client.get(self.url("&pick=1&sp=Fragilariopsis+curta")).content.decode()
        self.assertEqual(len(self.panels(html)), 3)


class TallyGroupTest(DiaRUGATestCase):
    """사람이 만드는 종 묶음 (361 · 사용자 2026-12-21).

    **되살려서 잡히는 것**: `create_group` 의 종 수 검사를 빼면
    `test_종이_하나면_안_만든다` 가, 열쇠를 이름에서 만들면
    `test_지운_묶음의_열쇠를_새_묶음이_잇지_않는다` 가 무너진다.
    """

    setUpTestData = TallyPlotTest.setUpTestData
    url = TallyPlotTest.url
    panels = TallyPlotTest.panels
    MEMBERS = ["Thalassiosira gracilis", "Fragilariopsis curta"]

    def post(self, **kw):
        return self.client.post(reverse("tally_group_edit", args=["RS23", "GC03"]), kw)

    def make(self, name="해빙 지표종", members=None, **kw):
        return self.post(act="create", name=name, member=members or self.MEMBERS, **kw)

    def test_만들면_바로_그래프에_한_줄로_선다(self):
        r = self.make(sp=["Fragilariopsis curta"], back="view=plot&target=200&el=pv&elpick=1")
        self.assertEqual(r.status_code, 302)
        (key, g), = tally.user_groups().items()
        self.assertEqual(g["members"], tuple(self.MEMBERS))
        loc = r["Location"]
        self.assertIn(f"sp=grp%3A{key}", loc)
        self.assertIn("sp=Fragilariopsis+curta", loc)       # 켜 둔 것은 그대로
        self.assertIn("target=200", loc)
        self.assertIn("el=pv", loc)
        html = self.client.get(loc).content.decode()
        # 제목은 낱말마다 `<text>` 로 갈려 이어 붙으면 띄어쓰기가 빠진다
        grp = [p for p in self.panels(html) if p[2].startswith("해빙지표종")]
        self.assertEqual(len(grp), 1, "묶음 패널이 안 그려진다")
        self.assertEqual(grp[0][1], 2)                      # 71 · 369 — 231 은 분모 없음
        t = tally.locality_table("RS23", "GC03")
        self.assertEqual(tally.taxon_values(t["cols"], f"grp:{key}"), [100.0, None, 100.0])

    def test_각주에_구성이_적힌다(self):
        self.make()
        (key, _), = tally.user_groups().items()
        svg = self.client.get(self.url(f"&pick=1&sp=grp:{key}&format=svg")).content.decode()
        self.assertIn("해빙 지표종 = T. gracilis + F. curta", svg)

    def test_전역이라_고르기에_뜨고_지우면_사라진다(self):
        self.make()
        (key, _), = tally.user_groups().items()
        html = self.client.get(self.url()).content.decode()
        self.assertIn(f'value="grp:{key}"', html)
        r = self.post(act="delete", key=key, sp=[f"grp:{key}", "Fragilariopsis curta"])
        self.assertEqual(tally.user_groups(), {})
        self.assertNotIn(f"grp%3A{key}", r["Location"])
        self.assertIn("sp=Fragilariopsis+curta", r["Location"])

    def test_종이_하나면_안_만든다(self):
        self.make(members=["Fragilariopsis curta"])
        self.assertEqual(tally.user_groups(), {})

    def test_이름이_비거나_겹치면_안_만든다(self):
        self.make(name="   ")
        self.make(name="fcc COMPLEX")                       # 기본 묶음과 대소문자만 다르다
        self.assertEqual(tally.user_groups(), {})
        self.make(name="A")
        self.make(name="a")
        self.assertEqual(len(tally.user_groups()), 1)

    def test_분류_항목이나_묶음은_못_넣는다(self):
        self.make(members=["Fragilariopsis curta", "cls:rod"])
        self.make(members=["Fragilariopsis curta", "grp:fcc"])
        self.assertEqual(tally.user_groups(), {})

    def test_기본_묶음은_지울_수_없다(self):
        ok, _ = tally.delete_group("fcc")
        self.assertFalse(ok)
        self.assertIn("fcc", tally.groups())

    def test_지운_묶음의_열쇠를_새_묶음이_잇지_않는다(self):
        """옛 그림 주소의 `grp:<열쇠>` 가 말없이 다른 묶음을 그리면 안 된다."""
        self.make(name="X")
        (k1, _), = tally.user_groups().items()
        tally.delete_group(k1)
        self.make(name="X", members=["Fragilariopsis curta", "Thalassiosira gracilis"])
        (k2, _), = tally.user_groups().items()
        self.assertNotEqual(k1, k2)

    def test_GET_으로는_안_만든다(self):
        r = self.client.get(reverse("tally_group_edit", args=["RS23", "GC03"]),
                            {"act": "create", "name": "X", "member": self.MEMBERS})
        self.assertEqual(r.status_code, 405)
        self.assertEqual(tally.user_groups(), {})

    def test_못_만들면_경고로_말한다(self):
        r = self.make(members=["Fragilariopsis curta"])
        self.assertIn("bad=1", r["Location"])
        html = self.client.get(r["Location"]).content.decode()
        self.assertIn('class="okbar bad"', html)
        self.assertIn("2개 이상", html)
        self.assertNotIn("bad=1", self.make()["Location"])
