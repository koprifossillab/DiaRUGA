"""도감 화면의 권역 구분 (196 · 343) — 해역 아홉(196 에서는 한국 · 남극 · 전역 셋).

권역은 파일에도 DB 에도 없는 **사람의 판단**이라 `viewer/atlas.py` 의
`AREA_OF` 에 못 박혀 있고, 세 자리(도감 카드 · 검색 거르개 · 오프라인
꾸러미)가 같은 표를 본다. 여기서 세우는 것은 그 셋이 어긋나는 자리다.

## 되살려서 잡히는가

- 1번 — `data._atlas_scope` 에서 `area` 갈래를 빼면 실패한다. 남극을
  골랐는데 한국 도감이 나온다
- 2번 — `_atlas_chips` 의 권역 칩에서 `atlas=""` 를 빼면 실패한다. 한국
  도감을 고른 채 남극을 누르면 화면은 남극이고 결과는 한국 도감이다
- 3번 — `_atlas_area_groups` 에서 `("", "권역 미정")` 을 빼거나 `area_of`
  가 모르는 코드를 `"global"` 로 뭉개면 실패한다. 새 도감이 조용히 "전역"
  에 앉는다
- 4번 — `atlas_index` 의 `area_unknown` 을 빼면 실패한다. 모르는 권역을
  받아 놓고 아무 말 없이 빈 화면을 낸다
- 5번 — `atlas_suggest` 뷰가 `area` 를 안 넘기면 실패한다. 남극으로 걸러
  놓고 치는데 한국 이름을 권한다 — 골라도 결과가 빈다
- 6번 — `render_atlas_pages.LEFT_PARITY` 에 도감을 더하면서 `AREA_OF` 를
  안 채우면 실패한다. 굽는 표가 곧 "우리가 가진 도감" 의 목록이다
- 7번 — `atlas/*.json` 을 더하면서 `AREA_OF` 를 안 채우면 실패한다. 6번은
  **굽는 도감(책 셋)만 본다** — 논문 도판집은 쪽을 안 구워 그 표에 없고,
  카드도 안 서서 "권역 미정" 이 화면에 안 뜬다. 그런데 거르개는 `area_of`
  를 보므로 **권역을 골라 찾으면 그 논문의 종이 조용히 빠진다**(207 —
  `2002-censarek-miocene` 이 `?area=antarctic` 에서 사라졌다)
"""
import json
from pathlib import Path

from django.conf import settings
from django.test import Client
from django.urls import reverse

from .base import DiaRUGATestCase, write_image
from .. import atlas as atlas_mod
from ..models import Atlas, AtlasEntry, AtlasPlacement


def seed_plates(root: Path, codes):
    """도감 코드마다 권 하나 · 쪽 하나. 목록 파일도 굽는 스크립트 모양으로."""
    mf = {}
    for code in codes:
        write_image(f"atlas/{code}/main/p0001.png", size=(40, 56))
        mf[code] = {"code": code, "label": f"{code} 도감",
                    "volumes": [{"code": "main", "label": "본권", "pages": 1}]}
    (root / "atlas").mkdir(parents=True, exist_ok=True)
    (root / "atlas" / "atlases.json").write_text(
        json.dumps({"dpi": 300, "atlases": mf}), encoding="utf-8")


def page_of(q):
    """찾은 것이 없으면 도판집 목록이다 (368) — `/atlas/` 는 종 바둑판이 됐다."""
    return reverse("atlas" if any(q.get(k) for k in ("q", "atlas", "genus"))
                   else "atlas_works")


class AtlasAreaTests(DiaRUGATestCase):
    def setUp(self):
        super().setUp()
        self.c = Client()
        k = Atlas.objects.create(key="korean", title="한국동식물도감 제9권",
                                 short="한국 도감", sort_order=0)
        s = Atlas.objects.create(key="schmidt", title="A. Schmidt, Atlas",
                                 short="Schmidt Atlas", sort_order=1)
        e = Atlas.objects.create(key="east-antarctic", title="동남극 도판집",
                                 short="동남극", sort_order=2)
        for atlas, seq, name, genus in (
                (k, 1, "Navicula koreana", "Navicula"),
                (s, 1, "Navicula abrupta", "Navicula"),
                (e, 1, "Navicula glaciei", "Navicula"),
                (e, 2, "Fragilariopsis curta", "Fragilariopsis")):
            en = AtlasEntry.objects.create(atlas=atlas, seq=seq, name=name,
                                           genus=genus, binomial=name,
                                           rank="species")
            AtlasPlacement.objects.create(entry=en, seq=0, plate=1, pdf_page=1)

    def get(self, **q):
        return self.c.get(page_of(q), q).content.decode()

    # 1) 권역으로 거르면 그 권역의 도감만 나온다
    def test_area_filters_search(self):
        html = self.get(q="Navicula", area="antarctic")
        self.assertIn("Navicula glaciei", html)
        self.assertNotIn("Navicula koreana", html)
        self.assertNotIn("Navicula abrupta", html)
        # 도감 칩도 그 권역 것만 — 권역 밖의 도감을 고를 문이 없어야 한다
        self.assertIn("동남극", html)
        self.assertNotIn('title="A. Schmidt, Atlas"', html)
        # 속 목록도 그 권역 것만
        self.assertIn('<option value="Fragilariopsis">', html)
        self.assertNotIn('<option value="Navicula" selected>', html)

    # 2) 권역 칩은 도감을 떼고, 도감 칩은 권역을 들고 간다
    def test_area_chip_drops_atlas_and_atlas_chip_keeps_area(self):
        html = self.get(q="Navicula", atlas="korean")
        # 권역 칩 — `atlas=` 가 없어야 한다
        for line in html.splitlines():
            if 'href="' in line and "area=antarctic" in line and 'class="chip' in line:
                self.assertNotIn("atlas=", line)
                break
        else:
            self.fail("남극 권역 칩이 없다")
        html = self.get(q="Navicula", area="antarctic")
        self.assertIn("atlas=east-antarctic&amp;area=antarctic", html)

    # 3) 카드가 권역별로 서고, 모르는 도감은 "권역 미정" 으로 따로 선다
    def test_cards_grouped_by_area_with_unknown_bucket(self):
        seed_plates(Path(settings.DATA_ROOT),
                    ["korean", "schmidt", "east-antarctic", "zz-newatlas"])
        html = self.get()
        heads = [ln for ln in html.splitlines() if 'class="areahead"' in ln]
        labels = [h.split('class="areahead">', 1)[1].split("\n")[0].strip()
                  for h in heads]
        self.assertEqual(labels[:3], ["한국", "남극", "전역"])
        self.assertIn("권역 미정", html)
        self.assertEqual(atlas_mod.area_of("zz-newatlas"), "",
                         "모르는 도감을 어느 권역에 뭉갰다")
        # 권역을 고르면 그 묶음 하나만
        html = self.get(area="korea")
        self.assertIn("korean 도감", html)
        self.assertNotIn("schmidt 도감", html)
        self.assertNotIn("권역 미정", html)

    # 4) 모르는 권역은 말한다 — 조용히 전체를 내지 않는다
    def test_unknown_area_says_so(self):
        seed_plates(Path(settings.DATA_ROOT), ["korean"])
        html = self.get(area="mars")
        self.assertIn("모르는 권역", html)
        self.assertNotIn("korean 도감", html)
        html = self.get(q="Navicula", area="mars")
        self.assertNotIn("Navicula koreana", html)

    # 5) 자동완성도 거르개 안의 이름만 권한다
    def test_suggest_respects_area_and_atlas(self):
        url = reverse("atlas_suggest")
        rows = self.c.get(url, {"q": "Navi", "area": "antarctic"}).json()["rows"]
        self.assertEqual([r["value"] for r in rows], ["Navicula glaciei"])
        rows = self.c.get(url, {"q": "Navi", "atlas": "korean"}).json()["rows"]
        self.assertEqual([r["value"] for r in rows], ["Navicula koreana"])
        # 거르개가 없으면 셋 다
        rows = self.c.get(url, {"q": "Navi"}).json()["rows"]
        self.assertEqual(len(rows), 3)
        # 화면의 검색창이 그 문을 쓴다
        html = self.get()
        self.assertIn('list="atlas-suggest"', html)
        self.assertIn(url, html)

    # 6) 굽는 표의 도감마다 권역이 정해져 있다
    def test_every_rendered_atlas_has_an_area(self):
        import importlib.util
        src = Path(settings.BASE_DIR).parent / "tools" / "render_atlas_pages.py"
        spec = importlib.util.spec_from_file_location("render_atlas_pages", src)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        missing = sorted(set(mod.LEFT_PARITY) - set(atlas_mod.AREA_OF))
        self.assertEqual(missing, [],
                         f"권역이 안 정해진 도감: {missing} — atlas.AREA_OF 에 적는다")
        for code, area in atlas_mod.AREA_OF.items():
            self.assertIn(area, atlas_mod.AREA_LABEL, f"{code}: 모르는 권역 {area}")

    # 7) 저장소의 도감 JSON 마다 권역이 정해져 있다 — 논문 도판집까지
    def test_every_atlas_json_has_an_area(self):
        src = Path(settings.BASE_DIR).parent / "atlas"
        keys = {json.loads(f.read_text(encoding="utf-8"))["atlas"]["key"]
                for f in src.glob("*.json")}
        # 작업 이름(186)은 도감이 아니라 권역이 없는 것이 맞다
        keys.discard("working-names")
        missing = sorted(keys - set(atlas_mod.AREA_OF))
        self.assertEqual(missing, [],
                         f"권역이 안 정해진 도감: {missing} — atlas.AREA_OF 에 적는다")


def seed_paper_world(tc):
    """한국 도감 하나와 논문 셋(남극 백악기 · 남극 고제3기 · 북대서양 제4기).
    8~14번이 같이 쓴다."""
    tc.c = Client()
    Atlas.objects.create(key="korean", title="한국동식물도감 제9권",
                         short="한국 도감", sort_order=0)
    for i, (key, short) in enumerate(AtlasAreaPaperTests.PAPERS, start=1):
        a = Atlas.objects.create(key=key, title=short, short=short, sort_order=i)
        en = AtlasEntry.objects.create(atlas=a, seq=1, name="Navicula sp.",
                                       genus="Navicula", binomial="",
                                       rank="species")
        AtlasPlacement.objects.create(entry=en, seq=0, plate=1, pdf_page=1)
    seed_plates(Path(settings.DATA_ROOT),
                ["korean"] + [k for k, _ in AtlasAreaPaperTests.PAPERS])


class AtlasAreaPaperTests(DiaRUGATestCase):
    """해역 권역 · 논문 고르기 목록 · 시대 묶음 (343).

    ## 되살려서 잡히는가

    - 8번 — `_atlas_chips` 가 권역 없이도 논문을 칩으로 펴면 실패한다.
      아흔 넘는 칩이 한 줄에 선다. 권역을 고르면 칩이어야 한다
    - 9번 — `_atlas_area_groups` 가 `periods` 를 안 만들거나 카드가 시추·
      시대 줄을 안 내면 실패한다. 백악기 논문과 고제3기 논문이 한 격자에 선다
    - 10번 — `PROFILE` 에 모르는 권역·시대 코드를 적으면 실패한다. 그 도감은
      화면에서 "시대 미정" 이나 "권역 미정" 으로 조용히 밀려난다
    """

    PAPERS = (("1975-mccollum-southernocean", "McCollum 1975"),
              ("1990-gersonde-cretaceous", "Gersonde 1990 백악기"),
              ("1999-koc-gardar", "Koç 1999"))

    def setUp(self):
        super().setUp()
        seed_paper_world(self)

    def get(self, **q):
        return self.c.get(page_of(q), q).content.decode()

    # 8) 권역 없이는 논문이 고르기 목록에, 권역을 고르면 칩에
    def test_papers_in_picker_without_area_and_chips_with_area(self):
        html = self.get()
        chip = 'class="chip" href="/atlas/?atlas=1999-koc-gardar"'
        self.assertNotIn(chip, html)
        self.assertIn('<option value="/atlas/?atlas=1999-koc-gardar">', html)
        self.assertIn('<optgroup label="북대서양·북극해">', html)
        # 다권 도감은 계속 칩이다
        self.assertIn('href="/atlas/?atlas=korean"', html)

        html = self.get(area="natlantic")
        self.assertIn('href="/atlas/?atlas=1999-koc-gardar&amp;area=natlantic"', html)
        self.assertNotIn('class="bookpick"', html)
        # 권역 칩이 도감 수를 말한다
        # 켜진 권역 칩을 다시 누르면 빠진다(346)
        self.assertIn('<a class="chip on" href="/atlas/works/">북대서양·북극해 <span class="dim">14</span>', html)

        # 목록에서 고른 것은 칩으로도 남고, 누르면 빠진다(346 — 여럿을 고른다)
        html = self.get(atlas="1999-koc-gardar")
        self.assertIn('class="chip on" href="/atlas/" title="Koç 1999', html)
        self.assertIn('<option value="/atlas/">✓ Koç 1999', html)
        # 다른 것을 고르면 더해진다
        self.assertIn('<option value="/atlas/?atlas=1999-koc-gardar&amp;'
                      'atlas=1975-mccollum-southernocean">McCollum 1975', html)

    # 9) 논문은 권역 안에서 시대로 묶이고, 카드가 시추·시대를 말한다
    def test_papers_grouped_by_period_with_profile_line(self):
        html = self.get(area="antarctic")
        k = html.index('<h3 class="periodhead">백악기')
        pg = html.index('<h3 class="periodhead">고제3기')
        self.assertLess(k, pg)
        # 백악기 묶음에는 Gersonde 가, 고제3기 묶음에는 McCollum 이 (카드 이름은
        # 굽는 목록의 것 — `seed_plates` 가 "<코드> 도감" 으로 적는다)
        ger = html.index("1990-gersonde-cretaceous 도감")
        mcc = html.index("1975-mccollum-southernocean 도감")
        self.assertTrue(k < ger < pg < mcc, (k, ger, pg, mcc))
        self.assertIn('<div class="prof">ODP 113 · 전기 백악기</div>', html)
        self.assertIn('<div class="prof">DSDP 28 · 올리고세~제4기</div>', html)

    # 10) 표의 권역·시대 코드가 다 아는 것이다
    def test_profile_codes_are_known(self):
        for code, (area, drill, period, age) in atlas_mod.PROFILE.items():
            self.assertIn(area, atlas_mod.AREA_LABEL, f"{code}: 모르는 권역 {area}")
            if code in ("schmidt",):
                continue
            self.assertIn(period, atlas_mod.PERIOD_LABEL, f"{code}: 모르는 시대 {period}")
            self.assertTrue(age, f"{code}: 시대 범위가 비었다")


class AtlasEraTests(DiaRUGATestCase):
    """시대 거르개 (344 · 사용자 2026-12-09). 권역과 같은 자리의 거르개다.

    ## 되살려서 잡히는가

    - 11번 — `data._atlas_scope` 가 `era` 를 안 보면 실패한다. 백악기를 골라
      찾는데 제4기 논문의 종이 나온다
    - 12번 — `_atlas_area_groups` 가 시대로 안 거르면 실패한다. 칩은 백악기인데
      카드는 다 선다
    - 13번 — 권역 칩이 시대를, 시대 칩이 권역을 안 들고 가면 실패한다. 하나를
      누르면 다른 하나가 조용히 풀린다. 칩의 수도 그 둘을 건 채로 센다
    - 14번 — 모르는 시대를 받으면 그렇다고 말한다
    """

    PAPERS = AtlasAreaPaperTests.PAPERS

    def setUp(self):
        super().setUp()
        seed_paper_world(self)

    def get(self, **q):
        return self.c.get(page_of(q), q)

    # 11) 시대로 거르면 그 시대의 도감만 찾는다
    def test_era_filters_search(self):
        def total(**q):
            return self.get(q="Navicula", **q).context["total"]
        self.assertEqual(total(), 3)
        self.assertEqual(total(era="K"), 1)              # Gersonde 1990
        self.assertEqual(total(era="K", area="antarctic"), 1)
        self.assertEqual(total(era="K", area="natlantic"), 0)
        self.assertEqual(total(era="Pg", area="antarctic"), 1)  # McCollum 1975
        # 속 목록도 같은 거르개다
        genera = self.get(era="Q").context["genera"]
        self.assertEqual([(g["genus"], g["n"]) for g in genera], [("Navicula", 1)])

    # 12) 카드도 시대로 걸린다
    def test_era_filters_cards(self):
        html = self.get(era="K").content.decode()
        self.assertIn("1990-gersonde-cretaceous 도감", html)
        self.assertNotIn("1975-mccollum-southernocean 도감", html)
        self.assertNotIn("1999-koc-gardar 도감", html)
        self.assertNotIn("korean 도감", html)
        # 시대를 걸면 논문도 칩이다(많아야 몇십)
        self.assertNotIn('class="bookpick"', html)

    # 13) 권역·시대 칩이 서로를 들고 가고, 수는 둘을 건 채로 센다
    def test_area_and_era_chips_keep_each_other(self):
        ctx = self.get(area="antarctic").context
        for c in ctx["era_chips"]:
            self.assertIn("area=antarctic", c["url"])
            self.assertEqual(c["n"], len(atlas_mod.scope_keys("antarctic", c["code"])),
                             c["code"])
        ctx = self.get(era="K").context
        for c in ctx["area_chips"]:
            self.assertIn("era=K", c["url"])
            self.assertEqual(c["n"], len(atlas_mod.scope_keys(c["code"], "K")),
                             c["code"])
        # 「모든 권역」 은 시대를 남기고, 「지운다」 는 찾은 것만 지운다
        self.assertIn("era=K", ctx["area_all_url"])
        ctx = self.get(q="Navicula", era="K", area="antarctic").context
        self.assertIn("era=K", ctx["clear_url"])
        self.assertIn("area=antarctic", ctx["clear_url"])
        self.assertNotIn("q=", ctx["clear_url"])

    # 14) 모르는 시대는 그렇다고 말한다
    def test_unknown_era_says_so(self):
        html = self.get(era="X").content.decode()
        self.assertIn("모르는 시대입니다", html)
        self.assertIn("이 권역·시대에 도감이 없습니다", html)


class AtlasMultiPickTests(DiaRUGATestCase):
    """도감·권역·시대를 여럿 고른다 (346 · 사용자 2026-12-09).

    ## 되살려서 잡히는가

    - 15번 — `atlas.scope_keys` 가 값 하나만 보면 실패한다. 남극·북대서양을
      골랐는데 한쪽만 나온다. 칸끼리는 둘 다 맞아야 한다(권역 × 시대)
    - 16번 — 칩이 값을 넣었다 빼지 않고 갈아 끼우면 실패한다. 두 번째 권역을
      누르면 첫 번째가 풀린다
    - 17번 — `_atlas_scope` 가 도감 하나만 보면 실패한다
    - 18번 — 권역·시대 칩이 범위 밖의 도감을 안 떼면 실패한다(한국 도감을
      고른 채 남극만 켜면 화면과 결과가 어긋난다). 범위 안의 것까지 떼도
      실패한다 — 권역을 하나 더 켤 때마다 도감을 다시 골라야 한다
    """

    PAPERS = AtlasAreaPaperTests.PAPERS

    def setUp(self):
        super().setUp()
        seed_paper_world(self)

    def get(self, **q):
        return self.c.get(page_of(q), q)

    # 15) 권역 둘 · 시대 둘 — 칸 안은 어느 하나, 칸끼리는 둘 다
    def test_many_areas_and_eras(self):
        def total(**q):
            return self.get(q="Navicula", **q).context["total"]
        self.assertEqual(total(area=["antarctic", "natlantic"]), 3)
        self.assertEqual(total(area=["antarctic", "natlantic"], era=["K", "Q"]), 2)
        self.assertEqual(total(era=["Pg", "Q"]), 2)
        got = set(atlas_mod.scope_keys(["antarctic"], ["K", "Pg"]))
        self.assertEqual(got, set(atlas_mod.scope_keys("antarctic", "K"))
                         | set(atlas_mod.scope_keys("antarctic", "Pg")))
        self.assertIn("1975-mccollum-southernocean", got)
        self.assertNotIn("1999-koc-gardar", got)
        # 카드도 두 권역이 다 선다
        html = self.get(area=["korea", "natlantic"]).content.decode()
        self.assertIn("korean 도감", html)
        self.assertIn("1999-koc-gardar 도감", html)
        self.assertNotIn("1990-gersonde-cretaceous 도감", html)
        # 자동완성도 같은 거르개다
        rows = self.c.get(reverse("atlas_suggest"),
                          {"q": "Navi", "area": ["korea", "natlantic"]}).json()["rows"]
        self.assertEqual(rows, [])     # 논문 쪽은 binomial 이 비어 자동완성에 없다

    # 16) 칩은 넣었다 뺀다
    def test_chips_toggle(self):
        ctx = self.get(area="antarctic", era="K").context
        chips = {c["code"]: c for c in ctx["area_chips"]}
        self.assertTrue(chips["antarctic"]["on"])
        self.assertFalse(chips["natlantic"]["on"])
        self.assertEqual(chips["natlantic"]["url"],
                         "/atlas/works/?area=antarctic&area=natlantic&era=K")
        self.assertEqual(chips["antarctic"]["url"], "/atlas/works/?era=K")
        eras = {c["code"]: c for c in ctx["era_chips"]}
        self.assertEqual(eras["K"]["url"], "/atlas/works/?area=antarctic")
        self.assertEqual(eras["Pg"]["url"], "/atlas/works/?area=antarctic&era=Pg&era=K"
                         if [p for p, _ in atlas_mod.PERIODS].index("Pg")
                         < [p for p, _ in atlas_mod.PERIODS].index("K")
                         else "/atlas/works/?area=antarctic&era=K&era=Pg")
        # 차례는 표의 차례다 — 누른 차례가 주소를 가르지 않는다
        a = self.get(area=["natlantic", "antarctic"]).context["areas"]
        self.assertEqual(a, ["antarctic", "natlantic"]
                         if [c for c, _ in atlas_mod.AREAS].index("antarctic")
                         < [c for c, _ in atlas_mod.AREAS].index("natlantic")
                         else ["natlantic", "antarctic"])

    # 17) 도감도 여럿
    def test_many_atlases(self):
        r = self.get(q="Navicula", atlas=["1990-gersonde-cretaceous", "1999-koc-gardar"])
        self.assertEqual(r.context["total"], 2)
        picked = {c["key"]: c for c in r.context["book_picked"]}
        self.assertEqual(sorted(picked), ["1990-gersonde-cretaceous", "1999-koc-gardar"])
        self.assertEqual(picked["1990-gersonde-cretaceous"]["url"],
                         "/atlas/?q=Navicula&atlas=1999-koc-gardar")
        # 다권 도감 칩을 누르면 더해진다
        chips = {c["key"]: c for c in r.context["book_chips"]}
        self.assertFalse(chips["korean"]["on"])
        self.assertEqual(chips["korean"]["url"], "/atlas/?q=Navicula&atlas=1990-gersonde-cretaceous"
                         "&atlas=1999-koc-gardar&atlas=korean")
        html = r.content.decode()
        self.assertIn('<input type="hidden" name="atlas" value="1990-gersonde-cretaceous">', html)
        self.assertIn('<input type="hidden" name="atlas" value="1999-koc-gardar">', html)

    # 18) 권역·시대를 바꾸면 범위 밖의 도감만 뗀다
    def test_scope_change_drops_only_outside_atlases(self):
        ctx = self.get(atlas=["korean", "1999-koc-gardar"]).context
        chips = {c["code"]: c for c in ctx["area_chips"]}
        self.assertEqual(chips["natlantic"]["url"],
                         "/atlas/?atlas=1999-koc-gardar&area=natlantic")
        self.assertEqual(chips["antarctic"]["url"], "/atlas/?area=antarctic")
        ctx = self.get(atlas="1999-koc-gardar", area="natlantic").context
        chips = {c["code"]: c for c in ctx["area_chips"]}
        self.assertIn("atlas=1999-koc-gardar", chips["antarctic"]["url"])
        self.assertIn("atlas=1999-koc-gardar", ctx["area_all_url"])
