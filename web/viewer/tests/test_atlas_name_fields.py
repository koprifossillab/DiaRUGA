"""도감 표제어의 공통 칸(`tools/parse_atlas.name_fields`).

**속명 앞의 `?`** — 1990 Gersonde & Harwood(P38) Plate 18 의 `?Microorbis convexus`.
고치기 전에는 `?Microorbis` 가 속으로, `?microorbis convexus` 가 이명법으로
들어가 **없는 속과 없는 종이 하나씩 생겼다.** 이름 끝의 `?` 와 같이 `unreadable`
로 두고, 속 칸은 `?` 를 뗀 속명이어야 한다.
"""
import sys
from pathlib import Path

from django.test import SimpleTestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import parse_atlas  # noqa: E402


class LeadingQueryTests(SimpleTestCase):
    def test_속명_앞의_물음표는_unreadable(self):
        f = parse_atlas.name_fields("?Microorbis convexus")
        self.assertEqual(f["rank"], "unreadable")
        self.assertIsNone(f["binomial"])
        self.assertEqual(f["genus"], "Microorbis")
        self.assertEqual(f["name"], "?Microorbis convexus")   # 표제어는 안 고친다

    def test_속명_뒤의_물음표도_unreadable(self):
        # 1991 Fenner 팔레오세(P38) — `Hemiaulus? conicus sp. nov.` 꼴. 꼬리는 뗀 꼴로
        f = parse_atlas.name_fields("Hemiaulus? conicus")
        self.assertEqual(f["rank"], "unreadable")
        self.assertIsNone(f["binomial"])
        self.assertEqual(f["genus"], "Hemiaulus")
        self.assertEqual(f["name"], "Hemiaulus? conicus")

    def test_속명_뒤의_물음표_sp_는_genus_only(self):
        f = parse_atlas.name_fields("Hemiaulus? sp.")
        self.assertEqual(f["rank"], "genus_only")
        self.assertEqual(f["genus"], "Hemiaulus")

    def test_물음표_없는_이름은_그대로(self):
        # `sp. nov.` 꼬리는 `parse_paper_atlas.ACT_TAIL` 이 먼저 뗀다 — 여기서는 뗀 꼴로
        f = parse_atlas.name_fields("Microorbis convexus")
        self.assertEqual(f["rank"], "species")
        self.assertEqual(f["binomial"], "Microorbis convexus")
        self.assertEqual(f["genus"], "Microorbis")
