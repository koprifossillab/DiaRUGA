"""소개 화면 — DiaRUGA 가 걸어온 길 (268).

잡는 것은 셋이다. (1) 관리 탭줄에서 가는 길이 있다(길이 없으면 없는 화면이다 — 083).
(2) 지금의 수가 **DB 에서 센 값**이다 — 코드에 박은 숫자가 아니다. (3) 장면마다 단계
수(`data-steps`)와 실제로 적힌 단계 번호가 맞는다 — 어긋나면 스크롤해도 안 켜지는 단계가
생긴다(예외도 경고도 없다).
"""
import re
from collections import defaultdict
from html.parser import HTMLParser

from django.test import Client
from django.urls import reverse

from .base import DiaRUGATestCase
from . import factories as fx
from .. import history


class _Steps(HTMLParser):
    """`section.scene` 마다 `data-steps` 와 안에 적힌 `data-step` 번호들."""

    def __init__(self):
        super().__init__()
        self.depth, self.cur, self.at = 0, None, None
        self.declared, self.used = {}, defaultdict(set)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section":
            self.depth += 1
            if "scene" in (a.get("class") or "").split():
                self.cur, self.at = a.get("id"), self.depth
                self.declared[self.cur] = int(a.get("data-steps") or 1)
        if self.cur and "data-step" in a:
            for s in a["data-step"].split():
                self.used[self.cur].add(int(s))

    def handle_endtag(self, tag):
        if tag == "section":
            if self.depth == self.at:
                self.cur = self.at = None
            self.depth -= 1


class HistoryPageTest(DiaRUGATestCase):

    @classmethod
    def setUpTestData(cls):
        fx.make_classes()
        cls.w = fx.make_world(slug="rs23", n_viewpoints=2, n_candidates=3)

    def setUp(self):
        self.c = Client()

    def test_관리_탭줄에서_가는_길이_있다(self):
        url = reverse("system_settings_history")
        for name in ("system_settings", "system_settings_ops",
                     "system_settings_dataset", "system_settings_pipeline"):
            with self.subTest(name=name):
                self.assertIn(f'href="{url}"', self.c.get(reverse(name)).content.decode())
        r = self.c.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertIn(f'href="{reverse("system_settings")}"', r.content.decode())

    def test_지금의_수는_DB_에서_센다(self):
        live = history.live_counts()
        self.assertEqual(live["viewpoints"], 2)
        self.assertEqual(live["slides"], 1)
        html = self.c.get(reverse("system_settings_history")).content.decode()
        self.assertIn(f'<b>{live["viewpoints"]:,}</b>시야', html)
        self.assertIn(f'<b>{live["reviews"]:,}</b>사람의 교정', html)

    def test_장면의_단계_수와_적힌_단계가_맞는다(self):
        html = self.c.get(reverse("system_settings_history")).content.decode()
        p = _Steps()
        p.feed(html)
        self.assertGreaterEqual(len(p.declared), 8)
        for sid, n in p.declared.items():
            with self.subTest(scene=sid):
                used = p.used.get(sid, set())
                if n > 1:
                    self.assertEqual(used, set(range(n)))
                else:
                    self.assertLessEqual(used, {0})

    def test_지금의_성적은_267_의_수다(self):
        html = self.c.get(reverse("system_settings_history")).content.decode()
        self.assertEqual(history.EVAL_ROUNDS[-1]["src"], "267")
        for v in ("60.6", "66.6", "56.3", "292"):
            self.assertIn(v, html)
        # 장면 차례의 링크가 다 제 장면을 가리킨다
        ids = set(re.findall(r'<section class="scene[^"]*" id="([^"]+)"', html))
        for target in re.findall(r'<a href="#([^"]+)" data-for=', html):
            self.assertIn(target, ids)
