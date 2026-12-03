import json
import unittest

from learnmate_core import (
    call_with_fallback,
    offline_quiz_for,
    parse_json_response,
    safe_quiz_from_ai,
    score_quiz,
    offline_explanation_for,
)


class QuizCoreTests(unittest.TestCase):
    def setUp(self):
        self.questions = [{
            "question": f"Question {i}",
            "options": ["A", "B", "C", "D"],
            "answer": "B",
            "why": "B is correct.",
        } for i in range(10)]

    def test_parse_json_with_markdown_fence(self):
        raw = "```json\n" + json.dumps({"questions": self.questions}) + "\n```"
        self.assertEqual(len(parse_json_response(raw)["questions"]), 10)

    def test_reject_truncated_json(self):
        with self.assertRaises(ValueError):
            parse_json_response('{"questions": [')

    def test_validate_exact_quiz_count(self):
        raw = json.dumps({"questions": self.questions})
        self.assertEqual(len(safe_quiz_from_ai(raw, expected_count=10)), 10)

    def test_reject_wrong_count(self):
        raw = json.dumps({"questions": self.questions[:4]})
        with self.assertRaises(ValueError):
            safe_quiz_from_ai(raw, expected_count=10)

    def test_score_calculation(self):
        result = score_quiz(self.questions, ["B"] * 7 + ["A"] * 3)
        self.assertEqual(result, {"score": 7, "total": 10, "percentage": 70})

    def test_offline_bank_is_limited_to_supported_topic(self):
        self.assertEqual(len(offline_quiz_for("Python", "Functions")), 5)
        self.assertEqual(offline_quiz_for("Java", "Inheritance"), [])

    def test_offline_notes_are_labelled_and_topic_limited(self):
        notes = offline_explanation_for("Python", "Functions", "Hindi")
        self.assertIn("ऑफ़लाइन", notes)
        self.assertIn("def", notes)
        self.assertEqual(offline_explanation_for("Java", "Inheritance"), "")

    def test_gemini_primary(self):
        result = call_with_fallback(lambda: "gemini", lambda: "groq")
        self.assertEqual(result, ("gemini", "Gemini"))

    def test_groq_fallback_when_gemini_fails(self):
        def fail():
            raise RuntimeError("temporary failure")
        result = call_with_fallback(fail, lambda: "groq")
        self.assertEqual(result, ("groq", "Groq (backup)"))

    def test_groq_fallback_when_gemini_response_is_invalid(self):
        def validate_gemini():
            raise ValueError("invalid JSON from Gemini")
        result = call_with_fallback(validate_gemini, lambda: "valid groq response")
        self.assertEqual(result, ("valid groq response", "Groq (backup)"))

    def test_both_providers_unavailable(self):
        def fail():
            raise ValueError("bad key")
        with self.assertRaises(RuntimeError):
            call_with_fallback(fail, fail)

    def test_no_configured_provider(self):
        with self.assertRaises(RuntimeError):
            call_with_fallback(lambda: None, lambda: None, False, False)


if __name__ == "__main__":
    unittest.main()
