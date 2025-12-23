from rest_framework import serializers
from .models import File, Chunk


class FileSerializer(serializers.ModelSerializer):
    file_name = serializers.ReadOnlyField()

    class Meta:
        model = File
        fields = ["id", "file_name", "file_type", "file", "created_at"]


class ChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chunk
        fields = ["id", "chunk_index", "text", "created_at"]
