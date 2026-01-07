"""Vector store management for RAG implementation.

Supports ChromaDB (development) and Pinecone (production) as per spec.
Uses multilingual embeddings for multi-language support.
"""

from typing import List, Optional, Dict, Any
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from config.settings import settings


class VectorStoreManager:
    """
    Manages vector store operations for the knowledge base.

    Per spec (lines 203-211):
    - Multilingual embeddings: sentence-transformers/paraphrase-multilingual-mpnet-base-v2
    - Development: ChromaDB (local)
    - Production: Pinecone or Qdrant
    - Separate collections by language (faster retrieval)
    - Metadata filtering by topic and reading level
    """

    def __init__(
        self,
        embedding_provider: str = None,
        embedding_model: str = None,
        persist_directory: str = None
    ):
        """
        Initialize the vector store manager.

        Args:
            embedding_provider: "huggingface" or "openai"
            embedding_model: Model name for embeddings
            persist_directory: Directory for ChromaDB persistence
        """
        self.embedding_provider = embedding_provider or settings.embedding_provider
        self.embedding_model = embedding_model or settings.embedding_model
        self.persist_directory = persist_directory or settings.chroma_persist_dir

        # Initialize embeddings
        self.embeddings = self._create_embeddings()

        # Store references to vector stores by language
        self.vector_stores: Dict[str, Chroma] = {}

    def _create_embeddings(self) -> Embeddings:
        """
        Create embeddings based on provider.

        Returns:
            Embeddings instance
        """
        if self.embedding_provider == "openai":
            return OpenAIEmbeddings(
                model=self.embedding_model,
                openai_api_key=settings.openai_api_key
            )
        else:
            # Default to HuggingFace multilingual embeddings
            return HuggingFaceEmbeddings(
                model_name=self.embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )

    def create_vector_store(
        self,
        documents: List[Document],
        language: str = "en",
        collection_name: str = None
    ) -> Chroma:
        """
        Create a vector store from documents.

        Per spec: Separate collections by language for faster retrieval.

        Args:
            documents: List of documents to index
            language: Language code (en, es, vi)
            collection_name: Optional custom collection name

        Returns:
            Chroma vector store instance
        """
        if collection_name is None:
            collection_name = f"victim_family_assistant_{language}"

        vector_store = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            collection_name=collection_name,
            persist_directory=self.persist_directory
        )

        # Cache the vector store
        self.vector_stores[language] = vector_store

        return vector_store

    def get_vector_store(self, language: str = "en") -> Optional[Chroma]:
        """
        Get or load an existing vector store for a language.

        Args:
            language: Language code

        Returns:
            Chroma vector store instance or None if not exists
        """
        if language in self.vector_stores:
            return self.vector_stores[language]

        # Try to load from disk
        collection_name = f"victim_family_assistant_{language}"
        try:
            vector_store = Chroma(
                collection_name=collection_name,
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
            self.vector_stores[language] = vector_store
            return vector_store
        except Exception as e:
            print(f"Could not load vector store for language {language}: {e}")
            return None

    def add_documents(
        self,
        documents: List[Document],
        language: str = "en"
    ) -> None:
        """
        Add documents to an existing vector store.

        Args:
            documents: Documents to add
            language: Language code
        """
        vector_store = self.get_vector_store(language)
        if vector_store is None:
            # Create new vector store if doesn't exist
            self.create_vector_store(documents, language)
        else:
            vector_store.add_documents(documents)

    def similarity_search(
        self,
        query: str,
        language: str = "en",
        k: int = 5,
        filter_metadata: Dict[str, Any] = None
    ) -> List[Document]:
        """
        Search for similar documents.

        Per spec (lines 714-718):
        - Top-k: 3-5 documents
        - Metadata filtering by topic and reading level

        Args:
            query: Search query
            language: Language code
            k: Number of results to return (default 5)
            filter_metadata: Metadata filters (e.g., {"topic": "hearing"})

        Returns:
            List of relevant documents
        """
        vector_store = self.get_vector_store(language)
        if vector_store is None:
            return []

        if filter_metadata:
            results = vector_store.similarity_search(
                query,
                k=k,
                filter=filter_metadata
            )
        else:
            results = vector_store.similarity_search(query, k=k)

        return results

    def delete_collection(self, language: str = "en") -> None:
        """
        Delete a vector store collection.

        Args:
            language: Language code
        """
        vector_store = self.get_vector_store(language)
        if vector_store:
            vector_store.delete_collection()
            if language in self.vector_stores:
                del self.vector_stores[language]
