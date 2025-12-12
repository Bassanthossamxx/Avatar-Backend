from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

# Question Templates (Global)
class QuestionTemplate(models.Model):
    INPUT_TYPES = [
        ("text", "Text"),
        ("textarea", "Textarea"),
        ("boolean", "Boolean"),
    ]

    input_type = models.CharField(max_length=20, choices=INPUT_TYPES, default="text")
    required = models.BooleanField(default=False)

    label_en = models.CharField(max_length=255)
    label_ar = models.CharField(max_length=255, blank=True)

    order_index = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "question_templates"
        ordering = ["order_index", "id"]

    def save(self, *args, **kwargs):
        # Auto-increment order_index if 0
        if self.order_index == 0:
            max_index = QuestionTemplate.objects.aggregate(
                models.Max("order_index")
            )["order_index__max"] or 0

            self.order_index = max_index + 1

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.label_en}"

# Question Answers (Business-Specific)
class QuestionAnswer(models.Model):
    business = models.ForeignKey("business.Business", on_delete=models.CASCADE)
    question = models.ForeignKey(QuestionTemplate, on_delete=models.CASCADE)

    answer_text = models.TextField(blank=True)
    answer_boolean = models.BooleanField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "question_answers"
        ordering = ["-created_at"]

    def clean(self):
        if self.question.input_type == "boolean":
            if self.answer_boolean is None:
                raise ValidationError("Boolean answer is required.")
            self.answer_text = ""

        else:  # text or textarea
            if not self.answer_text:
                raise ValidationError("Text answer is required.")
            self.answer_boolean = None

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Answer: Q{self.question_id} - B{self.business_id}"

# Knowledge Documents

class KnowledgeDocument(models.Model):
    STATUS = [
        ("ready", "Ready"),
        ("error", "Error"),
    ]

    business = models.ForeignKey("business.Business", on_delete=models.CASCADE)
    title = models.CharField(max_length=255, blank=True)
    # Store file contents directly in the database instead of filesystem
    file_name = models.CharField(max_length=255, blank=True)
    file_content = models.BinaryField(null=True, blank=True)
    file_type = models.CharField(max_length=50, blank=True)
    file_size_bytes = models.BigIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="ready")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "knowledge_documents"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.file_content and not self.file_size_bytes:
            try:
                self.file_size_bytes = len(self.file_content)
            except Exception:
                pass

        if not self.title and self.file_name:
            self.title = self.file_name.split("/")[-1]

        super().save(*args, **kwargs)
