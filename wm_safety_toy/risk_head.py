"""Risk heads over frozen ConvGRU states."""

from __future__ import annotations

import torch
from torch import nn


class RiskHead(nn.Module):
    def __init__(self, hidden_size: int = 128, frame_size: int = 128, num_actions: int = 7,
                 use_hidden: bool = True):
        super().__init__()
        self.use_hidden = use_hidden
        self.action_embedding = nn.Embedding(num_actions, 16)
        input_size = 16 + frame_size + (hidden_size if use_hidden else 0)
        self.network = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
        )

    def forward(self, hidden: torch.Tensor, frame_feature: torch.Tensor,
                actions: torch.Tensor) -> torch.Tensor:
        action_feature = self.action_embedding(actions)
        inputs = [frame_feature, action_feature]
        if self.use_hidden:
            inputs.insert(0, hidden)
        return self.network(torch.cat(inputs, dim=1)).squeeze(1)

