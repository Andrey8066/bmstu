from datetime import datetime, timezone

def article_features(article):
    text = f"{article.title} {article.summary} {article.content}".lower()
    age = max(0, (datetime.now(timezone.utc) - article.published_at).total_seconds() / 3600)
    category_map = {"politics": 1, "economy": 2, "society": 3, "technology": 4, "world": 5}
    return [
        min(len(text) / 5000, 1),
        min(len(article.title) / 200, 1),
        max(0, 1 - age / 72),
        min(sum(1 for word in ("кризис", "срочно", "решение", "закон", "авария") if word in text) / 5, 1),
        category_map.get(article.category, 0) / 5,
        min(article.feedback.count(), 20) / 20,
    ]
