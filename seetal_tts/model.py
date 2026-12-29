"""model.py — SeetalTTS: apna TTS model (phoneme -> duration -> mel).

    ids (B, N) -> encoder -> duration (B, N) -> expand -> decoder -> mel (B, T, 80)
"""
from __future__ import annotations

import torch
import torch.nn as nn

from .phonemes import VOCAB
from .audio import N_MELS
from .bhav import N_BHAV


class SeetalTTS(nn.Module):
    def __init__(self, vocab_size: int = len(VOCAB), dim: int = 64, layers: int = 2,
                 heads: int = 4, n_mels: int = N_MELS, max_frames: int = 2048):
        super().__init__()
        self.dim = dim
        self.max_frames = max_frames
        self.emb = nn.Embedding(vocab_size, dim, padding_idx=0)
        self.bhav_emb = nn.Embedding(N_BHAV, dim)
        enc_layer = nn.TransformerEncoderLayer(dim, heads, dim * 2, batch_first=True,
                                               activation="gelu", norm_first=True)
        self.encoder = nn.TransformerEncoder(enc_layer, layers)
        self.dur_head = nn.Linear(dim, 1)
        self.pos = nn.Embedding(max_frames, dim)
        dec_layer = nn.TransformerEncoderLayer(dim, heads, dim * 2, batch_first=True,
                                               activation="gelu", norm_first=True)
        self.decoder = nn.TransformerEncoder(dec_layer, layers)
        self.mel_head = nn.Linear(dim, n_mels)

    def forward(self, ids: torch.Tensor, dur_target: torch.Tensor | None = None,
                bhav: torch.Tensor | None = None):
        """ids (B,N) + bhav (B,) -> (mel (B,T,80), dur_pred (B,N))"""
        B, N = ids.shape
        x = self.emb(ids)
        if bhav is not None:
            x = x + self.bhav_emb(bhav).unsqueeze(1)
        x = self.encoder(x)
        dur_pred = nn.functional.softplus(self.dur_head(x)).squeeze(-1)  # (B,N) frames
        if dur_target is None:
            dur = dur_pred.round().clamp(min=1).long()
        else:
            dur = dur_target.clamp(min=1).long()
        # expand phonemes -> frames
        total = int(dur.sum(1).max().item())
        total = max(1, min(total, self.max_frames))
        frames = torch.zeros(B, total, self.dim, device=ids.device)
        for b in range(B):
            pos = 0
            for i in range(N):
                d = int(dur[b, i].item())
                if d <= 0:
                    continue
                end = min(pos + d, total)
                if end <= pos:
                    break
                frames[b, pos:end] = x[b, i]
                pos = end
                if pos >= total:
                    break
        pos_ids = torch.arange(total, device=ids.device).clamp(max=self.max_frames - 1)
        h = self.decoder(frames + self.pos(pos_ids)[None])
        mel = self.mel_head(h)
        return mel, dur_pred


def count_parameters(m: nn.Module) -> int:
    return sum(p.numel() for p in m.parameters())
