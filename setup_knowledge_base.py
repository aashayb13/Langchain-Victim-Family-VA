"""Setup script to initialize the knowledge base with sample data.

This script loads sample FAQs and resources into the vector store.
Run this once before using the assistant.
"""

import os
from pathlib import Path
from knowledge_base.loader import DocumentLoader
from knowledge_base.chunker import StructureAwareChunker
from knowledge_base.vector_store import VectorStoreManager


def setup_knowledge_base():
    """Initialize the vector store with sample data."""

    print("Setting up Victim and Family Virtual Assistant knowledge base...")
    print("=" * 60)

    # Initialize components
    loader = DocumentLoader()
    chunker = StructureAwareChunker(chunk_size=800, chunk_overlap=150)
    vector_store_manager = VectorStoreManager()

    # Get data directory
    data_dir = Path(__file__).parent / "data"

    # Language-specific documents
    languages = {
        "en": {
            "faqs": data_dir / "sample_faqs_en.md",
            "resources": data_dir / "crisis_resources.json",
        },
        "es": {
            "faqs": data_dir / "sample_faqs_es.md",
            "resources": data_dir / "crisis_resources.json",
        },
    }

    # Load and process documents for each language
    for lang, files in languages.items():
        print(f"\nProcessing {lang.upper()} documents...")

        all_docs = []

        # Load FAQ markdown
        if files["faqs"].exists():
            print(f"  Loading FAQs from {files['faqs'].name}...")
            docs = loader.load_markdown(
                str(files["faqs"]),
                metadata={
                    "language": lang,
                    "topic": "general",
                    "reading_level": 7,
                    "content_type": "faq"
                }
            )
            all_docs.extend(docs)
            print(f"    Loaded {len(docs)} FAQ documents")

        # Load crisis resources
        if files["resources"].exists():
            print(f"  Loading resources from {files['resources'].name}...")
            docs = loader.load_json_resources(
                str(files["resources"]),
                metadata={
                    "language": lang,
                    "topic": "crisis",
                    "reading_level": 6,
                    "content_type": "resource"
                }
            )
            all_docs.extend(docs)
            print(f"    Loaded {len(docs)} resource documents")

        # Chunk documents
        print(f"  Chunking {len(all_docs)} documents...")
        chunked_docs = chunker.chunk_documents(all_docs)
        print(f"    Created {len(chunked_docs)} chunks")

        # Create vector store
        print(f"  Creating vector store for {lang}...")
        vector_store_manager.create_vector_store(
            documents=chunked_docs,
            language=lang
        )
        print(f"    ✓ Vector store created for {lang}")

    print("\n" + "=" * 60)
    print("Knowledge base setup complete!")
    print("\nYou can now run the assistant with: python main.py")


if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()

    setup_knowledge_base()
