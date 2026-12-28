"""tests/test_hindi_g2p.py — hindi_g2p (akshar -> phoneme) ke tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import hindi_g2p as g  # noqa: E402


class TestHindiG2P(unittest.TestCase):
    def test_basic_word(self):
        self.assertEqual(g.word_to_phonemes("प्रेम"), "preːm")

    def test_consonant_vowel_word(self):
        self.assertEqual(g.word_to_phonemes("कमल"), "kəməl")

    def test_schwa_final_deleted(self):
        # कमल: aakhir ka schwa nahi aata
        self.assertFalse(g.word_to_phonemes("कमल").endswith("ə"))

    def test_nasal_word(self):
        self.assertIn("h", g.word_to_phonemes("हँसी"))
        self.assertIn("\u0303", g.word_to_phonemes("हँसी"))

    def test_nukta(self):
        self.assertTrue(g.word_to_phonemes("ज़िंदगी").startswith("dʒ"))

    def test_sentence_keeps_spaces(self):
        s = g.sentence_to_phonemes("यह बात")
        self.assertEqual(len(s.split()), 2)

    def test_non_devanagari_passthrough(self):
        self.assertIn("abc", g.word_to_phonemes("abc"))

    def test_empty(self):
        self.assertEqual(g.word_to_phonemes(""), "")


if __name__ == "__main__":
    unittest.main()
