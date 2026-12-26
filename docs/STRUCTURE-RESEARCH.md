# Repo structure — research + comparison (27 Dec 2026)

Sources (web research, 27 Dec 2026):
- pranjulrathour.github.io/how-to-structure-an-llm-project-in-python
- decodingai.com/p/how-to-design-python-ai-projects (Paul Iusztin)
- dev.cloudnala.co.za/insights/structure-first-anatomy-of-an-agent-repository
- realfinity.substack.com/p/how-to-structure-your-ai-agent-project
- google.github.io/agents-cli/guide/project-structure

## Research kya kehta hai (common core)
- **src/ layout** — `src/<package>/` (import bug se bachata hai: local folder install se pehle)
- subpackages: providers/ · prompts/ · retrieval/ · core/ · api/ · eval/ · guardrails/
- `tests/` src ke saath · `evals/` (golden dataset + eval command) alag
- `scripts/` one-off jobs · `data/` (bada ho to gitignore) · `configs/` YAML
- `pyproject.toml` · `Makefile`/task file · `.env.example` (sirf names) · README.md
- prompts **files me** (version + changelog), code me string literal nahi
- typed settings object (env se), secrets sirf env me
- logs/ ya trace: correlation id, model/prompt version, tool names, outcomes
- tests = evidence; model/prompt change par eval chalao

## Hamara repo (27 Dec 2026) vs best practice
| Area | Best practice | Hamara | Status |
|---|---|---|---|
| package layout | src/<pkg>/ | seetal_llm_2/ · seetal_llm_v3/ packages + root modules (model_gateway, vision, ...) | PARTIAL — root modules flat (chhote, chalte hain) |
| tests | tests/ beside | tests/ (189 tests) | OK |
| eval | evals/ + golden/ | scripts/eval_*.py + reports/eval-*.json | PARTIAL — golden/ folder nahi |
| prompts | prompts/ files | prompts code ke andar | GAP — baad me |
| config | configs/ YAML | configs/ (2 files) | OK |
| scripts | scripts/ | scripts/ (28) | OK |
| data | data/ + gitignore | data/ (68M, gitignored) · data-collected/ (24M tracked) | OK |
| pyproject | pyproject.toml | **ab add** | OK |
| Makefile | Makefile | **ab add** (init/test/verify/status/check) | OK |
| .env.example | names only | **ab add** (4 provider keys + model names) | OK |
| README | setup + architecture | README (module map added) | OK |
| harness | AGENTS.md, init.sh, verify.sh, feature_list.json, progress.md | sab hain | OK |
| logs | logs/ ya trace | reports/ (night-log, browser-check, ...) | OK (reports/) |
| checkpoints | ek jagah | root par 12 checkpoints-* dirs (mostly gitignored) | PARTIAL — ek jagah karna baaki |
| secrets | kabhi repo me nahi | koi key repo me nahi (check: grep) | OK |

## Abhi kya theek kiya (is turn me)
- `pyproject.toml` (name, version, requires-python)
- `Makefile` (init, test, verify, status, check)
- `.env.example` (model_gateway ke 4 provider keys + 4 model names; values khali)
- ye doc

## Aage (gaps, honestly)
- prompts/ folder (prompts files me nikalna)
- golden/ eval dataset + `make eval`
- checkpoints-* dirs ko `checkpoints/` ke andar organise karna (bade moves — alag turn)
- src/ layout me move karna (bada refactor — tests ke bharose, alag turn)
