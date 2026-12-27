# ChatGPT andar se kaise kaam karta hai — RAG (video note, 27 Dec 2026)

Video transcript se steps:

1. **Chunking** — document ko tukdon me todta hai
2. **Embedding** — har chunk ek embedding model me jata hai → **1536 numbers ki list**
   (ye words nahi, meaning store karte hain — "notice period" aur "kitne din kaam karna hai"
   ke numbers paas aate hain)
3. **Vector DB** — har chunk apne numbers + page number ke saath save (upload ke time par)
4. **Query** — tumhara sawal bhi numbers me convert hota hai
5. **Search** — vector DB check karta hai kaun sa chunk **sabse close** hai (cosine similarity);
   ek shortcut index (ANN) se **top-5** nikalta hai
6. **Prompt** — top-5 chunks + tumhara question prompt ban kar LLM ko jate hain → jawab

**Video ka sawal:** agar search galat chunk le aaye, to LLM **full confidence** se galat jawab
dega — isko fix kaise karoge?

## Fix (jawab)
| # | Tarika | Kya karta hai |
|---|---|---|
| 1 | **Rerank** (cross-encoder) | top-20 laao, phir reranker se top-3 chuno — precision badhti hai |
| 2 | **Hybrid search** (BM25 + vector) | exact keyword (jaise "notice period") + meaning dono — RRF se milaao |
| 3 | **Better chunking** | heading/section ke hisaab se todna, overlap (10–20%) rakhna |
| 4 | **Metadata filter** | page number / date / section se pehle filter, phir search |
| 5 | **Threshold + "pata nahi"** | similarity kam ho to jawab na do — "document me nahi mila" bolo |
| 6 | **Citations** | jawab ke saath chunk/page ka number do — user khud check kar le |
| 7 | **Query rewrite / multi-query** | sawal ko 2–3 tarah se poochho, sab me se best chuno |
| 8 | **Eval** | gold Q→chunk pairs ka set; recall@k naapo — change se pehle/baad |

**Ek line:** retrieval galat ho to model ki confidence se koi matlab nahi — pehle retrieval ko
rerank + hybrid + threshold se theek karo, aur jawab me citation do.
