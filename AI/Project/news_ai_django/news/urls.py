from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("article/<int:pk>/", views.detail, name="detail"),
    path("article/<int:pk>/feedback/", views.feedback, name="feedback"),
    path("refresh/", views.refresh_news, name="refresh_news"),
]
