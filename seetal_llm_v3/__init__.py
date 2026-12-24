"""seetal_llm_v3 — SEETAL-LLM v3 (uncapped PyTorch transformer)."""
from .model import SeetalConfig, SeetalLLM, KVCache
from seetal_llm_2.tokenizer import BPE, encode_chunks  # shared tokenizer (duplicate nahi)
from .selfcheck import semantic_entropy, is_uncertain
from .bridge import grow_model, load_v2_into_v3, state_v2_to_v3, v2_config_to_v3

__all__ = ["BPE", "encode_chunks", "SeetalConfig", "SeetalLLM", "KVCache", "grow_model",
           "load_v2_into_v3", "state_v2_to_v3", "v2_config_to_v3"]
