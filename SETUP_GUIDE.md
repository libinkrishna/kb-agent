# Setup and Verification Guide

## Quick Setup Command

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && export OPENAI_API_KEY='your-key-here' && python ingest.py && streamlit run app.py
```

## Manual Setup Steps

1. **Create virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set OpenAI API Key:**
   ```bash
   export OPENAI_API_KEY='your-api-key-here'
   ```
   Or create `.streamlit/secrets.toml`:
   ```bash
   cp .streamlit/secrets.toml.template .streamlit/secrets.toml
   # Edit .streamlit/secrets.toml and add your key
   ```

4. **Ingest sample documents:**
   ```bash
   python ingest.py
   ```

5. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

## Verification

### 1. Test Ingestion
```bash
python tests/test_ingest.py
```
Expected: Should create `chroma_db/` and index documents successfully.

### 2. Test Queries
```bash
python tests/test_query.py
```
Expected: Should return answers with sources for test queries.

### 3. Run Demo
```bash
python demo.py
```
Expected: Should show example queries and their structured outputs.

## Common Issues

### Import Errors
- Ensure all packages are installed: `pip install -r requirements.txt`
- If you see langchain import errors, try: `pip install --upgrade langchain langchain-openai`

### API Key Not Found
- Check environment variable: `echo $OPENAI_API_KEY`
- Or check Streamlit secrets: `cat .streamlit/secrets.toml`

### Chroma DB Not Found
- Run ingestion first: `python ingest.py`
- Check that `chroma_db/` directory was created

### PDF Extraction Fails
- Ensure pdfplumber is installed: `pip install pdfplumber`
- Some PDFs may be image-based (OCR not currently supported)

## File Structure Verification

Ensure these files exist:
```
kb-agent/
├── app.py
├── ingest.py
├── retriever.py
├── utils/text_helpers.py
├── tests/test_ingest.py
├── tests/test_query.py
├── requirements.txt
├── README.md
├── architecture.png
├── .streamlit/secrets.toml.template
└── data/sample_docs/ (3 sample documents)
```

## Acceptance Checklist

- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] OpenAI API key set (environment variable or secrets.toml)
- [ ] Sample documents ingested (`python ingest.py`)
- [ ] Chroma DB directory created (`chroma_db/`)
- [ ] Tests pass (`python tests/test_ingest.py` and `python tests/test_query.py`)
- [ ] Streamlit app launches (`streamlit run app.py`)
- [ ] Can upload and ingest documents through UI
- [ ] Can query and receive answers with sources

## Next Steps

1. Upload your own documents through the Streamlit UI
2. Try different queries
3. Adjust settings (k, similarity threshold, model) in the sidebar
4. Check debug panel to see raw retrieved contexts

