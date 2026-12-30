"""world_model.py — latent next-state predictor (JEPA-style), numpy only.

Gyan (video se): world model = "state + action -> next state".
JEPA: pixel nahi, embedding me predict (capacity bachta hai).
Yahan: frame -> chhota embedding (16x16 gray) -> linear predictor (ridge) -> next embedding.

    m = LatentWorldModel(); m.fit(frames); m.predict_error(frames)
"""
from __future__ import annotations

import numpy as np

EMB = 16  # 16x16 gray = 256-d embedding


def encode(frame: np.ndarray) -> np.ndarray:
    """Frame (H,W,3 or H,W) -> 256-d embedding (0..1)."""
    f = np.asarray(frame, np.float32)
    if f.ndim == 3:
        f = f.mean(-1)
    if f.max() > 1.5:
        f = f / 255.0
    H, W = f.shape
    ys = np.linspace(0, H - 1, EMB).astype(int)
    xs = np.linspace(0, W - 1, EMB).astype(int)
    e = f[np.ix_(ys, xs)].reshape(-1)
    return e.astype(np.float32)


def encode_frames(frames) -> np.ndarray:
    return np.stack([encode(f) for f in frames])


class LatentWorldModel:
    """e_{t+1} ≈ e_t @ W + b  (ridge). Action ho to a @ Wa bhi."""

    def __init__(self, ridge: float = 1e-2):
        self.ridge = ridge
        self.W = None
        self.b = None

    def fit(self, frames, actions=None) -> "LatentWorldModel":
        E = encode_frames(frames) if not isinstance(frames, np.ndarray) or frames.ndim == 4 else frames
        X, Y = E[:-1], E[1:]
        if actions is not None:
            A = np.asarray(actions, np.float32).reshape(len(X), -1)
            X = np.concatenate([X, A], axis=1)
        Xa = np.concatenate([X, np.ones((len(X), 1), np.float32)], axis=1)
        n = Xa.shape[1]
        A_ = Xa.T @ Xa + self.ridge * np.eye(n, dtype=np.float32)
        self.W = np.linalg.solve(A_, Xa.T @ Y).astype(np.float32)
        self.b = None
        return self

    def predict(self, e: np.ndarray, action=None) -> np.ndarray:
        x = np.asarray(e, np.float32).reshape(1, -1)
        if action is not None:
            x = np.concatenate([x, np.asarray(action, np.float32).reshape(1, -1)], axis=1)
        xa = np.concatenate([x, np.ones((1, 1), np.float32)], axis=1)
        return (xa @ self.W)[0]

    def predict_error(self, frames) -> float:
        """test MSE: predicted next embedding vs asli next embedding."""
        E = encode_frames(frames) if not isinstance(frames, np.ndarray) or frames.ndim == 4 else frames
        err = 0.0
        for i in range(len(E) - 1):
            p = self.predict(E[i])
            err += float(np.mean((p - E[i + 1]) ** 2))
        return err / max(1, len(E) - 1)

    @staticmethod
    def baseline_error(frames) -> float:
        """zero-order baseline: agla = abhi wala."""
        E = encode_frames(frames) if not isinstance(frames, np.ndarray) or frames.ndim == 4 else frames
        return float(np.mean([np.mean((E[i] - E[i + 1]) ** 2) for i in range(len(E) - 1)]))


def demo():
    """periodic motion: world model baseline se behtar (test par)."""
    frames = []
    for t in range(40):
        f = np.zeros((64, 64), np.float32)
        x = 2 + 4 * (t % 12)
        f[20:44, x:x + 16] = 1.0
        frames.append(f)
    m = LatentWorldModel(ridge=1e-2).fit(frames[:30])
    print("train err:", round(m.predict_error(frames[:30]), 5),
          "| test err:", round(m.predict_error(frames[30:]), 5),
          "| baseline:", round(LatentWorldModel.baseline_error(frames[30:]), 5))


if __name__ == "__main__":
    demo()
