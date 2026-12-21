"""**어느 묶음이 어느 권역을 보는가** (2026-08-26 · `pipeline/batch_scope.py`).

검출 방침이 권역마다 갈렸다 — 남극은 YOLO 로 학습시키고 한국은 SAM 으로만
본다. 폴러는 조리법이 적힌 묶음마다 **새 슬라이드 전부**를 돌기 때문에, 방침을
말로만 정해 두면 자료가 들어오는 순간 조용히 어겨진다(실제로 한국 BP 두
슬라이드에 `yolo-3차` 검출 467건이 들어와 있었다).

**되살려서 잡히는 것**을 본다: `areas` 를 떼면 아래 시험들이 무너져야 한다.
"""
import sys
from pathlib import Path

from .base import DiaRUGATestCase
from . import factories as fx

# `batch_scope` 는 `pipeline/` 에 있다 — 저장소에서는 디렉토리가 갈려 있다
# (`/srv/DiaRUGA/scripts` 는 평평해서 그쪽에서는 그냥 옆에 있다).
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "pipeline"))
import batch_scope                                                  # noqa: E402


class AllowedAreasTest(DiaRUGATestCase):
    """규칙 자체 — Django 를 안 탄다."""

    def test_적혀_있지_않으면_전부_본다(self):
        """**옛 묶음은 아무것도 안 바뀌어야 한다.**"""
        self.assertIsNone(batch_scope.allowed_areas({"backend": "yolo"}))
        self.assertTrue(batch_scope.allows({"backend": "yolo"}, "kr"))
        self.assertTrue(batch_scope.allows(None, "ant"))

    def test_적힌_권역만_본다(self):
        r = {"backend": "yolo", "areas": ["ant"]}
        self.assertTrue(batch_scope.allows(r, "ant"))
        self.assertFalse(batch_scope.allows(r, "kr"))

    def test_쉼표로_적어도_읽는다(self):
        self.assertEqual(batch_scope.allowed_areas({"areas": "ant, kr"}),
                         ["ant", "kr"])
        self.assertTrue(batch_scope.allows({"areas": "ant,kr"}, "kr"))

    def test_빈_목록은_전부가_아니다(self):
        """**비어 버린 값이 '전부' 로 읽히면 막으려던 것이 통과한다.**"""
        self.assertEqual(batch_scope.allowed_areas({"areas": []}), [])
        self.assertFalse(batch_scope.allows({"areas": []}, "ant"))

    def test_권역을_모르면_거른다(self):
        """소속이 끊긴 슬라이드. **모르겠으면 통과이면 문이 아니다.**"""
        r = {"areas": ["ant"]}
        self.assertFalse(batch_scope.allows(r, ""))
        self.assertFalse(batch_scope.allows(r, None))
        self.assertIn("권역을 알 수 없다", batch_scope.why(r, "", "yolo-3차"))

    def test_이유를_말한다(self):
        """조용히 빠지면 '왜 이 슬라이드만 비어 있나' 를 나중에 묻게 된다."""
        why = batch_scope.why({"areas": ["ant"]}, "kr", "yolo-3차")
        self.assertIn("yolo-3차", why)
        self.assertIn("kr", why)
        self.assertEqual(batch_scope.why({"areas": ["ant"]}, "ant"), "")



class ExcludeObsTest(DiaRUGATestCase):
    """관찰 이름표로 뺀다 — `exclude_obs` (P29 6절 5 · 248). 권역만으로는 RS21 Smear 가 통과한다."""

    R = {"backend": "yolo", "areas": ["ant"], "exclude_obs": ["Smear"]}

    def test_적혀_있지_않으면_이름표를_안_본다(self):
        """**옛 묶음은 아무것도 안 바뀌어야 한다** — 이름표를 안 넘겨도 돈다."""
        self.assertTrue(batch_scope.allows({"areas": ["ant"]}, "ant"))
        self.assertTrue(batch_scope.allows({"areas": ["ant"]}, "ant", "Smear"))
        self.assertFalse(batch_scope.restricts({"backend": "yolo"}))

    def test_적힌_이름표를_뺀다(self):
        self.assertFalse(batch_scope.allows(self.R, "ant", "Smear"))
        self.assertFalse(batch_scope.allows(self.R, "ant", " smear "))   # 대소문자·공백
        self.assertTrue(batch_scope.allows(self.R, "ant", "Bulk"))

    def test_이름표가_없는_관찰은_통과한다(self):
        """빈 이름표는 "모름" 이 아니라 "이름표 없음" — 대부분의 관찰이 그렇다."""
        self.assertTrue(batch_scope.allows(self.R, "ant", ""))

    def test_이름표를_모르면_거른다(self):
        """넘기는 것을 잊은 자리가 조용히 통과시키면 문이 아니다."""
        self.assertFalse(batch_scope.allows(self.R, "ant"))
        self.assertFalse(batch_scope.allows(self.R, "ant", None))
        self.assertIn("이름표를 알 수 없다", batch_scope.why(self.R, "ant", "yolo-4차"))

    def test_권역이_먼저_걸린다(self):
        self.assertFalse(batch_scope.allows(self.R, "kr", ""))
        self.assertIn("권역", batch_scope.why(self.R, "kr", "yolo-4차", ""))

    def test_이유와_표에_이름표를_적는다(self):
        why = batch_scope.why(self.R, "ant", "yolo-4차", "Smear")
        self.assertIn("Smear", why)
        self.assertIn("이름표", why)
        self.assertEqual(batch_scope.why(self.R, "ant", "yolo-4차", ""), "")
        self.assertIn("이름표 smear 빼고", batch_scope.label_for_plan(self.R))
        self.assertTrue(batch_scope.restricts({"exclude_obs": ["Smear"]}))


class SlideAreaTest(DiaRUGATestCase):
    """슬라이드에서 권역을 어떻게 읽는가 — **소속은 `Slide` 에 없다.**"""

    def area_of(self, slide):
        import segment_diatoms                                      # noqa: PLC0415
        return segment_diatoms.slide_area(slide)

    def test_시료를_거쳐_올라간다(self):
        w = fx.make_world(slug="rs23", area="ant", site_code="RS23")
        self.assertEqual(w.slide.sample.locality.site.area, "ant")

    def test_한국_슬라이드는_kr_이다(self):
        w = fx.make_world(slug="bp09-0901", area="kr", kind="outcrop",
                          site_code="BP", loc_code="BP09",
                          sample_code="0901", depth_cm=None)
        self.assertEqual(w.slide.sample.locality.site.area, "kr")

    def test_소속이_끊기면_빈_값이다(self):
        """예외로 죽지 않는다 — 무엇을 할지는 `batch_scope` 가 정한다."""
        w = fx.make_world(slug="rs23")
        w.slide.sample = None
        self.assertEqual(
            getattr(getattr(getattr(w.slide, "sample", None),
                            "locality", None), "site", None), None)


class IncludeObsTest(DiaRUGATestCase):
    """**권역 밖이어도 도는 이름표** (362 · 사용자 2026-12-21).

    `sam2-전수` 를 `kr` 로 좁히면 RS21 Smear(남극 · SAM 으로만 센다)가 어느 묶음에도
    안 걸려 검출이 0 이 되고 검토가 영영 잠긴다. **되살려서 잡히는 것**: `allows` 의
    `_included` 갈래를 빼면 `test_Smear_는_권역_밖이어도_돈다` 가 무너진다.
    """
    SAM = {"backend": "sam2", "areas": ["kr"], "include_obs": ["Smear"]}

    def test_한국은_돈다(self):
        self.assertTrue(batch_scope.allows(self.SAM, "kr", ""))

    def test_남극은_건너뛴다(self):
        self.assertFalse(batch_scope.allows(self.SAM, "ant", ""))
        self.assertIn("ant", batch_scope.why(self.SAM, "ant", "sam2-전수", ""))

    def test_Smear_는_권역_밖이어도_돈다(self):
        self.assertTrue(batch_scope.allows(self.SAM, "ant", "Smear"))
        self.assertTrue(batch_scope.allows(self.SAM, "ant", " smear "))

    def test_이름표를_모르면_기대지_않는다(self):
        self.assertFalse(batch_scope.allows(self.SAM, "ant"))
        self.assertFalse(batch_scope.allows(self.SAM, "ant", None))

    def test_빼는_이름표가_먼저다(self):
        r = {**self.SAM, "exclude_obs": ["Smear"]}
        self.assertFalse(batch_scope.allows(r, "ant", "Smear"))

    def test_YOLO_조리법은_그대로다(self):
        y = {"backend": "yolo", "areas": ["ant"], "exclude_obs": ["Smear"]}
        self.assertTrue(batch_scope.allows(y, "ant", ""))
        self.assertFalse(batch_scope.allows(y, "ant", "Smear"))
        self.assertFalse(batch_scope.allows(y, "kr", ""))

    def test_표에_적힌다(self):
        self.assertEqual(batch_scope.label_for_plan(self.SAM),
                         "권역 kr · 이름표 smear 는 권역 밖도")
