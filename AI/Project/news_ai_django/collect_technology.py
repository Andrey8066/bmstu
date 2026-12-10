import csv
import requests
import feedparser

from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent
DATASET = BASE_DIR / "news_dataset.csv"

FEED_URL = "https://habr.com/ru/rss/hubs/" "artificial_intelligence/articles/all/?fl=ru"

FIELDNAMES = [
    "title",
    "summary",
    "content",
    "old_category",
    "category",
]


def clean_html(value):
    return BeautifulSoup(value or "", "html.parser").get_text(" ", strip=True)


def main():
    # Загружаем RSS
    response = requests.get(
        FEED_URL,
        headers={"User-Agent": "NewsAggregator/1.0"},
        timeout=30,
    )
    response.raise_for_status()

    feed = feedparser.parse(response.content)

    if feed.bozo and not feed.entries:
        raise RuntimeError("Не удалось прочитать RSS")

    print("Получено публикаций:", len(feed.entries))

    # Читаем существующие новости
    existing_titles = set()

    if DATASET.exists():
        with open(DATASET, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                title = (row.get("title") or "").strip().lower()
                if title:
                    existing_titles.add(title)

    # Добавляем новые новости
    added = 0

    with open(
        DATASET,
        "a",
        encoding="utf-8-sig",
        newline="",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES,
        )

        # Если файл новый — записываем заголовки
        if file.tell() == 0:
            writer.writeheader()

        for entry in feed.entries:
            title = clean_html(entry.get("title", ""))

            if not title:
                continue

            if title.lower() in existing_titles:
                continue

            summary = clean_html(entry.get("summary", ""))

            content_parts = entry.get("content", [])
            content = " ".join(
                clean_html(item.get("value", "")) for item in content_parts
            )

            writer.writerow(
                {
                    "title": title,
                    "summary": summary,
                    "content": content,
                    "old_category": "",
                    "category": "technology",
                }
            )

            existing_titles.add(title.lower())
            added += 1

    print(f"Добавлено новых новостей: {added}")
    print(f"Всего новостей в датасете: {len(existing_titles)}")


if __name__ == "__main__":
    main()
