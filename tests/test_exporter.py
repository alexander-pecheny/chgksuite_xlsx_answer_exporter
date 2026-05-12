from unittest import TestCase

from chgksuite_xlsx_answer_exporter.exporter import normalize_answer


class NormalizeAnswerTest(TestCase):
    def test_formats_list_as_numbered_parts(self):
        self.assertEqual(
            normalize_answer(["Альфа.", "Бета."]),
            "1) Альфа, 2) Бета",
        )

    def test_formats_list_with_preamble(self):
        self.assertEqual(
            normalize_answer(["Ответы:", ["Альфа;", "Бета."]]),
            "Ответы: 1) Альфа, 2) Бета",
        )

    def test_keeps_scalar_behavior(self):
        self.assertEqual(normalize_answer("Сомали́."), "Сомали")
