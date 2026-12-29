"""tests/test_seetal_tts.py — apna TTS (seetal_tts): phonemes, audio, model, train smoke."""
import os
import sys
import unittest

import numpy as np
import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_tts import audio as A  # noqa: E402
from seetal_tts import phonemes as P  # noqa: E402
from seetal_tts.model import SeetalTTS, count_parameters  # noqa: E402


class TestPhonemes(unittest.TestCase):
    def test_vocab_has_pad(self):
        self.assertEqual(P.VOCAB[0], P.PAD)

    def test_text_to_ids_nonempty(self):
        ids = P.text_to_ids("नमस्ते")
        self.assertGreater(len(ids), 0)
        self.assertTrue(all(isinstance(i, int) for i in ids))

    def test_ids_roundtrip(self):
        ids = P.text_to_ids("प्रेम")
        self.assertIn("p", P.ids_to_text(ids))


class TestAudio(unittest.TestCase):
    def test_stft_shape(self):
        x = np.zeros(24000, dtype=np.float32)
        m = A.stft(x)
        self.assertEqual(m.shape[0], A.N_FFT // 2 + 1)

    def test_mel_filterbank_shape(self):
        fb = A.mel_filterbank()
        self.assertEqual(fb.shape, (A.N_MELS, A.N_FFT // 2 + 1))

    def test_log_mel_shape(self):
        t = np.arange(24000) / 24000.0
        x = (0.3 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
        m = A.log_mel(x)
        self.assertEqual(m.shape[0], A.N_MELS)

    def test_griffin_lim_returns_wave(self):
        t = np.arange(12000) / 24000.0
        x = (0.3 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)
        m = A.log_mel(x)
        w = A.griffin_lim(m, iters=2)
        self.assertGreater(len(w), 0)
        self.assertLessEqual(float(np.max(np.abs(w))), 1.0)


class TestModel(unittest.TestCase):
    def test_forward_shapes(self):
        model = SeetalTTS()
        ids = torch.tensor([[1, 5, 7, 9, 0], [2, 4, 6, 0, 0]])
        dur = torch.ones_like(ids)
        mel, dur_pred = model(ids, dur_target=dur)
        self.assertEqual(mel.shape[0], 2)
        self.assertEqual(mel.shape[2], A.N_MELS)
        self.assertEqual(dur_pred.shape, ids.shape)

    def test_params_positive(self):
        self.assertGreater(count_parameters(SeetalTTS()), 10000)

    def test_infer_without_dur(self):
        model = SeetalTTS()
        ids = torch.tensor([[3, 4, 5, 6]])
        mel, dur = model(ids)
        self.assertGreater(mel.shape[1], 0)


if __name__ == "__main__":
    unittest.main()


class TestBhavAndVisemes(unittest.TestCase):
    def test_bhav_ids(self):
        from seetal_tts import bhav as B
        self.assertEqual(B.bhav_id("krodh"), B.BHAV2ID["krodh"])
        self.assertEqual(B.bhav_id("unknown_xyz"), 0)

    def test_prosody_has_all_bhavs(self):
        from seetal_tts import bhav as B
        for b in B.BHAVS:
            self.assertIn(b, B.PROSODY)

    def test_expression_has_all_bhavs(self):
        from seetal_tts import bhav as B
        for b in B.BHAVS:
            self.assertIn(b, B.EXPRESSION)

    def test_visemes(self):
        from seetal_tts import visemes as V
        v = V.text_to_visemes("nəməst̪eː")
        self.assertGreater(len(v), 0)
        self.assertTrue(all(x in V.VISEMES for x in v))

    def test_model_bhav_conditioning(self):
        model = SeetalTTS()
        ids = torch.tensor([[1, 5, 7, 9, 0]])
        mel, dur = model(ids, dur_target=torch.ones_like(ids), bhav=torch.tensor([4]))
        self.assertEqual(mel.shape[2], A.N_MELS)


class TestShabdawali(unittest.TestCase):
    def test_lexicon_loads(self):
        from seetal_tts import shabdawali as S
        lex = S.load()
        self.assertGreater(len(lex), 500)

    def test_word_lookup(self):
        from seetal_tts import shabdawali as S
        self.assertIsNotNone(S.lookup("प्रेम"))

    def test_word_level_phonemes(self):
        from seetal_tts import phonemes as P
        from seetal_tts import shabdawali as S
        ph = P.text_to_phonemes("प्रेम")
        self.assertEqual(ph, S.lookup("प्रेम"))

    def test_fallback_unknown_word(self):
        from seetal_tts import phonemes as P
        self.assertGreater(len(P.text_to_ids("ज़ज़्ज़क")), 0)


class TestUchcharan(unittest.TestCase):
    def test_describe_word(self):
        from seetal_tts import uchcharan as U
        aks = U.describe("कमल")
        self.assertEqual(len(aks), 3)
        self.assertTrue(all(a["swar"] for a in aks))

    def test_matra_swar(self):
        from seetal_tts import uchcharan as U
        aks = U.describe("काम")
        self.assertEqual(aks[0]["matra"], "ा")
        self.assertEqual(aks[0]["swar"], "आ")

    def test_halant_no_swar(self):
        from seetal_tts import uchcharan as U
        aks = U.describe("क्या")
        self.assertTrue(any(a["swar"] is None for a in aks))

    def test_rules_and_ipa(self):
        from seetal_tts import uchcharan as U
        self.assertGreaterEqual(len(U.rules()), 10)
        self.assertGreater(len(U.ipa("प्रेम")), 2)


class TestSftData(unittest.TestCase):
    def test_sft_jsonl_valid(self):
        import json as _j
        p = os.path.join(ROOT, "data", "hindi-sft.jsonl")
        rows = [_j.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        self.assertGreater(len(rows), 300)
        self.assertTrue(all(r.get("prompt") and r.get("response") for r in rows))


class TestTrainingGuards(unittest.TestCase):
    def test_sft_in_kaggle_dataset(self):
        import os as _os
        self.assertTrue(_os.path.exists(_os.path.join(ROOT, "kaggle", "data-dataset", "hindi-sft.jsonl")))

    def test_train_script_has_sft_hard_fail(self):
        s = open(os.path.join(ROOT, "kaggle", "seetal_train_gpu.py"), encoding="utf-8").read()
        self.assertIn("SFT chhoda nahi jayega", s)
        self.assertIn("bundle bahut chhota", s)


class TestTrainingReliability(unittest.TestCase):
    def test_nan_guard_present(self):
        s = open(os.path.join(ROOT, "seetal_llm_v3", "train.py"), encoding="utf-8").read()
        self.assertIn("[nan-guard]", s)
        self.assertIn("math.isfinite", s)
        self.assertIn("nan_streak", s)

    def test_bundle_not_empty(self):
        p = os.path.join(ROOT, "kaggle", "data-dataset", "train-bundle.txt")
        self.assertGreater(os.path.getsize(p), 5_000_000)
