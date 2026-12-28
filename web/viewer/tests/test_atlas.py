"""도감 표 셋과 2단계 반입 (P15 · 128 · 130).

시험 목록이 곧 **이 자리가 조용히 틀릴 수 있는 곳**이다.

1. **반입이 멱등이다** — 두 번 돌려도 같다. 색인이 고쳐질 때마다 다시 돌리는
   것이 이 표의 전제라(P15 4.2), 이것이 깨지면 행이 불어난다
2. **통째로 갈아치운다** — 색인에서 빠진 항목이 DB 에 남으면 안 된다
3. **자기 검산이 실제로 잡는다** — 넣은 것이 JSON 과 다르면 되돌린다.
   실패할 수 없는 검사는 없는 것보다 나쁘다
4. **빈 것을 0 으로 채우지 않는다** — 도판이 없는 항목의 `plate` 는 `null` 이다.
   0 으로 앉으면 "Plate 0" 이라는 없는 자리가 자료가 된다 (P15 9절)
5. **`check_db` 11번이 안 맞는 속을 센다** — 심어 놓고 걸리는지, 치우면
   풀리는지 둘 다 본다 (P15 8.2)
6. **저장소에 든 진짜 JSON 이 그대로 들어온다** — 픽스처만 통과하는 반입이
   되지 않게, 실제로 나갈 파일로 한 번 돌린다
"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

from . import factories as fx
from .base import DiaRUGATestCase
from ..models import Atlas, AtlasEntry, AtlasPlacement, ClassDef, DiatomObject

_ROOT = Path(__file__).resolve().parents[3]
_PATH = _ROOT / "ops" / "import_atlas.py"


def _load(name):
    """`ops/` 의 스크립트를 모듈로 들인다 (`test_check_db_grade_pose` 와 같다)."""
    path = _ROOT / "ops" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def doc(entries, key="test-atlas"):
    return {"atlas": {"key": key, "title": "시험용 도감", "short": "시험",
                      "source": "md/x.md", "source_sha256": "0" * 64,
                      "note": "", "sort_order": 0},
            "entries": entries}


def entry(seq, name, genus, placements=None, **kw):
    e = {"seq": seq, "item_no": "", "name": name, "genus": genus,
         "binomial": kw.get("binomial", name), "rank": kw.get("rank", "species"),
         "infra": None, "authority": None, "genus_guess": False,
         "extra": kw.get("extra", {}), "line": 1,
         "placements": placements if placements is not None else [PLACE]}
    return e


def place(**kw):
    p = {"plate": None, "plate_label": "", "figures": "", "book_page": None,
         "pdf_page": None, "pdf_plate_page": None, "volume": "", "note": "",
         "crop_image": None}
    p.update(kw)
    return p


PLACE = place(plate=21, pdf_page=46, book_page=145)


class AtlasImportTest(DiaRUGATestCase):

    def setUp(self):
        self.mod = _load("import_atlas")

    def put(self, d, order=0):
        return self.mod.put(d, order)

    def test_넣고_또_넣어도_같다(self):
        d = doc([entry(1, "Melosira ambigua", "Melosira"),
                 entry(2, "Melosira distans", "Melosira")])
        self.put(d)
        self.put(d)
        self.assertEqual(Atlas.objects.count(), 1)
        self.assertEqual(AtlasEntry.objects.count(), 2)
        self.assertEqual(AtlasPlacement.objects.count(), 2)

    def test_색인에서_빠진_항목은_DB_에서도_빠진다(self):
        self.put(doc([entry(1, "A a", "A"), entry(2, "B b", "B")]))
        self.put(doc([entry(1, "A a", "A")]))
        self.assertEqual(AtlasEntry.objects.count(), 1)
        # 자리도 함께 간다 (CASCADE). 남으면 어느 항목의 것인지 모르는 행이 된다
        self.assertEqual(AtlasPlacement.objects.count(), 1)

    def test_빈_것을_0_으로_안_채운다(self):
        # 한국 도감 항목 680 이 이 모양이다 — 도판도 PDF 쪽도 없다
        self.put(doc([entry(1, "Surirella tenera", "Surirella",
                            [place(book_page=370)])]))
        p = AtlasPlacement.objects.get()
        self.assertIsNone(p.plate)
        self.assertIsNone(p.pdf_page)
        self.assertEqual(p.book_page, 370)

    def test_한_항목이_자리를_여럿_갖는다(self):
        # Schmidt 254건이 그렇고 최다 11이다 — 표를 가른 이유가 이것이다
        self.put(doc([entry(1, "Achnanthes brevipes", "Achnanthes", [
            place(plate=417, pdf_page=168, pdf_plate_page=169, volume="Band4"),
            place(plate=418, pdf_page=170, pdf_plate_page=171, volume="Band4",
                  figures="1—8"),
        ])]))
        e = AtlasEntry.objects.get()
        self.assertEqual(e.placements.count(), 2)
        # 차례가 색인에 적힌 순서대로다
        self.assertEqual([p.plate for p in e.placements.all()], [417, 418])

    def test_자리의_주석이_도판_번호를_뒤집는다(self):
        # Verzeichnis 21건 — `plate` 는 색인대로 두고 주석이 뒤집는다
        self.put(doc([entry(1, "Auliscus pauper", "Auliscus", [
            place(plate=240, pdf_page=204, pdf_plate_page=205, volume="Band2",
                  note="Tafel 아님 · 권 뒤 Verzeichnis(색인) 쪽에서 왔다")])]))
        p = AtlasPlacement.objects.get()
        self.assertEqual(p.plate, 240)
        self.assertIn("Tafel 아님", p.note)
        # **쪽은 성하다** — 도판을 여는 것은 그대로다
        self.assertEqual(p.pdf_page, 204)

    def test_검산이_어긋난_것을_잡는다(self):
        d = doc([entry(1, "A a", "A"), entry(2, "B b", "B")])
        atlas, _, _ = self.put(d)
        self.assertEqual(self.mod.verify(atlas, d), [])
        # 되살려서 본다 — 자리 하나가 없어지면 걸려야 한다
        AtlasPlacement.objects.first().delete()
        self.assertTrue(any("자리" in b for b in self.mod.verify(atlas, d)))
        # 표제어가 바뀌어도 걸려야 한다 (인용이 원문과 어긋나는 자리다)
        atlas.entries.filter(seq=1).update(name="A aa")
        self.assertTrue(any("표제어" in b for b in self.mod.verify(atlas, d)))

    def test_저장소의_JSON_이_그대로_들어온다(self):
        src = _ROOT / "atlas"
        files = sorted(src.glob("*.json"))
        self.assertTrue(files, "atlas/*.json 이 저장소에 없다 (1단계를 돌린다)")
        total_e = total_p = 0
        for i, f in enumerate(files):
            d = json.loads(f.read_text(encoding="utf-8"))
            atlas, ne, np_ = self.put(d, i)
            self.assertEqual(self.mod.verify(atlas, d), [], f.name)
            total_e += ne
            total_p += np_
        self.assertEqual(AtlasEntry.objects.count(), total_e)
        self.assertEqual(AtlasPlacement.objects.count(), total_p)
        # 도감 셋(P15 2절 · 2,059) + 도판 있는 논문 넷(P20 3단계 · 218) +
        # 크롭까지 있는 논문 여덟(P23 · 372) = 열다섯. **거기에 작업 이름 하나가
        # 더 있다**(186) — 색인에서 온 것이 아니라 사람이 적는 파일이고, 도판이
        # 없어 자리(`AtlasPlacement`)도 안 는다. **남극 논문 둘이 더 왔다**(207 ·
        # Censarek 2002 항목 49 · Zielinski 2002 항목 2) — 열여덟. **웨델해
        # 논문 하나가 더 왔다**(209 · Gersonde & Burckle 1990 항목 50) — 열아홉.
        # **ODP 남극반도 논문 하나가 더 왔다**(P38 · Iwai & Winter 2002 항목 179) — 스물.
        # **케르겔렌 논문 하나가 더 왔다**(P38 · Harwood & Maruyama 1992 항목 132) — 스물하나.
        # **또 하나**(P38 · Baldauf & Barron 1991 항목 35) — 스물둘.
        # Gersonde 1990 분류편(P38 · 항목 10) — 스물셋. Fenner 1991(P38 · 항목 7) — 스물넷.
        # Schrader 1976(P38 · 항목 115) — 스물다섯. Ciesielski 1983(P38 · 항목 16) — 스물여섯.
        # Bohaty 2003(P38 · 항목 17) — 스물일곱. McCollum 1975(P38 · 항목 70) — 스물여덟.
        # Gombos 1983(P38 · 항목 24) — 스물아홉. Gombos & Ciesielski 1983(P38 · 항목 70) — 서른.
        # Gersonde & Harwood 1990 백악기(P38 · 항목 30) — 서른하나. Harwood & Gersonde 1990(P38 · 항목 22) — 서른둘.
        # DSDP 35 부록 Fenner 외 1976(P38 · 항목 85)·Hajós 1976(P38 · 항목 86) — 서른넷.
        # Hajós 1975 백악기(P38 · 항목 123) — 서른다섯.
        # Fryxell 1991 Eucampia(P38 · 항목 2) — 서른여섯.
        # Gombos 1977 포클랜드(P38 · 항목 127) — 서른일곱.
        # Fenner 1991 팔레오세(P38 · 항목 74) — 서른여덟. Arney 외 2003(P38 · 항목 32) — 서른아홉.
        # Akiba 1986 북태평양(P38 · 항목 172) — 마흔.
        # Koizumi 1973(P38 · 항목 55) — 마흔하나. Schrader 1973 북동태평양(P38 · 항목 180) — 마흔둘.
        # B 묶음 작은 일곱(P38 · 291~297 · 항목 46·58·69·55·40·24·28) — 마흔아홉.
        # ODP 191·185·186·145(P38 · 298~301 · 항목 65·68·7·79) — 쉰셋
        # P38 · 1978-dzinoridze-norwegian 147 — 54
        # P38 · 1978-schrader-blacksea 81 · 1978-jouse-blacksea 68 — 56
        # P38 · 1973-bukry-panama 63 · 2001-winter-bermuda 63 — 58
        # P38 · 1974-schrader-indian 112 · 1978-bukry-blakenose 40 — 60
        # P38 · 1977-fenner-atlantic 260 — 61
        # P38 · 1976-schrader-norwegiansea 303 — 62
        # P38 · 1984-baldauf-rockall 96 · 1985-barron-equatorial 85 · 1980-barron-eastpacific-tropical 69 — 65
        # P38 · 1987-baldauf-northatlantic 53 · 1986-ciesielski-chatham 39 · 1985-winsborough-middleamerica 50 — 68
        # P38 · 2003-sanfilippo-australianbight 18 · 1996-stabell-iceland 9 · 1991-fourtanier-eastindian 38 · 1983-gombos-riogrande 15 · 2004-barron-eqpacific 16 — 73
        # P38 · 1995-hemphill-santabarbara 35 · 1991-fourtanier-indian 48 · 1990-fenner-westindian 39 · 1982-jouse-guatemala 53 — 77
        # P38 · 1996-scherer-greenland 103 · 1984-gombos-cape 27 · 1974-jouse-timor 47 · 1973-hajos-mediterranean 83 — 81
        # P38 · 1980-bukry-northwestatlantic 8 · 1984-fenner-paleogene 11 · 1990-kaczmarska-bengalfan 4 · 1996-burckle-newjersey 18 — 85
        # P38 · 1996-koc-iceland 20 · 1993-lange-ontongjava 14 · 1989-baldauf-labrador 51 · 1989-monjanel-baffin 28 · 1984-sancetta-benguela 4 · 1984-gombos-southatlantic 6 · 1982-martini-philippine 13 · 1978-schrader-messinian 21 · 1999-koc-gardar 10 — 94
        # 365 · PaperMeister 에만 있던 넷(항목 42·17·16·9) — 98
        self.assertEqual(Atlas.objects.count(), 98)
        # 2,751 이었다가 **논문 캡션의 속명 약자를 펴면서 셋이 합쳐졌다**(211 ·
        # 2001 브랜스필드의 `C. fasciolata`·`T. antarctica`·`F. ritscheri` 가
        # 같은 논문의 온전한 이름과 한 항목이 됐다). P38 의 179 를 더해 2,927,
        # 132 를 더해 3,059, 35 를 더해 3,094, 10 을 더해 3,104, 7 을 더해 3,111,
        # 115 를 더해 3,226, 16 을 더해 3,242, 17 을 더해 3,259,
        # 70 을 더해 3,329, 24 를 더해 3,353, 70 을 더해 3,423,
        # 30 을 더해 3,453, 22 를 더해 3,475,
        # 85 를 더해 3,560, 86 을 더해 3,646,
        # 123 을 더해 3,769, 2 를 더해 3,771, 127 을 더해 3,898,
        # 74 를 더해 3,972, 32 를 더해 4,004, 172 를 더해 4,176,
        # 55 를 더해 4,231, 180 을 더해 4,411,
        # 320 을 더해 4,731,
        # 219 를 더해 4,950
        # 항목 147 더해 5,097
        # 항목 149 더해 5,246
        # 항목 126 더해 5,372
        # 항목 152 더해 5,524
        # 항목 260 더해 5,784
        # 항목 303 더해 6,087
        # 항목 250 더해 6,337
        # 항목 142 더해 6,479
        # 항목 96 더해 6,575
        # 항목 175 더해 6,750
        # 항목 260 더해 7,010
        # 항목 41 더해 7,051
        # 항목 167 더해 7,218
        # 365 — 넷이 84 를 더하고, 1985 Akiba 의 꼬리 붙은 이름 다섯이 제 종에 합쳐지고,
        # 1976 노르웨이해 pl.7 의 14a·14b 가 갈려 7,298
        self.assertEqual(total_e, 7298)
        # **속 자리에 약자가 남아 있으면 안 된다** (211). `C.` 가 속 필터에
        # 속처럼 뜨고 `binomial` 이 `C. centralis` 라 학명·산출·기준면을 하나도
        # 못 짚는다 — 14건이 그랬다. 파서가 못 편 것은 여기서 잡힌다
        left = list(AtlasEntry.objects.filter(genus__endswith=".")
                    .values_list("atlas__key", "name"))
        self.assertEqual(left, [], "속명 약자가 안 펴진 항목")


class CheckAtlasTest(DiaRUGATestCase):
    """`check_db.py` 11번 — 안 맞는 속을 세는가."""

    def setUp(self):
        self.imp = _load("import_atlas")
        self.chk = _load("check_db")
        self.chk.problems.clear()
        # **픽스처의 is_taxon 분류를 전부 담은 도감**을 세운다 — 하나만 담으면
        # 나머지가 늘 걸려 "치우면 풀린다" 를 볼 수가 없다
        self.taxa = list(ClassDef.objects.filter(is_taxon=True, active=True))
        self.assertTrue(self.taxa, "is_taxon 분류가 픽스처에 있어야 한다")
        genera = sorted({c.label.split()[0] for c in self.taxa})
        self.imp.put(doc([entry(i + 1, f"{g} sp", g)
                          for i, g in enumerate(genera)]), 0)

    def run_check(self):
        self.chk.problems.clear()
        self.chk.check_atlas()
        return {name for name, _n, _why in self.chk.problems}

    def test_도감에_없는_속이면_걸리고_맞추면_풀린다(self):
        self.assertNotIn("분류(is_taxon)의 속이 도감에 없다", self.run_check())

        c = self.taxa[0]
        was = c.label
        # 한국 도감의 옛 표기다. `Chaetoceras`(홍조류) 와 `Chaetoceros`(규조)는
        # 둘 다 실재하는 속이라 **한 글자가 계를 가른다** (P15 5.2)
        c.label = "Chaetoceras"
        c.save(update_fields=["label"])
        self.assertIn("분류(is_taxon)의 속이 도감에 없다", self.run_check())

        c.label = was
        c.save(update_fields=["label"])
        self.assertNotIn("분류(is_taxon)의 속이 도감에 없다", self.run_check())

    def test_속의_파편은_그_속으로_맞춘다(self):
        """`Eucampia 파편` 은 도감에 `Eucampia` 만 있어도 안 걸린다 (237)."""
        self.assertTrue(ClassDef.objects.filter(key="eucampia_frag",
                                                is_taxon=True).exists())
        self.assertNotIn("분류(is_taxon)의 속이 도감에 없다", self.run_check())

    def test_도감이_안_들어와_있으면_건너뛴다(self):
        Atlas.objects.all().delete()
        self.assertEqual(self.run_check(), set())

    def test_작업_이름을_넣으면_그_종명이_안_걸린다(self):
        """**속에서 멈춘 동정에 적는 이름** (186 · `atlas/working-names.json`).

        `Chaetoceros spp.` 는 색인 어디에도 없는 이름이라 검사가 "도감에 없다"
        로 센다. 개체 1,166개에 앉히면 그 경고가 1,166건이 되고, **늘 켜진
        경고는 아무도 안 봐서 진짜 어긋난 이름을 놓치게 만든다**(140 에서
        겪은 자리다). 그래서 이름 쪽을 도감에 세운다.

        되살려서 본다 — 그 항목을 빼면 도로 걸려야 한다.
        """
        w = fx.make_world(slug="rs23-spp", site_code="RSPP")
        DiatomObject.objects.create(viewpoint=w.vp, species="Chaetoceros spp.")
        self.assertIn("개체 종명이 도감에 없다", self.run_check())

        # **표식은 항목에 붙는다** — `atlas/working-names.json` 과 같은 모양이다.
        # 빠뜨리면 자리 검사에 걸린다(조용해지는 쪽이 아니라 시끄러워지는 쪽이라
        # 안전하다)
        self.imp.put(doc([entry(1, "Chaetoceros spp.", "Chaetoceros",
                                placements=[], binomial="", rank="genus_only",
                                extra={"working_name": True})],
                         key="working-names"), 90)
        self.assertNotIn("개체 종명이 도감에 없다", self.run_check())

        # **자리 검사가 대신 켜지지 않는다** (186). 도판이 없는 항목이라
        # 「자리가 없는 도감 항목」에 걸리면 경고 하나를 닫고 다른 하나를 연
        # 것이 된다 — 그 안내("1단계 파서를 다시 돌린다")도 이 항목엔 틀린 말이다
        self.assertNotIn("자리가 없는 도감 항목", self.run_check())

        # 항목을 빼면 도로 걸린다 — 이 시험이 실패할 수 있는 것이어야 한다
        AtlasEntry.objects.filter(name="Chaetoceros spp.").delete()
        self.assertIn("개체 종명이 도감에 없다", self.run_check())

    def test_작업_이름이_아니면_자리가_없는_것이_걸린다(self):
        """**빼는 것이 작업 이름뿐인가.** 통째로 안 세게 되면 색인이 놓친
        표제어를 영영 못 잡는다 — 그쪽이 이 검사의 본디 일이다."""
        self.imp.put(doc([entry(1, "Navicula nowhere", "Navicula",
                                placements=[])], key="no-place"), 91)
        self.assertIn("자리가 없는 도감 항목", self.run_check())
