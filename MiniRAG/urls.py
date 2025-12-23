from django.urls import path
from .views import (
    FileUploadView,
    FileListView,
    ChunkListView,
    RAGAnswerView,
)

urlpatterns = [
    path("files/upload/", FileUploadView.as_view()),
    path("files/", FileListView.as_view()),
    path("files/<uuid:file_id>/chunks/", ChunkListView.as_view()),
    path("rag/query/", RAGAnswerView.as_view()),
]
