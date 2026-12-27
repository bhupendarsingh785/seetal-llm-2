#!/usr/bin/env python3
"""skill_promotion.py — SkillCandidate + evaluate_promotion (hardened).

User ne diya code (doosre AI se) review kiya. 6 gaps mile:

  1. `risk_level` validate nahi hota — "high" (lowercase) ya typo "HIGH " HIGH gate se
     nikal jata hai aur low eval ke saath bhi READY_FOR_CANARY ho jata hai.
  2. NaN eval_pass_rate: `nan < 0.95` False hai -> HIGH risk bhi pass ho jata.
  3. NaN regression_delta: `nan < -0.02` False -> regression blocker kabhi nahi lagta.
  4. eval_pass_rate 0..1 range me nahi check (1.5 / -0.2 chal jata).
  5. LOW/MEDIUM risk ke liye koi minimum eval threshold nahi — 0.0 pass rate bhi READY.
  6. domain / name khaali ya galat ho to bhi READY; tests=[""] (khaali string) bhi pass.

Niyam: FAIL CLOSED — shak ho to QUARANTINE.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List

RISK_LEVELS = ("LOW", "MEDIUM", "HIGH")
DOMAINS = ("CORE", "BUILD", "DATA", "VOICE", "MEDIA", "OPS")
MIN_EVAL_ANY = 0.80          # koi bhi skill: itna eval pass chahiye
MIN_EVAL_HIGH = 0.95         # HIGH risk: itna
REGRESSION_LIMIT = -0.02     # isse zyada giravat = blocker


@dataclass
class SkillCandidate:
    name: str
    source: str          # e.g. "HF/repo", "eval-failure", "manual-spec"
    domain: str          # CORE | BUILD | DATA | VOICE | MEDIA | OPS
    risk_level: str      # LOW | MEDIUM | HIGH
    eval_pass_rate: float
    regression_delta: float  # negative = worse than baseline
    has_rollback: bool
    tests: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.risk_level, str):
            raise ValueError("risk_level str hona chahiye")
        self.risk_level = self.risk_level.strip().upper()
        if self.risk_level not in RISK_LEVELS:
            raise ValueError(f"risk_level galat: {self.risk_level!r} — {RISK_LEVELS}")
        if not isinstance(self.domain, str):
            raise ValueError("domain str hona chahiye")
        self.domain = self.domain.strip().upper()
        if self.domain not in DOMAINS:
            raise ValueError(f"domain galat: {self.domain!r} — {DOMAINS}")
        for nm, v in (("eval_pass_rate", self.eval_pass_rate),
                      ("regression_delta", self.regression_delta)):
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise ValueError(f"{nm} number hona chahiye")
            if not math.isfinite(v):
                raise ValueError(f"{nm} finite hona chahiye (NaN/inf nahi)")
        if not 0.0 <= float(self.eval_pass_rate) <= 1.0:
            raise ValueError(f"eval_pass_rate 0..1 me hona chahiye, mila {self.eval_pass_rate}")
        self.tests = list(self.tests or [])


def evaluate_promotion(candidate: SkillCandidate) -> Dict[str, Any]:
    """Skill ko QUARANTINE ya READY_FOR_CANARY. Shak -> QUARANTINE (fail closed)."""
    blockers: List[str] = []

    if not str(candidate.name).strip():
        blockers.append("missing_name")
    if not candidate.has_rollback:
        blockers.append("missing_rollback_plan")
    if not [t for t in candidate.tests if str(t).strip()]:
        blockers.append("no_verification_tests")

    rate = float(candidate.eval_pass_rate)
    delta = float(candidate.regression_delta)
    if not math.isfinite(rate) or rate < MIN_EVAL_ANY:
        blockers.append("eval_pass_rate_below_minimum")
    if not math.isfinite(delta) or delta < REGRESSION_LIMIT:
        blockers.append("regression_exceeds_threshold")
    if candidate.risk_level == "HIGH" and rate < MIN_EVAL_HIGH:
        blockers.append("high_risk_requires_human_and_high_eval")

    if blockers:
        return {"status": "QUARANTINE", "skill": candidate.name, "blockers": blockers}

    return {
        "status": "READY_FOR_CANARY",
        "skill": candidate.name,
        "domain": candidate.domain,
        "requires_human_signoff": candidate.risk_level == "HIGH",
    }


if __name__ == "__main__":
    c = SkillCandidate(name="mcp-calling", source="manual-spec", domain="OPS",
                       risk_level="HIGH", eval_pass_rate=0.97, regression_delta=0.0,
                       has_rollback=True, tests=["test_mcp"])
    print(evaluate_promotion(c))
