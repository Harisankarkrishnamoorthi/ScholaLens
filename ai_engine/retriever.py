from ai_engine.embeddings import EmbeddingService
from ai_engine.models import RetrievedChunk
from ai_engine.reranker import rerank_chunks
from ai_engine.vector_store import LocalVectorStore


class SemanticRetriever:
    """Retrieves top relevant chunks strictly scoped to owner & selected document IDs."""

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: LocalVectorStore,
    ) -> None:
        self.embedding_service = embedding_service
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        *,
        owner_key: str,
        document_ids: list[str] | None = None,
        top_k: int = 5,
        use_reranking: bool = True,
    ) -> list[RetrievedChunk]:
        if not query.strip():
            return []

        fetch_k = max(top_k * 2, top_k) if use_reranking else top_k
        query_vector = self.embedding_service.embed_query(query)
        candidates = self.vector_store.search(
            query_vector,
            owner_key=owner_key,
            document_ids=document_ids,
            top_k=fetch_k,
        )
        if not use_reranking:
            return candidates[:top_k]
        return rerank_chunks(query, candidates, top_k=top_k)
