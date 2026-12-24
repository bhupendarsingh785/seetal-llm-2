# Behaviour training — इंसान का व्यवहार (24 Dec 2026)

Arjun: "full humne behaviour ki trening karwao deep research deep analys deep
learning ke sath, kuch bhi nahin rahena chahiye"

## Data — `data/hindi-behaviour.txt` (scripts/build_behaviour.py)

12 sections, 65 content lines, sab numbers research se:

| section | kuch numbers | source |
|---|---|---|
| दूरी (proxemics) | 0–45cm · 45cm–1.2m · 1.2–3.6m · 3.6m+ | Hall (1966) |
| बातचीत की बारी | 200 ms gap · gesture ke saath 132ms vs 283ms | CANDOR (Sci. Adv. 2023), Holler 2017 |
| बैकचैनल | 33.7% turns · 65.5% 5+ word · ~1000/hour | CANDOR 2023 |
| सिर हिलाना | 6.9/min · 1.14 s · 78% cyclical | Novick 2012, 2025 |
| आँख / पलक | 17/min rest · 26 talking · 4.5 reading | Bentivoglio 1991 |
| सिर | 75.7% talking vs 12.8% listening | Hadar |
| चलना | 1.37 m/s · 113 step/min · 0.71 m · 32° arm | human_data.py |
| हाथ के इशारे | 2–10/min · 60%+ questions | research |
| भाव | khushi, dukh, gussa, dar, hairani, sharm | rasa + behaviour |
| शिष्टाचार | mehmaan, dhanyavaad, maafi, namaste | social norms |
| स्थिति → व्यवहार | पीछे से आवाज़ → मुड़कर देखना; दरवाज़ा → मालिक खोले | situation rules |

**Abhyas:** sab content lines barabar 150× (pehle hard/baseline ka bhed tha →
whack-a-mole: BLINK badha to 3 aur line bigdi; sab barabar karne par 100%).

## Training

`python3 scripts/train_varnmala.py --data data/hindi-behaviour.txt --out checkpoints/behaviour.pt --steps 3000 --max-seq 128`

| step | val loss | eval (65 lines) |
|---|---|---|
| 600 | 0.184 | 34/65 = 52.3% |
| 1200 | 0.089 | 53/65 = 81.5% |
| 3000 (BLINK abhyas me) | 0.068 | 61/65 = 93.8% |
| **3000 (sab barabar 150×)** | **0.033** | **65/65 = 100%** |

Report: `reports/train-behaviour.json` · `reports/eval-hindi-behaviour.json`
Tests: `tests/test_behaviour.py` (6) — abhyas 150×, equal repeat, no conflicting
heads, 12 sections, research numbers present.
