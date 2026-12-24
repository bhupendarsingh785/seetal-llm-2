"""SEETAL-LLM-2 — PyTorch-native multilingual (Hindi/Hinglish) language model.

v1 (seetal-llm) = NumPy reference transformer.
v2 (yeh)       = PyTorch: RoPE + GQA + SwiGLU + KV cache + torch.compile.
"""
__version__ = "0.1.0"

from seetal_llm_2.model import SEETAL2, ModelConfig   # noqa: F401

__all__ = ["SEETAL2", "ModelConfig", "__version__"]
