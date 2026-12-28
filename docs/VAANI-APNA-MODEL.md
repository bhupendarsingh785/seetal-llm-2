# VAANI — apna model, kisi par depend nahi (28 Dec 2026)

Swag: "nahi hum kisi ke upar depend nahi rahana."

## Matlab
- **Kokoro-82M fine-tune = stepping stone**, final nahi. Wo doosre ke weights hain.
- Final goal: **apna TTS** — apna architecture, apne weights, apna training code.
- Wahi niyam jo LLM par: "kisi doosre AI ki API ka wrapper nahi" → ab awaaz par bhi.

## Rasta (stage)
1. **Data** — apni awaaz ka data: asli insan ki recordings (hamare paas 1148 teacher clips
   hain jo piper/tinyvoca/kokoro se bane — wo bhi doosre ke model hain). Isliye
   asli recording chahiye: mic se, apni awaaz, 10–30 min se shuru.
2. **Architecture** — apna TTS model likhna (jaise seetal_llm_v3 apna hai):
   text → phoneme (hamara hindi_g2p) → acoustic model → vocoder.
   Chhota model pehle (2–10M params), phir bada.
3. **Training** — apne data par, apne loop se (jaise LLM training).
4. **Eval** — WER, UTMOS, band deviation (vaani_eval.py).

## Aaj ka status
- VAANI (Kokoro fine-tune) queue me hai — seekhne ke liye theek (pipeline samajh aata hai).
- Par apna model: abhi architecture + data ka kaam baaki.
