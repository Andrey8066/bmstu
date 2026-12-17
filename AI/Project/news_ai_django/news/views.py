from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .models import Article, ArticleFeedback
from .services.parser import update_all_sources


def index(request):
    qs = Article.objects.select_related("source").prefetch_related("feedback")

    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")

    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(summary__icontains=query))

    if category:
        qs = qs.filter(category=category)

    from .services.ranking import calculate_article_score

    articles = list(qs)

    for article in articles:
        article.score = calculate_article_score(article)

    articles.sort(
        key=lambda article: (article.score, article.published_at), reverse=True
    )

    paginator = Paginator(articles, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "news/index.html",
        {
            "page_obj": page_obj,
            "page_numbers": paginator.get_elided_page_range(
                page_obj.number, on_each_side=2, on_ends=1
            ),
            "query": query,
            "category": category,
            "categories": Article.CATEGORY_CHOICES,
            "total_count": Article.objects.count(),
        },
    )


def detail(request, pk):
    article = get_object_or_404(Article.objects.select_related("source"), pk=pk)
    return render(request, "news/detail.html", {"article": article})


def feedback(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.method == "POST":
        ArticleFeedback.objects.create(
            article=article, is_interesting=request.POST.get("rating") == "yes"
        )
        messages.success(request, "Спасибо! Оценка сохранена.")
    return redirect("detail", pk=pk)


def refresh_news(request):
    if request.method == "POST":
        result = update_all_sources()
        messages.info(
            request,
            f"Обновление завершено. Добавлено новостей: {result['created']}. Ошибок источников: {result['errors']}.",
        )
    return redirect("index")
