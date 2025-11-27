# 🚀 GitHub Setup Guide

Complete guide to push your Knowledge Base RAG Agent to GitHub professionally.

## 📋 Pre-Push Checklist

### ✅ Files to Verify Before Pushing

**Files that SHOULD be committed:**
- ✅ All `.py` files (app.py, ingest.py, retriever.py, etc.)
- ✅ `requirements.txt`
- ✅ `README.md`
- ✅ `architecture.png` and `architecture.drawio.png`
- ✅ Sample documents in `data/sample_docs/`
- ✅ Test files in `tests/`
- ✅ `.gitignore`
- ✅ `.streamlit/secrets.toml.template`

**Files that should NOT be committed:**
- ❌ `.streamlit/secrets.toml` (contains API key - already in .gitignore)
- ❌ `chroma_db/` directory (vector database - already in .gitignore)
- ❌ `venv/` or `.venv/` (virtual environment - already in .gitignore)
- ❌ `__pycache__/` directories (already in .gitignore)
- ❌ Any `.env` files (already in .gitignore)
- ❌ `QUOTA_NOTICE.md` (temporary file - optional to commit)
- ❌ `SETUP_GUIDE.md` (optional - merge into README if preferred)

## 🔧 Step-by-Step Git Commands

### Step 1: Initialize Git Repository

```bash
cd /Users/libin/Documents/kb-agent
git init
```

### Step 2: Verify .gitignore is in place

The `.gitignore` file should already be present. Verify it includes:
- Python cache files
- Virtual environments
- Chroma DB directory
- Secrets files
- Streamlit cache

### Step 3: Check what will be committed (preview)

```bash
git status
```

Review the list to ensure no sensitive files or large directories are included.

### Step 4: Stage all files

```bash
git add .
```

Or stage selectively:

```bash
git add .gitignore
git add *.py
git add requirements.txt
git add README.md
git add architecture*.png
git add data/sample_docs/
git add tests/
git add utils/
git add .streamlit/secrets.toml.template
```

### Step 5: Create initial commit

```bash
git commit -m "Initial commit: Knowledge Base RAG Agent

- Streamlit-based RAG application for document Q&A
- Supports PDF, TXT, MD document ingestion
- Chroma DB vector storage with OpenAI embeddings
- Retrieval-augmented generation with configurable LLM models
- Source attribution and confidence scoring
- Automated test suite included
- Sample documents and architecture diagram included"
```

### Step 6: Set repository name (replace placeholder)

```bash
REPO_NAME="kb-agent"
```

### Step 7: Add remote origin

**Option A: If you've already created the repo on GitHub:**

```bash
REPO_NAME="kb-agent"
GITHUB_USERNAME="your-github-username"  # Replace with your username

git remote add origin https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git
```

**Option B: Create repo via GitHub CLI (gh):**

```bash
REPO_NAME="kb-agent"
gh repo create ${REPO_NAME} --public --source=. --remote=origin --push
```

### Step 8: Set main branch and push

```bash
git branch -M main
git push -u origin main
```

## 📝 Complete Command Sequence

Copy and paste this entire block (replace placeholders):

```bash
# Navigate to project directory
cd /Users/libin/Documents/kb-agent

# Set your repository name
REPO_NAME="kb-agent"
GITHUB_USERNAME="your-github-username"  # ← REPLACE THIS

# Initialize git repository
git init

# Verify .gitignore is present
cat .gitignore | head -5

# Check what will be committed
git status

# Stage all files
git add .

# Create initial commit
git commit -m "Initial commit: Knowledge Base RAG Agent

- Streamlit-based RAG application for document Q&A
- Supports PDF, TXT, MD document ingestion
- Chroma DB vector storage with OpenAI embeddings
- Retrieval-augmented generation with configurable LLM models
- Source attribution and confidence scoring
- Automated test suite included
- Sample documents and architecture diagram included"

# Add remote origin (if repo already exists on GitHub)
git remote add origin https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git

# Set main branch
git branch -M main

# Push to GitHub
git push -u origin main
```

## 🔄 Future Updates

For future commits, use:

```bash
git add .
git commit -m "Your commit message here"
git push
```

Or use more descriptive commit messages:

```bash
git add .
git commit -m "feat: add new feature description"
git push
```

Common commit prefixes:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `refactor:` - Code refactoring
- `test:` - Test updates
- `chore:` - Maintenance tasks

## 🛠️ Optional: Create GitHub Repo via CLI

If you have GitHub CLI (`gh`) installed:

```bash
# Login to GitHub (first time only)
gh auth login

# Create new repository
REPO_NAME="kb-agent"
gh repo create ${REPO_NAME} \
  --public \
  --description "Knowledge Base RAG Agent - Document Q&A with retrieval-augmented generation" \
  --source=. \
  --remote=origin \
  --push
```

## 🔒 Security Check

Before pushing, verify no secrets are included:

```bash
# Check for API keys in tracked files
git grep -i "sk-" --cached || echo "✅ No API keys found in staged files"

# Check for common secret patterns
git grep -E "(api_key|secret|password|token)" --cached || echo "✅ No secrets found"
```

## 📁 Repository Structure After Push

Your GitHub repo should contain:

```
kb-agent/
├── .gitignore
├── README.md
├── SETUP_GUIDE.md (optional)
├── requirements.txt
├── app.py
├── ingest.py
├── retriever.py
├── demo.py
├── architecture.png
├── architecture.drawio.png
├── .streamlit/
│   └── secrets.toml.template
├── data/
│   └── sample_docs/
│       ├── faq.md
│       ├── policy.txt
│       └── product_manual.txt
├── tests/
│   ├── __init__.py
│   ├── test_ingest.py
│   └── test_query.py
└── utils/
    ├── __init__.py
    └── text_helpers.py
```

## 🎯 Quick Reference

**First-time setup:**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

**Regular updates:**
```bash
git add .
git commit -m "update message"
git push
```

---

**Ready to push! 🚀**

