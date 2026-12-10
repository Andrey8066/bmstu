import csv

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "news_ai_django.settings")

django.setup()

from news.models import Article

with open("news_dataset.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "title",
            "summary",
            "content",
            "old_category",
            "category",
        ],
    )

    writer.writeheader()

    for article in Article.objects.all():
        writer.writerow(
            {
                "title": article.title,
                "summary": article.summary,
                "content": article.content,
                "old_category": article.category,
                "category": "",
            }
        )

print("Экспорт завершён!")
