"""도감을 분류로 묶는 기준 셋 (369).

되살려서 잡히는가: 과를 항목 번호가 아니라 색인의 `section` 으로 읽으면 1번이,
옛 속을 안 보면 2번이, 갈리는 옛 속에서 아무거나 집으면 3번이, 속을 유형 둘에
적으면 5번이 실패한다.
"""
from django.test import Client
from django.urls import reverse

from viewer import classify, taxa
from viewer.models import Atlas, AtlasEntry, ClassDef, TaxonName

from .base import DiaRUGATestCase


class ClassifyTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        for i, (k, label, taxon, counted) in enumerate((
                ("round", "원형", False, True), ("rod", "봉상", False, True),
                ("rod_frag", "봉상 파편", False, False), ("eucampia", "Eucampia", True, True))):
            ClassDef.objects.update_or_create(key=k, defaults={
                "label": label, "is_taxon": taxon, "counted": counted, "sort_order": i})
        book = Atlas.objects.create(key="korean", title="한국 도감", short="한국 도감")
        other = Atlas.objects.create(key="1991-fryxell-eucampia", title="F", short="F")

        def entry(atlas, seq, name, no="", **extra):
            AtlasEntry.objects.create(atlas=atlas, seq=seq, name=name, binomial=name,
                                      genus=name.split()[0], item_no=no, extra=extra)
        entry(book, 1, "Coscinodiscus radiatus", "212")
        # 색인이 과 머리를 놓친 자리 — 책은 Achnanthaceae 다
        entry(book, 2, "Cocconeis placentula", "442",
              section="Order RAPHIDIOIDALES · Fam. Eunotiaceae (유노티아 과)")
        entry(book, 3, "Chaetoceras affinis", "271")
        entry(book, 4, "Synedra ulna", "399")
        entry(other, 1, "Coscinodiscus tabularis")       # → Azpeitia
        entry(other, 2, "Chaetoceros bulbosus")
        entry(other, 3, "Rouxia antarctica")
        entry(other, 4, "Synedra mixta")                 # → Mixta 의 옛 이름 둘
        entry(other, 5, "Coscinodiscus mixtus")
        TaxonName.objects.create(binomial="Coscinodiscus tabularis", status="synonym",
                                 valid_name="Azpeitia tabularis")
        for n in ("Synedra mixta", "Coscinodiscus mixtus"):
            TaxonName.objects.create(binomial=n, status="synonym", valid_name="Mixta mixta")

    def korean(self, name):
        s = next(x for x in taxa.classes()["schemes"] if x["key"] == "korean")
        return s["species"].get(name, s["genus"][name.split()[0]])

    # 1) 과는 항목 번호가 정한다. 책의 옛 철자는 지금 속으로 잇는다
    def test_한국_도감의_과(self):
        self.assertEqual(self.korean("Cocconeis placentula"), "Achnanthaceae")
        self.assertEqual(self.korean("Chaetoceros bulbosus"), "Chaetoceraceae")
        self.assertEqual(classify._family_at("669"), "Surirellaceae")

    # 2) 책에 없는 속은 문헌이 쓴 옛 속의 과에 놓이고, 근거를 말한다
    def test_옛_속으로_놓는다(self):
        self.assertEqual(self.korean("Azpeitia tabularis"), "Coscinodiscaceae")
        row = taxa.page("Azpeitia tabularis")["classes"][0]
        self.assertEqual((row["why"], row["via"]), ("old", "Coscinodiscus"))

    # 3) 옛 속의 과가 갈리거나 아무 데도 없으면 지어내지 않는다
    def test_모르면_없다고_한다(self):
        self.assertEqual(self.korean("Mixta mixta"), "none")
        self.assertEqual(self.korean("Rouxia antarctica"), "none")
        self.assertEqual(classify.modern_of("Mixta"), "unchecked")
        self.assertEqual(classify.review_of("Mixta"), "unset")

    # 4) 항목 번호 169–680 이 빠짐도 겹침도 없이 과에 든다
    def test_항목_번호가_빈틈없다(self):
        spans = [(lo, hi) for _, _, os in classify._KOREAN for _, _, fs in os
                 for _, _, lo, hi in fs]
        self.assertEqual((spans[0][0], spans[-1][1]), (169, 680))
        for (_, hi), (lo, _) in zip(spans, spans[1:]):
            self.assertEqual(lo, hi + 1)

    # 5) 속 하나가 유형 둘에 적히지 않고, 모든 속·종의 칸이 실제로 있는 칸이다
    def test_칸이_겹치지도_비지도_않는다(self):
        for table in (classify._REVIEW_GENUS, classify._REVIEW_ORDER):
            words = " ".join(table.values()).split()
            self.assertEqual(len(words), len(set(words)))
        for key in ("modern", "review"):
            of = {"modern": classify.modern_of, "review": classify.review_of}[key]
            ids = [n[0] for n in classify.nodes(key)]
            self.assertEqual(len(ids), len(set(ids)))
            for g in classify.worms()["genera"]:
                self.assertIn(of(g), ids, g)
        # 받아 온 목이 전부 유형 표에 있다(속을 따로 적은 목은 뺀다)
        loose = {o for o in classify.worms()["orders"] if "incertae" in o}
        self.assertEqual(set(classify.worms()["orders"]) - set(classify._BY_ORDER) - loose, set())

    # 6) 검토자가 유형을 붙인 속은 그 유형과 같다
    def test_검토한_유형과_같다(self):
        for cls, genera in {
                "round": "Actinocyclus Actinoptychus Asteromphalus Coscinodiscus Paralia "
                         "Stellarima Stephanopyxis Thalassiosira",
                "rod": "Denticulopsis Fragilariopsis Pseudo-nitzschia Thalassionema "
                       "Thalassiothrix",
                "chaetoceros": "Chaetoceros", "eucampia": "Eucampia",
                "rhizosolenia": "Rhizosolenia", "dactyliosolen": "Dactyliosolen",
                "corethron": "Corethron"}.items():
            for g in genera.split():
                self.assertEqual(classify.review_of(g), cls, g)

    # 7) 종 쪽·속 쪽이 한글과 영문을 함께 낸다
    def test_쪽에_한글과_영문이_함께_나온다(self):
        for name in ("Azpeitia tabularis", "Coscinodiscus"):
            r = Client().get(reverse("atlas_taxon", args=[name.replace(" ", "_")]))
            self.assertContains(r, "체모양원반 과 Coscinodiscaceae")
            self.assertContains(r, "원형 Round")
            self.assertContains(r, "한국동식물도감 Korean flora (1968)")

    # 8) 칸은 검토 화면의 유형이다 — 이름·묶음이 같고, 파편은 없고, 유형을 더하면
    #    같은 이름의 속이 그리로 간다
    def test_검토_화면의_유형을_따라간다(self):
        ids = {n[0]: n for n in classify.nodes("review")}
        want = ClassDef.objects.filter(active=True)
        for c in want:
            self.assertEqual(c.key in ids, c.counted, c.key)
        self.assertEqual(ids["rhizosolenia"][1], "cylinder")
        self.assertEqual(ids["cylinder"][2], "원통상")
        self.assertEqual(classify.review_of("Rouxia"), "rod")
        ClassDef.objects.create(key="rouxia", label="Rouxia", is_taxon=True, sort_order=20)
        self.assertEqual(classify.review_of("Rouxia"), "rouxia")
        self.assertIn("rouxia", [n[0] for n in classify.nodes("review")])

    # 9) 유형을 꺼도 종 쪽이 죽지 않는다
    def test_꺼진_유형은_미분류로_간다(self):
        ClassDef.objects.filter(key="rod").update(active=False)
        r = Client().get(reverse("atlas_taxon", args=["Synedra_ulna"]))
        self.assertContains(r, "미분류 Unclassified")
