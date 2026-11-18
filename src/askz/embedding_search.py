import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from askz.chunking import load_heading_chunks


E5_MODEL = "intfloat/multilingual-e5-small"
MINILM_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

SUPPORTED_MODELS = {
    E5_MODEL,
    MINILM_MODEL,
}


class SemanticSearchIndex:
    """Semantic search over heading-based knowledge chunks using FAISS."""

    def __init__(self, model_name, chunks=None, batch_size=8):
        if model_name not in SUPPORTED_MODELS:
            raise ValueError(f"Unsupported embedding model: {model_name}")

        self.model_name = model_name
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.chunks = chunks if chunks is not None else load_heading_chunks()

        if not self.chunks:
            raise ValueError("Knowledge base contains no chunks")

        self.model = SentenceTransformer(
            self.model_name,
            device=self.device,
        )

        documents = [
            f"{chunk['heading']}. {chunk['text']}"
            for chunk in self.chunks
        ]

        if self.model_name == E5_MODEL:
            documents = [f"passage: {text}" for text in documents]

        embeddings = self.model.encode(
            documents,
            batch_size=batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=True,
        )

        embeddings = np.asarray(embeddings, dtype=np.float32)

        self.embedding_dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(self.embedding_dimension)
        self.index.add(embeddings)

    def search(self, question, top_k=5):
        """Return the most relevant knowledge chunks for a question."""

        if not question or not question.strip():
            return []

        if top_k <= 0:
            return []

        query = question.strip()

        if self.model_name == E5_MODEL:
            query = f"query: {query}"

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32,
        )

        limit = min(top_k, len(self.chunks))

        scores, indices = self.index.search(query_embedding, limit)

        results = []

        for score, index in zip(scores[0], indices[0]):
            if index == -1:
                continue

            results.append({
                **self.chunks[int(index)],
                "score": float(score),
            })

        return results
