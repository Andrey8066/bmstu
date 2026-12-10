from django.contrib import admin
from .models import Source, Article, ArticleFeedback

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("name", "parser_type", "is_active")
    list_editable = ("is_active",)

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "source", "category", "score", "published_at")
    list_filter = ("source", "category")
    search_fields = ("title", "summary", "content")

admin.site.register(ArticleFeedback)
