from rest_framework import serializers
from .models import QuestionTemplate, QuestionAnswer, KnowledgeDocument


# Question Templates (List only)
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


# Individual Answer Serializer (For GET / PATCH / DELETE)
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
        question = data.get("question")
        input_type = question.input_type

        if input_type in ["text", "textarea"]:
            if not data.get("answer_text"):
                raise serializers.ValidationError("Text answer is required.")
            data["answer_boolean"] = None

        elif input_type == "boolean":
            if data.get("answer_boolean") is None:
                raise serializers.ValidationError("Boolean answer is required.")
            data["answer_text"] = ""

        return data


# BULK ANSWER SERIALIZERS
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

        # Extract question IDs from payload
        provided_ids = {item["question"] for item in answers}

        # Required questions
        required_templates = QuestionTemplate.objects.filter(required=True)
        required_ids = set(required_templates.values_list("id", flat=True))

        missing_required = required_ids - provided_ids
        if missing_required:
            raise serializers.ValidationError({
                "missing_required": list(missing_required)
            })

        # Validate type correctness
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

# Knowledge Documents
class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeDocument
        fields = [
            "id",
            "business",
            "title",
            "file",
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


class KnowledgeMultiUploadSerializer(serializers.Serializer):
    business = serializers.IntegerField()
    files = serializers.ListField(
        child=serializers.FileField(),
        allow_empty=False
    )
    title = serializers.CharField(required=False, allow_blank=True)
