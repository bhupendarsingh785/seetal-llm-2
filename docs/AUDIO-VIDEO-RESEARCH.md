# Audio-Video — deep research: multiple ways + data (27 Dec 2026)

## 1. Video banane ke raaste (multiple ways)
| Raasta | Kaise | Open-weight models (Dec 2026) |
|---|---|---|
| Text→Video (T2V) | prompt se video | Wan 2.2 (27B, Apache 2.0), LTX-2 (19B, Apache), SANA-Video 2.5 (16.9B, Apache), Kandinsky 6.0 (MIT), Mochi 1 (10B, Apache), CogVideoX-2B (Apache), Open-Sora 2.0 (11B), HunyuanVideo (13B, community) |
| Image→Video (I2V) | ek photo se motion | Wan 2.2 I2V, LTX-Video, SANA-Video, LongCat-Video (720p@30fps, MIT), Ovi (11B, Apache) |
| Video→Video / editing | bani video badlo | Wan 2.1 VACE (1.3B/14B), MAGI-1 (24B/4.5B) |
| Video continuation | aage badhao | LongCat-Video, MAGI-1 (autoregressive chunks) |
| Speech→Video / avatar | audio se bolta chehra | Wan 2.2 speech-to-video, LongCat Avatar 1.6 |
| Video + audio ek saath | sync sound | SANA-Video 2.5 (32 kHz audio), Ovi, MOVA (32B), Kandinsky 6.0 |
| 2D cartoon (hamara) | rig/keyframes (browser) | cartoon-studio (hamara), 540p/720p/1080p |
| 3D cartoon | Blender | toonistaan (hamara, GitHub Actions render) |

**Pattern:** T2V (spatial+temporal), I2V (identity preserve), V2V (structure preserve + edit) — har ek ka apna conditioning.

## 2. Audio banane ke raaste
| Raasta | Models |
|---|---|
| Hindi TTS (hamara) | **VAANI** (Kokoro-82M fine-tune, chal raha) · IndicF5 (MIT, 11 lang, voice cloning) · Maya 2 Native (Apache, 11 Indic, 24 kHz, 80 ms frames) · Svara TTS v1 (Apache, 18 Indic, 12 emotion tags) · Libra-TTS (0.3B, Apache, Hindi) |
| Multi-speaker dialogue | MOSS-TTSD (8B) |
| Realtime voice agent | MOSS-TTS-Realtime (1.7B, TTFB 180 ms) |
| Sound effects (SFX) | MOSS-SoundEffect v2 (1.3B DiT, category + duration control) |
| Music | ACE-Step 1.5, YuE |
| Voice conversion / cloning | Amphion VC, IndicF5 zero-shot |
| Lip-sync | LatentSync 1.6 |

## 3. Data (kahan se, kaun sa)
| Corpus | Audio | Transcribed | Speakers | Coverage |
|---|---|---|---|---|
| Vaani (IISc/ARTPARK) | 31,255 h | ~2,043 h | ~156,000 | 165 districts, 106 languages |
| IndicVoices (AI4Bharat) | 23,700 h | 1,639 h | 51,000 | 22 languages |
| IndicVoices-R | 1,704 h | all | 10,496 | 22 languages, studio |

**Rule (research se):** ek hi TTS se synthetic data mat banao — har model ka apna fingerprint hota hai; 3-4 model mix karo (hamne piper + tinyvoca + kokoro + prakriti kiya ✓).

## 4. Multiple tarike — decision map (kis kaam ke liye kaunsa)
- Text se nayi scene → T2V (Wan 2.2 / LTX-2)
- Photo se halka motion → I2V ya 2.5D parallax (hamara animate.py)
- Cartoon story → 2D rig (cartoon-studio) ya 3D (toonistaan)
- Bani video kaatna/grade/subs → video_edit.py (27 commands)
- Awaaz → VAANI (Hindi) · SFX → MOSS-SoundEffect · music → ACE-Step · lip-sync → LatentSync

## 5. Data collection plan (aaj se)
1. **Video**: 10 clip per category (nature, city, indoor, action, face) — description + duration + motion type
2. **Audio**: SFX categories (rain, wind, footsteps, crowd) + music mood (8 bhav)
3. **Text→video prompts**: 50 prompt + reference output
4. **Eval set**: frozen-frame, duplicate-shot, audio-video sync, background continuity
5. Har item: source, date, licence, checksum (SOURCE-LEVEL rule)
