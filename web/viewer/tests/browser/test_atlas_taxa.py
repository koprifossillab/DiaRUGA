"""도감 분류 목록의 여럿 고르기 · 비교 메뉴 (368).

- 1번 — 권역·시대를 하나만 보내거나, 고른 것을 안 남기면 실패한다
- 3번 — 첫 화면의 바둑판이 왼쪽 목록과 따로 거르거나, 고른 것을 주소에 안
  남기면 실패한다 (368)
- 넓은 화면 — 본문에 폭 상한을 다시 걸어 바둑판 오른쪽이 비면 실패한다 (377)
- 2번 — 비교 화면을 빈 주소로 열 때 담은 것을 지우면 실패한다
"""
import json

from django.urls import reverse

from .base import BrowserTestCase
from ...models import Atlas, AtlasEntry, ClassDef


class AtlasTaxaTest(BrowserTestCase):

    def make_data(self):
        # 권역은 도감 코드가 정한다(`atlas.PROFILES`) — 실제 코드 셋을 쓴다
        for i, (key, name) in enumerate((("korean", "Aaa korea"),
                                         ("1991-fryxell-eucampia", "Bbb polar"),
                                         ("1999-koc-gardar", "Ccc north"))):
            a, _ = Atlas.objects.get_or_create(
                key=key, defaults={"title": key, "short": key, "sort_order": i})
            AtlasEntry.objects.create(atlas=a, seq=9000 + i, name=name, binomial=name,
                                      genus=name.split()[0], rank="species")

    def genera(self, page, want):
        page.wait_for_function(
            "want => JSON.stringify([...document.querySelectorAll('.dxtree i.gn')]"
            ".map(e => e.textContent)) === want", arg=json.dumps(want, separators=(",", ":")),
            timeout=10_000)

    def test_권역을_여럿_고르고_다음_쪽에서도_남는다(self):
        page = self.open(reverse("atlas"))
        self.genera(page, ["Aaa", "Bbb", "Ccc"])
        page.click("#dxarea summary")
        page.check("#dxarea input[value=korea]")
        self.genera(page, ["Aaa"])
        self.assertTrue(page.is_visible("#dxarea .opts"), "하나 고르자 접혔다 — 더 못 고른다")
        page.check("#dxarea input[value=natlantic]")
        self.genera(page, ["Aaa", "Ccc"])
        self.assertIn("+1", page.inner_text("#dxarea summary"))
        page.goto(self.live_server_url + reverse("atlas_taxon", args=["Bbb"]))
        self.genera(page, ["Aaa", "Ccc"])
        page.click("#dxarea summary")
        page.click("#dxarea .none")
        self.genera(page, ["Aaa", "Bbb", "Ccc"])
        self.assertFalse(page.is_visible("#dxarea .opts"))

    def cards(self, page, want):
        page.wait_for_function(
            "want => JSON.stringify([...document.querySelectorAll('#hmgrid .nm')]"
            ".map(e => e.textContent)) === want", arg=json.dumps(want, separators=(",", ":")),
            timeout=10_000)

    def test_첫_화면은_모든_종이고_거르개가_왼쪽과_한_몸이다(self):
        page = self.open(reverse("atlas"))
        self.cards(page, ["Aaa korea", "Bbb polar", "Ccc north"])
        self.assertEqual(page.locator("#hmgrid .pic.none").count(), 3)
        page.click('.hmf [data-v="korea"]')
        page.click('.hmf [data-v="natlantic"]')
        self.cards(page, ["Aaa korea", "Ccc north"])
        self.genera(page, ["Aaa", "Ccc"])
        self.assertIn("+1", page.inner_text("#dxarea summary"))
        # 새로고침해도 남고, 이름으로 더 좁힌다
        page.reload()
        self.cards(page, ["Aaa korea", "Ccc north"])
        page.fill("#hmq", "north")
        self.cards(page, ["Ccc north"])
        self.assertIn("name=north", page.url)
        # 왼쪽에서 바꿔도 바둑판이 따라온다
        page.fill("#hmq", "")
        page.click("#dxarea summary")
        page.uncheck("#dxarea input[value=korea]")
        self.cards(page, ["Ccc north"])
        # 그림이 없는 종은 「그림 있음」 에서 빠지고 그렇게 말한다
        page.click('.hmf [data-v="fig"]')
        self.cards(page, [])
        self.assertIn("맞는 종이 없습니다", page.inner_text("#hmsay"))
        page.click("#hmclear")
        self.cards(page, ["Aaa korea", "Bbb polar", "Ccc north"])

    def test_넓은_화면에서_바둑판이_오른쪽_끝까지_간다(self):
        page = self.open(reverse("atlas"))
        self.cards(page, ["Aaa korea", "Bbb polar", "Ccc north"])
        box = """() => { const r = s => document.querySelector(s).getBoundingClientRect();
            return {side: r('.dxside').width, right: r('#hmgrid').right,
                    cols: getComputedStyle(document.querySelector('#hmgrid'))
                          .gridTemplateColumns.split(' ').length}; }"""
        page.set_viewport_size({"width": 1440, "height": 900})
        narrow = page.evaluate(box)
        page.set_viewport_size({"width": 2560, "height": 900})
        wide = page.evaluate(box)
        self.assertGreater(wide["right"], 2560 - 60, "바둑판 오른쪽이 비었다")
        self.assertGreater(wide["cols"], narrow["cols"])
        self.assertEqual(wide["side"], narrow["side"], "왼쪽 목차의 폭이 바뀌었다")

    def test_비교_메뉴는_담은_것을_들고_간다(self):
        page = self.open(reverse("atlas"))
        key = "korean:Aaa korea"
        page.evaluate("k => localStorage.setItem('diaruga.atlas.compare',"
                      " JSON.stringify([{k: k, n: 'Aaa korea'}]))", key)
        stored = "() => JSON.parse(localStorage.getItem('diaruga.atlas.compare')).length"
        page.goto(self.live_server_url + reverse("atlas_compare"))
        self.assertEqual(page.evaluate(stored), 1, "빈 주소로 열었더니 담은 것이 지워졌다")
        page.click("#dxcmp")
        page.wait_for_selector("#cmp")
        self.assertIn("Aaa korea", page.inner_text("#cmp"))
        page.click(".cdrop")
        page.wait_for_selector("#cmp", state="detached")
        self.assertEqual(page.evaluate(stored), 0)

    def test_분류로_묶으면_목록과_바둑판이_함께_묶인다(self):
        """369. 기준을 안 남기거나, 바둑판이 왼쪽 목록과 따로 묶으면 실패한다."""
        for i, (name, no) in enumerate((("Paralia sulcata", "181"), ("Synedra ulna", "399"))):
            AtlasEntry.objects.create(atlas=Atlas.objects.get(key="korean"), seq=9100 + i,
                                      name=name, binomial=name, genus=name.split()[0],
                                      item_no=no, rank="species")
        for i, (k, label) in enumerate((("round", "원형"), ("rod", "봉상"))):
            ClassDef.objects.update_or_create(key=k, defaults={"label": label, "sort_order": i})
        page = self.open(reverse("atlas"))
        page.wait_for_selector("#hmgrid .nm")
        page.select_option("#dxby", "review")
        page.wait_for_selector("#hmgrid .hg")
        heads = [h.split("\n")[0] for h in page.locator("#hmgrid .hg").all_inner_texts()]
        self.assertTrue(heads[0].startswith("원형 Round"), heads)
        self.assertTrue(heads[1].startswith("봉상 Rod"), heads)
        page.click('.dxtree [data-node=round]')
        self.assertEqual(page.locator(".dxtree .c.open i.gn").all_inner_texts(), ["Paralia"])
        # 다음 쪽에서도 같은 기준이고, 지금 종까지 펴져 있다
        page.goto(self.live_server_url + reverse("atlas_taxon", args=["Synedra_ulna"]))
        page.wait_for_selector(".dxtree [aria-current]")
        self.assertEqual(page.locator(".dxtree .c.open > button").first.get_attribute("data-node"), "rod")
        # 종 쪽의 칸을 누르면 그 칸만 놓인다
        page.click('#class a:has-text("띠돌말 과")')
        page.wait_for_selector("#hmgrid .nm")
        self.assertEqual(page.locator("#hmgrid .nm").all_inner_texts(), ["Synedra ulna"])
        self.assertIn("띠돌말 과 Fragilariaceae", page.inner_text("#hmgrp"))
        page.click("#hmgrp")
        page.wait_for_function("document.querySelectorAll('#hmgrid .nm').length === 5")
        page.select_option("#dxby", "")
        page.wait_for_selector("#hmgrid .hg", state="detached")
