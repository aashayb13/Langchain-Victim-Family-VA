"""Structure-aware text chunking for documents.

Implements chunking strategy from spec (lines 190-200):
- Structure-aware splitting (respect Q&A boundaries, sections)
- chunk_size: 800 tokens
- chunk_overlap: 150 tokens
"""

from typing import List
from langchain_core.documents import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter


class StructureAwareChunker:
    """
    Structure-aware document chunker that respects document boundaries.

    Per spec:
    - chunk_size: 800 tokens (balance context and precision)
    - chunk_overlap: 150 tokens
    - Respects Q&A boundaries and sections
    """

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 150,
        separators: List[str] = None
    ):
        """
        Initialize the chunker.

        Args:
            chunk_size: Target size for chunks (in characters, ~800 tokens ≈ 3200 chars)
            chunk_overlap: Overlap between chunks
            separators: Custom separators for splitting
        """
        # Convert tokens to approximate characters (1 token ≈ 4 characters)
        self.chunk_size = chunk_size * 4
        self.chunk_overlap = chunk_overlap * 4

        # Structure-aware separators (respect markdown and document structure)
        if separators is None:
            separators = [
                "\n## ",  # Markdown H2 headings
                "\n### ",  # Markdown H3 headings
                "\n\n",  # Paragraph breaks
                "\n",  # Line breaks
                ". ",  # Sentence breaks
                " ",  # Word breaks
                ""
            ]

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=separators,
            length_function=len,
        )

    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks while preserving metadata.

        Args:
            documents: List of documents to chunk

        Returns:
            List of chunked documents with preserved metadata
        """
        chunked_docs = self.text_splitter.split_documents(documents)

        # Add chunk metadata
        for i, doc in enumerate(chunked_docs):
            doc.metadata["chunk_id"] = i

        return chunked_docs

    def chunk_text(self, text: str, metadata: dict = None) -> List[Document]:
        """
        Chunk a single text string into documents.

        Args:
            text: Text to chunk
            metadata: Metadata to attach to all chunks

        Returns:
            List of Document objects
        """
        if metadata is None:
            metadata = {}

        chunks = self.text_splitter.split_text(text)
        documents = [
            Document(
                page_content=chunk,
                metadata={**metadata, "chunk_id": i}
            )
            for i, chunk in enumerate(chunks)
        ]

        return documents
