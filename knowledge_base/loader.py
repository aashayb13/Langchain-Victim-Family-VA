"""Document loaders for various content sources.

Supports PDF, Markdown, JSON, and web content as specified in the spec.
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    UnstructuredMarkdownLoader,
    WebBaseLoader,
)


class DocumentLoader:
    """
    Unified document loader for all supported content types.

    Supports (from spec lines 184-188):
    - PDFLoader for handbooks and guides
    - WebBaseLoader for agency websites
    - MarkdownLoader for FAQs (structured Q&A)
    - JSONLoader for resource directories
    """

    @staticmethod
    def load_pdf(file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Load PDF documents.

        Args:
            file_path: Path to PDF file
            metadata: Additional metadata to attach (topic, language, reading_level, etc.)

        Returns:
            List of Document objects
        """
        loader = PyPDFLoader(file_path)
        documents = loader.load()

        # Add custom metadata
        if metadata:
            for doc in documents:
                doc.metadata.update(metadata)

        return documents

    @staticmethod
    def load_markdown(file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Load Markdown documents (typically FAQs).

        Args:
            file_path: Path to Markdown file
            metadata: Additional metadata to attach

        Returns:
            List of Document objects
        """
        loader = UnstructuredMarkdownLoader(file_path)
        documents = loader.load()

        # Add custom metadata
        if metadata:
            for doc in documents:
                doc.metadata.update(metadata)

        return documents

    @staticmethod
    def load_web(url: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Load content from web URLs.

        Args:
            url: URL to load
            metadata: Additional metadata to attach

        Returns:
            List of Document objects
        """
        loader = WebBaseLoader(url)
        documents = loader.load()

        # Add custom metadata
        if metadata:
            for doc in documents:
                doc.metadata.update(metadata)

        return documents

    @staticmethod
    def load_json_resources(file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """
        Load resource directories from JSON files.

        Expected JSON format:
        {
            "resources": [
                {
                    "name": "Resource Name",
                    "description": "Description",
                    "contact": "Contact info",
                    "category": "mental_health|substance_abuse|education|etc."
                }
            ]
        }

        Args:
            file_path: Path to JSON file
            metadata: Additional metadata to attach

        Returns:
            List of Document objects
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        documents = []
        resources = data.get("resources", [])

        for resource in resources:
            # Create a document for each resource
            content = f"""Resource: {resource.get('name', 'Unknown')}

Description: {resource.get('description', '')}

Contact Information: {resource.get('contact', '')}

Category: {resource.get('category', '')}
"""
            doc_metadata = {
                "source": file_path,
                "resource_name": resource.get('name', ''),
                "category": resource.get('category', ''),
                "content_type": "resource"
            }

            # Merge with custom metadata
            if metadata:
                doc_metadata.update(metadata)

            documents.append(Document(
                page_content=content,
                metadata=doc_metadata
            ))

        return documents

    @staticmethod
    def load_documents_from_directory(
        directory: str,
        language: str = "en",
        topic: str = None,
        reading_level: int = 7,
    ) -> List[Document]:
        """
        Load all supported documents from a directory.

        Args:
            directory: Path to directory containing documents
            language: Language code (en, es, vi)
            topic: Topic category
            reading_level: Grade level of content

        Returns:
            List of all loaded documents with metadata
        """
        documents = []
        path = Path(directory)

        # Default metadata for all documents in this directory
        default_metadata = {
            "language": language,
            "topic": topic,
            "reading_level": reading_level
        }

        # Load PDFs
        for pdf_file in path.glob("*.pdf"):
            try:
                docs = DocumentLoader.load_pdf(str(pdf_file), default_metadata)
                documents.extend(docs)
            except Exception as e:
                print(f"Error loading PDF {pdf_file}: {e}")

        # Load Markdown files
        for md_file in path.glob("*.md"):
            try:
                docs = DocumentLoader.load_markdown(str(md_file), default_metadata)
                documents.extend(docs)
            except Exception as e:
                print(f"Error loading Markdown {md_file}: {e}")

        # Load JSON resource files
        for json_file in path.glob("*resources*.json"):
            try:
                docs = DocumentLoader.load_json_resources(str(json_file), default_metadata)
                documents.extend(docs)
            except Exception as e:
                print(f"Error loading JSON {json_file}: {e}")

        return documents
