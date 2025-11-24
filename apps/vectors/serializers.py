from rest_framework import serializers
from .models import VectorEntry

class VectorEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = VectorEntry
        fields = ('id', 'business', 'vector_id', 'embedding', 'metadata', 'created_at')
