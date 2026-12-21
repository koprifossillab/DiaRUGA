"""GPU 양보 신호 (356 · `pipeline/gpu_yield.py`).

**신호가 남으면 OCR worker 가 안 올라오고, 안 서면 SAM2 가 OOM 으로 죽는다.** 그래서
"들어갈 때 서고, 나갈 때 — 실패·SIGTERM 이어도 — 걷힌다" 와 "빈 메모리를 기다리되
상한이 있다" 를 본다. nvidia-smi 는 가짜로 바꿔 끼운다.
"""
import os
import signal
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import gpu_yield


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s


class HeldTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.path = self.dir / "yield"

    def test_signal_up_inside_and_gone_after(self):
        with gpu_yield.held(100, wait_s=5, path=self.path, free=lambda: 8000):
            self.assertTrue(self.path.exists())
            self.assertIn("DiaRUGA", self.path.read_text())
        self.assertFalse(self.path.exists())

    def test_gone_after_exception(self):
        with self.assertRaises(RuntimeError):
            with gpu_yield.held(100, wait_s=5, path=self.path, free=lambda: 8000):
                raise RuntimeError("검출 실패")
        self.assertFalse(self.path.exists())

    def test_gone_after_sigterm(self):
        # `timeout` 이 보내는 SIGTERM — 기본 처리면 finally 가 안 돌아 신호가 남는다
        before = signal.getsignal(signal.SIGTERM)
        with self.assertRaises(SystemExit):
            with gpu_yield.held(100, wait_s=5, path=self.path, free=lambda: 8000):
                os.kill(os.getpid(), signal.SIGTERM)
        self.assertFalse(self.path.exists())
        self.assertIs(signal.getsignal(signal.SIGTERM), before)   # 되돌려 놓는다

    def test_no_env_does_nothing(self):
        with mock.patch.dict(os.environ, {"DIARUGA_GPU_YIELD": ""}):
            with gpu_yield.held(100, wait_s=5, free=lambda: 0):
                pass
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_missing_folder_is_not_created(self):
        p = self.dir / "nope" / "yield"
        with gpu_yield.held(100, wait_s=5, path=p, free=lambda: 0):
            pass
        self.assertFalse(p.parent.exists())

    def test_waits_until_free(self):
        seq = iter([500, 600, 3000, 7000])
        seen = []
        clock = Clock()
        with mock.patch("gpu_yield.time.monotonic", clock):
            with gpu_yield.held(6144, wait_s=60, path=self.path,
                                free=lambda: seen.append(1) or next(seq),
                                sleep=clock.sleep):
                pass
        self.assertEqual(len(seen), 4)          # 7000 에서 멈췄다

    def test_wait_has_a_ceiling(self):
        clock = Clock()
        ok = gpu_yield.wait_for_free(6144, 10, free=lambda: 500,
                                     sleep=clock.sleep, clock=clock)
        self.assertFalse(ok)
        self.assertGreaterEqual(clock.t, 10)
        self.assertLess(clock.t, 12)

    def test_unreadable_free_does_not_wait(self):
        clock = Clock()
        self.assertFalse(gpu_yield.wait_for_free(6144, 10, free=lambda: None,
                                                 sleep=clock.sleep, clock=clock))
        self.assertEqual(clock.t, 0)

    def test_need_by_backend(self):
        with mock.patch.dict(os.environ, {"DIARUGA_GPU_NEED_MIB": ""}):
            self.assertEqual(gpu_yield.need_mib("sam2"), 6144)
            self.assertEqual(gpu_yield.need_mib("yolo"), 2048)
        with mock.patch.dict(os.environ, {"DIARUGA_GPU_NEED_MIB": "4000"}):
            self.assertEqual(gpu_yield.need_mib("yolo"), 4000)
