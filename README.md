# Victim and Family Virtual Assistant

A LangChain + LangGraph powered virtual assistant for families navigating the juvenile justice system. Provides 24/7 access to information about hearings, rights, diversion options, and community resources with multi-language support and comprehensive safety guardrails.

## 📋 Table of Contents

1. [High-Level System Summary](#high-level-system-summary)
2. [Project Structure](#project-structure)
3. [Dependencies](#dependencies)
4. [Setup Instructions](#setup-instructions)
5. [Usage](#usage)
6. [Architecture](#architecture)
7. [Requirement-to-Implementation Mapping](#requirement-to-implementation-mapping)
8. [Testing](#testing)
9. [Production Considerations](#production-considerations)

---

## 🎯 High-Level System Summary

### Purpose
The Victim and Family Virtual Assistant addresses a critical gap in the juvenile justice system: accessible, accurate information for families who have questions about court processes, rights, programs, and resources. Currently, staff spend significant time answering repetitive questions, and families often wait hours or days for responses.

### Key Capabilities

1. **24/7 Information Access**: Instant answers to common questions about:
   - Court hearings and processes
   - Youth and family rights
   - Diversion programs
   - Probation conditions
   - Community resources

2. **Multi-Language Support**: English, Spanish, and Vietnamese with automatic language detection

3. **Safety-First Guardrails**:
   - Crisis detection and immediate routing to resources
   - Legal advice boundary enforcement
   - Out-of-scope question handling with human escalation

4. **Reading Level Control**: All responses simplified to 6th-8th grade reading level

5. **Citation Requirements**: All responses grounded in approved content with source citations

### Technology Stack

- **LangChain**: RAG (Retrieval-Augmented Generation) over approved content
- **LangGraph**: Controlled conversation flow with conditional routing
- **Vector Store**: ChromaDB (development), ready for Pinecone/Qdrant (production)
- **LLM**: Claude Sonnet 4.5 or GPT-3.5 Turbo
- **Embeddings**: Multilingual sentence transformers

---

## 📁 Project Structure

```
victim_family_assistant/
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── main.py                       # Main entry point
├── setup_knowledge_base.py       # Knowledge base initialization script
│
├── config/                       # Configuration
│   ├── __init__.py
│   ├── settings.py              # Application settings (from .env)
│   └── keywords.py              # Crisis/legal keywords for guardrails
│
├── knowledge_base/              # RAG components
│   ├── __init__.py
│   ├── loader.py                # Document loaders (PDF, Markdown, JSON, Web)
│   ├── chunker.py               # Structure-aware text chunking
│   └── vector_store.py          # Vector store management
│
├── graphs/                      # LangGraph workflow
│   ├── __init__.py
│   ├── state.py                 # ConversationState schema
│   ├── nodes.py                 # All 8 workflow nodes
│   ├── routing.py               # Conditional routing logic
│   └── workflow.py              # Complete graph assembly
│
├── utils/                       # Utility functions
│   ├── __init__.py
│   ├── language.py              # Language detection and templates
│   ├── validation.py            # Reading level and citation checks
│   └── alerts.py                # Crisis alerts and escalation emails
│
├── data/                        # Sample approved content
│   ├── sample_faqs_en.md        # English FAQs
│   ├── sample_faqs_es.md        # Spanish FAQs
│   └── crisis_resources.json    # Crisis and community resources
│
└── tests/                       # Test suite
    └── __init__.py
```

---

## 📦 Dependencies

### Core Requirements

```
langchain==0.3.13
langchain-community==0.3.12
langchain-core==0.3.28
langgraph==0.2.59
langchain-anthropic==0.3.3
langchain-openai==0.2.14
```

### Supporting Libraries

- **Vector Stores**: chromadb, pinecone-client (optional)
- **Embeddings**: sentence-transformers
- **Document Processing**: pypdf, beautifulsoup4, markdown
- **Text Analysis**: langdetect, textstat
- **Configuration**: python-dotenv, pydantic

See [requirements.txt](requirements.txt) for complete list with versions.

---

## 🚀 Setup Instructions

### 1. Prerequisites

- Python 3.10 or higher
- API key for Anthropic (Claude) or OpenAI (GPT)
- Git (for version control)

### 2. Clone and Install

```bash
# Clone the repository (or create the directory structure)
cd "d:\Yikes\Langchain Victim Family VA"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy example environment file
copy .env.example .env    # Windows
# cp .env.example .env    # macOS/Linux

# Edit .env and add your API keys
# Required: At least one of ANTHROPIC_API_KEY or OPENAI_API_KEY
```

**Minimum .env configuration:**
```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
# OR
# OPENAI_API_KEY=your_openai_api_key_here
```

### 4. Initialize Knowledge Base

```bash
# Load sample FAQs and resources into vector store
python setup_knowledge_base.py
```

This will:
- Load English and Spanish FAQs
- Load crisis and community resources
- Chunk documents appropriately
- Create vector store collections for each language
- Store embeddings in `./chroma_db`

**Expected output:**
```
Setting up Victim and Family Virtual Assistant knowledge base...
============================================================

Processing EN documents...
  Loading FAQs from sample_faqs_en.md...
    Loaded 1 FAQ documents
  Loading resources from crisis_resources.json...
    Loaded 10 resource documents
  Chunking 11 documents...
    Created 15 chunks
  Creating vector store for en...
    ✓ Vector store created for en

Processing ES documents...
  [similar output]

============================================================
Knowledge base setup complete!

You can now run the assistant with: python main.py
```

---

## 💬 Usage

### Interactive Mode (Default)

```bash
python main.py
```

This starts an interactive CLI conversation:

```
======================================================================
VICTIM AND FAMILY VIRTUAL ASSISTANT
======================================================================

Welcome! I can help answer questions about the juvenile justice
process, your rights, available resources, and more.

Supported languages: English, Spanish (Español), Vietnamese (Tiếng Việt)

Type 'quit' or 'exit' to end the conversation.
For emergencies, call 911.
======================================================================

You: What happens at a court hearing?