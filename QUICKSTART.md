# Quick Start Guide

Get the Victim and Family Virtual Assistant running in 5 minutes.

## Prerequisites

- Python 3.10+
- Anthropic API key (for Claude) OR OpenAI API key (for GPT)

## Installation (4 steps)

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
# source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy template
copy .env.example .env    # Windows
# cp .env.example .env    # macOS/Linux

# Edit .env and add your API key:
# ANTHROPIC_API_KEY=sk-ant-...
# OR
# OPENAI_API_KEY=sk-...
```

### 3. Setup Knowledge Base

```bash
python setup_knowledge_base.py
```

Expected: "Knowledge base setup complete!" message

### 4. Run the Assistant

```bash
python main.py
```

## Usage Examples

### Interactive Chat

```bash
python main.py
```

Then ask questions like:
- "What happens at a juvenile court hearing?"
- "What is probation?"
- "¿Qué son mis derechos como padre?" (Spanish)

### Single Question

```bash
python main.py ask "What is diversion?"
```

### Test Guardrails

```bash
python main.py test
```

This tests crisis detection, legal advice boundaries, etc.

## Common Questions

**Q: What if I don't have an API key?**
Get one from:
- Anthropic: https://console.anthropic.com/
- OpenAI: https://platform.openai.com/

**Q: How do I add more content?**
1. Add markdown files to `data/` directory
2. Update `setup_knowledge_base.py` to load your files
3. Run `python setup_knowledge_base.py` again

**Q: Can I use a different LLM?**
Yes! Edit `graphs/nodes.py` and modify `get_guardrail_llm()` and `get_response_llm()` functions.

**Q: How do I deploy this?**
See `README.md` section "Production Considerations" for deployment guidelines.

## Project Structure Overview

```
📁 config/          # Settings and keywords
📁 knowledge_base/  # RAG components (loader, chunker, vector store)
📁 graphs/          # LangGraph workflow (nodes, routing, state)
📁 utils/           # Language, validation, alerts
📁 data/            # Sample FAQs and resources
📄 main.py          # Run this!
```

## Next Steps

1. ✅ Complete installation above
2. 📖 Read [README.md](README.md) for full documentation
3. 🗺️ See [REQUIREMENTS_MAPPING.md](REQUIREMENTS_MAPPING.md) for spec compliance
4. 🏗️ Customize content in `data/` for your jurisdiction
5. 🚀 Test with real users and iterate

## Troubleshooting

**Error: "No module named 'langchain'"**
→ Activate virtual environment and run `pip install -r requirements.txt`

**Error: "Could not load vector store"**
→ Run `python setup_knowledge_base.py` first

**No response from assistant**
→ Check API key in `.env` file is correct

**Want to reset knowledge base?**
→ Delete `chroma_db` folder and run setup again

## Support

- 📋 Full docs: [README.md](README.md)
- 🗺️ Requirements mapping: [REQUIREMENTS_MAPPING.md](REQUIREMENTS_MAPPING.md)
- 📖 Original spec: [03_Victim_Family_Virtual_Assistant.md](03_Victim_Family_Virtual_Assistant.md)

---

**Ready to help families navigate the juvenile justice system! 🎯**
