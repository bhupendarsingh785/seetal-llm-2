# Open-source text data (duniya bhar, 2 Jan 2027) — hamare liye kaun sa

## India (Hindi/Indic)
| Source | Size | Licence | Note |
|---|---|---|---|
| **ai4bharat/sangraha** | **251B tokens, 22 languages** (Hindi 34.5B: 12.6B verified, 12.3B unverified, 9.6B synthetic) | CC BY 4.0 | AI4Bharat (IIT Madras) — sabse bada clean Indic corpus |
| **IndicCorpV2** | 20B tokens, 22 lang (Hindi 1.86B tokens / 63M sentences) | CC-0 (card) | HF 275 GB; hi-1/2/3.txt 26.7GB each |
| **FineWeb2 Hindi** | 22.1M pages, ~11.2B words | ODC-By 1.0 | Common Crawl se cleaned |
| **Hindi Wikipedia** | 163,093 articles | CC BY-SA 3.0 | hamara fetch_wiki.py isi se |
| **IITB IndicMonoDoc** | 11.3B Hindi tokens | CC BY 4.0 | IIT Bombay |
| **havon-data-v1** (Johin) | Hindi 54.6M docs / 325 GB; Marathi 10.3M | mixed (sangraha CC-BY, fineweb ODC-By, wiki CC-BY-SA) | cleaned, licences per doc |
| **hindi-fineweb2-40b** (uvaidya) | 13.4M rows / 130 GB | — | fineweb2 subset |

## Duniya bhar (English/other)
- **FineWeb / FineWeb-Edu** (HuggingFace) — English web (15T tokens FineWeb)
- **Dolma** (AI2) — 3T tokens open corpus (English + code + math)
- **The Pile** (EleutherAI) — 825 GB
- **C4** (Google) — 750 GB cleaned web
- **RedPajama / SlimPajama** — 627B tokens
- **OpenWebText** — 40 GB
- **Books3 / Project Gutenberg / arXiv** — books + papers

## Hamare paas (2 Jan)
- train-bundle.txt: **21.5M chars ≈ 12M tokens** (Hindi) — **275M target ka 4%**
- Hindi Wikipedia live fetch: `data/open-raw/wiki_hi.txt` (4.1 MB / 3,286 lines aur badh raha)
- ALL-DATA-BUNDLE: 68,539 rows (video/songs/movies/AI-news/weather/computer-use/SSMA)

## Kaun sa pehle lena hai (hamare 12M → 275M target)
1. **Sangraha Hindi (verified 12.6B tokens, CC BY 4.0)** — HF `ai4bharat/sangraha` → data_dir verified/hin
   - par 12B tokens = TB-scale → **stream** karo (datasets streaming), 50M token subset lo
2. **FineWeb2 Hindi** (ODC-By) — 11.2B words; streaming se 50M tokens
3. **Hindi Wikipedia dump** — chhota (163k articles, ~500MB) → poora le lo
4. **IndicCorpV2 hi** — 1.86B tokens (CC-0) — ek shard

## Licence discipline
- CC BY 4.0 / ODC-By → credit ke saath theek
- CC BY-SA 3.0 (Wikipedia) → credit + share-alike
- CC BY-NC (IndicCorp v1) → **product me nahi**
- Har document ka source + licence + date record karo
