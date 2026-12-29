"""seetal_tts — SEETAL ka apna TTS (kisi doosre ke weights par nahi).

text -> hamara hindi_g2p -> phoneme ids -> model -> mel -> Griffin-Lim -> wav

Modules:
  phonemes.py  phoneme vocab + text -> ids
  audio.py     wav load, STFT, mel filterbank, log-mel, Griffin-Lim vocoder
  model.py     SeetalTTS: phoneme encoder -> duration -> mel decoder
  train.py     training loop (torch, CPU/GPU)
"""
