
from django.urls import path
from v1.views.rag_views import RagAskView,RagSearchView


rag_urlpatterns = [
    path("rag/ask/", RagAskView.as_view()),
    path("rag/search/", RagSearchView.as_view()),
]