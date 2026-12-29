"""audio.py — wav padho, mel banao, Griffin-Lim se wapas awaaz (pure numpy)."""
from __future__ import annotations

import wave

import numpy as np

SR = 24000
N_FFT = 1024
HOP = 256
N_MELS = 80
FMIN = 0.0
FMAX = 8000.0


def load_wav(path: str) -> tuple[int, np.ndarray]:
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    return sr, x


def stft(x: np.ndarray, n_fft: int = N_FFT, hop: int = HOP) -> np.ndarray:
    """|STFT| -> (n_fft//2+1, T)"""
    if len(x) < n_fft:
        x = np.pad(x, (0, n_fft - len(x)))
    win = np.hanning(n_fft).astype(np.float32)
    n_frames = 1 + (len(x) - n_fft) // hop
    idx = np.arange(n_fft)[None, :] + hop * np.arange(n_frames)[:, None]
    frames = x[idx] * win
    spec = np.fft.rfft(frames, n=n_fft, axis=1)
    return np.abs(spec).T.astype(np.float32)


def mel_filterbank(sr: int = SR, n_fft: int = N_FFT, n_mels: int = N_MELS,
                   fmin: float = FMIN, fmax: float = FMAX) -> np.ndarray:
    def hz2mel(f):
        return 2595.0 * np.log10(1.0 + f / 700.0)

    def mel2hz(m):
        return 700.0 * (10.0 ** (m / 2595.0) - 1.0)

    mels = np.linspace(hz2mel(fmin), hz2mel(fmax), n_mels + 2)
    hz = mel2hz(mels)
    bins = np.floor((n_fft + 1) * hz / sr).astype(int)
    fb = np.zeros((n_mels, n_fft // 2 + 1), dtype=np.float32)
    for i in range(n_mels):
        l, c, r = bins[i], bins[i + 1], bins[i + 2]
        if c > l:
            fb[i, l:c] = (np.arange(l, c) - l) / max(1, c - l)
        if r > c:
            fb[i, c:r] = (r - np.arange(c, r)) / max(1, r - c)
    return fb


def log_mel(x: np.ndarray, sr: int = SR) -> np.ndarray:
    mag = stft(x)
    fb = mel_filterbank(sr)
    mel = fb @ mag
    return np.log(np.maximum(mel, 1e-5)).astype(np.float32)


def griffin_lim(logmel: np.ndarray, sr: int = SR, iters: int = 16) -> np.ndarray:
    """log-mel -> waveform (approximate: mel -> linear via pinv, phir GL)."""
    fb = mel_filterbank(sr)
    mel = np.exp(logmel)
    lin = np.linalg.pinv(fb) @ mel  # (n_fft//2+1, T)
    mag = np.maximum(lin, 1e-5)
    n_fft, hop = N_FFT, HOP
    win = np.hanning(n_fft).astype(np.float32)
    n_frames = mag.shape[1]
    total = n_fft + hop * (n_frames - 1)
    y = np.zeros(total, dtype=np.float32)
    for _ in range(iters):
        # reconstruct by overlap-add (inverse FFT of zero-phase spectrum)
        for t in range(n_frames):
            frame = np.fft.irfft(mag[:, t], n=n_fft)
            y[t * hop:t * hop + n_fft] += frame * win
        # re-analyze
        S = stft(y, n_fft, hop)[:, :n_frames]
        ph = S / np.maximum(S, 1e-8)
        mag = np.maximum(mag * 0 + (lin), 1e-5) * ph  # magnitude = original, phase = new
        mag = np.maximum(np.abs(lin), 1e-5) * ph
    return np.clip(y, -1.0, 1.0)
