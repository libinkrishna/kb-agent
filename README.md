# Knowledge Base RAG Agent

A **Retrieval-Augmented Generation (RAG)** agent that lets users upload documents (PDF, TXT, MD), indexes them into a vector store, and answers user queries by retrieving relevant chunks and calling an LLM.

## Features

- 📄 **Multi-format Document Support**: Upload and process PDF, TXT, and MD files
- 🔍 **Vector Search**: Uses Chroma DB with OpenAI embeddings for semantic search
- 🤖 **LLM-powered Answers**: Generates answers using OpenAI's GPT models
- 📚 **Source Attribution**: Shows which documents and chunks were used to answer each question
- ⚙️ **Configurable**: Adjust number of retrieved chunks, similarity thresholds, and LLM models
- 🐛 **Debug Mode**: Optional debug panel to inspect retrieved contexts and metadata
- 🧪 **Automated Tests**: Included test scripts to validate ingestion and query flow

## Tech Stack

- **Python 3.8+**
- **Streamlit**: Web UI framework
- **Chroma DB**: Local vector database (DuckDB + Parquet)
- **OpenAI**: Embeddings (text-embedding-ada-002) and LLM (gpt-4o-mini, gpt-4o, or gpt-3.5-turbo)
- **LangChain**: LLM orchestration
- **pdfplumber**: PDF text extraction

## Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key ([get one here](https://platform.openai.com/api-keys))

### Installation

1. **Clone or navigate to the repository:**
   ```bash
   cd kb-agent
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your OpenAI API key:**

   **Option A: Environment variable (recommended)**
   ```bash
   export OPENAI_API_KEY='your-api-key-here'
   ```

   **Option B: Streamlit secrets file**
   ```bash
   cp .streamlit/secrets.toml.template .streamlit/secrets.toml
   # Then edit .streamlit/secrets.toml and add your API key
   ```

5. **Ingest sample documents:**
   ```bash
   python ingest.py
   ```

6. **Launch the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

The app will open in your browser at `http://localhost:8501`.

### One-Command Setup

For a quick setup, you can run:

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && export OPENAI_API_KEY='your-key' && python ingest.py && streamlit run app.py
```

(Replace `'your-key'` with your actual API key)

## Usage

### 1. Upload & Ingest Documents

1. Go to the **"Upload & Ingest"** tab
2. Click **"Choose files"** and select PDF, TXT, or MD files
3. Click **"🔍 Ingest"** to process and index the documents
4. Wait for the ingestion to complete (you'll see a success message)

### 2. Ask Questions

1. Go to the **"💬 Query"** tab
2. Enter your question in the text area
3. Click **"❓ Ask"**
4. View the answer and sources below

### 3. Configure Settings

Use the sidebar to adjust:
- **LLM Model**: Choose between gpt-4o-mini, gpt-4o, or gpt-3.5-turbo
- **Number of chunks (k)**: How many document chunks to retrieve (1-10)
- **Similarity threshold**: Confidence threshold for answers
- **Debug panel**: Toggle to see raw retrieved contexts

## Project Structure

```
kb-agent/
├── app.py                      # Streamlit application
├── ingest.py                   # Document ingestion script
├── retriever.py                # Retrieval and QA chain
├── utils/
│   └── text_helpers.py        # Text extraction and chunking utilities
├── tests/
│   ├── test_ingest.py         # Test ingestion pipeline
│   └── test_query.py          # Test query pipeline
├── data/
│   └── sample_docs/           # Sample documents for testing
├── chroma_db/                  # Chroma vector database (created after ingestion)
├── .streamlit/
│   └── secrets.toml.template  # Secrets template file
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Testing

Run the automated tests to validate the system:

```bash
# Test ingestion
python tests/test_ingest.py

# Test queries
python tests/test_query.py
```

Both tests will:
- Check for required environment variables
- Validate that documents are ingested correctly
- Verify that queries return non-empty answers with sources

## Deployment

### Streamlit Cloud

1. **Push your repository to GitHub** (make sure to exclude `chroma_db/` and secrets)

2. **Create a new app on Streamlit Cloud:**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Click "New app"
   - Connect your GitHub repository
   - Set the main file path to `app.py`

3. **Configure secrets:**
   - In the app settings, go to "Secrets"
   - Add your OpenAI API key:
     ```toml
     OPENAI_API_KEY = "your-api-key-here"
     ```

4. **Deploy:**
   - Click "Deploy"
   - The app will build and launch

**Note**: On Streamlit Cloud, users will need to upload and ingest documents through the UI each time (the `chroma_db/` directory is ephemeral). For persistent storage, consider using cloud storage or a hosted vector database.

### Hugging Face Spaces

1. Create a new Space on [Hugging Face](https://huggingface.co/spaces)
2. Select "Streamlit" as the SDK
3. Upload your code
4. Add `OPENAI_API_KEY` as a Secret in Space settings
5. Deploy

## Architecture

The system follows a simple RAG architecture:

```
┌─────────────┐
│   User      │
│ (Streamlit) │
└──────┬──────┘
       │
       │ Query
       ▼
┌─────────────┐      ┌──────────────┐
│  Retriever  │◄─────│  Chroma DB   │
│             │      │  (Vector DB) │
└──────┬──────┘      └──────▲───────┘
       │                    │
       │ Retrieved Context  │
       │                    │
       ▼                    │
┌─────────────┐             │
│     LLM     │             │
│   (OpenAI)  │             │
└──────┬──────┘             │
       │                    │
       │ Answer             │
       │                    │
       ▼                    │
┌─────────────┐             │
│   User      │             │
│ (Streamlit) │             │
└─────────────┘             │
                            │
                    ┌───────┴────────┐
                    │   Ingest.py    │
                    │   (Indexes     │
                    │   documents)   │
                    └────────────────┘
```

**Flow:**
1. **Ingestion**: `ingest.py` extracts text from documents, chunks it, generates embeddings, and stores in Chroma DB
2. **Query**: User question → embedded → similarity search in Chroma → retrieve top-k chunks
3. **Generation**: Retrieved context + question → LLM prompt → answer + sources

See `architecture.png` for a visual diagram.

## Limitations

- **Local-first**: Chroma DB is stored locally. On Streamlit Cloud, data is ephemeral.
- **Token limits**: Large documents are chunked, which may split context across chunks.
- **Cost**: Uses OpenAI API which incurs costs. Monitor your usage.
- **Model dependencies**: Requires internet connection for OpenAI API calls.
- **Single collection**: Currently uses one Chroma collection. Multiple collections not supported.

## Potential Improvements

- [ ] Support for more document formats (DOCX, HTML, etc.)
- [ ] Multi-language support
- [ ] Persistent cloud storage for vector DB
- [ ] Conversation history / chat memory
- [ ] Multiple vector collections for different document sets
- [ ] Advanced chunking strategies (sentence-aware, semantic chunking)
- [ ] Confidence scoring with uncertainty quantification
- [ ] Export/import functionality for vector stores
- [ ] Batch processing for large document sets
- [ ] Authentication and user management

## Troubleshooting

### "OPENAI_API_KEY not found"
- Ensure you've set the environment variable or added it to `.streamlit/secrets.toml`
- Restart your terminal/Streamlit app after setting the variable

### "Collection not found" error
- Run `python ingest.py` to create the vector database first

### PDF extraction fails
- Ensure `pdfplumber` is installed: `pip install pdfplumber`
- Some PDFs may be image-based and require OCR (not currently supported)

### Low quality answers
- Try increasing `k` (number of chunks retrieved)
- Adjust the similarity threshold
- Ensure your documents contain relevant information
- Try a more powerful model (gpt-4o instead of gpt-4o-mini)

### Out of memory errors
- Reduce chunk size in `utils/text_helpers.py`
- Process documents in smaller batches

## License

This project is provided as-is for demonstration purposes.

## Contact

For issues or questions, please open an issue on the repository.

---

**Built with ❤️ using Streamlit, Chroma DB, and OpenAI**

