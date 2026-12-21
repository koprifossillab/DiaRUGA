"""**CZI 받는 폴더 → JPG 날짜 폴더** (359 · `pipeline/czi_inbox.py`).

사용자 방침: 바꾼 뒤 CZI 는 지워도 된다. **바꾸기 전에 지우는 일만은 없어야
한다.** 그래서 이 파일의 시험 대부분은 단계마다 실패를 끼워 넣고 **CZI 가
남는가**를 본다.

**되살려서 잡히는 것**: `convert_folder` 의 지우는 줄을 `_verify` 앞으로
올리면 `test_옮긴_뒤_대조가_어긋나면_CZI_를_남긴다` 가, 대상 폴더 검사를 빼면
`test_같은_날짜_슬라이드가_있으면_덮지_않는다` 가 무너진다.
"""
import datetime as dt
import os
import sys
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image
from django.test import SimpleTestCase

from .base import DiaRUGATestCase

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))
import czi_inbox                                                    # noqa: E402
import zen_meta                                                     # noqa: E402

XML = """<?xml version="1.0" encoding="utf-8"?>
<ImageDocument><Metadata><Information><Image>
  <AcquisitionDateAndTime>{t}</AcquisitionDateAndTime>
  <ComponentBitCount>14</ComponentBitCount>
</Image></Information>
<Scaling><Items><Distance Id="X"><Value>1.1259920634920635E-07</Value></Distance>
</Items></Scaling></Metadata></ImageDocument>"""


def fake_reader(times=None, fail_on=None):
    """CZI 를 안 연다. 파일 이름 → (배열, 비트, XML)."""
    times = times or {}

    def read(path):
        if fail_on and path.name == fail_on:
            raise ValueError("깨진 파일")
        a = np.full((20, 30, 3), 5636, np.uint16)
        t = times.get(path.name, "2026-12-21T07:06:41.5218773Z")
        return a, 14, XML.format(t=t)
    return read


class InboxCase(SimpleTestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "DiatomPhotos"
        self.inbox = self.root / "_czi"
        self.inbox.mkdir(parents=True)
        self.state = Path(self._tmp.name) / "state.json"
        self.logs = []

    def tearDown(self):
        self._tmp.cleanup()

    def put(self, slide, *names):
        d = self.inbox / slide
        d.mkdir(exist_ok=True)
        for n in names:
            (d / n).write_bytes(b"CZI" * 10)
        return d

    def czis(self, slide):
        d = self.inbox / slide
        return sorted(p.name for p in d.glob("*.czi")) if d.exists() else []


class ConvertTest(InboxCase):
    def test_날짜_폴더를_만들고_JPG_와_메타데이터를_채운_뒤_CZI_를_지운다(self):
        d = self.put("RS21-GC02 90cm", "Snap-1.czi", "Snap-2.czi")
        t = czi_inbox.convert_folder(d, self.root, reader=fake_reader(),
                                     log=self.logs.append)
        self.assertEqual(t, self.root / "261221" / "RS21-GC02 90cm")
        self.assertEqual(sorted(p.name for p in t.iterdir()),
                         ["Snap-1.jpg", "Snap-1.jpg_metadata.xml",
                          "Snap-2.jpg", "Snap-2.jpg_metadata.xml"])
        with Image.open(t / "Snap-1.jpg") as im:
            self.assertEqual(im.size, (30, 20))
        self.assertFalse(d.exists())                  # 빈 받는 폴더는 걷는다
        self.assertFalse((self.inbox / "_work" / "RS21-GC02 90cm").exists())
        self.assertIn("CZI 는 지웠다", self.logs[0])

    def test_파이프라인이_메타데이터에서_촬영_시각과_배율을_읽는다(self):
        d = self.put("s", "Snap-1.czi")
        t = czi_inbox.convert_folder(d, self.root, reader=fake_reader(),
                                     log=self.logs.append)
        jpg = t / "Snap-1.jpg"
        self.assertEqual(zen_meta.read_timestamp(jpg),
                         dt.datetime(2026, 12, 21, 7, 6, 41, 521877,
                                     tzinfo=dt.timezone.utc))
        self.assertAlmostEqual(zen_meta.scaling_for(jpg)["um_per_pixel"],
                               0.11259920634920635)

    def test_날짜는_한국_시각의_첫_장으로_정한다(self):
        """UTC 15시는 한국 자정이다 — UTC 날짜로 폴더를 만들면 하루 어긋난다."""
        d = self.put("s", "a.czi", "b.czi")
        r = fake_reader({"a.czi": "2026-12-21T15:30:00Z",
                         "b.czi": "2026-12-21T16:10:00Z"})
        t = czi_inbox.convert_folder(d, self.root, reader=r, log=self.logs.append)
        self.assertEqual(t.parent.name, "261222")

    def test_ZEN_이_내보내던_밝기에_맞춘다(self):
        """배경 5636(14비트) → 158 안팎. 같은 날 ZEN JPG 는 165 였다."""
        v = czi_inbox.to_8bit(np.array([0, 5636, 16383], np.uint16), 14)
        self.assertEqual(v[0], 0)
        self.assertTrue(150 <= v[1] <= 165, v[1])
        self.assertEqual(v[2], 255)


class KeepCziTest(InboxCase):
    """**바꾸기 전에 지우지 않는다** — 단계마다 실패를 끼운다."""

    def test_한_장이라도_못_읽으면_아무것도_안_옮기고_CZI_를_남긴다(self):
        d = self.put("s", "a.czi", "b.czi", "c.czi")
        with self.assertRaises(ValueError):
            czi_inbox.convert_folder(d, self.root, reader=fake_reader(fail_on="b.czi"))
        self.assertEqual(self.czis("s"), ["a.czi", "b.czi", "c.czi"])
        self.assertFalse((self.root / "261221").exists())
        self.assertFalse((self.inbox / "_work" / "s").exists())

    def test_촬영_시각이_없으면_받지_않는다(self):
        d = self.put("s", "a.czi")

        def r(p):
            return np.zeros((4, 4, 3), np.uint16), 14, "<x/>"
        with self.assertRaises(czi_inbox.Refused):
            czi_inbox.convert_folder(d, self.root, reader=r)
        self.assertEqual(self.czis("s"), ["a.czi"])

    def test_같은_날짜_슬라이드가_있으면_덮지_않는다(self):
        old = self.root / "261221" / "s"
        old.mkdir(parents=True)
        (old / "Snap-9.jpg").write_bytes(b"old")
        d = self.put("s", "Snap-1.czi")
        with self.assertRaises(czi_inbox.Refused):
            czi_inbox.convert_folder(d, self.root, reader=fake_reader())
        self.assertEqual(self.czis("s"), ["Snap-1.czi"])
        self.assertEqual(sorted(p.name for p in old.iterdir()), ["Snap-9.jpg"])
        self.assertFalse((self.inbox / "_work" / "s").exists())

    def test_옮긴_뒤_대조가_어긋나면_CZI_를_남긴다(self):
        d = self.put("s", "a.czi")
        real = czi_inbox._verify
        calls = []

        def verify(where, expected):
            calls.append(where)
            if len(calls) == 2:                     # 옮긴 자리에서
                raise RuntimeError("목록이 어긋난다")
            return real(where, expected)
        with mock.patch.object(czi_inbox, "_verify", verify):
            with self.assertRaises(RuntimeError):
                czi_inbox.convert_folder(d, self.root, reader=fake_reader())
        self.assertEqual(self.czis("s"), ["a.czi"])

    def test_JPG_를_쓰다_죽으면_CZI_를_남긴다(self):
        d = self.put("s", "a.czi", "b.czi")
        real = Image.Image.save
        n = []

        def save(self_, fp, *a, **k):
            n.append(fp)
            if len(n) == 2:
                raise OSError("디스크가 찼다")
            return real(self_, fp, *a, **k)
        with mock.patch.object(Image.Image, "save", save):
            with self.assertRaises(OSError):
                czi_inbox.convert_folder(d, self.root, reader=fake_reader())
        self.assertEqual(self.czis("s"), ["a.czi", "b.czi"])
        self.assertFalse((self.root / "261221").exists())

    def test_CZI_말고_다른_파일이_있으면_폴더는_남긴다(self):
        d = self.put("s", "a.czi")
        (d / "메모.txt").write_text("x")
        czi_inbox.convert_folder(d, self.root, reader=fake_reader(), log=self.logs.append)
        self.assertEqual(sorted(p.name for p in d.iterdir()), ["메모.txt"])


class RunTest(InboxCase):
    def test_올리는_중인_폴더는_건드리지_않는다(self):
        self.put("s", "a.czi")
        t0 = 1_800_000_000.0
        os.utime(self.inbox / "s" / "a.czi", (t0, t0))
        czi_inbox.run(self.root, self.state, 5, reader=fake_reader(),
                      log=self.logs.append, now=t0 + 120)
        self.assertEqual(self.czis("s"), ["a.czi"])          # 처음 봤다 — 시계 시작
        czi_inbox.run(self.root, self.state, 5, reader=fake_reader(),
                      log=self.logs.append, now=t0 + 120 + 6 * 60)
        self.assertEqual(self.czis("s"), [])
        self.assertTrue((self.root / "261221" / "s" / "a.jpg").exists())

    def test_거절한_폴더는_내용이_바뀔_때까지_다시_말하지_않는다(self):
        (self.root / "261221" / "s").mkdir(parents=True)
        self.put("s", "a.czi")
        for _ in range(3):
            czi_inbox.run(self.root, self.state, 0, reader=fake_reader(),
                          log=self.logs.append)
        self.assertEqual(len(self.logs), 1, self.logs)
        self.assertIn("받지 않음", self.logs[0])
        self.assertEqual(self.czis("s"), ["a.czi"])

    def test_받는_폴더가_없으면_조용히_끝난다(self):
        self.inbox.rmdir()
        self.assertEqual(czi_inbox.run(self.root, self.state, 0, log=self.logs.append), 0)
        self.assertEqual(self.logs, [])

    def test_밑줄로_시작하는_폴더는_슬라이드가_아니다(self):
        self.put("_work", "a.czi")
        czi_inbox.run(self.root, self.state, 0, reader=fake_reader(), log=self.logs.append)
        self.assertEqual(self.logs, [])


class RealCziTest(InboxCase):
    """pylibCZIrw 로 진짜 CZI 를 써서 읽어 본다 — 채널 순서와 거절 갈래."""

    def write(self, name, planes):
        from pylibCZIrw import czi as pyczi
        p = self.inbox / name
        with pyczi.create_czi(str(p), exist_ok=True) as w:
            for z, a in enumerate(planes):
                w.write(data=a, plane={"T": 0, "Z": z, "C": 0})
        return p

    def test_BGR_을_RGB_로_읽는다(self):
        a = np.zeros((8, 10, 3), np.uint16)
        a[..., 0] = 1000                                     # CZI 의 B
        got, bits, xml = czi_inbox.read_czi(self.write("a.czi", [a]))
        self.assertEqual(got.shape, (8, 10, 3))
        self.assertEqual(int(got[0, 0, 2]), 1000)            # RGB 의 B
        self.assertEqual(int(got[0, 0, 0]), 0)
        self.assertEqual(bits, 14)
        self.assertIn("<ImageDocument", xml)

    def test_Z_스택은_받지_않는다(self):
        z = np.zeros((4, 4, 3), np.uint16)
        with self.assertRaises(czi_inbox.Refused):
            czi_inbox.read_czi(self.write("z.czi", [z, z]))


class ScanSkipsInboxTest(DiaRUGATestCase):
    """정찰이 `_czi/` 를 날짜 폴더로 읽으면 바뀌기 전 폴더를 반입하려 든다."""

    def test_밑줄_폴더는_정찰하지_않는다(self):
        import scan_nas
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in ("_czi/s", "261221/s"):
                (root / rel).mkdir(parents=True)
                (root / rel / "a.jpg").write_bytes(b"x")
            env = {"DIARUGA_NAS_PHOTOS": str(root),
                   "DIARUGA_NAS_STATE": str(root / "state.json")}
            with mock.patch.dict(os.environ, env), \
                    mock.patch.object(scan_nas, "is_mounted", return_value=True):
                rels = [r["rel"] for r in scan_nas.scan(0, remember=False)["slides"]]
        self.assertEqual(rels, ["261221/s"])


class PermissionTest(InboxCase):
    def test_윈도우에서_고칠_수_있게_열어_둔다(self):
        """1000:1000 의 755·644 면 SMB 쪽에서 폴더를 못 지운다."""
        d = self.put("s", "a.czi")
        old = os.umask(0o022)
        try:
            t = czi_inbox.convert_folder(d, self.root, reader=fake_reader(),
                                         log=self.logs.append)
        finally:
            os.umask(old)
        self.assertEqual(t.parent.stat().st_mode & 0o777, 0o777)
        self.assertEqual(t.stat().st_mode & 0o777, 0o777)
        self.assertEqual((t / "a.jpg").stat().st_mode & 0o777, 0o666)
        self.assertEqual((t / "a.jpg_metadata.xml").stat().st_mode & 0o777, 0o666)
