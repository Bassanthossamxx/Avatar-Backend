from django.contrib import admin
from .models import QuestionTemplate, QuestionAnswer, KnowledgeDocument


admin.site.register(QuestionTemplate)
admin.site.register(QuestionAnswer)
admin.site.register(KnowledgeDocument)
