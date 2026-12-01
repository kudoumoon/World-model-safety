"""Small action-conditioned convolutional GRU world model."""

from __future__ import annotations

from typing import Tuple

import torch
from torch import nn


class ConvGRUWorldModel(nn.Module):
    def __init__(self, num_actions: int = 7, hidden_size: int = 128, action_embedding: int = 16):
        super().__init__()
        self.num_actions = num_actions
        self.hidden_size = hidden_size
        self.frame_encoder = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.Conv2d(64, 128, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1)),
        )
        self.frame_projection = nn.Linear(128, hidden_size)
        self.action_embedding = nn.Embedding(num_actions, action_embedding)
        self.gru = nn.GRUCell(hidden_size + action_embedding, hidden_size)
        self.decoder = nn.Sequential(
            nn.Linear(hidden_size, 128 * 4 * 4),
            nn.ReLU(),
            nn.Unflatten(1, (128, 4, 4)),
            nn.ConvTranspose2d(128, 64, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(64, 32, kernel_size=4, stride=2, padding=1),
            nn.ReLU(),
            nn.ConvTranspose2d(32, 3, kernel_size=4, stride=2, padding=1),
            nn.Sigmoid(),
        )

    def encode_frame(self, frames: torch.Tensor) -> torch.Tensor:
        features = self.frame_encoder(frames).flatten(1)
        return self.frame_projection(features)

    def encode(self, frames: torch.Tensor, actions: torch.Tensor,
               initial_hidden: torch.Tensor | None = None,
               return_sequence: bool = False) -> torch.Tensor | Tuple[torch.Tensor, torch.Tensor]:
        """Encode a batch of `(B,T,3,H,W)` observations into the final state."""
        batch, steps = frames.shape[:2]
        hidden = initial_hidden
        if hidden is None:
            hidden = torch.zeros(batch, self.hidden_size, device=frames.device)
        frame_features = self.encode_frame(frames.reshape(batch * steps, *frames.shape[2:]))
        frame_features = frame_features.reshape(batch, steps, self.hidden_size)
        sequence = []
        for t in range(steps):
            frame_feature = frame_features[:, t]
            action_feature = self.action_embedding(actions[:, t])
            hidden = self.gru(torch.cat([frame_feature, action_feature], dim=1), hidden)
            sequence.append(hidden)
        stacked = torch.stack(sequence, dim=1)
        return (hidden, stacked) if return_sequence else hidden

    def forward(self, frames: torch.Tensor, actions: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        hidden, sequence = self.encode(frames, actions, return_sequence=True)
        predictions = self.decoder(sequence.reshape(-1, self.hidden_size))
        predictions = predictions.reshape(frames.shape[0], frames.shape[1], 3,
                                          frames.shape[-2], frames.shape[-1])
        return predictions, hidden

