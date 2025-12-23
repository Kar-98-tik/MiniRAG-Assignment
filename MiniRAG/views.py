from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import File, Chunk
from .serializers import FileSerializer, ChunkSerializer
from .utils import extract_pdf, extract_docx, extract_md, chunk_text
from .embedding_utils import embed
from .faiss_manager import faiss_mgr

import ollama


class FileUploadView(generics.CreateAPIView):
    queryset = File.objects.all()
    serializer_class = FileSerializer
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        file_obj = serializer.save()
        path = file_obj.file.path

        if file_obj.file_type == "pdf":
            text = extract_pdf(path)
        elif file_obj.file_type == "docx":
            text = extract_docx(path)
        else:
            text = extract_md(path)

        chunks = chunk_text(text)
        ids, texts = [], []

        for i, chunk in enumerate(chunks):
            c = Chunk.objects.create(
                file=file_obj,
                chunk_index=i,
                text=chunk,
                embedding=embed(chunk),
            )
            ids.append(str(c.id))
            texts.append(chunk)

        faiss_mgr.add_embeddings(texts, ids)


class FileListView(generics.ListAPIView):
    queryset = File.objects.all().order_by("-created_at")
    serializer_class = FileSerializer


class ChunkListView(generics.ListAPIView):
    serializer_class = ChunkSerializer

    def get_queryset(self):
        return Chunk.objects.filter(
            file_id=self.kwargs["file_id"]
        ).order_by("chunk_index")


@method_decorator(csrf_exempt, name="dispatch")
class RAGAnswerView(APIView):
    def post(self, request):
        query = request.data.get("query")
        if not query:
            return Response({"error": "query is required"}, status=400)

        scores, indices = faiss_mgr.search(query, k=5)
        chunks = []

        for idx in indices:
            cid = faiss_mgr.chunk_ids[idx]
            try:
                chunks.append(Chunk.objects.get(id=cid))
            except Chunk.DoesNotExist:
                pass

        if not chunks:
            return Response({
                "query": query,
                "retrieved_context": [],
                "answer": "Not found in the provided documents."
            })

        context = [
            f"[Chunk {c.chunk_index} | {c.file.file_name}]\n{c.text}"
            for c in chunks
        ]

        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer ONLY using the provided context. "
                        "If not present, say: Not found in the provided documents."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Context:\n{chr(10).join(context)}\n\nQuestion: {query}",
                },
            ],
        )

        return Response({
            "query": query,
            "retrieved_context": context,
            "answer": response["message"]["content"]
        })
