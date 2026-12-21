"""اختبارات check_text.py. التشغيل: python3 -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "arabic-writing" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from check_text import check  # noqa: E402

ADD_SPACE = "إضافة مسافة بعد العلامة"


class CheckTextTest(unittest.TestCase):
    def assertFlagged(self, text, found, suggestion=None, kind=None):
        """يتحقق من وجود ملاحظة على «found»، بالاقتراح والنوع إن ذُكرا."""
        issues = check(text)
        for _, _, k, f, s in issues:
            if f == found and suggestion in (None, s) and kind in (None, k):
                return
        self.fail(f"لم تُرصد «{found}» في «{text}»: {issues}")

    def assertClean(self, text):
        self.assertEqual(check(text), [])

    def test_common_spelling_errors(self):
        for text, found, suggestion in [
            ("انشاء الله نلتقي غدًا.", "انشاء الله", "إن شاء الله"),
            ("حضر لاكن تأخر.", "لاكن", "لكن"),
            ("نرجوا الحضور.", "نرجوا", "حذف الألف الفارقة"),
            ("يجب الإلتزام بالموعد.", "الإلتزام", "همزة وصل (ا)"),
        ]:
            with self.subTest(found=found):
                self.assertFlagged(text, found, suggestion)

    def test_jiddan_without_tanween(self):
        self.assertFlagged("المنظر جميل جدا.", "جدا", kind="إملاء")

    def test_verb_wajada_not_flagged(self):
        self.assertClean("وجدا الكتاب.")

    def test_alghayr_as_noun_not_flagged(self):
        for text in ("حقوق الغير", "حقوق الغير.", "حقوق الغير في القانون", "حقوق الغير والمجتمع"):
            with self.subTest(text=text):
                self.assertClean(text)

    def test_alghayr_before_adjective(self):
        for text in ("هذا الأمر الغير مقبول.", "الكلام الغير واضح."):
            with self.subTest(text=text):
                self.assertFlagged(text, "الغير", kind="الأفصح")

    def test_missing_space_after_period_and_colon(self):
        self.assertFlagged("انتهى الاجتماع.بدأ العمل.", ".", ADD_SPACE, "ترقيم")
        self.assertFlagged("النتيجة:جيدة", ":", ADD_SPACE, "ترقيم")

    def test_period_and_colon_with_space_not_flagged(self):
        self.assertClean("انتهى الاجتماع. النتيجة: جيدة.")

    def test_latin_comma(self):
        self.assertFlagged("حضر محمد, ثم خالد.", ",", "،", "فاصلة لاتينية")

    def test_repeated_word(self):
        self.assertFlagged("ذهب في في الصباح.", "في في", "في", "كلمة مكررة")

    def test_clean_sentence(self):
        self.assertClean("إن شاء الله نجتمع غدًا، لكن هذا الشيء مهم.")


if __name__ == "__main__":
    unittest.main()
