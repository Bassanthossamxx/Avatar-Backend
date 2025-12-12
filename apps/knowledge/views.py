from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from rest_framework.views import APIView
from django.http import HttpResponse

from config.permissions import IsSuperUser
from .models import QuestionTemplate, QuestionAnswer, KnowledgeDocument
from .serializers import (
    QuestionTemplateSerializer,
    QuestionAnswerSerializer,
    KnowledgeDocumentSerializer,
)
from .serializers import BulkAnswerSerializer, BulkAnswerItemSerializer
from .serializers import KnowledgeMultiUploadSerializer


# -------------------------------------------------------------------
# QUESTION TEMPLATES (READ ONLY)
# -------------------------------------------------------------------
class QuestionTemplateListView(ListAPIView):
    queryset = QuestionTemplate.objects.all().order_by("order_index", "id")
    serializer_class = QuestionTemplateSerializer
    permission_classes = [IsAuthenticated, IsSuperUser]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["input_type", "required"]
    search_fields = ["label_en", "label_ar"]
    ordering_fields = ["order_index", "created_at"]


class QuestionTemplateDetailView(RetrieveUpdateDestroyAPIView):
    queryset = QuestionTemplate.objects.all()
    serializer_class = QuestionTemplateSerializer
    permission_classes = [IsAuthenticated, IsSuperUser]


# QUESTION ANSWERS (BULK + LIST + DETAIL)

class QuestionAnswerListCreateView(ListCreateAPIView):
    queryset = QuestionAnswer.objects.all().order_by("-created_at")
    serializer_class = QuestionAnswerSerializer  # default for GET list
    permission_classes = [IsAuthenticated, IsSuperUser]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["business", "question"]
    search_fields = ["answer_text"]
    ordering_fields = ["created_at"]

    def get_serializer_class(self):
        """Use bulk serializer only for POST."""
        if self.request.method == "POST":
            return BulkAnswerSerializer
        return QuestionAnswerSerializer

    def create(self, request, *args, **kwargs):
        """
        Bulk create format:
        {
            "business": 1,
            "answers": [
                { "question": 1, "answer_text": "..."},
                { "question": 2, "answer_boolean": true }
            ]
        }
        """
        serializer = BulkAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        business_id = serializer.validated_data["business"]
        answers_data = serializer.validated_data["answers"]

        created_answers = []

        with transaction.atomic():
            for item in answers_data:
                q = QuestionTemplate.objects.get(id=item["question"])

                if q.input_type in ["text", "textarea"]:
                    ans = QuestionAnswer.objects.create(
                        business_id=business_id,
                        question=q,
                        answer_text=item.get("answer_text", ""),
                        answer_boolean=None,
                    )
                else:
                    ans = QuestionAnswer.objects.create(
                        business_id=business_id,
                        question=q,
                        answer_text="",
                        answer_boolean=item.get("answer_boolean"),
                    )

                created_answers.append(ans)

        return Response(
            QuestionAnswerSerializer(created_answers, many=True).data,
            status=status.HTTP_201_CREATED,
        )


class QuestionAnswerDetailView(RetrieveUpdateDestroyAPIView):
    queryset = QuestionAnswer.objects.all()
    serializer_class = QuestionAnswerSerializer
    permission_classes = [IsAuthenticated, IsSuperUser]


# -------------------------------------------------------------------
# KNOWLEDGE DOCUMENTS (MULTI FILE UPLOAD)
class KnowledgeDocumentListCreateView(ListCreateAPIView):
    queryset = KnowledgeDocument.objects.all().order_by("-created_at")
    serializer_class = KnowledgeDocumentSerializer
    # Default for unsafe methods; GET will be opened via get_permissions
    permission_classes = [IsAuthenticated, IsSuperUser]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["business", "status"]
    search_fields = ["title"]
    ordering_fields = ["created_at", "file_size_bytes"]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return KnowledgeMultiUploadSerializer
        return KnowledgeDocumentSerializer

    def get_permissions(self):
        # Allow public read; require superuser auth for write operations
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsAuthenticated(), IsSuperUser()]

    def post(self, request, *args, **kwargs):
        serializer = KnowledgeMultiUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        business_id = serializer.validated_data["business"]
        # Prefer files from validated_data so we rely on serializer validation
        files = serializer.validated_data.get("files") or request.FILES.getlist("files")

        created_docs = []

        for file in files:
            try:
                content = file.read()
                doc = KnowledgeDocument.objects.create(
                    business_id=business_id,
                    file_name=file.name,
                    file_content=content,
                    title=file.name,
                    file_type=file.name.split(".")[-1].lower(),
                    file_size_bytes=len(content) if content is not None else None,
                    status="ready",
                )
                created_docs.append(doc)
            except Exception:
                error_doc = KnowledgeDocument.objects.create(
                    business_id=business_id,
                    file_name=getattr(file, "name", ""),
                    file_content=b"",
                    title=getattr(file, "name", ""),
                    status="error",
                )
                created_docs.append(error_doc)

        return Response(
            KnowledgeDocumentSerializer(
                created_docs, many=True, context={"request": request}
            ).data,
            status=status.HTTP_201_CREATED,
        )

class KnowledgeDocumentDetailView(RetrieveUpdateDestroyAPIView):
    queryset = KnowledgeDocument.objects.all()
    serializer_class = KnowledgeDocumentSerializer
    # Default for unsafe methods; GET will be opened via get_permissions
    permission_classes = [IsAuthenticated, IsSuperUser]

    def get_serializer(self, *args, **kwargs):
        kwargs['context'] = {"request": self.request}
        return super().get_serializer(*args, **kwargs)

    def get_permissions(self):
        # Allow public read; require superuser auth for write/delete
        if self.request.method in ("GET", "HEAD", "OPTIONS"):
            return [AllowAny()]
        return [IsAuthenticated(), IsSuperUser()]

    def perform_destroy(self, instance):
        instance.delete()


class KnowledgeDocumentFileView(APIView):
    """Return the raw file content so it can be opened in the browser."""

    permission_classes = [AllowAny]

    def get(self, request, pk, *args, **kwargs):
        try:
            doc = KnowledgeDocument.objects.get(pk=pk)
        except KnowledgeDocument.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        if not doc.file_content:
            return Response({"detail": "File content is empty."}, status=status.HTTP_404_NOT_FOUND)

        # Best-effort content type; fall back to octet-stream
        content_type = "application/octet-stream"
        if doc.file_type:
            ext = doc.file_type.lower()
            if ext in ("pdf",):
                content_type = "application/pdf"
            elif ext in ("jpg", "jpeg"):
                content_type = "image/jpeg"
            elif ext == "png":
                content_type = "image/png"
            elif ext == "gif":
                content_type = "image/gif"
            elif ext in ("txt", "md"):
                content_type = "text/plain; charset=utf-8"
            elif ext in ("html", "htm"):
                content_type = "text/html; charset=utf-8"

        response = HttpResponse(bytes(doc.file_content), content_type=content_type)
        if doc.file_name:
            response["Content-Disposition"] = f"inline; filename=\"{doc.file_name}\""
        return response