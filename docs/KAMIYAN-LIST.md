# KAMIYAN LIST — Seetal system (29 Dec 2026, live)

| # | Kami | Status | Ilaaj |
|---|---|---|---|
| T1 | text model params 4.64M (chhota) | open | big 13.75M queue me; large 35M / xl 102M / xxl 285M tiers |
| T2 | context 128 tokens | open | big run block 256 |
| T3 | vocab 2000, fertility 3.68 tok/word | open | Sarvam-2B fertility 1.4-2.1 — naya tokenizer chahiye |
| T4 | val_ce 2.5345 / val_ppl 12.61 (high) | open | target val_ce <= 2.0, ppl <= 8 |
| T5 | generation bakwaas, sawal ka jawab nahi | open | SFT stage (401 pairs, 1500 steps) queue me |
| T6 | SFT probe 0/12 sahi | open | SFT ke baad dobara naapna |
| T7 | RLHF/DPO/GRPO nahi | open | preference data + RL stage baaki |
| T8 | multimodal nahi (text only) | open | vision.py/multimodal.py hai, training nahi |
| T9 | tools/function calling nahi sikha | open | agent.py hai, model ko sikhana baaki |
| T10 | eval harness nahi (perplexity ke alawa) | open | eval_golden.py hai, model eval baaki |
| A1 | seetal_tts params 273,681 (chhota) | open | target >= 2M |
| A2 | seetal_tts training sirf smoke (3 steps) | open | GPU 2-8k steps baaki |
| A3 | vocoder Griffin-Lim (neural nahi) | open | neural vocoder baaki |
| A4 | mel loss L1 only (GAN nahi) | open | adversarial loss baaki |
| A5 | data synthetic (640 teacher clips) | open | asli insan ki recording chahiye |
| A6 | WER/UTMOS eval nahi | open | vaani_eval.py hai, UTMOS/WER libs nahi |
| V1 | VAANI kernel RUNNING (complete nahi) | open | auto-dispatch + audit laga hai |
| V2 | VAANI dataset 640 clips (target 1000+) | open | min-dur 1.5 -> 1,120 clips push me |
| D1 | bundle 156,343 lines (kam) | open | target 1M+ lines |
| D2 | shabdawali 1,035 shabd (kam) | open | target 50k+ shabd |
| D3 | bhav/uchcharan files 10-30 entries | open | aur entries chahiye |
| S1 | system modules 17/17 import OK | ok | - |
| S2 | tests 319 passed | ok | - |
| S3 | ledger 84 rows 0 issues | ok | - |
