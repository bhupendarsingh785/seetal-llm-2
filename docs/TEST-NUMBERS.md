# Test numbers — chhote se bade tak (29 Dec 2026)

Command: `python3 scripts/test_numbers.py` (har check ka ek TARGET number, PASS/FAIL)

```
level   check                            value  target           ok
data    bundle lines                    156265  >= 100,000       PASS
data    bundle duplicates                    0  == 0             PASS
data    jsonl invalid lines                  0  == 0             PASS
data    shabdawali words                  1035  >= 1000          PASS
data    sft pairs                          401  >= 300           PASS
data    vaani clips                        640  >= 1000          FAIL
voice   voices                              72  >= 40            PASS
voice   age bands                         8-75  8-75             PASS
voice   female voices                       30  >= 15            PASS
test    pytest                             319  >= 300 passed    PASS
llm     params                         4644480  >= 10M (upgrade) FAIL
llm     val_ce                          2.5345  <= 2.0           FAIL
llm     val_ppl                          12.61  <= 8             FAIL
llm     steps                            20000  >= 20000         PASS
llm     block (context)                    128  >= 256           FAIL
tts     vaani issues                      None  == 0             FAIL
tts     seetal_tts params               273681  >= 2M (upgrade)  FAIL

10/17 pass | fail: ['vaani clips', 'params', 'val_ce', 'val_ppl', 'block (context)', 'vaani issues', 'seetal_tts params']

```

## Kya-kya test karna hai (level ke hisaab se)

**1. Data (chhota)**
- bundle lines >= 100,000 · duplicates == 0 · jsonl invalid == 0
- shabdawali words >= 1000 · SFT pairs >= 300 · vaani clips >= 1000

**2. Voice**
- voices >= 40 · age bands 8–75 · female voices >= 15

**3. Tests**
- pytest >= 300 passed

**4. Text model (bada)**
- params >= 10M (upgrade: big 13.8M) · block (context) >= 256
- val_ce <= 2.0 · val_ppl <= 8 · steps >= 20,000

**5. VAANI / TTS**
- vaani audit issues == 0 · seetal_tts params >= 2M (upgrade)
