"""한글 입력 상태 · Caps Lock 에서도 글자 단축키가 듣는다 (357).

`e.key` 는 입력된 글자라 한글 입력 상태에서 D 가 'ㅇ'(Windows 는 'Process'),
Caps Lock 이면 'D' 다. 키 처리가 `e.key === 'd'` 로 보던 동안 그리기·분류·지우기가
아무 말 없이 안 들었다. Playwright 의 `keyboard.press` 는 늘 영문 글자를 보내므로
그 상태를 못 만든다 — 키 이벤트를 직접 만들어 보낸다.
"""
from django.urls import reverse

from .base import BrowserTestCase
from .. import factories as fx
from ...models import ObjectReview

PTS = [(420, 300), (500, 300), (500, 360), (420, 360)]

SEND = """([key, code]) => document.dispatchEvent(
    new KeyboardEvent('keydown', {key: key, code: code, bubbles: true, cancelable: true}))"""


class HangulHotkeyTest(BrowserTestCase):

    def make_data(self):
        fx.make_classes()
        self.w = fx.make_world(slug=f"rs23-{self.uniq}",
                               site_code=f"RS{self.uniq}", n_candidates=3)

    def open_review(self):
        page = self.open(reverse("group", args=[self.w.slug, self.w.vp.idx]))
        page.wait_for_selector(".detview .box")
        return page

    def send(self, key, code):
        self.page.evaluate(SEND, [key, code])
        self.page.wait_for_timeout(150)

    def drawing(self):
        return self.page.evaluate(
            "document.getElementById('dv-stack').classList.contains('drawing')")

    def test_한글_상태의_D_로_그리기가_켜진다(self):
        self.open_review()
        self.send("ㅇ", "KeyD")
        self.assertTrue(self.drawing(), "한글 입력 상태에서 D 가 안 듣는다")

    def test_Windows_IME_의_Process_도_듣는다(self):
        self.open_review()
        self.send("Process", "KeyD")
        self.assertTrue(self.drawing())

    def test_Caps_Lock_의_D_도_듣는다(self):
        self.open_review()
        self.send("D", "KeyD")
        self.assertTrue(self.drawing())

    def test_한글_상태로_그리고_분류를_준다(self):
        page = self.open_review()
        self.send("ㅇ", "KeyD")
        for x, y in PTS:
            self.click_image(x, y)
        self.click_image(*PTS[0])
        page.wait_for_timeout(900)
        self.send("ㅈ", "KeyW")                       # 봉상
        page.wait_for_timeout(900)
        self.assertEqual(ObjectReview.objects.get(source="manual").label, "rod")
