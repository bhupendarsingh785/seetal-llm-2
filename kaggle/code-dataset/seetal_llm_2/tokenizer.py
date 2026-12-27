"""tokenizer.py — ByteLevel BPE (HuggingFace `tokenizers`)."""
from __future__ import annotations

from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers


class BPE:
    """ByteLevel BPE — Devanagari bhi bytes se handle hota hai."""

    def __init__(self, tok):
        self.tok = tok

    @classmethod
    def train(cls, text: str, vocab_size: int = 2000):
        tok = Tokenizer(models.BPE(unk_token=None))
        tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
        tok.decoder = decoders.ByteLevel()
        trainer = trainers.BpeTrainer(
            vocab_size=vocab_size,
            special_tokens=[],
            initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        )
        tok.train_from_iterator([text], trainer)
        return cls(tok)

    def encode(self, text: str):
        return self.tok.encode(text).ids

    def decode(self, ids):
        return self.tok.decode(ids)

    @property
    def vocab_size(self):
        return self.tok.get_vocab_size()

    def save(self, path):
        self.tok.save(path)

    @classmethod
    def load(cls, path):
        return cls(Tokenizer.from_file(path))


def encode_chunks(tok, text: str, chunk: int = 200_000):
    """Chunk me encode — poora 10M char ek saath OOM kar deta hai (exit 137).

    24 Dec 2026: 9.95M char corpus par BPE.encode(text) -> OOM kill.
    200k chunk -> 4.15M tokens, 5.1s, memory theek.
    """
    out = []
    for i in range(0, len(text), chunk):
        out.extend(tok.encode(text[i:i + chunk]))
    return out


__all__ = ["BPE", "encode_chunks"]
