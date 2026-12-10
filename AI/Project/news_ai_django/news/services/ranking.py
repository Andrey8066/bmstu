"""Стартовая экспертная оценка значимости новости (0–100).

Это прозрачная эвристическая модель для MVP, а не обученная нейросеть.
Позже её можно заменить/дополнить PyTorch-моделью, обученной на оценках редактора.
"""

from datetime import datetime, timezone
import math
from functools import lru_cache
from pathlib import Path

import torch

from ml.model import NewsRanker
from ml.features import article_features

MODEL_PATH = Path(__file__).resolve().parents[2] / "ml" / "news_ranker.pt"


@lru_cache(maxsize=1)
def load_ranker():
    if not MODEL_PATH.exists():
        return None

    model = NewsRanker()
    state = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    model.eval()

    return model


def calculate_article_score(article):
    text = f"{article.summary} {article.content}"

    heuristic = heuristic_score(article.title, text, article.published_at)

    model = load_ranker()

    if model is None:
        return heuristic

    features = article_features(article)
    x = torch.tensor([features], dtype=torch.float32)

    with torch.no_grad():
        neural_score = model(x).item()

    final_score = 0.7 * heuristic + 0.3 * neural_score
    # final_score = neural_score

    return round(max(0, min(100, final_score)), 1)


# Наборы индикаторов — это приближённые признаки, а не проверка фактов.
SCOPE_TERMS = (
    "россия",
    "страна",
    "международн",
    "миров",
    "глобальн",
    "регион",
    "федеральн",
    "государств",
    "международный",
)
SOCIETY_TERMS = (
    "населен",
    "граждан",
    "жител",
    "обществен",
    "школ",
    "больниц",
    "пенси",
    "зарплат",
    "безопасност",
    "здоров",
    "образован",
)
CONSEQUENCE_TERMS = (
    "закон",
    "указ",
    "постановлен",
    "санкц",
    "ставк",
    "налог",
    "реформ",
    "запрет",
    "ограничен",
    "соглашен",
    "решение",
    "бюджет",
    "инфляц",
    "кризис",
    "переговор",
)
URGENT_TERMS = (
    "срочно",
    "экстренн",
    "чрезвычайн",
    "авари",
    "катастроф",
    "теракт",
    "пожар",
    "эвакуац",
    "обрушен",
    "землетрясен",
)
PUBLIC_IMPORTANCE_TERMS = (
    "президент",
    "правительств",
    "государственн",
    "министр",
    "дума",
    "центробанк",
    "цб",
    "выбор",
    "суд",
    "здравоохранен",
    "экономик",
    "оборона",
    "безопасност",
    "наука",
)


def _hits(text, terms):
    return sum(1 for term in terms if term in text)


def _scaled_hits(text, terms, cap):
    # Насыщаем оценку после нескольких независимых сигналов.
    return min(1.0, _hits(text, terms) / max(1, cap))


def heuristic_score(title, text, published_at):
    """Оценка значимости: масштаб 30%, общественное влияние 25%,
    последствия 20%, срочность/актуальность 15%, общественная важность 10%.
    """
    title = (title or "").lower()
    body = f"{title} {text or ''}".lower()

    scope = _scaled_hits(body, SCOPE_TERMS, 3) * 30
    society = _scaled_hits(body, SOCIETY_TERMS, 3) * 25
    consequences = _scaled_hits(body, CONSEQUENCE_TERMS, 3) * 20
    urgency_signal = _scaled_hits(body, URGENT_TERMS, 2)
    now = datetime.now(timezone.utc)
    dt = published_at or now
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    age_hours = max(0.0, (now - dt.astimezone(timezone.utc)).total_seconds() / 3600)
    freshness = math.exp(-age_hours / 36)
    urgency_and_freshness = (urgency_signal * 0.6 + freshness * 0.4) * 15
    public_importance = _scaled_hits(body, PUBLIC_IMPORTANCE_TERMS, 3) * 10

    # Небольшой бонус за признаки значимого решения именно в заголовке.
    headline_bonus = 3 if _hits(title, CONSEQUENCE_TERMS + URGENT_TERMS) else 0
    score = (
        scope
        + society
        + consequences
        + urgency_and_freshness
        + public_importance
        + headline_bonus
    )
    return round(max(0.0, min(100.0, score)), 1)
