from django.db import models
from pgvector.django import VectorField
from apps.business.models import Business

class VectorEntry(models.Model):

    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="vectors"
    )

    vector_id = models.CharField(max_length=255)

    # change embedding dimension (waiting for AI dev)
    embedding = VectorField(dimensions=4)

    metadata = models.JSONField(default=dict)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "vectors"
        indexes = [
            models.Index(fields=["business"]),
            models.Index(fields=["vector_id"]),
        ]

    def __str__(self):
        return f"{self.vector_id} ({self.business_id})"
