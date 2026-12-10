import hashlib
import logging
import re
from datetime import datetime, timezone
import feedparser
import requests
from bs4 import BeautifulSoup
from django.utils import timezone as django_timezone
from dateutil import parser as date_parser
from news.models import Article, Source
from .ranking import heuristic_score
from classifier.predict import predict_category

logger = logging.getLogger(__name__)
HEADERS = {"User-Agent": "NewsAI-Aggregator/1.0 (educational project)"}
TIMEOUT = 15

SOURCE_CONFIG = [
    {
        "name": "ТАСС",
        "feed_url": "https://tass.ru/rss/v2.xml",
        "site_url": "https://tass.ru/",
        "parser_type": "rss",
    },
    {
        "name": "РИА Новости",
        "feed_url": "https://ria.ru/export/rss2/index.xml",
        "site_url": "https://ria.ru/",
        "parser_type": "rss",
    },
    {
        "name": "Интерфакс",
        "feed_url": "https://www.interfax.ru/rss.asp",
        "site_url": "https://www.interfax.ru/",
        "parser_type": "rss",
    },
    {
        "name": "Коммерсантъ",
        "feed_url": "https://www.kommersant.ru/RSS/news.xml",
        "site_url": "https://www.kommersant.ru/",
        "parser_type": "rss",
    },
    {
        "name": "habr",
        "feed_url": "https://habr.com/ru/rss/all/all/?fl=ru",
        "site_url": "https://habr.com/ru/",
        "parser_type": "rss",
    },
]


def normalize_url(url):
    return (url or "").split("#")[0].rstrip("/")


def parse_date(value):
    try:
        dt = date_parser.parse(value) if value else datetime.now(timezone.utc)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return datetime.now(timezone.utc)


def classify(title, text):
    """
    Эвристическая классификация новости по заголовку и описанию.
    Возвращает код категории из Article.CATEGORY_CHOICES.
    """
    title = (title or "").lower()
    text = (text or "").lower()

    # Заголовок имеет больший вес, чем описание.
    weighted_text = f"{title} {title} {text}"

    rules = {
        "politics": [
            "госдума",
            "совет федерации",
            "депутат",
            "президент",
            "правительство",
            "министр",
            "парламент",
            "законопроект",
            "закон",
            "выборы",
            "губернатор",
            "политик",
            "государственная дума",
            "санкции",
            "запретил",
            "запретила",
            "запретили",
        ],
        "economy": [
            "экономик",
            "финанс",
            "банк",
            "рубл",
            "инфляц",
            "центробанк",
            "ключевая ставка",
            "бизнес",
            "рынок",
            "акции",
            "налог",
            "зарплат",
            "бюджет",
            "инвестиц",
            "недвижимост",
            "сокращение ставок",
        ],
        "society": [
            "здравоохран",
            "больниц",
            "црб",
            "врач",
            "пациент",
            "медицин",
            "образован",
            "школ",
            "университет",
            "пенси",
            "социальн",
            "жител",
            "граждан",
            "сотрудник",
        ],
        "technology": [
            "искусственн интеллект",
            "нейросет",
            "технолог",
            "смартфон",
            "процессор",
            "программное обеспечение",
            "разработк",
            "робот",
            "кибербезопасност",
            "it-компан",
        ],
        "world": [
            "эстони",
            "сша",
            "китай",
            "евросоюз",
            "европ",
            "оон",
            "украин",
            "зарубеж",
            "международн",
            "иностранн",
        ],
    }

    scores = {
        category: sum(weighted_text.count(term) for term in terms)
        for category, terms in rules.items()
    }

    # Дополнительная логика для новостей о безопасности.
    security_terms = [
        "вооруж",
        "удар",
        "обстрел",
        "армия",
        "военн",
        "терроризм",
        "теракт",
        "боев",
        "военная операция",
    ]

    security_score = sum(weighted_text.count(term) for term in security_terms)

    # При наличии нескольких тематик выбираем наиболее выраженную.
    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]

    if security_score > best_score and security_score > 0:
        return "other"

    if best_score == 0:
        return "other"

    return best_category


def save_article(
    source, title, url, summary="", content="", published_at=None, image_url=""
):
    title = re.sub(r"\s+", " ", (title or "")).strip()
    url = normalize_url(url)
    if not title or not url or not url.startswith(("http://", "https://")):
        return False
    published_at = published_at or django_timezone.now()
    text = f"{title} {summary} {content}".strip()
    digest = hashlib.sha256(
        re.sub(r"\W+", "", text.lower()).encode("utf-8")
    ).hexdigest()
    if Article.objects.filter(url=url).exists():
        return False
    # Сходство по точному хешу — простой первый уровень дедупликации.
    if Article.objects.filter(content_hash=digest).exists():
        return False
    score = heuristic_score(title, text, published_at)
    predicted_category = predict_category(
        title,
        summary,
        content,
    )

    if predicted_category is None:
        predicted_category = classify(title, text)

    Article.objects.create(
        source=source,
        title=title[:500],
        summary=summary[:5000],
        content=content[:20000],
        url=url,
        image_url=image_url or "",
        published_at=published_at,
        category=predicted_category,
        score=score,
        content_hash=digest,
    )
    return True


def parse_rss(source):
    response = requests.get(source.feed_url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    feed = feedparser.parse(response.content)
    created = 0
    for entry in feed.entries[:100]:
        link = entry.get("link", "")
        title = entry.get("title", "")
        summary = BeautifulSoup(entry.get("summary", ""), "html.parser").get_text(
            " ", strip=True
        )
        content = ""
        if entry.get("content"):
            content = BeautifulSoup(entry.content[0].value, "html.parser").get_text(
                " ", strip=True
            )
        date_value = entry.get("published") or entry.get("updated")
        image_url = ""
        if entry.get("media_content"):
            image_url = entry.media_content[0].get("url", "")
        created += int(
            save_article(
                source, title, link, summary, content, parse_date(date_value), image_url
            )
        )
    return created


def update_all_sources():
    for item in SOURCE_CONFIG:
        Source.objects.update_or_create(name=item["name"], defaults=item)
    created, errors = 0, 0
    for source in Source.objects.filter(is_active=True):
        try:
            if source.parser_type == "rss":
                created += parse_rss(source)
        except Exception:
            logger.exception("Ошибка парсинга источника %s", source.name)
            errors += 1
    return {"created": created, "errors": errors}
