from django.db import models
from pgvector.django import HnswIndex,VectorField

EMBED_DIM = 768


class DocChunk(models.Model):
    material = models.OneToOneField(
        "v1.Materials", null=True, blank=True,
        on_delete=models.CASCADE, related_name="rag_chunk",
    )
    content_hash = models.CharField(max_length=64, blank=True, default="")
    source = models.CharField(max_length=500)
    heading = models.CharField(max_length=500)
    content = models.TextField()
    embedding = VectorField(dimensions=EMBED_DIM)

    class Meta:
        indexes = [
            HnswIndex(
                name = "docchunk_embedding_hnsw",
                fields = ["embedding"],
                m=16,
                ef_construction = 64,
                opclasses = ["vector_cosine_ops"]
            )
        ]

    def __str__(self):
        return f"{self.source} :: {self.heading}"