import torch
from torch import nn

class NewsRanker(nn.Module):
    """Небольшая MLP: на вход получает числовые признаки новости."""
    def __init__(self, input_size=6):
        super().__init__()
        self.network = nn.Sequential(
            nn.Linear(input_size, 16),
            nn.ReLU(),
            nn.Dropout(0.15),
            nn.Linear(16, 8),
            nn.ReLU(),
            nn.Linear(8, 1),
            nn.Sigmoid(),
        )

    def forward(self, features):
        return self.network(features).squeeze(-1) * 100
