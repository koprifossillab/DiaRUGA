"""도감의 종 쪽과 분류 목록 (368).

되살려서 잡히는가: `taxa._resolve` 가 이명을 안 따라가면 1·2번이, 변종의 판정을
종의 것으로 달면 4번이, 변종의 이명을 안 따라가면 11번이, 거르개를 안 넘기면 6번이 실패한다.
"""
import re

from django.test import Client
from django.urls import reverse

from viewer import taxa
from viewer.models import Atlas, AtlasEntry, AtlasPlacement, TaxonName

from .base import DiaRUGATestCase


class TaxaTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        # 권역이 갈리는 실제 코드 둘 — 남극 논문과 한국 도감
        a = Atlas.objects.create(key="1991-fryxell-eucampia", title="Fryxell 1991",
                                 short="1991 Fryxell", sort_order=1)
        b = Atlas.objects.create(key="korean", title="한국 도감", short="한국 도감")

        def entry(atlas, seq, name, binomial, infra="", crop="", **extra):
            e = AtlasEntry.objects.create(
                atlas=atlas, seq=seq, name=name, binomial=binomial, infra=infra,
                genus=name.split()[0],
                rank="infraspecies" if infra else "species", extra=extra)
            AtlasPlacement.objects.create(entry=e, plate=1, figures=str(seq),
                                          pdf_page=1, crop_image=crop)
        entry(a, 1, "Nitzschia curta", "Nitzschia curta", crop="atlas/x/crops/a.png")
        entry(b, 1, "Fragilariopsis curta", "Fragilariopsis curta",
              description="Valves linear.")
        entry(a, 2, "Eucampia antarctica var. recta", "Eucampia antarctica",
              infra="var. recta")
        entry(a, 3, "Rouxia sp.", "")
        TaxonName.objects.create(binomial="Nitzschia curta", status="synonym",
                                 valid_name="Fragilariopsis curta (Van Heurck) Hustedt")
        TaxonName.objects.create(binomial="Eucampia antarctica", status="accepted")
        # 도는 판정 — 멈춰야 한다
        TaxonName.objects.create(binomial="Aaa bbb", status="synonym", valid_name="Ccc ddd")
        TaxonName.objects.create(binomial="Ccc ddd", status="synonym", valid_name="Aaa bbb")

    def setUp(self):
        self.c = Client()

    # 1) 옛 이름으로 실린 것과 현재 이름으로 실린 것이 한 쪽에 모인다
    def test_이명으로_실린_것까지_모은다(self):
        got = taxa.page("Fragilariopsis curta")
        self.assertEqual({w["key"] for w in got["works"]},
                         {"1991-fryxell-eucampia", "korean"})
        self.assertEqual(got["old"], ["Nitzschia curta"])
        self.assertEqual((got["n_figs"], got["n_texts"]), (1, 1))

    # 2) 옛 이름의 주소는 현재 이름으로 넘어가고, 무엇으로 왔는지 말한다
    def test_옛_이름_주소는_현재_이름으로_간다(self):
        r = self.c.get(taxa.url_of("Nitzschia curta"), follow=True)
        self.assertEqual(r.redirect_chain[-1][0].split("?")[0],
                         taxa.url_of("Fragilariopsis curta"))
        self.assertEqual(r.context["came"], "Nitzschia curta")

    # 3) 주소에 아무 이름이나 적어 넣은 것은 옛 이름이라고 하지 않는다
    def test_모르는_from_은_안_낸다(self):
        r = self.c.get(taxa.url_of("Fragilariopsis curta"), {"from": "Aaa bbb"})
        self.assertEqual(r.context["came"], "")

    # 4) 판정은 종 단위다 — 변종 줄에 "유효" 를 달지 않는다
    def test_변종에_종의_판정을_안_단다(self):
        got = taxa.page("Eucampia antarctica")
        self.assertEqual(got["status"], "accepted")
        self.assertEqual([(n["label"], n["status"]) for n in got["names"]],
                         [("Eucampia antarctica var. recta", "")])

    # 4-2) 변종의 판정이 있으면 그것을 단다 — 종의 판정은 그대로다 (380)
    def test_변종의_판정을_단다(self):
        TaxonName.objects.create(binomial="Eucampia antarctica", infra="var. recta",
                                 status="absent")
        got = taxa.page("Eucampia antarctica")
        self.assertEqual((got["status"], [n["status"] for n in got["names"]]),
                         ("accepted", ["absent"]))

    def _saxonica(self):
        a = Atlas.objects.get(key="korean")
        for seq, name in ((20, "Epithemia zebra (EHR.) KÜTZING"),
                          (21, "Epithemia zebra (EHR.) KÜTZING form. saxonica GRUN."),
                          (22, "Epithemia zebra (EHR.) KÜTZING var. ovata GRUN.")):
            e = AtlasEntry.objects.create(atlas=a, seq=seq, item_no=str(seq), name=name,
                                          binomial="Epithemia zebra", genus="Epithemia",
                                          extra={})
            AtlasPlacement.objects.create(entry=e, plate=1, pdf_page=1)
        TaxonName.objects.create(binomial="Epithemia zebra", status="synonym",
                                 valid_name="Epithemia adnata (Kützing) Brébisson")
        TaxonName.objects.create(binomial="Epithemia zebra", infra="f. saxonica",
                                 status="synonym", valid_name="Epithemia saxonica Kützing")
        TaxonName.objects.create(binomial="Epithemia zebra", infra="var. ovata",
                                 status="accepted")

    # 11) 변종이 다른 종의 이명이면 그 종의 쪽으로 가고, 떠난 쪽이 그 사실을 말한다.
    #     유효인 변종은 종을 따라간다. 이름은 `form.` 이고 `infra` 칸은 비어 있다 —
    #     색인이 실제로 그렇다
    def test_다른_종이_된_변종은_그_종으로_간다(self):
        self._saxonica()
        got = taxa.page("Epithemia saxonica")
        self.assertEqual([n["label"] for n in got["names"]],
                         ["Epithemia zebra form. saxonica GRUN."])
        self.assertEqual(got["old"], ["Epithemia zebra f. saxonica"])
        self.assertEqual(got["names"][0]["valid"], "Epithemia saxonica Kützing")
        got = taxa.page("Epithemia zebra")
        self.assertEqual((got["name"], got["asked"]), ("Epithemia adnata", "Epithemia zebra"))
        self.assertEqual({n["label"] for n in got["names"]},
                         {"Epithemia zebra", "Epithemia zebra var. ovata GRUN."})
        self.assertEqual([(m["old"], m["name"]) for m in got["moved"]],
                         [("Epithemia zebra f. saxonica", "Epithemia saxonica")])
        self.assertIn(taxa.url_of("Epithemia saxonica"),
                      self.c.get(taxa.url_of("Epithemia adnata")).content.decode())
        # 화면 넷이 같은 종을 말한다
        tree = {f"{g['genus']} {s['epithet']}": s["n"] for g in taxa.tree() for s in g["species"]}
        self.assertEqual((tree["Epithemia adnata"], tree["Epithemia saxonica"]), (2, 1))
        self.assertEqual({s[0] for s in taxa.grid()["species"]}, set(tree))
        self.assertEqual({s["name"]: s["figs"] >= 0 for s in taxa.genus_page("Epithemia")["species"]},
                         {"Epithemia adnata": True, "Epithemia saxonica": True})

    # 12) 그 종으로 실린 것이 떠난 변종뿐이어도 쪽이 있다 — 옛 링크가 404 면 안 된다
    def test_떠난_변종만_남은_종도_쪽이_있다(self):
        self._saxonica()
        AtlasEntry.objects.filter(seq__in=(20, 22), genus="Epithemia").delete()
        r = self.c.get(taxa.url_of("Epithemia adnata"))
        self.assertEqual((r.status_code, len(r.context["moved"])), (200, 1))

    # 13) 항목 카드 — 변종의 판정이 먼저다. 유효인 변종에 종의 이명을 안 달고,
    #     변종 판정이 없어 종의 것을 낼 때는 그렇다고 말한다
    def test_항목_카드의_판정(self):
        self._saxonica()
        AtlasEntry.objects.create(atlas=Atlas.objects.get(key="korean"), seq=23,
                                  name="Epithemia zebra var. minor", genus="Epithemia",
                                  binomial="Epithemia zebra", extra={})
        r = self.c.get(reverse("atlas"), {"q": "Epithemia zebra"})
        got = {x["name"].split()[-2] if x["name"].endswith("GRUN.") else x["name"].split()[-1]:
               x["taxon"] and (x["taxon"]["valid_name"].split()[1], x["taxon"].get("of_species", False))
               for x in r.context["rows"]}
        self.assertEqual(got, {"KÜTZING": ("adnata", False), "saxonica": ("saxonica", False),
                               "ovata": None, "minor": ("adnata", True)})
        self.assertIn("종의 판정", r.content.decode())

    # 5) 없는 이름은 404, 서로 이명인 판정은 멈춘다
    def test_없는_이름과_도는_판정(self):
        self.assertEqual(self.c.get(taxa.url_of("Nope nope")).status_code, 404)
        self.assertEqual(self.c.get(reverse("atlas_taxon", args=["x"])).status_code, 404)
        self.assertEqual(taxa._resolve("Aaa bbb", taxa._synonyms()), "Aaa bbb")

    # 이름에 악센트가 들어도 쪽이 있다 (374 — `ë` 만 받아 다섯 종이 404 였다)
    def test_악센트가_든_종명(self):
        AtlasEntry.objects.create(
            atlas=Atlas.objects.get(key="korean"), seq=9, name="Cyclotella kützingiana",
            binomial="Cyclotella kützingiana", genus="Cyclotella", rank="species", extra={})
        self.assertEqual(self.c.get(taxa.url_of("Cyclotella kützingiana")).status_code, 200)

    # 6) 분류 목록 — 속마다 종, 옛 이름을 달고, 거르개를 따른다
    def test_분류_목록(self):
        def names(**q):
            return {f"{g} {s[0]}": s[1:] for g, ss in
                    self.c.get(reverse("atlas_taxa"), q).json()["genera"] for s in ss}
        self.assertEqual(names(), {"Fragilariopsis curta": [2, ["Nitzschia curta"]],
                                   "Eucampia antarctica": [1, []]})
        self.assertEqual(names(area="korea"), {"Fragilariopsis curta": [1, []]})

    # 6-2) 권역·시대는 여럿을 받는다 — 하나만 읽으면 뒤엣것만 남는다
    def test_분류_목록의_권역은_여럿이다(self):
        r = self.c.get(reverse("atlas_taxa"), {"area": ["korea", "antarctic"]}).json()
        self.assertEqual([g for g, _ in r["genera"]], ["Eucampia", "Fragilariopsis"])
        self.assertEqual(r["genera"][1][1][0][1], 2)

    # 9) 속 쪽 — 속한 종, 다른 속으로 옮긴 종, 종을 못 정한 항목
    def test_속_쪽(self):
        r = self.c.get(reverse("atlas_taxon", args=["Fragilariopsis"]))
        self.assertEqual([(s["name"], s["rel"], s["works"]) for s in r.context["species"]],
                         [("Fragilariopsis curta", "atlas/x/crops/a.png", 2)])
        r = self.c.get(reverse("atlas_taxon", args=["Nitzschia"]))
        self.assertEqual((r.context["species"], [m["name"] for m in r.context["moved"]]),
                         ([], ["Fragilariopsis curta"]))
        r = self.c.get(reverse("atlas_taxon", args=["Rouxia"]))
        self.assertEqual((r.status_code, r.context["n_loose"]), (200, 1))
        self.assertEqual(self.c.get(reverse("atlas_taxon", args=["Nope"])).status_code, 404)

    # 10) 첫 화면의 바둑판 — 이명을 합치고, 문헌마다 크롭·기재를 준다
    def test_바둑판_자료(self):
        j = self.c.get(reverse("atlas_species")).json()
        self.assertIn(["korean", "korea", ""], [[w[0], w[1], ""] for w in j["works"]])
        got = {s[0]: s[1:] for s in j["species"]}
        self.assertEqual(set(got), {"Fragilariopsis curta", "Eucampia antarctica"})
        old, datum, works = got["Fragilariopsis curta"]
        self.assertEqual((old, datum), (["Nitzschia curta"], 0))
        self.assertEqual({(j["works"][i][0], c, t) for i, c, t in works},
                         {("1991-fryxell-eucampia", "atlas/x/crops/a.png", 0),
                          ("korean", "", 1)})
        # 분류 목록과 종 수가 같다 — 화면 둘이 다른 수를 말하면 안 된다
        self.assertEqual(len(got), taxa.totals()["species"])

    # 7) 옛 이름으로 찾아도 결과 위에 현재 종이 놓인다
    def test_검색_결과에_종이_놓인다(self):
        r = self.c.get(reverse("atlas"), {"q": "nitzschia curta"})
        self.assertEqual([(t["name"], t["via"]) for t in r.context["taxa"]["rows"]],
                         [("Fragilariopsis curta", "Nitzschia curta")])
        self.assertIn(taxa.url_of("Fragilariopsis curta"), r.content.decode())

    # 8) 도감 화면은 전부 같은 머리줄을 쓰고, 뷰어의 나머지는 안 바뀐다
    def test_머리줄은_도감에만(self):
        for url, on in ((reverse("atlas"), "종 찾기"), (reverse("atlas_works"), "도판집"), (reverse("biodatum"), "기준면"),
                        (reverse("atlas_compare"), "비교"),
                        (taxa.url_of("Eucampia antarctica"), "종 찾기")):
            with self.subTest(url=url):
                html = self.c.get(url).content.decode()
                nav = re.search(r'<nav class="dxnav".*?</nav>', html, re.S).group(0)
                self.assertEqual(
                    re.findall(r'aria-current="true"[^>]*>([^<]+)<', nav), [on])
        self.assertNotIn("dxnav", self.c.get(reverse("index")).content.decode())
