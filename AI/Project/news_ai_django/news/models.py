from django.db import models


class Source(models.Model):
    name = models.CharField(max_length=100, unique=True)
    feed_url = models.URLField(blank=True)
    site_url = models.URLField(blank=True)
    parser_type = models.CharField(max_length=20, default="rss")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Article(models.Model):

    CATEGORY_CHOICES = [
        ("politics", "Политика"),
        ("economy", "Экономика"),
        ("society", "Общество"),
        ("technology", "Технологии"),
        ("world", "Мир"),
        ("other", "Другое"),
    ]

    source = models.ForeignKey(
        Source, on_delete=models.CASCADE, related_name="articles"
    )
    title = models.CharField(max_length=500)
    summary = models.TextField(blank=True)
    content = models.TextField(blank=True)
    url = models.URLField(max_length=1000, unique=True)
    image_url = models.URLField(blank=True)
    published_at = models.DateTimeField(db_index=True)
    category = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="other"
    )
    score = models.FloatField(default=0, db_index=True)
    content_hash = models.CharField(max_length=64, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score", "-published_at"]

    def __str__(self):
        return self.title


class ArticleFeedback(models.Model):
    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="feedback"
    )
    is_interesting = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
