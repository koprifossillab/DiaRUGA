"""도감 한쪽 보기의 오른쪽 목록 — 이 쪽에 나오는 항목 (364).

## 되살려서 잡히는가

- 1번 — `atlas_page_entries` 의 `Q(pdf_plate_page=n)` 를 빼면 실패한다.
  다권 도감(Schmidt)은 도판이 `pdf_plate_page` 에만 있어 **도판 쪽을 열면
  목록이 빈다** — 예외 없이 "짚는 항목이 없다" 고 말한다
- 2번 — `vol_code(...) != vol` 거르기를 빼면 실패한다. Schmidt 는 쪽 번호를
  권마다 다시 세서 **다른 권의 같은 번호 쪽 항목**이 섞인다
- 3번 — `here` 를 `_row_figure` 로 바꾸면 실패한다. 그 종의 **다른 도판
  크롭**이 와서 지금 보는 도판에서 그 그림을 찾을 수 없다
- 4번 — 정렬을 문자열 그림 번호로 바꾸면 실패한다(`10` 이 `2` 앞에 온다)
- 5번 — 행 조각을 검색 결과와 따로 적으면(조각을 안 부르면) 실패한다
"""
from pathlib import Path

from django.conf import settings
from django.test import Client
from django.urls import reverse

from viewer.models import Atlas, AtlasEntry, AtlasPlacement

from .base import DiaRUGATestCase, write_image
from .test_atlas_area import seed_plates
from .test_atlas_pages import seed as seed_schmidt


class AtlasPageEntriesTests(DiaRUGATestCase):
    def setUp(self):
        super().setUp()
        self.c = Client()
        root = Path(settings.DATA_ROOT)
        seed_schmidt(root)                     # schmidt/band1 p68·p69
        s = Atlas.objects.create(key="schmidt", title="A. Schmidt, Atlas",
                                 short="Schmidt", sort_order=0)

        def entry(atlas, seq, name, *places):
            e = AtlasEntry.objects.create(atlas=atlas, seq=seq, name=name,
                                          genus=name.split()[0], binomial=name,
                                          rank="species")
            for i, kw in enumerate(places):
                AtlasPlacement.objects.create(entry=e, seq=i, **kw)
            return e

        # 해설면 68 · 도판면 69 (다권 도감의 꼴)
        entry(s, 1, "Coscinodiscus asteromphalus",
              dict(plate=1, figures="3", volume="Band1", pdf_page=68, pdf_plate_page=69))
        # 같은 쪽 번호, 다른 권 — 섞이면 안 된다
        entry(s, 2, "Coscinodiscus radiatus",
              dict(plate=9, figures="1", volume="Band2", pdf_page=68, pdf_plate_page=69))
        # 다른 쪽
        entry(s, 3, "Coscinodiscus oculus-iridis",
              dict(plate=2, figures="1", volume="Band1", pdf_page=70, pdf_plate_page=71))
        self.schmidt69 = reverse("atlas_page", args=["schmidt", "band1", 69])

        # 논문 도판 — 도판 쪽이 `pdf_page` 이고 그림마다 크롭이 있다
        seed_plates(root, ["1992-harwood-kerguelen"])   # atlases.json 을 덮는다 — 둘 다 싣는다
        import json
        mf = json.loads((root / "atlas" / "atlases.json").read_text())
        mf["atlases"]["schmidt"] = {"code": "schmidt", "label": "Schmidt",
                                    "volumes": [{"code": "band1", "label": "Band 1",
                                                 "pages": 308}]}
        (root / "atlas" / "atlases.json").write_text(json.dumps(mf))
        write_image("atlas/1992-harwood-kerguelen/main/p0002.png", size=(40, 56))
        h = Atlas.objects.create(key="1992-harwood-kerguelen", title="Harwood 1992",
                                 short="Harwood 1992", sort_order=1)
        crop = "atlas/1992-harwood-kerguelen/crops/pl{}_fig{:02d}.png"
        entry(h, 1, "Actinocyclus ingens",
              dict(plate=2, figures="1", pdf_page=2, crop_image=crop.format(2, 1)),
              dict(plate=1, figures="10", pdf_page=1, crop_image=crop.format(1, 10)))
        entry(h, 2, "Thalassiosira lentiginosa",
              dict(plate=1, figures="2", pdf_page=1, crop_image=crop.format(1, 2)))
        self.paper1 = reverse("atlas_page", args=["1992-harwood-kerguelen", "main", 1])

    def side(self, url):
        html = self.c.get(url).content.decode()
        self.assertIn('id="apside"', html, "오른쪽 목록 칸이 없다")
        return html[html.index('id="apside"'):html.index("</aside>")]

    # 1) 도판면(pdf_plate_page)으로도 짚는다
    def test_도판_쪽을_열면_그_쪽_항목이_뜬다(self):
        side = self.side(self.schmidt69)
        self.assertIn("Coscinodiscus asteromphalus", side)
        self.assertNotIn("Coscinodiscus oculus-iridis", side)

    # 2) 권이 다르면 같은 쪽 번호라도 안 섞인다
    def test_다른_권의_같은_쪽은_안_섞인다(self):
        self.assertNotIn("Coscinodiscus radiatus", self.side(self.schmidt69))

    # 3) 크롭은 이 쪽 것만
    def test_크롭은_이_쪽_것만(self):
        import re
        side = self.side(self.paper1)
        # 썸네일 칸만 본다 — 행의 자리 줄에는 그 종의 다른 도판 칩도 있다(검색 결과와 같다)
        thumbs = "".join(re.findall(r'<div class="pcrops">(.*?)</div>', side, re.S))
        self.assertIn("pl1_fig10.png", thumbs)
        self.assertNotIn("pl2_fig01.png", thumbs,
                         "다른 도판의 크롭이 왔다 — 지금 도판에서 못 찾는다")

    # 4) 그림 번호 순 — 숫자로
    def test_그림_번호_순(self):
        side = self.side(self.paper1)
        self.assertLess(side.index("Thalassiosira lentiginosa"),   # fig. 2
                        side.index("Actinocyclus ingens"))         # fig. 10

    # 5) 검색 결과와 같은 조각으로 그린다
    def test_검색_결과와_같은_서식(self):
        side = self.side(self.paper1)
        self.assertIn('<div class="entry">', side)
        self.assertIn('class="places"', side)
        q = self.c.get(reverse("atlas"), {"q": "Actinocyclus"}).content.decode()
        self.assertIn('<div class="entry">', q, "검색 결과의 행이 사라졌다")

    # 6) 짚는 항목이 없으면 그렇게 말한다 — 빈 칸을 남기지 않는다
    def test_항목이_없는_쪽(self):
        write_image("atlas/1992-harwood-kerguelen/main/p0003.png", size=(40, 56))
        side = self.side(reverse("atlas_page",
                                 args=["1992-harwood-kerguelen", "main", 3]))
        self.assertIn("이 쪽을 짚는 것이 없습니다", side)
        self.assertNotIn('<div class="entry">', side)

    # 7) 두 쪽 보기에는 안 붙는다 — 펼침이 폭을 다 쓴다
    def test_두_쪽_보기에는_없다(self):
        html = self.c.get(self.schmidt69, {"spread": "1"}).content.decode()
        self.assertNotIn('id="apside"', html)
