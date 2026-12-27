#!/usr/bin/env python3
"""order_contract.py — OrderContract + route_with_vigilance (hardened).

User ka diya code tha; ismein 6 gaps mile the:
  1. NaN confidence: `nan < min_conf` False hai -> gate se nikal jata tha -> EXECUTE.
  2. risk_level free string: "high" (lowercase) ya typo "HIHG" -> HIGH gate bypass.
  3. confidence [0, 1] ke bahar (1.5 / -0.2) check nahi hota tha.
  4. min_conf [0, 1] ke bahar check nahi hota tha.
  5. targets khaali -> EXECUTE bina kuchh kiye.
  6. intent / domain khaali -> EXECUTE.
Plus: `Optional` import bekaar tha; CLARIFY/CONFIRM me reason consistent nahi tha.

Niyam: FAIL CLOSED — shak ho to CLARIFY (kabhi chup-chaap execute nahi).

    from order_contract import OrderContract, route_with_vigilance
    c = OrderContract(intent="train", domain="kaggle", targets=["seetal-gpu-v2"],
                      confidence=0.9, risk_level="HIGH", missing_info=[], raw_order="...")
    route_with_vigilance(c)   # -> {"action": "CONFIRM_REQUIRED", ...}
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List

RISK_LEVELS = ("LOW", "MEDIUM", "HIGH")


@dataclass
class OrderContract:
    intent: str
    domain: str
    targets: List[str]
    confidence: float
    risk_level: str  # "LOW" | "MEDIUM" | "HIGH"
    missing_info: List[str]
    raw_order: str

    def __post_init__(self) -> None:
        # risk_level: normalise + validate (typo se HIGH gate bypass na ho)
        if not isinstance(self.risk_level, str):
            raise ValueError("risk_level str hona chahiye")
        self.risk_level = self.risk_level.strip().upper()
        if self.risk_level not in RISK_LEVELS:
            raise ValueError(f"risk_level galat: {self.risk_level!r} — {RISK_LEVELS} me se ek")
        # confidence: number, finite, 0..1
        if isinstance(self.confidence, bool) or not isinstance(self.confidence, (int, float)):
            raise ValueError("confidence number hona chahiye")
        if not math.isfinite(self.confidence):
            raise ValueError("confidence finite hona chahiye (NaN/inf nahi)")
        if not 0.0 <= float(self.confidence) <= 1.0:
            raise ValueError(f"confidence 0..1 me hona chahiye, mila {self.confidence}")
        if self.targets is None:
            self.targets = []
        if self.missing_info is None:
            self.missing_info = []


def route_with_vigilance(contract: OrderContract, min_conf: float = 0.78) -> Dict[str, Any]:
    """Contract ko ek action me route karo. FAIL CLOSED: shak -> CLARIFY."""
    if isinstance(min_conf, bool) or not isinstance(min_conf, (int, float)) or not math.isfinite(min_conf):
        raise ValueError("min_conf finite number hona chahiye")
    if not 0.0 <= float(min_conf) <= 1.0:
        raise ValueError(f"min_conf 0..1 me hona chahiye, mila {min_conf}")

    # 0. khaali intent / domain -> CLARIFY
    if not str(contract.intent).strip() or not str(contract.domain).strip():
        return {"action": "CLARIFY", "reason": "intent ya domain khaali hai.",
                "questions": ["Kaunsa kaam (intent) aur kaun sa domain? Ek line me batao."]}

    # 1. Ambiguity / low-confidence gate (NaN bhi yahin pakda jata hai)
    if contract.missing_info:
        return {"action": "CLARIFY",
                "reason": "Missing required details before execution.",
                "questions": list(contract.missing_info)}
    conf = float(contract.confidence)
    if math.isnan(conf) or conf < min_conf:
        return {"action": "CLARIFY",
                "reason": f"Low routing confidence ({conf:.2f} < {min_conf}).",
                "questions": [f"Kya aap '{contract.intent}' ({contract.domain}) hi chalana chahte hain?"]}

    # 2. targets khaali -> CLARIFY (kuch execute karne ko hi nahi hai)
    if not contract.targets:
        return {"action": "CLARIFY",
                "reason": "Targets khaali hain — kis cheez par kaam karna hai?",
                "questions": ["Kis target par kaam karna hai (file / kernel / dataset)?"]}

    # 3. High-risk pre-execution guard (no silent execution)
    if contract.risk_level == "HIGH":
        return {"action": "CONFIRM_REQUIRED",
                "domain": contract.domain, "intent": contract.intent,
                "targets": list(contract.targets),
                "pre_checks": ["rollback_ready", "evidence_hash", "gpu_or_env_ok"]}

    # 4. Uncapped execution lane (LOW / MEDIUM)
    return {"action": "EXECUTE",
            "domain": contract.domain, "intent": contract.intent,
            "targets": list(contract.targets), "verify_after": True,
            "risk_level": contract.risk_level}


if __name__ == "__main__":
    c = OrderContract(intent="train", domain="kaggle", targets=["seetal-gpu-v2"],
                      confidence=0.9, risk_level="HIGH", missing_info=[], raw_order="train karo")
    print(route_with_vigilance(c))
