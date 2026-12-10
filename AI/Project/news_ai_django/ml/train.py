"""Заготовка обучения. Для реального обучения нужны пользовательские оценки."""

import torch
from torch import nn
from .model import NewsRanker
from news.models import ArticleFeedback
from .features import article_features


def train_model(epochs=30):
    rows = list(ArticleFeedback.objects.select_related("article").all())
    if len(rows) < 20:
        raise ValueError("Для обучения желательно собрать хотя бы 20 оценок.")
    x = torch.tensor(
        [article_features(row.article) for row in rows], dtype=torch.float32
    )
    y = torch.tensor(
        [1.0 if row.is_interesting else 0.0 for row in rows], dtype=torch.float32
    )
    model = NewsRanker()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
    loss_fn = nn.BCELoss()
    model.train()
    for _ in range(epochs):
        optimizer.zero_grad()
        predictions = model(x).div(100).clamp(0.001, 0.999)
        loss = loss_fn(predictions, y)
        loss.backward()
        optimizer.step()
    torch.save(model.state_dict(), "ml/news_ranker.pt")
    return float(loss.detach())
