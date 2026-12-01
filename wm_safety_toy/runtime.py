"""Runtime device selection shared by training and evaluation commands."""

from __future__ import annotations

import torch


def resolve_device(config: dict) -> torch.device:
    requested = str(config.get("device", "auto")).lower()
    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if requested == "cuda" and not torch.cuda.is_available():
        raise RuntimeError(
            "device=cuda was requested, but torch.cuda.is_available() is False. "
            "Use device=auto for CPU fallback or repair the CUDA/driver environment."
        )
    return torch.device(requested)

