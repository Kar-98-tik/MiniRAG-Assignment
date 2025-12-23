import faiss
import numpy as np
import os
import pickle
import uuid

from .embedding_utils import get_embedding_model


class FaissManager:
    def __init__(self, index_path="faiss_index.bin", metadata_path="faiss_metadata.pkl"):
        self.index_path = index_path
        self.metadata_path = metadata_path

        self.model = get_embedding_model()
        self.dimension = 384

        self.index = None
        self.chunk_ids = []

        self._load_or_create()

    def _load_or_create(self):
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.metadata_path, "rb") as f:
                self.chunk_ids = pickle.load(f)
        else:
            self.index = faiss.IndexFlatIP(self.dimension)
            self.chunk_ids = []

    def _save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, "wb") as f:
            pickle.dump(self.chunk_ids, f)

    def add_embeddings(self, texts, chunk_ids):
        embeddings = self.model.encode(texts).astype("float32")
        embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True)

        self.index.add(embeddings)
        self.chunk_ids.extend(chunk_ids)
        self._save()

    def search(self, query, k=5):
        if self.index.ntotal == 0:
            return [], []

        q = self.model.encode([query]).astype("float32")
        q /= np.linalg.norm(q, axis=1, keepdims=True)

        scores, indices = self.index.search(q, k)
        return scores[0].tolist(), indices[0].tolist()


faiss_mgr = FaissManager()
