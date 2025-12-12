from rest_framework import serializers
from django.urls import reverse
from .models import QuestionTemplate, QuestionAnswer, KnowledgeDocument



# QUESTION TEMPLATES (READ ONLY)

class QuestionTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionTemplate
        fields = [
            "id",
            "input_type",
            "required",
            "label_en",
            "label_ar",
            "order_index",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]



# INDIVIDUAL ANSWERS (GET / PATCH / DELETE)

class QuestionAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionAnswer
        fields = [
            "id",
            "business",
            "question",
            "answer_text",
            "answer_boolean",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, data):
        # Use instance.question when PATCH does not supply question
        question = data.get("question") or getattr(self.instance, "question", None)

        if question is None:
            raise serializers.ValidationError("Question is required.")

        input_type = question.input_type

        # Determine answer values using new data or old instance data
        answer_text = data.get("answer_text", getattr(self.instance, "answer_text", None))
        answer_boolean = data.get(
            "answer_boolean", getattr(self.instance, "answer_boolean", None)
        )

        # Validation logic based on template type
        if input_type in ["text", "textarea"]:
            if not answer_text:
                raise serializers.ValidationError("Text answer is required.")
            data["answer_boolean"] = None

        elif input_type == "boolean":
            if answer_boolean is None:
                raise serializers.ValidationError("Boolean answer is required.")
            data["answer_text"] = ""

        return data



# BULK ANSWERS (POST ONLY)

class BulkAnswerItemSerializer(serializers.Serializer):
    question = serializers.IntegerField()
    answer_text = serializers.CharField(required=False, allow_blank=True)
    answer_boolean = serializers.BooleanField(required=False)


class BulkAnswerSerializer(serializers.Serializer):
    business = serializers.IntegerField()
    answers = BulkAnswerItemSerializer(many=True)

    def validate(self, data):
        business_id = data["business"]
        answers = data["answers"]

        provided_ids = {item["question"] for item in answers}

        required_templates = QuestionTemplate.objects.filter(required=True)
        required_ids = set(required_templates.values_list("id", flat=True))

        missing_required = required_ids - provided_ids
        if missing_required:
            raise serializers.ValidationError({
                "missing_required": list(missing_required)
            })

        for item in answers:
            try:
                q = QuestionTemplate.objects.get(id=item["question"])
            except QuestionTemplate.DoesNotExist:
                raise serializers.ValidationError({
                    "question": f"Invalid question_id {item['question']}"
                })

            if q.input_type in ["text", "textarea"]:
                if not item.get("answer_text"):
                    raise serializers.ValidationError({
                        f"question_{q.id}": "answer_text is required"
                    })

            if q.input_type == "boolean":
                if item.get("answer_boolean") is None:
                    raise serializers.ValidationError({
                        f"question_{q.id}": "answer_boolean is required"
                    })

        return data


# KNOWLEDGE DOCUMENTS

class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = KnowledgeDocument
        fields = [
            "id",
            "business",
            "title",
            "file_url",
            "file_name",
            "file_type",
            "file_size_bytes",
            "status",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "file_size_bytes",
            "status",
            "created_at",
        ]

    def get_file_url(self, obj):
        request = self.context.get("request")
        if not request:
            return None

        # URLs are included with namespace='knowledge' in config.urls
        detail_path = reverse(
            "knowledge:knowledge-documents-detail",
            kwargs={"pk": obj.pk},
        )
        return request.build_absolute_uri(detail_path)


class KnowledgeMultiUploadSerializer(serializers.Serializer):
    business = serializers.IntegerField()
    files = serializers.ListField(
        child=serializers.FileField(),
        allow_empty=False
    )
    title = serializers.CharField(required=False, allow_blank=True)
