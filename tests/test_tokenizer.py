"""test_tokenizer.py — BPE roundtrip (Hindi + Hinglish)."""
import unittest

from seetal_llm_2.tokenizer import BPE


class TestTokenizer(unittest.TestCase):
    def test_roundtrip_hindi(self):
        t = BPE.train("नमस्ते दुनिया। यह हिंदी है। " * 30, vocab_size=300)
        s = "नमस्ते दुनिया"
        ids = t.encode(s)
        self.assertTrue(len(ids) > 0)
        self.assertEqual(t.decode(ids), s)

    def test_roundtrip_hinglish(self):
        t = BPE.train("hello duniya kaise ho aap sab theek ho " * 30, vocab_size=300)
        s = "hello duniya kaise ho"
        self.assertEqual(t.decode(t.encode(s)), s)

    def test_vocab_size(self):
        # ByteLevel BPE ka base alphabet hi 256 bytes hai — vocab 256 se
        # kam ho hi nahi sakta. Request 200 -> asli 256 (naapa).
        t = BPE.train("abc def ghi " * 50, vocab_size=200)
        self.assertGreaterEqual(t.vocab_size, 256)
        t2 = BPE.train("abc def ghi " * 50, vocab_size=400)
        self.assertLessEqual(t2.vocab_size, 400)


if __name__ == "__main__":
    unittest.main()
