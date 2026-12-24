# Security Research

**Scope:** defensive security, audit, leak prevention.

**Hamare paas:**
- `scripts/leak_check.py` — SAFE (0 CRITICAL, 0 HIGH)
- `scripts/audit_repo.py` — 0 security findings
- `scripts/truth_check.py` — 12/12 SACH
- sympy injection bug fix (sp.sympify → sympy_parser.parse_expr)
- data rule: corpus/checkpoints gitignored

**Rule:** koi secret chat/log/commit me nahi. Key sirf keys.env me.
