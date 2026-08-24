import unittest
from unittest.mock import patch

from ollama_proofreader import OllamaProofreader
from web_app import app, cleanup_extracted_text


class ProofreaderTests(unittest.TestCase):
    def test_cleanup_keeps_paragraphs_and_fixes_line_hyphenation(self):
        text = "Pr\u016f-\nn\u00ed  text\r\n\r\n\r\nDal\u0161\u00ed odstavec"
        self.assertEqual(cleanup_extracted_text(text), "Pr\u016fn\u00ed text\n\nDal\u0161\u00ed odstavec")

    def test_chunking_preserves_all_input(self):
        proofreader = OllamaProofreader()
        text = "\n\n".join(["a" * 1000, "b" * 1000, "c" * 1000])
        self.assertEqual("\n\n".join(proofreader._chunk_text(text)), text)

    @patch("web_app.OllamaProofreader.proofread")
    def test_post_returns_copy_ready_corrected_text(self, proofread):
        proofread.return_value = type(
            "Result",
            (),
            {
                "verdict": "revised",
                "corrected_text": "Dobr\u00fd den, text je opraven.",
                "summary": "Nalezen p\u0159eklep.",
                "issues": ["Chyb\u011bj\u00edc\u00ed \u010d\u00e1rka."],
                "model": "qwen2.5:3b-instruct",
            },
        )()
        response = app.test_client().post(
            "/",
            data={
                "action": "proofread",
                "text": "Dobry den text je opraven.",
                "llm_model": "qwen2.5:3b-instruct",
            },
        )
        page = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("NAVR\u017dEN\u00c1 OPRAVA", page)
        self.assertIn("Dobr\u00fd den, text je opraven.", page)


if __name__ == "__main__":
    unittest.main()
