from django.urls import path

from .views import (
    QuestionTemplateListView,
    QuestionTemplateDetailView,
    QuestionAnswerListCreateView,
    QuestionAnswerDetailView,
    KnowledgeDocumentListCreateView,
    KnowledgeDocumentDetailView,
    KnowledgeDocumentFileView,
)

urlpatterns = [

    # QUESTION TEMPLATES (READ ONLY)
    path(
        "questions/",
        QuestionTemplateListView.as_view(),
        name="knowledge-templates-list"
    ),

    path(
        "questions/<int:pk>/",
        QuestionTemplateDetailView.as_view(),
        name="knowledge-templates-detail"
    ),

    # QUESTION ANSWERS (CRUD)
    path(
        "answers/",
        QuestionAnswerListCreateView.as_view(),
        name="knowledge-answers-list-create"
    ),

    path(
        "answers/<int:pk>/",
        QuestionAnswerDetailView.as_view(),
        name="knowledge-answers-detail"
    ),

    # DOCUMENTS (CRUD + UPLOAD)
    path(
        "documents/",
        KnowledgeDocumentListCreateView.as_view(),
        name="knowledge-documents-list-create"
    ),

    path(
        "documents/<int:pk>/",
        KnowledgeDocumentDetailView.as_view(),
        name="knowledge-documents-detail"
    ),

    # Raw file content (for opening/viewing the stored file)
    path(
        "documents/<int:pk>/file/",
        KnowledgeDocumentFileView.as_view(),
        name="knowledge-documents-file",
    ),
]
